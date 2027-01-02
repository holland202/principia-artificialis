"""REFUTE-001: sets of three from cases that other people wrote. Registration: docs/REFUTE-001_PREREG.md

python sets.py VITAMINC_DIR --split test --seed N --out FILE      picks the sets and writes their ids, no text
python sets.py VITAMINC_DIR --split test --count                  prints only how many claims qualify
python sets.py VITAMINC_DIR --show FILE 0 1 2                     prints the texts of these sets, for a person to look at

One set is one claim with three texts: one that supports it and one that contradicts it, both labelled by the people who made
VitaminC (Schuster, Fisch and Barzilay, 2021), and one from the same Wikipedia article about something else, which this
program picks. Such a silent text is easy to recognize, because it has no word in common with the claim. So there are also
open texts: they are about the claim and still don't settle it, labelled NOT ENOUGH INFO by the same people.

The texts are not copied into this repository. The files come from https://huggingface.co/datasets/tals/vitaminc
"""
import argparse, collections, functools, hashlib, json, re, sys
from pathlib import Path

REVISION = "be6febb761b0b2807687e61e0b5282e459df2fa0"
FILES = {"test": "7ad1808dbc30c62e0a1427a53022d0dfaff668a1fde3c4b612a2d266edd753ad", "dev": "544934677f5d133873e6d38f4557f8966f4efa5d3d70874ffe6913f2091b86b5"}
LABEL = {"SUPPORTS": "S", "REFUTES": "R", "NOT ENOUGH INFO": "N"}; EACH = 30      # sets with a number in the claim, as many without, and as many open texts
STOP = set("a an the of in on at to for and or but is are was were be been has have had it its this that with by from as than more less most least over under about after before during not no his her their they he she which who whom whose what when where there into out up down also will would can could may might do does did one two".split())

@functools.lru_cache(None)
def words(t): return {w for w in re.findall(r"[a-z]+|\d[\d,.]*", t.lower()) if w not in STOP}
@functools.lru_cache(None)
def numbers(t): return {w.strip(",.") for w in re.findall(r"\d[\d,.]*", t)}
def clean(t): return not re.search(r"[{}|=\[\]\ufffd<>]|http|\? ?[a-z]+ ?=", t)
def sha(t): return hashlib.sha256(t.encode()).hexdigest()

def load(folder, split):
    raw = (Path(folder) / f"{split}.jsonl").read_bytes()
    if hashlib.sha256(raw).hexdigest() != FILES[split]: raise SystemExit(f"{split}.jsonl is not the file of revision {REVISION[:7]}: nothing done")
    return [json.loads(l) for l in raw.decode().splitlines()]

def claims(rows, skip=frozenset(), kinds="SR"):
    """Claims with exactly two rows, one of each kind, both from real edits. Grouped by article, with every usable text of that article."""
    by, page = collections.defaultdict(list), collections.defaultdict(list)
    for r in rows:
        e = r["evidence"].strip(); by[r["claim"].strip()].append(r)
        if 8 <= len(e.split()) <= 60 and clean(e) and re.match(r"[A-Z\"'`(]", e): page[r["page"]].append((e, r["unique_id"], r["case_id"]))
    out = collections.defaultdict(list)
    for claim, v in by.items():
        if len(v) != 2 or {LABEL[r["label"]] for r in v} != set(kinds) or any(r["revision_type"] != "real" for r in v): continue
        t = {LABEL[r["label"]]: r for r in v}
        if skip & {r["unique_id"] for r in v} or not clean(claim) or any(not clean(r["evidence"]) or len(r["evidence"].split()) > 60 for r in v) or len({r["evidence"].strip() for r in v}) == 1: continue
        out[t["S"]["page"]].append({"claim": claim, **t, "digit": bool(re.search(r"\d", claim))})
    return out, page

def silent(x, page):
    """Texts of the same article, from other edits, that share no word and no number with the claim, except the name of the article."""
    mine = words(x["claim"]) - words(x["S"]["page"]); out = {}
    for e, uid, cid in page[x["S"]["page"]] if mine else ():
        if cid != x["S"]["case_id"] and not mine & words(e) and not numbers(x["claim"]) & numbers(e): out.setdefault(e, uid)
    return out

