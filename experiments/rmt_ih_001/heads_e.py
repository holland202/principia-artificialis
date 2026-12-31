"""RMT-IH-001 part E: which heads copy by content, and does the top value fall in those heads? Measurements per head on the models of part D
and on models trained with one fixed distance (the task of parts A and B), which copy without matching content.

    python3 heads_e.py --seed 901 --arm repeat|shuffled|norepeat|fixed --out FILE.json

Written by Claude Duet (Anthropic) at Chad Holland's direction, 2026-12-30. SELF-TESTED only. NOT a trained product."""
import argparse
import copy
import json
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

import check_e as C
import dip_d as D
import explore_c2 as P
import hold_e
import tinyih as T


@torch.no_grad()
def run(m, x, flat=(), blind=False, means=None, swap=None, keys=None):
    """Forward pass by hand. Returns logits, attention [layer][batch, head, query, key] and the head outputs.
    flat: heads (layer, head) whose output is replaced by its mean over all sequences and positions, taken from `means`.
    swap: {(layer, head): attention to use in place of the head's own}.
    blind: the keys of layer 2 are computed as if layer 1 had written nothing.
    keys: what layer 1 wrote in another run (batch, position, d); the keys of layer 2 are computed as if layer 1 had written that."""
    h = m.emb(x) + m.pos(torch.arange(x.shape[1])); start = h; att, outs = [], []
    tri = torch.ones(x.shape[1], x.shape[1], dtype=torch.bool).tril()
    for li, (ln, at) in enumerate(zip(m.lns, m.attn)):
        b, t, d = h.shape; sh = lambda z: z.view(b, t, at.h, at.dh).transpose(1, 2)
        key = ln(start) if blind and li == 1 else ln(start + keys) if keys is not None and li == 1 else ln(h)
        s = sh(at.q(ln(h))) @ sh(at.k(key)).transpose(2, 3) / at.dh ** 0.5
        a = s.masked_fill(~tri, float("-inf")).softmax(-1)
        for (l, k), other in (swap or {}).items():
            if l == li: a = a.clone(); a[:, k] = other
        y = a @ sh(at.v(ln(h)))                                                                # batch, head, position, dh
        for (l, k) in flat:
            if l == li: y[:, k] = means[l][k]
        att.append(a); outs.append(y); h = h + at.o(y.transpose(1, 2).reshape(b, t, d))
    return m.out(m.lnf(h)), att, outs


def follow(x, att):
    """Per head: the attention that goes to tokens standing right after an earlier copy of the current token, averaged over the queries that
    have such a place, and the share it would get from even attention."""
    b, t = x.shape; same = x[:, :, None] == x[:, None, :]                                     # query, key: the same token
    after = torch.zeros(b, t, t, dtype=torch.bool); after[:, :, 1:] = same[:, :, :-1]                # key stands after a copy of the query's token
    idx = torch.arange(t); after &= idx[None, None, :] < idx[None, :, None]                       # strictly before the query
    ask = after.any(-1); ask[:, 0] = False; even = after.float().sum(-1) / (idx + 1)
    return [float((att[:, k] * after).sum(-1)[ask].mean()) for k in range(att.shape[1])], float(even[ask].mean())


def lonely(rng, n, cfg, tries=8):
    """n prefixes of 40 different tokens; each is shown `tries` times, followed by a copy of the token at another of its places. Nothing else
    repeats, so there is no period to read off, and the inputs of one prefix differ in their last token only (the second probe of
    Lin, arXiv 2612.45995). Returns the inputs and, per prefix, the places right after the drawn ones."""
    x = np.zeros((n, tries, 42), int); place = np.zeros((n, tries), int)
    for i in range(n):
        x[i, :, 1:41] = rng.permutation(np.arange(1, cfg["vocab"]))[:40]; p = rng.choice(np.arange(1, 40), tries, replace=False)
        x[i, :, 41] = x[i, 0, p]; place[i] = p + 1
    return torch.from_numpy(x).long(), torch.from_numpy(place)


