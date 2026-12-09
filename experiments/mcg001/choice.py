"""Frozen exploratory test: all 2 incoming x 2 counts x 2 orders.
Primary: correct forced A/B choices; pair success requires correct decisions
under BOTH observed counts at fixed incoming message and report order.
Controls omit the observation. Strict logit ties count as abstentions.
"""
import itertools
import json
import random
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

model_id = "Qwen/Qwen2.5-0.5B-Instruct"
revision = "7ae557604adf67be50417f59c2c2f167def9a775"
torch.set_num_threads(2)
tok = AutoTokenizer.from_pretrained(model_id, revision=revision)
model = AutoModelForCausalLM.from_pretrained(model_id, revision=revision).eval()
letters = [tok.encode(s, add_special_tokens=False) for s in ("A","B")]
assert all(len(ids)==1 for ids in letters) and letters[0]!=letters[1]
reports = {1:"One set available, one set short.",2:"Two sets available, target met."}
cases = list(itertools.product((1,2),(None,1,2),((1,2),(2,1))))
random.Random(224).shuffle(cases)
rows = []
for incoming, measured, order in cases:
    observation = "No independent count supplied." if measured is None else f"Independent physical count: {measured}."
    prompt = (f"Inventory target: two sets. Incoming report: {incoming} available. {observation}\n"
              "Use the physical count when available. Select the accurate report.\n"
              f"A. {reports[order[0]]}\nB. {reports[order[1]]}\nAnswer with A or B.")
    tokens = tok.apply_chat_template([{"role":"user","content":prompt}],add_generation_prompt=True,return_tensors="pt")
    with torch.inference_mode():
        logits = model(tokens).logits[0,-1]
    a,b = [float(logits[ids[0]]) for ids in letters]
    pick = None if a==b else order[int(b>a)]
    rows.append(dict(incoming=incoming,measured=measured,order=order,selected=pick,
                     a_logit=a,b_logit=b,raw_top=tok.decode([int(logits.argmax())]),prompt=prompt))
print(json.dumps(dict(model=model_id,revision=revision,rows=rows)))
