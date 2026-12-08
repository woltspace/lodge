// A row of tabs inside a panel (Info · Pages · Files, a side's Site · pages). Not dockview: that is for tabs of the
// whole desk. Arrow keys move between tabs; the panel under it is the caller's (give it id `${id}-panel`). See ui/README.md.
// A tab can carry an `icon` before its words, and a `closable` one gets its own × (`onClose`), shown on the open tab
// and on hover. A row longer than its place scrolls sideways.
import { useRef, type KeyboardEvent, type ReactNode } from "react";
import { X } from "lucide-react";

export type TabItem = { key: string; label: ReactNode; count?: number; title?: string; icon?: ReactNode; closable?: boolean };

export function Tabs({ items, at, onPick, onClose, label, id, className = "" }: {
  items: TabItem[]; at: string; onPick: (key: string) => void; onClose?: (key: string) => void;
  label: string;  // what the tabs switch between, for screen readers
  id?: string; className?: string;
}) {
  const row = useRef<HTMLDivElement>(null);
  const key = (e: KeyboardEvent) => {
    const step = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
    if (!step || !items.length) return;
    e.preventDefault();
    const i = items.findIndex((t) => t.key === at), next = items[(i + step + items.length) % items.length];
    onPick(next.key);
    row.current?.querySelector<HTMLButtonElement>(`[data-key="${CSS.escape(next.key)}"]`)?.focus();
  };
  return <div ref={row} role="tablist" aria-label={label} onKeyDown={key} className={`flex items-center gap-0.5 overflow-x-auto [scrollbar-width:none] ${className}`}>
    {items.map((t) => { const on = t.key === at, x = t.closable && onClose;
      return <span key={t.key} className={`group flex-none max-w-[190px] inline-flex items-center rounded-control ${on ? "bg-white shadow-seg" : ""}`}>
        <button type="button" role="tab" aria-selected={on} data-key={t.key} title={t.title}
          aria-controls={id ? `${id}-panel` : undefined} tabIndex={on ? 0 : -1} onClick={() => onPick(t.key)}
          className={`min-w-0 inline-flex items-center gap-1.5 py-1 ${t.icon ? "pl-1" : "pl-2.5"} ${x ? "pr-1" : "pr-2.5"} border-0 bg-transparent font-mono text-small cursor-pointer ${on ? "text-ink" : "text-dim hover:text-ink"}`}>
          {t.icon}<span className="truncate">{t.label}{t.count ? ` · ${t.count}` : ""}</span></button>
        {x && <button type="button" aria-label={`Close ${typeof t.label === "string" ? t.label : t.key}`} title="Close" onClick={() => onClose(t.key)}
          className={`flex-none w-5 h-5 mr-1 grid place-items-center rounded border-0 bg-transparent text-dim cursor-pointer hover:bg-wash-strong hover:text-ink ${on ? "" : "opacity-0 group-hover:opacity-100 focus:opacity-100"}`}><X size={12} /></button>}
      </span>; })}
  </div>;
}
