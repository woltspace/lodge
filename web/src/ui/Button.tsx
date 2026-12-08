// Buttons with the kit's press (Press.tsx). IconButton: an icon alone, so it must say what it does (`label` becomes
// its aria-label and tooltip). Button: words, `main` filled for the one most people want. See ui/README.md.
import type { ReactNode } from "react";
import { Press, type PressProps } from "./Press";

const ICON = { sm: "w-8 h-8", md: "w-10 h-10" } as const;

export function IconButton({ label, icon, size = "sm", tone = "plain", round, className = "", ...rest }: Omit<PressProps, "children" | "aria-label"> & {
  label: string; icon: ReactNode; size?: keyof typeof ICON;
  tone?: "plain" | "accent";  // plain: quiet until hovered; accent: filled, for the one action that matters here
  round?: boolean;
}) {
  const look = tone === "accent" ? "bg-acc text-white border-acc" : "bg-transparent text-dim border-transparent hover:text-ink";
  return <Press aria-label={label} title={rest.title ?? label} {...rest}
    className={`${ICON[size]} grid place-items-center flex-none border ${round ? "rounded-full" : "rounded-control"} cursor-pointer disabled:opacity-40 disabled:cursor-default ${look} ${className}`}>{icon}</Press>;
}

export function Button({ main, icon, children, className = "", ...rest }: Omit<PressProps, "children"> & { main?: boolean; icon?: ReactNode; children: ReactNode }) {
  return <Press {...rest}
    className={`inline-flex items-center justify-center gap-1.5 h-10 px-4 rounded-full border font-mono text-ui font-semibold cursor-pointer disabled:opacity-50 disabled:cursor-default ${main ? "bg-acc border-acc text-white" : "bg-white border-line text-ink hover:border-acc"} ${className}`}>{icon}{children}</Press>;
}
