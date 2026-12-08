// The theme's token names: Tailwind resolves `text-x` to a colour or a font size and `shadow-x` to a shadow or a
// shadow colour, so a name may not be both. A name defined twice silently keeps the last value.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const css = readFileSync(new URL("../src/index.css", import.meta.url), "utf8");
const theme = css.match(/@theme\s*\{([\s\S]*?)\n\}/)[1].replace(/\/\*[\s\S]*?\*\//g, "");
const names = [...theme.matchAll(/(--[\w-]+)\s*:/g)].map((m) => m[1]);
const of = (ns) => new Set(names.filter((n) => n.startsWith(`--${ns}-`)).map((n) => n.slice(ns.length + 3)));

test("no token is defined twice", () => {
  const dup = names.filter((n, i) => names.indexOf(n) !== i);
  assert.deepEqual(dup, []);
});

test("no name is both a colour and a font size", () => {
  const colors = of("color");
  assert.deepEqual([...of("text")].filter((n) => colors.has(n)), []);
});

test("no name is both a colour and a shadow", () => {
  const colors = of("color");
  assert.deepEqual([...of("shadow")].filter((n) => colors.has(n)), []);
});
