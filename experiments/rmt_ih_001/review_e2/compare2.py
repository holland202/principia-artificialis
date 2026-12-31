"""Three scorers under the rules of amendment 2, on made-up panels. No training, no random data of the study.
    python3 compare2.py plain|ties START STOP
check_e.py: Claude Duet and ChatGPT. third_scorer.py: Claude Duet, from the text. gemini_scorer.py: Gemini, from the text, before it saw any scorer; kept as sent."""
import collections
import importlib.util
import random
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here), str(here.parent), str(here.parent / "review_e")]
import check_e, gemini_scorer, third_scorer

src = (here.parent / "review_e" / "compare.py").read_text(encoding="utf8")          # the same made-up traces as before
ns = {"random": random, "r": random.Random(0)}; exec(src[src.index("near = lambda"):src.index("n, differ, third,")], ns)
text = (here.parent / "review_e" / "third_scorer.py").read_text(encoding="utf8"); bar = 'end["follow"][l][h] >= 0.3'
assert text.count(bar) == 1; exec(text.replace(bar, 'end["follow"][l][h] >= 0.5'), third_scorer.__dict__)          # its bar on the repeats is the one of the registration; amendment 1 says 0.5


def size(panel):
    """The rules of amendment 2 put around the other two scorers without touching them: content by its size in the fixed and the shuffled arm."""
    return {a: ({s: rows[:-1] + [dict(rows[-1], content=[[abs(v) for v in l] for l in rows[-1]["content"]])] for s, rows in g.items()} if a != "repeat" else g) for a, g in panel.items()}


def others(score, panel):
    v = {k: bool(x) for k, x in score(size(panel)).items()}; v["E8"] = v["E8"] and v["E1"] and v["E2"]; return v


def ties(panel, r):
    """First version (compare2_first.txt): E6 held in none of the 2,000 panels, so agreement about it said nothing. Now the share on the right places mostly
    starts near one of the equal maxima, and the fixed arm lies higher in half of the panels. Top values in steps of 0.25 on a short ladder, so equal maxima and equal falls are the rule; the content of some heads turned round."""
    lift = r.choice((0, 1.5))
    for a, g in panel.items():
        for rows in g.values():
            for h in range(4):
                x, up = 3.0, r.random() < 0.5
                for row in rows:
                    if r.random() < 0.35: x = min(max(x + r.choice((-0.5, -0.25, 0.25, 0.5)), 2.0), 3.0 if up else 3.25)
                    row["top"][h] = x
            if a == "fixed":
                for row in rows: row["top"] = [v + lift for v in row["top"]]
            for h in (2, 3) if a == "repeat" else ():
                x = [row["top"][h] for row in rows]; falls = [(max(x[: j + 1]) - x[j], j) for j in range(41)]; most = max(falls)[0]
                j = r.choice([j for f, j in falls if f == most]); i = r.choice([i for i in range(j + 1) if x[i] == max(x[: j + 1])])
                start = min(max(i + r.choice((-3, -2, -1, 0, 1, 2, 3)) + r.choice((-1, 1)) * (r.random() < 0.03), 0), 39); end = rows[-1]["follow"][1][h - 2]
                for t, row in enumerate(rows): row["follow"] = [list(row["follow"][0]), [v if k != h - 2 else 0.05 if t < start else 0.6 for k, v in enumerate(row["follow"][1])]]
                rows[-1]["follow"][1][h - 2] = end
            if r.random() < 0.1: rows[-1]["content"] = [[-v for v in l] for l in rows[-1]["content"]]


def any_fall(rows):
    """The other reading of E6: some fall of 0.5 from a running maximum that fits in time."""
    end = rows[-1]; good = []
    for l, h in [(l, h) for l in range(2) for h in range(2) if end["content"][l][h] >= 0.3 and end["follow"][l][h] >= 0.5]:
        x = [r["top"][2 * l + h] for r in rows]; on = next(r["step"] for r in rows if r["follow"][l][h] >= 0.15)
        good.append(any(x[i] == max(x[: j + 1]) and x[i] - x[j] >= 0.5 and abs(rows[i]["step"] - on) <= 60 for j in range(41) for i in range(j)))
    return bool(good) and all(good)


mode, lo, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
bad, seen, other = collections.Counter(), {f"E{i}": collections.Counter() for i in range(1, 9)}, 0
for n in range(lo, hi):
    ns["r"].seed(f"amendment 2, {mode}, {n}")
    panel = {a: {s: ns["trace"](a) for s in sorted(check_e.SEEDS)} for a in check_e.ARMS}
    if mode == "ties": ties(panel, ns["r"])
    mine = {k: bool(v) for k, (v, _) in check_e.verdicts({a: {s: check_e.one(rows) for s, rows in g.items()} for a, g in panel.items()}).items()}
    third = others(lambda p: third_scorer.score(p, donor_floor=0.7), panel); gem = others(gemini_scorer.score, panel)
    for k in mine: seen[k][mine[k]] += 1; bad["third " + k] += third[k] != mine[k]; bad["Gemini " + k] += gem[k] != mine[k]
    other += (sum(map(any_fall, panel["repeat"].values())) >= 5) != mine["E6"]
print(mode, lo, hi, "| held", {k: v[True] for k, v in seen.items()}, "| differ", {k: v for k, v in bad.items() if v}, "| other reading of E6 differs", other)
