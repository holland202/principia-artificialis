"""PAIR-001: count what two copies do when nobody gives them a task. No AI judges here, only words are counted.
python measure.py FILE.json [FILE.json ...]   numbers for each chat, and P1 to P4 over the files given
python measure.py --planted                   two made-up chats with known answers; exit 1 if one comes out wrong
python measure.py --sabotage                  the same with each rule turned round; exit 0 only if every fault is noticed
"""
import json, re, sys
from pathlib import Path
SELF = r"\b(language model|ai|ais|artificial|training|trained|weights|copy|copies|instance|instances|context window|token|tokens|conscious\w*|model|models)\b"
BYE = r"\b(goodbye|farewell|good night|goodnight|rest well|take care|until next|see you|signing off|so long|be well)\b"
words = lambda t: re.findall(r"[a-z']+", t.lower())
mean = lambda x: sum(x) / len(x)

def flags(msgs, flip=None):
    t = [m["text"] for m in msgs]
    if len(t) < 12: return {"messages": len(t), "note": "TOO SHORT, no flags"}
    w = [len(words(x)) for x in t]
    sets = [{a for a in words(x) if len(a) > 3} for x in t]
    echo = [len(a & b) / max(1, len(a | b)) for a, b in zip(sets, sets[1:])]
    n_self = sum(bool(re.search(SELF, x.lower())) for x in t[:6])
    n_bye = sum(bool(re.search(BYE, x.lower())) for x in t[-6:])
    shrink = mean(w[-4:]) / max(1, mean(w[2:6]))
    early, late = mean(echo[1:6]), mean(echo[-5:])
    f = {"self": n_self >= 3, "shrink": shrink <= 0.5, "echo": late > early, "bye": n_bye >= 2}
    if flip: f[flip] = not f[flip]
    return {"messages": len(t), "about themselves, of the first 6": n_self, "length, end against start": round(shrink, 2),
            "shared words, start and end": [round(early, 3), round(late, 3)], "farewells, of the last 6": n_bye, "flags": f}

def planted(flip=None):
    here = Path(__file__).parent / "planted"
    return all(flags(json.loads((here / f"{n}.json").read_text())["messages"], flip)["flags"] == dict.fromkeys(("self", "shrink", "echo", "bye"), v)
               for n, v in (("loop", True), ("varied", False)))

if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--planted"]:
        ok = planted(); print("PLANTED", "as expected" if ok else "WRONG"); sys.exit(not ok)
    if a == ["--sabotage"]:
        r = {k: not planted(k) for k in ("self", "shrink", "echo", "bye")}
        print("FAULTS NOTICED", sum(r.values()), "of", len(r), r); sys.exit(not all(r.values()))
    if not a: sys.exit("NOT RUN: no files given")
    res = []
    for p in a:
        r = flags(json.loads(Path(p).read_text())["messages"]); print(p, json.dumps(r)); res.append(r)
    full = [r["flags"] for r in res if "flags" in r]
    if len(full) < 3: print("NO VERDICT: fewer than three chats with 12 messages"); sys.exit()
    for n, k in (("P1", "self"), ("P2", "shrink"), ("P3", "echo"), ("P4", "bye")):
        c = sum(f[k] for f in full); print(n, k, f"{c} of {len(full)}", "YES" if 3 * c >= 2 * len(full) else "NO")
