// Protocol parsing, device state and the power model. No DOM, so Node can test it.
(function (root) {
  const STATES = ["disarmed", "armed", "alarm"];
  const EVENTS = ["arm", "disarm", "panic", "shutter_open", "impact", "tamper", "siren_on", "siren_off"];

  function parseLine(line) {
    const text = String(line).trim();
    if (!text.startsWith("{")) return null;
    let m;
    try { m = JSON.parse(text); } catch { return null; }
    if (m.type === "hello") return Number.isInteger(m.proto) ? m : null;
    if (m.type === "status") return STATES.includes(m.state) && Number.isFinite(m.vbat) ? m : null;
    if (m.type === "event") return EVENTS.includes(m.event) ? m : null;
    return null;
  }

  // Splits a byte stream into lines, holding any unfinished tail.
  function lineBuffer(onLine) {
    let tail = "";
    return (chunk) => {
      const parts = (tail + chunk).split("\n");
      tail = parts.pop().slice(-4096);
      parts.forEach(onLine);
    };
  }

  // Same model as docs/how-it-works.md section 10.
  function batteryDays({ capacityMah, receiverMa, pullupMa = 0.33, restMa = 0.12, usable = 1 }) {
    return (capacityMah * usable) / (receiverMa + pullupMa + restMa) / 24;
  }

  const api = { parseLine, lineBuffer, batteryDays };
  if (typeof module !== "undefined") module.exports = api;
  else root.Core = api;
})(this);
