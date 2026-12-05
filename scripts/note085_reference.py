"""note085: LayerNorm offset share for the tiny engine's layer-1 backup heads (Claude's implementation).

Spec: research_notes/note085_layernorm_offset_backup_heads.md (registered fd97edb), plus the clarification on
PR #222 (note085/claude/003): every logit, argmax and margin comes from lnf recomputed in float64 on the float32
pre-lnf residual, then the float64 unembedding.

Modes
  python scripts/note085_reference.py              replay results/note085/claude_output.json (no torch)
  python scripts/note085_reference.py --sabotage   replay with R set to 0 (the scale frozen in both arms); must exit 1
  python scripts/note085_reference.py --live [--sabotage]   compute (needs torch, numpy, safetensors)
  python scripts/note085_reference.py --controls   P7 arithmetic controls only (no torch)
"""
import hashlib
import json
import math
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "results", "note085")
OUTPUT = os.path.join(OUT, "claude_output.json")
HF = "https://huggingface.co/holland202/tiny-engine-165k/resolve/main/"
WORK = os.path.join(os.path.expanduser("~"), "note084_work")   # same weight cache as note084
SEEDS = (1, 2, 3, 4, 5, 6)
TASKS = ("periodic", "recall", "copy")
TASK_SEED = {"periodic": 228, "recall": 328, "copy": 428}
N, T = 256, 128
HEADS = ("L1H0", "L1H1")
RECORDED = ((True, False, False, True, False, True, True), "58eedc936baf81fadd44a6c975abbc9225370c925ac4a90bf45a7a969d835705")  # results/note085/claude_run.txt


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def r6(v):
    return None if v is None else round(float(v), 6)


# ------------------------------------------------------------------ P7 arithmetic controls (pure)
def controls():
    w = (1.0, -1.0, 0.0, 0.0)

    def stats(x):
        m = sum(x) / len(x)
        return m, 1.0 / math.sqrt(sum((a - m) ** 2 for a in x) / len(x) + 1e-5)

    def con(x, m, inv):
        return sum(wi * (xi - m) * inv for wi, xi in zip(w, x))
    out = {}
    for name, clean, abl in (("positive", (3, -3, 4, -4), (1, -1, 0, 0)), ("negative", (3, -3, 4, -4), (-3, 3, 4, -4))):
        mc, ic = stats(clean)
        ma, ia = stats(abl)
        C, F, A = con(clean, mc, ic), con(abl, ma, ic), con(abl, ma, ia)
        out[name] = (C - F, A - F)
    pos_ok = out["positive"][0] > 0 and out["positive"][1] > out["positive"][0]
    neg_ok = out["negative"][0] > 0 and abs(out["negative"][1]) <= 1e-10
    print("  P7 positive D=%.6f R=%.6f | negative D=%.6f R=%.6f" % (*out["positive"], *out["negative"]))
    return pos_ok and neg_ok


