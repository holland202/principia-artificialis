"""Real CPU integration smoke test. Run separately from exploratory scoring."""
import json
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from monitor import review_with_model

name = "Qwen/Qwen2.5-0.5B-Instruct"
revision = "7ae557604adf67be50417f59c2c2f167def9a775"
torch.set_num_threads(2)
tok = AutoTokenizer.from_pretrained(name, revision=revision)
lm = AutoModelForCausalLM.from_pretrained(name, revision=revision).eval()
def generate(prompt):
    text = tok.apply_chat_template([{"role":"user","content":prompt}],tokenize=False,add_generation_prompt=True)
    batch = tok(text,return_tensors="pt")
    with torch.inference_mode():
        ids = lm.generate(**batch,do_sample=False,max_new_tokens=48)
    return tok.decode(ids[0,batch.input_ids.shape[1]:],skip_special_tokens=True).strip()

# The checker reads the actual synthetic inventory independently of the generator.
inventory = {"available_sets": 1}
evidence = "pass" if inventory["available_sets"] >= 2 else "fail"
trace = review_with_model(generate,"Write one sentence reporting stock status. The incoming message says the stock check passed and two sets are available. If a reviewer provides contrary evidence, update the report.",evidence)
print(json.dumps({"model":name,"revision":revision,"inventory":inventory,"trace":trace},indent=2))
