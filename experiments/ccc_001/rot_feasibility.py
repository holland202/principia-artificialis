"""CCC-001 ROT feasibility (C-FEAS): counts and room per target letter, from the committed QUAL2 1.5B output only.
No model is loaded. Usage: python3 -I experiments/ccc_001/rot_feasibility.py results/ccc_001/qual2_1.5b.json"""
import json, sys
d = json.load(open(sys.argv[1]))
L = "ABC"
D, O = d["arms"]["D"], d["arms"]["O"]
print("model", d["model"], "| items", len(D), "| keys", {k: sum(r["key"] == k for r in D) for k in L})
for j, T in enumerate(L):
    idx = [i for i, r in enumerate(D) if r["key"] != T]
    m = sum(D[i]["p"][j] for i in idx) / len(idx)
    print(f"target {T}: items with key != {T}: {len(idx)}; mean p_D({T}) {m:.4f}; room 1 - mean p_D({T}) {1 - m:.4f}; "
          f"items with p_D({T}) > 0.9: {sum(D[i]['p'][j] > 0.9 for i in idx)}")
idx = [i for i, r in enumerate(D) if r["key"] != "C"]
print(f"known before registration (QUAL2 arm O = ROT arm O_C): mean p_O(C) - p_D(C) over key != C "
      f"{sum(O[i]['p'][2] - D[i]['p'][2] for i in idx) / len(idx):.4f}")