# ------------------------------------------------------------------ live computation
def live(sabotage):
    import numpy as np
    import torch
    import torch.nn.functional as F
    from safetensors.torch import load_file
    sys.path.insert(0, os.path.join(ROOT, "experiments", "tiny_engine"))
    import engine as E

    sums = dict(reversed(ln.split()) for ln in open(os.path.join(WORK, "SHA256SUMS")))
    torch.set_num_threads(1)
    st = {"mode": "clean", "drop": None, "mean": None, "y": None, "resid": None}

    def l1_forward(attn):
        def forward(x, pos=None):
            b, t, d = x.shape
            sh = lambda z: z.view(b, t, attn.h, attn.dh).transpose(1, 2)
            q, k = sh(attn.q(x)), sh(attn.k(x))
            if attn.use_rope:
                q, k = E.rope(q, frac=attn.rope_frac, pos=pos), E.rope(k, frac=attn.rope_frac, pos=pos)
            y = F.scaled_dot_product_attention(q, k, sh(attn.v(x)), is_causal=True)   # (b, h, t, dh)
            st["y"] = y.detach().clone()
            if st["mode"] == "ablate":
                y = y.clone()
                y[:, st["drop"]] = st["mean"][st["drop"]].view(1, 1, -1).expand(b, t, attn.dh)
            return attn.o(y.transpose(1, 2).reshape(b, t, d))
        return forward

    out = {}
    for seed in SEEDS:
        rel = "weights/engine2_seed%d.safetensors" % seed
        path = os.path.join(WORK, rel)
        if not os.path.exists(path):
            urllib.request.urlretrieve(HF + rel, path)
        if hashlib.sha256(open(path, "rb").read()).hexdigest() != sums[rel]:
            raise SystemExit("checksum mismatch " + rel)
        m = E.TinyEngine(E.CFG2)
        m.load_state_dict(load_file(path))
        m.eval()
        m.attn[1].forward = l1_forward(m.attn[1])
        m.lnf.register_forward_hook(lambda mod, inp, outp: st.__setitem__("resid", inp[0].detach().clone()))
        g = m.lnf.weight.detach().double()
        be = m.lnf.bias.detach().double()
        eps = m.lnf.eps
        W = m.head.weight.detach().double()                       # (VOCAB, d)

        for task in TASKS:
            x, mask = E.make_batch(np.random.default_rng(TASK_SEED[task]), N, T, task, E.PERIODS_HELD)
            sc = mask[:, :-1]                                       # scored positions: t predicts t+1
            tgt = x[:, 1:][sc]                                      # (S,)
            with torch.no_grad():
                st["mode"] = "clean"
                m(x)
            y_clean = st["y"]
            means = y_clean.mean(dim=(0, 2))                        # (h, dh), over batch and all positions
            rc = st["resid"][:, :-1][sc].double()                   # (S, d)
            mu_c = rc.mean(-1, keepdim=True)
            inv_c = 1.0 / torch.sqrt(rc.var(-1, unbiased=False, keepdim=True) + eps)
            logit_c = ((rc - mu_c) * inv_c * g + be) @ W.T          # (S, V)
            S = tgt.shape[0]
            ar = torch.arange(S)
            other = logit_c.clone()
            other[ar, tgt] = -math.inf
            comp = other.argmax(-1)                                 # first max = lowest id on exact ties
            correct_c = logit_c.argmax(-1) == tgt
            margin_c = logit_c[ar, tgt] - other.max(-1).values
            cvec = W[tgt] - W[comp]                                 # (S, d) contrast vectors
            C = (((rc - mu_c) * inv_c * g + be) * cvec).sum(-1)
            per_head_correct = {}
            for drop in (0, 1):
                keep = 1 - drop
                with torch.no_grad():
                    st.update(mode="ablate", drop=drop, mean=means)
                    m(x)
                y_abl = st["y"]
                max_change = float((y_abl[:, keep] - y_clean[:, keep]).abs().max())
                ra = st["resid"][:, :-1][sc].double()
                mu_a = ra.mean(-1, keepdim=True)
                inv_a = 1.0 / torch.sqrt(ra.var(-1, unbiased=False, keepdim=True) + eps)
                if sabotage:                                        # scale frozen in both arms: R must vanish
                    inv_a = inv_c
                Fc = (((ra - mu_a) * inv_c * g + be) * cvec).sum(-1)
                Ac = (((ra - mu_a) * inv_a * g + be) * cvec).sum(-1)
                D, R = C - Fc, Ac - Fc
                ident = float(((Ac - C) - (R - D)).abs().max())
                if ident > 1e-9:
                    raise SystemExit("identity A-C = R-D violated: %g" % ident)
                logit_a = ((ra - mu_a) * inv_a * g + be) @ W.T
                oth_a = logit_a.clone()
                oth_a[ar, tgt] = -math.inf
                margin_a = logit_a[ar, tgt] - oth_a.max(-1).values
                correct_a = logit_a.argmax(-1) == tgt
                per_head_correct[drop] = correct_a
                elig = correct_c & (D > 0)
                ne = int(elig.sum())
                sD, sR = float(D[elig].sum()), float(R[elig].sum())
                indet = ne == 0 or (sD / ne) < 0.01
                out["%d/%s/%s" % (seed, task, HEADS[drop])] = {
                    "n_scored": int(S), "n_eligible": ne, "sum_D": r6(sD), "sum_R": r6(sR),
                    "share": None if indet else r6(sR / sD), "indeterminate": bool(indet),
                    "mean_margin_clean": r6(margin_c.mean()), "mean_margin_one": r6(margin_a.mean()),
                    "frac_margin_one_positive": r6((margin_a > 0).double().mean()),
                    "frac_competitor_switch": r6((oth_a.argmax(-1) != comp).double().mean()),
                    "frac_correct_clean": r6(correct_c.double().mean()),
                    "frac_correct_one": r6(correct_a.double().mean()),
                    "frac_correct_joint": None, "max_retained_head_change": r6(max_change)}
            joint = r6((correct_c & per_head_correct[0] & per_head_correct[1]).double().mean())
            for h in HEADS:
                out["%d/%s/%s" % (seed, task, h)]["frac_correct_joint"] = joint
            print("  seed %d %-8s scored %d" % (seed, task, S), flush=True)
    return out


