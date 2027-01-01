"""Exploration, not registered: can the parents of a merged model be found from the weights alone?
Uses the 18 public tiny-engine checkpoints. Claude (Anthropic, Opus 5.6), 2027-01-01. SELF-TESTED only."""
import json, struct, sys
from pathlib import Path
import numpy as np

def load(p):
    b = Path(p).read_bytes(); n = struct.unpack("<Q", b[:8])[0]; h = json.loads(b[8:8 + n]); d = b[8 + n:]
    return {k: np.frombuffer(d[v["data_offsets"][0]:v["data_offsets"][1]], "<f4").astype(np.float64)
            for k, v in sorted(h.items()) if k != "__metadata__"}

W = {p.stem: load(p) for p in sorted(Path(sys.argv[1]).glob("*.safetensors"))}
names = sorted(W); keys = sorted(W[names[0]])
assert len(names) == 18 and all(sorted(W[n]) == keys for n in names)
flat = {n: np.concatenate([W[n][k] for k in keys]) for n in names}
print("models", len(names), "numbers in each", flat[names[0]].size)

def fit(child, cands):
    X = np.stack([flat[c] for c in cands], 1); a, *_ = np.linalg.lstsq(X, child, rcond=None)
    left = np.linalg.norm(child - X @ a) / np.linalg.norm(child)
    return dict(zip(cands, a)), left

def show(title, child, cands, k=4):
    a, left = fit(child, cands); top = sorted(a.items(), key=lambda t: -abs(t[1]))
    print(f"\n{title}\n  unexplained part: {left:.6f}")
    for n, v in top[:k]: print(f"  {n:16s} {v:+.5f}")
    return top, left

P = {"engine3_seed12": .5, "engine3_seed14": .3, "engine2_seed3": .2}
child = sum(w * flat[n] for n, w in P.items())
half = child.astype(np.float16).astype(np.float64)
show("1. merge 50/30/20, saved in half precision, all 18 candidates", half, names)
show("2. same child, one parent (engine2_seed3) missing from the candidates", half, [n for n in names if n != "engine2_seed3"])
rng = np.random.default_rng(7)
for r in (.01, .1, .5, 1.0):
    z = rng.standard_normal(child.size); z *= r * np.linalg.norm(child) / np.linalg.norm(z)
    show(f"3. same child, then changed by random noise of {r:.0%} of its size", child + z, names)
show("4. no merge at all: engine3_seed16 against the other 17", flat["engine3_seed16"], [n for n in names if n != "engine3_seed16"])
# 5. direction: rewrite one parent as a mixture of the child and the other two
c5 = np.stack([child, flat["engine3_seed14"], flat["engine2_seed3"]], 1)
a, *_ = np.linalg.lstsq(c5, flat["engine3_seed12"], rcond=None)
print("\n5. the parent engine3_seed12 written as a mixture of the child and the other two parents\n ", np.round(a, 4),
      "left over", f"{np.linalg.norm(flat['engine3_seed12'] - c5 @ a) / np.linalg.norm(flat['engine3_seed12']):.2e}")
# 6. why the wrong engine was named: how alike are two engines? (cosine; same start = same seed number, versions 1 and 2)
unit = {n: flat[n] / np.linalg.norm(flat[n]) for n in names}
same = [float(unit[f"engine_seed{s}"] @ unit[f"engine2_seed{s}"]) for s in range(1, 7)]
other = [float(unit[a] @ unit[b]) for i, a in enumerate(names) for b in names[i + 1:]
         if not (a.startswith("engine2_") and b == a.replace("engine2_", "engine_"))]
print(f"\n6. likeness, same start: {min(same):.3f} to {max(same):.3f} (6 pairs); different start: {min(other):.3f} to {max(other):.3f} ({len(other)} pairs)")
