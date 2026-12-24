#!/usr/bin/env python3
"""CITE-001: broken copies of cite.py; its planted cases (without network) must catch every one. Exit 0 all caught, 1 any survives."""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = open(os.path.join(HERE, "cite.py"), encoding="utf-8").read()
COPIES = [
    ("a number in a DOI is missed", r"[\s.:/*_`\[(]*", r"[\s:/*_`\[(]*"),
    ("a number without the word arXiv is missed", "for r in (CITED, ALONE)", "for r in (CITED,)"),
    ("any decimal number counts", r"(?:0[1-9]|1[0-2])\.\d{5})(?!\.?\d)", r"\d\d\.\d{4,5})"),
    ("the whole file is the place", 'return "\\n".join(lines[a:b + 1])', 'return "\\n".join(lines)'),
    ("only the line is the place", 'return "\\n".join(lines[a:b + 1])', "return lines[n]"),
    ("a table row takes its neighbours in", '    if lines[n].lstrip().startswith("|"):\n        return lines[n]\n', ""),
    ("capital letters count", "text.lower()", "text"),
    ("one ordinary word stands for the paper", ">= 2 or", ">= 1 or"),
    ("the name before the colon is ignored", "for t in (title, short(title))", "for t in (title,)"),
    ("older titles are ignored", 'return "OLD TITLE"', 'return "LOOK"'),
    ("an older title counts as today's", 'return "OLD TITLE"', 'return "TITLE"'),
    ("an author counts as a title", 'return "AUTHOR"', 'return "TITLE"'),
    ("authors are ignored", 'return "AUTHOR"', 'return "LOOK"'),
    ("no answer counts against the paper", 'return "UNREACHABLE"', 'return "NOT THERE"'),
    ("a missing paper is only looked at", 'return "NOT THERE"', 'return "LOOK"'),
    ("everything has the right title", "    if named(paper[\"title\"], where):", "    if True:"),
    ("the first version decides about a withdrawal", '.get("versions", [{}])[-1]', '.get("versions", [{}])[0]'),
    ("the source type is ignored", 'last.get("source_type") == "I" or ', ""),
    ("an empty version is ignored", ' or last.get("size") == "0kb"', ""),
    ("lines without a number are not listed", "            rest.append((n + 1, line.strip()))", "            pass"),
]


def caught(source, folder, i):
    path = os.path.join(folder, "copy%d.py" % i)
    with open(path, "w", encoding="utf-8") as f:
        f.write(source)
    p = subprocess.run([sys.executable, path, "--selftest", "--offline"], capture_output=True, encoding="utf-8")
    return p.returncode != 0, "SELFTEST" in p.stdout


def main():
    folder, alive = tempfile.mkdtemp(prefix="cite_copies_"), []
    if caught(SRC, folder, 0) != (False, True):
        print("the honest program fails its own planted cases, so nothing below would mean anything")
        return 1
    for i, (what, old, new) in enumerate(COPIES, 1):
        assert SRC.count(old) == 1, what
        bad, finished = caught(SRC.replace(old, new), folder, i)
        good = bad and finished  # a copy that only crashes is not caught by the cases
        print("  %s %s" % ("caught  " if good else "SURVIVES", what))
        alive += [] if good else [what]
    print("%d of %d broken copies caught" % (len(COPIES) - len(alive), len(COPIES)))
    return 1 if alive else 0


if __name__ == "__main__":
    sys.exit(main())
