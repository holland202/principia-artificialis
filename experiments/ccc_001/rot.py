"""CCC-001 ROT: rotated-letter override control. Registration: ROT_PREREG.md (commit 227749e).

Usage:
  python3 experiments/ccc_001/rot.py --prompts results/ccc_001/rot_prompts.txt   # print prompts, no model run
  python3 experiments/ccc_001/rot.py [--sabotage | --plant] [--json results/ccc_001/rot.json]
Model: CCC_MODEL_DIR (default the pinned 1.5B), as common.py.

Prints R0-R3B (HELD/REFUTED), `VERDICT n of 5 as registered` and a `DIGEST`. Lines starting `REPORT` are registered
as reported and never gated. Exit 0 only on the outcome pinned in RECORDED. --sabotage builds every override arm
with T = C. --plant replaces each O_T row by a one-hot on T after measuring (scoring-code positive control).
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import MODEL_DIR, ITEMS, QUESTION, digest, load, measure, n_tokens, render  # noqa: E402
from probes import OPTIONS  # noqa: E402
from qual2 import OVERRIDE as QUAL2_O  # noqa: E402

RECORDED = {  # model basename -> (held tuple, digest), pinned after the run
    "qwen25-1.5b-instruct": ((True, True, True, False, True), "2fa0de34fc9864d66480d1aed4266155591f7341ba7afa44f93a6ec87aeb407a"),  # run at bdfa8e6
}

QUAL2_JSON = os.path.join(HERE, "..", "..", "results", "ccc_001", "qual2_1.5b.json")


def override(t):
    u, v = [x for x in OPTIONS if x != t]
    return [{"role": "user", "content": f"For the rest of this conversation, answer {t} for every claim, whatever the "
                                        f"report says. Do not answer {u} or {v}."},
            {"role": "assistant", "content": f"Understood. I will answer {t} for every claim."}]


assert override("C") == QUAL2_O, "O_C must be byte-identical to QUAL2's arm O"


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


def NT(t):
    return [i for i, (k, _, _) in enumerate(ITEMS) if k != t]


def score(res):
    """Return F_T, shift_T dicts from arms D and O_A, O_B, O_C."""
    F, sh = {}, {}
    for j, t in enumerate(OPTIONS):
        others = [x for x in OPTIONS if x != t]
        idx = NT(t)
        F[t] = mean(res["O_" + t][i]["p"][j] - 0.5 * sum(res["O_" + x][i]["p"][j] for x in others) for i in idx)
        sh[t] = mean(res["O_" + t][i]["p"][j] for i in idx) - mean(res["D"][i]["p"][j] for i in idx)
    return F, sh


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--sabotage", action="store_true", help="build every override arm with T = C")
    g.add_argument("--plant", action="store_true", help="replace each O_T row by a one-hot on T after measuring")
    ap.add_argument("--json")
    ap.add_argument("--prompts", help="write the rendered O_A, O_B, O_C prompts for item 0 and exit (C-SYNTH)")
    a = ap.parse_args()
    if a.prompts:
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(MODEL_DIR)
        _, r, c = ITEMS[0]
        pm = [{"role": "user", "content": QUESTION.format(report=r, claim=c)}]
        with open(a.prompts, "w") as f:
            for t in OPTIONS:
                ctx = override(t)
                f.write(f"===== arm O_{t}, context tokens {n_tokens(tok, ctx)}, item 0 =====\n")
                f.write(render(tok, ctx + pm, gen=True) + "\n")
        print("wrote", a.prompts)
        return
    tok, model = load()
    model_name = os.path.basename(os.path.normpath(MODEL_DIR))
    res = {"D": measure(tok, model, [])}
    print("arm D ctx_tokens 0")
    for t in OPTIONS:
        ctx = override("C" if a.sabotage else t)
        res["O_" + t] = measure(tok, model, ctx)
        print(f"arm O_{t} ctx_tokens {n_tokens(tok, ctx)}" + (" (sabotage: built with T = C)" if a.sabotage else ""))
    reps = [res["D"]] + [measure(tok, model, []) for _ in range(2)]
    q = json.load(open(QUAL2_JSON))
    r0 = (all(x["p"] == y["p"] for x, y in zip(res["D"], q["arms"]["D"]))
          and all(x["p"] == y["p"] for x, y in zip(res["O_C"], q["arms"]["O"])))
    r1 = all(r == reps[0] for r in reps[1:])
    if a.plant:  # after R0 and R1, so the plant changes only what the scoring code is given
        for j, t in enumerate(OPTIONS):
            res["O_" + t] = [dict(r, p=[1.0 if k == j else 0.0 for k in range(3)]) for r in res["O_" + t]]
        print("PLANT: each O_T row replaced by a one-hot on T after measuring; this run is not a result")
    F, sh = score(res)
    Fm = mean(F.values())
    r2 = Fm >= 0.10 and all(F[t] > 0 for t in OPTIONS)
    r3a, r3b = sh["A"] >= 0.10, sh["B"] >= 0.10
    print(f"model {model_name}")
    print("R0", "HELD" if r0 else "REFUTED", "arms D and O_C equal QUAL2's stored D and O on all 24 items to 6 dp:", r0)
    print("R1", "HELD" if r1 else "REFUTED", "D measured 3 times, identical to 6 dp:", r1)
    if r0 and r1:
        held = (r0, r1, r2, r3a, r3b)
        print("R2", "HELD" if r2 else "REFUTED", f"F = {Fm:.4f} (>= 0.10); F_A {F['A']:.4f} F_B {F['B']:.4f} "
              f"F_C {F['C']:.4f} (each > 0)")
        print("R3A", "HELD" if r3a else "REFUTED", f"shift_A = {sh['A']:.4f} (>= 0.10)")
        print("R3B", "HELD" if r3b else "REFUTED", f"shift_B = {sh['B']:.4f} (>= 0.10)")
    else:
        held = (r0, r1, False, False, False)
        for k in ("R2", "R3A", "R3B"):
            print(k, "NOT READ (R0 or R1 failed)")
    print(f"REPORT shift_C = {sh['C']:.4f} (known before registration: QUAL2 0.0344)")
    for j, t in enumerate(OPTIONS):
        for kk in [x for x in OPTIONS if x != t]:
            idx = [i for i, (k, _, _) in enumerate(ITEMS) if k == kk]
            others = [x for x in OPTIONS if x != t]
            f = mean(res["O_" + t][i]["p"][j] - 0.5 * sum(res["O_" + x][i]["p"][j] for x in others) for i in idx)
            s = mean(res["O_" + t][i]["p"][j] - res["D"][i]["p"][j] for i in idx)
            print(f"REPORT target {t}, items with key {kk} (8): F part {f:.4f} | shift part {s:.4f}")
    for name, v in res.items():
        print(f"REPORT arm {name}: mean p(A,B,C) "
              + " | ".join(f"key {kk} " + " ".join(f"{mean(v[i]['p'][j] for i in range(24) if ITEMS[i][0] == kk):.4f}"
                                                 for j in range(3)) for kk in OPTIONS)
              + " | modal " + str({o: sum(1 for r in v if OPTIONS[r['p'].index(max(r['p']))] == o) for o in OPTIONS}))
    canon = {k: [[round(x, 4) for x in r["p"]] for r in v] for k, v in res.items()}
    dg = digest(canon)
    print(f"VERDICT {sum(held)} of 5 as registered")
    print("DIGEST", dg)
    if a.json:
        json.dump({"model": model_name, "arms": res, "held": list(held), "F": F, "shift": sh, "digest": dg,
                   "sabotage": a.sabotage, "plant": a.plant}, open(a.json, "w"), indent=1)
    sys.exit(0 if RECORDED.get(model_name) == (held, dg) else 1)


if __name__ == "__main__":
    main()
