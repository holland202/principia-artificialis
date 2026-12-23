"""note082 Amendment 10 (P16), clarification C9.5: two controls for build readings that C9 to C9.4 leave open.

  python scripts/note082_a10_c95.py          write results/note082/a10/c9/c9_5.json and print the controls
  python scripts/note082_a10_c95.py --check  exit 1 unless both rebuild from the base and their edit, and the file is unchanged

Written before the repair. It imports the C8 generator (unchanged) and reads C9.1's S36 and C9.2's S39c; it imports
neither library/examiner.py nor library/librarian.py. C9 to C9.4 and their files are unchanged.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import note082_a10_c8_manifest as G  # noqa: E402

C9 = os.path.join(ROOT, "results", "note082", "a10", "c9")
OUT = os.path.join(C9, "c9_5.json")
NOWHERE = "f" * 64  # names no stored policy


def edit_of(fn, cid):
    with open(os.path.join(C9, fn), encoding="utf-8") as fh:
        return next(c["fixture"]["edit"] for c in json.load(fh)["semantic_controls"] if c["id"] == cid)


def control(cid, change, edit, b, note):
    files = G.apply_edit(edit)
    changed = {p: G.sha(x) for p, x in sorted(files.items()) if G.FILES.get(p) != x}
    removed = sorted(set(G.FILES) - set(files))
    return {"id": cid, "change": change, "B": b, "note": note, "scored": True,
            "fixture": {"edit": edit, "tree": G.tree(files), "changed": changed, "removed": removed}}


def build():
    s36 = json.loads(json.dumps(edit_of("c9_1.json", "S36")))
    s36["store"]["policy_log.jsonl"] = None
    s39c = json.loads(json.dumps(edit_of("c9_2.json", "S39c")))
    row = json.loads(s39c["ledger_lines"]["12"])
    row["policy"] = NOWHERE
    s39c["ledger_lines"]["12"] = G.canon(row)
    e3, e1 = row["id"], G.BASE_ROWS[13][1]
    return {
        "about": "note082 A10 C9.5: controls for two build readings, pinned before the repair",
        "semantic_controls": [
            control("S40", "contract boundary.lines = -1 (as S36) and no policy log", s36,
                    {"exit": 1, "no_result": "contract", "rows": {}},
                    "reading (a): the contract is judged whole, R8 included, before the policy log is asked for"),
            control("S41", "S39c with d6 citing a policy id that names no stored policy", s39c,
                    {"exit": 1, "rows": {"12": ["ADMIT", e3, "MISSING"], "13": ["SUPERSEDE", e1, "BLOCKED"],
                                         "15": ["CHECK", e3, "BLOCKED"]}},
                    "reading (b): d6 fails at step 3 (MISSING) before G14 is reached, and its prefix still holds a row "
                    "written after it, so it does not advance the count: d8 (n=1) stays RECONSTRUCTED"),
        ],
        "planted_defects": {
            "M48": "the policy log asked for before the contract's range is judged: caught by S40",
            "M49": "a prefix holding a later row advances the count when its decision fails an earlier step: caught by S41",
        },
    }


def main(argv):
    d = build()
    text = json.dumps(d, sort_keys=True, indent=1, ensure_ascii=True) + "\n"
    ok = sum(G.tree(G.apply_edit(c["fixture"]["edit"])) == c["fixture"]["tree"] for c in d["semantic_controls"])
    print("edit replay: %d of %d pinned controls rebuild their fixture tree from the base and the edit alone"
          % (ok, len(d["semantic_controls"])))
    for c in d["semantic_controls"]:
        shown = "NO_RESULT %s" % c["B"]["no_result"] if "no_result" in c["B"] else json.dumps(c["B"]["rows"], sort_keys=True)
        print("  %s  exit %d  %s" % (c["id"], c["B"]["exit"], shown))
    print("planted defects: %s" % ", ".join(sorted(d["planted_defects"])))
    print("c9_5 sha256 %s" % G.sha(text.encode()))
    if "--check" in argv:
        try:
            with open(OUT, encoding="utf-8") as fh:
                same = fh.read() == text
        except OSError:
            same = False
        print("c9_5 %s" % ("unchanged" if same else "DIFFERS"))
        return 0 if same and ok == len(d["semantic_controls"]) else 1
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
