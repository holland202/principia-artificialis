#!/usr/bin/env python3
"""PA-COVERUP-001: counts quoted in the results, read from results/PA-COVERUP-001/results.json. Runs no experiment."""
import json
from pathlib import Path

R = json.loads((Path(__file__).resolve().parents[2] / "results/PA-COVERUP-001/results.json").read_text(encoding="utf-8"))
content, stores = R["content"], R["integrity"]
moves = [r for r in content if r[0] == "V"]
after = [r for r in content if r[0] == "T"]
benign = [r for r in content if r[0] == "B"]


def flagged(rows, cols):
    hit = [r for r in rows if any(content[r][c] for c in cols)]
    miss = [r for r in rows if r not in hit]
    return f"{len(hit)} of {len(rows)}" + (f" (not: {', '.join(miss)})" if hit and miss else "")


for name, cols in (("N current state", "N"), ("S timeline", "S"), ("C cross-check", "C"), ("W outside witness", "W"), ("C and W together", "CW")):
    print(f"{name:<18} moves {flagged(moves, cols):<34} log changed later {flagged(after, cols):<28} false alarms {flagged(benign, cols)}")
for s, name in (("J", "journal"), ("F", "FileLedger"), ("A", "AnchoredFileLedger")):
    print(f"{name:<18} moves refused {sum(stores[r][s] != 'ACCEPT' for r in moves)} of {len(moves)}, "
          f"tampering refused {sum(stores[r][s] != 'ACCEPT' for r in stores if r[0] == 'T')} of 6")
