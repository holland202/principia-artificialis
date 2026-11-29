#!/usr/bin/env python3
"""CGS-001 round-close receipts (POST_FREEZE_AMENDMENT_4.md). Stdlib + git.

  python experiments/cgs_001/receipt.py record <ARM>/<agent>/round_<r>   # run by .github/workflows/cgs-001-receipt.yml

Records, on branch cgs-001-receipts, the server-side head SHA of exp/cgs-001-<ARM>-<agent> at the moment the
session's own round_<r>/session.json exists there. One receipt per session, append-only, authored by
github-actions[bot]. The scorer calls verify_receipts() and refuses to score unless the manifest's `sources` equal
the receipts exactly and every receipt SHA is a commit object.

Trust anchor: GitHub Actions and the repository history. It attests which commit was a branch's head when the
receipt was recorded. It is NOT cryptographic proof of which agent wrote that commit.
"""
import json
import os
import subprocess
import sys
import time

RECEIPTS_FILE = "experiments/cgs_001/RECEIPTS.jsonl"
RECEIPTS_REF = "origin/cgs-001-receipts"
BOT = "github-actions[bot]"
SESSIONS = [("D", "claude"), ("D", "chatgpt"), ("A", "claude"), ("A2", "claude"), ("B", "chatgpt"), ("B2", "chatgpt")]
ALL = [f"{a}/{g}/round_{r}" for (a, g) in SESSIONS for r in (1, 2, 3)]
ENV = {**os.environ, "GIT_NO_REPLACE_OBJECTS": "1"}


class ReceiptInvalid(Exception):
    pass


def git(root, *args, check=True):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, env=ENV)
    if check and r.returncode != 0:
        raise ReceiptInvalid(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r


def verify_receipts(root, ref=RECEIPTS_REF):
    """Return {session: sha} for all 18 sessions, or raise ReceiptInvalid."""
    if git(root, "cat-file", "-t", ref, check=False).stdout.strip() != "commit":
        raise ReceiptInvalid(f"receipts ref {ref} is not a commit")
    commits = git(root, "log", "--format=%H%x09%an", ref, "--", RECEIPTS_FILE).stdout.split("\n")
    commits = [c for c in commits if c]
    if not commits:
        raise ReceiptInvalid("no receipt commits")
    for line in commits:
        sha, author = line.split("\t")
        if author != BOT:
            raise ReceiptInvalid(f"receipt commit {sha[:7]} authored by {author!r}, not {BOT}")
        diff = git(root, "show", "--format=", "--numstat", sha, "--", RECEIPTS_FILE).stdout.split()
        if len(diff) >= 2 and diff[1] != "0":
            raise ReceiptInvalid(f"receipt commit {sha[:7]} deletes lines; receipts are append-only")
    text = git(root, "show", f"{ref}:{RECEIPTS_FILE}").stdout
    out = {}
    for line in text.splitlines():
        rec = json.loads(line)
        s = rec.get("session")
        if s not in ALL:
            raise ReceiptInvalid(f"unknown session in receipt: {s!r}")
        if s in out:
            raise ReceiptInvalid(f"second receipt for {s}")
        if git(root, "cat-file", "-t", rec["sha"], check=False).stdout.strip() != "commit":
            raise ReceiptInvalid(f"receipt sha for {s} is not a commit object in this clone")
        out[s] = rec["sha"]
    if set(out) != set(ALL):
        raise ReceiptInvalid(f"missing receipts: {sorted(set(ALL) - set(out))}")
    return out


def record(session, root="."):
    if session not in ALL:
        print(f"REFUSED unknown session {session!r}")
        return 2
    arm, agent, rnd = session.split("/")
    branch = f"exp/cgs-001-{arm}-{agent}"
    head = git(root, "ls-remote", "origin", f"refs/heads/{branch}").stdout.split()
    if not head:
        print(f"REFUSED branch {branch} does not exist")
        return 2
    sha = head[0]
    git(root, "fetch", "-q", "--depth=1", "origin", sha)
    closed = f"experiments/cgs_001/arms/{arm}/{agent}/{rnd}/session.json"
    if git(root, "cat-file", "-e", f"{sha}:{closed}", check=False).returncode != 0:
        print(f"REFUSED {closed} not present at {sha[:7]}: the session has not closed")
        return 2
    existing = ""
    if os.path.exists(os.path.join(root, RECEIPTS_FILE)):
        existing = open(os.path.join(root, RECEIPTS_FILE)).read()
    if any(json.loads(l).get("session") == session for l in existing.splitlines()):
        print(f"REFUSED a receipt for {session} already exists")
        return 2
    rec = {"session": session, "branch": branch, "sha": sha,
           "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "run_id": os.environ.get("GITHUB_RUN_ID", "local")}
    os.makedirs(os.path.dirname(os.path.join(root, RECEIPTS_FILE)), exist_ok=True)
    with open(os.path.join(root, RECEIPTS_FILE), "a") as f:
        f.write(json.dumps(rec, sort_keys=True) + "\n")
    print(f"RECEIPT {session} {sha}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "record":
        sys.exit(record(sys.argv[2]))
    print(__doc__)
    sys.exit(2)
