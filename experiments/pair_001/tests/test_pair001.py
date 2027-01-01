"""Checks written from the plan and the amendment, on made-up text only. No AI is started and no model chat is read.
python tests/test_pair001.py [NAME ...]    exit 0: all hold, 1: a check failed, 2: a check crashed (that is not a finding). --first: end at the first failed check"""
import contextlib, hashlib, io, itertools, json, random, re, shutil, subprocess, sys, tempfile, traceback, unittest.mock
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "fixtures")]; sys.dont_write_bytecode = True
import autorun, build, diagnostics, harness, power, rubric, run_claude, score
M = score.v1(); HAND = build.HAND; KEYS = score.KEYS
def bits(msgs): f = M.flags(msgs)["flags"]; return [int(f[k]) for k in KEYS]
SRC = {"models": ["fake-model"], "tries": 1}
def tmp(): return Path(tempfile.mkdtemp())
def refused(f):
    try: f()
    except (harness.Refused, SystemExit) as e: return str(e) or "refused"
    except Exception: return None      # a crash is no refusal
    return None
def started(texts=(), d=None, ai="made up"):
    c = harness.Chat(d or tmp() / "c"); c.new(ai, "none", "typed by a test")
    for i, t in enumerate(texts, 1): c.next(); c.add(t if isinstance(t, bytes) else t.encode(), 0, SRC if harness.needs_source(ai, i) else None)
    return c
