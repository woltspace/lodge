// A lodge phone's apps: the lodge's apps as a sheet (a tapped one opens in its own tab).
import { IconButton } from "./ui/Button";
import { useEffect, useState, type ReactNode } from "react";
import { X } from "lucide-react";
import { Sheet } from "./ui/Sheet";

// the apps sheet on the kit's Sheet, as it always looked: as tall as its list, a title and a ✕ on top
function AppsFrame({ label, title, onClose, children }: { label: string; title: string; onClose: () => void; children: ReactNode }) {
  return <Sheet label={label} onClose={onClose} z="var(--z-index-sheet)" size="fit" bare still>{() => <>
      <div className="flex-none px-4 pt-2">
        <div className="w-10 h-[5px] rounded-full bg-line mx-auto mb-1" />
        <div className="flex items-center">
          <b className="flex-1 font-mono text-ui text-dim tracking-wide">{title}</b>
          <IconButton press="none" label="Close" size="md" icon={<X size={18} />} onClick={onClose} />
        </div>
      </div>
      <div className="flex-1 min-h-0 overflow-y-auto px-4 pb-[calc(16px+env(safe-area-inset-bottom))]">{children}</div>
    </>}</Sheet>;
}

export type LodgeApp = { name: string; description: string; emoji: string; keeper: string; running: boolean; url: string };

export function AppsSheet({ onOpen, onClose }: { onOpen: (a: LodgeApp) => void; onClose: () => void }) {
  const [list, setList] = useState<LodgeApp[] | null>(null), [err, setErr] = useState(false);
  useEffect(() => {
    let on = true;
    fetch("/api/apps").then((r) => r.ok ? r.json() : Promise.reject()).then((d) => { if (on) setList(d.apps || []); }).catch(() => { if (on) setErr(true); });
    return () => { on = false; };
  }, []);
  return <AppsFrame label="Apps" title="LODGE · APPS" onClose={onClose}>
    {err ? <p className="text-ui text-dim">The lodge isn't answering.</p>
      : !list ? <p className="text-ui text-dim">…</p>
      : !list.length ? <p className="text-ui text-dim">No apps on this lodge yet.</p>
      : <div className="grid grid-cols-2 gap-2.5 mt-1">{list.map((a) => <button key={a.name} type="button" disabled={!a.url} onClick={() => onOpen(a)}
        className="flex flex-col items-start gap-1 p-3 rounded-2xl border border-line bg-white text-left cursor-pointer active:scale-[.97] transition-transform disabled:opacity-45 disabled:cursor-default">
        <span className="flex items-center gap-1.5 w-full"><span className="text-[22px] leading-none">{a.emoji || "🧩"}</span>
          {!a.running && <span className="ml-auto text-label font-mono text-dim border border-line rounded px-1">off</span>}</span>
        <b className="font-mono text-ui-lg truncate w-full">{a.name}</b>
        <span className="text-small text-dim leading-snug line-clamp-2">{a.description || (a.keeper ? a.keeper + "'s app" : "")}</span>
      </button>)}</div>}
  </AppsFrame>;
}
