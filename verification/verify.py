#!/usr/bin/env python3
"""Independent checks on the Rev A design files. Standard library only.

    python verification/verify.py                  run all checks
    python verification/verify.py --report FILE    also write a Markdown report

This does NOT replace KiCad's ERC and DRC. It cross-checks the files against
each other and against the numbers quoted in the docs.
"""
import argparse
import csv
import math
import re
import struct
import sys
import zipfile

from kicad_parse import ROOT, load

FAB = ROOT / "hardware" / "fabrication"
RESULTS = []


def check(group, name, ok, detail=""):
    RESULTS.append((group, name, bool(ok), detail))


# ---------------------------------------------------------------- BOM and CPL
def check_fabrication(parts):
    bom = {}
    bad_qty = []
    with open(FAB / "smart_shutter_BOM_JLCPCB.csv", newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            refs = [r.strip() for r in row["Designator"].split(",")]
            if len(refs) != int(row["Quantity"]):
                bad_qty.append(row["Designator"])
            for ref in refs:
                bom[ref] = row
    check("BOM", "Quantity matches designator list", not bad_qty, ", ".join(bad_qty))
    check("BOM", "Every BOM part exists on the PCB", not set(bom) - set(parts),
          ", ".join(sorted(set(bom) - set(parts))))

    for label, column, key in (("value", "Comment", "value"), ("footprint", "Footprint", "footprint"),
                               ("LCSC number", "LCSC Part #", "lcsc")):
        wrong = [f"{r}: BOM {row[column]!r} / PCB {parts[r][key]!r}"
                 for r, row in bom.items() if r in parts and row[column] != parts[r][key]]
        check("BOM", f"BOM {label} matches PCB", not wrong, "; ".join(wrong))

    hand = sorted(r for r in parts if r not in bom and not r.startswith("H"))
    check("BOM", "Only the known hand-fitted parts are left off the BOM",
          hand == ["J3", "J5", "J6", "SW3"], ", ".join(hand))

    with open(FAB / "smart_shutter_CPL_JLCPCB.csv", newline="", encoding="utf-8-sig") as f:
        cpl = {row["Designator"]: row for row in csv.DictReader(f)}
    check("CPL", "Placement file and BOM list the same parts", set(cpl) == set(bom),
          ", ".join(sorted(set(cpl) ^ set(bom))))

    moved, offsets = [], {}
    for ref, row in cpl.items():
        if ref not in parts:
            continue
        p = parts[ref]
        x, y = float(row["Mid X"].rstrip("m")), float(row["Mid Y"].rstrip("m"))
        if abs(x - (p["x"] - 100)) > 0.01 or abs(y + (p["y"] - 60)) > 0.01:
            moved.append(ref)
        offsets.setdefault(p["footprint"], set()).add(round(float(row["Rotation"]) - p["rot"]) % 360)
    check("CPL", "Positions match the PCB", not moved, ", ".join(moved))
    mixed = [f"{fp}: {sorted(o)}" for fp, o in offsets.items() if len(o) > 1]
    check("CPL", "Rotation offset is consistent per footprint", not mixed, "; ".join(mixed))


# ---------------------------------------------------------------- connectivity
# "REF.PAD": net. Pin numbers follow each part's datasheet pinout.
EXPECTED = {
    "USB input": {"J1.A5": "Net-(J1-CC1)", "R1.1": "Net-(J1-CC1)", "R1.2": "GND",
                  "J1.B5": "Net-(J1-CC2)", "R2.1": "Net-(J1-CC2)", "R2.2": "GND",
                  "D1.1": "VBUS_F", "D1.2": "GND", "F1.2": "VBUS_F", "U7.5": "VBUS_F",
                  "U4.13": "USB_DM", "U4.14": "USB_DP"},
    "TP4056 charger": {"U1.2": "Net-(U1-PROG)", "R3.1": "Net-(U1-PROG)", "R3.2": "GND",
                       "U1.3": "GND", "U1.4": "VBUS_F", "U1.5": "VBAT", "U1.8": "VBUS_F",
                       "U1.6": "Net-(LED2-K)", "LED2.1": "Net-(LED2-K)",
                       "U1.7": "Net-(LED1-K)", "LED1.1": "Net-(LED1-K)"},
    "Cell protection": {"BT1.1": "VBAT", "BT1.2": "B-", "U2.6": "B-", "C3.2": "B-",
                        "U2.1": "OD", "Q1.6": "OD", "U2.3": "OC", "Q1.4": "OC",
                        "Q1.1": "B-", "Q1.3": "GND", "R9.2": "GND"},
    "3V3 regulator": {"U3.1": "VBAT", "U3.2": "GND", "U3.3": "VBAT", "U3.5": "3V3"},
    "Battery sense": {"R10.1": "VBAT", "R10.2": "BAT_SENSE", "R11.1": "GND",
                      "R11.2": "BAT_SENSE", "U4.39": "BAT_SENSE"},
    "Sensors": {"U4.4": "ACC_INT1", "U5.11": "ACC_INT1", "U4.5": "REED", "U4.6": "TAMPER",
                "U4.12": "I2C_SDA", "U5.6": "I2C_SDA", "U4.17": "I2C_SCL", "U5.4": "I2C_SCL",
                "U5.7": "GND", "U5.8": "3V3", "R32.2": "REED", "R33.2": "TAMPER",
                "R41.1": "REED_EXT", "J5.1": "REED_EXT", "J5.2": "GND"},
    "Keyfob socket": {"J6.3": "RF_PANIC", "J6.4": "RF_DISARM", "J6.5": "RF_ARM",
                      "J6.6": "3V3", "J6.7": "GND", "U4.19": "RF_ARM",
                      "U4.20": "RF_DISARM", "U4.21": "RF_PANIC"},
    "Siren driver": {"U4.18": "SIREN_EN", "U9.4": "SIREN_EN", "R18.1": "SIREN_EN",
                     "R18.2": "GND", "U9.1": "Net-(D2-A)", "D2.2": "Net-(D2-A)",
                     "D2.1": "V_SIREN", "D3.1": "V_SIREN", "D3.2": "SIREN_NEG",
                     "U9.2": "GND", "U9.5": "VBAT", "Q2.1": "Net-(Q2-G)", "Q2.2": "GND",
                     "Q2.3": "SIREN_NEG", "J3.1": "V_SIREN", "J3.2": "SIREN_NEG"},
}


def check_nets(parts):
    for group, pins in EXPECTED.items():
        wrong = []
        for pin, net in pins.items():
            ref, pad = pin.split(".")
            actual = parts.get(ref, {}).get("pads", {}).get(pad, ("missing",))[0]
            if actual != net:
                wrong.append(f"{pin} is {actual}, expected {net}")
        check("Netlist", f"{group} ({len(pins)} pins)", not wrong, "; ".join(wrong))


# ---------------------------------------------------------------- design maths
def value(parts, ref):
    m = re.match(r"([\d.]+)\s*([kM]?)", parts[ref]["value"])
    return float(m.group(1)) * {"": 1, "k": 1e3, "M": 1e6}[m.group(2)]


def ntc_temperature(resistance, r25=10e3, beta=3380):
    return 1 / (1 / 298.15 + math.log(resistance / r25) / beta) - 273.15


def figures(parts):
    """Numbers derived from the resistor values actually on the board."""
    r = lambda ref: value(parts, ref)
    out = {
        "charge_ma": 1200 / r("R3") * 1000,
        "siren_v": 0.6 * (1 + r("R35") / r("R36")),
        "divider_ratio": r("R11") / (r("R10") + r("R11")),
        "divider_ua": 4.2 / (r("R10") + r("R11")) * 1e6,
        "reed_ma": 3.3 / (r("R32") + r("R41")) * 1000,
    }
    for key, ratio in (("ntc_hot_c", 0.45), ("ntc_cold_c", 0.80)):
        parallel = r("R6") * ratio / (1 - ratio)
        out[key] = ntc_temperature(1 / (1 / parallel - 1 / r("R7")))
    duty = 1 - 3.7 / (out["siren_v"] + 0.5)
    ripple = 3.7 * duty / (10e-6 * 1.2e6)
    out["boost_duty"] = duty
    out["boost_peak_a"] = out["siren_v"] * 0.3 / (3.7 * 0.85) + ripple / 2
    out["standby_ma"] = 5.0 + out["reed_ma"] + 0.12
    out["battery_days"] = 2500 / out["standby_ma"] / 24
    return out


def check_maths(parts):
    f = figures(parts)
    for name, key, claim, tol, unit in (
            ("Charge current", "charge_ma", 500, 5, "mA"),
            ("Siren rail", "siren_v", 11.4, 0.05, "V"),
            ("NTC hot cut-off", "ntc_hot_c", 46, 1, "°C"),
            ("NTC cold cut-off", "ntc_cold_c", 0, 1, "°C"),
            ("Boost duty cycle", "boost_duty", 0.69, 0.01, ""),
            ("Boost peak inductor current", "boost_peak_a", 1.2, 0.05, "A"),
            ("Standby current", "standby_ma", 5.45, 0.1, "mA"),
            ("Battery life on 2500 mAh", "battery_days", 19, 1, "days")):
        check("Maths", f"{name}: docs say {claim} {unit}".strip(), abs(f[key] - claim) <= tol,
              f"computed {f[key]:.2f} {unit}".strip())


# ---------------------------------------------------------------- gerbers
def check_gerbers(board, parts):
    with zipfile.ZipFile(FAB / "smart_shutter_GERBERS.zip") as z:
        files = {n: z.read(n).decode("utf-8", "replace") for n in z.namelist()}

    def one(suffix):
        return next((t for n, t in files.items() if n.endswith(suffix)), "")

    missing = [s for s in ("F_Cu.gtl", "B_Cu.gbl", "F_Mask.gts", "B_Mask.gbs", "F_Paste.gtp",
                           "F_Silkscreen.gto", "Edge_Cuts.gm1", "PTH.drl") if not one(s)]
    check("Gerbers", "All required layers are present", not missing, ", ".join(missing))

    pts = [(int(x) / 1e6, int(y) / 1e6) for x, y in re.findall(r"X(-?\d+)Y(-?\d+)D0[12]", one("Edge_Cuts.gm1"))]
    w = max(p[0] for p in pts) - min(p[0] for p in pts)
    h = max(p[1] for p in pts) - min(p[1] for p in pts)
    check("Gerbers", "Board outline is 90 x 56 mm", abs(w - 90) < 0.01 and abs(h - 56) < 0.01, f"{w:g} x {h:g} mm")

    holes = [(float(x), -float(y)) for x, y in re.findall(r"^X(-?[\d.]+)Y(-?[\d.]+)", one("NPTH.drl"), re.M)]
    absent = [r for r in ("H1", "H2", "H3", "H4")
              if not any(math.dist((parts[r]["x"], parts[r]["y"]), h) < 0.01 for h in holes)]
    check("Gerbers", "Mounting holes are drilled where the PCB has them", not absent, ", ".join(absent))


# ---------------------------------------------------------------- enclosure
def stl_triangles(path):
    data = path.read_bytes()
    count = struct.unpack("<I", data[80:84])[0]
    if len(data) == 84 + 50 * count:
        for i in range(count):
            v = struct.unpack("<9f", data[96 + 50 * i:132 + 50 * i])
            yield v[0:3], v[3:6], v[6:9]
    else:
        v = [tuple(map(float, m)) for m in re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", data)]
        yield from (v[i:i + 3] for i in range(0, len(v), 3))


def check_enclosure(parts):
    for name in ("base", "lid"):
        edges = {}
        for tri in stl_triangles(ROOT / "enclosure" / f"shutter_alarm_{name}.stl"):
            pts = [tuple(round(c, 3) for c in p) for p in tri]
            for a, b in ((0, 1), (1, 2), (2, 0)):
                key = frozenset((pts[a], pts[b]))
                edges[key] = edges.get(key, 0) + 1
        bad = sum(n != 2 for n in edges.values())
        check("Enclosure", f"{name} STL is watertight", not bad, f"{bad} open or shared edges")

    src = (ROOT / "enclosure" / "shutter_alarm_enclosure.kcad.ts").read_text(encoding="utf-8")
    listed = re.search(r"pcbHoles[^=]*=\s*(\[\[.*?\]\]);", src).group(1)
    standoffs = {(float(a), float(b)) for a, b in re.findall(r"\[(\d+),\s*(\d+)\]", listed)}
    holes = {(parts[r]["x"] - 100, parts[r]["y"] - 60) for r in ("H1", "H2", "H3", "H4")}
    check("Enclosure", "Standoffs line up with the PCB mounting holes", standoffs == holes,
          f"source {sorted(standoffs)}")
    x, y = (float(v) for v in re.search(r"swX = bx\(([\d.]+)\), swY = by\(([\d.]+)\)", src).groups())
    sw = (parts["SW4"]["x"] - 100, parts["SW4"]["y"] - 60)
    check("Enclosure", "Tamper post sits over SW4", math.dist((x, y), sw) < 0.1, f"post {x}, {y}; SW4 {sw[0]:g}, {sw[1]:g}")


def report():
    failed = sum(not r[2] for r in RESULTS)
    lines = ["# Automated check results", "",
             "Generated by `python verification/verify.py --report verification/RESULTS.md`.", "",
             f"**{len(RESULTS) - failed} passed, {failed} failed.** KiCad ERC and DRC are not part of this run.",
             "", "| Area | Check | Result | Detail |", "|---|---|---|---|"]
    lines += [f"| {g} | {n} | {'PASS' if ok else '**FAIL**'} | {d.replace('|', '/')} |" for g, n, ok, d in RESULTS]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--report", help="write a Markdown report to this file")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    board, parts = load()
    check_fabrication(parts)
    check_nets(parts)
    check_maths(parts)
    check_gerbers(board, parts)
    check_enclosure(parts)
    for group, name, ok, detail in RESULTS:
        print(f"{'PASS' if ok else 'FAIL'}  {group:<10} {name}" + ("" if ok else f"  -> {detail}"))
    failed = sum(not r[2] for r in RESULTS)
    print(f"\n{len(RESULTS) - failed} passed, {failed} failed")
    if args.report:
        with open(args.report, "w", encoding="utf-8", newline="\n") as f:
            f.write(report())
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
