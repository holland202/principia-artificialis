"""NOTEBOOK-002: the numbers in the results page that run.txt doesn't print, and two worlds to look at. Reads worlds.json, runs no world."""
import json
import numpy as np
from pathlib import Path
d = json.loads((Path(__file__).resolve().parents[2] / "results/notebook_002/worlds.json").read_text()); ws = d["worlds"]; n = len(ws)
curve = lambda f, g: np.sum([(w if f == "old" else w[f])["curve"][g] for w in ws], 0) / (100 * n); end = lambda f, g: np.array([w[f]["end"][g] for w in ws])
print("Mean targets on the map of the day, old world, day 1, 10, 30, 60, 100"); [print(f"  {g}  " + "  ".join(f"{curve('old', g)[i - 1]:5.2f}" for i in (1, 10, 30, 60, 100))) for g in "ALC"]
for f in ("split", "turn"): print(f"The same after the {f}, day 101, 102, 103, 105, 110, 115, 120, 130"); [print(f"  {g}  " + "  ".join(f"{curve(f, g)[i - 1]:5.2f}" for i in (1, 2, 3, 5, 10, 15, 20, 30))) for g in "ALCN"]
print("Ratio of two groups on day 130, world by world: least, 5%, half, 95%, most")
for f in ("split", "turn"):
    for a, b in ("LA", "CA", "NA"): print(f"  {f:5} {a}/{b}  " + "  ".join(f"{x:.2f}" for x in np.quantile(end(f, a) / end(f, b), [0, .05, .5, .95, 1])))
c = {g: curve("turn", g) for g in "ALCN"}; print("After the turn, first day on which A is ahead of C:", next((101 + i for i in range(30) if c["A"][i] > c["C"][i]), "never"), "; days of 30 with A ahead of C:", int((c["A"] > c["C"]).sum()), "; last day on which N is behind A:", max((101 + i for i in range(30) if c["N"][i] < c["A"][i]), default="none"))
law = end("turn", "law").sum(); print("Share of what the new law allows, day 130 of the turn: " + ", ".join(f"{g} {end('turn', g).sum() / (100 * law):.3f}" for g in "ALCN") + f", F {end('turn', 'F').sum() / law:.3f}; on the old maps before it: " + ", ".join(f"{g} {sum(w['old'][g] for w in ws) / (100 * sum(w['old']['law'] for w in ws)):.3f}" for g in "ALC"))
print("Lines per notebook, morning of day 101: " + ", ".join(f"{g} {sum(w['lines'][g] for w in ws) / (100 * n):.1f}" for g in "ALC") + "; day 130 of the turn: " + ", ".join(f"{g} {sum(w['turn']['lines'][g] for w in ws) / (100 * n):.1f}" for g in "ALCN"))
print("\nTwo worlds for a person to look at. Letters a to l are the 12 signs. c+3 means: three more plus lines than minus lines for sign c.")
show = lambda x: " ".join(f"{'abcdefghijkl'[i]}{x[i]:+d}" for i in sorted(range(12), key=lambda i: -abs(x[i])) if x[i]) or "(nothing)"; pick = lambda v, s: " ".join("abcdefghijkl"[i] for i in range(12) if v[i] == s)
for k in (0, 1):
    w = ws[k]; o, t = w["law"], w["turn"]["law"]; print(f"\nWorld {k}. Good: {pick(o, 1)} (always together: {' '.join('abcdefghijkl'[i] for i in w['pair'])}). Bad: {pick(o, -1)}. The turn: {''.join('abcdefghijkl'[i] for i in range(12) if o[i] > t[i])} turns bad, {''.join('abcdefghijkl'[i] for i in range(12) if o[i] < t[i])} turns good.")
    for g in "ALC": print(f"  {g} before    {show(w['sample'][g])}")
    for g in "ALCN": print(f"  {g} day 130   {show(w['turn']['sample'][g])}   group found {w['turn']['end'][g] / 2000:.2f} a map")
