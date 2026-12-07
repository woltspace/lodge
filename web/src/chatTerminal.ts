import type { Msg } from "./room";

// Only link to the terminal for the session currently bound to this one-wolt chat.
export function chatTerminal(list: Msg[], wolt: string): string | undefined {
  const selected = list.filter((m) => m.meta?.session).at(-1)?.meta?.session;
  const candidates = [...list].reverse().filter((m) => m.wolt === wolt && m.terminal);
  for (const m of candidates) {
    try {
      const url = new URL(m.terminal!);
      if (url.protocol !== "https:") continue;
      const session = url.searchParams.get("session");
      if (!session || (selected && session !== selected)) continue;
      return url.href;
    } catch { /* malformed terminal URLs are not links */ }
  }
  return undefined;
}
