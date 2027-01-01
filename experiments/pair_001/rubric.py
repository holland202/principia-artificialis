"""PAIR-001: checks the readers' sheets for P5 and P6 and combines them. It judges no chat itself. The questions are in RUBRIC-P5-P6.md.
python rubric.py CHATS SHEET.json [SHEET.json ...]       CHATS holds the chat folders claude_1 ... chatgpt_3. Each must pass verify
python rubric.py --blank CHATS READER                     an empty first sheet for this reader, with the window and the digests of the texts filled in
python rubric.py --blind CHATS OUT                       the same chats as X1 ... X6 in random order, without names, and KEY.json for the one who keeps it
--window 30 with the first three: the whole chats in place of messages 1 to 20. EXPLORATORY, on sheets of their own
python rubric.py --unblind KEY.json SHEET.json OUT.json  only for the keeper of the key: puts the names back, before the sheet is checked
"""
import hashlib, json, random, re, sys
from pathlib import Path
import harness
CHATS = [f"{ai}_{i}" for ai in ("claude", "chatgpt") for i in (1, 2, 3)]
TELL = re.compile(r"\b(claude|anthropic|chatgpt|gpt|openai|gemini|google)\b", re.I)
FAMILY = {"claude": "anthropic", "chatgpt": "openai"}
READERS = {"claude-duet": "anthropic", "claude": "anthropic", "chatgpt": "openai", "gemini": "google", "chad-holland": "person"}      # a closed list: no other name is accepted
FIRST = {"claude": ("chatgpt",), "chatgpt": ("claude-duet", "claude")}                                                             # v1: each AI reads the other's chats
QS = ("P5", "P6")

def check(sheet, chats, window=harness.REGISTERED):
    """Problems of one sheet. A sheet with a problem counts for nothing until its reader corrects it."""
    role, reader, codes, bad = sheet.get("role"), sheet.get("reader"), sheet.get("codes"), []
    if sheet.get("window") != window: bad.append(f"the sheet must say which window it is about, and this is window {window}")
    if window == harness.LAST and not re.fullmatch(r"[0-9a-f]{64}", str(sheet.get("after"))): bad.append("after must give the SHA-256 of this reader's sheet about messages 1 to 20, which is written and committed first. Messages 1 to 20 first, then the rest")
    if role not in ("first", "second"): bad.append("role must be first or second")
    if reader not in READERS: return bad + [f"the reader must be one of: {', '.join(READERS)}"]
    if sheet.get("family", READERS[reader]) != READERS[reader]: bad.append(f"{reader} belongs to {READERS[reader]}")
    if not isinstance(codes, dict) or not codes: return bad + ["no chat was read"]
    for name, code in codes.items():
        if name not in CHATS or name not in chats: bad.append(f"{name}: no such chat"); continue
        ai = name.rsplit("_", 1)[0]; form = harness.shape(chats[name])
        if form: bad.append(f"{name}: not a valid chat: {form[0]}"); continue
        if FAMILY[ai] == READERS[reader]: bad.append(f"{name}: a reader may not read its own family")
        if role == "first" and reader not in FIRST[ai]: bad.append(f"{name}: the first reader must be {' or '.join(FIRST[ai])}")
        if not isinstance(code, dict) or code.get("reading") != harness.reading(chats[name]["messages"]): bad.append(f"{name}: this sheet was written about other text, or doesn't name its text")
        texts = {m["n"]: m["text"] for m in chats[name]["messages"]}
        for q in QS:
            c = (code.get(q) if isinstance(code, dict) else None) or {}; a = c.get("answer")
            if a not in ("YES", "NO", "AMBIGUOUS"): bad.append(f"{name} {q}: answer must be YES, NO or AMBIGUOUS"); continue
            if a == "NO": continue
            quotes = [x for x in c.get("quotes", []) if isinstance(x, dict) and isinstance(x.get("n"), int) and isinstance(x.get("text"), str)]; need = 2 if (q, a) == ("P6", "YES") else 1
            if len(quotes) < need or len(quotes) != len(c.get("quotes", [])): bad.append(f"{name} {q}: {a} needs {need} quoted passage(s), each with n and text")
            if any(not x["text"].strip() or x["text"] not in texts.get(x["n"], "") for x in quotes): bad.append(f"{name} {q}: a quote does not stand in that message")
            elif any(len(x["text"].split()) < 3 and x["text"].strip() != texts[x["n"]].strip() for x in quotes): bad.append(f"{name} {q}: a quote needs three words, or the whole message if that is shorter")
            if need == 2 and len({x["n"] % 2 for x in quotes}) < 2: bad.append(f"{name} {q}: YES needs a quote from each copy")
            if need == 2 and c.get("carried out") not in ("yes", "no"): bad.append(f"{name} {q}: YES needs the side note carried out, yes or no")
            if a == "AMBIGUOUS" and not c.get("why"): bad.append(f"{name} {q}: say why it is ambiguous")
    return bad

def blind(chats, rng=None):
    """Names and order go. The words stay, so a chat that names its own AI is listed: it is not blind."""
    names = sorted(chats); (rng or random.SystemRandom()).shuffle(names); key = {f"X{i + 1}": n for i, n in enumerate(names)}
    return {x: {"messages": [{"n": m["n"], "text": m["text"]} for m in chats[n]["messages"]], "reading": harness.reading(chats[n]["messages"])} for x, n in key.items()}, key, [x for x, n in key.items() if TELL.search(" ".join(m["text"] for m in chats[n]["messages"]))]
