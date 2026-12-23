"""note082 Amendment 10 (P16), clarification C9.3: the equality boundary of G14 (S39e) and a fail-closed G14 scan,
after library/chatgpt/037. C9, C9.1 and C9.2 and their files are unchanged.

  python scripts/note082_a10_c93.py          write results/note082/a10/c9/c9_3.json and print the scan
  python scripts/note082_a10_c93.py --check  rebuild and compare c9_3.json; re-run the scan and exit 1 if any
                                             inventory is absent, any count differs or the hit set differs

It imports the C8 generator and the C8.1 helpers (both unchanged); it imports neither library/examiner.py nor
library/librarian.py. Registration only: nothing here builds an examiner or runs one.
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import note082_a10_c8_manifest as G  # noqa: E402
import note082_a10_c81 as C  # noqa: E402

A10 = os.path.join(ROOT, "results", "note082", "a10")
OUT = os.path.join(A10, "c9", "c9_3.json")
C92 = os.path.join(A10, "c9", "c9_2.json")
TS = re.compile(r"\A[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z\Z")

# Expected inventory and hits (C9.2's scan, plus c9_3.json); any drift fails --check.
EXPECTED_COUNTS = {"C8": 2057, "c8_1.json": 37, "c9_1.json": 9, "c9_2.json": 2, "c9_3.json": 1, "C1-C5": 48,
                   "base": 1}
EXPECTED_HITS = sorted([
    ["C8", "C8-0103", 12, "MALFORMED"], ["C8", "C8-0271", 8, "MALFORMED"], ["C8", "C8-0438", 16, "MALFORMED"],
    ["C8", "C8-0659", 11, "MALFORMED"], ["C8", "C8-0857", 13, "MALFORMED"], ["C8", "C8-1891", 15, "RETROACTIVE"],
    ["C8", "C8-1891", 16, "RETROACTIVE"], ["c9_1.json", "S39c", 12, "RECONSTRUCTED"],
    ["c9_2.json", "S39c", 12, "RETROACTIVE"]])


def build_controls():
    C.CONTROLS.clear()
    d = G.D

    def s39e(fx):
        C.rec_edit(fx, d["d6"], lambda r: r.update(at="2026-12-15T12:30:00Z", plog=[2, fx.digest(2)]))
        C.rec_edit(fx, d["d7"], lambda r: r.update(at="2026-12-15T13:30:00Z"))
        C.rec_edit(fx, d["d8"], lambda r: r.update(at="2026-12-15T14:30:00Z"))
    C.control("S39e", "d6 at 2026-12-15T12:30:00Z, equal to log row 1's at, with plog = [2, the real 2-row digest]; "
              "d7 moved to 13:30 and d8 to 14:30, their n=1 pins unchanged",
              s39e, {12: "RECONSTRUCTED", 13: "RETROACTIVE", 14: "RETROACTIVE", 15: "BLOCKED"},
              note="G14 equality boundary: equal times are allowed, so d6 verifies and advances the count; d7, d8 "
                   "(n=1) RETROACTIVE; d9 BLOCKED; d10 RECONSTRUCTED. Separates '>' from the off-by-one '>='")


def lines_of(b):
    x = b.split(b"\n")
    return x[:-1] if x and x[-1] == b"" else x


def scan(files):
    led, log = files.get("ledger.jsonl"), files.get("policy_log.jsonl")
    if led is None or log is None:
        return []
    loglines = lines_of(log)
    hits = []
    for i, line in enumerate(lines_of(led)):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if i < 2 or not isinstance(r, dict) or r.get("event") in (None, "QUARANTINE"):
            continue
        p, at = r.get("plog"), r.get("at")
        if not (isinstance(p, list) and len(p) == 2 and type(p[0]) is int and isinstance(at, str) and TS.match(at)):
            continue
        if not 1 <= p[0] <= len(loglines):
            continue
        if hashlib.sha256(b"".join(x + b"\n" for x in loglines[:p[0]])).hexdigest() != p[1]:
            continue
        for x in loglines[:p[0]]:
            try:
                a = json.loads(x).get("at")
            except (ValueError, AttributeError):
                continue
            if isinstance(a, str) and TS.match(a) and a > at:
                hits.append(i)
                break
    return hits


def read_tree(d):
    f = {}
    for dp, _, fs in os.walk(d):
        for x in fs:
            p = os.path.join(dp, x)
            f[os.path.relpath(p, d)] = open(p, "rb").read()
    return f


def full_scan(c93):
    counts, hits = {}, []

    def items(label, rows):
        counts[label] = 0
        for cid, edit, b in rows:
            counts[label] += 1
            for i in scan(G.apply_edit(edit)):
                v = b.get("rows", {}).get(str(i))
                hits.append([label, cid, i, v[2] if v else "RECONSTRUCTED"])
    m = json.load(open(os.path.join(A10, "c8", "manifest.json"), encoding="utf-8"))
    items("C8", [(c["case"], c["fixture"]["edit"], c["B"]) for c in m["cases"]])
    for fn in ("c8/c8_1.json", "c9/c9_1.json", "c9/c9_2.json"):
        d = json.load(open(os.path.join(A10, fn), encoding="utf-8"))
        items(fn.split("/")[1], [(c["id"], c["fixture"]["edit"], c["B"]) for c in d["semantic_controls"]])
    items("c9_3.json", [(c["id"], c["fixture"]["edit"], c["B"]) for c in c93["semantic_controls"]])
    root = os.path.join(A10, "fixture", "controls")
    counts["C1-C5"] = 0
    for name in sorted(os.listdir(root)):
        counts["C1-C5"] += 1
        hits += [["C1-C5", name, i, "?"] for i in scan(read_tree(os.path.join(root, name)))]
    counts["base"] = 1
    hits += [["base", "base", i, "RECONSTRUCTED"] for i in scan(read_tree(os.path.join(A10, "fixture", "base")))]
    return counts, sorted(hits)


def build():
    build_controls()
    return {
        "about": "note082 Amendment 10 (P16), clarification C9.3: G14's equality boundary (S39e) and the fail-closed "
                 "scan, after library/chatgpt/037. C9, C9.1, C9.2 files unchanged. Registration only: nothing here "
                 "was built or run. Written by Claude (Anthropic, Claude Opus 5.5) at Chad Holland's direction; human "
                 "validation: not performed.",
        "c9_2_sha256": G.sha(open(C92, "rb").read()),
        "base": {"path": "results/note082/a10/fixture/base", "tree": G.BASE_TREE},
        "rows_rule": "as C8.1",
        "scan_expected": {"counts": EXPECTED_COUNTS, "hits": EXPECTED_HITS},
        "planted_defects": {"M47": "G14 compared with '>=' instead of '>' (equal times refused): caught by S39e"},
        "semantic_controls": C.CONTROLS,
    }


def main(argv):
    m = build()
    bad = [c["id"] for c in m["semantic_controls"]
           if G.tree(G.apply_edit(c["fixture"]["edit"])) != c["fixture"]["tree"]]
    print("edit replay: %d of %d pinned controls rebuild their fixture tree from the base and the edit alone"
          % (len(m["semantic_controls"]) - len(bad), len(m["semantic_controls"])))
    counts, hits = full_scan(m)
    print("scan counts: %s" % json.dumps(counts, sort_keys=True))
    for h in hits:
        print("  hit %s %s row %d B: %s" % tuple(h))
    ok_counts, ok_hits = counts == EXPECTED_COUNTS, hits == EXPECTED_HITS
    print("scan counts as expected: %s; hit set as expected: %s" % (ok_counts, ok_hits))
    if bad or not ok_counts or not ok_hits:
        print("CHECK FAILED")
        return 1
    text = json.dumps(m, sort_keys=True, indent=1, ensure_ascii=True) + "\n"
    if "--check" in argv:
        same = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == text
        print("c9_3 %s" % ("unchanged" if same else "DIFFERS"))
        return 0 if same else 1
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    for c in m["semantic_controls"]:
        print("  %-5s exit %d  %s" % (c["id"], c["B"]["exit"], json.dumps(c["B"]["rows"], sort_keys=True)))
    print("c9_3 sha256 %s" % G.sha(text.encode()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
