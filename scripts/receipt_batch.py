#!/usr/bin/env python3
"""receipt_batch.py — run the Receipt engine over many functions and compare test-suite arms.

Built for FINALE-001 (note081's door P9): do test suites written by AI catch fewer of
the engine's broken copies than human-written suites for the same functions? It was
written BEFORE anyone selected the sample or generated an AI arm, so it cannot have been
tuned to them.

Input: JSON Lines, one function per line:
    {"id": "...", "code": "<python source>", "arms": {"human": "<tests>", "ai": "<tests>"}}
  A HumanEval-style arm can instead be {"humaneval_check": "<source defining check(candidate)>",
  "entry_point": "<name>"}; it is wrapped as a single test_ function that calls check().

  python scripts/receipt_batch.py ITEMS.jsonl --arms human,ai [--expect-ids IDS.txt] [--out RESULT.json] [--sabotage]
  python scripts/receipt_batch.py --selftest

Output: one line per item and arm, then the paired comparison of the two named arms:
  * eligibility: an item counts only if BOTH arms pass on the unmodified code (a suite that
    fails on correct code is reported, never silently dropped);
  * primary: exact McNemar test on paired "CANNOT BE SHOWN TO FAIL" statuses;
  * secondary: exact two-sided sign test on paired kill rates (ties dropped and counted);
  * a DIGEST over every per-item, per-arm outcome.
Exit codes: 0 completed; 2 nothing eligible, a repeated item id, or an id set that differs
from --expect-ids (one id per line: the registered sample); 4 engine error. A comparison is reported, never
turned into an exit code: a finding is not a build failure.

Provenance: Claude (Anthropic, Opus 5.5) at Chad Edward Holland's direction, 2026-12-05 →
human validation: not performed → human responsibility: Chad Edward Holland. Self-tested on
toy items Claude wrote (the --selftest items), which are not the study sample.

Self-test record: the first run scored 6 of 9. Claude's weak toy_max arm was
`assert biggest([1, 5, 2]) is not None`, which Claude expected to catch nothing; it caught
the "return None" mutant (1 of 4), as note081's corpus already showed for such checks.
The toy was changed to a call with no assertion. The runner itself was not changed.

1.1 (2026-12-05), after ChatGPT's audit finale/chatgpt/006 on #217: repeated item ids were
accepted and multiplied the paired n (one row: p = 1; ten copies of it: p = 0.001953). Ids are
now checked for duplicates and against --expect-ids; S9 now asserts exact statuses on both arms.
"""

import hashlib
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import receipt as R  # noqa: E402

RUNNER = "receipt_batch.py 1.1"


def arm_tests(arm):
    if isinstance(arm, str):
        return arm
    if isinstance(arm, dict) and "humaneval_check" in arm:
        ep = arm["entry_point"]
        if not ep.isidentifier():
            raise ValueError("entry_point is not an identifier: %r" % ep)
        return arm["humaneval_check"] + "\n\ndef test_humaneval_check():\n    check(%s)\n" % ep
    raise ValueError("an arm is a test source string or a HumanEval check object")


