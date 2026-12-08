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

test("theme-tokens.json is the @theme list (run node scripts/theme-tokens.mjs after changing a token)", async () => {
  const { themeTokens } = await import("../scripts/theme-tokens.mjs");
  const committed = JSON.parse(readFileSync(new URL("../public/theme-tokens.json", import.meta.url), "utf8"));
  assert.deepEqual(committed, themeTokens(css));
});

test("every themeable default fits its own kind", async () => {
  const { themeTokens } = await import("../scripts/theme-tokens.mjs");
  const { kinds, tokens } = themeTokens(css);
  for (const [name, t] of Object.entries(tokens)) {
    if (t.kind === "color") assert.match(t.default, /^#([0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})$/, name);
    else {
      const m = t.default.match(/^(\d+(?:\.\d)?)px$/); assert.ok(m, name);
      assert.ok(+m[1] >= kinds[t.kind].min && +m[1] <= kinds[t.kind].max, name);
    }
  }
});

test("the mixed see-through tokens render as their hex fallback", () => {
  const hex = Object.fromEntries([...theme.matchAll(/--color-([\w-]+):\s*(#[0-9a-f]+);/g)].map((m) => [m[1], m[2]]));
  const mixes = [...css.matchAll(/--color-([\w-]+):\s*color-mix\(in srgb, var\(--color-(ink|acc)\) ([\d.]+)%, transparent\);/g)];
  assert.ok(mixes.length >= 14);
  for (const [, name, base, pct] of mixes) {
    const want = hex[name]; assert.ok(want && want.length === 9, name);
    assert.equal(want.slice(0, 7), hex[base], `${name} keeps ${base}'s colour`);
    assert.equal(Math.round((+pct / 100) * 255), parseInt(want.slice(7), 16), `${name} alpha`);
  }
  const derived = css.match(/derived from ink \/ acc[\s\S]*?\n\n/)?.[0] ?? "";
  assert.deepEqual(mixes.map((m) => m[1]).sort(), [...derived.matchAll(/--color-([\w-]+):/g)].map((m) => m[1]).sort());
});
