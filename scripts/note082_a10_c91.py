"""note082 Amendment 10 (P16), clarification C9.1: correction to C9 after library/chatgpt/035, written alongside C9
without changing it.

  python scripts/note082_a10_c91.py          write results/note082/a10/c9/c9_1.json
  python scripts/note082_a10_c91.py --check  rebuild and compare; rebuild every pinned control from the base and its
                                             edit alone; check that every NO_RESULT control has B.exit 1; exit 1 on
                                             any difference

c9_1.json's semantic_controls replace c9.json's for scoring; c9.json stays as committed (its S36 and S37 carry
B.exit 0, the error this corrects). It imports the C8 generator and the C8.1 helpers (both unchanged); it imports
neither library/examiner.py nor library/librarian.py. Registration only: nothing here builds an examiner or runs one.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import note082_a10_c8_manifest as G  # noqa: E402
import note082_a10_c81 as C  # noqa: E402

OUT = os.path.join(ROOT, "results", "note082", "a10", "c9", "c9_1.json")
C9 = os.path.join(ROOT, "results", "note082", "a10", "c9", "c9.json")
NO_RESULT = {"S36": "contract", "S37": "contract"}


def build_controls():
    C.CONTROLS.clear()
    d = G.D
    lines = len(G.Fx().ledger)

    def bound(n):
        return lambda fx: C.contract_edit(fx, lambda c: c["boundary"].update(lines=n))
    C.control("S36", "contract boundary.lines = -1 (an integer below 0)", bound(-1), {},
              note="R8: NO_RESULT contract, exit 1, no rows")
    C.control("S37", "contract boundary.lines = %d (one more than the ledger's %d lines)" % (lines + 1, lines),
              bound(lines + 1), {}, note="R8: NO_RESULT contract, exit 1, no rows")
    for c in C.CONTROLS:
        c["B"] = {"exit": 1, "rows": {}, "no_result": NO_RESULT[c["id"]]}

    def dup(row, change, at="2026-12-16T03:00:00Z"):
        def b(fx):
            r = fx.rec(row)
            r["at"] = at
            change(r["entry"])
            fx.ledger.append(G.canon(r).encode())
        return b

    def claim(e):
        e["claim"] = e["claim"] + " (a different entry under the same id)"

    def title(e):
        e["title"] = e["title"] + " (retitled)"
    C.control("S38", "row 17: QUARANTINE with e1's id (446eeca45b1b) and its claim changed, at 03:00 on 2026-12-16",
              dup(2, claim), {17: "IDENTITY_CONFLICT"}, lines + 1,
              note="R9': adjacent to G5 (a changed claim would also fail a future id-vs-entry_id rule)")
    C.control("S38b", "row 17: QUARANTINE with e1's id and only its title changed (kind, source.ref and claim, the "
              "inputs of the writer's entry_id, unchanged), at 03:00 on 2026-12-16",
              dup(2, title), {17: "IDENTITY_CONFLICT"}, lines + 1,
              note="R9': the discriminator for M40 that does not depend on G5")
    C.control("S38c", "row 17: QUARANTINE repeating e1's id with an entry identical to row 2's, at 03:00 on "
              "2026-12-16", dup(2, lambda e: None), {17: "RECORD"}, lines + 1,
              note="R9': an identical entry under its own id is idempotent: RECORD, nothing changes")

    def taint(conflict):
        def b(fx):
            if conflict:
                dup(3, claim)(fx)
            C.check_e2(fx, G.B_ID, 2)
        return b
    C.control("S38t", "row 17: QUARANTINE with e2's id (12f0367ec078) and its claim changed, at 03:00 on 2026-12-16; "
              "row 18: CHECK PASS of e2 at 06:00 citing B over the 2-row prefix, clean P3 observation",
              taint(True), {17: "IDENTITY_CONFLICT", 18: "BLOCKED"}, lines + 2,
              note="R9': the conflicting id is tainted under the existing failure rule; a later decision naming it "
                   "is BLOCKED")
    C.control("S38tc", "clean counterpart of S38t: row 17 is the CHECK PASS of e2 alone", taint(False),
              {17: "RECONSTRUCTED"}, lines + 1)
    C.control("S39", "d6 plog = [2, 64 zeros] (well-shaped, count within the log, digest wrong)",
              lambda fx: C.rec_edit(fx, d["d6"], lambda r: r.update(plog=[2, "0" * 64])),
              {12: "TAMPERED", 13: "BLOCKED", 15: "BLOCKED"},
              note="R10: an unverified prefix does not advance the highest verified count; row 14 stays "
                   "RECONSTRUCTED")
    C.control("S39c", "d6 plog = [2, the real digest of the 2-row prefix] (verifies)",
              lambda fx: C.rec_edit(fx, d["d6"], lambda r: r.update(plog=[2, fx.digest(2)])),
              {12: "RECONSTRUCTED", 13: "RETROACTIVE", 14: "RETROACTIVE", 15: "BLOCKED"},
              note="R10 positive arm: a verified higher prefix advances the count, so d7 and d8 (n=1) are "
                   "RETROACTIVE (C2.1 step 5); d9 depends on d7's supersession and is BLOCKED; d10 (n=2) is "
                   "RECONSTRUCTED. Row 1's own at (2026-12-15T12:30) is later than d6's at (06:00): see G14")


def build():
    build_controls()
    return {
        "about": "note082 Amendment 10 (P16), clarification C9.1: correction to C9 after library/chatgpt/035. C9's "
                 "file is unchanged; these controls replace its semantic_controls for scoring. Registration only: "
                 "nothing here was built or run. Written by Claude (Anthropic, Claude Opus 5.5) at Chad Holland's "
                 "direction; human validation: not performed.",
        "c9_sha256": G.sha(open(C9, "rb").read()),
        "base": {"path": "results/note082/a10/fixture/base", "tree": G.BASE_TREE},
        "rows_rule": "as C8.1; a NO_RESULT control has B {exit 1, rows {}, no_result <what>}",
        "identity_conflict": "IDENTITY_CONFLICT: a QUARANTINE, valid in shape, whose id was already quarantined with "
                             "a different entry (canonical JSON). Exit 1. The first entry stays; the id is tainted "
                             "under the existing failure rule (later decisions naming it are BLOCKED). Checked after "
                             "steps 1-2 of C2.1; a QUARANTINE has no plog, policy or observation.",
        "gaps_added": {"G14": "a decision whose verified plog prefix contains a policy-log row whose at is later than "
                              "the decision's own at (S39c's row 12). No registered rule judges it; not decided"},
        "planted_defects": {
            "M39": "the boundary range check skipped: caught by S36 and S37",
            "M40": "a different entry under an existing id accepted as RECORD: caught by S38 and S38b (S38b does not "
                   "depend on G5)",
            "M41": "an identical replayed entry refused (over-refusal): caught by S38c",
            "M42": "the highest verified count advanced by an unverified prefix: caught by S39",
            "M43": "an identity conflict reported but the id not tainted: caught by S38t (S38tc its counterpart)",
            "M44": "the highest verified count never advanced, or advanced only by n=1: caught by S39c",
        },
        "semantic_controls": C.CONTROLS,
    }


def main(argv):
    m = build()
    bad = [c["id"] for c in m["semantic_controls"]
           if G.tree(G.apply_edit(c["fixture"]["edit"])) != c["fixture"]["tree"]]
    print("edit replay: %d of %d pinned controls rebuild their fixture tree from the base and the edit alone"
          % (len(m["semantic_controls"]) - len(bad), len(m["semantic_controls"])))
    nr = [c["id"] for c in m["semantic_controls"] if "no_result" in c["B"] and c["B"]["exit"] != 1]
    print("NO_RESULT controls with B.exit 1: %d of %d" % (
        len([c for c in m["semantic_controls"] if "no_result" in c["B"]]) - len(nr), len(NO_RESULT)))
    if bad or nr or len([c for c in m["semantic_controls"] if "no_result" in c["B"]]) != len(NO_RESULT):
        print("CHECK FAILED: edit replay %s, NO_RESULT exit %s" % (bad, nr))
        return 1
    text = json.dumps(m, sort_keys=True, indent=1, ensure_ascii=True) + "\n"
    if "--check" in argv:
        same = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == text
        print("c9_1 %s" % ("unchanged" if same else "DIFFERS"))
        return 0 if same else 1
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    for c in m["semantic_controls"]:
        print("  %-6s exit %d  %s" % (c["id"], c["B"]["exit"], json.dumps(c["B"].get("rows"), sort_keys=True)))
    print("planted defects: %s" % ", ".join(sorted(m["planted_defects"])))
    print("c9_1 sha256 %s" % G.sha(text.encode()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
