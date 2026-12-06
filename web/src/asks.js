// Buttons a wolt offers under its words. It ends its message with one line:
//   buttons: merge deploy | show me first | wait
// or, to say under each choice what it does, with a list:
//   buttons:
//   - merge deploy: goes to main and onto your lodge
//   - wait: nothing changes
// The lines are taken off the words shown, and each choice becomes a button that says exactly its own words for you
// (never the note under it). With "form:" in place of "buttons:" the list becomes boxes to tick and one Send, which
// says the ticked choices in one message, joined by ", " (so a form's choice has no comma, and there can be up to 8). A choice is short plain words only; anything else (too many, too long, empty) and the
// lines stay ordinary text.
const LINE = /(?:^|\n)[ \t]*buttons:[ \t]*([^\n]+?)[ \t]*$/i;
const LIST = /(?:^|\n)[ \t]*(buttons|form):[ \t]*((?:\n[ \t]*[-*][ \t]+[^\n]+)+)$/i;
const plain = (o) => !/[`*_<>\[\]]/.test(o);
const none = (text) => ({ text: text || "", options: [], notes: [], form: false });

export function splitAsk(text) {
  const s = String(text || "").replace(/\s+$/, "");
  const list = LIST.exec(s), found = list || LINE.exec(s);
  if (!found) return none(text);
  const form = !!list && list[1].toLowerCase() === "form";
  const rows = list ? list[2].split("\n").filter((l) => l.trim()).map((l) => l.replace(/^[ \t]*[-*][ \t]+/, "").trim())
    : found[1].split("|").map((o) => o.trim());
  // in a list, the words before the first ": " are the choice and the rest is the note under it
  const cut = rows.map((r) => { const at = list ? r.indexOf(": ") : -1; return at < 0 ? [r, ""] : [r.slice(0, at).trim(), r.slice(at + 2).trim()]; });
  const options = cut.map((c) => c[0]), notes = cut.map((c) => c[1]);
  const ok = options.length >= 1 && options.length <= (form ? 8 : 4) && options.every((o) => o && o.length <= 40 && plain(o) && !(form && o.includes(",")))
    && notes.every((n) => n.length <= 120 && plain(n))
    && new Set(options.map((o) => o.toLowerCase())).size === options.length;
  if (!ok) return none(text);
  return { text: s.slice(0, found.index).replace(/\s+$/, ""), options, notes, form };
}

// What became of the ask: the first thing you said after it in that chat. One of its choices: that one is picked.
// For a form: every part of what you said (between commas) is one of its choices, then those are ticked.
// Anything else: answered in your own words. Nothing yet: still open.
export function askState(options, laterMine, form = false) {
  if (!laterMine.length) return { open: true, picked: "", ticked: [] };
  const first = String(laterMine[0] || "").trim().toLowerCase();
  const find = (w) => options.find((o) => o.toLowerCase() === w.trim());
  if (!form) { const one = find(first) || ""; return { open: false, picked: one, ticked: one ? [one] : [] }; }
  const parts = first.split(","), got = parts.map(find);
  return { open: false, picked: "", ticked: got.every(Boolean) ? options.filter((o) => got.includes(o)) : [] };
}
