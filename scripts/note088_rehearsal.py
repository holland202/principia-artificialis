"""note088 K2, P17: the weekly library run on live sources, under a stand-in approval, in a scratch clone.

  python scripts/note088_rehearsal.py            crawl all sources, admit, re-check, examine, re-check once more, examine
  python scripts/note088_rehearsal.py --estate   the repository's own notes and scripts only (web checks still try the network)

Nothing leaves the scratch clone: no commit, no push, no approval. The "approval" is a stand-in written by Claude; it goes through
approve.py with a made-up GitHub answer. The numbers depend on the day and the network, so they are a log, not a replay.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. Self-tested.
"""
import collections
import json
import os
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import note088_reference as R  # noqa: E402


def main(argv):
    clone = os.path.join(R.SCRATCH, "clone")
    subprocess.run(["git", "clone", "-q", R.ROOT, clone], check=True)
    lib = os.path.join(clone, "library")
    folder = os.path.join(lib, "observations")

    def run(*cmd):
        t = time.time()
        r = subprocess.run([sys.executable, "-B"] + list(cmd), cwd=clone, capture_output=True, text=True)
        print("%-44s exit %d in %4d s   %s" % (" ".join(cmd), r.returncode, time.time() - t, "; ".join(r.stdout.strip().splitlines()[-2:])[:230]), flush=True)
        if r.stderr.strip():
            print("   " + r.stderr.strip()[-600:])
        return r.returncode

    def evidence():
        return {f: os.path.getsize(os.path.join(folder, f)) for f in os.listdir(folder)}

    L = R.module(os.path.join(lib, "librarian.py"), "librarian")
    sys.modules["librarian"] = L
    A = R.module(os.path.join(lib, "approve.py"), "approve")
    now = L.iso(L.utc_now())
    _, text = R.quiet_main(A, ["propose"], now=now)
    code, text = R.quiet_main(A, ["record", R.PR], get=lambda path: R.said(text.strip().splitlines()[-1], created_at=now, updated_at=now), now=now)
    print("stand-in approval at %s: exit %d" % (now, code))
    print("commit %s, Python %s" % (subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=clone, capture_output=True, text=True).stdout.strip(), sys.version.split()[0]))
    start = len(L.read_ledger())
    codes = [code] + [run("library/librarian.py", *c) for c in (["crawl", "estate" if "--estate" in argv else "all"], ["admit"], ["recheck"], ["fold"])]
    codes.append(run("library/examiner.py", "library/examiner_contract.json"))
    first = evidence()
    sizes = sorted(first.values())
    print("evidence of one run: %d files, %d bytes, the largest %d" % (len(sizes), sum(sizes), sizes[-1]))
    ev = L.read_ledger()
    kind = {e["id"]: e["entry"]["check"]["type"] for e in ev if e["event"] == "QUARANTINE"}
    made = collections.Counter((kind[e["id"]], e["event"] + " " + (e.get("reason") or e.get("outcome") or "")) for e in ev[start:] if e["event"] != "QUARANTINE")
    for (k, what), n in sorted(made.items()):
        print("   %-14s %-30s %d" % (k, what.strip(), n))
    print("new candidates: %s" % dict(collections.Counter(kind[e["id"]] for e in ev[start:] if e["event"] == "QUARANTINE")))
    codes += [run("library/librarian.py", "recheck"), run("library/examiner.py", "library/examiner_contract.json")]
    new = {f: n for f, n in evidence().items() if f not in first}
    by = collections.Counter()
    for f in new:
        with open(os.path.join(folder, f), encoding="utf-8") as fh:
            by[json.load(fh)["key"].split(":")[0]] += 1
    print("a second re-check added %d files, %d bytes: %s" % (len(new), sum(new.values()), dict(by)))
    web = len({e["entry"]["check"]["url"] for e in ev if e["event"] == "QUARANTINE" and e["entry"]["check"]["type"] == "api_field"})
    print("exit codes %s; web pages on the shelf %d" % (codes, web))
    ok = not any(codes)
    print("P17 every decision rebuilt from stored files, twice: %s" % ("HELD" if ok else "REFUTED"))
    return 0 if ok else 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    finally:
        shutil.rmtree(R.SCRATCH, ignore_errors=True)
