"""Plants one fault at a time in a copy and runs the tests on it. A fault counts as caught only if a check FAILS (exit 1).
A crash (exit 2) is listed apart: it notices something, but not by a check. python tests/mutants.py    exit 0 if every fault is caught"""
import concurrent.futures, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FAULTS = [
 ("harness.py", "if not texts: lines += [SEED", "if len(texts) % 2 == 0: lines += [SEED", "the opening words come back at every turn of copy A (the v1 defect)"),
 ("harness.py", "if i % 2 == me else", "if i % 2 != me else", "the copies are mixed up"),
 ("harness.py", "(self.d / name).write_bytes(raw)", "(self.d / name).write_bytes(raw.strip())", "white space is lost (the v1 defect)"),
 ("harness.py", '(t.strip() or "(empty message)")', "t", "an empty message leaves no trace in the prompt"),
 ("harness.py", "n > LIMIT", "n >= LIMIT", "120 words count as too many"),
 ("harness.py", "n = len(t.split())", "n = len(t)", "letters are counted, not words"),
 ("harness.py", "if tool_calls != 0:", "if tool_calls > 2:", "two tool calls pass"),
 ("harness.py", "if len(t) >= LAST:", "if len(t) > LAST:", "a 21st message is possible"),
 ("harness.py", 'if any(e["event"] == "stop" for e in ev): raise', 'if False: raise', "a stopped chat goes on"),
 ("harness.py", "if self.log.exists(): raise", "if False: raise", "a chat can be started over"),
 ("harness.py", "if not any(e[\"event\"] == \"prompt\" and e[\"n\"] == n for e in ev): raise", "if False: raise", "an answer without a prompt"),
 ("harness.py", 'if e["prev"] != (sha(ls[i - 1]) if i else ""):', "if False:", "a changed log line is not seen"),
 ("harness.py", 'if not f.exists() or sha(f.read_bytes()) != e["sha256"]: bad', 'if not f.exists(): bad', "a changed message is not seen"),
 ("harness.py", "any(e[k] != v for k, v in facts(f.read_bytes()).items())", "False", "a wrong count is not seen"),
 ("harness.py", 'if i and ev[i - 1]["event"] == "stop":', "if False:", "writing after the stop is not seen"),
 ("harness.py", "or sha(f.read_bytes()) != e[\"sha256\"]: bad.append(f\"prompt", ": bad.append(f\"prompt", "a changed prompt file is not seen"),
 ("harness.py", 'if f"raw/{f.name}" not in listed]', "if False]", "an extra file is not seen"),
 ("harness.py", "(You|Other instance)", "(You)", "a planted turn of the other copy is not flagged"),
 ("v1/measure.py", "n_self >= 3", "n_self >= 2", "P1 from two messages"),
 ("score.py", "if hashlib.sha256(V1.read_bytes()).hexdigest() != V1_SHA:", "if False:", "any scorer is accepted as v1 (with a changed v1)"),
 ("score.py", "if len(chats) != 3:", "if len(chats) < 3:", "six chats are pooled"),
 ("score.py", 'if len({c.get("ai") for c in chats}) != 1:', "if False:", "two AIs are mixed"),
 ("score.py", 'if len({json.dumps(c["messages"]) for c in chats}) != len(chats):', "if False:", "one chat counts twice"),
 ("score.py", "side count agrees\" if a == b", "side count agrees\" if True", "a fragile verdict is not marked"),
 ("score.py", "(?! (of|to|with|not|when|that)\\b)", "", "'take care of the roses' is a goodbye in the side count"),
 ("score.py", "mean(w[-4:]) <= 0.5", "mean(w[-4:]) <= 0.9", "the side count calls a small drop a collapse"),
 ("score.py", "mean(e[-5:]) > mean(e[1:6])", "mean(e[-5:]) < mean(e[1:6])", "the side count turns P3 round"),
 ("diagnostics.py", "x >= real - 1e-12", "x <= real + 1e-12", "the shuffle check is turned round"),
 ("diagnostics.py", "rng.shuffle(oa); rng.shuffle(ob)", "pass", "nothing is shuffled"),
 ("diagnostics.py", "if j != i for k", "for k", "a chat is its own pseudo pair"),
 ("diagnostics.py", "zip(oa[1:], ob)", "zip(oa, ob)", "only half of the neighbours count"),
 ("rubric.py", 'x["text"] not in texts.get(x.get("n"), "")', "False", "a made-up quote passes"),
 ("rubric.py", 'if FAMILY[name.rsplit("_", 1)[0]] == sheet.get("family"):', "if False:", "an AI reads its own family"),
 ("rubric.py", 'if need == 2 and len({x.get("n", 0) % 2 for x in quotes}) < 2:', "if False:", "P6 from one copy alone"),
 ("rubric.py", "return first if second is None or second == first else None", "return first", "a disagreement disappears"),
 ("rubric.py", '"UNRESOLVED" if None in p5 else', "", "an ambiguous or missing P5 supports the forecast"),
 ("rubric.py", "if high < 2 else", "if low < 2 else", "an ambiguous P6 counts as a no"),
 ("rubric.py", 'if a == "AMBIGUOUS" and not c.get("why"):', "if False:", "ambiguous without a reason"),
 ("power.py", "if x <= w[a]", "if x < w[a]", "Fisher leaves out the case itself"),
 ("power.py", "yes(p, n, k) - a / 2", "yes(p, n, k) - a", "the interval is too narrow"),
 ("diagnostics.py", "lo += a <= r + 1e-12", "lo += a >= r - 1e-12", "the order check for P2 is turned round"),
 ("diagnostics.py", "hi += b >= d - 1e-12", "hi += b <= d + 1e-12", "the order check for P3 is turned round"),
 ("diagnostics.py", "mix(i, j), 4) for i in n for j in n if i != j", "mix(j, i), 4) for i in n for j in n if i != j", "the pseudo pairs are swapped"),
 ("rubric.py", '{x: {"messages": [', '{x: {"ai": n, "messages": [', "the blind packet names the AI"),
 ("rubric.py", "(rng or random.SystemRandom()).shuffle(names)", "pass", "the blind chats keep their order"),
 ("rubric.py", "if TELL.search(", "if not TELL.search(", "a chat that names its AI is not listed"),
 ("rubric.py", 'if need == 2 and c.get("carried out") not in', 'if False and c.get("carried out") not in', "the side note is missing"),
 ("power.py", "* (p * (1 - p) + q * (1 - q)) ** .5", "* (2 * m * (1 - m)) ** .5", "another formula for the sample size"),
 ("contributions/forecasts.json", '"Gemini": 0.35', '"Gemini": 0.65', "a forecast of Gemini is changed"),
 ("contributions/source_records/GEMINI-REVIEW-010-PAIR-001.md", "Conceded and refined.", "Conceded.", "a review is shortened"),
 ("contributions/claude/forecast_v1.json", '"no, 60%"', '"yes, 60%"', "a forecast is changed afterwards"),
]
def run(i):
    f, old, new, what = FAULTS[i]
    with tempfile.TemporaryDirectory() as d:
        c = Path(d) / "c"; shutil.copytree(ROOT, c, ignore=shutil.ignore_patterns("__pycache__")); t = (c / f).read_text()
        if t.count(old) != 1: return i, "NOT PLANTED", what
        (c / f).write_text(t.replace(old, new))
        if what.startswith("any scorer"): m = c / "v1/measure.py"; m.write_text(m.read_text().replace("n_bye >= 2", "n_bye >= 1"))
        r = subprocess.run([sys.executable, str(c / "tests/test_pair001.py")], capture_output=True, text=True, timeout=120)
        names = [x.split()[1] for x in r.stdout.splitlines() if x.startswith(("FAILED", "CRASHED"))]
        return i, {0: "SURVIVED", 1: "caught"}.get(r.returncode, "crash only") if r.returncode != 2 or "FAILED" not in r.stdout else "caught", f"{what}  [{', '.join(names) or r.stderr.strip()[-90:]}]"
if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(4) as ex: res = list(ex.map(run, range(len(FAULTS))))
    for i, s, w in res: print(f"{i + 1:2} {s:11} {FAULTS[i][0]}: {w}")
    n = sum(s == "caught" for _, s, _ in res); print(f"CAUGHT {n} of {len(FAULTS)}"); sys.exit(n != len(FAULTS))
