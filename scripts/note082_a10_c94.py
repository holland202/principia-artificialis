"""note082 Amendment 10 (P16), clarification C9.4: the G14 scan made inventory-closed, after library/chatgpt/038.
C9-C9.3 and their files are unchanged.

  python scripts/note082_a10_c94.py          print the inventory, its root and the scan; write
                                             results/note082/a10/c9/c9_4.json
  python scripts/note082_a10_c94.py --check  exit 1 unless the inventory root, the counts and the hit set all equal
                                             the pinned values, and c9_4.json is unchanged
  --controls DIR                             scan DIR instead of results/note082/a10/fixture/controls (negative runs)

The inventory is every scanned item as [label, exact id, fixture tree SHA-256] (the C8 generator's tree rule), for the
2,057 C8 cases, the C8.1, C9.1, C9.2 and C9.3 controls, the C1-C5 fixture directories and the base. Its root is the
SHA-256 of the canonical JSON of the sorted list. A rename, a substitution, a removal, an addition or a changed byte
in any scanned fixture changes the root. It imports the C8 generator and C9.3's scan (both unchanged); it imports
neither library/examiner.py nor library/librarian.py. Registration only: nothing here builds an examiner or runs one.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import note082_a10_c8_manifest as G  # noqa: E402
import note082_a10_c93 as S  # noqa: E402

A10 = os.path.join(ROOT, "results", "note082", "a10")
OUT = os.path.join(A10, "c9", "c9_4.json")
INVENTORY_ROOT = "63ce6caaa25472aad12d6f7c5fe9536e69e4d088473560730a49d7b540411dd5"


def inventory(controls_dir):
    items, counts, hits = [], {}, []

    def add(label, cid, files, b):
        counts[label] = counts.get(label, 0) + 1
        items.append([label, cid, G.tree(files)])
        for i in S.scan(files):
            v = b.get("rows", {}).get(str(i)) if b is not None else None
            hits.append([label, cid, i, v[2] if v else ("?" if b is None else "RECONSTRUCTED")])
    m = json.load(open(os.path.join(A10, "c8", "manifest.json"), encoding="utf-8"))
    for c in m["cases"]:
        add("C8", c["case"], G.apply_edit(c["fixture"]["edit"]), c["B"])
    for fn in ("c8/c8_1.json", "c9/c9_1.json", "c9/c9_2.json", "c9/c9_3.json"):
        for c in json.load(open(os.path.join(A10, fn), encoding="utf-8"))["semantic_controls"]:
            add(fn.split("/")[1], c["id"], G.apply_edit(c["fixture"]["edit"]), c["B"])
    for name in sorted(os.listdir(controls_dir)):
        add("C1-C5", name, S.read_tree(os.path.join(controls_dir, name)), None)
    add("base", "base", S.read_tree(os.path.join(A10, "fixture", "base")), {"rows": {}})
    items.sort()
    return items, counts, sorted(hits), G.sha(G.canon(items).encode())


def main(argv):
    cdir = os.path.join(A10, "fixture", "controls")
    if "--controls" in argv:
        cdir = argv[argv.index("--controls") + 1]
    items, counts, hits, root = inventory(cdir)
    print("inventory: %d items; root %s" % (len(items), root))
    print("scan counts: %s" % json.dumps(counts, sort_keys=True))
    ok_root = root == INVENTORY_ROOT
    ok_counts = counts == S.EXPECTED_COUNTS
    ok_hits = hits == S.EXPECTED_HITS
    print("inventory root as pinned: %s; counts as expected: %s; hit set as expected: %s" % (ok_root, ok_counts, ok_hits))
    rec = {
        "about": "note082 Amendment 10 (P16), clarification C9.4: the inventory-closed G14 scan, after "
                 "library/chatgpt/038. Registration only: nothing here was built or run. Written by Claude (Anthropic, "
                 "Claude Opus 5.5) at Chad Holland's direction; human validation: not performed.",
        "tree_rule": "scripts/note082_a10_c8_manifest.py tree(): SHA-256 of canonical JSON of sorted [path, SHA-256]",
        "root_rule": "SHA-256 of canonical JSON of the sorted list of [label, exact id, tree]",
        "inventory_root": root, "counts": counts, "hits": hits, "inventory": items,
    }
    text = json.dumps(rec, sort_keys=True, indent=1, ensure_ascii=True) + "\n"
    if "--check" in argv:
        same = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == text
        print("c9_4 %s" % ("unchanged" if same else "DIFFERS"))
        return 0 if (ok_root and ok_counts and ok_hits and same) else 1
    if not (ok_counts and ok_hits):
        print("CHECK FAILED")
        return 1
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    print("c9_4 sha256 %s" % G.sha(text.encode()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
