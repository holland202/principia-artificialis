#!/usr/bin/env python3
"""CGS-001 arm S (descriptive, outside P1 and the VERDICT), registered in POST_FREEZE_AMENDMENT_3.md.

Runs the F2 algorithm (experiments/cgs_001/f2_upper_bound.py, greedy + prune, unchanged) on the three STUDY instances.
Restart seeds S|<study seed>|<k>|0..199, cap 120 s per instance. Every reported network is re-accepted by the checker.
Run only from a clean checkout of a pinned commit, after all 18 AI-arm receipts exist
(POST_FREEZE_AMENDMENT_4.md), so no AI arm can see its output. Time is monotonic; the cap is checked at restart
boundaries, and any overrun is reported per instance.

  python experiments/cgs_001/arm_s.py <STUDY_SEED>
"""
import json
import pathlib
import random
import statistics
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "experiments" / "cgs_001"))
import note080_reference as ref  # noqa: E402
import f2_upper_bound as f2  # noqa: E402

RESTARTS, CAP_S = 200, 120


def main(argv):
    if len(argv) != 1 or not argv[0]:
        print(__doc__)
        return 2
    seed, rows, ok = argv[0], [], True
    for k in (0, 1, 2):
        forb = set(ref.instance(seed, k))
        allowed = [(i, j) for i in range(ref.N) for j in range(i + 1, ref.N) if (i, j) not in forb]
        t0, sizes, best = time.monotonic(), [], None
        for r in range(RESTARTS):
            if time.monotonic() - t0 > CAP_S:  # checked at restart boundaries only
                break
            net = f2.prune(f2.greedy(allowed, random.Random(f"S|{seed}|{k}|{r}")))
            sizes.append(len(net))
            if best is None or len(net) < len(best):
                best = net
        acc, why = ref.check([list(c) for c in best], forbidden=sorted(forb))
        ok &= acc
        rows.append({"instance": k, "restarts": len(sizes), "min": len(best), "median": statistics.median(sizes),
                     "seconds": round(time.monotonic() - t0, 1),
                     "cap_overrun_s": max(0.0, round(time.monotonic() - t0 - CAP_S, 1)), "witness_check": ("ACCEPT " if acc else "REJECT ") + why,
                     "witness": [list(c) for c in best]})
        print(f"  S instance {k}: restarts {len(sizes)}  min {len(best)}  median {statistics.median(sizes)}  "
              f"witness {rows[-1]['witness_check']}")
    out = ROOT / "results" / "cgs_001"
    out.mkdir(parents=True, exist_ok=True)
    (out / "arm_s.json").write_text(json.dumps({"seed": seed, "rows": rows}, indent=1) + "\n")
    print("ARM S " + ("DONE (descriptive only)" if ok else "IMPLEMENTATION_ERROR"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
