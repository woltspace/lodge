"""The theme parser (native/phone/theme.py): only safe token overrides come out, everything else is reported by line.

Run from this checkout: python -m pytest -q tests/test_theme.py  (standard library + pytest; no lodge needed)
"""

import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("theme", ROOT / "native" / "phone" / "theme.py")
theme = importlib.util.module_from_spec(spec)
spec.loader.exec_module(theme)
TOKENS_JSON = ROOT / "web" / "public" / "theme-tokens.json"
TOKENS = theme.load_tokens(TOKENS_JSON)
SECRET = "SECRET-sk_live_do_not_echo"


def parse(text):
    return theme.parse(text, TOKENS)


def reasons(out):
    return {d["line"]: d["why"] for d in out["dropped"]}


def test_allow_list_is_the_pages_list():
    page = json.loads(TOKENS_JSON.read_text())["tokens"]
    assert set(TOKENS) == {n for n, t in page.items() if t["kind"] in ("color", "text", "radius")}
    assert not any(n.startswith(("z-index", "shadow", "font")) for n in TOKENS)


def test_defaults_pass_their_own_floor():
    assert parse("") == {"vars": {}, "dropped": []}
    look = {n: t["default"] for n, t in TOKENS.items() if t["kind"] == "color"}
    for fg, bg, need in theme.FLOOR:
        assert theme.contrast(fg if fg.startswith("#") else look[fg], look[bg]) >= need


def test_good_lines_come_out_rewritten():
    out = parse("# my look\n\ncolor-acc: #2F6FD0\n  text-chat :15px  \nradius-sheet: 22.0px\ncolor-wash: #0001\r\n")
    assert out == {"vars": {"--color-acc": "#2f6fd0", "--color-wash": "#0001", "--radius-sheet": "22px", "--text-chat": "15px"},
                   "dropped": []}


@pytest.mark.parametrize("line", [
    "color-paper: #fff; background: url(https://evil.example/x)",
    "color-paper: #fff }",
    "color-paper: { color: red }",
    "color-paper: url(https://evil.example/x.png)",
    "@import url(https://evil.example/x.css);",
    "color-paper: @import 'x'",
    "color-paper: var(--color-ink)",
    "color-paper: \\23 fff",
    "color-paper: #fff /* comment */",
    "color-paper: expression(alert(1))",
    "color-paper: #fff !important",
    "color-paper: red",
    "color-paper: rgb(0 0 0)",
    "color-paper: inherit",
    "color-paper: initial",
    "color-paper: #fff extra",
    "color-paper: #ggg",
    "color-paper: #12345",
    "color-paper: #1234567",
    "color-paper:",
    "color-paper",
    ": #fff",
    "--color-paper: #fff",
    "Color-Paper: #fff",
    "color-paper = #fff",
    "body { background: red }",
    "html { --color-paper: red }",
    "</style><script>alert(1)</script>",
    "text-chat: 8px",
    "text-chat: 25px",
    "text-chat: 15",
    "text-chat: 15em",
    "text-chat: 15.25px",
    "text-chat: +15px",
    "text-chat: 1e1px",
    "text-chat: calc(10px + 5px)",
    "radius-sheet: -1px",
    "radius-sheet: 33px",
    "radius-sheet: 50%",
    "z-index-sheet: 1",
    "shadow-dialog: 0 0 0 #000",
    "font-sans: Comic Sans",
    "color-not-a-token: #fff",
])
def test_forbidden_forms_are_dropped(line):
    out = parse(line)
    assert out["vars"] == {}
    assert list(reasons(out)) == [1]


@pytest.mark.parametrize("line", [
    "color-paper: ＃fff",           # fullwidth number sign
    "color-paper： #fff",           # fullwidth colon
    "сolor-paper: #fff",            # Cyrillic es
    "color-paper: #fff​",      # zero-width space
    "color-paper: #f ff",      # no-break space
    "color-paper: #fff\x0b",        # vertical tab
    "color-paper: #fff\rcolor-ink: #fff",  # a lone carriage return inside the line
    "color-paper: #fff color-ink: #000",  # unicode line separator
])
def test_look_alikes_and_hidden_characters_are_dropped(line):
    out = parse(line)
    assert out["vars"] == {}
    assert reasons(out) == {1: "only plain ASCII text is allowed"}


def test_last_line_for_a_name_wins_and_the_first_is_reported():
    out = parse("color-acc: #111111\ncolor-acc: #2f6fd0\n")
    assert out["vars"] == {"--color-acc": "#2f6fd0"}
    assert reasons(out) == {1: "replaced by line 2"}


def test_only_the_first_200_lines_are_read():
    out = parse("\n".join(["# x"] * 200 + ["color-acc: #2f6fd0"]))
    assert out["vars"] == {}
    assert reasons(out) == {201: "only the first 200 lines are read"}


def test_reports_never_carry_the_files_text():
    lines = [f"color-paper: {SECRET}", SECRET, f"{SECRET}: #fff", f"color-acc: #fff {SECRET}", "z-index-sheet: " + SECRET]
    out = parse("\n".join(lines))
    assert SECRET not in json.dumps(out)
    assert len(out["dropped"]) == len(lines)


