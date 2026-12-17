"""note082 Amendment 10 (P16), clarification C9.2: G14 frozen after library/chatgpt/036, written alongside C9 and C9.1
without changing them.

  python scripts/note082_a10_c92.py          write results/note082/a10/c9/c9_2.json
  python scripts/note082_a10_c92.py --check  rebuild and compare; exit 1 on any difference

c9_2.json's two controls replace C9.1's S39c expectation and add S39d; every other C9.1 control is unchanged. It
imports the C8 generator and the C8.1 helpers (both unchanged); it imports neither library/examiner.py nor
library/librarian.py. Registration only: nothing here builds an examiner or runs one.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import note082_a10_c8_manifest as G  # noqa: E402
import note082_a10_c81 as C  # noqa: E402

OUT = os.path.join(ROOT, "results", "note082", "a10", "c9", "c9_2.json")
C91 = os.path.join(ROOT, "results", "note082", "a10", "c9", "c9_1.json")


def build_controls():
    C.CONTROLS.clear()
    d = G.D
    C.control("S39c", "d6 plog = [2, the real digest of the 2-row prefix]; d6's at (2026-12-15T06:00) is earlier than "
              "log row 1's at (2026-12-15T12:30)",
              lambda fx: C.rec_edit(fx, d["d6"], lambda r: r.update(plog=[2, fx.digest(2)])),
              {12: "RETROACTIVE", 13: "BLOCKED", 15: "BLOCKED"},
              note="G14 as frozen in C9.2: the prefix holds a row written after the decision, so d6 is RETROACTIVE, "
                   "e3 is tainted (d7, d9 BLOCKED), and the prefix does not advance the count (d8, n=1, stays "
                   "RECONSTRUCTED). Replaces C9.1's expectation for the same fixture")

    def s39d(fx):
        C.rec_edit(fx, d["d6"], lambda r: r.update(at="2026-12-15T13:00:00Z", plog=[2, fx.digest(2)]))
        C.rec_edit(fx, d["d7"], lambda r: r.update(at="2026-12-15T14:00:00Z"))
        C.rec_edit(fx, d["d8"], lambda r: r.update(at="2026-12-15T15:00:00Z"))
    C.control("S39d", "d6 at 2026-12-15T13:00 with plog = [2, the real 2-row digest] (log row 1, at 12:30, precedes "
              "it); d7 moved to 14:00 and d8 to 15:00, their n=1 pins unchanged",
              s39d, {12: "RECONSTRUCTED", 13: "RETROACTIVE", 14: "RETROACTIVE", 15: "BLOCKED"},
              note="R10 positive arm, causally valid: a verified, temporally valid n=2 prefix advances the count, so "
                   "the later n=1 decisions d7 and d8 are RETROACTIVE (C2.1 step 5); d9 depends on d7 and is "
                   "BLOCKED; d10 (n=2) is RECONSTRUCTED")


def build():
    build_controls()
    return {
        "about": "note082 Amendment 10 (P16), clarification C9.2: G14 frozen after library/chatgpt/036. C9 and C9.1 "
                 "files unchanged; S39c's expectation here replaces C9.1's, S39d is new. Registration only: nothing "
                 "here was built or run. Written by Claude (Anthropic, Claude Opus 5.5) at Chad Holland's direction; "
                 "human validation: not performed.",
        "c9_1_sha256": G.sha(open(C91, "rb").read()),
        "base": {"path": "results/note082/a10/fixture/base", "tree": G.BASE_TREE},
        "rows_rule": "as C8.1",
        "g14_rule": "C2.1 step 5, new first clause: a decision whose plog prefix verifies but contains a policy-log "
                    "row whose at (a strict timestamp) is later than the decision's own at is RETROACTIVE. Equal "
                    "times are allowed. Rows whose at is not a strict timestamp are left to the existing selection "
                    "rules. A decision failing this clause does not advance the highest verified count (R10), and its "
                    "named ids are tainted under the existing failure rule.",
        "planted_defects": {
            "M44": "the highest verified count never advanced, or advanced only by n=1: caught by S39d (replaces "
                   "C9.1's S39c for this defect)",
            "M45": "G14 not applied (a prefix holding a later row accepted): caught by S39c",
            "M46": "a temporally invalid prefix advances the count: caught by S39c row 14",
        },
        "semantic_controls": C.CONTROLS,
    }


def main(argv):
    m = build()
    bad = [c["id"] for c in m["semantic_controls"]
           if G.tree(G.apply_edit(c["fixture"]["edit"])) != c["fixture"]["tree"]]
    print("edit replay: %d of %d pinned controls rebuild their fixture tree from the base and the edit alone"
          % (len(m["semantic_controls"]) - len(bad), len(m["semantic_controls"])))
    c91 = {c["id"]: c for c in json.load(open(C91, encoding="utf-8"))["semantic_controls"]}
    same = m["semantic_controls"][0]["fixture"]["tree"] == c91["S39c"]["fixture"]["tree"]
    print("S39c is the same fixture as C9.1's S39c: %s" % same)
    if bad or not same:
        return 1
    text = json.dumps(m, sort_keys=True, indent=1, ensure_ascii=True) + "\n"
    if "--check" in argv:
        ok = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == text
        print("c9_2 %s" % ("unchanged" if ok else "DIFFERS"))
        return 0 if ok else 1
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    for c in m["semantic_controls"]:
        print("  %-5s exit %d  %s" % (c["id"], c["B"]["exit"], json.dumps(c["B"]["rows"], sort_keys=True)))
    print("c9_2 sha256 %s" % G.sha(text.encode()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
