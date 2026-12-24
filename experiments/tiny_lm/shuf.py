import json, torch
from tokenizers import Tokenizer
from gpt import GPT
import eval_common as EC
tk = Tokenizer.from_file("tok1024.json"); out = {}
for s in (41, 42):
    m = GPT(120, 5, 4, 1024); m.load_state_dict(torch.load(f"runs/t{s}.pt", weights_only=True))
    out[str(s)] = round(EC.bpb(m, EC.units_shuffled(tk))[0], 4)
print(out); json.dump(out, open("shuffled.json", "w"))
