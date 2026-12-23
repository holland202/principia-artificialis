#!/usr/bin/env python3
"""Does the self-test of whose_turn.py notice a defect? Each one below is put back in a temporary copy, and the self-test must then fail.

  python scripts/whose_turn_broken_copies.py        exit 0: every broken copy is caught and the unchanged copy passes | 1: not

Copies 1, 4b and 4d are defects ChatGPT found on #248, and 9d to 9f stand for the ones it found on #251. Written by Claude (Anthropic, Opus 5.6), who also wrote the script: SELF-TESTED.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

src = Path(__file__).with_name("whose_turn.py").read_text(encoding="utf-8")
BREAKS = [
    ("0 control: unchanged, must pass", "", ""),
    ("1 looks for the stop on the first line only", 'STOP.search(p.get("body") or "")', 'STOP.match(p.get("body") or "")'),
    ("2 wants the stop in capitals", 'STOP = re.compile(r"^[\\W_]*collab(?:[^\\w\\r\\n]|_)*stop[\\W_]*$", re.I | re.M)', 'STOP = re.compile(r"^[\\W_]*COLLAB(?:[^\\w\\r\\n]|_)*STOP[\\W_]*$", re.M)'),
    ("3 a failed read beats a stop", '    if stops:\n        print("COLLAB STOP is posted', '    if trouble:\n        return 2\n    if stops:\n        print("COLLAB STOP is posted'),
    ("4 any mention of the words stops", 'STOP = re.compile(r"^[\\W_]*collab(?:[^\\w\\r\\n]|_)*stop[\\W_]*$"', 'STOP = re.compile(r"collab(?:[^\\w\\r\\n]|_)*stop"'),
    ("4b knows only the plain space and the tab", "collab(?:[^\\w\\r\\n]|_)*stop", "collab[ \\t]+stop"),
    ("4c a stop expires with the item it stands on", "for p in items + comments if", "for p in items + [c for c in comments if int(c['issue_url'].rsplit('/', 1)[1]) in open_items] if"),
    ("4d a stop expires after a while", '"issues/comments"))', '"issues/comments?since=2026-10-24T00:00:00Z"))'),
    ("5 a failed read is nothing to do", "        print(trouble, file=sys.stderr)\n        return 2", "        return 10"),
    ("6 no notes at all is nothing to do", 'raise ValueError("no note at all, and there is always at least the hub")', "return 10"),
    ("7 does not read Duet's short header", "(claude|chatgpt|duet)|(duet))/", "(claude|chatgpt|duet)|(never))/"),
    ("8 Duet's note takes over the hub's turn", '(m.group(1) or "duet").lower()', '(m.group(1) or "a").lower()'),
    ("9 drops open items without a note", "sorted(set(open_items) - noted)", "[]"),
    ("9b reads 400 characters of a comment and no more", "header(body, anywhere=description)", "header(body if description else body[:400], anywhere=description)"),
    ("9c takes a header from anywhere in a comment", "header(body, anywhere=description)", "header(body, anywhere=True)"),
    ("9d does not know a code fence", 'FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")', 'FENCE = re.compile(r"(never)")'),
    ("9e takes quoted lines for fields", 'FIELD = re.compile(r"\\s*(note', 'FIELD = re.compile(r"[\\s>]*(note'),
    ("9f takes a header from any piece that has a note in it", "if found and found[0] and NAME.match", "if NAME.match"),
    ("10 the oldest note decides", "in sorted(posts):", "in sorted(posts, reverse=True):"),
]
bad = 0
for name, a, b in BREAKS:
    assert not a or src.count(a) == 1, (name, src.count(a))
    with tempfile.TemporaryDirectory() as folder:
        trial = Path(folder) / "trial.py"
        trial.write_text(src.replace(a, b) if a else src, encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(trial), "--selftest"], capture_output=True, text=True)
    fails = [line.strip()[5:] for line in r.stdout.splitlines() if line.strip().startswith("FAIL")]
    ok = (r.returncode == 0) == (not a)
    bad += not ok
    print(f"{'ok ' if ok else 'BAD'} {name:<58} {'passes' if r.returncode == 0 else 'caught by: ' + (fails[0] if fails else (r.stderr.strip().splitlines() or ['?'])[-1])[:80]}")
print(f"{len(BREAKS) - 1 - max(0, bad)} of {len(BREAKS) - 1} broken copies caught" if not bad else f"{bad} WRONG")
sys.exit(bool(bad))
