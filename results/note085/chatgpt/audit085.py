"""Independent note085 implementation. Place next to the pinned engine.py and weights/."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import torch
from safetensors.torch import load_file

import engine

ROOT = Path(__file__).resolve().parent
SEEDS = {"periodic": 228, "recall": 328, "copy": 428}


def forward(model, tokens, remove=None, replacement=None):
    saved = {}
    def intervene(module, args):
        flat, = args
        heads = flat.unflatten(-1, (2, flat.size(-1) // 2))
        if remove is not None:
            heads = heads.clone()
            heads[:, :, remove] = replacement
        saved["heads"] = heads
        return (heads.flatten(-2),)
    def capture(module, args):
        saved["residual"], = args
    h = model.attn[1].o.register_forward_pre_hook(intervene)
    k = model.lnf.register_forward_pre_hook(capture)
    try:
        model(tokens)
    finally:
        h.remove()
        k.remove()
    return saved["heads"], saved["residual"]


def normalized_parts(residual, eps):
    centered = residual - residual.mean(-1, keepdim=True)
    return centered, (centered.square().mean(-1, keepdim=True) + eps).rsqrt()


def logits(centered, scale, gamma, beta, weight):
    return (centered * scale * gamma + beta) @ weight.T


def decisions(z, y):
    rows = torch.arange(y.numel())
    ok = z.argmax(-1) == y
    competitors = z.clone()
    competitors[rows, y] = -torch.inf
    other = competitors.argmax(-1)
    return ok, other, z[rows, y] - z[rows, other]


def fraction(mask):
    return mask.double().mean().item()


def controls():
    vector = torch.tensor([1., -1., 0., 0.], dtype=torch.float64)
    c, s = normalized_parts(torch.tensor([3., -3., 4., -4.], dtype=torch.float64), 1e-5)
    for values, positive in [([1., -1., 0., 0.], True), ([-3., 3., 4., -4.], False)]:
        a, t = normalized_parts(torch.tensor(values, dtype=torch.float64), 1e-5)
        direct = ((c - a) * s) @ vector
        offset = (a * (t - s)) @ vector
        assert direct > 0 and (offset > direct if positive else abs(offset) <= 1e-10)


def measure(model, tokens, mask, sabotage):
    score = mask[:, :-1]
    target = tokens[:, 1:][score]
    rows = torch.arange(len(target))
    g, b, w = model.lnf.weight.double(), model.lnf.bias.double(), model.head.weight.double()
    heads, residual = forward(model, tokens)
    clean, scale = normalized_parts(residual[:, :-1][score].double(), model.lnf.eps)
    clean_z = logits(clean, scale, g, b, w)
    clean_ok, fixed, clean_margin = decisions(clean_z, target)
    joint = clean_ok.clone()
    cells = []
    for removed in range(2):
        replacement = heads[:, :, removed].mean((0, 1))
        intervened, residual = forward(model, tokens, removed, replacement)
        change = (intervened[:, :, 1-removed] - heads[:, :, 1-removed]).abs().max().item()
        centered, new_scale = normalized_parts(residual[:, :-1][score].double(), model.lnf.eps)
        frozen = logits(centered, scale, g, b, w)
        actual = frozen if sabotage else logits(centered, new_scale, g, b, w)
        actual_ok, rival, margin = decisions(actual, target)
        joint &= actual_ok
        f = frozen[rows, target] - frozen[rows, fixed]
        a = actual[rows, target] - actual[rows, fixed]
        d, r = clean_margin - f, a - f
        assert ((a - clean_margin) - (r - d)).abs().max().item() <= 1e-9
        keep = clean_ok & (d > 0)
        n = int(keep.sum())
        sd, sr = d[keep].sum().item(), r[keep].sum().item()
        ind = n == 0 or sd / n < .01
        cells.append(dict(n_scored=len(target), n_eligible=n, sum_D=sd, sum_R=sr,
                          share=None if ind else sr/sd, indeterminate=ind,
                          mean_margin_clean=clean_margin.mean().item(), mean_margin_one=margin.mean().item(),
                          frac_margin_one_positive=fraction(margin > 0), frac_competitor_switch=fraction(rival != fixed),
                          frac_correct_clean=fraction(clean_ok), frac_correct_one=fraction(actual_ok),
                          max_retained_head_change=change))
    for cell in cells:
        cell["frac_correct_joint"] = fraction(joint)
    return cells


@torch.inference_mode()
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sabotage", action="store_true")
    args = parser.parse_args()
    torch.set_num_threads(1)
    controls()
    expected = {p: h for h, p in (line.split() for line in (ROOT/"SHA256SUMS").read_text().splitlines())}
    outputs = {}
    for seed in range(1, 7):
        name = f"weights/engine2_seed{seed}.safetensors"
        path = ROOT / name
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected[name]
        model = engine.TinyEngine(engine.CFG2).eval()
        model.load_state_dict(load_file(str(path)))
        for task, s in SEEDS.items():
            batch = engine.make_batch(np.random.default_rng(s), 256, 128, task, engine.PERIODS_HELD)
            for j, cell in enumerate(measure(model, *batch, args.sabotage)):
                key = f"{seed}/{task}/L1H{j}"
                print(key, cell["n_scored"], flush=True)
                outputs[key] = cell
    cells = list(outputs.values())
    below = lambda t: sum(c["share"] is not None and c["share"] < t for c in cells)
    scores = [all(c["max_retained_head_change"] <= 1e-6 for c in cells), below(.25) >= 19,
              below(.25) >= 30, sum(c["sum_R"] > 0 for c in cells) >= 30,
              sum(c["mean_margin_clean"] >= 1.5*c["mean_margin_one"] for c in cells) >= 30,
              all(c["frac_margin_one_positive"] >= .95 for c in cells), True]
    print("P1-P7", scores, "sensitivity", [below(t) for t in (.1,.25,.5)])
    rounded = {k: {m: round(v, 6) if isinstance(v, float) else v for m,v in c.items()} for k,c in outputs.items()}
    data = json.dumps(rounded, sort_keys=True, separators=(",", ":")).encode()
    (ROOT / ("sabotage.json" if args.sabotage else "canonical.json")).write_bytes(data)
    print("SHA256", hashlib.sha256(data).hexdigest())
    if args.sabotage:
        assert all(c["sum_R"] == 0 for c in cells) and not scores[3]
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
