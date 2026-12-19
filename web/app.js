const $ = (id) => document.getElementById(id);
const demo = { type: "status", state: "disarmed", vbat: 3.95, reed: 0, tamper: 0, acc: 0, siren: 0 };
const history = [];
let live = false;
const started = Date.now();

function render(s) {
  $("state").textContent = s.state[0].toUpperCase() + s.state.slice(1);
  const card = $("stateCard");
  card.dataset.state = s.state;
  for (const key of ["reed", "tamper", "acc", "siren"]) card.dataset[key] = s[key] ? 1 : 0;
  $("reed").textContent = s.reed ? "open" : "closed";
  $("acc").textContent = s.acc ? "impact" : "quiet";
  $("tamper").textContent = s.tamper ? "open" : "closed";
  $("siren").textContent = s.siren ? "sounding" : "off";
  $("vbat").textContent = `${s.vbat.toFixed(2)} V`;
}

function plot(volts) {
  history.push(volts);
  if (history.length > 60) history.shift();
  const points = history.map((v, i) => {
    const y = 96 - (Math.min(4.2, Math.max(3, v)) - 3) / 1.2 * 88;
    return `${32 + i * (284 / 59)},${y.toFixed(1)}`;
  });
  $("line").setAttribute("points", points.join(" "));
}

function log(text, t) {
  const li = document.createElement("li");
  li.textContent = `${(t / 1000).toFixed(1).padStart(7)} s  ${text}`;
  $("log").prepend(li);
  while ($("log").children.length > 100) $("log").lastChild.remove();
}

function handle(msg) {
  if (!msg) return;
  if (msg.type === "status") { render(msg); plot(msg.vbat); }
  else if (msg.type === "event") log(msg.event.replace("_", " "), msg.t || 0);
  else log(`board connected, firmware ${msg.fw}, protocol ${msg.proto}`, 0);
}

// Simulated behaviour: what the firmware is expected to do.
function demoAction(action) {
  const emit = (event) => handle({ type: "event", t: Date.now() - started, event });
  emit(action);
  if (action === "arm" && demo.state === "disarmed") demo.state = "armed";
  if (action === "disarm") Object.assign(demo, { state: "disarmed", siren: 0, reed: 0, tamper: 0 });
  if (action === "shutter_open") demo.reed = 1;
  if (action === "tamper") demo.tamper = 1;
  if (action === "impact") {
    demo.acc = 1;
    setTimeout(() => { demo.acc = 0; if (!live) render(demo); }, 800);
  }
  const trips = action === "panic" || (demo.state === "armed" && ["shutter_open", "impact", "tamper"].includes(action));
  if (trips && demo.state !== "alarm") {
    Object.assign(demo, { state: "alarm", siren: 1 });
    emit("siren_on");
  }
  render(demo);
}

document.querySelectorAll("[data-demo]").forEach((b) => b.addEventListener("click", () => demoAction(b.dataset.demo)));

setInterval(() => {
  if (live) return;
  demo.vbat = Math.max(3.3, demo.vbat - (demo.siren ? 0.01 : 0.0002));
  render(demo);
  plot(demo.vbat);
}, 1000);

function setLive(on) {
  live = on;
  history.length = 0;
  $("source").textContent = on ? "Live board over USB" : "Demo, seen from inside the shop";
  $("connect").disabled = on;
  document.querySelectorAll("[data-demo]").forEach((b) => (b.disabled = on));
  if (!on) render(demo);
}

async function connect() {
  let port;
  try {
    port = await navigator.serial.requestPort();
    await port.open({ baudRate: 115200 });
  } catch (err) {
    $("serialHint").textContent = `Not connected: ${err.message}`;
    return;
  }
  setLive(true);
  $("serialHint").textContent = "Waiting for data. Unplug to return to the demo.";
  const reader = port.readable.getReader();
  const decoder = new TextDecoder();
  const feed = Core.lineBuffer((line) => handle(Core.parseLine(line)));
  try {
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      feed(decoder.decode(value, { stream: true }));
    }
  } catch (err) {
    $("serialHint").textContent = `Connection lost: ${err.message}`;
  } finally {
    reader.releaseLock();
    await port.close().catch(() => {});
    setLive(false);
  }
}

if ("serial" in navigator) $("connect").addEventListener("click", connect);
else {
  $("connect").disabled = true;
  $("serialHint").textContent = "USB connection needs Chrome or Edge on a computer.";
}

function calc() {
  const capacityMah = Number($("cap").value);
  const receiverMa = Number($("rx").value);
  $("capOut").textContent = `${capacityMah} mAh`;
  $("rxOut").textContent = `${receiverMa.toFixed(1)} mA`;
  $("days").textContent = `${Math.round(Core.batteryDays({ capacityMah, receiverMa }))} days`;
  const share = receiverMa / (receiverMa + 0.33 + 0.12) * 100;
  $("rxShare").setAttribute("width", share.toFixed(1));
  $("shareText").textContent = `The receiver takes ${Math.round(share)} % of the standby current`;
}
["cap", "rx"].forEach((id) => $(id).addEventListener("input", calc));

calc();
render(demo);
plot(demo.vbat);
