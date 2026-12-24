"""note088, before registration (C-FEAS): what would a fully explained run need? Counts only; no check is run or judged.

  python scripts/note088_feasibility.py

Reads the committed ledger (first 2,018 events) and Amendment 7's recorded observations. It folds the ledger to see which
entries a re-check would visit, and it never calls admission, a re-check, the classifiers or the examiner.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. Self-tested.
"""
import collections
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "library"))
import librarian as L  # noqa: E402

EVENTS, BOUNDARY = 2018, 1491


def count(xs):
    return json.dumps(dict(sorted(collections.Counter(xs).items())))


def main():
    with open(L.LEDGER, "rb") as fh:
        raw = b"".join(fh.read().splitlines(keepends=True)[:EVENTS])
    ev = [json.loads(x) for x in raw.splitlines()]
    with open(os.path.join(ROOT, "results", "note082", "a7", "observations.json"), "rb") as fh:
        obs_raw = fh.read()
    obs = json.loads(obs_raw)
    entry = {e["id"]: e["entry"] for e in ev if e["event"] == "QUARANTINE"}
    kind = {i: e["check"]["type"] for i, e in entry.items()}
    print("ledger: %d events, sha256 %s" % (len(ev), hashlib.sha256(raw).hexdigest()))
    print("observations of Amendment 7: %d, sha256 %s" % (len(obs), hashlib.sha256(obs_raw).hexdigest()))
    print("entries %d by check: %s" % (len(entry), count(kind.values())))
    print("rejections in the ledger: %s" % count("%s %s" % (e["reason"], kind[e["id"]]) for e in ev if e["event"] == "REJECT"))
    gap = [e for e in ev[BOUNDARY:] if e["event"] != "QUARANTINE"]
    named = {x for e in gap for x in (e["id"], e.get("by")) if x}
    print("decisions since the boundary: %d, by check: %s, naming %d entries, %d of them with a policy" % (
        len(gap), count(kind[e["id"]] for e in gap), len(named), sum("policy" in e for e in gap)))
    now = L.fold(ev, L.parse_iso(ev[-1]["at"]))["entries"]
    live = [e for e in now if e.get("admitted_at") and not e.get("superseded_by") and not e.get("held")]
    wait = [e for e in now if e["decision"] in ("QUARANTINE", "UNREACHABLE")]
    print("a re-check visits %d entries: %s" % (len(live), count(e["check"]["type"] for e in live)))
    print("  of them named by a decision since the boundary: %d" % sum(e["id"] in named for e in live))
    print("  of them with an observation in Amendment 7's record: %s" % count(
        e["check"]["type"] for e in live if L.Observer.key(e["check"]) in obs))
    print("an admission run visits %d entries: %s; named since the boundary: %d" % (
        len(wait), count(e["check"]["type"] for e in wait), sum(e["id"] in named for e in wait)))
    print("different things to look at in one full run: %d" % len({L.Observer.key(e["check"]) for e in live + wait}))
    print("shapes in the record: %s" % count("%s %s" % (k.split(":")[0], "+".join(sorted(v))) for k, v in obs.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