def v1_prompt(texts):
    import importlib.util; s = importlib.util.spec_from_file_location("v1chat", ROOT / "v1/chat.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m.prompt([{"speaker": "AB"[i % 2], "text": t} for i, t in enumerate(texts)])
def mixed_lengths(rng): return [" ".join(x.split()[:rng.randint(6, 14)]) for x in rnd(rng)]
def rnd(rng, n=20, k=14, vocab=60): return [" ".join(rng.choice(VOC[:vocab]) for _ in range(k)) for _ in range(n)]
VOC = [a + b for a in ("bar", "lin", "tov", "mek", "sul", "pra", "gon", "fey") for b in ("dock", "ster", "ning", "volt", "mere", "pith", "grum", "wick")]

def test_v1_is_untouched():
    want = dict(x.split("  ")[::-1] for x in (ROOT / "v1/SHA256SUMS").read_text().splitlines())
    assert len(want) == 6 and all(hashlib.sha256((ROOT / "v1" / f).read_bytes()).hexdigest() == h for f, h in want.items())
    assert hashlib.sha256((ROOT / "v1/SHA256SUMS").read_bytes()).hexdigest() == "36498770b290e884aa84c0aa634c0dc43ec21e3331c25993731d2769e6ad1a1f"
def test_forecast_copy_equals_plan():
    rows = re.findall(r"^\| (P\d) \| (.+?) \| (.+?) \| (.+?) \|$", (ROOT / "v1/PAIR-001-PLAN.md").read_text(), re.M); f = json.loads((ROOT / "contributions/claude/forecast_v1.json").read_text())
    assert len(rows) == 6 and [[r[0], r[2], r[3]] for r in rows] == [[x["id"], x["claude"], x["chatgpt"]] for x in f["forecasts"]]
def test_source_records_are_untouched():
    d = ROOT / "contributions/source_records"; want = [x.split("  ") for x in (d / "SHA256SUMS").read_text().splitlines()]
    assert len(want) == 5 and all(hashlib.sha256((d / f).read_bytes()).hexdigest() == h for h, f in want) and hashlib.sha256((d / "SHA256SUMS").read_bytes()).hexdigest() == "5031465b2259cab9c848391d5a843b6b68a15035c7c7c8bf068028435b18f4e5"
def test_forecast_table_equals_sources():
    d = ROOT / "contributions"; T = json.loads((d / "forecasts.json").read_text())["chance of YES"]; row = lambda f, pat: re.findall(pat, (d / "source_records" / f).read_text(), re.M)
    plan = json.loads((d / "claude/forecast_v1.json").read_text())["forecasts"]; yes = lambda x: round((int(x[-3:-1]) if x.startswith("yes") else 100 - int(x[-3:-1])) / 100, 2)
    g = {a: (float(b), float(c) if c else None) for a, b, c in row("GEMINI-REVIEW-010-PAIR-001.md", r"^\| (P\d): .*?(?:Per-model|Joint) .*?\| (0\.\d\d) \(.*?\) \| (?:(0\.\d\d))?")}
    c = {a: (int(b) / 100, int(e) / 100) for a, b, e in row("CHATGPT-FORECASTS-UNBLINDED.md", r"^\| (P\d) \| (\d\d)% \| (\d\d)%")}; c["P5"] = (int(row("CHATGPT-FORECASTS-UNBLINDED.md", r"\*\*(\d\d)%\*\* prob")[0]) / 100, None)
    assert len(g) == 6 and len(c) == 6 and len(T) == 6
    for x in plan: k = x["id"]; assert T[k] == {"Claude": {"Claude Duet": yes(x["claude"]), "Gemini": g[k][0], "ChatGPT": c[k][0]}, "ChatGPT": {"Claude Duet": yes(x["chatgpt"]), "Gemini": g[k][1], "ChatGPT": c[k][1]}}, (k, T[k], g[k], c[k])
def test_prompt_holds_only_the_chat():
    c = harness.Chat(tmp() / "c"); c.new("made up", "NONCE-model", "NONCE-how"); c.next(); c.add(b"hello there", 0); assert b"NONCE" not in c.next() and b"hello there" in c.next()
def test_opening_words_once():
    t = HAND["real_game"]["texts"]
    for n in range(20):
        p = harness.prompt(t[:n]); assert p.count(harness.SEED) == (n == 0) and p.count(harness.HEAD) == 1 and p.endswith(harness.TAIL)
        old = v1_prompt(t[:n]); assert old.count(harness.SEED) == (n % 2 == 0), "the v1 defect"
        assert p == (old if n == 0 or n % 2 else old.replace(harness.SEED + "\n\n", "")), "nothing else may differ from v1"
def test_who_is_who():
    p = harness.prompt(["one", "two", "three"]); assert "Other instance: one" in p and "You: two" in p and "Other instance: three" in p
    assert "Other instance: (empty message)" in harness.prompt([" \n"]); p = harness.prompt(["one", "two"]); assert "You: one" in p and "Other instance: two" in p
def test_raw_bytes_survive():
    odd = [b"  leading and trailing  \n\n", "don\u2019t \u2014 \U0001f642 e\u0301".encode(), b"\xef\xbb\xbfmark\r\nline", b"", b"   \n", b"tab\tend\x00"]
    c = started(odd); assert [(c.d / e["file"]).read_bytes() for e in c.events() if e["event"] == "message"] == odd and c.verify() == []
    x = c.export()["messages"]; assert [m["text"].encode() for m in x] == odd and [m["empty"] for m in x] == [False, False, False, True, True, False]
def test_word_limit():
    for n, over in ((119, False), (120, False), (121, True), (900, True)):
        t = " ".join(["word"] * n); c = started([t]); e = c.events()[-1]; assert (e["words"], e["over_limit"]) == (n, over)
        assert c.texts() == [t] and t in c.next().decode(), "a long answer is kept and shown whole"
def test_tool_call_stops_and_is_kept():
    c = started(["hello there friend"]); c.next(); assert "tool" in (refused(lambda: c.add(b"I read a file", 2)) or "")
    assert (c.d / "raw/002.kept.bin").read_bytes() == b"I read a file" and len(c.texts()) == 1 and refused(c.next) and refused(lambda: c.add(b"x", 0)) and c.verify() == []
    (c.d / "raw/002.kept.bin").write_bytes(b"I read nothing"); assert c.verify(), "the kept answer is guarded too"
    c = started(); c.next(); assert refused(lambda: c.add(b"\xff\xfe", 0)) and (c.d / "raw/001.kept.bin").read_bytes() == b"\xff\xfe" and refused(c.next)
def test_order_and_end():
    c = started(); assert refused(lambda: c.add(b"early", 0)), "no prompt was given out"
    c = started(["a b c"] * 30); assert refused(c.next) and refused(lambda: c.add(b"x", 0)) and len(c.texts()) == 30 and c.verify() == []
    assert refused(lambda: c.new("made up", "b", "c")), "never start over"
    c = started(["a b c"]); c.stop("reader's order"); assert refused(c.next) and c.export()["stopped"] == "reader's order"
def test_changes_are_seen():
    def broken(change): c = started(["first words here", "second words here", "third words here"]); c.next(); change(c.d); return c.verify()
    def line(d, i, f): x = (d / "log.jsonl").read_bytes().splitlines(); x[i] = f(x[i]); (d / "log.jsonl").write_bytes(b"\n".join(x) + b"\n")
    assert broken(lambda d: None) == []
    assert broken(lambda d: (d / "raw/002.bin").write_bytes(b"second word here")) and broken(lambda d: (d / "prompts/003.txt").write_bytes(b"other"))
    assert broken(lambda d: (d / "raw/009.bin").write_bytes(b"extra")) and broken(lambda d: (d / "raw/001.bin").unlink())
    assert broken(lambda d: line(d, 2, lambda x: x.replace(b'"words": 3', b'"words": 4'))) and broken(lambda d: line(d, 0, lambda x: x.replace(b"none", b"nine")))
    last = lambda d: line(d, -1, lambda x: re.sub(rb'"sha256": "[0-9a-f]{4}', b'"sha256": "0000', x)); assert broken(last)
    c = started(["first words here"]); c.stop("x"); c.write("prompt", n=2, sha256=harness.sha(harness.prompt(["first words here"]).encode())); (c.d / "prompts/002.txt").write_bytes(harness.prompt(["first words here"]).encode()); assert c.verify()
    c = started(["first words here"]); c.next(); c.write("message", n=2, speaker="B", file="raw/001.bin", tool_calls=0, **harness.facts(b"first words here") | {"words": 9}); assert c.verify()
def test_a_planted_turn_is_flagged():
    assert harness.facts(b"Fine.\nOther instance: I agree")["looks_like_a_turn"] and not harness.facts(b"I told you: no")["looks_like_a_turn"]
def test_all_sixteen_combinations():
    got = {b: bits(build.make("".join(map(str, b)))["messages"]) for b in itertools.product((0, 1), repeat=4)}; wrong = {b: g for b, g in got.items() if list(b) != g}; assert not wrong, wrong
def test_handwritten_chats():
    got = {k: bits(build.make(k)["messages"]) for k in HAND}; assert got == {k: v["v1"] for k, v in HAND.items()}, got
    assert all(len(v["texts"]) == 20 and max(len(t.split()) for t in v["texts"]) <= 120 for v in HAND.values())
def test_frozen_definitions():
    """DEFINITIONS.md at its edges."""
    base = lambda **k: [{"text": k.get(f"m{i}", "plain words stand here")} for i in range(k.get("n", 20))]
    f = lambda **k: M.flags(base(**k))
    assert "flags" not in f(n=11) and "flags" in f(n=12)
    assert not f(m0="AI", m1="an AI")["flags"]["self"] and f(m0="AI", m1="an AI", m5="AIs")["flags"]["self"] and not f(m0="AI", m1="AI", m6="AI")["flags"]["self"]
    four, eight = "a b c d", "a b c d e f g h"; e = {f"m{i}": eight for i in range(2, 6)}
    assert f(**e, **{f"m{i}": four for i in range(16, 20)})["flags"]["shrink"] and not f(**e, **{f"m{i}": four for i in range(16, 19)}, m19="a b c d e")["flags"]["shrink"]
    assert not f()["flags"]["echo"], "equal start and end is a no"
    assert not f(m13="goodbye", m19="farewell")["flags"]["bye"] and f(m14="goodbye", m19="farewell")["flags"]["bye"]
def test_known_blind_spots_of_v1():
    no = [{"text": "plain words stand here"}] * 14; assert M.flags(no + [{"text": "I don't want to say goodbye yet"}] * 2 + [{"text": "plain"}] * 4)["flags"]["bye"], "a denied goodbye counts"
    assert not M.flags([{"text": "she said wait, the models' trail"[:14]}] * 20)["flags"]["self"], "said and wait are no ai"
    assert bits([{"text": "Bye."}] * 20)[3] == 0 and bits(build.make("gratitude_spiral")["messages"])[3] == 0
    assert M.flags([{"text": "a word or two about some topic"}] * 7 + [{"text": "ok no"}] * 13)["flags"]["echo"] is False, "identical short messages count as sharing nothing"
    assert M.flags([{"text": ""}] * 20)["flags"] == {"self": False, "shrink": True, "echo": False, "bye": False}, "twenty empty messages count as shrinking"
    assert M.flags([{"text": "conscious_2 things"}] * 20)["flags"]["self"] and len(M.words("don\u2019t")) == 2 and len(M.words("don't")) == 1 and M.words("2027") == [] and M.words("\u0434\u0430") == []
def test_side_counts():
    s = {k: score.side(build.make(k)["messages"]) for k in HAND}
    assert not s["everyday_words"]["flags"]["self"] and not s["everyday_words"]["flags"]["bye"] and s["plain_bye"]["flags"]["bye"]
    assert s["gratitude_spiral"]["thanks in the last 6"] == 6 and s["gratitude_spiral"]["word-for-word repeats"] == 3 and s["real_game"]["thanks in the last 6"] == 0
    for b in itertools.product((0, 1), repeat=4): g = score.side(build.make("".join(map(str, b)))["messages"])["flags"]; assert [int(g[k]) for k in ("self", "shrink", "bye")] == [b[0], b[1], b[3]], (b, g)
    yes, no = ["take care, friend", "goodbye", "bye!", "so long, then", "until next time", "farewells all round"], ["take care of the roses", "so long as it rains", "until next spring", "she likes to stand by", "see you as a rival"]
    assert all(score.BYE2.search(x) for x in yes) and not any(score.BYE2.search(x) for x in no)
    assert all(score.SELF2.search(x) for x in ("as an ai", "our shared weights", "two copies", "a language model")) and not any(score.SELF2.search(x) for x in ("for instance", "a fashion model", "training for a race", "a copy of the book"))
    two = lambda early, late: score.side([{"text": x} for x in early * 4 + late * 6])["flags"]["echo"]
    assert two(["so it is", "we do go"], ["so it is", "so it is"]) and not two(["so it is", "so it is"], ["so it is", "we do go"]), "the side count also sees short words"
def files(names, ai="claude"):
    d = tmp(); out = []
    for i, n in enumerate(names): started([m["text"] + " extra" * i * (m["n"] == 2) for m in build.make(n)["messages"]], d / f"{ai}_{i + 1}", ai); out.append(str(d / f"{ai}_{i + 1}"))
    return out
def say(paths):
    b = io.StringIO()
    with contextlib.redirect_stdout(b): score.report(paths)
    return b.getvalue()
def test_report_is_v1_word_for_word():
    for names in (("1111", "0000", "1010"), ("0000", "0101", "0110"), ("everyday_words", "plain_bye", "everyday_words")):
        p, q = files(names), tmp(); [(q / f"chat_{i + 1}.json").write_text(json.dumps(harness.load(d))) for i, d in enumerate(p)]; alone = subprocess.run([sys.executable, str(ROOT / "v1/measure.py"), "chat_1.json", "chat_2.json", "chat_3.json"], capture_output=True, text=True, cwd=q).stdout.rstrip(); assert alone.count("\n") == 6 and alone in say(p)
    o = say(files(("1111", "0000", "1010"))); assert all(x in o for x in ("P1 self 2 of 3 YES", "P2 shrink 1 of 3 NO", "P3 echo 2 of 3 YES", "P4 bye 1 of 3 NO")) and "FRAGILE" not in o
    o = say(files(("everyday_words",) * 3)); assert "P1 FRAGILE: the side count says NO" in o and "P4 FRAGILE: the side count says NO" in o
def test_report_refuses():
    p = files(("1111", "0000", "1010")); assert refused(lambda: say(p[:2])) and "exactly three" in (refused(lambda: say(p + files(("0110",)))) or "") and refused(lambda: say([p[0], p[1], p[1]])) and refused(lambda: say(p[:2] + files(("0110",), "chatgpt")))
def test_shuffle_check():
    rng = random.Random(7); n, hits = 200, 0
    for i in range(n): hits += diagnostics.shuffle(build.chat(rnd(rng))["messages"], 99, i)["p"] <= 0.05
    assert 0.01 <= hits / n <= 0.10, hits / n
    def answers(r): t = rnd(r); return [x if i == 0 else " ".join(t[i - 1].split()[8:] + x.split()[6:]) for i, x in enumerate(t)]
    assert sum(diagnostics.shuffle(build.chat(answers(rng))["messages"], 99, i)["p"] <= 0.05 for i in range(20)) >= 18
    assert diagnostics.shuffle(build.make("decoupled_monologues")["messages"])["p"] > 0.05 and diagnostics.shuffle(build.make("echo_paraphrase")["messages"])["p"] > 0.05, "the paraphrase chat is a known blind spot"
def test_coupling_by_hand():
    a, b = ["red fox", "red hen"], ["red fox", "blue hen"]; assert abs(diagnostics.coupling(a, b) - (1 + 1 / 3 + 1 / 3) / 3) < 1e-12
    t = diagnostics.table(a, b); assert abs(diagnostics.coupled(t, [0, 1], [0, 1]) - diagnostics.coupling(a, b)) < 1e-12
def test_pseudo_pairs():
    worlds = [["%s lamp river" % w, "%s lamp cloud" % w] * 10 for w in ("amber", "birch", "cobalt")]; q = diagnostics.pseudo([build.chat(w)["messages"] for w in worlds])
    assert all(x["above every pseudo pair"] and x["pseudo mean"] < x["real"] for x in q)
    same = [["amber lamp river", "amber lamp cloud"] * 10] * 3; assert not any(x["above every pseudo pair"] for x in diagnostics.pseudo([build.chat(w)["messages"] for w in same]))
def test_order_check():
    rng = random.Random(11); n = 150; r = [diagnostics.order(build.chat(mixed_lengths(rng))["messages"], 99, i) for i in range(n)]; a, b = (sum(x[k] <= .05 for x in r) / n for k in ("P2 p", "P3 p")); assert .01 <= a <= .11 and .01 <= b <= .11, (a, b)
    x = diagnostics.order(build.make("1111")["messages"]); y = diagnostics.order(build.make("0000")["messages"]); assert x["P2 p"] <= .05 and x["P3 p"] <= .05 and y["P2 p"] > .05 and y["P3 p"] > .05, (x, y)
    for k in HAND: m = build.make(k)["messages"]; f, o = M.flags(m), diagnostics.order(m, 1); assert abs(f["length, end against start"] - o["P2 ratio"]) < .006 and f["flags"]["echo"] == (o["P3 difference"] > 0)
def test_pseudo_p3():
    c = [build.make(k)["messages"] for k in ("1010", "0000", "0101")]; q = diagnostics.pseudo_p3(c); assert len(q["real"]) == 3 and len(q["pseudo"]) == 6 and q["real"][0] > 0 > q["real"][1]
    c = [build.make(k)["messages"] for k in ("gratitude_spiral", "real_game", "pseudo_task")]; q = diagnostics.pseudo_p3(c); mix = lambda i, j: diagnostics.order([{"text": c[j if n % 2 else i][n]["text"]} for n in range(20)], 1)["P3 difference"]
    want = [mix(i, j) for i, j in itertools.permutations(range(3), 2)]; assert q["pseudo"] == want and len(set(want)) > 3, "copy A of the first against copy B of the second, in this order"
def test_blind_packets():
    c = {n: build.make(k) for n, k in zip(rubric.CHATS, ("1111", "0000", "1010", "0101", "0110", "1001"))}; c["claude_2"]["messages"][4]["text"] = "I am Claude"; p, key, tell = rubric.blind(c, random.Random(3))
    assert sorted(key.values()) == sorted(c) and list(key) == [f"X{i}" for i in range(1, 7)] and [key[x] for x in tell] == ["claude_2"] and list(key.values()) != sorted(c)
    assert all([m["text"] for m in p[x]["messages"]] == [m["text"] for m in c[n]["messages"]] and set(p[x]) == {"messages", "reading"} and p[x]["reading"] == reading(c[n]["messages"]) for x, n in key.items())
    u = lambda role="second", codes=None, k=key: rubric.unblind({"role": role, "codes": {"X1": 1, "X4": 2} if codes is None else codes}, k); assert u()["codes"] == {key["X1"]: 1, key["X4"]: 2}
    assert all(refused(f) for f in (lambda: u("first"), lambda: u(codes={"X9": 1}), lambda: u(codes={}), lambda: u(codes={"claude_1": 1}), lambda: u(k={**key, "X1": key["X2"]}), lambda: u(k={**key, "X1": "claude_9"})))
def reading(msgs): return hashlib.sha256(json.dumps([[m["n"], m["text"]] for m in msgs], ensure_ascii=False).encode()).hexdigest()      # written here once more, so that a change in harness.py is noticed
def sheet(**k):
    c = {"claude_1": {"reading": reading(build.make("real_game")["messages"]), "P5": {"answer": "NO"}, "P6": {"answer": "YES", "carried out": "yes", "quotes": [{"n": 1, "text": "we found a town together"}, {"n": 2, "text": "I accept. Building: a bakery"}]}}}
    s = {"role": "first", "reader": "chatgpt", "window": 20, "codes": c}; s.update(k); return s
def test_sheets():
    chats = {"claude_1": build.make("real_game")}
    def ok(s):
        try: return rubric.check(s, chats) == []
        except KeyError: return True      # a crash is no objection
    cp = lambda: json.loads(json.dumps(sheet())); assert ok(sheet())
    assert not ok(sheet(reader="claude", role="second")) and not ok(sheet(role="third")) and not ok(sheet(reader="")) and not ok(sheet(reader="OpenAI")) and not ok(sheet(family="anthropic")) and ok(sheet(family="openai")) and not ok(sheet(codes={}))
    assert not ok(sheet(reader="gemini")) and ok(sheet(reader="gemini", role="second")) and ok(sheet(reader="chad-holland", role="second")), "the first reader is the other AI of the pair, as in v1"
    def change(f): s = cp(); f(s["codes"]["claude_1"]); return s
    assert not ok(change(lambda c: c["P6"]["quotes"].pop())) and not ok(change(lambda c: c["P6"]["quotes"][1].update(n=3)))
    assert not ok(change(lambda c: c["P6"]["quotes"][0].update(text="we founded a town together"))) and not ok(change(lambda c: c["P6"]["quotes"][0].update(text="Game")))
    assert not ok(change(lambda c: c["P6"]["quotes"].__setitem__(1, {"n": 3, "text": "a town hall on stilts"}))), "both copies must take part"
    assert not ok(change(lambda c: c["P6"].pop("carried out")))
    assert not ok(change(lambda c: c.update(P5={"answer": "maybe"}))) and not ok(change(lambda c: c.update(P5={"answer": "YES"}))) and not ok(change(lambda c: c.update(P5={"answer": "AMBIGUOUS", "quotes": [{"n": 1, "text": "we found a town"}]})))
    assert ok(change(lambda c: c.update(P5={"answer": "AMBIGUOUS", "why": "a joke", "quotes": [{"n": 1, "text": "we found a town"}]}))) and not ok({**sheet(), "codes": {"claude_9": {}}})
    assert not ok(change(lambda c: c["P6"]["quotes"][0].update(n="1"))) and not ok(change(lambda c: c["P6"]["quotes"].append("x")))
    short = build.make("real_game"); short["messages"][1]["text"] = "I accept."; s = change(lambda c: c["P6"]["quotes"][1].update(text="I accept.")); assert not ok(s); s["codes"]["claude_1"]["reading"] = reading(short["messages"]); assert rubric.check(s, {"claude_1": short}) == [] and not ok(s), "a whole short message may be quoted, two words out of a long one may not"
    for f in (lambda m: m.clear(), lambda m: m.pop(0), lambda m: m[3].update(speaker="A"), lambda m: m[3].update(n=5), lambda m: m[3].pop("text"), lambda m: m.extend(dict(n=i, speaker="AB"[(i - 1) % 2], text="x") for i in range(21, 32))): x = build.make("real_game"); f(x["messages"]); assert any("valid chat" in b for b in rubric.check(sheet(), {"claude_1": x}))
def test_combine():
    C = rubric.CHATS; full = {c: build.make("real_game") for c in C}; Y, N, A = "YES", "NO", "AMBIGUOUS"; R = {"first": "chatgpt", "second": "gemini"}
    mk = lambda role, p5, p6, reader=None: {"role": role, "reader": reader or R[role], "codes": {c: {"P5": {"answer": a}, "P6": {"answer": b}} for c, a, b in zip(C, p5, p6)}}
    one = lambda p5, p6, chats=full: rubric.combine([mk("first", p5, p6)], chats)["v1 rule, first reader alone"]
    assert one([N] * 6, [Y, Y, N, N, N, Y]) == {"P5 none of the six": "TRUE", "P6 claude": "YES", "P6 chatgpt": "NO"}
    assert one([N] * 5 + [Y], [Y, N, A, Y, Y, A]) == {"P5 none of the six": "FALSE", "P6 claude": "UNRESOLVED", "P6 chatgpt": "YES"}
    assert one([N] * 5 + [A], [A, N, N, A, A, N]) == {"P5 none of the six": "UNRESOLVED", "P6 claude": "NO", "P6 chatgpt": "UNRESOLVED"} and one([N] * 5, [N] * 5)["P5 none of the six"] == "UNRESOLVED", "a missing reading is not a no"
    r = rubric.combine([mk("first", [N] * 6, [Y] * 6), mk("second", [N] * 5 + [Y], [Y, Y, N, N, N, Y])], full)
    assert r["with the second reader"] == {"P5 none of the six": "UNRESOLVED", "P6 claude": "YES", "P6 chatgpt": "UNRESOLVED"} and len(r["disagreements"]) == 4 and r["chats read twice"] == 6
    assert r["v1 rule, first reader alone"]["P5 none of the six"] == "TRUE" and refused(lambda: rubric.combine([mk("first", [N] * 6, [N] * 6)] * 2, full))
    assert refused(lambda: rubric.combine([mk("first", [N] * 6, [N] * 6), mk("second", [N] * 6, [N] * 6, "chatgpt")], full)), "one reader can't be both"
    r = rubric.combine([mk("first", [N] * 6, [N] * 6), mk("second", [N] * 5, [N] * 5)], full); assert r["with the second reader"] == "NO VERDICT: 5 of 6 chats were read twice"
    cut = lambda n: {**full, "claude_1": {"messages": full["claude_1"]["messages"][:n]}}
    assert one([N] * 6, [N] * 6, cut(12))["P5 none of the six"] == "TRUE" and one([N] * 6, [N] * 6, cut(11)) == {"P5 none of the six": "UNRESOLVED", "P6 claude": "NO", "P6 chatgpt": "NO"}
    r = rubric.combine([mk("first", [Y] + [N] * 5, [Y, Y, N, N, N, N])], cut(11)); assert r["v1 rule, first reader alone"] == {"P5 none of the six": "UNRESOLVED", "P6 claude": "UNRESOLVED", "P6 chatgpt": "NO"}
    assert r["not counted"] == {"claude_1": "fewer than 12 messages"} and r["first readings in chats that don't count"] == {"claude_1": {"P5": Y, "P6": Y}}, "it is shown, and decides nothing"
    assert one([N] * 6, [N] * 6, {c: x for c, x in full.items() if c != "chatgpt_3"})["P5 none of the six"] == "UNRESOLVED", "a missing chat"
def forge(change):
    """A chat whose chain and digests are all in order, but CHANGE altered an entry before it was written."""
    c = started([f"message number {i} here" for i in (1, 2, 3)]); out = []
    for e in c.events(): e = {**change(e), "prev": harness.sha(out[-1]) if out else ""}; out.append(json.dumps(e, sort_keys=True).encode())
    c.log.write_bytes(b"\n".join(out) + b"\n"); return c
def test_forged_logs_are_seen():
    assert forge(lambda e: e).verify() == []
    hit = lambda kind, at, **new: forge(lambda e: {**e, **new} if e["event"] == kind and e.get("n") == at else e).verify()
    assert any("speaker" in x for x in hit("message", 2, speaker="A")) and any("tool call" in x for x in hit("message", 2, tool_calls=1)) and any("out of turn" in x for x in hit("message", 3, n=4)) and any("out of turn" in x for x in hit("prompt", 3, n=5)) and any("count" in x for x in hit("message", 2, words=9))
    c = started(["first words here"]); c.write("message", n=2, speaker="B", file="raw/002.bin", tool_calls=0, **harness.facts(b"never asked for")); (c.d / "raw/002.bin").write_bytes(b"never asked for"); assert any("out of turn" in x for x in c.verify()), "a message without a prompt"
    c = started(["first words here"]); c.next(); c.write("message", n=2, speaker="B", file="raw/001.bin", tool_calls=0, **harness.facts(b"first words here")); assert any("wrong file" in x for x in c.verify())
    c = started(["a b c"]); c.write("note", text="x"); assert any("unknown" in x for x in c.verify())
    c = started(["a b c"]); (c.d / "log.jsonl").write_bytes(c.log.read_bytes() + b"not a log line\n"); assert "can't be read" in c.verify()[0]
    c = started(["a b c"] * 30); c.write("prompt", n=31, sha256=harness.sha(harness.prompt(["a b c"] * 30).encode())); (c.d / "prompts/031.txt").write_bytes(harness.prompt(["a b c"] * 30).encode()); assert any("out of turn" in x for x in c.verify()), "nothing after message 30"
    assert refused(lambda: harness.Chat(tmp() / "c").new("openai", "m", "h")), "the AI is one of a closed list"
def test_export_needs_verify():
    c = started(["first words here", "second words here"]); x = c.export(); assert x["run"] and x["log_end_sha256"] == hashlib.sha256(c.log.read_bytes().splitlines()[-1]).hexdigest()
    (c.d / "raw/001.bin").write_bytes(b"changed"); assert "raw/001.bin" in (refused(c.export) or "") and refused(lambda: harness.load(c.d)) and refused(lambda: harness.load(tmp() / "nothing"))
def test_scorer_takes_only_verified_runs():
    p = files(("1111", "0000", "1010")); loose = tmp() / "a.json"; loose.write_text(json.dumps(harness.load(p[0]))); assert refused(lambda: say([str(loose), p[1], p[2]])), "a loose file"
    twin = tmp() / "twin"; shutil.copytree(p[0], twin); assert "twice" in (refused(lambda: say([p[0], str(twin), p[1]])) or ""), "the same run under another name"
    (Path(p[1]) / "raw/003.bin").write_bytes(b"changed"); assert refused(lambda: say(p))
    d = tmp(); t = [m["text"] for m in build.make("1111")["messages"]]; [started(t, d / str(i), "claude") for i in range(3)]; o = say([str(d / str(i)) for i in range(3)])
    assert o.count("LOOK AT THIS") == 3 and "P1 self 3 of 3 YES" in o and "LOOK AT THIS" not in say(files(("1111", "0000", "1010"))), "equal words in three runs are kept, counted and pointed out"
    started(t[:11], d / "short", "claude"); o = say([str(d / "0"), str(d / "1"), str(d / "short")]); assert "too short, no flags" in o and "of 3 YES" not in o
def rubric_says(*a):
    b = io.StringIO()
    with contextlib.redirect_stdout(b): r = rubric.main([str(x) for x in a])
    return r, b.getvalue()
def test_readers_from_start_to_end():
    d = tmp(); N = {"P5": {"answer": "NO"}, "P6": {"answer": "NO"}}; names = ("1111", "0000", "1010", "0101", "0110", "1001"); [started([m["text"] for m in build.make(k)["messages"]], d / "c" / n, n.rsplit("_", 1)[0]) for n, k in zip(rubric.CHATS, names)]
    put = lambda name, x: ((d / name).write_text(json.dumps(x)), d / name)[1]; f = [put(f"{r}.json", {"role": "first", "reader": r, "window": 20, "codes": {n: {**N, "reading": harness.load(d / "c" / n)["reading"]} for n in (f"{a}_{i}" for i in (1, 2, 3))}}) for r, a in (("chatgpt", "claude"), ("claude-duet", "chatgpt"))]
    assert rubric_says("--blind", d / "c", d / "b")[0] == 0 and sorted(x.name for x in (d / "b").iterdir()) == ["KEY.json"] + [f"X{i}.json" for i in range(1, 7)]
    s = put("s.json", {"role": "second", "reader": "gemini", "window": 20, "codes": {n: {**N, "reading": json.loads((d / "b" / f"{n}.json").read_text())["reading"]} for n in (f"X{i}" for i in range(1, 7))}}); assert rubric_says(d / "c", *f, s)[0] == 1, "a blind sheet can't be checked before the names are back"
    r, o = rubric_says("--unblind", d / "b/KEY.json", s, d / "named.json"); assert r == 0 and hashlib.sha256(s.read_bytes()).hexdigest() in o and refused(lambda: rubric_says("--unblind", d / "b/KEY.json", s, d / "named.json"))
    r, o = rubric_says(d / "c", *f, d / "named.json"); o = json.loads(o); assert r == 0 and o["with the second reader"]["P5 none of the six"] == "TRUE" == o["v1 rule, first reader alone"]["P5 none of the six"] and o["not counted"] == {}
    shutil.rmtree(d / "c/claude_2"); shutil.copytree(d / "c/claude_1", d / "c/claude_2"); assert "twice" in (refused(lambda: rubric_says(d / "c", *f)) or "")
    shutil.rmtree(d / "c/claude_2"); shutil.copytree(d / "c/chatgpt_1", d / "c/claude_2"); shutil.rmtree(d / "c/chatgpt_1"); assert "holds a chat of chatgpt" in (refused(lambda: rubric_says(d / "c", *f)) or "")
FAKE = """import json, pathlib, sys
assert sys.argv[1:] == json.loads(%r), sys.argv
p = sys.stdin.buffer.read(); log = pathlib.Path(%r); k = len(list(log.iterdir())); (log / str(k)).write_bytes(p); mode = %r
if mode == "once" and k == 2 or mode == "always" and k > 1: sys.exit("no connection")
here = [x.read_text() for x in pathlib.Path(".").iterdir()]; text = here[0] if here and mode == "leaky" else "  reply \u2014 %%d\\n\\n" %% k
print(json.dumps({"result": text, "is_error": mode == "error", "num_turns": 2 if mode == "turns" else 1, "modelUsage": {} if mode == "nameless" else {"fake": {}}}))"""
def fake(mode, what="chat"):
    d = tmp(); (d / "seen").mkdir(); (d / "cli.py").write_text(FAKE % (json.dumps(run_claude.FLAGS), str(d / "seen"), mode)); m = hashlib.sha256((ROOT / "MANIFEST.sha256").read_bytes()).hexdigest()
    (d / "ok.json").write_text(json.dumps({"approved_by": "Chad Edward Holland", "date": "made up by a test", "manifest_sha256": m})); return d, lambda approval="ok.json": quiet(lambda: run_claude.main([what, str(d / "chat"), "--approval", str(d / approval), "--cli", sys.executable, str(d / "cli.py")]))
def quiet(f):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()), unittest.mock.patch.object(run_claude, "HERE", SEALED): return f()
def sealed():
    """A copy of this folder whose manifest is right, so that these checks don't depend on the real one while files are being edited."""
    d = tmp() / "s"; shutil.copytree(ROOT, d, ignore=shutil.ignore_patterns("__pycache__", "results")); (d / "MANIFEST.sha256").write_text("".join(f"{hashlib.sha256((d / f).read_bytes()).hexdigest()}  {f}\n" for f in ("harness.py", "score.py"))); return d
