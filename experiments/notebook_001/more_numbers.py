"""NOTEBOOK-001: the numbers in the results page that run.txt doesn't print. Reads worlds.json, runs no world."""
import json
import numpy as np
from pathlib import Path
d = json.loads((Path(__file__).resolve().parents[2] / "results/notebook_001/worlds.json").read_text()); ws = d["worlds"]; e = lambda g: np.array([w["exam"][g] for w in ws]); c = {g: np.sum([w["curve"][g] for w in ws], 0) for g in "ABCD"}
print("Ratio of two groups, world by world: least, 5%, half, 95%, most")
for a, b in ("BE", "AE", "DE", "CE", "CD", "AD"): print(f"  {a}/{b}  " + "  ".join(f"{x:.2f}" for x in np.quantile(e(a) / e(b), [0, .05, .5, .95, 1])))
print(f"A > D in {int((e('A') > e('D')).sum())} worlds, D > A in {int((e('D') > e('A')).sum())}; the clerk beats A in {int((100 * e('F') > e('A')).sum())} and C in {int((100 * e('F') > e('C')).sum())} of {len(ws)}")
print("Mean targets on the map of the day, day 1, 5, 10, 20, 32, 50, 75, 100"); [print(f"  {g}  " + "  ".join(f"{c[g][i - 1] / (100 * len(ws)):5.2f}" for i in (1, 5, 10, 20, 32, 50, 75, 100))) for g in "ABCD"]
print("First day with at least twice the score of day 1: " + ", ".join(f"{g} {next((i + 1 for i, x in enumerate(c[g]) if x >= 2 * c[g][0]), 'never')}" for g in "ABCD"))
print("Last day, lines per notebook: " + ", ".join(f"{g} {sum(w['lines'][g] for w in ws) / (100 * len(ws)):.1f}" for g in "ABCD") + "; right lines per working sign: " + ", ".join(f"{g} {sum(w['right'][g] for w in ws) / (600 * len(ws)):.2f}" for g in "ABCD"))
