"""note088: what does each count in that note count? Asked by Claude Duet on 2026-12-24 (its answer D8).

  python scripts/note088_counts.py

Reads the ledger's first 2,018 events, as note 088 registered them. It counts and judges nothing.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. Self-tested.
"""
import collections
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "library"))
import librarian as L  # noqa: E402

EVENTS, BOUNDARY = 2018, 1491
NAMES = {"api_field": "ask a web source", "file_contains": "read a file", "reproduce": "run a program", "exists": "only ask whether something exists"}


def total(parts):
    """'7 = 3 this + 4 that': the sum is computed here, never typed."""
    return "%d = %s" % (sum(n for n, _ in parts), " + ".join("%d %s" % p for p in parts))


def main():
    with open(L.LEDGER, "rb") as fh:
        ev = [json.loads(x) for x in fh.read().splitlines()[:EVENTS]]
    kind = {e["id"]: e["entry"]["check"]["type"] for e in ev if e["event"] == "QUARANTINE"}
    place = {}
    for e in L.fold(ev, L.parse_iso(ev[-1]["at"]))["entries"]:
        shelf = e.get("admitted_at") and not e.get("superseded_by") and not e.get("held")
        place[e["id"]] = "on the shelf" if shelf else "waiting at the door" if e["decision"] in ("QUARANTINE", "UNREACHABLE") else "rejected or replaced"
    order = ("on the shelf", "waiting at the door", "rejected or replaced")
    made = [(i, e) for i, e in enumerate(ev) if e["event"] != "QUARANTINE"]
    since = [e for i, e in made if i >= BOUNDARY]
    named = {x for e in since for x in (e["id"], e.get("by")) if x}
    where = lambda ids: collections.Counter(place[i] for i in ids)
    checks = collections.Counter(kind.values())
    print("entries:              ", total([(where(place)[p], p) for p in order]))
    print("  what their checks do:", total([(checks[k], NAMES[k]) for k in ("reproduce", "api_field", "file_contains", "exists")]))
    print("one full run decides on:", total([(where(place)[p], p) for p in order[:2]]))
    print("decisions so far:     ", total([(len(made) - len(since), "up to the last boundary"), (len(since), "since then")]))
    by = collections.Counter(kind[e["id"]] for e in since)
    print("  the later ones, by what the check does:", total([(by[k], NAMES[k]) for k in ("reproduce", "api_field", "file_contains")]))
    print("  the entries they name:", total([(where(named)[p], p) for p in order]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
