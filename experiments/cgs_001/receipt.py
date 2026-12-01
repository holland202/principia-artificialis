#!/usr/bin/env python3
"""CGS-001 round-close receipts, v2 (POST_FREEZE_AMENDMENT_4.md as changed by POST_FREEZE_AMENDMENT_5.md).

  python experiments/cgs_001/receipt.py record <SESSION> [--test]   # run only by .github/workflows/cgs-001-receipt.yml
  python experiments/cgs_001/receipt.py --selftest                   # local bare-remote tests; exit 0 iff all pass

What a receipt binds: the CLOSE COMMIT of a session, meaning the single commit on exp/cgs-001-<ARM>-<agent> that added
round_<r>/session.json (its one parent lacks the file). It does not bind the branch head at dispatch time, so a late
dispatch cannot bind later work.

What authenticates a receipt: not the git author name, which anyone with write access can set. Each receipt names
the GitHub Actions run that recorded it. verify_runs() asks the GitHub API that the run:
  - is a successful workflow_dispatch of .github/workflows/cgs-001-receipt.yml on main;
  - ran recorder and workflow blobs identical to the scorer's own pinned checkout;
  - uploaded an artifact whose bytes equal the receipt line.
The trust anchor is GitHub's API and Actions, not a cryptographic proof of which agent wrote the session's commits.
"""
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import zipfile

RECEIPTS_FILE = "experiments/cgs_001/RECEIPTS.jsonl"
RECEIPTS_REF = "origin/cgs-001-receipts"
TEST_FILE = "experiments/cgs_001/RECEIPTS_TEST.jsonl"
WORKFLOW = ".github/workflows/cgs-001-receipt.yml"
RECORDER = "experiments/cgs_001/receipt.py"
REPO = "holland202/principia-artificialis"
SESSIONS = [("D", "claude"), ("D", "chatgpt"), ("A", "claude"), ("A2", "claude"), ("B", "chatgpt"), ("B2", "chatgpt")]
ALL = [f"{a}/{g}/round_{r}" for (a, g) in SESSIONS for r in (1, 2, 3)]
TEST_ALL = [f"T/claude/round_{r}" for r in (1, 2, 3)]
KEYS = {"session", "branch", "close_sha", "head_at_dispatch", "recorded_at", "run_id"}
ENV = {**os.environ, "GIT_NO_REPLACE_OBJECTS": "1"}


class ReceiptInvalid(Exception):
    pass


