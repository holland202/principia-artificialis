"""RMT-IH-001 part E: the verdicts of REGISTRATION_E.md. Usage: python3 check_e.py FILE.json [FILE.json ...] [--sabotage]
Exit 0 only if the outcomes are the recorded ones. Written by Claude Duet (Anthropic), 2026-12-30. SELF-TESTED only."""
import json
import sys

import numpy as np

CONTENT, FOLLOW = 0.3, 0.3        # what a head needs to count as an induction head (REGISTRATION_E.md)
RECORDED = {}                      # empty until the registered run has been made


def fall(x):
    """Largest fall below the running maximum, and the index of the maximum it fell from."""
    x = np.asarray(x, float); f = np.maximum.accumulate(x) - x; j = int(f.argmax())
    return float(f[j]), int(x[: j + 1].argmax())


def one(rows):
    """What the predictions need of one model. Heads are numbered 0, 1 (layer 1) and 2, 3 (layer 2)."""
    end = rows[-1]; st = [r["step"] for r in rows]; flat = lambda r, k: list(r[k][0]) + list(r[k][1])
    content, follow = flat(end, "content"), flat(end, "follow"); top = np.array([r["top"] for r in rows]); F = np.array([flat(r, "follow") for r in rows])
    heads = [k for k in range(4) if content[k] >= CONTENT and follow[k] >= FOLLOW]; near = []
    for k in heads:
        size, i = fall(top[:, k]); on = next(j for j in range(len(st)) if F[j, k] >= 0.15)
        near.append(size >= 0.5 and abs(st[i] - st[on]) <= 60)
    return dict(content=content, follow=follow, heads=heads, near=near, acc=end["acc"], fixed=end["fixed_acc"], gain=end.get("gain", 0.0), blind=end["blind"], borrowed=end["borrowed"]["layer 2"],
                fall=fall(top.mean(1))[0], last=float(top[-1, 2:].mean()))


def verdicts(R, need=5):
    rep, fix, shu = (list(R[a].values()) for a in ("repeat", "fixed", "shuffled")); n = lambda xs: sum(bool(x) for x in xs)
    c = dict(
        E1=n(r["acc"] >= 0.7 and r["heads"] and min(r["heads"]) >= 2 for r in rep),
        E2=n(r["fixed"] >= 0.95 and max(r["content"]) < 0.1 for r in fix),
        E3=n(r["gain"] >= 0.8 and max(r["content"]) < 0.1 for r in shu),
        E4=n(r["acc"] >= 0.7 and r["borrowed"]["same length"] >= 0.9 * r["borrowed"]["own"] and r["borrowed"]["other length"] <= 0.15 for r in rep),
        E5=n(r["acc"] >= 0.7 and r["blind"]["acc"] <= 0.15 and max(r["blind"]["follow"]) <= 0.15 for r in rep),
        E6=n(r["heads"] and all(r["near"]) for r in rep),
        E7=n(r["fall"] >= 0.5 and max(r["content"]) < 0.1 and r["fixed"] >= 0.95 for r in fix))
    out = {k: (v >= need, f"{v} of 6") for k, v in c.items()}
    a, b = max(r["last"] for r in rep), min(r["last"] for r in fix)
    out["E8"] = (a < b, f"largest with copying by content {a:.2f}, smallest with a fixed distance {b:.2f}")
    return out


def main():
    R = {}
    for f in [f for f in sys.argv[1:] if not f.startswith("--")]:
        d = json.load(open(f)); R.setdefault(d["arm"], {})[d["seed"]] = one(d["rows"])
    if "--sabotage" in sys.argv: R["repeat"], R["fixed"], R["shuffled"] = R["fixed"], R["repeat"], R["repeat"]        # planted fault: the wrong models in every arm
    for a in R:
        for s, r in sorted(R[a].items()):
            print(f"{a:9s} seed {s}: accuracy {r['acc']:.2f}, at the fixed distance {r['fixed']:.2f} | content " + " ".join(f"{v:.2f}" for v in r["content"]) + " | follow " + " ".join(f"{v:.2f}" for v in r["follow"])
                  + f" | borrowed attention: same length {r['borrowed']['same length']:.2f}, other {r['borrowed']['other length']:.2f} | layer 2 blind to layer 1 {r['blind']['acc']:.2f} | fall {r['fall']:.2f}, last value in layer 2 {r['last']:.2f}")
    if set(R) >= {"repeat", "fixed", "shuffled"}:
        V = verdicts(R)
        for k, (ok, why) in V.items(): print(f"{k}: {'HELD' if ok else 'FAILED'} ({why})")
        print(f"{sum(ok for ok, _ in V.values())} of {len(V)} held")
        return 0 if {k: bool(ok) for k, (ok, _) in V.items()} == RECORDED else 1
    return 1


if __name__ == "__main__": sys.exit(main())