def contrast(att, place):
    """Per head: attention from the last token to the place after its earlier copy, minus what the same place gets when the last token is another
    one. Zero for a head that goes by position."""
    n, k = place.shape; a = att[:, :, -1].reshape(n, k, att.shape[1], -1)                     # prefix, input, head, key
    q = torch.stack([a[torch.arange(n)[:, None], torch.arange(k)[None], :, place[:, j:j + 1].expand(n, k)] for j in range(k)], 2)      # prefix, input, place j, head
    own = torch.diagonal(q, dim1=1, dim2=2).mean((0, 2)); other = (q.sum((0, 1, 2)) - own * n * k) / (n * k * (k - 1))
    return [float(v) for v in own - other], [float(v) for v in own]


def borrowed(m, seed, cfg, heads, n=256):
    """Copying accuracy when the heads named take their attention from ANOTHER sequence: one that repeats with the same length (its places are right, its
    tokens are not), or one with a different length (the places are wrong too). Same size of intervention, different information."""
    L = P.HELD; r = np.random.default_rng(40_000 + seed); out = {}
    X = {k: P.periodic(r, n // 4, (k,), cfg) for k in L}; Z = {k: run(m, P.periodic(r, n // 4, (k,), cfg)[0])[1] for k in L}
    for name, src in (("own", None), ("same length", lambda i: L[i]), ("other length", lambda i: L[(i + 1) % 4])):
        hit = tot = 0
        for i, k in enumerate(L):
            x, mask = X[k]; q = mask[:, 1:]; g = run(m, x, swap={(l, h): Z[src(i)][l][:, h] for l, h in heads} if src else None)[0]
            hit += int((g[:, :-1].argmax(-1) == x[:, 1:])[q].sum()); tot += int(q.sum())
        out[name] = hit / tot
    return out


@torch.no_grad()
def first_layer(m, x):
    """What layer 1 writes into the stream."""
    y = run(m, x)[2][0]; b, h, t, d = y.shape
    return m.attn[0].o(y.transpose(1, 2).reshape(b, t, h * d))


def relabel(x, cfg, by=31):
    """Every token replaced by another one, always by the same: the repeats stay where they are, no place keeps its token. The start sign stays."""
    n = cfg["vocab"] - 1
    return torch.where(x > 0, (x - 1 + by) % n + 1, x)


def measure(m, seed, cfg, full=True, arm="repeat"):
    rng = np.random.default_rng(30_000 + seed); x, mask = P.periodic(rng, 256, P.HELD, cfg); k = mask[:, 1:]
    acc = lambda lg: float((lg[:, :-1].argmax(-1) == x[:, 1:])[k].float().mean())
    lg, att, outs = run(m, x); r = {"acc": acc(lg)}
    f = [follow(x, a) for a in att]; r["follow"], r["even"] = [q[0] for q in f], f[0][1]
    y, place = lonely(rng, 64, cfg); ly, ay, _ = run(m, y.reshape(-1, 42)); want = torch.gather(y, 2, place[:, :, None])[:, :, 0].reshape(-1)
    r["content"], r["lonely"] = map(list, zip(*[contrast(a, place) for a in ay])); r["lonely_acc"] = float((ly[:, -1].argmax(-1) == want).float().mean())
    r["top"] = [float(np.max(s) / np.mean(s)) for _, _, s in T.head_qk_levels(m, cfg)]
    if full:
        r["gain"] = D.score(m, "shuffled" if arm == "shuffled" else "repeat", seed, P.HELD, cfg)["gain"]
        means = [o.mean((0, 2)) for o in outs]; heads = [(l, h) for l in range(2) for h in range(2)]
        r["without"] = {f"{l}{h}": acc(run(m, x, [(l, h)], means=means)[0]) for l, h in heads}
        r["without_layer2"] = acc(run(m, x, heads[2:], means=means)[0])
        r["borrowed"] = {"layer 2": borrowed(m, seed, cfg, heads[2:]), **{f"{l}{h}": borrowed(m, seed, cfg, [(l, h)]) for l, h in heads[2:]}}
        lb, ab, _ = run(m, x, blind=True); r["blind"] = {"acc": acc(lb), "follow": follow(x, ab[1])[0]}
        lr, ar, _ = run(m, x, keys=first_layer(m, relabel(x, cfg))); r["relabel"] = {"acc": acc(lr), "follow": follow(x, ar[1])[0]}
        fx = T.batch(rng, "repeat", dict(cfg, batch=256)); r["fixed_acc"] = float((m(fx)[:, 33:-1].argmax(-1) == fx[:, 34:]).float().mean())
    return r


def gaps(m, x):
    """How far the pass written by hand is from the model's own: in single precision, largest difference; in double precision, relative to the largest logit.
    In double precision rounding is about 1e-14 and every planted fault of the review above 1e-6 (AMENDMENT_E1.md, item 3)."""
    with torch.no_grad():
        d = copy.deepcopy(m).double(); own = d(x)
        return float((run(m, x)[0] - m(x)).abs().max()), float((run(d, x)[0] - own).abs().max() / own.abs().max())


def plan(a):
    """(SHA-256 of the approval, lock commit), None for seeds that are not registered. For a registered seed anything but the registered run ends the program
    before a number is drawn: no approval of these very files, another arm, other settings, or a trace that is there already."""
    if a.seed not in C.SEEDS: return None
    try:
        approved = hold_e.held()
        C.require(a.arm in C.ARMS, "not an arm of part E")
        C.require({k: getattr(a, k) for k in C.SETTINGS} == C.SETTINGS, "not the registered settings")
        C.require(a.out.endswith(".json") and not Path(a.out).exists(), "the trace is there already, or does not end in .json")
        return approved
    except ValueError as why: sys.exit(f"HOLD: {why}. Nothing was run.")


def main():
    p = argparse.ArgumentParser(); p.add_argument("--seed", type=int, required=True); p.add_argument("--arm", required=True); p.add_argument("--out", required=True)
    p.add_argument("--steps", type=int, default=800); p.add_argument("--lr", type=float, default=1e-4); p.add_argument("--every", type=int, default=20); a = p.parse_args()
    approved = plan(a)
    torch.set_num_threads(1); torch.manual_seed(a.seed); torch.use_deterministic_algorithms(True); rng = np.random.default_rng(a.seed); cfg = T.CFG
    m = T.TinyAttnOnly(cfg); opt = torch.optim.AdamW(m.parameters(), lr=a.lr, weight_decay=0.0); rows = [dict(step=0, **measure(m, a.seed, cfg, arm=a.arm))]
    for step in range(1, a.steps + 1):
        x = T.batch(rng, "repeat", cfg) if a.arm == "fixed" else D.data(rng, a.arm, cfg["batch"], P.SEEN, cfg)[0]
        loss = F.cross_entropy(m(x)[:, :-1].transpose(1, 2), x[:, 1:]); opt.zero_grad(); loss.backward(); opt.step()
        if step % a.every == 0: rows.append(dict(step=step, **measure(m, a.seed, cfg, step == a.steps, a.arm)))
    gap, gap64 = gaps(m, P.periodic(np.random.default_rng(1), 8, P.HELD, cfg)[0])        # the hand-made pass is the model's own
    made = dict(steps=a.steps, lr=a.lr, every=a.every, torch=torch.__version__, numpy=np.__version__, sources=C.sources(), plan=approved and approved[0], lock=approved and approved[1])
    json.dump({"seed": a.seed, "arm": a.arm, "made": made, "gap": gap, "gap64": gap64, "rows": rows}, open(a.out, "w")); torch.save(m.state_dict(), a.out[:-5] + ".pt")
    r = rows[-1]
    if approved: print(a.arm, a.seed, "done, measurements are not shown before the first score"); return
    print(a.arm, a.seed, f"gap {gap:.1e}", {k: (np.round(v, 2).tolist() if isinstance(v, list) else v if isinstance(v, dict) else round(v, 3)) for k, v in r.items()})


if __name__ == "__main__": main()
