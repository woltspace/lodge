# ui: the phone's shared pieces

Start here before writing a new card, sheet or list. One look, used everywhere.

- **Tokens**: colours live in `index.css` `@theme` (`paper`, `panel`, `line`, `ink`, `dim`, `acc`, `go`). Use the
  Tailwind names (`bg-paper`, `text-dim`, `border-line`) or `var(--color-*)`, never a new hex for the same idea.
- **Motion**: `motionStyle.ts` holds the springs and timings; presses go through `GentleButton` (Motion's `whileTap`,
  off with reduced motion). New motion: add a named value there, then use it.
- **Pieces** (`parts.tsx`): `Section` (caps heading + aside), `Chip` (pill), `Action` / `Actions` (the button row on a
  card), `Dot` + `DOT` (state colours: working, waiting, resting, awake, off), `Row` (a list line), `Stat`.
- **Sheet** (`Sheet.tsx`): the bottom sheet that opens at half height, follows your finger up to tall and down to
  close; a centred dialog on a wide screen.
- **The wolt card** (`Profile.tsx`) is built from these. Tap a wolt anywhere (map, strip, Home, Wolts, a face in a
  chat) and this one card opens.
