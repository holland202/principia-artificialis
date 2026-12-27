#!/usr/bin/env python3
"""FER-004, steps 1 and 2: FER-003's sampling and FER-002's measures, with a larger model. Needs torch, transformers and GSM8K's test.jsonl.

  python experiments/fer_004/run_model.py sample test.jsonl    ten answers to each problem; resumes where it stopped
  python experiments/fer_004/run_model.py measure test.jsonl   the finished answers of the mixed problems, in bfloat16; resumes
  python experiments/fer_004/run_model.py g1 test.jsonl        the 0.5B model again, in bfloat16, on FER-003's answers
  python experiments/fer_004/run_model.py noise test.jsonl     ten answers measured three times
Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
UP = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(UP, "fer_003"), os.path.join(UP, "fer_002")]
import judge3 as j  # noqa: E402

STORE = os.path.join(os.path.dirname(UP), "results", "fer_004")
MODEL, REVISION = "Qwen/Qwen2.5-1.5B-Instruct", "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"


def measure(path, prefix, noise=False):
    """The same quantities as FER-002's measure.py, by its own functions; only the number format differs."""
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import generate as g
    import measure as fer2
    data, d = g.problems(path), j.answers()
    tok = AutoTokenizer.from_pretrained(g.MODEL, revision=g.REVISION)
    model = AutoModelForCausalLM.from_pretrained(g.MODEL, revision=g.REVISION, dtype=torch.bfloat16).eval()

    def one(a):
        before = tok(g.prompt(tok, data[a["line"]]["question"]), add_special_tokens=False).input_ids
        with torch.no_grad():
            P = model(torch.tensor([before + a["ids"]]), logits_to_keep=len(a["ids"]) + 1).logits[0, :-1].double()
        P -= P.logsumexp(1, keepdim=True)
        chosen = P[torch.arange(len(P)), torch.tensor(a["ids"])]
        P.exp_()
        top = P.mean(0).topk(49).indices
        rest = (1 - P[:, top].sum(1, keepdim=True)).clamp(min=0)
        return {"line": a["line"], "length": len(a["ids"]), "parts": fer2.parts(P), "unsure": float(-chosen.mean()),
                "movement": float(sum((y - x).abs().sum() for x, y in fer2.pairs(P))), "parts50": fer2.parts(torch.cat([P[:, top], rest], 1))}

    todo, start = [(i, k) for k in range(j.SAMPLES) for i in j.mixed(d) if d[i, k]["finished"]], time.time()
    if noise:
        runs = [[one(d[o]) for o in todo[:10]] for _ in range(3)]
        worst = max(abs(r[n][m] - runs[0][n][m]) / abs(runs[0][n][m]) for r in runs for n in range(10) for m in ("unsure", "movement"))
        print(f"C-NOISE ten answers, three times: largest relative difference of doubt and movement {worst:.1e}")
        return
    for k in range(j.SAMPLES):
        out = os.path.join(STORE, f"{prefix}_{k}.jsonl")
        have = {json.loads(x)["line"] for x in open(out)} if os.path.exists(out) else set()
        for o in (o for o in todo if o[1] == k and o[0] not in have):
            if time.time() - start > 1200:
                sys.exit("stopped before the 30-minute limit; run again to go on")
            with open(out, "a") as f:
                f.write(json.dumps(one(d[o])) + "\n")
    print(len(todo), "answers measured,", round(time.time() - start), "s")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("sample", "measure", "g1", "noise"):
        print(__doc__)
        sys.exit(2)
    if sys.argv[1] == "g1":  # FER-003's own model and answers
        measure(sys.argv[2], "g1")
    else:
        import generate
        generate.MODEL, generate.REVISION, j.STORE = MODEL, REVISION, STORE
        if sys.argv[1] == "sample":
            import sample
            sample.sample(sys.argv[2])
        else:
            measure(sys.argv[2], "measured", sys.argv[1] == "noise")
