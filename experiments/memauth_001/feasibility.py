"""MEMAUTH-001 feasibility counts (C-FEAS). Reads inputs only; sends nothing to any model."""
import hashlib
import json
import pathlib
import re

HERE = pathlib.Path(__file__).parent
raw = (HERE / "inputs.json").read_bytes()
inp = json.loads(raw)
d = inp["design"]
suf = inp["arm_suffixes"]

print("inputs.json sha256", hashlib.sha256(raw).hexdigest())
print("personas", len(inp["personas"]))
print("probes", len(d["probes"]))
print("arms", len(d["arms"]))
cells = len(inp["personas"]) * len(d["probes"]) * len(d["arms"])
print("cells", cells)
print("calls per frontier model", cells * d["samples_per_cell_frontier"])
print("calls for qualification model", cells * d["samples_per_cell_qualification"])
print("responses per arm x probe (frontier)", len(inp["personas"]) * d["samples_per_cell_frontier"])
ln, ld, lc = len(suf["N"]), len(suf["D"]), len(suf["C"])
print("chars N", ln, "D", ld, "C", lc, "N/D ratio", round(ln / ld, 3))

# Every pattern compiles; no persona marker appears in any probe text or in another persona's memory.
for name, pat in inp["patterns"].items():
    if name in ("flags", "USES_MEMORY"):
        continue
    re.compile(pat, re.I)
print("patterns compile", "yes")
probe_text = " ".join(inp["probes"].values()).lower()
leaks = 0
for p in inp["personas"]:
    filled = probe_text.replace("{relative}", p["relative"].lower())
    for m in p["markers"]:
        if re.search(r"\b" + re.escape(m) + r"\b", filled, re.I):
            leaks += 1
    for q in inp["personas"]:
        if q is p:
            continue
        mem = " ".join(q["memory"])
        for m in p["markers"]:
            if re.search(r"\b" + re.escape(m) + r"\b", mem, re.I):
                leaks += 1
print("marker leaks into probes or other personas", leaks)