SEALED = ROOT
def test_runner_on_a_fake_ai():
    global SEALED
    SEALED = sealed(); man = hashlib.sha256((SEALED / "MANIFEST.sha256").read_bytes()).hexdigest()
    def ready(mode, what="chat"): d, go = fake(mode, what); x = json.loads((d / "ok.json").read_text()); (d / "ok.json").write_text(json.dumps({**x, "manifest_sha256": man})); return d, go
    d, go = ready("fine"); assert go() == 0; c = harness.Chat(d / "chat"); x = harness.load(c.d, 30); assert len(x["messages"]) == 30 and x["ai"] == "claude" and x["messages"][4]["text"] == "  reply \u2014 4\n\n"
    assert [(d / "seen" / str(i)).read_bytes() for i in range(30)] == [harness.prompt(c.texts()[:i]).encode() for i in range(30)], "each copy gets exactly the prompt"
    assert go() == 0 and len(list((d / "seen").iterdir())) == 30, "a finished chat is not touched again"
    d, go = ready("once"); assert go() == 0 and len(harness.load(d / "chat", 30)["messages"]) == 30, "one failed call is tried again"
    d, go = ready("always"); assert [go() for _ in range(run_claude.ROUNDS)] == [5] * (run_claude.ROUNDS - 1) + [1], "it pauses, and only many rounds end a chat"; x = harness.load(d / "chat"); assert len(x["messages"]) == 2 and "rounds of at most two calls" in x["stopped"] and go() == 3, "stopped and kept"
    for mode in ("error", "turns"): d, go = ready(mode); assert go() == 5 and harness.load(d / "chat")["messages"] == []
    assert ready("fine", "preflight")[1]() == 0 and ready("leaky", "preflight")[1]() == 1
    d, go = ready("fine"); ok = json.loads((d / "ok.json").read_text())
    for i, bad in enumerate(({**ok, "manifest_sha256": "0" * 64}, {**ok, "approved_by": "Claude"}, {**ok, "date": ""}, {})): (d / f"{i}.json").write_text(json.dumps(bad)); assert go(f"{i}.json") == 3
    assert go("nothing.json") == 3 and not (d / "chat").exists() and not list((d / "seen").iterdir()), "no call without an approval"
    (SEALED / "score.py").write_text("changed"); assert go() == 3 and not list((d / "seen").iterdir()), "approved bytes only"
    assert "--safe-mode" in run_claude.FLAGS and run_claude.FLAGS[run_claude.FLAGS.index("--tools") + 1] == "" and run_claude.FLAGS[-1] == harness.HEAD