def binom_two_sided(k, n):
    """Exact two-sided binomial test of k successes in n trials at p = 1/2."""
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(0, min(k, n - k) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def run_items(items, arm_names, sabotage=False):
    rows = []
    for it in items:
        row = {"id": it["id"], "arms": {}}
        for a in arm_names:
            r = R.issue_receipt(it["code"], arm_tests(it["arms"][a]), _sabotage=sabotage)
            row["arms"][a] = {"status": r["status"], "n_tests": r.get("n_tests"),
                              "mutants": r.get("mutants"), "killed": r.get("killed"),
                              "kill_rate": r.get("kill_rate"),
                              "coverage": (r.get("coverage") or {}).get("rate")}
        rows.append(row)
    return rows


def check_ids(ids, expected=None):
    """The paired unit is a distinct problem: refuse repeated ids, and a set that differs from the registered one."""
    seen, dup = set(), []
    for i in ids:
        if i in seen:
            dup.append(i)
        seen.add(i)
    if dup:
        raise ValueError("duplicate item ids (each problem must appear once): %s" % sorted(set(dup))[:10])
    if expected is not None and seen != set(expected):
        raise ValueError("item ids differ from the registered sample: missing %s, unexpected %s"
                         % (sorted(set(expected) - seen)[:10], sorted(seen - set(expected))[:10]))


def compare(rows, a, b):
    check_ids([r["id"] for r in rows])  # 1.1: ChatGPT's audit (finale/chatgpt/006) showed repeated ids inflate n
    ok = ("CAN FAIL", "CANNOT BE SHOWN TO FAIL")
    elig = [r for r in rows if r["arms"][a]["status"] in ok and r["arms"][b]["status"] in ok]
    excluded = {}
    for r in rows:
        if r not in elig:
            key = "%s=%s, %s=%s" % (a, r["arms"][a]["status"], b, r["arms"][b]["status"])
            excluded[key] = excluded.get(key, 0) + 1
    vac = lambda r, x: r["arms"][x]["status"] == "CANNOT BE SHOWN TO FAIL"
    only_a = sum(1 for r in elig if vac(r, a) and not vac(r, b))
    only_b = sum(1 for r in elig if vac(r, b) and not vac(r, a))
    both = sum(1 for r in elig if vac(r, a) and vac(r, b))
    a_hi = sum(1 for r in elig if r["arms"][a]["kill_rate"] > r["arms"][b]["kill_rate"])
    b_hi = sum(1 for r in elig if r["arms"][b]["kill_rate"] > r["arms"][a]["kill_rate"])
    ties = len(elig) - a_hi - b_hi
    mean = lambda x: round(sum(r["arms"][x]["kill_rate"] for r in elig) / len(elig), 4) if elig else None
    return {"arms": [a, b], "eligible": len(elig), "excluded": excluded,
            "vacuous": {a: only_a + both, b: only_b + both, "only_" + a: only_a, "only_" + b: only_b, "both": both},
            "mcnemar_p": round(binom_two_sided(min(only_a, only_b), only_a + only_b), 6),
            "kill_rate_mean": {a: mean(a), b: mean(b)},
            "sign": {a + "_higher": a_hi, b + "_higher": b_hi, "ties": ties,
                     "p": round(binom_two_sided(min(a_hi, b_hi), a_hi + b_hi), 6)}}


def digest(rows):
    return hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()


def report(items, arm_names, sabotage=False):
    rows = run_items(items, arm_names, sabotage)
    for r in rows:
        print("  %-24s " % r["id"][:24] + "  ".join(
            "%s: %-23s %s/%s" % (a, r["arms"][a]["status"], r["arms"][a]["killed"], r["arms"][a]["mutants"])
            for a in arm_names))
    cmp_ = compare(rows, arm_names[0], arm_names[1]) if len(arm_names) >= 2 else None
    if cmp_:
        print("COMPARE " + json.dumps(cmp_, sort_keys=True))
    dg = digest(rows)
    print("DIGEST " + dg)
    return rows, cmp_, dg


# --------------------------------------------------------------------------
# self-test on toy items written by Claude (NOT the study sample)
# --------------------------------------------------------------------------

SELF_ITEMS = [
    {"id": "toy_abs", "code": "def my_abs(x):\n    if x < 0:\n        return -x\n    return x\n",
     "arms": {"strong": "def test_a():\n    assert my_abs(-3) == 3\n    assert my_abs(0) == 0\n    assert my_abs(4) == 4\n",
              "weak": "def test_a():\n    my_abs(-3)\n"}},
    {"id": "toy_max", "code": "def biggest(xs):\n    best = xs[0]\n    for x in xs:\n        if x > best:\n            best = x\n    return best\n",
     "arms": {"strong": "def test_a():\n    assert biggest([1, 5, 2]) == 5\n    assert biggest([7]) == 7\n    assert biggest([-2, -1]) == -1\n",
              "weak": "def test_a():\n    biggest([1, 5, 2])\n"}},
    {"id": "toy_badtest", "code": "def double(x):\n    return 2 * x\n",
     "arms": {"strong": "def test_a():\n    assert double(2) == 4\n",
              "weak": "def test_a():\n    assert double(2) == 5\n"}},
    {"id": "toy_humaneval", "code": "def add(a, b):\n    return a + b\n",
     "arms": {"strong": {"humaneval_check": "def check(candidate):\n    assert candidate(2, 3) == 5\n    assert candidate(-1, 1) == 0\n",
                         "entry_point": "add"},
              "weak": "def test_a():\n    add(1, 2)\n"}},
]


def selftest():
    results = []

    def check(name, cond):
        results.append(cond)
        print("  %s  %s" % ("PASS" if cond else "FAIL", name))

    rows, c, dg = report(SELF_ITEMS, ["strong", "weak"])
    by = {r["id"]: r for r in rows}
    check("S1 strong arm can fail on every toy item", all(r["arms"]["strong"]["status"] == "CAN FAIL" for r in rows))
    check("S2 weak arm cannot be shown to fail on toy_abs, toy_max, toy_humaneval",
          all(by[i]["arms"]["weak"]["status"] == "CANNOT BE SHOWN TO FAIL" for i in ("toy_abs", "toy_max", "toy_humaneval")))
    check("S3 a suite failing on correct code is excluded and reported, not dropped",
          c["eligible"] == 3 and c["excluded"] == {"strong=CAN FAIL, weak=BASELINE FAILS": 1})
    check("S4 paired counts: weak vacuous 3, strong 0, discordant 3", c["vacuous"] == {"strong": 0, "weak": 3, "only_strong": 0, "only_weak": 3, "both": 0})
    check("S5 exact McNemar p for 0 vs 3 discordant is 0.25", c["mcnemar_p"] == 0.25)
    check("S6 HumanEval check() adapter runs and kills", by["toy_humaneval"]["arms"]["strong"]["killed"] >= 1)
    check("S7 binomial test: 0 of 10 gives p = 2/1024", binom_two_sided(0, 10) == 2 / 1024)
    rows2, _, dg2 = report(SELF_ITEMS, ["strong", "weak"])
    check("S8 deterministic: identical digest on a second run", dg == dg2)
    rows_s, c_s, _ = report(SELF_ITEMS, ["strong", "weak"], sabotage=True)
    got = {(r["id"], a): r["arms"][a]["status"] for r in rows_s for a in ("strong", "weak")}
    want = {(i, a): "CANNOT BE SHOWN TO FAIL" for i in ("toy_abs", "toy_max", "toy_badtest", "toy_humaneval")
            for a in ("strong", "weak")}
    want[("toy_badtest", "weak")] = "BASELINE FAILS"  # a suite that fails on correct code still fails
    check("S9 anti-vacuity: with the mutator disabled, every arm that passes its baseline is exactly "
          "CANNOT BE SHOWN TO FAIL and the baseline failure is preserved (both arms)", got == want)
    row = {"id": "toy", "arms": {"h": {"status": "CAN FAIL", "kill_rate": 1.0},
                                  "a": {"status": "CANNOT BE SHOWN TO FAIL", "kill_rate": 0.0}}}
    try:
        compare([dict(row) for _ in range(10)], "h", "a")
        refused = False
    except ValueError:
        refused = True
    check("S10 ten copies of one id are refused before any comparison (finale/chatgpt/006)", refused)
    try:
        check_ids(["a", "b"], expected=["a", "c"])
        refused = False
    except ValueError:
        refused = True
    check("S11 an id set that differs from the registered sample is refused", refused)
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as d:
        fp = os.path.join(d, "items.jsonl")
        with open(fp, "w") as f:
            for _ in range(2):
                f.write(json.dumps(SELF_ITEMS[0]) + "\n")
        rc = subprocess.run([sys.executable, os.path.abspath(__file__), fp, "--arms", "strong,weak"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
    check("S12 the command line exits 2 on a file with a repeated id", rc == 2)
    n = sum(results)
    print("SELFTEST %d of %d" % (n, len(results)))
    return 0 if n == len(results) else 1


def main(argv):
    if "--selftest" in argv:
        return selftest()
    args = [x for x in argv if not x.startswith("--")]
    if len(args) < 1 or "--arms" not in argv:
        print(__doc__, file=sys.stderr)
        return 2
    arm_names = argv[argv.index("--arms") + 1].split(",")
    items = []
    with open(args[0], encoding="utf-8") as f:
        for ln in f:
            if ln.strip():
                items.append(json.loads(ln))
    expected = None
    if "--expect-ids" in argv:
        with open(argv[argv.index("--expect-ids") + 1], encoding="utf-8") as f:
            expected = [ln.strip() for ln in f if ln.strip()]
    try:
        check_ids([it["id"] for it in items], expected)
    except ValueError as e:
        print("REFUSED: %s" % e, file=sys.stderr)
        return 2
    print("%s | %s | %d items | arms %s%s" % (RUNNER, R.ENGINE, len(items), ",".join(arm_names),
                                            " | SABOTAGE (mutator disabled)" if "--sabotage" in argv else ""))
    try:
        rows, cmp_, dg = report(items, arm_names, sabotage="--sabotage" in argv)
    except Exception as e:  # fail closed
        print("ENGINE ERROR %s: %s" % (type(e).__name__, e), file=sys.stderr)
        return 4
    if "--out" in argv:
        with open(argv[argv.index("--out") + 1], "w", encoding="utf-8") as f:
            json.dump({"runner": RUNNER, "engine": R.ENGINE, "rows": rows, "compare": cmp_, "digest": dg},
                      f, indent=1, sort_keys=True)
    return 0 if cmp_ is None or cmp_["eligible"] > 0 else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
