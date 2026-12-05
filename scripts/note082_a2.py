#!/usr/bin/env python3
"""note082 Amendment 2 run: the wider verdict parser over the estate, appended to the library.

  python scripts/note082_a2.py      live: crawl the estate, admit new entries, append to the ledger

Prints A2-P1..P5 as registered in research_notes/note082_veritas_library.md (Amendment 2).
Self-tested; Claude (Anthropic, Opus 5.5) at Chad Edward Holland's direction.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "library"))
import librarian as L  # noqa: E402


def main():
    now = L.utc_now()
    at = L.iso(now)
    print("note082 A2 | %s | crawled %s" % (L.VERSION, at))
    held = {}
    held["A2-P1"] = L.parser_selftest()

    before_events = L.read_ledger()
    before = L.fold(before_events, now)
    known = {e["id"] for e in before["entries"]}
    old_estate = {e["id"] for e in before["entries"]
                  if e["kind"] in ("finding", "fact") and e["check"]["type"] == "reproduce" and e.get("admitted_at")}

    cands = L.crawl_estate(L.Observer())
    q = L.quarantine_events(cands, at)
    cand_ids = {ev["id"] for ev in q}
    missing_old = sorted(old_estate - cand_ids)
    # an old entry may legitimately vanish only if its line is no longer printed; report every one
    held["A2-P2"] = not missing_old
    print("  A2-P2 previously admitted estate findings/facts: %d; regenerated with the same id: %d; missing: %s"
          % (len(old_estate), len(old_estate & cand_ids), missing_old))

    new_q = [ev for ev in q if ev["id"] not in known]
    print("  new estate candidates: %d (of %d crawled)" % (len(new_q), len(q)))
    for ev in new_q:
        print("    + %s %-7s %s" % (ev["id"], ev["entry"]["kind"], ev["entry"]["claim"][:120]))
    decided = L.admit_pending(new_q, L.Observer(), at)  # a fresh observer: admission re-runs the scripts
    adm = sum(1 for e in decided if e["event"] == "ADMIT")
    unr = sum(1 for e in decided if e["event"] == "CHECK" and e.get("outcome") == "UNREACHABLE")
    denom = len(new_q) - unr
    held["A2-P3"] = denom > 0 and adm / denom >= 0.95
    print("  A2-P3 first-pass admission of new candidates: %d/%d = %.4f" % (adm, denom, adm / denom if denom else 0))
    for e in decided:
        if e["event"] == "REJECT":
            print("    rejected: %s %s %s" % (e["id"], e["reason"], e.get("note", "")))

    L.append(new_q + decided)
    after = L.fold(L.read_ledger(), now)
    L.write_catalog(after)

    def scripts_with(cat):
        s = set()
        for e in cat["entries"]:
            if e["state"] in ("FRESH", "AGING", "STALE") and e["check"]["type"] == "reproduce" and \
                    (e["kind"] == "finding" or e.get("title", "").endswith("verdict")):
                s.add(e["source"]["ref"])
        return s
    b, a = scripts_with(before), scripts_with(after)
    held["A2-P4"] = len(a) > 4
    print("  A2-P4 scripts with an admitted finding or VERDICT fact: before %d, after %d" % (len(b), len(a)))
    for r in sorted(a):
        print("    %s" % r)
    sab = [L.parse_line(line) for line, want in L.PARSER_CASES if want is None]
    held["A2-P5"] = all(x is None for x in sab)
    print("  A2-P5 must-not lines parse to nothing (the parser takes no sabotage switch, so this is true by construction)")
    for p in ("A2-P1", "A2-P2", "A2-P3", "A2-P4", "A2-P5"):
        print("  %s  %s" % (p, "HELD" if held[p] else "REFUTED"))
    print("VERDICT %d of 5 as registered" % sum(held.values()))
    print("catalog: %s" % after["counts"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
