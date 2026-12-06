// Buttons a wolt offers: the last line `buttons: a | b` becomes choices, and is taken off the words.
//   node --test web/tests/asks.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { splitAsk, askState } from "../src/asks.js";

test("the last line offers the choices and leaves the words", () => {
  assert.deepEqual(splitAsk("The fix is ready.\n\nbuttons: merge deploy | show me first | wait\n"),
    { text: "The fix is ready.", options: ["merge deploy", "show me first", "wait"] });
  assert.deepEqual(splitAsk("Buttons:  yes |no"), { text: "", options: ["yes", "no"] });
});

test("only the last line counts, and ordinary words stay ordinary", () => {
  for (const t of ["buttons: a | b\nand then more words", "no buttons here", "he said buttons: are nice", ""])
    assert.deepEqual(splitAsk(t), { text: t, options: [] });
  assert.deepEqual(splitAsk(undefined), { text: "", options: [] });
});

test("a line that is not short plain choices stays text", () => {
  for (const line of ["buttons: a | b | c | d | e", "buttons: a | | b", "buttons: " + "x".repeat(41), "buttons: [link](x) | b", "buttons: `rm` | b", "buttons: same | Same", "buttons: <b>x</b>"])
    assert.deepEqual(splitAsk("words\n" + line), { text: "words\n" + line, options: [] });
});

test("what became of the ask is the first thing you said after it", () => {
  const o = ["merge deploy", "wait"];
  assert.deepEqual(askState(o, []), { open: true, picked: "" });
  assert.deepEqual(askState(o, ["Merge deploy "]), { open: false, picked: "merge deploy" });
  assert.deepEqual(askState(o, ["something else", "wait"]), { open: false, picked: "" });
});
