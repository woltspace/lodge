// Builds public/theme-tokens.json from the @theme block of src/index.css: the tokens a theme file may override, their
// kind, bounds and default. The Lodge connector and the page both read this one list. Run: node scripts/theme-tokens.mjs
import { readFileSync, writeFileSync } from "node:fs";

// What a theme may change (v1). Layers, shadows and fonts are not themeable.
export const KINDS = {
  color: { grammar: "hex", note: "#rgb, #rgba, #rrggbb or #rrggbbaa" },
  text: { unit: "px", min: 9, max: 24, note: "font size in px, at most one decimal" },
  radius: { unit: "px", min: 0, max: 32, note: "corner radius in px, at most one decimal" },
};

export function themeTokens(css) {
  const theme = css.match(/@theme\s*\{([\s\S]*?)\n\}/)[1].replace(/\/\*[\s\S]*?\*\//g, "");
  const tokens = {};
  for (const [, kind, name, value] of theme.matchAll(/--(color|text|radius)-([\w-]+)\s*:\s*([^;]+);/g))
    tokens[`${kind}-${name}`] = { kind, default: value.trim() };
  return { version: 1, kinds: KINDS, tokens };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  const root = new URL("..", import.meta.url);
  const out = themeTokens(readFileSync(new URL("src/index.css", root), "utf8"));
  writeFileSync(new URL("public/theme-tokens.json", root), JSON.stringify(out, null, 1) + "\n");
  console.log(Object.keys(out.tokens).length, "themeable tokens");
}
