#!/usr/bin/env python3
"""CALC-001, step 1: a small model answers each question several times. Needs torch, transformers and the GSM8K files.

  python generate.py FILE.jsonl FIRST LAST TRIES OUT.jsonl     one line per question; run again to go on where it stopped
Claude (Anthropic, Opus 5.6) at Chad Holland's direction. SELF-TESTED only.
"""
import hashlib
import json
import os
import sys
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL, REVISION = "Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"
SHA = {"test.jsonl": "3730d312f6e3440559ace48831e51066acaca737f6eabec99bccb9e4b3c39d14",
       "train.jsonl": "17f347dc51477c50d4efb83959dbb7c56297aba886e5544ee2aaed3024813465"}
RULE = "Solve the problem. Write only the calculations, one per line, like 12 * 3 = 36. Then write: The answer is <number>."
SHOWN = [  # GSM8K training lines 0 and 5, answers shortened to their calculations
    ("Natalia sold clips to 48 of her friends in April, and then she sold half as many clips in May. How many clips did "
     "Natalia sell altogether in April and May?", "48 / 2 = 24\n48 + 24 = 72\nThe answer is 72."),
    ("Mark has a garden with flowers. He planted plants of three different colors in it. Ten of them are yellow, and there "
     "are 80% more of those in purple. There are only 25% as many green flowers as there are yellow and purple flowers. How "
     "many flowers does Mark have in his garden?",
     "80 / 100 * 10 = 8\n10 + 8 = 18\n25 / 100 * (10 + 18) = 7\n10 + 18 + 7 = 35\nThe answer is 35.")]
LIMIT, ROWS = 128, 64
TEMPERATURE, TOP_K, TOP_P = 0.7, 20, 0.8  # the settings the model ships with, without its repetition penalty


def prompt(tok, question):
    chat = [{"role": "system", "content": RULE}]
    for q, a in SHOWN:
        chat += [{"role": "user", "content": q}, {"role": "assistant", "content": a}]
    return tok.apply_chat_template(chat + [{"role": "user", "content": question}], tokenize=False, add_generation_prompt=True)


def problems(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA[os.path.basename(path)]:
        sys.exit("not the registered GSM8K file")
    return [json.loads(line) for line in raw.decode().splitlines()]


def pick(logits):
    """Temperature, then the 20 likeliest tokens, then the likeliest 80% of those, as the transformers library does it."""
    v, i = torch.topk(logits.float() / TEMPERATURE, TOP_K, dim=-1)
    p = torch.softmax(v, -1)
    p[torch.cumsum(p, -1) - p >= TOP_P] = 0
    return i.gather(-1, torch.multinomial(p, 1))[:, 0]


@torch.no_grad()
def answer(model, x, tries, stop):
    """`tries` answers to each prompt in x, as lists of token ids. A finished answer leaves the batch, so nobody waits for it."""
    place = (x["attention_mask"].cumsum(1) - 1).clamp(min=0)  # padding on the left must not shift a question's positions
    y = model(**x, position_ids=place, use_cache=True, logits_to_keep=1)
    cache, mask = y.past_key_values, x["attention_mask"].repeat_interleave(tries, 0)
    cache.batch_repeat_interleave(tries)
    token = pick(y.logits[:, -1].repeat_interleave(tries, 0))
    got, live, done = [[] for _ in range(len(token))], torch.arange(len(token)), {}
    for _ in range(LIMIT):
        for r, k in zip(live.tolist(), token.tolist()):
            if k == stop:
                done[r] = True
            elif r not in done:
                got[r].append(k)
        keep = torch.tensor([r not in done for r in live.tolist()])
        if not keep.any():
            break
        if keep.sum() <= 0.85 * len(keep):
            rows = keep.nonzero()[:, 0]
            cache.batch_select_indices(rows)
            live, token, mask = live[rows], token[rows], mask[rows]
        mask = torch.cat([mask, mask.new_ones(len(mask), 1)], 1)
        y = model(input_ids=token[:, None], attention_mask=mask, position_ids=mask.sum(1, keepdim=True) - 1,
                  past_key_values=cache, use_cache=True)
        token = pick(y.logits[:, -1])
    return got, done


if __name__ == "__main__":
    path, first, last, tries, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    data = problems(path)
    have = {json.loads(line)["line"] for line in open(out)} if os.path.exists(out) else set()
    todo = [i for i in range(first, last + 1) if i not in have]
    tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, padding_side="left")
    model = AutoModelForCausalLM.from_pretrained(MODEL, revision=REVISION, dtype=torch.bfloat16).eval()
    stop, start, step, made = tok.convert_tokens_to_ids("<|im_end|>"), time.time(), ROWS // tries, 0
    for b in range(0, len(todo), step):
        if time.time() - start > float(os.environ.get("SECONDS_MAX", 540)):
            print("stopped at the time limit; run again to go on")
            break
        lines = todo[b:b + step]
        x = tok([prompt(tok, data[i]["question"]) for i in lines], return_tensors="pt", padding=True, add_special_tokens=False)
        torch.manual_seed(20261226 + lines[0])
        new, done = answer(model, x, tries, stop)
        with open(out, "a") as f:
            for k, i in enumerate(lines):
                got = [{"tokens": len(new[r]), "finished": r in done, "text": tok.decode(new[r])}
                       for r in range(k * tries, (k + 1) * tries)]
                made += sum(g["tokens"] for g in got)
                f.write(json.dumps({"line": i, "key": data[i]["answer"].split("####")[1].strip().replace(",", ""), "tries": got}) + "\n")
        print(f"{b + len(lines)} of {len(todo)} questions, {time.time() - start:.0f} s, {made} tokens", flush=True)
