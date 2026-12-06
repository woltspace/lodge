// Buttons a wolt offers under its words. It ends its message with one line:
//   buttons: merge deploy | show me first | wait
// The line is taken off the words shown, and each choice becomes a button that says exactly those words for you.
// A choice is short plain words only; anything else (too many, too long, empty) and the line stays ordinary text.
const LINE = /(?:^|\n)[ \t]*buttons:[ \t]*([^\n]+?)[ \t]*$/i;

export function splitAsk(text) {
  const s = String(text || "").replace(/\s+$/, "");
  const found = LINE.exec(s);
  if (!found) return { text: text || "", options: [] };
  const options = found[1].split("|").map((o) => o.trim());
  const ok = options.length >= 1 && options.length <= 4 && options.every((o) => o && o.length <= 40 && !/[`*_<>\[\]]/.test(o))
    && new Set(options.map((o) => o.toLowerCase())).size === options.length;
  if (!ok) return { text: text || "", options: [] };
  return { text: s.slice(0, found.index).replace(/\s+$/, ""), options };
}

// What became of the ask: the first thing you said after it in that chat. One of its choices: that one is picked.
// Anything else: answered in your own words. Nothing yet: still open.
export function askState(options, laterMine) {
  if (!laterMine.length) return { open: true, picked: "" };
  const first = String(laterMine[0] || "").trim().toLowerCase();
  return { open: false, picked: options.find((o) => o.toLowerCase() === first) || "" };
}