def git(root, *args, check=True):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, env=ENV)
    if check and r.returncode != 0:
        raise ReceiptInvalid(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r


def marker(session):
    arm, agent, rnd = session.split("/")
    return f"experiments/cgs_001/arms/{arm}/{agent}/{rnd}/session.json"


def branch_of(session):
    arm, agent, _ = session.split("/")
    return f"exp/cgs-001-{arm}-{agent}"


def is_close_commit(root, sha, session):
    """True iff sha is a commit with exactly one parent, the marker is a JSON object at sha, and absent at the parent."""
    if git(root, "cat-file", "-t", sha, check=False).stdout.strip() != "commit":
        return False, "not a commit object"
    parents = git(root, "rev-list", "--parents", "-n", "1", sha).stdout.split()[1:]
    if len(parents) != 1:
        return False, f"close commit must have exactly one parent (has {len(parents)})"
    shown = git(root, "show", f"{sha}:{marker(session)}", check=False)
    if shown.returncode != 0:
        return False, "session.json absent at the receipt commit"
    try:
        if not isinstance(json.loads(shown.stdout), dict):
            return False, "session.json is not a JSON object"
    except ValueError:
        return False, "session.json does not parse"
    if git(root, "cat-file", "-e", f"{parents[0]}:{marker(session)}", check=False).returncode == 0:
        return False, "session.json already present at the parent: not the close commit"
    return True, "ok"


def parse_line(line, allowed):
    try:
        rec = json.loads(line)
    except ValueError:
        raise ReceiptInvalid(f"receipt line does not parse: {line[:80]}")
    if not isinstance(rec, dict) or set(rec) != KEYS:
        raise ReceiptInvalid(f"receipt keys must be exactly {sorted(KEYS)}: {line[:80]}")
    if rec["session"] not in allowed:
        raise ReceiptInvalid(f"unknown session {rec['session']!r}")
    if rec["branch"] != branch_of(rec["session"]):
        raise ReceiptInvalid(f"branch {rec['branch']!r} does not match session {rec['session']}")
    for k in ("close_sha", "head_at_dispatch"):
        if not (isinstance(rec[k], str) and re.fullmatch(r"[0-9a-f]{40}", rec[k])):
            raise ReceiptInvalid(f"{k} is not a 40-hex SHA")
    if not (isinstance(rec["run_id"], str) and re.fullmatch(r"[0-9]+", rec["run_id"])):
        raise ReceiptInvalid("run_id must be a numeric string")
    if not (isinstance(rec["recorded_at"], str) and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", rec["recorded_at"])):
        raise ReceiptInvalid("recorded_at must be an ISO UTC timestamp")
    return rec


def verify_receipts(root, ref=RECEIPTS_REF, path=RECEIPTS_FILE, allowed=ALL, run_check=None):
    """Return ({session: close_sha}, [records]), or raise ReceiptInvalid. run_check(rec, line) raises if the run fails."""
    if git(root, "cat-file", "-t", ref, check=False).stdout.strip() != "commit":
        raise ReceiptInvalid(f"receipts ref {ref} is not a commit")
    for line in [c for c in git(root, "log", "--format=%H", ref, "--", path).stdout.split("\n") if c]:
        diff = git(root, "show", "--format=", "--numstat", line, "--", path).stdout.split()
        if len(diff) >= 2 and diff[1] != "0":
            raise ReceiptInvalid(f"receipt commit {line[:7]} deletes lines; receipts are append-only")
    text = git(root, "show", f"{ref}:{path}").stdout
    out, recs = {}, []
    for line in text.splitlines():
        rec = parse_line(line, allowed)
        if rec["session"] in out:
            raise ReceiptInvalid(f"second receipt for {rec['session']}")
        ok, why = is_close_commit(root, rec["close_sha"], rec["session"])
        if not ok:
            raise ReceiptInvalid(f"{rec['session']}: {why}")
        if run_check is None:
            raise ReceiptInvalid("no run verification supplied: an author label alone is not authentication")
        run_check(rec, line)
        out[rec["session"]] = rec["close_sha"]
        recs.append(rec)
    if set(out) != set(allowed):
        raise ReceiptInvalid(f"missing receipts: {sorted(set(allowed) - set(out))}")
    return out, recs


def github_run_check(root, repo=REPO, api=None):
    """Build a run_check that verifies each receipt's Actions run through the GitHub API (gh CLI)."""
    def gh(path, raw=False):
        if api is not None:
            return api(path, raw)
        r = subprocess.run(["gh", "api", path], capture_output=True)
        if r.returncode != 0:
            raise ReceiptInvalid(f"GitHub API {path}: {r.stderr.decode().strip()}")
        return r.stdout if raw else json.loads(r.stdout)

    def check(rec, line):
        run = gh(f"repos/{repo}/actions/runs/{rec['run_id']}")
        if run.get("path") != WORKFLOW or run.get("event") != "workflow_dispatch":
            raise ReceiptInvalid(f"run {rec['run_id']} is not a dispatch of {WORKFLOW}")
        if run.get("conclusion") != "success" or run.get("head_branch") != "main":
            raise ReceiptInvalid(f"run {rec['run_id']} did not succeed on main")
        for f in (WORKFLOW, RECORDER):
            mine = git(root, "rev-parse", f"HEAD:{f}").stdout.strip()
            theirs = gh(f"repos/{repo}/contents/{f}?ref={run['head_sha']}").get("sha")
            if mine != theirs:
                raise ReceiptInvalid(f"run {rec['run_id']} used a different {f} ({theirs}) than this checkout ({mine})")
        arts = gh(f"repos/{repo}/actions/runs/{rec['run_id']}/artifacts").get("artifacts", [])
        name = "cgs-001-receipt-" + rec["session"].replace("/", "-")
        hit = [a for a in arts if a.get("name") == name]
        if len(hit) != 1:
            raise ReceiptInvalid(f"run {rec['run_id']} has no single artifact {name}")
        blob = gh(f"repos/{repo}/actions/artifacts/{hit[0]['id']}/zip", raw=True)
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            got = z.read("receipt.json")
        if got != (line + "\n").encode():  # byte for byte: the line plus its single newline, nothing stripped
            raise ReceiptInvalid(f"run {rec['run_id']} artifact differs from the receipt line")
    return check


def find_close_commit(root, head, session):
    adds = [c for c in git(root, "log", "--format=%H", "--diff-filter=A", head, "--", marker(session)).stdout.split()
            if c]
    if len(adds) != 1:
        return None, f"session.json added {len(adds)} times on the branch (must be exactly once)"
    ok, why = is_close_commit(root, adds[0], session)
    return (adds[0], "ok") if ok else (None, why)


def record(session, root=".", test=False, run_id=None):
    allowed, path = (TEST_ALL, TEST_FILE) if test else (ALL, RECEIPTS_FILE)
    if session not in allowed:
        print(f"REFUSED unknown session {session!r}")
        return 2
    branch = branch_of(session)
    head = git(root, "ls-remote", "origin", f"refs/heads/{branch}").stdout.split()
    if not head:
        print(f"REFUSED branch {branch} does not exist")
        return 2
    git(root, "fetch", "-q", "origin", f"+refs/heads/{branch}:refs/cgs-fetch/{branch}")
    close, why = find_close_commit(root, head[0], session)
    if close is None:
        print(f"REFUSED {why}")
        return 2
    full = os.path.join(root, path)
    existing = open(full).read() if os.path.exists(full) else ""
    if any(json.loads(l).get("session") == session for l in existing.splitlines()):
        print(f"REFUSED a receipt for {session} already exists")
        return 2
    rec = {"session": session, "branch": branch, "close_sha": close, "head_at_dispatch": head[0],
           "recorded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "run_id": run_id or os.environ.get("GITHUB_RUN_ID", "0")}
    line = json.dumps(rec, sort_keys=True)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "a") as f:
        f.write(line + "\n")
    with open(os.path.join(root, "receipt.json"), "w") as f:
        f.write(line + "\n")
    print(f"RECEIPT {session} close {close} (head at dispatch {head[0]})")
    return 0


def selftest():
    fails = []

    def expect(name, got, want):
        print(f"  {'ok ' if got == want else 'BAD'} {name}: {got!r}" + ("" if got == want else f" (want {want!r})"))
        if got != want:
            fails.append(name)

    with tempfile.TemporaryDirectory() as d:
        e = {**ENV, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
             "GIT_COMMITTER_EMAIL": "t@t"}

        def sh(cwd, *a):
            return subprocess.run(["git", "-C", cwd, *a], capture_output=True, text=True, check=True, env=e).stdout.strip()

        origin, work, rec = f"{d}/origin.git", f"{d}/work", f"{d}/rec"
        subprocess.run(["git", "init", "-q", "--bare", origin], check=True)
        subprocess.run(["git", "clone", "-q", origin, work], check=True, capture_output=True)
        sh(work, "commit", "-q", "--allow-empty", "-m", "init")
        sh(work, "push", "-q", "origin", "HEAD:refs/heads/main")
        sh(work, "checkout", "-q", "-b", "exp/cgs-001-T-claude")
        s1, m1 = "T/claude/round_1", marker("T/claude/round_1")
        os.makedirs(f"{work}/{os.path.dirname(m1)}")
        open(f"{work}/{os.path.dirname(m1)}/instance_0.json", "w").write("[[0,1]]")
        sh(work, "add", "-A")
        sh(work, "commit", "-q", "-m", "work")
        sh(work, "push", "-q", "origin", "exp/cgs-001-T-claude")
        subprocess.run(["git", "clone", "-q", origin, rec], check=True, capture_output=True)
        expect("before close: refused", record(s1, rec, test=True, run_id="1"), 2)
        open(f"{work}/{m1}", "w").write("{}")
        sh(work, "add", "-A")
        sh(work, "commit", "-q", "-m", "close round 1")
        close = sh(work, "rev-parse", "HEAD")
        open(f"{work}/{os.path.dirname(m1)}/instance_0.json", "w").write("[[1,2]]")
        sh(work, "commit", "-qam", "later work after close")
        head = sh(work, "rev-parse", "HEAD")
        sh(work, "push", "-q", "origin", "exp/cgs-001-T-claude")
        expect("late dispatch: recorded", record(s1, rec, test=True, run_id="2"), 0)
        got = json.loads(open(f"{rec}/{TEST_FILE}").read().splitlines()[0])
        expect("late dispatch binds the close commit, not the head", (got["close_sha"] == close, got["head_at_dispatch"] == head),
               (True, True))
        expect("second receipt: refused", record(s1, rec, test=True, run_id="3"), 2)
        expect("unknown session: refused", record("Z/x/round_9", rec, test=True), 2)
        s2, m2 = "T/claude/round_2", marker("T/claude/round_2")
        os.makedirs(f"{work}/{os.path.dirname(m2)}")
        open(f"{work}/{m2}", "w").write("{}")
        sh(work, "add", "-A")
        sh(work, "commit", "-q", "-m", "close round 2")
        sh(work, "rm", "-q", m2)
        sh(work, "commit", "-q", "-m", "remove marker")
        os.makedirs(f"{work}/{os.path.dirname(m2)}", exist_ok=True)
        open(f"{work}/{m2}", "w").write("{}")
        sh(work, "add", "-A")
        sh(work, "commit", "-q", "-m", "re-add marker")
        sh(work, "push", "-q", "origin", "exp/cgs-001-T-claude")
        expect("marker added twice: refused", record(s2, rec, test=True, run_id="4"), 2)

        # verify side: build receipt refs in the recorder clone
        sh(rec, "fetch", "-q", "origin", "+refs/heads/*:refs/remotes/origin/*")

        def receipts_ref(lines, author="github-actions[bot]"):
            """A fresh parentless commit holding only the receipts file, so each case has its own history."""
            blob = subprocess.run(["git", "-C", rec, "hash-object", "-w", "--stdin"], input="".join(l + "\n" for l in lines),
                                  capture_output=True, text=True, check=True).stdout.strip()
            idx = {**e, "GIT_INDEX_FILE": f"{d}/tmp-index", "GIT_AUTHOR_NAME": author}
            if os.path.exists(f"{d}/tmp-index"):
                os.remove(f"{d}/tmp-index")
            subprocess.run(["git", "-C", rec, "update-index", "--add", "--cacheinfo", f"100644,{blob},{TEST_FILE}"],
                           check=True, env=idx)
            tree = subprocess.run(["git", "-C", rec, "write-tree"], capture_output=True, text=True, check=True,
                                  env=idx).stdout.strip()
            return subprocess.run(["git", "-C", rec, "commit-tree", tree, "-m", "r"], capture_output=True, text=True,
                                  check=True, env=idx).stdout.strip()

        good = {"session": s1, "branch": "exp/cgs-001-T-claude", "close_sha": close, "head_at_dispatch": head,
                "recorded_at": "2026-12-01T00:00:00Z", "run_id": "2"}
        line = json.dumps(good, sort_keys=True)
        ok_run = lambda rec_, l: None  # noqa: E731

        def bad_run(rec_, l):
            raise ReceiptInvalid("run not found")

        def verify(lines, run_check=ok_run, allowed=(s1,)):
            ref = receipts_ref(lines)
            try:
                verify_receipts(rec, ref, TEST_FILE, list(allowed), run_check)
                return "VALID"
            except ReceiptInvalid as ex:
                if os.environ.get("RECEIPT_DEBUG"):
                    print("    why:", ex)
                return "INVALID"

        expect("normal control", verify([line]), "VALID")
        expect("bot author label but no run verification", verify([line], run_check=None), "INVALID")
        expect("run verification fails", verify([line], run_check=bad_run), "INVALID")
        expect("receipt at head, not close commit", verify([json.dumps({**good, "close_sha": head}, sort_keys=True)]),
               "INVALID")
        expect("receipt at a commit without the marker",
               verify([json.dumps({**good, "close_sha": sh(work, "rev-parse", "HEAD~5")}, sort_keys=True)]), "INVALID")
        expect("wrong branch field", verify([json.dumps({**good, "branch": "exp/cgs-001-A-claude"}, sort_keys=True)]),
               "INVALID")
        expect("missing fields (session and sha only)", verify([json.dumps({"session": s1, "sha": close})]), "INVALID")
        expect("malformed line", verify(["{not json"]), "INVALID")
        # the API-backed check, fed a fake API
        art = io.BytesIO()
        with zipfile.ZipFile(art, "w") as z:
            z.writestr("receipt.json", line + "\n")

        def fake_api(blobs, run_over=None, art_bytes=None):
            def api(path, raw):
                if path.endswith("/zip"):
                    return art_bytes or art.getvalue()
                if path.endswith("/artifacts"):
                    return {"artifacts": [{"name": "cgs-001-receipt-T-claude-round_1", "id": 9}]}
                if "/contents/" in path:
                    f = path.split("/contents/")[1].split("?")[0]
                    return {"sha": blobs[f]}
                return {"path": WORKFLOW, "event": "workflow_dispatch", "conclusion": "success",
                        "head_branch": "main", "head_sha": "x", **(run_over or {})}
            return api

        here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        mine = {f: git(here, "rev-parse", f"HEAD:{f}", check=False).stdout.strip() or "absent" for f in (WORKFLOW, RECORDER)}
        expect("API check: normal", verify([line], github_run_check(here, api=fake_api(mine))), "VALID")
        expect("API check: other workflow path",
               verify([line], github_run_check(here, api=fake_api(mine, {"path": ".github/workflows/x.yml"}))), "INVALID")
        expect("API check: run failed",
               verify([line], github_run_check(here, api=fake_api(mine, {"conclusion": "failure"}))), "INVALID")
        expect("API check: recorder blob differs",
               verify([line], github_run_check(here, api=fake_api({**mine, RECORDER: "0" * 40}))), "INVALID")
        bad_art = io.BytesIO()
        with zipfile.ZipFile(bad_art, "w") as z:
            z.writestr("receipt.json", line.replace(close, head) + "\n")
        ws_art = io.BytesIO()
        with zipfile.ZipFile(ws_art, "w") as z:
            z.writestr("receipt.json", " " + line + "\n\n")
        expect("API check: artifact differs only in whitespace",
               verify([line], github_run_check(here, api=fake_api(mine, art_bytes=ws_art.getvalue()))), "INVALID")
        expect("API check: artifact differs from line",
               verify([line], github_run_check(here, api=fake_api(mine, art_bytes=bad_art.getvalue()))), "INVALID")
    print(f"  {len(fails)} failure(s)")
    return not fails


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        ok = selftest()
        print("RECEIPT SELFTEST " + ("PASS" if ok else "FAIL"))
        sys.exit(0 if ok else 1)
    if len(sys.argv) in (3, 4) and sys.argv[1] == "record" and sys.argv[3:] in ([], ["--test"]):
        sys.exit(record(sys.argv[2], test=sys.argv[3:] == ["--test"]))
    print(__doc__)
    sys.exit(2)
