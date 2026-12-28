#!/bin/bash
# The registered checks of REGISTRATION_TLM004_REBUILD2.md, after both training runs have ended.
# Run from the work folder that holds data/, tok1024.json, the six scripts and runs/:  bash REPO/experiments/tiny_lm/rebuild2_checks.sh REPO
# Written by Claude (Anthropic, Opus 5.5), 2026-12-28. Self-tested only on its syntax: the training it checks had not finished.
set -u; REPO=$(cd "$1" && pwd); OLD=$REPO/results/tiny_lm/004_rebuild
[ -e shuf.py ] || cp "$REPO/experiments/tiny_lm/shuf.py" .
echo "== environment"; python3 -c "import sys,numpy,torch,tokenizers;print(sys.version.split()[0],numpy.__version__,torch.__version__,tokenizers.__version__)"; lscpu | grep "Model name"
echo "== R1, R2: weight SHA-256 against the 2026-12-24 manifest"; sha256sum runs/t41.pt runs/t42.pt
for s in 41 42; do w=$(grep "runs/t$s.pt" "$OLD/SHA256SUMS_weights.txt" | cut -c1-64); g=$(sha256sum runs/t$s.pt | cut -c1-64); [ "$w" = "$g" ] && echo "seed $s HELD" || echo "seed $s REFUTED ($g, manifest $w)"; done
echo "== R3: records, every field but train_seconds"
python3 -I - "$OLD" <<'P'
import json, sys
for s in (41, 42):
    a = json.load(open(f"{sys.argv[1]}/runs/t{s}.json")); b = json.load(open(f"runs/t{s}.json"))
    d = sorted(k for k in set(a) | set(b) if k != "train_seconds" and a.get(k) != b.get(k))
    print(f"seed {s}:", "R3 HELD" if not d else f"R3 REFUTED, differs in {d}", "| train_seconds", a["train_seconds"], b["train_seconds"])
P
for s in 41 42; do diff <(cut -d' ' -f1-4 "$OLD/runs/t$s.log") <(cut -d' ' -f1-4 runs/t$s.log) > /dev/null && echo "log $s: same except seconds" || echo "log $s: DIFFERS"; done
echo "== R4: generation"
for s in 41 42; do python3 gencheck_tok.py runs/t$s 120 5 4 > runs/t$s.gencheck.txt; for f in gen.json samples.txt gencheck.txt; do cmp -s "$OLD/runs/t$s.$f" runs/t$s.$f && echo "seed $s $f identical" || echo "seed $s $f DIFFERS"; done; done
echo "== shuffled text (not registered)"; python3 shuf.py; cmp -s shuffled.json "$OLD/shuffled.json" && echo "shuffled.json identical" || echo "shuffled.json differs"
echo "== control: one weight moved by the smallest step must change the hash"
python3 -I - <<'P'
import hashlib, os, tempfile, torch
sd = torch.load("runs/t41.pt", weights_only=True); k = sorted(sd)[0]; x = sd[k].view(-1)
x[0] = torch.nextafter(x[0], torch.tensor(float("inf")))
d = tempfile.mkdtemp(); torch.save(sd, os.path.join(d, "t41.pt"))
print("nudged", k, hashlib.sha256(open(os.path.join(d, "t41.pt"), "rb").read()).hexdigest()[:16], "| unchanged", hashlib.sha256(open("runs/t41.pt", "rb").read()).hexdigest()[:16])
P
echo "== the scorer of #273, on real files"
rm -rf score && cp -r "$OLD" score && cp runs/t41.pt runs/t42.pt score/runs/ && (cd score && python3 -I "$REPO/experiments/tiny_lm/score_rebuild.py"; echo "scorer exit $?")
