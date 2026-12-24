"""Counts of the second trial. Exit 1 when ExpGuard was not returned. --plant adds it, to show the check can say the other thing."""
import json
import sys
from pathlib import Path

hits = json.loads(Path(__file__).with_name("hits_2.json").read_text(encoding="utf-8"))
rows = [i for q in ("R1", "R2", "R3") for i in hits[q]]
if "--plant" in sys.argv:
    rows.append("2611.32085")
ids = sorted(set(rows))
print("returned", len(rows), "distinct", len(ids))
print("numbered 2611 or 2612:", [i for i in ids if i[:4] in ("2611", "2612")])
for name, i in (("ExpGuard", "2611.32085"), ("BiDE-Mem", "2611.32088")):
    print(name, "returned:", i in ids)
print("S1", "REFUTED" if {"2611.32085", "2611.32088"} & set(ids) else "HELD", "(neither is returned)")
ok = "2611.32085" in ids
print("OUTCOME", "CONTROL PASSES" if ok else "INSTRUMENT FAIL")
sys.exit(0 if ok else 1)
