"""note082 Amendment 10 (P16), clarification C9: the cases ChatGPT's build audit (library/chatgpt/034) asked to be
registered before any repair, written alongside C8 and C8.1 without changing them.

  python scripts/note082_a10_c9.py          write results/note082/a10/c9/c9.json
  python scripts/note082_a10_c9.py --check  rebuild and compare; rebuild every pinned control from the base and its
                                            edit alone; exit 1 on any difference

It imports the C8 generator (unchanged) and the C8.1 helpers (unchanged); it imports neither library/examiner.py nor
library/librarian.py. Registration only: nothing here builds an examiner or runs one.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import note082_a10_c8_manifest as G  # noqa: E402
import note082_a10_c81 as C  # noqa: E402

OUT = os.path.join(ROOT, "results", "note082", "a10", "c9", "c9.json")
C81 = os.path.join(ROOT, "results", "note082", "a10", "c8", "c8_1.json")
MANIFEST = os.path.join(ROOT, "results", "note082", "a10", "c8", "manifest.json")


def build_controls():
    C.CONTROLS.clear()
    d = G.D
    lines = len(G.Fx().ledger)

    def bound(n):
        return lambda fx: C.contract_edit(fx, lambda c: c["boundary"].update(lines=n))
    # R8: NO_RESULT has no rows; B is {exit 1, rows {}} plus the printed line, recorded in "no_result"
    C.control("S36", "contract boundary.lines = -1 (an integer below 0)", bound(-1), {},
              note="R8: NO_RESULT contract, exit 1, no rows")
    C.control("S37", "contract boundary.lines = %d (one more than the ledger's %d lines)" % (lines + 1, lines),
              bound(lines + 1), {}, note="R8: NO_RESULT contract, exit 1, no rows")

    def dup(change_claim, at="2026-12-16T03:00:00Z"):
        def b(fx):
            r = fx.rec(2)  # e1's QUARANTINE
            r["at"] = at
            if change_claim:
                r["entry"]["claim"] = r["entry"]["claim"] + " (a different entry under the same id)"
            fx.ledger.append(G.canon(r).encode())
        return b
    C.control("S38", "row 17: QUARANTINE with e1's id (446eeca45b1b) and a different entry (claim changed), at 03:00 "
              "on 2026-12-16", dup(True), {17: "MALFORMED"}, lines + 1,
              note="R9: a different entry under an existing id fails closed; the first entry stays the one later "
                   "decisions use")
    C.control("S38c", "row 17: QUARANTINE repeating e1's id with an entry identical to row 2's, at 03:00 on "
              "2026-12-16 (an exact replay of the entry)", dup(False), {17: "RECORD"}, lines + 1,
              note="R9: an identical entry under its own id is idempotent: RECORD, nothing changes")
    C.control("S39", "d6 plog = [2, 64 zeros] (well-shaped, count within the log, digest wrong); d8 (row 14, n=1, "
              "unrelated to e3) unchanged",
              lambda fx: C.rec_edit(fx, d["d6"], lambda r: r.update(plog=[2, "0" * 64])),
              {12: "TAMPERED", 13: "BLOCKED", 15: "BLOCKED"},
              note="R10: an unverified prefix does not advance the highest verified count; row 14 stays "
                   "RECONSTRUCTED (a build that advanced it would give RETROACTIVE on 14)")


def build():
    build_controls()
    return {
        "about": "note082 Amendment 10 (P16), clarification C9: cases registered after library/chatgpt/034, before any "
                 "repair. C8, C8.1 and their files are unchanged. Registration only: nothing here was built or run. "
                 "Written by Claude (Anthropic, Claude Opus 5.5) at Chad Holland's direction; human validation: not "
                 "performed.",
        "c8_manifest_sha256": G.sha(open(MANIFEST, "rb").read()),
        "c8_1_sha256": G.sha(open(C81, "rb").read()),
        "base": {"path": "results/note082/a10/fixture/base", "tree": G.BASE_TREE},
        "rows_rule": "as C8.1",
        "no_result": {"S36": "NO_RESULT contract", "S37": "NO_RESULT contract"},
        "p16_p3_alternatives": {
            "why": "P16-P3 is REFUTED at f20e09d (R6: the committed contract has no code_allowlist). The refutation is "
                   "kept. code_allowlist is owner-set (C4); which alternative applies is Chad Holland's decision.",
            "owner adds code_allowlist [] to library/examiner_contract.json": "P16-P3r: P16-P3 as registered, re-run "
                   "on that contract: every decision event is UNPINNED, RECONSTRUCTED is 0, exit 3 (the A10 harness's "
                   "earlier HELD line read: 1491 events, 1116 decisions; UNPINNED 1491; RECONSTRUCTED 0; exit 3)",
            "owner leaves the contract unchanged": "P16-P3 stays REFUTED; NO_RESULT contract, exit 1 is the "
                   "recorded behaviour; no AI may read a missing allowlist as empty",
        },
        "planted_defects": {
            "M39": "the boundary range check skipped (an integer of any value accepted): caught by S36 and S37",
            "M40": "a different entry under an existing QUARANTINE id accepted as RECORD: caught by S38",
            "M41": "an identical replayed entry refused (over-refusal of M40's fix): caught by S38c",
            "M42": "the highest verified count advanced by a decision whose prefix did not verify: caught by S39",
        },
        "semantic_controls": C.CONTROLS,
    }


def main(argv):
    m = build()
    bad = [c["id"] for c in m["semantic_controls"]
           if G.tree(G.apply_edit(c["fixture"]["edit"])) != c["fixture"]["tree"]]
    print("edit replay: %d of %d pinned controls rebuild their fixture tree from the base and the edit alone"
          % (len(m["semantic_controls"]) - len(bad), len(m["semantic_controls"])))
    if bad:
        print("EDIT REPLAY FAILED: %s" % bad)
        return 1
    text = json.dumps(m, sort_keys=True, indent=1, ensure_ascii=True) + "\n"
    if "--check" in argv:
        same = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == text
        print("c9 %s" % ("unchanged" if same else "DIFFERS"))
        return 0 if same else 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    print("pinned controls: %s" % ", ".join(c["id"] for c in m["semantic_controls"]))
    print("planted defects: %s" % ", ".join(sorted(m["planted_defects"])))
    print("c9 sha256 %s" % G.sha(text.encode()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
