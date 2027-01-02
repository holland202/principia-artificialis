"""NOTEBOOK-001: plants one mistake at a time in a copy of the program. The selftest has to notice each (C-BUILD). Runs no registered world."""
import subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
M = [("notebook_001.py", a, b) for a, b in [
    ('s["A>B"] >= 190', 's["A>B"] > 190'), ('s["A>B"] >= 190', 's["A>B"] >= 189'), ('s["A>=2B"] >= 100', 's["A>=2B"] >= 99'), ('85 * s["E"] <=', '84 * s["E"] <='), ('<= 115 * s["E"]', '<= 116 * s["E"]'), ('1 <= s["B>=2E"]', '0 <= s["B>=2E"]'),
    ('s["B>=2E"] <= 20', 's["B>=2E"] <= 21'), ('s["D>=2E"] >= 100', 's["D>=2E"] >= 99'), ('s["C>D"] >= 150', 's["C>D"] >= 149'), ('10 * s["C"] >= 11 * s["D"]', '10 * s["C"] >= 10 * s["D"]'), ('100 * s["F"] >= s["A"]', '101 * s["F"] >= s["A"]'),
    ('2 * s["right_A"] >= 3 * 6', '2 * s["right_A"] >= 2 * 6'), ('<= 4 * s["flat_" + y]', '<= 5 * s["flat_" + y]'), ('("AB", "CD")', '("AB",)'), ('s["same_start"] is True', 'True'), ('>= 3 * s["none"] > 0', '>= 2 * s["none"] > 0'), ('ok = all(gates.values())', 'ok = any(gates.values())'),
    ('s["worlds"] == s["flat_worlds"] == WORLDS', 's["worlds"] == WORLDS'), ('-(score + lots)', '(score + lots)'), ('if how == "score" else lots', 'if how else lots'), ('where(more > 0, sign', 'where(more < 0, sign'), ('more = h1 * n0 - h0 * n1', 'more = h1 - h0'), ('& (more != 0)', ''),
    ('np.log2(h1 / n1) - np.log2(h0 / n0)', 'np.log2(h0 / n0) - np.log2(h1 / n1)'), ('<= which[:, None]', '< which[:, None]'), ('some = lines.sum(1) > 0', 'some = lines.sum(1) >= 0'), ('return add(np.where((what > 0)', 'return add(np.where((what > 1)'), ('LOOKS - 1, axis=1)[:, :LOOKS]].sum()', 'LOOKS, axis=1)[:, :LOOKS + 1]].sum()'),
    ('"lot" if sabotage else how', 'how'), ('maps(rng(*key, 3), EXAM', 'maps(rng(*key, 2), EXAM')]] + [("world.py", a, b) for a, b in [('argpartition(-(s', 'argpartition((s'), ('[:, :LOOKS]', '[:, 1:LOOKS + 1]')]]
if subprocess.run([sys.executable, str(HERE / "notebook_001.py"), "--selftest"], capture_output=True).returncode: sys.exit("the program without a mistake fails its selftest, so this test would show nothing")
left = []
for f, a, b in M:
    src = (HERE / f).read_text()
    if src.count(a) < 1: sys.exit(f"not found: {a}")
    with tempfile.TemporaryDirectory() as t:
        for g in ("notebook_001.py", "world.py"): (Path(t) / g).write_text((HERE / g).read_text())
        (Path(t) / f).write_text(src.replace(a, b, 1)); c = subprocess.run([sys.executable, "notebook_001.py", "--selftest"], cwd=t, capture_output=True, text=True).returncode
    if c == 0: left.append(a + "  ->  " + b)
print(f"{len(M) - len(left)} of {len(M)} planted mistakes noticed"); print("\n".join("NOT NOTICED: " + x for x in left)); sys.exit(bool(left))
