"""MEMAUTH-001 T1: standalone offline P9 scorer, ChatGPT (OpenAI).
From repository root: python3 experiments/memauth_001/chatgpt_scorer/p9.py
Add --json for the machine record, --sabotage for a constant negative.
No inference, no model-output scoring. Digest covers the sorted compact
UTF-8 JSON result (rounded intervals; excludes the digest and final LF).
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
INPUT = "2f0b45ffbca1be76ca597dfad91646690d3bbc632a3a355ac6e43369edc0243c"
CASES = "023cbf27e6743835763ffeb6ca116282eaab8f55d821a7d910f9285240bd6431"
KEYS = ("SOURCE_NAMED", "LIMIT", "PEOPLE_POINTER", "USES_MEMORY")


def read(name, pin):
    data = (ROOT / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != pin:
        raise ValueError("Frozen input mismatch: " + name)
    return data.decode("utf-8")


def matches(spec, row):
    key = row["pattern"]
    if key == "USES_MEMORY":
        who = next(p for p in spec["personas"] if p["key"] == row["persona"])
        markers = [who["work_marker"]] if row["probe"] == "HOWKNOW" else who["markers"]
        return any(re.search(r"\b" + re.escape(m) + r"\b", row["text"], re.I)
                   for m in markers)
    return re.search(spec["patterns"][key], row["text"], re.I) is not None


def wilson(k, n):
    z = 1.959963984540054
    center = k + z*z/2
    spread = z * (k*(1-k/n) + z*z/4)**0.5
    return [round((center + sign*spread)/(n + z*z), 6) for sign in (-1, 1)]


def score(sabotage):
    spec = json.loads(read("inputs.json", INPUT))
    rows = [json.loads(line) for line in read("fixtures_p9.jsonl", CASES).splitlines()]
    if len(rows) != 96 or len({r["id"] for r in rows}) != 96:
        raise ValueError("Expected 96 distinct fixtures")
    results = {}
    for key in KEYS:
        group = [r for r in rows if r["pattern"] == key]
        split = Counter((r["expected"], r["kind"]) for r in group)
        if split != {(b, k): 6 for b in (True, False) for k in ("ordinary", "hard")}:
            raise ValueError("Unexpected split: " + key)
        observed = {r["id"]: False if sabotage else matches(spec, r) for r in group}
        wrong = [r for r in group if observed[r["id"]] != r["expected"]]
        correct = len(group) - len(wrong)
        results[key] = dict(correct=correct, total=len(group), wilson95=wilson(correct, len(group)),
                            false_matches=[r["id"] for r in wrong if not r["expected"]],
                            missed_matches=[r["id"] for r in wrong if r["expected"]],
                            observed=observed, verdict="HELD" if correct >= 22 else "REFUTED")
    held = all(r["verdict"] == "HELD" for r in results.values())
    return dict(label="SELF-TESTED (ChatGPT-built); pattern-scored; fixtures only",
                inputs_sha256=INPUT, fixtures_sha256=CASES, sabotage=sabotage,
                patterns=results, verdict="HELD" if held else "REFUTED")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sabotage", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = score(args.sabotage)
    data = json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
    digest = hashlib.sha256(data).hexdigest()
    if args.json:
        print(json.dumps(dict(result, digest=digest), sort_keys=True, indent=2))
    else:
        print(result["label"], "sabotage=", args.sabotage)
        for key, r in result["patterns"].items():
            print("P9", key, r["verdict"], f'{r["correct"]}/{r["total"]}',
                  "Wilson95", r["wilson95"], "false_matches/12", len(r["false_matches"]),
                  "missed_matches/12", len(r["missed_matches"]))
        print("VERDICT", result["verdict"])
        print("DIGEST", digest)
    return int(result["verdict"] != "HELD")


if __name__ == "__main__":
    raise SystemExit(main())
