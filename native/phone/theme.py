"""A wolt's look for the Lodge page: read a theme file, keep only token overrides that are safe, report the rest.

The file is text a wolt wrote and the owner's page will show it, so nothing of it reaches the page as written:
each line must be `name: value` with a name from the page's own list (theme-tokens.json, built from @theme in
web/src/index.css) and a value of that name's kind; the value is parsed and written out again. What comes out is
only {"--name": "value"} pairs. Anything else is dropped and reported by line number and reason, never by its text
(the file could be a link to something private). Any failure means the default look. Standard library only.

    python3 theme.py --check FILE --tokens path/to/theme-tokens.json
"""

import json
import os
import re
import stat
import sys
from pathlib import Path

MAX_BYTES = 16 * 1024
MAX_LINES = 200

# The pairs a theme may not make unreadable: (text, background, least contrast). "#ffffff" is the send button's icon.
FLOOR = [("color-ink", "color-paper", 4.5), ("color-ink", "color-panel", 4.5), ("color-dim", "color-paper", 3.0),
         ("color-ink-soft", "color-paper", 3.0), ("#ffffff", "color-acc", 3.0)]
OPAQUE = {name for pair in FLOOR for name in pair[:2] if name.startswith("color-")}

LINE = re.compile(r"([a-z][a-z0-9-]{0,47})[ \t]*:[ \t]*(\S(?:.*\S)?)")
HEX = re.compile(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})")
PX = re.compile(r"(\d{1,3})(\.\d)?px")
PRINTABLE = re.compile(r"[\x20-\x7e\t]*")


class ThemeError(Exception):
    """Why a theme file gives the default look. Its message is always one of ours, never the file's text."""


def load_tokens(path):
    """The allow-list: {name: {"kind", "min", "max"}} for the kinds this parser knows. Raises if the file is not one."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    kinds, out = data["kinds"], {}
    for name, t in data["tokens"].items():
        kind = t["kind"]
        if kind == "color":
            out[name] = {"kind": "color", "default": t["default"].lower()}
        elif kind in ("text", "radius"):
            out[name] = {"kind": kind, "min": float(kinds[kind]["min"]), "max": float(kinds[kind]["max"]), "default": t["default"]}
    return out


def _value(kind, raw, token):
    """The value written out again from its parts, or None."""
    if kind == "color":
        m = HEX.fullmatch(raw)
        return "#" + m.group(1).lower() if m else None
    m = PX.fullmatch(raw)
    if not m:
        return None
    n = float(m.group(1) + (m.group(2) or ""))
    return f"{n:g}px" if token["min"] <= n <= token["max"] else None


def _rgba(hexcolor):
    h = hexcolor.lstrip("#")
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h)
    h = h + "ff" if len(h) == 6 else h
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4, 6))


def _luminance(hexcolor):
    def chan(c):
        c = c / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b, _ = _rgba(hexcolor)
    return 0.2126 * chan(r) + 0.7152 * chan(g) + 0.0722 * chan(b)


def contrast(a, b):
    la, lb = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def parse(text, tokens):
    """Theme text -> {"vars": {"--name": value}, "dropped": [{"line": n, "why": reason}]}. Never echoes the text."""
    dropped, kept = [], {}  # kept: name -> (line, value)
    lines = text.split("\n")
    if len(lines) > MAX_LINES:
        dropped.append({"line": MAX_LINES + 1, "why": f"only the first {MAX_LINES} lines are read"})
        lines = lines[:MAX_LINES]
    for i, line in enumerate(lines, 1):
        line = line.removesuffix("\r").strip(" \t")
        if not line or line.startswith("#"):
            continue
        if not PRINTABLE.fullmatch(line):
            dropped.append({"line": i, "why": "only plain ASCII text is allowed"})
            continue
        m = LINE.fullmatch(line)
        if not m:
            dropped.append({"line": i, "why": "not a 'name: value' line"})
            continue
        name, raw = m.groups()
        token = tokens.get(name)
        if not token:
            dropped.append({"line": i, "why": "not a name a theme may change"})
            continue
        value = _value(token["kind"], raw, token)
        if value is None:
            why = {"color": "a colour must be #rgb, #rgba, #rrggbb or #rrggbbaa",
                   "text": f"a type size must be px from {token.get('min', 0):g} to {token.get('max', 0):g}",
                   "radius": f"a radius must be px from {token.get('min', 0):g} to {token.get('max', 0):g}"}[token["kind"]]
            dropped.append({"line": i, "why": why})
            continue
        if name in OPAQUE and _rgba(value)[3] != 255:
            dropped.append({"line": i, "why": "this colour must be opaque"})
            continue
        if name in kept:
            dropped.append({"line": kept[name][0], "why": f"replaced by line {i}"})
        kept[name] = (i, value)
    # the contrast floor: a pair that reads badly drops the overrides it is made of, until every pair reads
    while True:
        look = {n: t["default"] for n, t in tokens.items() if t["kind"] == "color"} | {n: v for n, (_, v) in kept.items()}
        bad = [(fg, bg, need) for fg, bg, need in FLOOR
               if (fg.startswith("#") or fg in look) and bg in look
               and contrast(fg if fg.startswith("#") else look[fg], look[bg]) < need]
        culprits = {n for fg, bg, _ in bad for n in (fg, bg) if n in kept}
        if not culprits:
            break
        for n in sorted(culprits):
            dropped.append({"line": kept.pop(n)[0], "why": "too little contrast: text would be hard to read"})
    dropped.sort(key=lambda d: d["line"])
    return {"vars": {f"--{n}": v for n, (_, v) in sorted(kept.items())}, "dropped": dropped}


def read(path, folder):
    """The theme file's text, or raises ThemeError(reason). Only a regular file inside `folder`, never through a link."""
    path, folder = Path(path), Path(folder)
    real_dir = Path(os.path.realpath(path.parent))
    if real_dir != Path(os.path.realpath(folder)) and Path(os.path.realpath(folder)) not in real_dir.parents:
        raise ThemeError("the theme file is not in the wolt's own folder")
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))
    except FileNotFoundError:
        raise ThemeError("no theme file") from None
    except OSError:
        raise ThemeError("the theme file can't be opened (links are not followed)") from None
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise ThemeError("the theme file is not a plain file")
        if st.st_size > MAX_BYTES:
            raise ThemeError(f"the theme file is over {MAX_BYTES // 1024} KB")
        data = os.read(fd, MAX_BYTES + 1)
    finally:
        os.close(fd)
    if len(data) > MAX_BYTES:
        raise ThemeError(f"the theme file is over {MAX_BYTES // 1024} KB")
    if b"\0" in data:
        raise ThemeError("the theme file is not text")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise ThemeError("the theme file is not UTF-8 text") from None


def theme(path, folder, tokens_path):
    """What the connector calls: never raises; any failure is the default look plus one reason."""
    try:
        return parse(read(path, folder), load_tokens(tokens_path))
    except ThemeError as e:
        return {"vars": {}, "dropped": [{"line": 0, "why": str(e)}]}
    except Exception:
        return {"vars": {}, "dropped": [{"line": 0, "why": "the theme could not be read"}]}


def main(argv):
    if len(argv) != 5 or argv[1] != "--check" or argv[3] != "--tokens":
        print(__doc__.strip().splitlines()[-1].strip(), file=sys.stderr)
        return 2
    file = Path(argv[2])
    out = theme(file, file.parent, argv[4])
    for name, value in out["vars"].items():
        print(f"ok      {name[2:]}: {value}")
    for d in out["dropped"]:
        print(f"dropped line {d['line']}: {d['why']}")
    return 0 if not out["dropped"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
