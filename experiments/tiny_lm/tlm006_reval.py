"""TLM-006 re-evaluation (deviation, disclosed): apply decide() from tlm006_drive.py, as fixed after ChatGPT's T6 replay
(note tlm006/chatgpt/016: a zero-E 20-sample block was not sent to row 3), to the confirmatory run's saved counts and gates
(results/tiny_lm/006/confirmatory/tlm006_confirmatory.json). Nothing is generated, searched or rescored.
Also prints the smallest E over every 20-sample block of every set, to show whether the defect could have mattered.
Claude (Anthropic, Opus 5.5), 2026-12-01. SELF-TESTED only.
usage: python3 tlm006_reval.py JSON
"""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tlm006_drive as D  # noqa: E402

p = sys.argv[1]
for f in (p, D.__file__):
    print(os.path.basename(f), "sha256", hashlib.sha256(open(f, "rb").read()).hexdigest())
d = json.load(open(p))
counts = {k: [{f: r[f] for f in "EURB"} for r in v] for k, v in d["counts"].items()}
if not D.selftest():
    sys.exit("decide() selftest failed")
for k in sorted(counts):
    rows = counts[k]
    blocks = [sum(r["E"] for r in rows[j * D.SUB:(j + 1) * D.SUB]) for j in range(len(rows) // D.SUB)]
    print(f"{k}: smallest E over its {len(blocks)} blocks of {D.SUB} texts = {min(blocks)}")
print("saved verdict:", d["verdict"])
row, out = D.decide(counts, d["gates"])
print(f"VERDICT (re-evaluated with the fixed decide) row {row}: {out}")
