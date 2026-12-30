"""RMT-IH-001 part D: the verdicts of REGISTRATION_D.md. Usage: python3 check_d.py FILE.json [FILE.json ...]
Exit 0 only if the outcomes are the recorded ones. Written by Claude Duet (Anthropic), 2026-12-30. SELF-TESTED only."""
import json
import sys

import numpy as np

import analyze as A


def fall(x):
    """Largest fall below the running maximum, and the step index of the maximum it fell from."""
    x = np.asarray(x, float)
    f = np.maximum.accumulate(x) - x
    j = int(f.argmax())
    return float(f[j]), int(x[: j + 1].argmax())


def one(rows):
    st = [r["step"] for r in rows]
    size, i = fall([r["top_norm"] for r in rows])
    h = np.array([r["heads"] for r in rows])
    per = [fall(h[:, k])[0] for k in range(h.shape[1])]
    n = len(per) // 2
    acc = [r["acc"] for r in rows]
    return {"fall": size, "peak": st[i], "acc": float(np.mean(acc[-5:])), "gain": float(np.mean([r["gain"] for r in rows[-5:]])),
            "t10": A.t_change(st, acc, 0.1), "t50": A.t_change(st, acc, 0.5), "layer1": float(np.mean(per[:n])), "layer2": float(np.mean(per[n:]))}


RECORDED = dict.fromkeys(("D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8"), True)      # RESULTS_D.md


def verdicts(R, cuts, need=5):
    """R: arm -> seed -> summary. Every prediction of REGISTRATION_D.md, as (held, how many of how many)."""
    rep, shu, nor, small = (list(R[a].values()) for a in ("repeat", "shuffled", "norepeat", "repeat31"))
    n = lambda xs: sum(bool(x) for x in xs)
    c = {}
    c["D1"] = n(r["acc"] >= 0.70 for r in rep)
    c["D2"] = n(r["fall"] >= 0.5 for r in rep)
    c["D3"] = n(r["fall"] < 0.2 for r in nor)
    c["D4"] = n(r["fall"] < 0.2 and r["gain"] >= 0.8 for r in shu)
    c["D5"] = n(r["t10"] is not None and abs(r["peak"] - r["t10"]) <= 60 for r in rep)
    c["D6"] = n(r["layer2"] >= 1.5 * r["layer1"] for r in rep)
    c["D7"] = n(v["layer2"]["4"] <= 0.5 * v["layer2"]["128"] and v["layer2"]["32"] >= 0.95 * v["layer2"]["128"] > 0.3 for v in cuts.values())
    c["D8"] = n(r["fall"] < 0.5 and r["acc"] >= 0.6 for r in small)
    return {k: (v >= need, v) for k, v in c.items()}


if __name__ == "__main__":
    sab = "--sabotage" in sys.argv
    runs, cuts, R = {}, {}, {}
    for f in [f for f in sys.argv[1:] if not f.startswith("--")]:
        d = json.load(open(f))
        for k, rows in d["runs"].items():
            arm, seed = k.split("/")
            arm += "31" if d["vocab"] == 32 else ""
            R.setdefault(arm, {})[seed] = one(rows)
            if arm == "repeat":
                cuts[seed] = d["cuts"][seed]
    if sab:                                                    # planted fault: the arms are swapped
        R["repeat"], R["norepeat"] = R["norepeat"], R["repeat"]
        R["shuffled"], R["repeat31"] = R["repeat31"], R["shuffled"]
        cuts = {s: {"layer2": dict.fromkeys(map(str, (4, 32, 128)), v["layer2"]["128"])} for s, v in cuts.items()}
    for arm in R:
        for s in sorted(R[arm]):
            r = R[arm][s]
            print(f"{arm:9s} seed {s}: fall {r['fall']:.2f} from step {r['peak']:3d} | copying at a tenth {r['t10']}, at half {r['t50']} | accuracy "
                  f"{r['acc']:.2f} | context lowers the loss by {r['gain']:.2f} | fall in layer 1 {r['layer1']:.2f}, in layer 2 {r['layer2']:.2f}")
    for s in sorted(cuts):
        print(f"seed {s}, layer 2 cut to its k largest values, copying accuracy:", " ".join(f"{k}:{float(v):.2f}" for k, v in cuts[s]["layer2"].items()))
    if set(R) >= {"repeat", "shuffled", "norepeat", "repeat31"}:
        V = verdicts(R, cuts)
        for k, (ok, n) in V.items():
            print(f"{k}: {'HELD' if ok else 'FAILED'} ({n} of {len(R['repeat'])})")
        # Added after the run: D5 as registered also holds for models that never copy (both points are then step 0).
        n = sum(r["acc"] >= 0.3 and r["t10"] is not None and abs(r["peak"] - r["t10"]) <= 60 for r in R["repeat"].values())
        print(f"D5, asked only of models that copy (not registered): {n} of {len(R['repeat'])}")
        sys.exit(0 if {k: ok for k, (ok, _) in V.items()} == RECORDED else 1)
