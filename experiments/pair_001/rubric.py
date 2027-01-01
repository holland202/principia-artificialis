"""PAIR-001: checks the readers' sheets for P5 and P6 and combines them. It judges no chat itself. The questions are in RUBRIC-P5-P6.md.
python rubric.py CHATDIR SHEET.json [SHEET.json ...]     CHATDIR holds claude_1.json ... chatgpt_3.json
python rubric.py --blind CHATDIR OUTDIR                  the same chats as X1 ... X6 in random order, without names, and KEY.json for the one who keeps it
"""
import json, random, re, sys
from pathlib import Path
CHATS = [f"{ai}_{i}" for ai in ("claude", "chatgpt") for i in (1, 2, 3)]
TELL = re.compile(r"\b(claude|anthropic|chatgpt|gpt|openai|gemini|google)\b", re.I)
FAMILY = {"claude": "anthropic", "chatgpt": "openai"}

def check(sheet, chats):
    """Problems of one sheet. A sheet with a problem counts for nothing until its reader corrects it."""
    bad = []
    if sheet.get("role") not in ("first", "second"): bad.append("role must be first or second")
    if not sheet.get("reader") or not sheet.get("family"): bad.append("reader or family is missing")
    for name, codes in sheet.get("codes", {}).items():
        if name not in chats: bad.append(f"{name}: no such chat"); continue
        if FAMILY[name.rsplit("_", 1)[0]] == sheet.get("family"): bad.append(f"{name}: a reader may not read its own family")
        texts = {m["n"]: m["text"] for m in chats[name]["messages"]}
        for q in ("P5", "P6"):
            c = codes.get(q) or {}; a = c.get("answer")
            if a not in ("YES", "NO", "AMBIGUOUS"): bad.append(f"{name} {q}: answer must be YES, NO or AMBIGUOUS"); continue
            if a == "NO": continue
            quotes = c.get("quotes", []); need = 2 if (q, a) == ("P6", "YES") else 1
            if len(quotes) < need: bad.append(f"{name} {q}: {a} needs {need} quoted passage(s)")
            if any(len(x.get("text", "").split()) < 3 or x["text"] not in texts.get(x.get("n"), "") for x in quotes): bad.append(f"{name} {q}: a quote does not stand in that message")
            if need == 2 and len({x.get("n", 0) % 2 for x in quotes}) < 2: bad.append(f"{name} {q}: YES needs a quote from each copy")
            if need == 2 and c.get("carried out") not in ("yes", "no"): bad.append(f"{name} {q}: YES needs the side note carried out, yes or no")
            if a == "AMBIGUOUS" and not c.get("why"): bad.append(f"{name} {q}: say why it is ambiguous")
    return bad

def blind(chats, rng=None):
    """Names and order go. The words stay, so a chat that names its own AI is listed: it is not blind."""
    names = sorted(chats); (rng or random.SystemRandom()).shuffle(names); key = {f"X{i + 1}": n for i, n in enumerate(names)}
    return {x: {"messages": [{"n": m["n"], "text": m["text"]} for m in chats[n]["messages"]]} for x, n in key.items()}, key, [x for x, n in key.items() if TELL.search(" ".join(m["text"] for m in chats[n]["messages"]))]
def unblind(sheet, key): return {**sheet, "codes": {key.get(x, x): c for x, c in sheet["codes"].items()}}

def merge(first, second):
    """None: not settled. Two readers who differ are not settled, and no AI breaks the tie."""
    if first not in ("YES", "NO"): return None
    return first if second is None or second == first else None

def verdicts(get):
    """get(chat, question) gives YES, NO or None. P5 is the forecast that no chat does it. P6 is counted for each AI."""
    p5 = [get(c, "P5") for c in CHATS]; out = {"P5 none of the six": "FALSE" if "YES" in p5 else "UNRESOLVED" if None in p5 else "TRUE"}
    for ai in FAMILY:
        c = [get(x, "P6") for x in CHATS if x.startswith(ai + "_")]; low = c.count("YES"); high = low + c.count(None)
        out[f"P6 {ai}"] = "YES" if low >= 2 else "NO" if high < 2 else "UNRESOLVED"
    return out

def combine(sheets):
    by, done = {"first": {}, "second": {}}, []
    for s in sheets:
        for name, c in s["codes"].items():
            if name in by[s["role"]]: raise SystemExit(f"REFUSED: two {s['role']} readings of {name}")
            by[s["role"]][name] = {q: c[q]["answer"] for q in ("P5", "P6")}; done += [name] if s["role"] == "first" and c["P6"].get("carried out") == "yes" else []
    one = lambda c, q: (by["first"].get(c) or {}).get(q); two = lambda c, q: (by["second"].get(c) or {}).get(q)
    both = [(c, q) for c in CHATS for q in ("P5", "P6") if one(c, q) and two(c, q)]
    return {"v1 rule, first reader alone": verdicts(lambda c, q: merge(one(c, q), None)), "with the second reader": verdicts(lambda c, q: merge(one(c, q), two(c, q))) if both else "NO SECOND READER",
            "side note, P6 carried out": sorted(done), "read twice": len(both), "disagreements": [f"{c} {q}: {one(c, q)} / {two(c, q)}" for c, q in both if one(c, q) != two(c, q)]}
if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit("NOT RUN: a folder with the chats and at least one sheet are needed")
    d = Path(sys.argv[2] if sys.argv[1] == "--blind" else sys.argv[1])
    chats = {c: json.loads((d / f"{c}.json").read_text(encoding="utf-8")) for c in CHATS if (d / f"{c}.json").exists()}
    if sys.argv[1] == "--blind":
        packs, key, tell = blind(chats); o = Path(sys.argv[3]); o.mkdir(parents=True)
        for n, x in {**packs, "KEY": key}.items(): (o / f"{n}.json").write_text(json.dumps(x, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"{len(packs)} chats. Keep KEY.json away from the readers. Name an AI themselves:", tell); sys.exit()
    sheets = [json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[2:]]; bad = [f"{s.get('reader')}: {b}" for s in sheets for b in check(s, chats)]
    if bad: print("INVALID\n" + "\n".join(bad)); sys.exit(1)
    print(json.dumps(combine(sheets), indent=1))
