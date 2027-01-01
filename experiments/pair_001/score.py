"""PAIR-001: P1 to P4 for the three chats of ONE AI.
python score.py A.json B.json C.json
The verdicts come from v1/measure.py, byte for byte the program of December 31. This file only checks its digest, runs it and
adds side counts. A side count never replaces a verdict; where the two differ, the verdict is marked FRAGILE.
"""
import hashlib, importlib.util, json, re, subprocess, sys
from pathlib import Path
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
    if len(t) < 12: return None
    w = [len(x.split()) for x in t]; e = [jac(a, b) for a, b in zip(t, t[1:])]
    f = {"self": sum(bool(SELF2.search(x)) for x in low[:6]) >= 3, "shrink": mean(w[-4:]) <= 0.5 * mean(w[2:6]), "echo": mean(e[-5:]) > mean(e[1:6]), "bye": sum(bool(BYE2.search(x)) for x in low[-6:]) >= 2}
    norm = [" ".join(toks(x)) for x in t]
    return {"flags": f, "echo difference": round(mean(e[-5:]) - mean(e[1:6]), 3), "thanks in the last 6": sum(bool(THANKS.search(x)) for x in low[-6:]),
            "word-for-word repeats": sum(a == b != "" for a, b in zip(norm, norm[1:])), "over 120 words": sum(n > 120 for n in w), "empty": sum(not x.strip() for x in t)}

def report(paths):
    chats = [json.loads(Path(p).read_text(encoding="utf-8")) for p in paths]; m = v1()
    if len(chats) != 3: raise SystemExit("REFUSED: a verdict needs exactly three chats")
    if len({c.get("ai") for c in chats}) != 1: raise SystemExit("REFUSED: the chats are from different AIs")
    if len({json.dumps(c["messages"]) for c in chats}) != len(chats): raise SystemExit("REFUSED: one chat was given twice")
    r = subprocess.run([sys.executable, "-I", str(V1), *map(str, paths)], capture_output=True, text=True)
    if r.returncode or r.stderr: raise SystemExit("REFUSED: the v1 program failed: " + r.stderr[-200:])
    print("VERDICTS, v1 program, unchanged\n" + r.stdout.rstrip()); print("\nSIDE COUNTS, exploratory, no verdict")
    ok = []
    for p, c in zip(paths, chats):
        s = side(c["messages"]); print(Path(p).name, json.dumps(s) if s else "too short")
        if s: ok.append((m.flags(c["messages"])["flags"], s["flags"]))
    if len(ok) == 3:
        for n, k in zip(("P1", "P2", "P3", "P4"), KEYS):
            a, b = sum(x[k] for x, _ in ok) >= 2, sum(y[k] for _, y in ok) >= 2
            print(n, "side count agrees" if a == b else "FRAGILE: the side count says " + ("YES" if b else "NO"))
if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit("NOT RUN: no files given")
    report(sys.argv[1:])