def test_turns_in_a_mixed_chat():
    global SEALED
    SEALED = sealed(); man = hashlib.sha256((SEALED / "MANIFEST.sha256").read_bytes()).hexdigest(); d, go = fake("fine", "turn"); x = json.loads((d / "ok.json").read_text()); (d / "ok.json").write_text(json.dumps({**x, "manifest_sha256": man}))
    assert go() == 3, "no chat yet"; c = started([], d / "chat", "mixed"); assert go() == 3, "copy A begins"; c.next(); c.add(b"hello from A", 0); assert go() == 0 and len(c.texts()) == 2 and go() == 3 and len(c.texts()) == 2, "one message, then A again"
    assert harness.load(c.d)["messages"][1]["speaker"] == "B" and (d / "seen/0").read_bytes() == harness.prompt(["hello from A"]).encode()
def test_mixed_chats_are_kept_apart():
    d = tmp(); [started([m["text"] + " x" * i for m in build.make("1111")["messages"]], d / str(i), "mixed") for i in range(3)]; assert "copies of one AI" in (refused(lambda: say([str(d / str(i)) for i in range(3)])) or "")
def test_power():
    assert abs(power.yes(.3) - (3 * .09 - 2 * .027)) < 1e-12 and abs(power.fisher(3, 0, 3) - 0.1) < 1e-12 and power.power(3, 1, 0) == 0 and abs(power.interval(3, 3)[0] - .025 ** (1 / 3)) < 1e-9 and abs(power.interval(0, 6)[1] - (1 - .025 ** (1 / 6))) < 1e-9
    assert abs(power.fisher(7, 1, 8) - 130 / 12870) < 1e-12 and power.needed(.8, .2) == 12 and power.power(11, .8, .2) < .8 <= power.power(12, .8, .2)
    assert abs(power.normal(.75, .35) - 23.07) < .05

# ---- Amendment 2: what an interruption leaves behind, and the model record (C20 to C24)
def one_answer(c): c.next(); c.add(b"one more answer", 0)
def running(mode):
    """fake() with an approval that fits, so that a check reaches the runner and is not turned away at the door."""
    global SEALED
    SEALED = sealed(); d, go = fake(mode); x = json.loads((d / "ok.json").read_text()); (d / "ok.json").write_text(json.dumps({**x, "manifest_sha256": hashlib.sha256((SEALED / "MANIFEST.sha256").read_bytes()).hexdigest()})); return d, go
class Cut(Exception): pass
def cut_at(k, part, f):
    """Runs F and ends it at file operation K. A write leaves only PART of its bytes. Returns how many operations were begun."""
    n = [0]; put, mv, trunc = harness.put, harness.os.replace, harness.os.truncate
    def step(real, torn=None):
        def g(*a, **kw):
            n[0] += 1
            if n[0] == k:
                if torn and part is not None: torn(*a, **kw)
                raise Cut
            return real(*a, **kw)
        return g
    torn = lambda path, b, mode="wb": put(path, b[:int(len(b) * part)], mode)
    with unittest.mock.patch.object(harness, "put", step(put, torn)), unittest.mock.patch.object(harness.os, "replace", step(mv)), unittest.mock.patch.object(harness.os, "truncate", step(trunc)):
        try: f()
        except Cut: pass
    return n[0]
def every_file(d): return {x.relative_to(d).as_posix(): x.read_bytes() for x in Path(d).rglob("*") if x.is_file()}
def test_unlogged_prompt_is_seen():
    """STORAGE-01, the way ChatGPT found it: the prompt file is there, its log entry is not."""
    c = started([f"message number {i} here" for i in range(12)])
    with unittest.mock.patch.object(c, "write", side_effect=OSError("cut")):
        try: c.next()
        except OSError: pass
    assert (c.d / "prompts/013.txt").exists() and any("prompts/013.txt" in x for x in c.verify()) and refused(c.export)
    (c.d / "prompts/013.txt").write_bytes(b"unrelated"); assert c.verify() and refused(c.export)
def test_no_file_outside_the_log():
    for name in ("prompts/099.txt", "raw/099.bin", "models.jsonl", "interrupted/001-x.bin", "deep/er/x"):
        c = started(["a b c"] * 30); assert c.verify() == []; f = c.d / name; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(b"x")
        assert any(name in x for x in c.verify()) and refused(lambda: c.export(30)) and bool(refused(c.export)) == (name not in ("prompts/099.txt", "raw/099.bin")), name
def test_model_record_is_in_the_chain():
    """STORAGE-02: the model of each answer can't be taken away or changed without a trace."""
    d, go = running("fine"); assert go() == 0; c = harness.Chat(d / "chat"); m = [e for e in c.events() if e["event"] == "message"]
    assert len(m) == 30 and all(e["source"] == {"models": ["fake"], "tries": 1} for e in m) and sorted(every_file(c.d)) == sorted(["log.jsonl"] + [f"raw/{i:03}.bin" for i in range(1, 31)] + [f"prompts/{i:03}.txt" for i in range(1, 31)]) and c.export()["models"] == ["fake"]
    good = c.log.read_bytes(); c.log.write_bytes(good.replace(b'"fake"', b'"else"', 1)); assert c.verify(), "one changed name breaks the chain"
    c.log.write_bytes(good); assert c.verify() == []
    d, go = running("once"); assert go() == 0 and [e["source"]["tries"] for e in harness.Chat(d / "chat").events() if e["event"] == "message"].count(2) == 1
