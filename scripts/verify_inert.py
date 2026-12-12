#!/usr/bin/env python3
"""Prove that edits only changed whitespace/line layout, not tokens.

Usage:
  verify_inert.py --base <git-rev> <file> [<file> ...]
      Compare each file at <git-rev> with the working tree.
  verify_inert.py --base <git-rev> --split <old_file> <new_file> [<new_file> ...]
      Check that the tokens of <old_file> at <git-rev> equal the combined tokens of
      the new files in the working tree, ignoring include/import/guard lines.
      Order-insensitive at the line-chunk level: it proves nothing was added,
      dropped, or edited, but not where it went. Build checks cover the rest.

Exit 0 = inert. Exit 1 = token change (details printed). Exit 2 = usage/IO error.
"""
import argparse
import io
import os
import re
import subprocess
import sys
import tokenize
from collections import Counter

C_EXT = {".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hh", ".ino", ".js", ".mjs",
         ".cjs", ".jsx", ".ts", ".tsx", ".css", ".scss", ".rs", ".go", ".swift",
         ".java", ".kt", ".m", ".sh", ".bash", ".zsh", ".html", ".htm"}

C_TOKEN = re.compile(r"""
    (?P<rawstr>R"(?P<delim>[^(\s]{0,16})\(.*?\)(?P=delim)")
  | (?P<str>"(?:\\.|[^"\\\n])*")
  | (?P<chr>'(?:\\.|[^'\\\n])*')
  | (?P<tpl>`(?:\\.|[^`\\])*`)
  | (?P<lcom>//[^\n]*)
  | (?P<bcom>/\*.*?\*/)
  | (?P<num>\.?\d(?:[\w.]|[eEpP][+-])*)
  | (?P<id>[A-Za-z_$][\w$]*)
  | (?P<op>>>>=|<<=|>>=|\.\.\.|->\*|::|->|\+\+|--|<<|>>|<=|>=|==|!=|&&|\|\||[-+*/%&|^!=<>]=|\#\#|[^\s\w])
  | (?P<ws>\s+)
""", re.S | re.X)

IMPORT_LINE = re.compile(
    r"^\s*(#\s*include\b|#\s*pragma\s+once\b|#\s*ifndef\s+\w+_H\w*\s*$|#\s*define\s+\w+_H\w*\s*$|#\s*endif\b.*_H|"
    r"import\b|from\s+\S+\s+import\b|export\s+\*|export\s*\{[^}]*\}\s*from\b|(const|let|var)\s+\w+\s*=\s*require\()"
)


def c_tokens(text, ext):
    """Tokenize C-like text, keeping preprocessor line ends (they are significant)."""
    out = []
    in_directive = False
    line_start = True
    pos = 0
    shell_like = ext in {".sh", ".bash", ".zsh"}
    if shell_like:
        text = re.sub(r"\\\n", " ", text)  # line continuations are layout
    while pos < len(text):
        m = C_TOKEN.match(text, pos)
        if not m:
            out.append(text[pos])
            pos += 1
            continue
        kind, val = m.lastgroup, m.group(0)
        if kind == "delim":
            kind = "rawstr"
        pos = m.end()
        if kind == "ws":
            if "\n" in val:
                if in_directive:
                    prev = text[: m.start()]
                    if not prev.endswith("\\"):
                        out.append("<EOL>")
                        in_directive = False
                if shell_like:
                    out.append("<NL>")
                line_start = True
            continue
        if kind == "op" and val == "\\" and in_directive:
            continue
        if line_start and kind == "op" and val == "#" and ext not in {".css", ".scss", ".html", ".htm"}:
            in_directive = True
        if kind in ("lcom", "bcom"):
            val = " ".join(val.split())  # comments may be re-wrapped
        line_start = False
        out.append(val)
    if in_directive:
        out.append("<EOL>")
    return out


def py_tokens(text):
    out = []
    try:
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            if tok.type in (tokenize.NL, tokenize.ENDMARKER):
                continue
            if tok.type == tokenize.COMMENT:
                out.append(" ".join(tok.string.split()))
            elif tok.type == tokenize.INDENT:
                out.append("<INDENT>")
            elif tok.type == tokenize.DEDENT:
                out.append("<DEDENT>")
            elif tok.type == tokenize.NEWLINE:
                out.append("<NEWLINE>")
            else:
                out.append(tok.string)
    except (tokenize.TokenError, IndentationError, SyntaxError) as e:
        raise ValueError(f"python tokenize failed: {e}")
    return out


def tokens(text, path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".py":
        return py_tokens(text)
    return c_tokens(text, ext)


def git_show(rev, path):
    r = subprocess.run(["git", "show", f"{rev}:{path}"], capture_output=True)
    if r.returncode != 0:
        raise FileNotFoundError(f"{path} not in {rev}")
    return r.stdout.decode("utf-8", errors="replace")


def read(path):
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return fh.read()


def first_diff(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i, a[max(0, i - 5): i + 5], b[max(0, i - 5): i + 5]
    i = min(len(a), len(b))
    return i, a[i - 5: i + 5], b[i - 5: i + 5]


def strip_imports(text):
    return "\n".join(l for l in text.splitlines() if not IMPORT_LINE.match(l))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--split", action="store_true")
    ap.add_argument("files", nargs="+")
    a = ap.parse_args()

    failed = 0
    if a.split:
        old, news = a.files[0], a.files[1:]
        try:
            before = strip_imports(git_show(a.base, old))
            after_parts = []
            for n in news:
                if os.path.exists(n):
                    after_parts.append(strip_imports(read(n)))
        except (FileNotFoundError, OSError) as e:
            print(f"error: {e}")
            return 2
        # Token multiset: nothing added, dropped, or edited.
        tb = Counter(t for t in c_tokens(before, ".py" if old.endswith(".py") else os.path.splitext(old)[1]) if t not in ("<EOL>",))
        ta = Counter()
        for n, part in zip(news, after_parts):
            ta.update(t for t in c_tokens(part, ".py" if n.endswith(".py") else os.path.splitext(n)[1]) if t not in ("<EOL>",))
        if tb != ta:
            missing = tb - ta
            extra = ta - tb
            print(f"FAIL split {old}: missing={dict(list(missing.items())[:15])} extra={dict(list(extra.items())[:15])}")
            return 1
        print(f"ok   split {old} -> {', '.join(news)} ({sum(tb.values())} tokens)")
        return 0

    for f in a.files:
        try:
            before = git_show(a.base, f)
        except FileNotFoundError as e:
            print(f"error: {e}")
            failed = max(failed, 2)
            continue
        try:
            tb, ta = tokens(before, f), tokens(read(f), f)
        except ValueError as e:
            print(f"FAIL {f}: {e}")
            failed = 1
            continue
        if tb == ta:
            print(f"ok   {f} ({len(tb)} tokens)")
        else:
            i, x, y = first_diff(tb, ta)
            print(f"FAIL {f}: token #{i} differs\n  before: {x}\n  after:  {y}")
            failed = 1
    return failed


if __name__ == "__main__":
    sys.exit(main())
