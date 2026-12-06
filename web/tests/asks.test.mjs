// Buttons a wolt offers: the last line `buttons: a | b` becomes choices, and is taken off the words.
//   node --test web/tests/asks.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { splitAsk, askState } from "../src/asks.js";

test("the last line offers the choices and leaves the words", () => {
  assert.deepEqual(splitAsk("The fix is ready.\n\nbuttons: merge deploy | show me first | wait\n"),
    { text: "The fix is ready.", options: ["merge deploy", "show me first", "wait"], notes: ["", "", ""], form: false });
  assert.deepEqual(splitAsk("Buttons:  yes |no"), { text: "", options: ["yes", "no"], notes: ["", ""], form: false });
});

test("only the last line counts, and ordinary words stay ordinary", () => {
  for (const t of ["buttons: a | b\nand then more words", "no buttons here", "he said buttons: are nice", ""])
    assert.deepEqual(splitAsk(t), { text: t, options: [], notes: [], form: false });
  assert.deepEqual(splitAsk(undefined), { text: "", options: [], notes: [], form: false });
});

test("a line that is not short plain choices stays text", () => {
  for (const line of ["buttons: a | b | c | d | e", "buttons: a | | b", "buttons: " + "x".repeat(41), "buttons: [link](x) | b", "buttons: `rm` | b", "buttons: same | Same", "buttons: <b>x</b>"])
    assert.deepEqual(splitAsk("words\n" + line), { text: "words\n" + line, options: [], notes: [], form: false });
});

test("what became of the ask is the first thing you said after it", () => {
  const o = ["merge deploy", "wait"];
  assert.deepEqual(askState(o, []), { open: true, picked: "", ticked: [] });
  assert.deepEqual(askState(o, ["Merge deploy "]), { open: false, picked: "merge deploy", ticked: ["merge deploy"] });
  assert.deepEqual(askState(o, ["something else", "wait"]), { open: false, picked: "", ticked: [] });
});

test("a list at the end offers choices with a note under each", () => {
  assert.deepEqual(splitAsk("Ready.\n\nbuttons:\n- deploy on my lodge: restarts the app: a few seconds\n- wait\n* merge both:  goes to main\n"),
    { text: "Ready.", options: ["deploy on my lodge", "wait", "merge both"], notes: ["restarts the app: a few seconds", "", "goes to main"], form: false });
  assert.deepEqual(splitAsk("buttons:\n- yes: do it"), { text: "", options: ["yes"], notes: ["do it"], form: false });
});

test("a list that is not short plain choices, or not at the end, stays text", () => {
  for (const t of ["buttons:\n- a\n- b\nmore words", "buttons:\n- a: " + "x".repeat(121), "buttons:\n- a: `rm -rf`", "buttons:\n- a\n- A", "buttons:\n- 1\n- 2\n- 3\n- 4\n- 5", "buttons:\n\n- a", "buttons:"])
    assert.deepEqual(splitAsk("words\n" + t), { text: "words\n" + t, options: [], notes: [], form: false });
});

test("a form is a list of boxes to tick, said back in one message", () => {
  const f = splitAsk("Open things.\n\nform:\n- update skill: one line, no restart\n- stop broad-elm\n- native terminal: a bigger job");
  assert.deepEqual(f, { text: "Open things.", options: ["update skill", "stop broad-elm", "native terminal"], notes: ["one line, no restart", "", "a bigger job"], form: true });
  assert.equal(splitAsk("form:\n" + [1, 2, 3, 4, 5, 6, 7, 8].map((n) => "- item " + n).join("\n")).options.length, 8);
  for (const t of ["form:\n- a, b", "form: a | b", "form:\n" + [1, 2, 3, 4, 5, 6, 7, 8, 9].map((n) => "- item " + n).join("\n")])
    assert.deepEqual(splitAsk(t), { text: t, options: [], notes: [], form: false });
  const o = f.options;
  assert.deepEqual(askState(o, [], true), { open: true, picked: "", ticked: [] });
  assert.deepEqual(askState(o, ["Native terminal, update skill"], true), { open: false, picked: "", ticked: ["update skill", "native terminal"] });
  assert.deepEqual(askState(o, ["update skill, and something else"], true), { open: false, picked: "", ticked: [] });
});
