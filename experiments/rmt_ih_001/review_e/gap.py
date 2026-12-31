"""Does the bar of 0.0001 on the forward gap tell a wrong hand-made pass from rounding? Untrained models only, no study seed, no training."""
import inspect
import sys

sys.path.insert(0, sys.argv[1])
import numpy as np
import torch

import explore_c2 as P
import heads_e as H
import tinyih as T

torch.set_num_threads(1)
src = inspect.getsource(H.run)
faults = {
    "none": None,
    "scale of the attention scores off by 1 percent": ("/ at.dh ** 0.5", "/ (1.01 * at.dh ** 0.5)"),
    "scale of the attention scores off by 0.01 percent": ("/ at.dh ** 0.5", "/ (1.0001 * at.dh ** 0.5)"),
    "mask one step too strict": (".masked_fill(~tri,", ".masked_fill(~(tri.tril(-1) | torch.eye(tri.shape[0], dtype=torch.bool)[:, :1].bool() & (torch.arange(tri.shape[0]) == 0)),"),
    "values without the layer norm": ("sh(at.v(ln(h)))", "sh(at.v(h))"),
    "keys without the layer norm": ("else ln(h)", "else h"),
    "residual connection from the start": ("h = h + at.o", "h = start + at.o"),
    "no last layer norm": ("m.out(m.lnf(h))", "m.out(h)"),
    "layer 2 always blind": ("if blind and li == 1", "if li == 1"),
    "positions shifted by one": ("m.pos(torch.arange(x.shape[1]))", "m.pos(torch.arange(x.shape[1]).roll(1))"),
}
x = P.periodic(np.random.default_rng(1), 8, P.HELD, T.CFG)[0]; worst = {}
for label in range(5):
    torch.manual_seed(5000 + label); m = T.TinyAttnOnly(T.CFG)
    if label >= 3:                                   # larger weights, as after training: the scores and the logits get larger
        with torch.no_grad():
            for p in m.parameters(): p.mul_(2.0 if label == 3 else 3.0)
    for name, change in faults.items():
        text = src if change is None else src.replace(*change); assert change is None or text != src, name
        space = dict(vars(H)); exec(text, space)
        with torch.no_grad(): g = float((space["run"](m, x)[0] - m(x)).abs().max())
        worst.setdefault(name, []).append(g)
for name, g in worst.items(): print(f"{name:52} smallest {min(g):.1e} largest {max(g):.1e}", "refused in", sum(v > 1e-4 for v in g), "of", len(g))
