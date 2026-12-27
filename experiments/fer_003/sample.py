#!/usr/bin/env python3
"""FER-003, step 1: ten sampled answers to each problem. Needs torch, transformers and GSM8K's test.jsonl; resumes where it stopped.

  python experiments/fer_003/sample.py test.jsonl     writes results/fer_003/answers_0.jsonl ... answers_9.jsonl
  python experiments/fer_003/sample.py --mixed DIR    writes DIR/mixed_0.jsonl ...: what experiments/fer_002/measure.py has to measure
Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "fer_002")]
import judge3 as j  # noqa: E402

BATCH, TEMPERATURE = 4, 0.7


def sample(path):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    import generate as g
    data = g.problems(path)
    tok = AutoTokenizer.from_pretrained(g.MODEL, revision=g.REVISION, padding_side="left")
    model = AutoModelForCausalLM.from_pretrained(g.MODEL, revision=g.REVISION, dtype=torch.bfloat16).eval()
    stop, start = tok.convert_tokens_to_ids("<|im_end|>"), time.time()
    last = os.path.join(j.STORE, f"answers_{j.SAMPLES - 1}.jsonl")
    have = {json.loads(x)["line"] for x in open(last)} if os.path.exists(last) else set()
    for first in range(j.LINES[0], j.LINES[-1] + 1, BATCH):
        lines = range(first, first + BATCH)
        if set(lines) <= have:
            continue
        if time.time() - start > 1200:
            sys.exit("stopped before the 30-minute limit; run again to go on")
        torch.manual_seed(first)
        x = tok([g.prompt(tok, data[i]["question"]) for i in lines], return_tensors="pt", padding=True, add_special_tokens=False)
        with torch.no_grad():
            y = model.generate(**x, max_new_tokens=g.LIMIT, do_sample=True, temperature=TEMPERATURE, top_p=1.0, top_k=0,
                               repetition_penalty=1.0, num_return_sequences=j.SAMPLES)[:, x.input_ids.shape[1]:].tolist()
        for k in range(j.SAMPLES):  # the last file is written last, so a half-written batch is not taken for a whole one
            with open(os.path.join(j.STORE, f"answers_{k}.jsonl"), "a") as f:
                for n, i in enumerate(lines):
                    ids = y[n * j.SAMPLES + k]
                    ends = [m for m, t in enumerate(ids) if t == stop or t == tok.pad_token_id]
                    ids = ids[:ends[0]] if ends else ids
                    f.write(json.dumps({"line": i, "key": data[i]["answer"].split("####")[1].strip(), "finished": bool(ends), "ids": ids, "text": tok.decode(ids)}) + "\n")
        print(first, "done", round(time.time() - start), "s", flush=True)


def mixed(folder):
    answers = j.answers()
    keep = j.mixed(answers)
    for k in range(j.SAMPLES):
        with open(os.path.join(folder, f"mixed_{k}.jsonl"), "w") as f:
            f.writelines(json.dumps(answers[i, k]) + "\n" for i in keep if answers[i, k]["finished"])
    print(len(keep), "mixed problems,", sum(answers[i, k]["finished"] for i in keep for k in range(j.SAMPLES)), "answers to measure")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--mixed":
        mixed(sys.argv[2])
    elif len(sys.argv) == 2:
        sample(sys.argv[1])
    else:
        print(__doc__)
        sys.exit(2)
