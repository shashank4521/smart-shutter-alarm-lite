"""Minimal reader for .kicad_pcb files (standard library only)."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PCB = ROOT / "hardware" / "kicad" / "smart_shutter.kicad_pcb"
TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|[()]|[^\s()"]+')


def parse(text):
    stack = [[]]
    for tok in TOKEN.findall(text):
        if tok == "(":
            stack.append([])
        elif tok == ")":
            node = stack.pop()
            stack[-1].append(node)
        else:
            stack[-1].append(tok[1:-1] if tok.startswith('"') else tok)
    return stack[0][0]


def kids(node, name):
    return [c for c in node if isinstance(c, list) and c and c[0] == name]


def kid(node, name):
    found = kids(node, name)
    return found[0] if found else None


def load(path=PCB):
    board = parse(Path(path).read_text(encoding="utf-8"))
    names = {n[1]: n[2] for n in kids(board, "net") if len(n) > 2}
    parts = {}
    for fp in kids(board, "footprint"):
        props = {p[1]: p[2] for p in kids(fp, "property") if len(p) > 2}
        at = kid(fp, "at")
        pads = {}
        for pad in kids(fp, "pad"):
            net = kid(pad, "net")
            if not pad[1]:
                continue
            label = ""
            if net:
                label = net[2] if len(net) > 2 else names.get(net[1], net[1])
            func = kid(pad, "pinfunction")
            pads.setdefault(pad[1], (label, func[1] if func else ""))
        parts[props.get("Reference", "?")] = {
            "value": props.get("Value", ""),
            "footprint": fp[1].split(":")[-1],
            "lcsc": props.get("LCSC") or props.get("LCSC Part #") or "",
            "x": float(at[1]),
            "y": float(at[2]),
            "rot": float(at[3]) if len(at) > 3 else 0.0,
            "pads": pads,
            "props": props,
        }
    return board, parts