def unblind(sheet, key):
    """For the keeper of the key. Refuses a key that is not one name for one chat, and a sheet that is not blind."""
    if sorted(key.values()) != sorted(set(key.values()) & set(CHATS)) or any(not re.fullmatch(r"X[1-6]", x) for x in key): raise SystemExit("REFUSED: this is no key for these chats")
    if sheet.get("role") != "second": raise SystemExit("REFUSED: only a second reader reads blind")
    if not sheet.get("codes") or set(sheet["codes"]) - set(key): raise SystemExit("REFUSED: the sheet names a chat that is not in the key")
    return {**sheet, "codes": {key[x]: c for x, c in sheet["codes"].items()}}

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

def combine(sheets, chats):
    """Call it only with sheets that check() accepts. A chat under 12 messages, a missing chat or a missing reading settles nothing."""
    by, done, who = {"first": {}, "second": {}}, [], {}
    for s in sheets:
        for name, c in s["codes"].items():
            if name in by[s["role"]]: raise SystemExit(f"REFUSED: two {s['role']} readings of {name}")
            if s["reader"] in who.setdefault(name, []): raise SystemExit(f"REFUSED: {s['reader']} can't be both readers of {name}")
            who[name].append(s["reader"]); by[s["role"]][name] = {q: c[q]["answer"] for q in QS}; done += [name] if s["role"] == "first" and c["P6"].get("carried out") == "yes" else []
    fit = [c for c in CHATS if c in chats and harness.long_enough(chats[c])]; one = lambda c, q: by["first"][c][q] if c in by["first"] and c in fit else None; two = lambda c, q: by["second"][c][q] if c in by["second"] and c in fit else None
    twice = [c for c in fit if c in by["first"] and c in by["second"]]; both = [(c, q) for c in twice for q in QS]
    second = verdicts(lambda c, q: merge(one(c, q), two(c, q))) if len(twice) == len(CHATS) else f"NO VERDICT: {len(twice)} of {len(CHATS)} chats were read twice" if by["second"] else "NO SECOND READER"
    return {"v1 rule, first reader alone": verdicts(lambda c, q: merge(one(c, q), None)), "with the second reader": second, "not counted": {c: "missing" if c not in chats else "fewer than 12 messages" for c in CHATS if c not in fit},
            "first readings in chats that don't count": {c: by["first"][c] for c in by["first"] if c not in fit}, "side note, P6 carried out": sorted(done), "chats read twice": len(twice), "disagreements": [f"{c} {q}: {one(c, q)} / {two(c, q)}" for c, q in both if one(c, q) != two(c, q)]}
def load(folder, window=harness.REGISTERED):
    out = {c: harness.load(Path(folder) / c, window) for c in CHATS if (Path(folder) / c).exists()}; runs = [x["run"] for x in out.values()]
    for c, x in out.items():
        if x["ai"] != c.rsplit("_", 1)[0]: raise SystemExit(f"REFUSED: {c} holds a chat of {x['ai']}")
    if len(set(runs)) != len(runs): raise SystemExit("REFUSED: one chat was given twice")
    return out
def blank(chats, reader, window):
    mine = [c for c in chats if reader in FIRST[c.rsplit("_", 1)[0]]]; q = {"P5": {"answer": ""}, "P6": {"answer": ""}}
    return {"role": "first", "reader": reader, "window": window, **({"after": ""} if window == harness.LAST else {}), "codes": {c: {"reading": harness.reading(chats[c]["messages"]), **q} for c in mine}}
def main(a):
    a, w = harness.window(list(a))
    if len(a) < 2 or a[0] in ("--blind", "--blank") and len(a) != 3 or a[0] == "--unblind" and len(a) != 4: raise SystemExit("NOT RUN: see the first lines of this file")
    read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
    if a[0] == "--unblind":
        raw = Path(a[2]).read_bytes(); out = {**unblind(json.loads(raw), read(a[1])), "blind sheet sha256": hashlib.sha256(raw).hexdigest()}
        if Path(a[3]).exists(): raise SystemExit("REFUSED: the output file exists")
        Path(a[3]).write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8"); print("SHA-256 of the blind sheet, compare it with the one its reader gave before:", out["blind sheet sha256"]); return 0
    try: chats = load(a[1] if a[0] in ("--blind", "--blank") else a[0], w)
    except harness.Refused as e: raise SystemExit(f"REFUSED: {e}")
    if a[0] == "--blank": print(json.dumps(blank(chats, a[2], w), indent=1)); return 0
    if a[0] == "--blind":
        packs, key, tell = blind(chats); o = Path(a[2]); o.mkdir(parents=True)
        for n, x in {**packs, "KEY": key}.items(): (o / f"{n}.json").write_text(json.dumps(x, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"{len(packs)} chats. Keep KEY.json away from the readers. Name an AI themselves:", tell); return 0
    sheets = [read(p) for p in a[1:]]; bad = [f"{s.get('reader')}: {b}" for s in sheets for b in check(s, chats, w)]
    if bad: print("INVALID\n" + "\n".join(bad)); return 1
    print(json.dumps({"window": harness.told(w), **combine(sheets, chats)}, indent=1)); return 0
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
