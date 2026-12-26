#!/usr/bin/env python3
"""Does answer() in generate.py say what the transformers library says? Greedy, so that both must agree token for token.

  python check_loop.py TRAIN.jsonl      exit 0 if at least 95% of the answers are identical, else 1
Rows leave the batch in answer() and not in the library, which can change a rounding now and then; hence not 100%.
"""
import sys

import torch
import generate as G
from transformers import AutoModelForCausalLM, AutoTokenizer

tok = AutoTokenizer.from_pretrained(G.MODEL, revision=G.REVISION, padding_side="left")
model = AutoModelForCausalLM.from_pretrained(G.MODEL, revision=G.REVISION, dtype=torch.bfloat16).eval()
stop, data = tok.convert_tokens_to_ids("<|im_end|>"), G.problems(sys.argv[1])
G.TOP_K, same, n = 1, 0, 0
for first in (3100, 3116, 3132):
    qs = data[first:first + 16]
    x = tok([G.prompt(tok, q["question"]) for q in qs], return_tensors="pt", padding=True, add_special_tokens=False)
    mine, _ = G.answer(model, x, 1, stop)
    y = model.generate(**x, max_new_tokens=G.LIMIT, do_sample=False, repetition_penalty=1.0, temperature=None, top_p=None, top_k=None)
    for a, b in zip(mine, y[:, x.input_ids.shape[1]:].tolist()):
        b = b[:b.index(stop)] if stop in b else b
        same += a == b
        n += 1
print(f"identical greedy answers: {same} of {n}")
sys.exit(0 if same >= 0.95 * n else 1)
