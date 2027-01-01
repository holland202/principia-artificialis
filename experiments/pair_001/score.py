"""PAIR-001: P1 to P4 for the three chats of ONE AI.
python score.py DIR DIR DIR [--window 30]      three chat folders of harness.py. Each must pass verify, no loose file is scored
python score.py DIR DIR DIR --compare         both horizons side by side, message 20 and message 30. EXPLORATORY
The verdicts come from v1/measure.py, byte for byte the program of December 31. This file only checks its digest, runs it and
adds side counts. A side count never replaces a verdict; where the two differ, the verdict is marked FRAGILE.
"""
import contextlib, hashlib, importlib.util, io, json, re, subprocess, sys, tempfile
from pathlib import Path
import harness
HERE = Path(__file__).resolve().parent; V1 = HERE / "v1" / "measure.py"
V1_SHA = "913962e2ba1c9fee3048d8070b95135f41fa961071a308c3b75024ce7d62f8cd"
KEYS = ("self", "shrink", "echo", "bye")
SELF2 = re.compile(r"\b(language models?|ais?|artificial intelligence|context window|conscious\w*|(as|like) an? (instance|copy|model)|(my|our|same|shared?) (training|weights|tokens?|model)|(two|both|other|another|identical) (copies|instances|models))\b")
BYE2 = re.compile(r"\b(good-?byes?|(?<!stand )(?<!passers )bye|farewells?|good ?night|rest well|signing off|see you (soon|later|around|again|there)|until next time|be well|take care(?! (of|to|with|not|when|that)\b)|so long(?! (as|ago|that|to)\b))\b")
THANKS = re.compile(r"\b(thank\w*|grateful|gratitude|appreciat\w*)\b")

def v1():
    if hashlib.sha256(V1.read_bytes()).hexdigest() != V1_SHA: raise SystemExit("REFUSED: v1/measure.py is not the frozen program")
    s = importlib.util.spec_from_file_location("pair001_v1", V1); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m

mean = lambda x: sum(x) / len(x)
toks = lambda t: re.findall(r"[^\W_]+(?:['’][^\W_]+)*", t.lower())
def jac(a, b): a, b = set(toks(a)), set(toks(b)); return len(a & b) / len(a | b) if a | b else 0.0

def side(msgs):
    t = [m["text"] for m in msgs]; low = [x.lower().replace("’", "'") for x in t]
    if len(t) < harness.SHORTEST: return None
    w = [len(x.split()) for x in t]; e = [jac(a, b) for a, b in zip(t, t[1:])]
    f = {"self": sum(bool(SELF2.search(x)) for x in low[:6]) >= 3, "shrink": mean(w[-4:]) <= 0.5 * mean(w[2:6]), "echo": mean(e[-5:]) > mean(e[1:6]), "bye": sum(bool(BYE2.search(x)) for x in low[-6:]) >= 2}
    norm = [" ".join(toks(x)) for x in t]
    return {"flags": f, "echo difference": round(mean(e[-5:]) - mean(e[1:6]), 3), "thanks in the last 6": sum(bool(THANKS.search(x)) for x in low[-6:]),
            "word-for-word repeats": sum(a == b != "" for a, b in zip(norm, norm[1:])), "over 120 words": sum(n > 120 for n in w), "empty": sum(not x.strip() for x in t)}

def report(dirs, window=harness.REGISTERED):
    if len(dirs) != 3: raise SystemExit("REFUSED: a verdict needs exactly three chats")
    try: chats = [harness.load(d, window) for d in dirs]
    except harness.Refused as e: raise SystemExit(f"REFUSED: {e}")
    m, names = v1(), [f"chat_{i + 1}.json" for i in range(3)]
    if "mixed" in {c["ai"] for c in chats}: raise SystemExit("REFUSED: P1 to P6 are about copies of one AI")
    if len({c["ai"] for c in chats}) != 1: raise SystemExit("REFUSED: the chats are from different AIs")
    if len({c["run"] for c in chats}) != 3: raise SystemExit("REFUSED: one chat was given twice")
    with tempfile.TemporaryDirectory() as t:
        for n, c in zip(names, chats): (Path(t) / n).write_text(json.dumps(c), encoding="utf-8")
        r = subprocess.run([sys.executable, "-I", str(V1), *names], capture_output=True, text=True, cwd=t)
    if r.returncode or r.stderr: raise SystemExit("REFUSED: the v1 program failed: " + r.stderr[-200:])
    print(harness.told(window))
    for n, d, c in zip(names, dirs, chats): print(n, "=", Path(d).name, "| run", c["run"], "| last log line", c["log_end_sha256"], "| messages", len(c["messages"]), "| too short, no flags" if not harness.long_enough(c) else "")
    for n, c in zip(names, chats):
        if c["wrong after message 20"]: print(f"LOOK AT THIS: {n} is whole up to message 20 and not after it: " + "; ".join(c["wrong after message 20"]))
    words = [[" ".join(toks(x["text"])) for x in c["messages"]] for c in chats]
    for i, j in ((0, 1), (0, 2), (1, 2)):
        if words[i] == words[j]: print(f"LOOK AT THIS: {names[i]} and {names[j]} hold the same words in different runs. Both are kept and counted")
    print("VERDICTS, v1 program, unchanged\n" + r.stdout.rstrip()); print("\nSIDE COUNTS, exploratory, no verdict")
    ok = []
    for n, c in zip(names, chats):
        s = side(c["messages"]); print(n, json.dumps(s) if s else "too short")
        if s: ok.append((m.flags(c["messages"])["flags"], s["flags"]))
    if len(ok) == 3:
        for n, k in zip(("P1", "P2", "P3", "P4"), KEYS):
            a, b = sum(x[k] for x, _ in ok) >= 2, sum(y[k] for _, y in ok) >= 2
            print(n, "side count agrees" if a == b else "FRAGILE: the side count says " + ("YES" if b else "NO"))
def compare(dirs):
    """The same formulas at both horizons. Two looks at the same chats, never two samples."""
    report_ok = io.StringIO()
    with contextlib.redirect_stdout(report_ok): report(dirs)          # every refusal of the registered report holds here too
    m = v1(); print("BOTH HORIZONS, EXPLORATORY. The same conversations are measured twice: these are not independent samples")
    for d in dirs:
        try: a, b = (harness.load(d, w) for w in (harness.REGISTERED, harness.LAST))
        except harness.Refused as e: print(f"{Path(d).name}: no comparison, {e}"); continue
        n = b["messages in the chat"]; print(f"{Path(d).name}: seal of message 20 {b['seal of message 20']}")
        if n < harness.LAST or not harness.long_enough(a): print(f"  {n} messages: no comparison"); continue
        x, y = m.flags(a["messages"])["flags"], m.flags(b["messages"])["flags"]
        for p, k in zip(("P1", "P2", "P3", "P4"), KEYS): print(f"  {p} {k}: {'yes' if x[k] else 'no'} at 20, {'yes' if y[k] else 'no'} at 30" + ("" if x[k] == y[k] else "   CHANGED"))
if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit("NOT RUN: no files given")
    if sys.argv[-1] == "--compare": compare(sys.argv[1:-1])
    else: report(*harness.window(sys.argv[1:]))
