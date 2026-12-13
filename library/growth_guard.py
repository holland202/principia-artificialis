#!/usr/bin/env python3
"""Refuse to grow the library on a fork (note082 Amendment 5).

Each library-grow run starts from main. If an earlier run's library-growth/* branch has not been merged
into main yet, a new run would fork the ledger again: it would not see that run's admissions or checks.

    python library/growth_guard.py               # check origin's library-growth/* branches against origin/main
    python library/growth_guard.py --selftest    # prove the guard can fire

Exit codes: 0 no unmerged growth branch; 1 at least one growth branch is not an ancestor of main (do not
run); 2 could not look (not a git repository, main missing, or shallow history). Standard library only.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile


def git(args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)


def check(cwd=".", main="origin/main", prefix="refs/remotes/origin/library-growth/"):
    """Return (exit code, lines)."""
    if git(["rev-parse", "--verify", "--quiet", main], cwd).returncode != 0:
        return 2, [f"cannot look: {main} not found"]
    if git(["rev-parse", "--is-shallow-repository"], cwd).stdout.strip() == "true":
        return 2, ["cannot look: shallow history (check out with fetch-depth: 0)"]
    refs = git(["for-each-ref", "--format=%(refname)", prefix], cwd).stdout.split()
    unmerged = [r for r in refs if git(["merge-base", "--is-ancestor", r, main], cwd).returncode != 0]
    if unmerged:
        return 1, ["unmerged growth branch: " + r.replace("refs/remotes/origin/", "") for r in unmerged]
    return 0, [f"{len(refs)} growth branch(es), all merged into {main}"]


def selftest():
    cases = []
    with tempfile.TemporaryDirectory() as d:
        env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
                   GIT_COMMITTER_EMAIL="t@t")

        def run(*a):
            subprocess.run(["git", *a], cwd=d, env=env, check=True, capture_output=True)

        run("init", "-q", "-b", "main")
        run("commit", "-q", "--allow-empty", "-m", "base")
        main = "refs/remotes/origin/main"
        run("update-ref", main, "HEAD")
        cases.append(("no growth branches", check(d, main)[0], 0))
        run("checkout", "-q", "-b", "g")
        run("commit", "-q", "--allow-empty", "-m", "growth")
        run("update-ref", "refs/remotes/origin/library-growth/x", "HEAD")
        cases.append(("unmerged growth branch fires", check(d, main)[0], 1))
        run("update-ref", main, "HEAD")
        cases.append(("merged growth branch passes", check(d, main)[0], 0))
        cases.append(("missing main cannot look", check(d, "refs/remotes/origin/nope")[0], 2))
    ok = 0
    for name, got, want in cases:
        ok += got == want
        print(f"{'PASS' if got == want else 'FAIL'}  {name} (exit {got}, expected {want})")
    print(f"{ok}/{len(cases)} self-tests passed")
    return 0 if ok == len(cases) else 1


def main(argv):
    if argv == ["--selftest"]:
        return selftest()
    if argv:
        print(__doc__)
        return 2
    code, lines = check()
    for line in lines:
        print(line)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
