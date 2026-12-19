const test = require("node:test");
const assert = require("node:assert");
const { parseLine, lineBuffer, batteryDays } = require("./core.js");

test("accepts the documented messages", () => {
  const fs = require("node:fs");
  const doc = fs.readFileSync(`${__dirname}/../docs/interface-protocol.md`, "utf8");
  const examples = doc.split("\n").filter((l) => l.startsWith('{"type"'));
  assert.strictEqual(examples.length, 3);
  examples.forEach((l) => assert.ok(parseLine(l), l));
});

test("ignores debug prints and bad input", () => {
  for (const line of ["boot ok", "{broken", '{"type":"event","event":"nope"}',
    '{"type":"status","state":"armed","vbat":"3.9"}']) {
    assert.strictEqual(parseLine(line), null, line);
  }
});

test("joins lines split across chunks", () => {
  const got = [];
  const feed = lineBuffer((l) => got.push(l));
  feed("ab");
  feed("c\nde");
  feed("f\n");
  assert.deepStrictEqual(got, ["abc", "def"]);
});

test("power model matches the documented 19 days", () => {
  assert.strictEqual(Math.round(batteryDays({ capacityMah: 2500, receiverMa: 5 })), 19);
});