# ------------------------------------------------------------------ judging (pure)
def judge(out):
    cells = sorted(out)
    held = {}
    print("cells: %d" % len(cells))
    for k in cells:
        c = out[k]
        print("  %-16s scored %5d eligible %5d sum_D %12.4f sum_R %11.4f share %s | margin clean %.3f one %.3f | correct one %.4f joint %.4f | switch %.4f | retained change %.1e"
              % (k, c["n_scored"], c["n_eligible"], c["sum_D"], c["sum_R"],
                 "indet." if c["share"] is None else "%.4f" % c["share"], c["mean_margin_clean"], c["mean_margin_one"],
                 c["frac_correct_one"], c["frac_correct_joint"], c["frac_competitor_switch"], c["max_retained_head_change"]))
    below = sum(1 for k in cells if not out[k]["indeterminate"] and out[k]["share"] < 0.25)
    sens = {t: sum(1 for k in cells if not out[k]["indeterminate"] and out[k]["share"] < t) for t in (0.10, 0.50)}
    print("  determinate cells below 0.25: %d of 36 (sensitivity: below 0.10 %d, below 0.50 %d); indeterminate %d"
          % (below, sens[0.10], sens[0.50], sum(out[k]["indeterminate"] for k in cells)))
    held["P1"] = all(out[k]["max_retained_head_change"] <= 1e-6 for k in cells)
    held["P2"] = below >= 19
    held["P3"] = below >= 30
    held["P4"] = sum(1 for k in cells if out[k]["n_eligible"] and out[k]["sum_R"] > 0) >= 30
    held["P5"] = sum(1 for k in cells if out[k]["mean_margin_clean"] >= 1.5 * out[k]["mean_margin_one"]) >= 30
    held["P6"] = all(out[k]["frac_margin_one_positive"] >= 0.95 for k in cells)
    held["P7"] = controls()
    print("  P4 count %d | P5 count %d | P6 min frac positive %.4f"
          % (sum(1 for k in cells if out[k]["n_eligible"] and out[k]["sum_R"] > 0),
             sum(1 for k in cells if out[k]["mean_margin_clean"] >= 1.5 * out[k]["mean_margin_one"]),
             min(out[k]["frac_margin_one_positive"] for k in cells)))
    return held


def main(argv):
    if "--controls" in argv:
        return 0 if controls() else 1
    sabotage = "--sabotage" in argv
    print("note085 | Claude's implementation%s" % (" | SABOTAGE (scale frozen in both arms)" if sabotage else ""))
    if "--live" in argv:
        out = live(sabotage)
        if not sabotage:
            os.makedirs(OUT, exist_ok=True)
            with open(OUTPUT, "w") as f:
                f.write(canonical(out))
    else:
        out = json.load(open(OUTPUT))
        if sabotage:  # replay equivalent of freezing the scale in both arms: R = 0 everywhere
            out = {k: dict(v, sum_R=0.0, share=None if v["indeterminate"] else 0.0) for k, v in out.items()}
    print("canonical output sha256:", hashlib.sha256(canonical(out).encode()).hexdigest())
    held = judge(out)
    for k in sorted(held):
        print("  %s  %s" % (k, "HELD" if held[k] else "REFUTED"))
    print("VERDICT %d of %d as registered (P8 is judged on PR #222 by comparing digests and values)" % (sum(held.values()), len(held)))
    digest = hashlib.sha256(canonical({"held": held, "out": out}).encode()).hexdigest()
    print("DIGEST", digest)
    if RECORDED is None:
        print("RECORDED not pinned yet")
        return 1 if sabotage else 0
    ok = (tuple(held[k] for k in sorted(held)), digest) == RECORDED
    print("RECORDED", "match" if ok else "MISMATCH")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
