// The phone's small shared pieces. Build cards, sheets and lists from these instead of one-off classes, so a change
// of look happens here once. Colours come from the @theme tokens in index.css (paper, panel, line, ink, dim, acc, go),
// motion from motionStyle.ts (presses go through GentleButton). See ui/README.md.
import type { ReactNode } from "react";
import { GentleButton } from "../GentleButton";

// a small caps heading over a part of a card, with an optional link or note on the right
export function Section({ title, aside, children }: { title: ReactNode; aside?: ReactNode; children?: ReactNode }) {
  return <section>
    <div className="mt-4 mb-1 flex items-baseline gap-2 font-mono font-semibold text-[10.5px] tracking-[.08em] uppercase text-dim">
      <span className="flex-1">{title}</span>{aside && <span className="normal-case tracking-normal">{aside}</span>}</div>
    {children}
  </section>;
}

// a pill with an optional icon: harness, model, hat, a tag
export function Chip({ icon, children, title }: { icon?: ReactNode; children: ReactNode; title?: string }) {
  return <span title={title} className="inline-flex items-center gap-1.5 h-[26px] px-2.5 rounded-full border border-line bg-white font-mono text-[11.5px] font-semibold text-ink whitespace-nowrap">{icon}{children}</span>;
}

// a big square-ish button in a row of actions; `main` is the one most people want (filled)
export function Action({ icon, label, onClick, main, disabled }: { icon: ReactNode; label: string; onClick: () => void; main?: boolean; disabled?: boolean }) {
  return <GentleButton type="button" onClick={onClick} disabled={disabled}
    className={`flex-1 min-w-0 flex flex-col items-center gap-0.5 py-2 px-1 rounded-[14px] border font-mono text-[11.5px] font-semibold cursor-pointer disabled:opacity-50 ${main ? "bg-acc border-acc text-white" : "bg-white border-line text-ink"}`}>
    {icon}<span className="truncate max-w-full">{label}</span></GentleButton>;
}
export function Actions({ children }: { children: ReactNode }) { return <div className="flex gap-2 pt-1">{children}</div>; }

// a coloured dot for a state: working, waiting, resting, awake, off
export const DOT = { working: "var(--color-acc)", waiting: "#d9a13a", resting: "#5a6aa8", awake: "var(--color-go)", off: "#c8bba6" } as const;
export function Dot({ state, className = "" }: { state: keyof typeof DOT; className?: string }) {
  return <i aria-hidden className={`inline-block flex-none w-[9px] h-[9px] rounded-full ${className}`} style={{ background: DOT[state] }} />;
}

// one line in a list: a lead (dot, face, icon), a title, a line under it, something on the right. Tappable if onClick.
export function Row({ lead, title, line, aside, onClick }: { lead?: ReactNode; title: ReactNode; line?: ReactNode; aside?: ReactNode; onClick?: () => void }) {
  const body = <>{lead}<span className="flex-1 min-w-0">
      <span className="block truncate font-mono text-[13.5px] font-semibold">{title}</span>
      {line && <span className="block truncate text-[12px] text-dim">{line}</span>}</span>
    {aside && <span className="flex-none font-mono text-[11px] text-dim">{aside}</span>}</>;
  const cls = "w-full flex items-center gap-2.5 py-2 border-0 border-t first:border-t-0 border-line bg-transparent text-left";
  return onClick ? <button type="button" onClick={onClick} className={`${cls} cursor-pointer active:opacity-60`}>{body}</button> : <div className={cls}>{body}</div>;
}

// a number with a word under it, in a row of three
export function Stat({ n, label, color }: { n: ReactNode; label: string; color?: string }) {
  return <div className="rounded-xl border border-line bg-white px-2 py-2 text-center">
    <div className="font-mono font-bold text-[17px]" style={{ color }}>{n}</div>
    <div className="font-mono text-[10.5px] text-dim">{label}</div></div>;
}