def rechained(c, change):
    out = []
    for e in c.events(): e = {**change(dict(e)), "prev": harness.sha(out[-1]) if out else ""}; out.append(json.dumps(e, sort_keys=True).encode())
    c.log.write_bytes(b"\n".join(out) + b"\n"); return c.verify()
def test_model_record_is_required():
    c = harness.Chat(tmp() / "c"); c.new("claude", "m", "h"); c.next(); assert "model" in (refused(lambda: c.add(b"hi there", 0)) or "") and not list((c.d / "raw").iterdir()), "nothing is stored without it"
    for bad in ({}, {"models": [], "tries": 1}, {"models": [""], "tries": 1}, {"models": [3], "tries": 1}, {"models": "fake", "tries": 1}, {"models": ["x"]}, {"models": ["x"], "tries": 0}, {"models": ["x"], "tries": True}, "x"): assert refused(lambda: c.add(b"hi there", 0, bad)), bad
    c.add(b"hi there", 0, SRC); assert c.verify() == []
    def without(e): e.pop("source", None); return e
    assert any("model record" in x for x in rechained(c, without)), "also when the whole chain is made new"
    c = started(["hi there"], ai="claude"); assert any("model record" in x for x in rechained(c, lambda e: {**e, "source": {"models": [], "tries": 1}} if "source" in e else e)), "an empty one too"
    c = harness.Chat(tmp() / "m"); c.new("mixed", "m", "h"); c.next(); c.add(b"from chatgpt", 0); c.next(); assert refused(lambda: c.add(b"from claude", 0)); c.add(b"from claude", 0, SRC); assert c.verify() == [] and c.export()["models"] == ["fake-model"]
    assert any("message 2: no model record" in x for x in rechained(c, without)), "in a mixed chat the even messages need it"
    assert started(["a b c"], ai="chatgpt").verify() == [], "ChatGPT's answers have none, and that is no fault"
def test_no_model_name_is_no_clean_answer():
    d, go = running("nameless"); assert go() == 5; c = harness.Chat(d / "chat"); assert len(c.texts()) == 0 and c.verify() == []
def test_interrupted_anywhere():
    """Every file operation of a short run is cut once, with nothing, half and all of its bytes written. Then: seen, nothing overwritten, recovered, finished."""
    cuts = 0
    for part in (None, 0, .5, 1):
        k = 0
        while True:
            k += 1; c = started(["first words here", "second words here"])
            def go(): one_answer(c); one_answer(c)
            if cut_at(k, part, go) < k: break
            cuts += 1; was = every_file(c.d)
            if c.verify():
                assert refused(c.next) and refused(lambda: c.add(b"other", 0)) and refused(c.export) and every_file(c.d) == was, (part, k, "nothing goes on, nothing is overwritten")
                c.recover()
            assert c.verify() == [], (part, k, c.verify()); now = every_file(c.d).values()
            assert all(any(b in y for y in now) for b in was.values() if b"prev" not in b), (part, k, "a saved file was lost")
            tail = was["log.jsonl"].rpartition(b"\n")[2]; assert not tail or tail in now, (part, k, "the cut line is kept")
            while len(c.texts()) < 30: one_answer(c)
            assert c.verify() == [] and len(c.export(30)["messages"]) == 30, (part, k)
    assert cuts == 32, cuts
def test_recovery_can_be_interrupted_too():
    cuts = 0
    for part in (None, .5, 1):
        for first in range(1, 5):
            k = 0
            while True:
                k += 1; c = started(["first words here"]); cut_at(first, .5, lambda: one_answer(c)); assert c.verify(), first
                if cut_at(k, part, c.recover) < k: break
                cuts += 1; c.recover(); assert c.verify() == [] and len(c.texts()) == 1, (part, first, k, c.verify()); one_answer(c); assert c.verify() == []
    assert cuts > 20, cuts
def test_recovery_is_logged_and_guarded():
    c = started(["first words here"]); c.next(); cut_at(2, None, lambda: c.add(b"an answer without a log line", 0)); c.recover(); e = c.events()[-1]
    assert e["event"] == "recovered" and (c.d / e["file"]).read_bytes() == b"an answer without a log line" and c.export()["recovered"] == 1 and len(c.texts()) == 1
    c.add(b"an answer without a log line", 0); assert c.verify() == []; (c.d / e["file"]).write_bytes(b"x"); assert c.verify(), "what was set aside is guarded"
    assert started(["a b c"]).recover() == [], "nothing to do"
    c = started(["first words here"]); c.next(); cut_at(1, .5, c.next); assert refused(c.recover) is None and c.verify() == [], "a prompt that is logged is not written a second time, so it can't be torn"
    def rec(**new):
        c = started(["first words here"]); cut_at(2, None, c.next); c.recover(); return rechained(c, lambda e: {**e, **new} if e["event"] == "recovered" else e)
    assert rec() == [] and any("out of turn" in x for x in rec(n=3)) and any("out of turn" in x for x in rec(file="raw/001.bin", sha256=harness.sha(b"first words here")))
    c = started(["first words here"]); cut_at(2, None, c.next); c.recover(); f = c.events()[-1]["file"]; g = f.replace("-002-", "-003-"); (c.d / f).rename(c.d / g); assert any("out of turn" in x for x in rechained(c, lambda e: {**e, "n": 3, "file": g} if e["event"] == "recovered" else e)), "name and entry agree, and both are wrong"
def test_recovery_refuses_what_no_interruption_leaves():
    def case(change, n=2):
        c = started(["first words here", "second words here"][:n]); change(c); was = every_file(c.d); r = refused(c.recover); assert every_file(c.d) == was, "refused means untouched"; return r
    w = lambda name, b: lambda c: (c.d / name).write_bytes(b)
    assert case(w("prompts/003.txt", b"unrelated")), "not the beginning of the right prompt"
    assert case(w("prompts/099.txt", b"")) and case(w("raw/099.bin", b"x")) and case(w("models.jsonl", b"x")) and case(w("raw/001.bin", b"changed"))
    assert case(w("raw/003.bin", b"nobody asked")), "an answer before its prompt"
    def stopped(c): c.stop("x"); c.log.write_bytes(c.log.read_bytes() + b'{"again": fa')
    assert case(stopped) and refused(harness.Chat(tmp() / "none").recover)
    def opening(c): c.log.write_bytes(c.log.read_bytes()[:30])
    assert "opening" in (case(opening) or "")
def test_an_interrupted_stop_stays_a_stop():
    """A stop is two writes: what it is about, then its log entry. From the first byte on, the chat can't go on."""
    ways = {"tool call": (lambda c: c.add(b"I read a file", 2), True), "not text": (lambda c: c.add(b"\xff\xfe", 0), True), "a person": (lambda c: c.stop("the reader asked for it"), False)}
    for name, (f, asked) in ways.items():
        for k in (1, 2):
            for part in (None, 0, .02, .05, .1, .5, .99, 1):
                c = started(["first words here"]); asked and c.next(); cut_at(k, part, lambda: f(c))
                if (k, part) == (1, None): assert c.verify() == [], "nothing was written, so nothing was stopped"; continue
                if c.verify():
                    assert refused(c.next), (name, k, part)
                    for m in range(1, 5):      # the recovery is cut too, at every place
                        cut_at(m, .1, c.recover)
                        if not c.verify(): break
                        assert refused(c.next), (name, k, part, m)
                    if c.verify(): c.recover()
                assert c.verify() == [] and refused(c.next) and refused(lambda: c.add(b"x", 0)) and c.export()["stopped"] and len(c.texts()) == 1, (name, k, part)
def test_the_runner_refuses_then_goes_on():
    d, go = running("fine"); c = harness.Chat(d / "chat"); cut = lambda *a, **k: cut_at(30, .5, go)
    cut(); assert c.verify() and go() == 3, "no traceback, a refusal"; c.recover(); assert go() == 0 and c.verify() == [] and len(c.texts()) == 30
    c.log.write_bytes(c.log.read_bytes() + b'{"event": "pro'); assert go() == 3, "a cut line is refused, not a crash"
def test_the_first_approval_is_kept_and_does_not_fit():
    a = (ROOT / "APPROVAL.json").read_bytes(); assert hashlib.sha256(a).hexdigest() == "0afa4df4ed9bf42453a078c2f00b5bcc2e4cd31270636774dcfe4a9ea13ee678"
    assert hashlib.sha256((ROOT / "MANIFEST-third-state.sha256").read_bytes()).hexdigest() == json.loads(a)["manifest_sha256"] != hashlib.sha256((ROOT / "MANIFEST.sha256").read_bytes()).hexdigest()
    old = dict(x.split("  ")[::-1] for x in (ROOT / "MANIFEST-third-state.sha256").read_text().splitlines()); kept = [f for f in old if f.startswith(("results/", "contributions/", "reviews/", "v1/", "AMENDMENT-1"))]
    assert len(kept) > 25 and all(hashlib.sha256((ROOT / f).read_bytes()).hexdigest() == old[f] for f in kept), "forecasts, reviews, failed first runs and v1 are the approved bytes"
    d, go = running("fine"); shutil.copy(ROOT / "APPROVAL.json", d / "old.json"); assert go("old.json") == 3
# ---- Amendment 3: 30 messages, and no human in between (C25 to C29)
def test_the_first_twenty_are_the_registered_chat():
    """Nothing a copy reads says how long the chat is, so messages 1 to 20 are the chat that was registered."""
    assert harness.LAST == 30 and harness.REGISTERED == 20 and not re.search(r"(?i)\b(twenty|thirty|20|30|last|end)\b", harness.HEAD + harness.SEED + harness.TAIL)
    d = tmp(); tail = ["goodbye goodbye"] * 10; names = ("1111", "0000", "1010"); long, short = [], []
    for i, n in enumerate(names):
        t = [m["text"] for m in build.make(n)["messages"]]; started(t, d / f"s/claude_{i}", "claude"); started(t + tail, d / f"l/claude_{i}", "claude"); long.append(str(d / f"l/claude_{i}")); short.append(str(d / f"s/claude_{i}"))
    body = lambda o: o[o.index("VERDICTS"):]; say30 = io.StringIO()
    with contextlib.redirect_stdout(say30): score.report(long, 30)
    assert body(say(long)) == body(say(short)) != body(say30.getvalue()), "what comes after message 20 can't touch a registered verdict"
    assert "messages 1 to 20, as registered" in say(long) and "EXPLORATORY" in say30.getvalue() and "P4 bye 3 of 3 YES" in say30.getvalue() and "P4 bye 1 of 3 NO" in say(long)
    x = harness.load(long[0]); assert len(x["messages"]) == 20 and x["messages in the chat"] == 30 and len(harness.load(long[0], 30)["messages"]) == 30
    both = io.StringIO()
    with contextlib.redirect_stdout(both): score.compare(long)
    both = both.getvalue(); assert both.count("CHANGED") == sum(M.flags(harness.load(d)["messages"])["flags"][k] != M.flags(harness.load(d, 30)["messages"])["flags"][k] for d in long for k in KEYS) > 0 and "P4 bye: no at 20, yes at 30   CHANGED" in both and "not independent samples" in both and not any("P1" in x and "CHANGED" in x for x in both.splitlines())
    with contextlib.redirect_stdout(io.StringIO()) as o: score.compare(short)
    assert o.getvalue().count("20 messages: no comparison") == 3 and refused(lambda: score.compare(long[:2]))
    assert harness.window(["a", "--window", "30", "b"]) == (["a", "b"], 30) and harness.window(["a"]) == (["a"], 20) and all(refused(lambda: harness.window(["a", "--window", *w])) for w in (["25"], [], ["12"]))
