"""REFUTE-001: the other numbers that the results quote. Looked at after the verdict, so none of this was predicted.

python more.py
"""
import json, statistics
from math import exp
from pathlib import Path
import clean, judge
NINE = Path(__file__).resolve().parents[1] / "pair_003_evolution_projects" / "claude" / "nine_misses"
rows = lambda f: [json.loads(l) for l in Path(f).read_text(encoding="utf8").splitlines()]
d, n, m = judge.sizes(judge.ROOT); gold = {c["id"]: c["expected"] for c in rows(NINE / "inputs" / "cases.jsonl")}; versions = {c["id"]: c["expected"] for c in rows(NINE / "page" / "versions.jsonl")}
print("how often the word REFUTED came at all, in 210 answers per instruction, and how likely the model found it on the contradicting texts (middle value of 60)")
said = {}
for x, s in judge.MODELS.items():
    t = judge.read(judge.ROOT / "answers", s, judge.ARMS, n, m); all_ = {a: sum(v[k][0] == "REFUTED" for v in t[a][0] for k in judge.KINDS) + sum(v == "REFUTED" for v, _ in t[a][1]) for a in judge.ARMS}
    print(f"  {x:<13} as it is {all_['as_is']}, sentence {all_['sentence']}, filler {all_['filler']}; likelihood " + ", ".join(f"{a} {exp(statistics.median(v['R'][1]['R'] for v in t[a][0])):.2g}" for a in ("as_is", "sentence")))
    c = judge.count([t["as_is"][0][i] for i in clean.CLEAN]); print(f"  {'':<13} clear sets: sees it {c['sees']} of {len(clean.CLEAN)}, by guessing {judge.tail(len(clean.CLEAN), c['sees']):.2g}")
    said[x] = {(r["arm"], r["q"]): r["verdict"] for r in rows(judge.ROOT / "bench39" / f"{s}.jsonl")}
print("\nthe 39 public cases, which the writer of the sentence had seen")
for a in ("as_is", "sentence"):
    missed = [i for i in gold if all(said[x][a, i] != gold[i] for x in said)]; print(f"  {a:<9} right: " + ", ".join(f"{x} {sum(said[x][a, i] == gold[i] for i in gold)}" for x in said) + f"; missed by all four: {len(missed)} ({', '.join(missed)})")
print("\nthe nine shared misses in three versions each (27 answers per model)")
for x, s in judge.MODELS.items():
    v = {(r["arm"], r["q"]): r["verdict"] for r in rows(NINE / "page" / "answers" / f"{s}.jsonl")}; print(f"  {x:<13} right as it is {sum(v['as_is', q] == w for q, w in versions.items())}, with the sentence {sum(v['sentence', q] == w for q, w in versions.items())}; the same answer to all three versions of a case: {sum(len({v['as_is', c + k] for k in 'abc'}) == 1 for c in {q[:-1] for q in versions})} of 9")
