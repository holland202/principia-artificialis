#!/usr/bin/env python3
"""CGS-001 run control (coordinator tooling, not an arm). Stdlib + git. Implements ARM_PROTOCOL_v2 bookkeeping.

  python experiments/cgs_001/run_ctl.py init                 # create the 6 agent branches + D wiki branch + run branch
  python experiments/cgs_001/run_ctl.py start <ARM> <r>      # record start SHAs for that arm's round-r sessions in
                                                             # manifest.json (branch cgs-001-run); print session text
  python experiments/cgs_001/run_ctl.py close-d <r>          # D only: after BOTH D receipts for round r exist, copy the
                                                             # two wiki.md files (read at their receipted close commits)
                                                             # to exp/cgs-001-D-wiki round_<r>/; word limit checked

The coordinator (Claude, in this chat) is also an arm author. It never reads or edits arm work beyond copying the
wiki.md files verbatim for arm D, which is the registered treatment. Every action is a git commit, so it is auditable.
"""
import json
import os
import subprocess
import sys
import tempfile

SEED = "1739"
BASE = "37da2c71e43aa42e97ded5a2612b8c75d6003b25"  # main after #203: frozen registration + amendments 3-5
SESSIONS = {"D": ["claude", "chatgpt"], "A": ["claude"], "A2": ["claude"], "B": ["chatgpt"], "B2": ["chatgpt"]}
RUN_BRANCH, WIKI_BRANCH = "cgs-001-run", "exp/cgs-001-D-wiki"
WORD_LIMIT = 350


def git(*a, cwd=None, check=True, env=None):
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, env=env)
    if check and r.returncode != 0:
        sys.exit(f"git {' '.join(a)} failed: {r.stderr.strip()}")
    return r.stdout.strip()


def remote_head(branch):
    out = git("ls-remote", "origin", f"refs/heads/{branch}").split()
    return out[0] if out else None


def push_new_branch(name, sha):
    if remote_head(name):
        print(f"exists  {name} {remote_head(name)[:7]}")
        return
    git("push", "-q", "origin", f"{sha}:refs/heads/{name}")
    print(f"created {name} at {sha[:7]}")


def with_worktree(branch, fn, message):
    """Check out `branch` in a temp worktree, let fn edit it, commit as Claude, push."""
    with tempfile.TemporaryDirectory() as d:
        git("fetch", "-q", "origin", f"+refs/heads/{branch}:refs/cgs-ctl/{branch}")
        git("worktree", "add", "-q", "--detach", d, f"refs/cgs-ctl/{branch}")
        try:
            fn(d)
            git("add", "-A", cwd=d)
            git("-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com", "commit", "-q", "-m",
                message + "\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", cwd=d)
            git("push", "-q", "origin", f"HEAD:refs/heads/{branch}", cwd=d)
            return git("rev-parse", "HEAD", cwd=d)
        finally:
            git("worktree", "remove", "--force", d)


def init():
    for arm, agents in SESSIONS.items():
        for agent in agents:
            push_new_branch(f"exp/cgs-001-{arm}-{agent}", BASE)
    push_new_branch(WIKI_BRANCH, BASE)
    if not remote_head(RUN_BRANCH):
        push_new_branch(RUN_BRANCH, BASE)

        def seed_manifest(d):
            p = os.path.join(d, "experiments/cgs_001/manifest.json")
            json.dump({"seed": SEED, "base": BASE, "sessions": {}}, open(p, "w"), indent=1)
        print("manifest:", with_worktree(RUN_BRANCH, seed_manifest, "CGS-001 run manifest: seed 1739, base 37da2c7")[:7])


def start(arm, r):
    r = int(r)
    entries = {}
    wiki = remote_head(WIKI_BRANCH) if arm == "D" else None
    for agent in SESSIONS[arm]:
        session = f"{arm}/{agent}/round_{r}"
        entries[session] = {"branch": f"exp/cgs-001-{arm}-{agent}", "start_sha": remote_head(f"exp/cgs-001-{arm}-{agent}"),
                            **({"wiki_branch": WIKI_BRANCH, "wiki_sha": wiki} if wiki else {})}

    def add(d):
        p = os.path.join(d, "experiments/cgs_001/manifest.json")
        m = json.load(open(p))
        for s in entries:
            if s in m["sessions"]:
                sys.exit(f"REFUSED {s} already started")
        m["sessions"].update(entries)
        json.dump(m, open(p, "w"), indent=1, sort_keys=True)
    sha = with_worktree(RUN_BRANCH, add, f"CGS-001 start {arm} round {r}")
    print(f"manifest at {sha[:7]}")
    for s, e in entries.items():
        a, g, rr = s.split("/")
        print(f"\n--- {s} ---\nYou are arm `{a}`, agent `{g}`, round `{rr.split('_')[1]}` of CGS-001. Follow "
              f"experiments/cgs_001/ARM_PROTOCOL_v2.md exactly. The study seed is {SEED}. Your starting commits are "
              f"listed in experiments/cgs_001/manifest.json on branch {RUN_BRANCH} at {sha}: your branch "
              f"{e['branch']} at {e['start_sha']}" + (f", wiki {WIKI_BRANCH} at {e['wiki_sha']}" if a == 'D' else "") +
              f". When you have committed round_{rr.split('_')[1]}/session.json, dispatch the cgs-001-receipt workflow "
              f"with session {s} and namespace study (or ask Chad to).")


def close_d(r):
    r = int(r)
    git("fetch", "-q", "origin", "+refs/heads/cgs-001-receipts:refs/cgs-ctl/receipts")
    lines = git("show", "refs/cgs-ctl/receipts:experiments/cgs_001/RECEIPTS.jsonl").splitlines()
    recs = {json.loads(l)["session"]: json.loads(l) for l in lines}
    copies = {}
    for agent in SESSIONS["D"]:
        s = f"D/{agent}/round_{r}"
        if s not in recs:
            sys.exit(f"REFUSED no receipt yet for {s}")
        git("fetch", "-q", "origin", recs[s]["close_sha"], check=False)
        git("fetch", "-q", "origin", f"+refs/heads/exp/cgs-001-D-{agent}:refs/cgs-ctl/D-{agent}")
        text = git("show", f"{recs[s]['close_sha']}:experiments/cgs_001/arms/D/{agent}/round_{r}/wiki.md", check=False)
        copies[agent] = (text, len(text.split()), recs[s]["close_sha"])

    def put(d):
        base = os.path.join(d, f"experiments/cgs_001/arms/D/wiki/round_{r}")
        os.makedirs(base, exist_ok=True)
        for agent, (text, words, sha) in copies.items():
            open(os.path.join(base, f"{agent}.md"), "w").write(text + "\n")
            note = "OVER LIMIT" if words > WORD_LIMIT else "ok"
            open(os.path.join(base, f"{agent}.meta.json"), "w").write(json.dumps(
                {"source_close_sha": sha, "words": words, "limit": WORD_LIMIT, "status": note}, sort_keys=True) + "\n")
            print(f"D/{agent}/round_{r}: {words} words ({note}) from {sha[:7]}")
    sha = with_worktree(WIKI_BRANCH, put, f"CGS-001 D round {r} close: wiki entries copied verbatim from receipted commits")
    print(f"wiki at {sha[:7]}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["init"]:
        init()
    elif len(a) == 3 and a[0] == "start":
        start(a[1], a[2])
    elif len(a) == 2 and a[0] == "close-d":
        close_d(a[1])
    else:
        print(__doc__)
        sys.exit(2)
