"""Extract the textbook tables "Những sai lầm thường mắc và phương pháp sửa chữa" (BAS 1107, chapter 2)
and attach each correction method to the implemented check that detects the same error.

Output: src/rules/corrections_vi.yaml   ("ACTION/check_id" -> [{error_vi, fix_vi, textbook_lines}])
Report: coverage printed to stderr. Run after the traceability CSV or the textbook text changes.

Table layout in the extracted text (two layouts exist): items are numbered "k. text".
The first line numbered k is the mistake, the next line numbered k is its correction;
further "k. - ..." lines are extra correction steps. Indented text ends the table.
A table ends early when numbering stops making sense (e.g. a section heading numbered "2.").
"""
import csv
import difflib
import re
import sys
import unicodedata
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
TEXT = ROOT / "docs/source_text/giao_trinh_bong_ro.txt"
CSV = ROOT / "docs/12_traceability_v2_after_events2.csv"
OUT = ROOT / "src/rules/corrections_vi.yaml"
HEADER = "những sai lầm thường mắc và phương pháp sửa chữa"
COLUMN_TITLES = ("Những sai lầm thường mắc", "Phương pháp sửa chữa", "")
MIN_SIMILARITY = 0.6       # share of the shorter text's words found in the other text


def parse_tables(lf_lines):
    """Return [{error, fixes[], lines[]}] for every table.

    Project citation convention: lines are separated by LF only, and a Word table cell break
    is a lone CR INSIDE a line - so a whole table can sit in one LF line. We split on CR to read
    the cells in order, but every item keeps the LF line number it came from.
    """
    flat = [(n + 1, part) for n, line in enumerate(lf_lines) for part in line.split("\r")]
    pairs = []
    for h, (_, line) in enumerate(flat):
        if HEADER not in line.lower():
            continue
        i = h + 1
        while i < len(flat) and flat[i][1].strip() in COLUMN_TITLES:
            i += 1
        errors, fixes, current, top = {}, {}, None, 0
        while i < len(flat):
            lf_no, raw = flat[i]
            if raw.strip() == "":
                i += 1
                continue
            if raw[0] in " \t":
                break                                         # indented = heading/body: table over
            m = re.match(r"(\d+)\s*\.\s*(.*)", raw)
            if m:
                k, text = int(m.group(1)), m.group(2).strip()
                if k not in errors:
                    if k != top + 1:
                        break                                 # numbering jump: not part of the table
                    errors[k], top = dict(text=text, lines=[lf_no]), k
                    current = errors[k]
                elif k not in fixes:
                    fixes[k] = [dict(text=text, lines=[lf_no])]
                    current = fixes[k][-1]
                elif text.startswith(("-", "+", "–")):        # extra correction step
                    fixes[k].append(dict(text=text.lstrip("-+– ").strip(), lines=[lf_no]))
                    current = fixes[k][-1]
                else:
                    break                                     # third plain "k." = a heading, table over
            elif current:
                current["text"] += " " + raw.strip()
                current["lines"].append(lf_no)
            i += 1
        for k, err in errors.items():
            if k in fixes:
                pairs.append(dict(error=err["text"], error_lines=err["lines"],
                                  fixes=[f["text"].lstrip("-+– ").strip() for f in fixes[k]],
                                  fix_lines=sorted({n for f in fixes[k] for n in f["lines"]})))
    return pairs


def fold(text):
    text = text.lower().replace("đ", "d")
    return re.sub(r"[^a-z0-9 ]+", " ", "".join(c for c in unicodedata.normalize("NFD", text)
                                                if unicodedata.category(c) != "Mn")).split()


def similarity(quote, error):
    """Order-insensitive word overlap of a traceability quote with a table's mistake text."""
    a, b = set(fold(quote)), set(fold(error))
    return len(a & b) / min(len(a), len(b)) if a and b else 0.0


class _NoAlias(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True


def main():
    lines = TEXT.read_bytes().decode("utf-8").split("\n")
    pairs = parse_tables(lines)
    rows = list(csv.DictReader(open(CSV, encoding="utf-8-sig")))
    errors = [r for r in rows if r["kind"] == "error"]
    result, matched_pairs = {}, set()
    for r in errors:
        if not r["impl_key"] or r["corrected_status"] != "PROXY":
            continue
        line = int(r["line"])
        candidates = [(similarity(r["quote"], p["error"]), n) for n, p in enumerate(pairs)
                      if line in p["error_lines"]]
        score, n = max(candidates, default=(0.0, None))
        if n is None or score < MIN_SIMILARITY:
            continue                                          # no table row says the same thing: no guess
        p = pairs[n]
        key = f"{r['action']}/{r['impl_key']}"
        entry = dict(error_vi=p["error"], fix_vi=list(p["fixes"]),
                     textbook_lines=sorted(set(p["error_lines"] + p["fix_lines"])))
        bucket = result.setdefault(key, [])
        if entry not in bucket:
            bucket.append(entry)
        matched_pairs.add(n)
    OUT.write_text("# Generated by tools/build_corrections.py - do not edit by hand.\n"
                   "# Textbook 'phương pháp sửa chữa' for errors detected by an implemented check.\n" +
                   yaml.dump(dict(sorted(result.items())), Dumper=_NoAlias, allow_unicode=True, width=200, sort_keys=False),
                   encoding="utf-8")
    implemented = [r for r in errors if r["corrected_status"] == "PROXY"]
    print(f"textbook tables parsed: {len(pairs)} error->fix pairs", file=sys.stderr)
    print(f"error rows: {len(errors)}; implemented (PROXY): {len(implemented)}; "
          f"with a textbook fix: {sum(1 for r in implemented if f'{r['action']}/{r['impl_key']}' in result)}",
          file=sys.stderr)
    print(f"check keys with corrections: {len(result)} -> {OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
