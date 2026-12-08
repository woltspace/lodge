# ui: the phone's shared pieces

Start here before writing a new card, sheet or list. One look, used everywhere.

- **Tokens**: colours live in `index.css` `@theme` (`paper`, `panel`, `line`, `ink`, `dim`, `acc`, `go`). Use the
  Tailwind names (`bg-paper`, `text-dim`, `border-line`) or `var(--color-*)`, never a new hex for the same idea.
- **Motion**: `motionStyle.ts` holds the springs and timings; presses go through `GentleButton` (Motion's `whileTap`,
  off with reduced motion). New motion: add a named value there, then use it.
- **Pieces** (`parts.tsx`): `Section` (caps heading + aside), `Chip` (pill), `Action` / `Actions` (the button row on a
  card), `Dot` + `DOT` (state colours: working, waiting, resting, awake, off), `Row` (a list line).
- **Sheet** (`Sheet.tsx`): the bottom sheet that opens at half height (`size="tall"` for a long list or a form),
  follows your finger up to tall and down to close; a centred dialog on a wide screen (`width`, default 560). Leave
  `head` out for just the grabber. Swipe, scrim and the slide-out live here: don't hand-write another sheet.
- **Press** (`Press.tsx`): the one press feel, agreed with astre (motionStyle.ts `pressScale` + `spring`, off with
  reduced motion). A `motion.button` that passes everything through (props, ref, disabled, accessible name);
  `press="none"` for a button that must not move (a drag handle, a list row). `GentleButton` is the same feel.
- **Buttons** (`Button.tsx`): `IconButton` (an icon alone; `label` is required and becomes its aria-label and
  tooltip; `size` sm/md, `tone` plain/accent, `round`) and `Button` (words; `main` is filled). Both press with `Press`.
- **Pill** (`Pill.tsx`): a pill you press (a filter, a hat, a choice), lit when `on`; presses with `Press`. `Chip` is the one that does nothing.
- **Switch** (`Switch.tsx`): two to four ways of seeing one thing (chat · terminal). One is always on; arrow keys move it.
- **What presses and what stays still**: buttons that do something (IconButton, Button, Pill) press with `Press`;
  `Action` presses with `GentleButton` (the same feel) until it moves onto `Press`. Switch segments and Tabs stay still on purpose: they choose a view, and the change of view is the feedback.
- **Tabs** (`Tabs.tsx`): a row of tabs inside a panel (Info · Pages · Files). Not dockview, which is for the desk's
  own tabs. Arrow keys move; optional `count`.
- **Face** (`Face.tsx`): a wolt's sprite or a person's avatar, round, pixel-crisp; `size` xs/sm/md/lg, optional
  `ring` colour and state dot. Pass the picture in (`woltFace` / `personAvatar`).
- **The wolt card** (`Profile.tsx`) is built from these. Tap a wolt anywhere (map, strip, Home, Wolts, a face in a
  chat) and this one card opens.
