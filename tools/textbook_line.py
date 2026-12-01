r"""Textbook line helper. SINGLE line-numbering convention for the whole project:
lines are separated by LF only (b"\n"); a lone CR inside a line (Word table cells) is NOT a line break.
This is the convention of tests/test_textbook_citations.py and docs 04/05/11.
(docs 01, 08 and the first docs/10 audit used the older 'universal newline' numbering.)

Usage:
  python tools/textbook_line.py 256            # print one line
  python tools/textbook_line.py 506 536        # print a range
  python tools/textbook_line.py --grep "dui"   # find lines containing text (accent-insensitive)
"""
import sys
import unicodedata
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "docs/source_text/giao_trinh_bong_ro.txt"


def load():
    return SRC.read_bytes().decode("utf-8").split("\n")


def fold(s):
    s = s.lower().replace("đ", "d")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def line(n):
    L = load()
    return L[n - 1].replace("\r", " ") if 1 <= n <= len(L) else ""


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if a and a[0] == "--grep":
        key = fold(" ".join(a[1:]))
        for i, t in enumerate(load(), 1):
            if key in fold(t.replace("\r", " ")):
                print(f"{i}: {t.replace(chr(13), ' ')[:300]}")
    elif len(a) == 1:
        print(line(int(a[0])))
    elif len(a) == 2:
        for i in range(int(a[0]), int(a[1]) + 1):
            print(f"{i}: {line(i)}")
    else:
        print(__doc__)
