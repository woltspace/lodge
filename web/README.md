# The Lodge page: how it is built

Read this before changing anything in `web/`. It says what the page is made of, why each library is here, and the
few rules that keep one look and one way of doing things. When a change adds a library, a token, a kit piece or a
rule, it updates this file in the same pull request.

## What it is made of

| Library | What it does here | Why this one |
|---|---|---|
| React 19 + TypeScript 7 | every screen | plain function components and hooks; no class components, no state library |
| Vite 8 | dev server and build | `npm run build` is `tsc --noEmit && vite build` |
| Tailwind CSS 4 | all styling, tokens in `src/index.css` `@theme` | utility classes next to the markup, one token file |
| `dockview-react` | the dock on a wide screen: tabs, drag to reorder, split, resize, saved layout | none of that is hand-written; a tab is a hollow frame that anything can fill |
| `cmdk` | the ⌘K palette in the dock | filtering, keys, focus and screen-reader names come with it |
| `motion` | the press feel and message hand-off | springs with reduced-motion support; tuned in one file, `src/motionStyle.ts` |
| `@radix-ui/react-popover` | the dock's popovers; use it for any new popover | focus handling and placement done properly |
| `lucide-react` | icons | one icon set |
| `pixi.js` + `pixi-viewport` | the lodge map | a canvas scene with pan and zoom |
| `pdfjs-dist` | PDF files opened in a chat | loaded only when a PDF is opened |

Rules for adding one:

- Prefer a maintained library to hand-written behaviour for anything with real depth (drag and drop, virtual lists,
  focus traps, gestures). Hand-write only what is small and ours, and say why in the pull request.
- One library per job. Do not add a second thing that overlaps one already here (for example a second panel or
  split library beside dockview).
- Load heavy pieces lazily (`lazy(() => import(...))`), as the dock and the PDF viewer are.
- No terminal emulator in the page: a wolt's terminal is the lodge's own page, framed or linked.
- Several versions are pinned exactly in `package.json` (dockview, cmdk, the popover, pdf.js). That is on purpose:
  bump one deliberately, in its own change, and look at the screens that use it.

## Layouts

`src/App.tsx` picks one layout. Nothing else decides this. A piece may adapt to the width it is given (the sheet
becomes a centred dialog on a wide screen), but it never picks the layout.

| When | Layout |
|---|---|
| the address has `#page=ID` | that page alone, any width |
| 1100px or wider | the dock (`src/Dock.tsx`): chat list, tabs, a side per chat |
| 900 to 1099px | rail, chat list, chat tabs, one chat; what a wolt shows opens as a sheet |
| under 900px | the phone: list or chat, one at a time; sheets; the menu; the map as an overlay |

The page only serves a lodge: one owner and their wolts. There is no shared-room mode.

## Talking to the lodge

- `src/room.ts` is the one door: `useRoom()` for state and messages, `send()` / `say()` for requests, on top of
  `call()` in `src/relay.ts`, which knows how the page reaches its lodge. New code goes through these. Some older
  components still call `fetch()` directly; they are being moved, so do not copy them.
- Sending is safe to repeat: every message carries a client id (`cid`) and the room answers with the first copy.
- What must survive a reload goes in `localStorage`, read through a `try`, with a sane default when it is missing
  or malformed. Name a new key `lodge-<thing>` (lower case, hyphens). Older keys with other spellings keep their
  names, so nobody loses what they saved. Nothing that matters for delivery lives only on the device.

## Look: tokens

Colours, type sizes, radii, shadows and layers are named in `src/index.css` `@theme` and used through Tailwind
(`bg-paper`, `text-dim`, `border-line`). Do not write a new hex, pixel size or z-index for an idea that already has
a name; add a token when a new idea appears. Colours that are data stay literal: a wolt's or a thread's own colour,
sprites, the map and sky art.

<!-- The token table is filled in by the change that introduces the full token set. -->

## Look: the kit

Shared pieces live in `src/ui/`; `src/ui/README.md` lists each one. Start there before writing a sheet, a button, a
pill, a switch, a tab row or a face.

- One bottom sheet (`Sheet`). Do not hand-write another.
- Buttons that do something press with `Press` (the one press feel). An icon-only button must carry a label.
  A switch and a tab row stay still on purpose: the change of view is the feedback.
- A wolt's or a person's picture is a `Face`. Do not hand-roll a round pixel image.
- Motion values are named in `src/motionStyle.ts`. Motion never carries meaning on its own, and everything works
  with reduced motion.

## Behaviour and look stay apart

A change to the look must not be able to break sending, sign-in, history or notifications. Keep delivery state out
of animation callbacks, and keep anything a theme may override to colours, type, radii and shadows.

## Tests

    cd web
    npm ci
    npm run build
    node --test tests/*.test.mjs

- `tests/*.test.mjs` are `node:test` logic tests. Put logic worth testing in a plain module and test it there.
- A change that should not alter what people see says how that was checked: build the branch and its base, serve
  both with the same made-up lodge state, and compare screenshots at phone, medium and wide widths.
- A test never writes to a real lodge: no sending, no session changes, no saved pages.

## The built page

`dist/` at the top of the repo is the built page the installer ships. Feature pull requests leave it alone; it is
rebuilt in the change that cuts a release, from the commit being released.

A trial on a running lodge is not a release: build locally and copy the build into that lodge's served folder, after
backing up what was there. It never touches `dist/` in the repo.
