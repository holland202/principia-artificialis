"""NOTEBOOK-002: plants one mistake at a time in a copy of the program. The selftest has to notice each (C-BUILD). Runs no registered world."""
import subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; BASE = HERE.parent / "notebook_001"
M = [("notebook_002.py", a, b) for a, b in [
    ('95 * s["split_morning_A"] <', '94 * s["split_morning_A"] <'), ('95 * s["split_morning_A"] <', '95 * s["split_morning_A"] <='), ('< 105 * s["split_morning_A"]', '<= 105 * s["split_morning_A"]'), ('s["old_A>L"] >= 150', 's["old_A>L"] >= 149'), ('s["old_A>L"] >= 150', 's["old_A>L"] > 150'),
    ('s["turn_A"] > s["turn_L"]', 's["turn_A"] >= s["turn_L"]'), ('s["turn_A>N"] >= 120', 's["turn_A>N"] >= 119'), ('s["turn_A>C"] >= 150', 's["turn_A>C"] >= 149'), ('100 * s["turn_F"] >=', '101 * s["turn_F"] >='), ('max(s["turn_" + g] for g in ALL)}', 'max(s["turn_" + g] for g in "AL")}'),
    ('s["same_start"] is True', 'True'), ('s["worlds"] == s["flat_worlds"] == WORLDS', 's["worlds"] == WORLDS'), ('<= 4 * a', '<= 5 * a'), ('for g in "LCN")', 'for g in "LC")'), ('a > 0 and', ''), ('>= 3 * s["turn_none"] > 0', '>= 2 * s["turn_none"] > 0'), ('0 < 2 * s["turn_old_law"]', '0 <= 2 * s["turn_old_law"]'), ('2 * s["turn_old_law"] <= s["turn_law"]', '1 * s["turn_old_law"] <= s["turn_law"]'),
    ('ok = all(gates.values())', 'ok = any(gates.values())'), ('argsort(-(score + r.random', 'argsort((score + r.random'), ('rest = order[BEST:]', 'rest = order'), ('if g == "L" and not sabotage', 'if g == "L"'), ('if g == "L" and not sabotage', 'if g in "LN" and not sabotage'), ('if g == "C" else blind', 'if g in "CN" else blind'),
    ('if d < after - 1:', 'if True:'), ('if d < after - 1:', 'if d < after - 2:'), ('w, ch, pr = ws[f]', 'w, ch, pr = ws["old"]'), ('draw(rng(*key, s + 1), EXAM, ch, pr)', 'draw(rng(*key, s), EXAM, ch, pr)'), ('draw(rng(*key, 3), EXAM, chance, pair)', 'draw(rng(*key, 3), EXAM, chance, None)'), ('if g == "N" and d == 0', 'if g == "A" and d == 0'), ('if g == "N" and d == 0', 'if g == "N"'),
    ('m = draw(maps, CROWD, ch, pr)', 'm = draw(maps, CROWD, chance, pair)'), ('f(w)["A"] < f(w)[g]', 'f(w)["A"] <= f(w)[g]'), ('"old_law": exam(v, *test)', '"old_law": exam(w, *test)'), ('w["turn"]["end"][g], flat)', 'w["split"]["end"][g], flat)'), ('{"law": w.tolist(), "morning": {g: exam(weights(now[g])', '{"law": w.tolist(), "morning": {g: exam(weights(notes["A"])')]] + [("changing.py", a, b) for a, b in [
    ('t[good[2]], t[bad[0]] = -1, 1', 't[good[2]], t[bad[0]] = 1, -1'), ('t[good[2]], t[bad[0]] = -1, 1', 't[good[1]], t[bad[0]] = -1, 1'), ('"split": (v, chances(v, real), None)', '"split": (v, chances(v, real), pair)'), ('"turn": (t, chances(t, real), pair)', '"turn": (t, chances(v, real), pair)'), ('& 1) << b)', '& 1) << a)'), ('BASE * 2.0 **', 'BASE * 1.9 **')]]
def run(d): return subprocess.run([sys.executable, str(d / "notebook_002" / "notebook_002.py"), "--selftest"], capture_output=True, text=True).returncode
if run(HERE.parent): sys.exit("the program without a mistake fails its selftest, so this test would show nothing")
left = []
for f, a, b in M:
    src = (HERE / f).read_text()
    if src.count(a) < 1: sys.exit(f"not found: {a}")
    with tempfile.TemporaryDirectory() as t:
        for d, names in ((HERE, ("notebook_002.py", "changing.py")), (BASE, ("notebook_001.py", "world.py"))):
            (Path(t) / d.name).mkdir()
            for g in names: (Path(t) / d.name / g).write_text((d / g).read_text())
        (Path(t) / HERE.name / f).write_text(src.replace(a, b, 1)); c = run(Path(t))
    if c == 0: left.append(a + "  ->  " + b)
print(f"{len(M) - len(left)} of {len(M)} planted mistakes noticed"); print("\n".join("NOT NOTICED: " + x for x in left)); sys.exit(bool(left))