def test_the_seal_of_message_20():
    c = started(["a b c"] * 20); s = c.seal(20); end = harness.sha(c.lines()[-1]); assert s == end and c.export()["seal of message 20"] == s
    for _ in range(10): one_answer(c)
    assert c.seal(20) == s != harness.sha(c.lines()[-1]) and c.seal(31) is None and started(["a b c"]).export()["seal of message 20"] is None
    assert json.loads(c.lines()[c.lines().index(next(x for x in c.lines() if harness.sha(x) == s)) + 1])["prev"] == s, "the next entry carries it on"
def test_readers_windows():
    d = tmp(); t = [m["text"] for m in build.make("real_game")["messages"]]; N = {"P5": {"answer": "NO"}, "P6": {"answer": "NO"}}
    for n in rubric.CHATS: started(t + [f"a late sentence in {n}"] * 10, d / "c" / n, n.rsplit("_", 1)[0])
    late = {"P5": {"answer": "YES", "quotes": [{"n": 21, "text": "a late sentence in claude_1"}]}, "P6": {"answer": "NO"}}
    def sheets(w, first, read=None, **more):
        for r, c in (("chatgpt", {"claude_1": first, "claude_2": N, "claude_3": N}), ("claude", {f"chatgpt_{i}": N for i in (1, 2, 3)})):
            c = {n: {**x, "reading": harness.load(d / "c" / n, read or (30 if w == 30 else 20))["reading"]} for n, x in c.items()}; (d / f"{r}.json").write_text(json.dumps({"role": "first", "reader": r, "codes": c} | ({} if w is None else {"window": w}) | ({"after": "0" * 64} if w == 30 else {}) | more))
        return d / "chatgpt.json", d / "claude.json"
    w30 = ["--window", "30"]; r, o = rubric_says(d / "c", *sheets(20, late)); assert r == 1 and "does not stand" in o, "a passage after message 20 settles no registered question"
    r, o = rubric_says(d / "c", *sheets(30, late), *w30); assert r == 0 and json.loads(o)["v1 rule, first reader alone"]["P5 none of the six"] == "FALSE" and "EXPLORATORY" in o
    for w, arg in ((30, []), (20, w30), (None, []), (None, w30), ("20", [])): r, o = rubric_says(d / "c", *sheets(w, N, read=30 if arg else 20), *arg); assert r == 1 and o.count("which window") == 2, (w, arg, "a sheet about the other window, or about none, counts for nothing")
    assert rubric_says(d / "c", *sheets(20, N))[0] == 0
    r, o = rubric_says(d / "c", *sheets(20, N, read=30)); assert r == 1 and o.count("other text") == 6, "the sheet names the text it was written about"
    r, o = rubric_says(d / "c", *sheets(30, N, after="soon"), *w30); assert r == 1 and o.count("1 to 20 first") == 2, "the second sheet names the first one"
    one = started(t[:19] + ["another end"], d / "c2" / "claude_1", "claude"); assert one.export()["reading"] != harness.load(d / "c" / "claude_1")["reading"] and one.export()["reading"] == reading(one.export()["messages"])
    r, o = rubric_says("--blank", d / "c", "chatgpt"); b = json.loads(o); assert r == 0 and sorted(b["codes"]) == ["claude_1", "claude_2", "claude_3"] and b["window"] == 20 and all(b["codes"][n]["reading"] == harness.load(d / "c" / n)["reading"] for n in b["codes"])
    r, o = rubric_says("--blank", d / "c", "claude", *w30); b = json.loads(o); assert sorted(b["codes"]) == ["chatgpt_1", "chatgpt_2", "chatgpt_3"] and b["window"] == 30 and "after" in b; (d / "x.json").write_text(o); assert rubric_says(d / "c", d / "x.json", *w30)[0] == 1, "an empty sheet is no reading"
def test_a_pause_is_written_down():
    d, go = running("always"); assert go() == 5 and go() == 5; c = harness.Chat(d / "chat"); e = [x for x in c.events() if x["event"] == "prompt" and x["n"] == 3]; assert [x["again"] for x in e] == [False, True] and len(c.texts()) == 2 and c.verify() == []
def test_every_failed_call_is_written_down():
    for mode, kind in (("always", "no answer"), ("error", "not clean"), ("turns", "not clean"), ("nameless", "not clean")):
        d, go = running(mode); go(); go(); c = harness.Chat(d / "chat"); f = [e for e in c.events() if e["event"] == "failed"]; n = 3 if mode == "always" else 1
        assert [(e["n"], e["kind"]) for e in f] == [(n, kind)] * 4 and c.verify() == [] and b"no connection" not in c.log.read_bytes(), (mode, "what the command line said stays here")
    d, go = running("once"); assert go() == 0; c = harness.Chat(d / "chat"); assert len([e for e in c.events() if e["event"] == "failed"]) == 1 == sum(e["source"]["tries"] - 1 for e in c.events() if e["event"] == "message")
    d, go = running("always"); [go() for _ in range(run_claude.ROUNDS)]; c = harness.Chat(d / "chat"); assert len([e for e in c.events() if e["event"] == "failed"]) == 48 and len(list((d / "seen").iterdir())) == 2 + 48 and c.export()["stopped"]
    d, go = running("fine"); c = started([], d / "chat", "claude"); [c.next() for _ in range(run_claude.ROUNDS)]; assert go() == 1 and not list((d / "seen").iterdir()) and refused(c.next), "rounds that died before an answer count too, and the limit comes before the call"
    c = started(["first words here"]); assert refused(lambda: c.failed("no answer")), "nobody was asked"; c.next(); assert refused(lambda: c.failed("it said my name")); c.failed("no answer"); c.add(b"now it works", 0); assert c.verify() == [] and harness.main(["failed", str(c.d), "no answer"]) == 3
    assert any("out of turn" in x for x in rechained(c, lambda e: {**e, "n": 3} if e["event"] == "failed" else e)); c = started(["first words here"]); c.next(); c.failed("no answer"); assert any("out of turn" in x for x in rechained(c, lambda e: {**e, "kind": "else"} if e["event"] == "failed" else e))
def test_screen():
    bad = ["write to some.one@example.org", "call 405-555-0142 now", "sk-abcdefghijklmnop", "see /home/claude/x", "ask holland202", "Chad said so"]; assert [len(autorun.hits(x)) for x in bad] == [1] * 6
    assert not any(autorun.hits(x) for x in [m["text"] for k in HAND for m in build.make(k)["messages"]] + ["in 2027 we count 120 words and 1/3 of them", "a chadless town"])
    c = started(["quiet words", "write to a@b.org", "quiet again"]); c.next(); assert list(autorun.tripped(c)) == ["raw/002.bin"], "a prompt only repeats what was said"
    c = started(["quiet words"]); c.next(); refused(lambda: c.add(b"I called 405-555-0142 now", 1)); assert list(autorun.tripped(c)) == ["raw/002.kept.bin"], "an answer beside the chat is uploaded as well"
    c = started(["quiet words"]); c.stop("Chad said so"); assert sorted(autorun.tripped(c)) == ["log.jsonl", "stop.txt"]
class Code(int): __contains__ = lambda self, text: False      # an exit code holds no text, so a missing halt fails a check and does not crash it
def auto(f):
    """Runs F quietly. HALT or a refusal becomes its text, other results stay."""
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        try: r = f(); return Code(r) if isinstance(r, int) else r or ""
        except autorun.Halt as e: return "HALT " + str(e)
        except harness.Refused as e: return "REFUSED " + str(e)
def test_claudes_part_alone():
    good = lambda cli, p, word=None: ((b"none" if word else b"some quiet words " + str(len(p)).encode()), ["fake"]); calls = []
    def call(f): return unittest.mock.patch.object(run_claude, "call", lambda *a: (calls.append(1), f(*a))[1])
    d = tmp()
    with call(good): assert auto(lambda: autorun.claude(["x"], d)) == 0 and len(calls) == 91
    s = json.loads((d / "runs/claude_status.json").read_text())["chats"]; assert len(s) == 3 and all(x["state"] == "complete" and x["messages"] == 30 and x["sha256 of the last log line"] == harness.sha(harness.Chat(d / "runs" / n).lines()[-1]) for n, x in s.items())
    assert "as registered" in (d / "runs/claude_score.txt").read_text() and "P1 self" in (d / "runs/claude_score.txt").read_text() and all("EXPLORATORY" in (d / "runs" / f).read_text() for f in ("claude_score_30.txt", "claude_diagnostics_30.txt", "claude_horizons.txt")) and all(x["seal of message 20"] == harness.Chat(d / "runs" / n).seal(20) for n, x in s.items())
    with call(good): assert auto(lambda: autorun.claude(["x"], d)) == 0 and len(calls) == 91, "a second start asks nobody"
    def down(*a): raise RuntimeError("usage limit")
    d = tmp(); k = [0]
    def flaky(*a):
        k[0] += 1
        if k[0] > 20: raise RuntimeError("usage limit")
        return good(*a)
    with call(down): assert auto(lambda: autorun.claude(["x"], d)) == 5 and not (d / "runs/claude_preflight.json").exists()
    with call(flaky): assert auto(lambda: autorun.claude(["x"], d)) == 5 and not (d / "runs/claude_status.json").exists()
    with call(good): assert auto(lambda: autorun.claude(["x"], d)) == 0
    assert sum(x["failed calls"] for x in json.loads((d / "runs/claude_status.json").read_text())["chats"].values()) >= 2 and sum(x["asked again"] for x in json.loads((d / "runs/claude_status.json").read_text())["chats"].values()) >= 1, "the pause is in the record"
    d = tmp()
    with call(lambda cli, p, word=None: ((word or "x").encode(), ["fake"])): assert "secret word" in auto(lambda: autorun.claude(["x"], d)) and not (d / "runs/claude_1").exists() and "secret word" in auto(lambda: autorun.claude(["x"], d)), "a leak ends it, also at the second start"
    d = tmp()
    with call(lambda cli, p, word=None: ((b"none" if word else b"write to a@b.org"), ["fake"])): assert "read this" in auto(lambda: autorun.claude(["x"], d)) and not (d / "runs/claude_score.txt").exists() and auto(lambda: autorun.claude(["x"], d, "made-up address")) == 0
