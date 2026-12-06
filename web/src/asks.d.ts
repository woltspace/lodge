export function splitAsk(text?: string): { text: string; options: string[]; notes: string[]; form: boolean };
export function askState(options: string[], laterMine: string[], form?: boolean): { open: boolean; picked: string; ticked: string[] };
