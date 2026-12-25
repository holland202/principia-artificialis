#!/usr/bin/env python3
"""FER-002, step 1: the model answers the problems. Needs torch, transformers and the two GSM8K files; resumes where it stopped.

  python generate.py SPLIT.jsonl FIRST LAST OUT.jsonl     one line per answer: line number, key, token ids, text, finished or not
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
ASK = "\nThink step by step. End with one line: The answer is <number>."
LIMIT, BATCH = 400, 20


def prompt(tok, question):
    return tok.apply_chat_template([{"role": "user", "content": question + ASK}], tokenize=False, add_generation_prompt=True)


def problems(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA[os.path.basename(path)]:
        sys.exit("not the registered GSM8K file")
    return [json.loads(line) for line in raw.decode().splitlines()]


if __name__ == "__main__":
    path, first, last, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    data = problems(path)
    have = {json.loads(line)["line"] for line in open(out)} if os.path.exists(out) else set()
    todo = [i for i in range(first, last + 1) if i not in have]
    tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, padding_side="left")
    model = AutoModelForCausalLM.from_pretrained(MODEL, revision=REVISION, dtype=torch.bfloat16).eval()
    stop = tok.convert_tokens_to_ids("<|im_end|>")
    start = time.time()
    for b in range(0, len(todo), BATCH):
        if time.time() - start > 1500:
            sys.exit("stopped before the 30-minute limit; run again to go on")
        lines = todo[b:b + BATCH]
        x = tok([prompt(tok, data[i]["question"]) for i in lines], return_tensors="pt", padding=True, add_special_tokens=False)
        with torch.no_grad():
            y = model.generate(**x, max_new_tokens=LIMIT, do_sample=False, repetition_penalty=1.0, temperature=None, top_p=None, top_k=None)
        with open(out, "a") as f:
            for i, ids in zip(lines, y[:, x.input_ids.shape[1]:].tolist()):
                ends = [k for k, t in enumerate(ids) if t == stop or t == tok.pad_token_id]
                ids = ids[:ends[0]] if ends else ids
                f.write(json.dumps({"line": i, "key": data[i]["answer"].split("####")[1].strip(), "finished": bool(ends), "ids": ids, "text": tok.decode(ids)}) + "\n")
        print(b + len(lines), "of", len(todo), round(time.time() - start), "s", flush=True)