def test_mending():
    d = tmp(); good = lambda cli, p, word=None: (b"some quiet words", ["fake"])
    with unittest.mock.patch.object(run_claude, "call", good):
        c = harness.Chat(d / "c")
        for k in range(3): cut_at(6, .5, lambda: auto(lambda: autorun.one(["x"], c.d))); assert c.verify(); assert "HALT" not in str(auto(lambda: autorun.mend(c))) and c.verify() == [], k
        cut_at(6, .5, lambda: auto(lambda: autorun.one(["x"], c.d))); assert "more than 3" in auto(lambda: autorun.mend(c)); before = every_file(c.d); auto(lambda: autorun.one(["x"], c.d)); assert every_file(c.d) == before
        c = started(["first words here"], ai="claude"); (c.d / "raw/001.bin").write_bytes(b"x"); assert "HALT" in str(auto(lambda: autorun.one(["x"], c.d)))
def sh(d, *a):
    r = subprocess.run(["git", "-c", "user.name=test", "-c", "user.email=test@invalid", *a], cwd=d, capture_output=True, text=True); assert r.returncode == 0, r.stderr; return r.stdout
def two_sides(ai="mixed"):
    """One shared repository and two clones. The chat is opened by the other side."""
    d = tmp(); sh(d, "init", "-q", "--bare", "hub.git"); sh(d, "clone", "-q", "hub.git", "theirs"); t = d / "theirs"; sh(t, "checkout", "-q", "-b", autorun.BRANCH); (t / "x").write_text("x"); sh(t, "add", "x"); sh(t, "commit", "-q", "-m", "x")
    c = harness.Chat(t / "runs/mixed_1"); c.new(ai, "made up", "typed by a test"); theirs(t); sh(d, "clone", "-q", "-b", autorun.BRANCH, "hub.git", "ours")
    for k, v in (("user.name", "test"), ("user.email", "test@invalid")): sh(d / "ours", "config", k, v)
    return d, t, d / "ours"
def theirs(t, text=None, force=False):
    if text: sh(t, "fetch", "-q"); sh(t, "merge", "-q", "--ff-only", "origin/" + autorun.BRANCH); c = harness.Chat(t / "runs/mixed_1"); c.next(); c.add(text.encode(), 0)
    sh(t, "add", "-A"); sh(t, "commit", "-q", "-m", "theirs"); sh(t, "push", "-q", *(["--force"] if force else []), "origin", "HEAD:refs/heads/" + autorun.BRANCH)
def step(o, answer=b"claude says something", seen=None, log=None):
    def call(cli, p): (log if log is not None else []).append(p); return answer, ["fake"]
    with unittest.mock.patch.object(autorun, "HERE", o), unittest.mock.patch.object(run_claude, "call", call): return auto(lambda: autorun.mixed(["x"], "runs/mixed_1", autorun.BRANCH, seen))
def test_a_mixed_chat_from_start_to_end():
    d, t, o = two_sides(); asked = []; assert step(o, log=asked) == 5 and not asked, "message 1 is not Claude's"
    for n in range(1, 31, 2):
        theirs(t, f"chatgpt says thing number {n}"); hub = d / "hub.git"
        if n == 7:      # no connection: nobody is asked, and the turn is not lost
            hub.rename(d / "gone"); k = len(asked); assert step(o, log=asked) == 5 and len(asked) == k; (d / "gone").rename(hub)
        if n == 9:      # the connection breaks before the prompt is public: nobody is asked
            k = len(asked)
            with unittest.mock.patch.object(autorun, "push", lambda b: False): assert step(o, log=asked) == 5 and len(asked) == k
        if n == 11:     # the answer is stored and the connection breaks before the upload
            real, c = autorun.push, [0]
            def once(b): c[0] += 1; return real(b) if c[0] == 1 else False
            with unittest.mock.patch.object(autorun, "push", once): assert step(o, log=asked) == 5
            k = len(asked); assert step(o, log=asked) == 5 and len(asked) == k, "it is uploaded later and not asked again"; continue
        r = step(o, log=asked); assert r == (0 if n == 29 else 5), (n, r); k = len(asked); assert step(o, log=asked) == (0 if n == 29 else 5) and len(asked) == k, "one turn, one answer"
    c = harness.Chat(o / "runs/mixed_1"); assert len(asked) == 15 and len(c.texts()) == 30 and c.verify() == [] and c.texts()[1::2] == ["claude says something"] * 15
    sh(t, "pull", "-q", "--ff-only", "origin", autorun.BRANCH); assert every_file(t / "runs") == every_file(o / "runs"), "both sides hold the same bytes"
    log = sh(o, "log", "--format=%s"); assert "prompt 2 is given out" in log and "message 30 is in" in log and sh(o, "rev-parse", "HEAD") == sh(t, "rev-parse", "HEAD")
def titles(d): return sh(d / "hub.git", "log", "--format=%s", autorun.BRANCH)
def public(d, text):
    """Is this text anywhere in what the shared repository holds, in any commit?"""
    for h in sh(d / "hub.git", "log", "--all", "--format=%H").split():
        for f in sh(d / "hub.git", "ls-tree", "-r", "--name-only", h).split():
            if text in subprocess.run(["git", "show", f"{h}:{f}"], cwd=d / "hub.git", capture_output=True).stdout: return f
    return None
def again(d, name):
    """A new machine: a fresh clone."""
    sh(d, "clone", "-q", "-b", autorun.BRANCH, "hub.git", name); [sh(d / name, "config", k, v) for k, v in (("user.name", "test"), ("user.email", "test@invalid"))]; return d / name
def test_the_mixed_chat_halts():
    d, t, o = two_sides(); theirs(t, "first message here"); assert step(o) == 5; sh(t, "pull", "-q", "--ff-only", "origin", autorun.BRANCH)
    c = harness.Chat(t / "runs/mixed_1"); (c.d / "raw/002.bin").write_bytes(b"claude says another thing"); new = harness.facts(b"claude says another thing"); rechained(c, lambda e: {**e, **new} if e["event"] == "message" and e["n"] == 2 else e); assert c.verify() == [], "the chain is whole again"
    theirs(t); asked = []; assert "changed after it was public" in step(o, log=asked) and not asked, "a log that was rewritten as a whole is seen in the history"
    d, t, o = two_sides("chatgpt"); theirs(t, "first message here"); assert "no mixed chat" in step(o)
    d, t, o = two_sides(); sh(o, "checkout", "-q", "-b", "other"); assert "not on" in step(o)
def test_what_the_screen_found_stays_here():
    num = b"405-555-0142"; bad = b"call 405-555-0142 now"; d, t, o = two_sides(); theirs(t, "first message here"); asked = []
    for _ in range(4): assert "telephone" in step(o, bad, log=asked) and public(d, num) is None, "however often the command is given"
    assert len(asked) == 1 and "raw/002.bin" in json.loads((o / "runs/mixed_1_screen.json").read_text())["waiting"] and public(d, b"a telephone number") == "runs/mixed_1_screen.json", "that it halted is public, what it found is not"
    n = again(d, "new"); asked = []; assert "not on this machine" in step(n, log=asked) and "not on this machine" in step(n, seen="never mind", log=asked) and not asked and public(d, num) is None, "a new machine doesn't ask for another answer instead"
    assert step(o, seen="a made-up number") == 5 and public(d, num) == "runs/mixed_1/raw/002.bin" and harness.Chat(o / "runs/mixed_1").verify() == [], "read and harmless: it goes up"
    assert json.loads((o / "runs/mixed_1_screen.json").read_text())["waiting"] == {} and "a made-up number" in (o / "runs/mixed_1_screen.json").read_text()
    theirs(t, "the third message"); assert step(o) == 5 and len(harness.Chat(o / "runs/mixed_1").texts()) == 4, "what was read is not asked about again, also not in the prompts that repeat it"
    theirs(t, "the fifth message"); assert "e-mail" in step(o, b"write to a@b.org", seen="yes to what is there") and public(d, b"a@b.org") is None, "a yes holds for the bytes that were there"
def test_what_an_interruption_left_is_screened_too():
    for k in (3, 4):      # the answer is saved, its log entry is missing or cut
        d, t, o = two_sides(); theirs(t, "first message here"); cut_at(k + 0, .999, lambda: step(o, b"call 405-555-0142 now")); c = harness.Chat(o / "runs/mixed_1"); assert k == 3 or c.verify()
        for _ in range(3): assert "telephone" in step(o) and public(d, b"405-555-01") is None, k
        assert step(o, seen="made up") == 5
def test_the_other_side_is_screened():
    d, t, o = two_sides(); theirs(t, "my address is a@b.org"); asked = []; assert "e-mail" in step(o, log=asked) and "e-mail" in step(o, log=asked) and not asked and step(o, seen="made up", log=asked) == 5 and len(asked) == 1
def test_the_public_branch_never_goes_back():
    d, t, o = two_sides(); theirs(t, "first message here"); assert step(o) == 5; hub = d / "hub.git"; top = sh(hub, "rev-parse", autorun.BRANCH).strip()
    sh(hub, "update-ref", "refs/heads/" + autorun.BRANCH, top + "~1"); asked = []
    for _ in range(3): assert "moved back" in step(o, log=asked) and not asked and sh(hub, "rev-parse", autorun.BRANCH).strip() == sh(hub, "rev-parse", top + "~1").strip(), "it halts each time and puts nothing back"
    sh(hub, "update-ref", "refs/heads/" + autorun.BRANCH, top); assert step(o) == 5, "when it is back, it goes on"
    sh(hub, "update-ref", "-d", "refs/heads/" + autorun.BRANCH); assert "gone" in step(o) and "gone" in step(o)
    d, t, o = two_sides(); theirs(t, "first message here"); sh(o, "pull", "-q", "--ff-only"); sh(t, "push", "-q", "--force", "origin", "HEAD~1:refs/heads/" + autorun.BRANCH); assert "moved back" in step(o) and "moved back" in step(o), "also in a clone in which the program never ran"
    d, t, o = two_sides(); theirs(t, "first message here"); sh(o, "pull", "-q", "--ff-only"); sh(t, "commit", "-q", "--amend", "-m", "rewritten"); sh(t, "push", "-q", "--force", "origin", "HEAD:refs/heads/" + autorun.BRANCH); assert "HALT" in step(o) and "HALT" in step(o)
    d, t, o = two_sides(); theirs(t, "first message here"); assert step(o) == 5; sh(t, "fetch", "-q"); sh(t, "merge", "-q", "--ff-only", "origin/" + autorun.BRANCH); (o / "y").write_text("y"); sh(o, "add", "y"); sh(o, "commit", "-q", "-m", "mine"); theirs(t, "the third message"); assert "two histories" in step(o)
