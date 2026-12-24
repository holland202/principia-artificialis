"""note089 P8: the weekly library run on live sources, under a stand-in approval, and what it says about each paper.

  python scripts/note089_rehearsal.py      note 088's rehearsal (crawl, admit, re-check, examine, twice), then P8

Nothing leaves the scratch clone: no commit, no push, no approval. The numbers depend on the day and the network, so they are a log, not a replay.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. Self-tested.
"""
import collections
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import note088_rehearsal as H  # noqa: E402
import note089_reference as N  # noqa: E402

R = H.R


def main(argv):
    code = H.main(argv)
    lib = os.path.join(R.SCRATCH, "clone", "library")
    ev = R.events_of(R.read(lib, "ledger.jsonl"))
    start = R.read(R.LIB, "ledger.jsonl").count(b"\n")
    entry = {e["id"]: e["entry"] for e in ev if e["event"] == "QUARANTINE"}
    runs = collections.defaultdict(list)
    for e in ev[start:]:
        if e["event"] != "QUARANTINE" and entry[e["id"]]["kind"] == "paper":
            runs[e["at"]].append((entry[e["id"]]["source"]["ref"].split(":", 1)[-1], e.get("outcome") or e["event"], e, json.loads(R.read(lib, "observations", e["obs"] + ".json"))))
    ok = {"the run and the examiner": code == 0}
    for at, made in sorted(runs.items()):
        door = any(e["event"] != "CHECK" for _, _, e, _ in made)
        print("%s %s, %d papers: %s" % (at, "at the door" if door else "re-check", len(made), dict(sorted(collections.Counter(what for _, what, _, _ in made).items()))))
        for i, what, e, seen in made:
            if what == "RENAMED":
                print("   RENAMED     arXiv:%s, v%d today; the library's title is that of v%d\n      library: %s\n      today:   %s" % (
                    i, seen["version"], seen["older"].index(entry[e["id"]]["check"]["equals"]) + 1, entry[e["id"]]["check"]["equals"], seen["value"]))
            elif what not in ("PASS", "ADMIT"):
                print("   %-11s %s: %s" % (what, i, seen.get("unreachable") or "%s, versions seen: %s" % (seen.get("value"), seen.get("version"))))
        if not door:
            says = {i: what for i, what, _, _ in made}
            ok["the six, " + at] = all(says.get(i) in ("RENAMED", "UNREACHABLE") for i in N.CHANGED)
            ok["none FAILED, " + at] = "FAIL" not in says.values()
    print("P8 %s" % ("HELD" if len(ok) == 5 and all(ok.values()) else "REFUTED: " + ", ".join(k for k in ok if not ok[k]) if len(ok) == 5 else "NOT JUDGED: %s" % ok))
    return 0 if len(ok) == 5 and all(ok.values()) else 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    finally:
        shutil.rmtree(R.SCRATCH, ignore_errors=True)
