"""PAIR-001: two offline side checks. EXPLORATORY, they decide none of P1 to P6 and start no AI.
python diagnostics.py DIR DIR DIR [--window 30]      the three chat folders of one AI, each must pass verify
Shuffle: each copy's messages are put in random order, the copies still take turns. If the real neighbours share more words than the
shuffled ones, the copies answer each other. Pseudo pair: copy A of one chat against copy B of another chat that never met.
Order: all messages in random order, P2 and P3 measured again as in v1 (asked for in Gemini's review 010).
All see shared words only. A chat that repeats everything in other words looks unconnected here.
"""
import json, random, sys
from pathlib import Path
import harness
from score import jac, mean, v1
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

def p2p3(t, m):
    """v1's two numbers, unrounded: length at the end against the start, and shared words at the end minus the start"""
    w = [len(m.words(x)) for x in t]; s = [{a for a in m.words(x) if len(a) > 3} for x in t]; e = [len(a & b) / max(1, len(a | b)) for a, b in zip(s, s[1:])]
    return mean(w[-4:]) / max(1, mean(w[2:6])), mean(e[-5:]) - mean(e[1:6])
def order(msgs, rounds=ROUNDS, seed=SEED):
    m, t, rng = v1(), [x["text"] for x in msgs], random.Random(seed); (r, d), lo, hi = p2p3(t, m), 1, 1
    for _ in range(rounds): rng.shuffle(t); a, b = p2p3(t, m); lo += a <= r + 1e-12; hi += b >= d - 1e-12
    return {"P2 ratio": round(r, 3), "P2 p": lo / (rounds + 1), "P3 difference": round(d, 4), "P3 p": hi / (rounds + 1)}
def pseudo_p3(chats):
    """P3's difference in the real chats and in the pairs that never met (six for three chats)"""
    m, s = v1(), [split(c) for c in chats]; mix = lambda i, j: p2p3([x for p in zip(s[i][0], s[j][1]) for x in p], m)[1]; n = range(len(s))
    return {"real": [round(mix(i, i), 4) for i in n], "pseudo": [round(mix(i, j), 4) for i in n for j in n if i != j]}

def pseudo(chats):
    s = [split(c) for c in chats]; out = []
    for i, (a, _) in enumerate(s):
        other = [coupling(a[:k], b[:k]) for j, (_, b) in enumerate(s) if j != i for k in [min(len(a), len(b))]]
        out.append({"real": round(coupling(*s[i]), 4), "pseudo mean": round(mean(other), 4), "above every pseudo pair": coupling(*s[i]) > max(other)})
    return out
if __name__ == "__main__":
    dirs, w = harness.window(sys.argv[1:])
    if len(dirs) < 2: sys.exit("NOT RUN: at least two chats of one AI are needed")
    try: c = [harness.load(p, w) for p in dirs]
    except harness.Refused as e: sys.exit(f"REFUSED: {e}")
    if len({x["run"] for x in c}) != len(c): sys.exit("REFUSED: one chat was given twice")
    if len({x.get("ai") for x in c}) != 1: sys.exit("REFUSED: the chats are from different AIs")
    print("EXPLORATORY, no verdict"); print(harness.told(w))
    for p, x, q in zip(dirs, c, pseudo([x["messages"] for x in c])): print(Path(p).name, "shuffle", json.dumps(shuffle(x["messages"])), "pseudo", json.dumps(q), "order", json.dumps(order(x["messages"])))
    print("P3 in real and pseudo pairs", json.dumps(pseudo_p3([x["messages"] for x in c])))