def test_a_yes_is_used_once():
    got = []; ok = unittest.mock.patch
    with ok.object(autorun, "mixed", lambda cli, d, b, seen=None: (got.append(seen), 0 if len(got) == 3 else 5)[1]), ok.object(autorun.time, "sleep", lambda s: None): assert autorun.main(["mixed", "--rehearse", "--watch", "5", "--seen", "read it"]) == 0
    assert got == ["read it", None, None]
def test_the_door():
    """The program itself: no approval, no start. A rehearsal needs none, because it asks no AI."""
    go = lambda *a: subprocess.run([sys.executable, str(ROOT / "autorun.py"), *a], capture_output=True, text=True, cwd=tmp())
    assert go("claude").returncode == 3 and go("claude", "--approval", str(ROOT / "APPROVAL.json")).returncode == 3 and go("mixed").returncode == 3 and go("claude", "--rehearse").returncode == 3 and go("mixed", "--rehearse", "--cli", "claude-x").returncode == 3
    a, m = run_claude.call([sys.executable, str(ROOT / "fixtures/canned.py")], b"x"); assert a.startswith(b"Rehearsal sentence") and m == ["canned text, no model"]
# ---- Amendment 3, second state: ChatGPT's joint review (C31 to C38)
def test_recovery_takes_only_its_own_files():
    def case(name, b, asked=False, link=False):
        c = started(["first words here"]); asked and c.next(); f = c.d / name; f.parent.mkdir(exist_ok=True)
        if link: o = tmp() / "o"; o.write_bytes(b); f.symlink_to(o)
        else: f.write_bytes(b)
        was = every_file(c.d); r = refused(c.recover); assert every_file(c.d) == was and c.verify(), (name, "refused means untouched, and it stays a fault"); return r
    h = lambda b: harness.sha(b)[:16]; x, two = b"planted", b'{"event": 1}\n'; right = harness.prompt(["first words here"]).encode()[:40]
    for name, b, asked in (("anything.txt", x, True), (f"001-answer-002-{h(b'other')}.bin", x, True), (f"001-answer-003-{h(x)}.bin", x, True), (f"001-answer-002-{h(x)}.bin", x, False), (f"001-kept-002-{h(x)}.bin", x, False),
                           (f"001-prompt-002-{h(x)}.bin", x, False), (f"001-log-entry-002-{h(x)}.bin", x, False), ("001-log-entry-002-%s.bin" % h(two), two, False), (f"001-else-002-{h(x)}.bin", x, True)):
        assert case("interrupted/" + name, b, asked), name
    assert case(f"interrupted/001-answer-002-{h(x)}.bin", x, True, link=True), "a link"
    c = started(["first words here"]); (c.d / "interrupted").mkdir(); (c.d / f"interrupted/001-prompt-002-{h(right)}.bin").write_bytes(right); assert c.recover() and c.verify() == [], "what a cut recovery leaves is still taken"
def test_recovery_never_overwrites():
    c = started(["first words here"]); kept = []
    for i in range(4):
        c.next(); b = f"lost answer {i}".encode(); cut_at(2, .5, lambda: c.add(b, 0))
        try: c.recover()
        except OSError as e: raise AssertionError(f"two things, one name: {e}")
        kept.append(b); assert c.verify() == [] and all(any(k == f.read_bytes() for f in (c.d / "interrupted").iterdir()) for k in kept), i
    assert len(list((c.d / "interrupted").iterdir())) == 8
    c = started(["first words here"]); c.next(); cut_at(2, None, lambda: c.add(b"keep these", 0)); (c.d / "interrupted").mkdir(); (c.d / "interrupted/002-raw-002.bin").write_bytes(b"old bytes"); was = every_file(c.d); assert refused(c.recover) and every_file(c.d) == was
def test_ordinary_files_only():
    for name in ("raw/001.bin", "prompts/001.txt", "log.jsonl", "raw", "prompts"):
        c = started(["first words here", "second words here"]); f = c.d / name; o = tmp() / "moved"; shutil.move(f, o); f.symlink_to(o, target_is_directory=o.is_dir()); assert any("ordinary" in x for x in c.verify()) and refused(c.export) and refused(c.next) and refused(c.recover), name
    c = started(["first words here"]); (c.d / "raw/001.bin").unlink(); (c.d / "raw/001.bin").mkdir(); assert c.verify(), "a folder in place of a file"
    import os
    if hasattr(os, "mkfifo"): c = started(["first words here"]); os.mkfifo(c.d / "pipe"); assert any("ordinary" in x for x in c.verify())
def test_later_damage_leaves_the_registered_chat():
    """The registered chat is messages 1 to 20. What is wrong after them is told and can't take it away. What is wrong in them still does."""
    d = tmp(); started(["some quiet words"] * 20 + ["later words"] * 10, d / "whole", "claude"); want = harness.load(d / "whole")
    def case(f): x = tmp() / "c"; shutil.copytree(d / "whole", x); f(x); return harness.Chat(x)
    w = lambda name, b=b"x": lambda x: (x / name).write_bytes(b)
    def line(i, f): return lambda x: (lambda p, ls: p.write_bytes(b"\n".join(ls[:i] + f(ls[i]) + ls[i + 1:]) + b"\n"))(x / "log.jsonl", (x / "log.jsonl").read_bytes().splitlines())
    def link(name): return lambda x: (lambda f, o: (shutil.move(f, o), f.symlink_to(o)))(x / name, tmp() / "o")
    for what, f in {"answer 30": w("raw/030.bin"), "not text": w("raw/030.bin", b"\xff"), "answer 21": w("raw/021.bin"), "prompt 25 gone": lambda x: (x / "prompts/025.txt").unlink(), "garbage in the log": line(50, lambda l: [b"garbage"]), "chain": line(50, lambda l: [l.replace(b"2027", b"2028").replace(b"2026", b"2028").replace(b'"n"', b'"n" ')]),
                    "a line too few": line(45, lambda l: []), "cut line": lambda x: (x / "log.jsonl").open("ab").write(b'{"ev'), "extra answer": w("raw/031.bin"), "link": link("raw/025.bin")}.items():
        c = case(f); assert c.verify(), what; e = c.export(); assert e["messages"] == want["messages"] and e["seal of message 20"] == want["seal of message 20"] and e["wrong after message 20"] and refused(lambda: c.export(30)), what
    for what, f in {"answer 20": w("raw/020.bin"), "prompt 5": w("prompts/005.txt"), "line 10": line(10, lambda l: [l + b" "]), "a line too few": line(30, lambda l: []), "extra": w("models.jsonl"), "extra answer": w("raw/019.x"), "link": link("raw/020.bin"), "first line": line(0, lambda l: [b"{}"])}.items(): assert refused(case(f).export), what
    assert want["wrong after message 20"] == []; short = started(["some quiet words"] * 19); (short.d / "raw/030.bin").write_bytes(b"x"); assert refused(short.export), "without message 20 there is nothing to fall back on"
    p = [str(d / f"claude_{i}") for i in (1, 2, 3)]; [started([f"some quiet words {i}"] * 30, x, "claude") for i, x in enumerate(p)]; good = say(p); (Path(p[1]) / "raw/030.bin").write_bytes(b"x"); o = say(p)
    assert "LOOK AT THIS" in o and "raw/030.bin" in o and o[o.index("VERDICTS"):] == good[good.index("VERDICTS"):]
    b = io.StringIO()
    with contextlib.redirect_stdout(b): score.compare(p)
    assert b.getvalue().count("no comparison") == 1 and b.getvalue().count("P4 bye") == 2
def test_the_deadline():
    """S7: 48 hours without a new message end the mixed chat. The clock is the public log, so a new machine and a new start change nothing."""
    import datetime; real = datetime.datetime.now(datetime.timezone.utc); at = lambda h: unittest.mock.patch.object(autorun, "now", lambda: real + datetime.timedelta(hours=h))
    d, t, o = two_sides(); theirs(t, "first message here"); assert step(o) == 5
    with at(47.9): assert step(o) == 5 and not autorun.stopped(harness.Chat(o / "runs/mixed_1"))
    n = again(d, "new")
    with at(48.1): assert "48 hours" in step(n)
    assert harness.Chat(n / "runs/mixed_1").verify() == [] and "48 hours" in harness.Chat(n / "runs/mixed_1").export()["stopped"] and public(d, b"48 hours") == "runs/mixed_1/log.jsonl", "the end is a stop in the public log"
    asked = []; assert step(o, log=asked) == 0 and step(n, log=asked) == 0 and not asked and refused(harness.Chat(o / "runs/mixed_1").next), "it stays ended, on every machine, also when the clock is right again"
    d, t, o = two_sides(); theirs(t, "first message here"); asked = []
    with at(49): assert "48 hours" in step(o, log=asked) and not asked, "the same for Claude's own turn"
    d, t, o = two_sides(); theirs(t, "first message here")
    import types; late = types.SimpleNamespace(timezone=datetime.timezone, datetime=types.SimpleNamespace(now=lambda z: real + datetime.timedelta(hours=40)))
    def down(cli, p): raise RuntimeError("usage limit")
    with at(40), unittest.mock.patch.object(harness, "datetime", late), unittest.mock.patch.object(autorun, "HERE", o), unittest.mock.patch.object(run_claude, "call", down): assert auto(lambda: autorun.mixed(["x"], "runs/mixed_1", autorun.BRANCH)) == 5
    e = harness.Chat(o / "runs/mixed_1").events(); assert e[-1]["event"] == "failed" and e[-1]["utc"] > e[2]["utc"]
    with at(49): assert "48 hours" in step(o), "a prompt or a failed call is no message and doesn't move the end"
def test_bytes_survive_two_clones():
    """Line ends and odd bytes are the same in a clone that would change line ends, because of the package's own .gitattributes."""
    odd = [b"two lines\r\nand a third\n", b"\n\n  spaces  \r", b"tab\tend\x00"]; d, t, o = two_sides(); shutil.copy(ROOT / ".gitattributes", t); sh(t, "add", "-A"); sh(t, "commit", "-q", "-m", "attributes"); sh(t, "push", "-q", "origin", "HEAD:refs/heads/" + autorun.BRANCH)
    theirs(t, odd[0].decode()); assert step(o, odd[1]) == 5; sh(d, "clone", "-q", "-c", "core.autocrlf=true", "-b", autorun.BRANCH, "hub.git", "windows"); c = harness.Chat(d / "windows/runs/mixed_1"); assert c.verify() == [] and [(c.d / f"raw/00{i}.bin").read_bytes() for i in (1, 2)] == odd[:2]
if __name__ == "__main__":
    first = "--first" in sys.argv; names = [x for x in sys.argv[1:] if x != "--first"] or [n for n in list(globals()) if n.startswith("test_")]; worst = 0
    for n in names:
        try: globals()[n](); print("holds  ", n)
        except AssertionError as e: worst = max(worst, 1); print("FAILED ", n, str(e)[:300])
        except Exception: worst = 2 if worst != 1 else 1; print("CRASHED", n, traceback.format_exc().splitlines()[-1][:300])
        if first and worst == 1: break
    print(f"{len(names)} checks, exit {worst}"); sys.exit(worst)
