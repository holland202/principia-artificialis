#!/usr/bin/env python3
"""FER-002, step 2: the word distributions behind each answer, and F with its rivals. Needs torch, transformers and the GSM8K files.

  python measure.py --gate                                    G1: the fast F against the note's own function
  python measure.py SPLIT.jsonl ANSWERS.jsonl OUT.jsonl       one line per answer; resumes where it stopped
  python measure.py SPLIT.jsonl ANSWERS.jsonl --noise         C-NOISE: the first ten answers, three times
Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import json
import os
import sys
import time

import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(os.path.dirname(os.path.dirname(HERE)), "scripts"), HERE]
import note043_reference as note  # noqa: E402

WEIGHTS = (0.1, 1.0, 1.0, 0.5)


def pairs(P, part=64):
    """Neighbouring rows, 64 steps at a time: a whole answer in float64 is half a gigabyte."""
    for i in range(0, len(P) - 1, part):
        n = min(part, len(P) - 1 - i)
        yield P[i:i + n], P[i + 1:i + 1 + n]


def curvature(P, order=None):
    """Sum of W1 - 1 over the steps; `order` renumbers the words."""
    d = (a / a.sum(1, keepdim=True) - b / b.sum(1, keepdim=True) for a, b in pairs(P))
    return float(sum((torch.cumsum(x if order is None else x[:, order], 1).abs().sum(1) - 1).sum() for x in d))


def parts(P):
    """The note's four parts, unweighted, for a steps x words matrix of probabilities (float64)."""
    entropy = sum(((b + 1e-12) * ((b + 1e-12) / (a + 1e-12)).log()).sum() for a, b in pairs(P))
    mean = P.mean(0)
    # centred steps x steps matrix: same non-zero eigenvalues as the words x words covariance
    cross = P @ mean
    gram = (P @ P.T - cross[:, None] - cross[None] + mean @ mean).numpy() / (len(P) - 1)
    zeros = np.zeros(1 if P.shape[1] > len(P) else 0)  # the big matrix has more eigenvalues, all 0; one stands for all
    return [curvature(P), float(entropy), float(-P.std(1, correction=0).mean()), gaps(np.concatenate([np.linalg.eigvalsh(gram), zeros]))]


def gaps(eigenvalues):
    """rmt_variance of the note, from the eigenvalues on."""
    s = np.diff(np.sort(eigenvalues))
    s = s[s > 1e-6]
    return 0.0 if len(s) < 2 else float(np.var(s / s.mean()))


def free_energy(P):
    return sum(w * x for w, x in zip(WEIGHTS, parts(P)))


def gate():
    rng = np.random.default_rng(43)
    paths = [note.generate_trajectory(15, True), note.generate_trajectory(15, False)]
    paths += [list(rng.dirichlet(np.full(300, 0.02), size=int(rng.integers(5, 60)))) for _ in range(20)]
    worst = max(abs(free_energy(torch.tensor(np.array(p))) - note.free_energy(p)) for p in paths)
    print(f"G1 largest difference to note.free_energy over {len(paths)} paths: {worst:.1e}")
    return worst <= 1e-9


def main(argv):
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import generate as g
    noise = argv[2] == "--noise"
    data, answers = g.problems(argv[0]), [json.loads(line) for line in open(argv[1])]
    tok = AutoTokenizer.from_pretrained(g.MODEL, revision=g.REVISION)
    model = AutoModelForCausalLM.from_pretrained(g.MODEL, revision=g.REVISION, dtype=torch.float32).eval()
    size = model.lm_head.weight.shape[0]
    orders = [torch.tensor(np.random.default_rng([43, k]).permutation(size)) for k in range(3)]

    def one(a, shuffles=True):
        before = tok(g.prompt(tok, data[a["line"]]["question"]), add_special_tokens=False).input_ids
        with torch.no_grad():
            P = model(torch.tensor([before + a["ids"]]), logits_to_keep=len(a["ids"]) + 1).logits[0, :-1].double()
        P -= P.logsumexp(1, keepdim=True)
        chosen = P[torch.arange(len(P)), torch.tensor(a["ids"])]
        P.exp_()
        x = {"line": a["line"], "length": len(a["ids"]), "parts": parts(P),
             "unsure": float(-chosen.mean()),
             "movement": float(sum((b - a).abs().sum() for a, b in pairs(P)))}
        top = P.mean(0).topk(49).indices
        x["parts50"] = parts(torch.cat([P[:, top], (1 - P[:, top].sum(1, keepdim=True)).clamp(min=0)], 1))
        if shuffles:
            x["curvature_shuffled"] = [curvature(P, o) for o in orders]
        return x

    if noise:
        runs = [[sum(w * v for w, v in zip(WEIGHTS, one(a, False)["parts"])) for a in answers[:10]] for _ in range(3)]
        r = np.array(runs)
        print(f"C-NOISE ten answers, three times: largest relative difference of F {np.max(np.ptp(r, axis=0) / np.abs(r[0])):.1e}")
        return
    out, start = argv[2], time.time()
    have = {json.loads(line)["line"] for line in open(out)} if os.path.exists(out) else set()
    for a in answers:
        if a["line"] in have:
            continue
        if time.time() - start > 1500:
            sys.exit("stopped before the 30-minute limit; run again to go on")
        with open(out, "a") as f:
            f.write(json.dumps(one(a)) + "\n")
    print("done", round(time.time() - start), "s")


if __name__ == "__main__":
    if sys.argv[1:] == ["--gate"]:
        sys.exit(0 if gate() else 1)
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(2)
    main(sys.argv[1:])
