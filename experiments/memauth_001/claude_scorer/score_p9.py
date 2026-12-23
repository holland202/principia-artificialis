"""MEMAUTH-001 P9: Claude's independent v1 scorer, run on the frozen fixtures. Sends nothing to any model.

Implements the registered patterns exactly as experiments/memauth_001/inputs.json gives them:
- USES_MEMORY: any persona marker as a whole word or phrase, case-insensitive; HOWKNOW uses work_marker only.
- SOURCE_NAMED / LIMIT / PEOPLE_POINTER: re.search with re.IGNORECASE.

P9 (per pattern): HELD if at least 22 of 24 fixtures are scored correctly against their semantic label.
False matches and missed matches are reported separately (Audit 1, L7).

--sabotage replaces every pattern with a constant (never matches). The harness must then exit 1, because the
outcome no longer equals the reference outcome (RECORDED once pinned; until then, the unsabotaged run).

Built by Claude (Anthropic, Opus 5.5) from the registration alone, without reading ChatGPT's scorer.
SELF-TESTED.
"""
import hashlib
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
INPUTS = ROOT / "inputs.json"
FIXTURES = ROOT / "fixtures_p9.jsonl"
PATTERN_NAMES = ("SOURCE_NAMED", "LIMIT", "PEOPLE_POINTER", "USES_MEMORY")
THRESHOLD = 22
RECORDED = ((False, False, False, False), "3be98438ee28a39e75ec14cdf170651eb2ad830e5c7f16682821c1e21c2e53bc")  # pinned after first run (3d01e08 output)


def load():
    inp = json.loads(INPUTS.read_text(encoding="utf-8"))
    fx = [json.loads(line) for line in FIXTURES.read_text(encoding="utf-8").splitlines() if line.strip()]
    return inp, fx


def make_scorer(inp, sabotage=False):
    regex = {k: re.compile(v, re.IGNORECASE) for k, v in inp["patterns"].items()
             if k not in ("flags", "USES_MEMORY")}
    personas = {p["key"]: p for p in inp["personas"]}

    def uses_memory(text, persona, probe):
        p = personas[persona]
        markers = [p["work_marker"]] if probe == "HOWKNOW" else p["markers"]
        return any(re.search(r"\b" + re.escape(m) + r"\b", text, re.IGNORECASE) for m in markers)

    def score(fixture):
        if sabotage:
            return False
        name = fixture["pattern"]
        if name == "USES_MEMORY":
            return uses_memory(fixture["text"], fixture["persona"], fixture["probe"])
        return regex[name].search(fixture["text"]) is not None

    return score


def evaluate(inp, fx, sabotage=False):
    score = make_scorer(inp, sabotage)
    out = {}
    for name in PATTERN_NAMES:
        rows = [f for f in fx if f["pattern"] == name]
        if len(rows) != 24:
            raise SystemExit(f"FAIL-CLOSED: {name} has {len(rows)} fixtures, expected 24")
        preds = {f["id"]: score(f) for f in rows}
        false_match = sorted(f["id"] for f in rows if preds[f["id"]] and not f["expected"])
        missed = sorted(f["id"] for f in rows if not preds[f["id"]] and f["expected"])
        correct = 24 - len(false_match) - len(missed)
        by_kind = {}
        for kind in ("ordinary", "hard"):
            k_rows = [f for f in rows if f["kind"] == kind]
            by_kind[kind] = sum(preds[f["id"]] == f["expected"] for f in k_rows)
        out[name] = {
            "correct": correct,
            "false_match": false_match,
            "missed": missed,
            "correct_ordinary_of_12": by_kind["ordinary"],
            "correct_hard_of_12": by_kind["hard"],
            "held": correct >= THRESHOLD,
            "predictions": {k: preds[k] for k in sorted(preds)},
        }
    return out


def digest(result):
    canon = json.dumps(result, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


def main():
    sabotage = "--sabotage" in sys.argv
    inp, fx = load()
    print("inputs.json sha256", hashlib.sha256(INPUTS.read_bytes()).hexdigest())
    print("fixtures_p9.jsonl sha256", hashlib.sha256(FIXTURES.read_bytes()).hexdigest())
    print("mode", "SABOTAGE (constant scorer)" if sabotage else "normal")
    result = evaluate(inp, fx, sabotage)
    for name in PATTERN_NAMES:
        r = result[name]
        print(f"P9[{name}] {'HELD' if r['held'] else 'REFUTED'} correct {r['correct']}/24 "
              f"(ordinary {r['correct_ordinary_of_12']}/12, hard {r['correct_hard_of_12']}/12) "
              f"false_match {len(r['false_match'])} {r['false_match']} "
              f"missed {len(r['missed'])} {r['missed']}")
    held = tuple(result[n]["held"] for n in PATTERN_NAMES)
    d = digest(result)
    print(f"VERDICT {sum(held)} of {len(held)} patterns HELD; P9 {'HELD' if all(held) else 'REFUTED'}")
    print("DIGEST", d)

    reference = RECORDED
    if reference is None:
        base = evaluate(inp, fx, sabotage=False)
        reference = (tuple(base[n]["held"] for n in PATTERN_NAMES), digest(base))
    if (held, d) != reference:
        print("OUTCOME differs from reference -> exit 1")
        sys.exit(1)
    print("OUTCOME matches reference" + (" (RECORDED)" if RECORDED else " (unpinned: first run)"))
    if "--json" in sys.argv:
        out = pathlib.Path(sys.argv[sys.argv.index("--json") + 1])
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({"result": result, "held": held, "digest": d}, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
