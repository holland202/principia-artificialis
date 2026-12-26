#!/usr/bin/env python3
"""Put SWAY 1 back in force and keep the whole record of Amendment 7.

  python methodology/record/archive/sway_1_2026-12-25/restore.py             rehearse in a throwaway copy
  python methodology/record/archive/sway_1_2026-12-25/restore.py --apply     do it in this checkout; commits nothing
  python methodology/record/archive/sway_1_2026-12-25/restore.py --sabotage  rehearse the plain `git revert`, which
                                                                             deletes the record: must exit 1

It reverses what Amendment 7 changed in the seven files in force, and nothing else. The lint comes back as SWAY 1's own file,
because later work on SWAY 2's lint has no use there. `git revert` of the merge is not used, because it also deletes the
registration, the results and this archive (rehearsed 2026-12-26).

Exit 0 restored and checked, 1 a check failed, 2 could not run. After 1 or 2 the checkout is as it was. Standard library and
git only.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CANON = ("METHOD.md", "WORKFLOW.md", "CONTROLS.md")
LINT = "scripts/method_lint.py"
IN_FORCE = CANON + ("CLAUDE.md", "NOTE_TEMPLATE.md", "README.md", LINT)
REGISTRATION = "METHOD_SWAY_AMENDMENT_7.md"
SWAY_1 = "7201267efcd1d3b38bd524c350d7cd38a28bd211"


class CouldNotRun(Exception):
    pass


def git(root, *args, data=None, ok=True):
    r = subprocess.run(["git", "-C", str(root), *args], input=data, capture_output=True)
    if ok and r.returncode:
        raise CouldNotRun(f"git {' '.join(args[:3])}: {r.stderr.decode(errors='replace').strip()[:300]}")
    return r


def out(root, *args):
    return git(root, *args).stdout.decode("utf-8", "replace").strip()


def span(root):
    """(before, after): the two commits between which Amendment 7 came in."""
    came = out(root, "log", "--first-parent", "-m", "--diff-filter=A", "--format=%H", "-1", "--", REGISTRATION)
    if came and git(root, "diff", "--quiet", f"{came}^1", came, "--", "METHOD.md", ok=False).returncode:
        return f"{came}^1", came, "merged"  # on its own branch the registration came in alone, before METHOD.md changed
    if git(root, "merge-base", "--is-ancestor", SWAY_1, "HEAD", ok=False).returncode:
        raise CouldNotRun("SWAY 1 is not in this clone's history")
    return SWAY_1, "HEAD", "not merged yet"


def restore(root, sabotage):
    before, after, state = span(root)
    if out(root, "status", "--porcelain", "--untracked-files=no"):
        raise CouldNotRun("this checkout has uncommitted changes")
    later = [f for f in CANON if git(root, "diff", "--quiet", after, "HEAD", "--", f, ok=False).returncode]
    if later:
        raise CouldNotRun(f"{', '.join(later)} changed after Amendment 7. Restoring SWAY 1 would undo that too: decide "
                          f"it first (git log {after[:12]}..HEAD -- {' '.join(later)})")
    record = out(root, "diff", "--name-only", "--diff-filter=A", before, after).split("\n")
    ledgers = [f for f in out(root, "diff", "--name-only", "--diff-filter=M", before, after).split("\n")
               if f not in IN_FORCE]
    absent = [f for f in (*IN_FORCE, *record, *ledgers) if not (root / f).exists()]
    if absent:  # a sparse checkout, for one: the check afterwards would call a file deleted that was never there (MC-030)
        raise CouldNotRun(f"this checkout is incomplete: {len(absent)} of the files it needs are not on disk, {absent[0]} "
                          "among them. Use a full one")
    print(f"Amendment 7: {state}. Files in force to reverse: {len(IN_FORCE)}. "
          f"Record to keep: {len(record)} files and {len(ledgers)} ledgers")
    scope = [".", f":(exclude){LINT}"] if sabotage else [f for f in IN_FORCE if f != LINT]
    patch = git(root, "diff", "--binary", before, after, "--", *scope).stdout
    r = git(root, "apply", "-R", "--3way", "--index", data=patch, ok=False)
    if not r.returncode:
        r = git(root, "checkout", "-q", SWAY_1, "--", LINT, ok=False)
    if r.returncode:
        git(root, "reset", "-q", "--hard", "HEAD")
        raise CouldNotRun("a file in force was edited since, and the edits overlap. Nothing was changed:\n"
                          + r.stderr.decode(errors="replace").strip()[:600])
    return record, ledgers


def verify(root, record, ledgers):
    bad = []
    for f in CANON:
        same = (root / f).read_bytes() == git(root, "show", f"{SWAY_1}:{f}").stdout
        print(f"  {f}: {'SWAY 1, byte for byte' if same else 'NOT the SWAY 1 text'}")
        bad += [] if same else [f"{f} is not SWAY 1"]
    gone = [f for f in record if not (root / f).exists()]
    cut = [f for f in ledgers if git(root, "diff", "--quiet", "HEAD", "--", f, ok=False).returncode]
    print(f"  record: {len(record) - len(gone)} of {len(record)} files kept, {len(ledgers) - len(cut)} of {len(ledgers)} "
          "ledgers untouched")
    bad += [f"{len(gone)} record files deleted, {REGISTRATION} among them"] if REGISTRATION in gone else \
        [f"{len(gone)} record files deleted"] if gone else []
    bad += [f"ledgers changed: {', '.join(cut)}"] if cut else []
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    for args, want in (([], 0), (["--selftest"], 0), (["--coverage"], 0), (["--sabotage"], 1)):
        rc = subprocess.run([sys.executable, "scripts/method_lint.py", *args], cwd=root, env=env,
                            capture_output=True).returncode
        print(f"  SWAY 1's lint {' '.join(args) or '(plain)'}: exit {rc}, expected {want}")
        bad += [] if rc == want else [f"lint {' '.join(args)} exit {rc}"]
    return bad


def main(argv):
    if any(a not in ("--apply", "--sabotage") for a in argv) or len(argv) > 1:
        print(__doc__)
        return 2
    here = Path(out(HERE, "rev-parse", "--show-toplevel"))
    if argv == ["--apply"]:
        done = restore(here, False)  # it refuses uncommitted changes, so going back to HEAD below undoes only its own
        bad = ["stopped halfway"]
        try:
            bad = verify(here, *done)
        finally:
            if bad:
                git(here, "reset", "-q", "--hard", "HEAD")
                print("Put back: this checkout is as it was")
    else:
        tmp = Path(tempfile.mkdtemp(prefix="sway1-"))
        try:
            subprocess.run(["git", "clone", "-q", "--no-hardlinks", str(here), str(tmp / "copy")], check=True)
            copy = tmp / "copy"
            git(copy, "remote", "remove", "origin")
            print(f"REHEARSAL in a throwaway copy of {out(copy, 'rev-parse', '--short', 'HEAD')}; this checkout is not touched")
            if argv == ["--sabotage"]:  # right after the merge: later ledger rows would make the plain revert conflict
                git(copy, "checkout", "-q", "--detach", span(copy)[1])
            bad = verify(copy, *restore(copy, argv == ["--sabotage"]))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    for b in bad:
        print(f"FAILED: {b}")
    print("NOT RESTORED" if bad else "RESTORED" if argv == ["--apply"] else "RESTORABLE")
    if argv == ["--apply"] and not bad:
        print("Still by hand: mark Amendment 7 REFUTED in its results file and in the A7 rows of METHOD_PREDICTIONS.md, "
              "with the reason, then commit.\nWork registered under SWAY 2 keeps the METHOD.md commit it names.")
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except CouldNotRun as e:
        print(f"COULD NOT RUN: {e}")
        sys.exit(2)
