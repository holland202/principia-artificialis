"""RMT-IH-001 part D: does the top_norm dip also mark the onset of real content-based copying? Repeats of varying
period (part C's task, where a fixed-offset shortcut cannot work), at a learning rate slow enough to see the onset,
a checkpoint every 20 steps, and three arms:
  repeat    a random segment repeated; its length varies, so only content-based copying predicts the next token
  shuffled  every later cycle holds the same tokens in a fresh random order: the context says WHICH tokens come,
            never which one is next
  norepeat  independent random tokens
Written by Claude Duet (Anthropic) at Chad Holland's direction, 2026-12-30. SELF-TESTED only. NOT a trained product.
Usage: python3 dip_d.py --seeds 901 --arms repeat shuffled norepeat --lr 1e-4 --steps 3000 --out FILE.json"""
import argparse
import json
import time

import numpy as np
import torch
import torch.nn.functional as F

import explore_c2 as P
import tinyih as T


def data(rng, arm, n, lengths, cfg=T.CFG):
    t, v = 2 * cfg["seg"] + 1, cfg["vocab"]
    if arm == "norepeat":
        x = np.concatenate([np.zeros((n, 1), int), rng.integers(1, v, size=(n, t - 1))], axis=1)
        return torch.from_numpy(x).long(), None
    if arm == "repeat":
        return P.periodic(rng, n, lengths, cfg)
    x, mask = np.zeros((n, t), int), np.zeros((n, t), bool)
    for i in range(n):
        L = int(rng.choice(lengths))
        seg = rng.integers(1, v, size=L)
        cycles = [seg] + [rng.permutation(seg) for _ in range((t - 1) // L + 1)]
        x[i, 1:] = np.concatenate(cycles)[: t - 1]
        mask[i, 1 + L:] = True
    return torch.from_numpy(x).long(), torch.from_numpy(mask)


@torch.no_grad()
def score(m, arm, seed, lengths, cfg=T.CFG):
    """Loss on the first cycle minus loss on later cycles (what the context taught), and next-token accuracy later."""
    if arm == "norepeat":
        return {"gain": 0.0, "acc": 0.0}
    x, mask = data(np.random.default_rng(20_000 + seed), arm, 256, lengths, cfg)
    lg = m(x)[:, :-1]
    lp = F.cross_entropy(lg.transpose(1, 2), x[:, 1:], reduction="none")
    k = mask[:, 1:]
    return {"gain": float(lp[~k].mean() - lp[k].mean()), "acc": float((lg.argmax(-1) == x[:, 1:])[k].float().mean())}


KS = (1, 2, 4, 8, 16, 32, 48, 64, 96, 128)


@torch.no_grad()
def cut(m, layer, k, part="top"):
    """A copy of the model in which every head of one layer keeps only k singular values of W_Q W_K^T: the largest
    ('top') or all but the k largest ('rest'). The attention scores change, nothing else."""
    import copy
    c = copy.deepcopy(m)
    at = c.attn[layer]
    for h in range(at.h):
        sl = slice(h * at.dh, (h + 1) * at.dh)
        a, b = at.q.weight[sl].T.double(), at.k.weight[sl].T.double()      # d x dh each, score = x^T a b^T y
        u, s, vt = torch.linalg.svd(a @ b.T, full_matrices=False)
        keep = torch.zeros(at.dh, dtype=torch.double)
        keep[:k] = 1
        keep = keep if part == "top" else 1 - keep
        r = (s[: at.dh] * keep).sqrt()
        at.q.weight[sl] = (u[:, : at.dh] * r).T.float()
        at.k.weight[sl] = (vt[: at.dh].T * r).T.float()
    return c


def curves(m, arm, seed, cfg):
    """Copying accuracy at never-trained periods when one layer keeps only its k largest singular values."""
    return {f"layer{i + 1}": {k: score(cut(m, i, k), arm, seed, P.HELD, cfg)["acc"] for k in KS} for i in range(cfg["n_layers"])}


def train(seed, arm, lr, steps, every=20, cfg=T.CFG):
    torch.manual_seed(seed)
    torch.use_deterministic_algorithms(True)
    rng = np.random.default_rng(seed)
    m = T.TinyAttnOnly(cfg)
    opt = torch.optim.AdamW(m.parameters(), lr=lr, weight_decay=0.0)
    rows, levels = [], []

    def record(step):
        lv = T.head_qk_levels(m, cfg)
        heads = [float(np.max(s) / np.mean(s)) for _, _, s in lv]
        levels.append(np.stack([np.sort(s)[::-1] for _, _, s in lv]).astype(np.float32))
        rows.append({"step": step, **score(m, arm, seed, P.HELD, cfg), **T.spectral_stats(lv), "heads": heads})

    record(0)
    for step in range(1, steps + 1):
        x, _ = data(rng, arm, cfg["batch"], P.SEEN, cfg)
        loss = F.cross_entropy(m(x)[:, :-1].transpose(1, 2), x[:, 1:])
        opt.zero_grad(); loss.backward(); opt.step()
        if step % every == 0:
            record(step)
    return rows, np.stack(levels), curves(m, arm, seed, cfg) if arm == "repeat" else None


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--arms", nargs="+", default=["repeat", "shuffled", "norepeat"])
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--steps", type=int, default=3000)
    ap.add_argument("--every", type=int, default=20)
    ap.add_argument("--vocab", type=int, default=T.CFG["vocab"])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    torch.set_num_threads(1)
    runs, cuts = {}, {}
    for s in a.seeds:
        for arm in a.arms:
            t0 = time.time()
            rows, lev, cv = train(s, arm, a.lr, a.steps, a.every, dict(T.CFG, vocab=a.vocab))
            runs[f"{arm}/{s}"] = rows
            if cv:
                cuts[str(s)] = cv
            np.savez_compressed(f"{a.out[:-5]}_{arm}_{s}.npz", levels=lev)
            print(f"{arm} seed {s}: {time.time() - t0:.0f}s, last {rows[-1]['gain']:.2f} {rows[-1]['acc']:.2f}", flush=True)
            json.dump({"lr": a.lr, "steps": a.steps, "vocab": a.vocab, "runs": runs, "cuts": cuts}, open(a.out, "w"))
