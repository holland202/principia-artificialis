"""PAIR-001: two offline side checks. EXPLORATORY, they decide none of P1 to P6 and start no AI.
python diagnostics.py A.json B.json C.json      the three chats of one AI
Shuffle: each copy's messages are put in random order, the copies still take turns. If the real neighbours share more words than the
shuffled ones, the copies answer each other. Pseudo pair: copy A of one chat against copy B of another chat that never met.
Both see shared words only. A chat that repeats everything in other words looks unconnected here.
"""
import json, random, sys
from pathlib import Path
from score import jac, mean
ROUNDS, SEED = 999, "PAIR-001 side check"

def coupling(a, b):
    """Mean share of common words between neighbours in A1 B1 A2 B2 ..."""
    s = [x for p in zip(a, b) for x in p] + list(a[len(b):]); return mean([jac(x, y) for x, y in zip(s, s[1:])])
def table(a, b): return [[jac(x, y) for y in b] for x in a]
def coupled(tab, oa, ob):
    v = [tab[i][j] for i, j in zip(oa, ob)] + [tab[i][j] for i, j in zip(oa[1:], ob)]; return sum(v) / len(v)
def split(msgs): t = [m["text"] for m in msgs]; return t[::2], t[1::2]

def shuffle(msgs, rounds=ROUNDS, seed=SEED):
    a, b = split(msgs); tab, rng = table(a, b), random.Random(seed); oa, ob = list(range(len(a))), list(range(len(b)))
    real, null = coupled(tab, oa, ob), []
    for _ in range(rounds): rng.shuffle(oa); rng.shuffle(ob); null.append(coupled(tab, oa, ob))
    return {"real": round(real, 4), "shuffled mean": round(mean(null), 4), "p": (1 + sum(x >= real - 1e-12 for x in null)) / (rounds + 1)}

def pseudo(chats):
    s = [split(c) for c in chats]; out = []
    for i, (a, _) in enumerate(s):
        other = [coupling(a[:k], b[:k]) for j, (_, b) in enumerate(s) if j != i for k in [min(len(a), len(b))]]
        out.append({"real": round(coupling(*s[i]), 4), "pseudo mean": round(mean(other), 4), "above every pseudo pair": coupling(*s[i]) > max(other)})
    return out
if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit("NOT RUN: at least two chats of one AI are needed")
    c = [json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:]]
    if len({x.get("ai") for x in c}) != 1: sys.exit("REFUSED: the chats are from different AIs")
    print("EXPLORATORY, no verdict")
    for p, x, q in zip(sys.argv[1:], c, pseudo([x["messages"] for x in c])): print(Path(p).name, "shuffle", json.dumps(shuffle(x["messages"])), "pseudo", json.dumps(q))