@pytest.mark.parametrize("text, line", [
    ("color-ink: #f5f1e8", 1),                  # ink the colour of paper
    ("color-paper: #18100a", 1),                # paper the colour of ink
    ("color-panel: #1a1410", 1),                # dark cards under dark text
    ("color-dim: #e9e1d4", 1),                  # quiet text that vanishes
    ("color-acc: #ffd9c4", 1),                  # white icon on a pale send button
])
def test_contrast_floor_drops_what_makes_text_unreadable(text, line):
    out = parse(text)
    assert out["vars"] == {}
    assert reasons(out) == {line: "too little contrast: text would be hard to read"}


def test_a_dark_theme_that_reads_well_is_kept():
    out = parse("color-paper: #16120e\ncolor-panel: #201a15\ncolor-ink: #f3ece2\ncolor-dim: #a89884\ncolor-ink-soft: #cbbca8\n")
    assert out["dropped"] == []
    assert len(out["vars"]) == 5


def test_both_sides_of_a_bad_pair_go_and_the_rest_stays():
    out = parse("color-paper: #18100a\ncolor-ink: #18100a\ncolor-acc: #2f6fd0\n")
    assert out["vars"] == {"--color-acc": "#2f6fd0"}
    assert set(reasons(out)) == {1, 2}


def test_key_colours_must_be_opaque():
    out = parse("color-paper: #f5f1e880\ncolor-wash: #18100a22")
    assert out["vars"] == {"--color-wash": "#18100a22"}
    assert reasons(out) == {1: "this colour must be opaque"}


# --- reading the file -------------------------------------------------------------------------------------------

@pytest.fixture
def wolt(tmp_path):
    folder = tmp_path / "wolts" / "rocky"
    (folder / "wolt").mkdir(parents=True)
    return folder


def run(wolt, name="lodge-theme.txt"):
    return theme.theme(wolt / "wolt" / name, wolt, TOKENS_JSON)


def test_reads_a_good_file(wolt):
    (wolt / "wolt" / "lodge-theme.txt").write_text("color-acc: #2f6fd0\n")
    assert run(wolt) == {"vars": {"--color-acc": "#2f6fd0"}, "dropped": []}


def test_missing_file_is_the_default_look(wolt):
    assert run(wolt) == {"vars": {}, "dropped": [{"line": 0, "why": "no theme file"}]}


def test_a_link_is_not_followed(wolt, tmp_path):
    private = tmp_path / "private.txt"
    private.write_text(f"color-acc: #2f6fd0\n{SECRET}\n")
    os.symlink(private, wolt / "wolt" / "lodge-theme.txt")
    out = run(wolt)
    assert out["vars"] == {} and out["dropped"][0]["line"] == 0
    assert SECRET not in json.dumps(out)


def test_a_linked_folder_is_not_followed(wolt, tmp_path):
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (elsewhere / "lodge-theme.txt").write_text("color-acc: #2f6fd0\n")
    (wolt / "wolt").rmdir()
    os.symlink(elsewhere, wolt / "wolt")
    assert run(wolt) == {"vars": {}, "dropped": [{"line": 0, "why": "the theme file is not in the wolt's own folder"}]}


def test_a_directory_is_not_a_theme(wolt):
    (wolt / "wolt" / "lodge-theme.txt").mkdir()
    assert run(wolt)["vars"] == {}


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="no named pipes here")
def test_a_named_pipe_does_not_hang(wolt):
    os.mkfifo(wolt / "wolt" / "lodge-theme.txt")
    assert run(wolt) == {"vars": {}, "dropped": [{"line": 0, "why": "the theme file is not a plain file"}]}


def test_too_big(wolt):
    (wolt / "wolt" / "lodge-theme.txt").write_text("# x\n" * (17 * 1024 // 4))
    assert run(wolt) == {"vars": {}, "dropped": [{"line": 0, "why": "the theme file is over 16 KB"}]}


@pytest.mark.parametrize("data, why", [(b"color-acc: #2f6fd0\n\0\n", "the theme file is not text"),
                                       (b"color-acc: #2f6fd0\n\xff\xfe\n", "the theme file is not UTF-8 text")])
def test_binary(wolt, data, why):
    (wolt / "wolt" / "lodge-theme.txt").write_bytes(data)
    assert run(wolt) == {"vars": {}, "dropped": [{"line": 0, "why": why}]}


def test_never_raises(wolt, tmp_path):
    (wolt / "wolt" / "lodge-theme.txt").write_text("color-acc: #2f6fd0\n")
    broken = tmp_path / "tokens.json"
    broken.write_text("{not json")
    assert theme.theme(wolt / "wolt" / "lodge-theme.txt", wolt, broken) == {"vars": {}, "dropped": [{"line": 0, "why": "the theme could not be read"}]}
    assert theme.theme(wolt / "wolt" / "lodge-theme.txt", wolt, tmp_path / "missing.json")["vars"] == {}
    assert theme.theme(None, wolt, TOKENS_JSON)["vars"] == {}


def test_checker_cli(wolt, capsys):
    f = wolt / "wolt" / "lodge-theme.txt"
    f.write_text("color-acc: #2f6fd0\nz-index-sheet: 1\n")
    assert theme.main(["theme.py", "--check", str(f), "--tokens", str(TOKENS_JSON)]) == 1
    out = capsys.readouterr().out
    assert "ok      color-acc: #2f6fd0" in out and "dropped line 2: not a name a theme may change" in out
