#!/usr/bin/env python3
"""Hand-written mutants of restore.py (C-BUILD, MC-030): is a broken way back noticed by restore_tests.sh?

Each mutant is committed in a throwaway clone of HEAD, and the tests run there. Changes nothing here.

  python experiments/sway_a7/restore_mutants.py      about three minutes; exit 0 only if every mutant is noticed
"""
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
R = "methodology/record/archive/sway_1_2026-12-25/restore.py"
src = (ROOT / R).read_text(encoding="utf-8")
M = [
    ("files that are not on disk are accepted", "    if absent:", "    if False:"),
    ("a failed restore is left in place", "            if bad:\n                git(here", "            if False:\n                git(here"),
    ("the lint is reversed like the texts", "else [f for f in IN_FORCE if f != LINT]", "else [*IN_FORCE]"),
    ("the lint is left as it is", 'r = git(root, "checkout", "-q", SWAY_1, "--", LINT, ok=False)', "pass"),
    ("the sabotage runs on today's text", 'git(copy, "checkout", "-q", "--detach", span(copy)[1])', "pass"),
    ("uncommitted changes are accepted", 'if out(root, "status", "--porcelain", "--untracked-files=no"):', "if False:"),
    ("a later amendment is overwritten", "    if later:", "    if False:"),
    ("a conflict is ignored", "    if r.returncode:\n", "    if False:\n"),
    ("the three texts are not compared", "same = (root / f).read_bytes() == git", "same = True or git"),
    ("deleted record files are not counted", "gone = [f for f in record if not (root / f).exists()]", "gone = []"),
    ("changed ledgers are not counted", 'if git(root, "diff", "--quiet", "HEAD", "--", f, ok=False).returncode]\n    print', "if False]\n    print"),
    ("the lint's exit codes are not compared", "bad += [] if rc == want else", "bad += [] if True else"),
]


def run(source):
    tmp = Path(tempfile.mkdtemp(prefix="restore-mutant-"))
    try:
        subprocess.run(["git", "clone", "-q", "--no-hardlinks", str(ROOT), str(tmp / "c")], check=True)
        (tmp / "c" / R).write_text(source, encoding="utf-8")
        subprocess.run(["git", "-C", str(tmp / "c"), "-c", "user.name=test", "-c", "user.email=test@example.invalid",
                        "commit", "-q", "--allow-empty", "-am", "mutant"], check=True)
        p = subprocess.run(["sh", "experiments/sway_a7/restore_tests.sh"], cwd=tmp / "c", capture_output=True, text=True)
        wrong, case = [], "?"
        for line in p.stdout.split("\n"):
            case = m.group(1) if (m := re.match(r"([A-Z]\d?) ", line)) else case
            if re.search(r"WRONG|LEFT BEHIND|LOST|NOT SAID", line) and case not in wrong:
                wrong.append(case)
        return p.returncode, wrong
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


for name, a, _ in M:
    assert src.count(a) == 1, (name, src.count(a))
rc, wrong = run(src)
if rc:  # otherwise every mutant would look noticed
    print(f"COULD NOT RUN: the unchanged script fails its own tests ({rc}, {wrong})")
    sys.exit(2)
with ThreadPoolExecutor(2) as pool:
    got = list(pool.map(lambda m: run(src.replace(m[1], m[2])), M))
noticed = 0
for (name, _, _), (rc, wrong) in zip(M, got):
    noticed += rc == 1
    print(f"{'NOTICED ' if rc == 1 else 'SURVIVED'} {name:42s} cases that went wrong: {', '.join(wrong) or '-'}")
print(f"mutants noticed {noticed} of {len(M)}")
sys.exit(0 if noticed == len(M) else 1)