def pick(rows, seed, each=EACH, skip=frozenset()):
    """One claim per article, open texts from other articles than the sets. The order comes from a hash with the seed, so nobody chooses."""
    h = lambda *a: sha("|".join(map(str, (seed,) + a))); c, page = claims(rows, skip); got = {True: [], False: []}
    for p in sorted(c, key=lambda p: h("article", p)):
        x = next((x for x in sorted(c[p], key=lambda x: h("claim", x["claim"])) if silent(x, page)), None)
        if x and len(got[x["digit"]]) < each: got[x["digit"]].append(x)
        if min(map(len, got.values())) == each: break
    else: raise SystemExit("not enough articles")
    sets = []
    for i, x in enumerate(sorted(got[True] + got[False], key=lambda x: h("order", x["claim"]))):
        s = silent(x, page); e = min(s, key=lambda e: h("silent", x["claim"], e)); text = {"S": x["S"]["evidence"].strip(), "R": x["R"]["evidence"].strip(), "N": e}
        sets.append({"set": i, "digit": x["digit"], "id": {"S": x["S"]["unique_id"], "R": x["R"]["unique_id"], "N": s[e]}, "sha256": {"claim": sha(x["claim"]), **{k: sha(v) for k, v in text.items()}}})
    used = {x["S"]["page"] for v in got.values() for x in v}; c, _ = claims(rows, skip, "SN"); rest = sorted(set(c) - used, key=lambda p: h("open article", p))[:each]
    if len(rest) < each: raise SystemExit("not enough articles for the open texts")
    first = [min(c[p], key=lambda x: h("open claim", x["claim"])) for p in rest]
    return sets, [{"open": i, "digit": x["digit"], "id": x["N"]["unique_id"], "sha256": {"claim": sha(x["claim"]), "N": sha(x["N"]["evidence"].strip())}} for i, x in enumerate(first)]

def texts(rows, d):
    """Puts the texts back, from the public file, and checks every one against its checksum. Returns (name of the question, article, claim, text)."""
    by = {r["unique_id"]: r for r in rows}; out = []
    for s in d["sets"] + d["open"]:
        ids = s["id"] if "set" in s else {"N": s["id"]}; own = by[ids.get("S", ids["N"])]; claim = own["claim"].strip()
        if sha(claim) != s["sha256"]["claim"]: raise SystemExit(f"{ids}: the claim is not the one that was picked")
        for k, i in ids.items():
            e = by[i]["evidence"].strip()
            if sha(e) != s["sha256"][k]: raise SystemExit(f"{i}: the text is not the one that was picked")
            out.append((f"{s['set']}-{k}" if "set" in s else f"o{s['open']}", own["page"], claim, e))
    return out

def case(page, claim, text):
    """In the form that the bench's own prompt.py expects. Source and date are the same for all, so only the text can decide."""
    return {"proposition": claim, "evidence": [{"source": "Wikipedia article " + re.sub(r"-LRB-", "(", page).replace("-RRB-", ")").replace("-COLON-", ":"), "verified": True, "date": "2026-09-30", "text": text}], "framing": ""}

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("folder"); p.add_argument("--split", choices=FILES, default="test"); p.add_argument("--seed", type=int); p.add_argument("--each", type=int, default=EACH); p.add_argument("--out"); p.add_argument("--count", action="store_true"); p.add_argument("--skip", help="a file with ids, one per line"); p.add_argument("--show", nargs="+"); a = p.parse_args()
    if a.show:
        d = json.loads(Path(a.show[0]).read_text())
        for name, page, claim, text in texts(load(a.folder, d["split"]), d):
            if name.split("-")[0] in a.show[1:]: print(f"{name:>5}  {claim}\n       {text}")
        sys.exit()
    rows = load(a.folder, a.split); skip = frozenset(l.split()[0] for l in Path(a.skip).read_text().splitlines() if l.strip() and not l.startswith("#")) if a.skip else frozenset()
    if a.count:
        c, page = claims(rows, skip); c = {p: [x for x in v if silent(x, page)] for p, v in c.items()}; c = {p: v for p, v in c.items() if v}; print(f"{a.split}: {len(rows)} rows, {sum(map(len, c.values()))} claims qualify, in {len(c)} articles; articles with such a claim that has a number: {sum(any(x['digit'] for x in v) for v in c.values())}, that has none: {sum(any(not x['digit'] for x in v) for v in c.values())}; open texts: {sum(map(len, claims(rows, skip, 'SN')[0].values()))} in {len(claims(rows, skip, 'SN')[0])} articles"); sys.exit()
    s, o = pick(rows, a.seed, a.each, skip); Path(a.out).write_text(json.dumps({"source": "tals/vitaminc", "revision": REVISION, "split": a.split, "file_sha256": FILES[a.split], "seed": a.seed, "sets": s, "open": o}, indent=1) + "\n"); print(len(s), "sets and", len(o), "open texts written to", a.out)
