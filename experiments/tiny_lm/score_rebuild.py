"""Score the TLM-004 rebuild against REGISTRATION_TLM004_REBUILD.md. Fail-closed: any missing input -> exit 1.
Added 2026-12-28 after ChatGPT's audit (tlm004-rebuild/chatgpt/001 on #273), which got PUBLISH from two empty .pt files:
the records must belong to their seeds and the weight files must be the ones listed in SHA256SUMS_weights.txt, or there is
NO VERDICT (exit 1). Q2 is a different question (equal to TLM-006's files?) and is scored as registered."""
import json, hashlib, os, sys, re
q0 = float(re.search(r"([\d.]+)\s*$", open("q0_untrained.txt").read()).group(1))
R = {s: json.load(open(f"runs/t{s}.json")) for s in (41, 42)}
G = {s: json.load(open(f"runs/t{s}.gen.json")) for s in (41, 42)}
SH = json.load(open("shuffled.json"))
h = {s: hashlib.sha256(open(f"runs/t{s}.pt", "rb").read()).hexdigest() for s in (41, 42)}
want = {41: "b388fcb2d738106dddbe74e28b3d440330eeebfa2d1d45178bea2ad163fd8a36", 42: "e4f7422887c2ffa4a2c967f73854a0b4021c0c156a35c5426701c8dc143af6af"}
listed = dict(reversed(l.split()) for l in open("SHA256SUMS_weights.txt") if l.strip())
faults = [f"runs/t{s}.json is the record of seed {R[s]['seed']}" for s in (41, 42) if R[s]["seed"] != s]
faults += [f"runs/t{s}.pt is not the file in SHA256SUMS_weights.txt" for s in (41, 42) if listed.get(f"runs/t{s}.pt") != h[s]]
faults += [f"runs/t{s}.samples.txt is missing or empty" for s in (41, 42) if not (os.path.isfile(f"runs/t{s}.samples.txt") and os.path.getsize(f"runs/t{s}.samples.txt"))]
if faults: sys.exit("NO VERDICT: " + "; ".join(faults))
b = {s: R[s]["valid_bpb_common"] for s in (41, 42)}
V = {"q0": q0, "q2_41": "equal" if h[41] == want[41] else h[41][:8], "q2_42": "equal" if h[42] == want[42] else h[42][:8],
     "Q0": "HELD" if q0 >= 2.5 else "REFUTED",
     "Q1": "HELD" if 0.8482 <= b[41] <= 0.8492 and 0.8565 <= b[42] <= 0.8585 else "REFUTED",
     "Q2": "HELD" if all(h[s] == want[s] for s in (41, 42)) else "REFUTED",
     "Q3": "HELD" if all(G[s]["known_word_rate"] >= 0.90 and G[s]["copied_span_rate"] <= 0.20 and SH[str(s)] >= 4.0 for s in (41, 42)) else "REFUTED",
     "sha256": h}
json.dump(V, open("verdicts.json", "w"), indent=1)
for k in ("Q0", "Q1", "Q2", "Q3"): print(k, V[k])
print("bpb", b, "| weights", {s: h[s][:12] for s in h})
print("PUBLISH" if V["Q1"] == "HELD" and V["Q3"] == "HELD" else "DO NOT PUBLISH")
sys.exit(0 if V["Q1"] == "HELD" and V["Q3"] == "HELD" else 1)
