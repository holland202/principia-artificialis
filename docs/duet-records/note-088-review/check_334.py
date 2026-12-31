"""Counts the decisions of the first live library run and checks each evidence file against its name.
Run in the root of principia-artificialis:  python3 check_334.py"""
import collections, hashlib, json, os
L = [json.loads(x) for x in open("library/ledger.jsonl", encoding="utf-8")]
R = L[2018:]
D = [r for r in R if r["event"] != "QUARANTINE"]
print(len(L), "lines;", len(R), "after the boundary;", len(D), "decisions")
for k, v in sorted(collections.Counter((r["event"], r.get("outcome") or "") for r in R).items()):
    print("  %-12s %-12s %d" % (k + (v,)))
O = {r["obs"] for r in D}
path = lambda o: "library/observations/%s.json" % o
bad = [o for o in O if not os.path.exists(path(o)) or hashlib.sha256(open(path(o), "rb").read()).hexdigest() != o]
print("policies", len({r["policy"] for r in D}), "| evidence files", len(O), "| missing or altered", len(bad))
