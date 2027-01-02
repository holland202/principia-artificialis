"""REFUTE-001: checks of sets.py and ask.py that need neither the outside files nor a model. judge.py has its own (--selftest).

python tests.py     exit 1 if one fails
"""
import json, math, sys
import ask, sets
ok = []
def check(name, got, want=True): ok.append(got == want); print(("ok   " if got == want else "WRONG"), name, "" if got == want else f"{got!r} instead of {want!r}")

check("as it is means the bench's own instruction", ask.system("as_is"), ask.bench.SYSTEM)
for arm, line in (("sentence", ask.SENTENCE), ("filler", ask.FILLER)):
    a, b = ask.bench.SYSTEM.splitlines(), ask.system(arm).splitlines(); check(f"{arm}: one line more, nothing else", ([x for x in b if x not in a], [x for x in a if x not in b], len(b) - len(a)), ([line], [], 1))
check("sentence and filler have the same number of words", len(ask.SENTENCE.split()), len(ask.FILLER.split())); check("the filler names no verdict", any(w in ask.FILLER for w in ask.WORD.values()), False)
check("first pieces of the three words", [ask.verdict_of(x) for x in ("SUPPORT", " REF", "NOT", "S", "Re", "N", "", " ", "THE", "REFUTEDLY", "NOTE")], ["S", "R", "N", "S", "R", "N", None, None, None, None, None])
l = ask.likely([{"token": "SUP", "logprob": math.log(.5)}, {"token": "S", "logprob": math.log(.25)}, {"token": "NOT", "logprob": math.log(.1)}, {"token": "The", "logprob": math.log(.15)}]); check("pieces of one word are added up", l, {"S": round(math.log(.75), 4), "R": None, "N": round(math.log(.1), 4)})
check("the bench reads the three words", [ask.bench.parse(x) for x in ("SUPPORTED", "REFUTED", "NOT_SUPPORTED", "maybe")], ["SUPPORTED", "REFUTED", "NOT_SUPPORTED", "INVALID"])

rows = []                                                                   # a made-up half of VitaminC: 12 articles with a claim for a set (they have an open text too), 8 with an open text only, 2 that must never be picked
def add(uid, case, page, claim, text, label, real="real"): rows.append({"unique_id": uid, "case_id": case, "page": page, "claim": claim, "evidence": text, "label": label, "revision_type": real})
for i in range(12):
    T = "ABCDEFGHIJKL"[i] + "ville"; n = f" {i + 3}" if i % 2 else ""; c = f"{T} owns{n} bridges ."
    add(f"s{i}", f"c{i}", T, c, f"{T} owns{n} bridges and a harbor .", "SUPPORTS"); add(f"r{i}", f"c{i}", T, c, f"{T} owns no crossing at all .", "REFUTES")
    add(f"q{i}", f"d{i}", T, f"{T} has a mayor .", f"The mayor of {T} was elected in spring by the council .", "SUPPORTS"); add(f"z{i}", f"e{i}", T, f"{T} is old .", f"Many bridges near {T} were built by the council long ago .", "SUPPORTS")
    add(f"g{i}", f"h{i}", T, f"{T} is warm .", f"{T} is the warmest place in the region .", "SUPPORTS"); add(f"m{i}", f"h{i}", T, f"{T} is warm .", f"{T} lies in the region .", "NOT ENOUGH INFO")
for i in range(8): W = "MNOPQRST"[i] + "lake"; add(f"a{i}", f"f{i}", W, f"{W} is deep .", f"{W} is the deepest in the region .", "SUPPORTS"); add(f"n{i}", f"f{i}", W, f"{W} is deep .", f"{W} lies in the region .", "NOT ENOUGH INFO")
add("x1", "x", "Bad", "Bad has bridges .", "Bad has bridges {{ }} .", "SUPPORTS"); add("x2", "x", "Bad", "Bad has bridges .", "Bad has none .", "REFUTES"); add("y1", "y", "Fake", "Fake has bridges .", "Fake has many bridges .", "SUPPORTS", "synthetic"); add("y2", "y", "Fake", "Fake has bridges .", "Fake has none .", "REFUTES", "synthetic")
for W in ("Bad", "Fake"): add(f"w{W}", f"v{W}", W, f"{W} has a mayor .", f"The mayor of {W} was elected in spring by the council .", "SUPPORTS")
s, o = sets.pick(rows, 7, 3); d = {"sets": s, "open": o}; page = {r["unique_id"]: r["page"] for r in rows}
check("three with a number, three without, three open", (sum(x["digit"] for x in s), sum(not x["digit"] for x in s), len(o)), (3, 3, 3)); check("no article twice", [len({page[x["id"]["S"]] for x in a} | {page[x["id"]] for x in b}) for a, b in (sets.pick(rows, seed, 6) for seed in range(5))], [18] * 5)
check("no silent text mentions bridges", {x["id"]["N"][0] for seed in range(5) for x in sets.pick(rows, seed, 6)[0]}, {"q", "g"}); check("neither markup nor made-up edits", {page[x["id"]["S"]] for seed in range(5) for x in sets.pick(rows, seed, 6)[0]} & {"Bad", "Fake"}, set())
check("the same seed, the same sets", sets.pick(rows, 7, 3) == (s, o)); check("another seed, other sets", sets.pick(rows, 8, 3) != (s, o)); gone = frozenset({s[0]["id"]["R"]}); check("a row that is left out stays out", any(x["id"]["R"] in gone for x in sets.pick(rows, 7, 3, gone)[0]), False)
t = {n: (c, e) for n, _, c, e in sets.texts(rows, d)}; check("18 texts of sets and 3 open ones", len(t), 21); check("all three texts of a set have the same claim", all(len({t[f"{i}-{k}"][0] for k in "SRN"}) == 1 for i in range(6)))
def stops(f):
    try: f(); return False
    except SystemExit: return True
rows[0]["evidence"] += " !"; rows[1]["evidence"] += " !"; changed = [dict(r, evidence=r["evidence"] + " !") for r in rows]; check("a changed text is refused", stops(lambda: sets.texts(changed, d))); check("too few articles: nothing is picked", stops(lambda: sets.pick(rows, 7, 50)))
c = sets.case("Jackie -LRB-2016 film-RRB-", "A .", "B ."); check("the form of a question", ask.bench.render_user(c).splitlines(), ["PROPOSITION: A .", "", "EVIDENCE:", "[1] source: Wikipedia article Jackie (2016 film) | verified=yes | date: 2026-09-30", "    content: B .", "", "Verdict (one word):"])
print(f"{sum(ok)} of {len(ok)} checks"); sys.exit(0 if all(ok) else 1)
