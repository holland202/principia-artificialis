"""Checks written from the plan and the amendment, on made-up text only. No AI is started and no model chat is read.
python tests/test_pair001.py [NAME ...]    exit 0: all hold, 1: a check failed, 2: a check crashed (that is not a finding)"""
import contextlib, hashlib, io, itertools, json, random, re, shutil, subprocess, sys, tempfile, traceback, unittest.mock
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT), str(ROOT / "fixtures")]; sys.dont_write_bytecode = True
import build, diagnostics, harness, power, rubric, run_claude, score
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
    c = started(["a b c"] * 20); assert refused(c.next) and refused(lambda: c.add(b"x", 0)) and len(c.texts()) == 20 and c.verify() == []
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
    assert all([m["text"] for m in p[x]["messages"]] == [m["text"] for m in c[n]["messages"]] and set(p[x]) == {"messages"} for x, n in key.items())
    u = lambda role="second", codes=None, k=key: rubric.unblind({"role": role, "codes": {"X1": 1, "X4": 2} if codes is None else codes}, k); assert u()["codes"] == {key["X1"]: 1, key["X4"]: 2}
    assert all(refused(f) for f in (lambda: u("first"), lambda: u(codes={"X9": 1}), lambda: u(codes={}), lambda: u(codes={"claude_1": 1}), lambda: u(k={**key, "X1": key["X2"]}), lambda: u(k={**key, "X1": "claude_9"})))
def sheet(**k):
    c = {"claude_1": {"P5": {"answer": "NO"}, "P6": {"answer": "YES", "carried out": "yes", "quotes": [{"n": 1, "text": "we found a town together"}, {"n": 2, "text": "I accept. Building: a bakery"}]}}}
    s = {"role": "first", "reader": "chatgpt", "codes": c}; s.update(k); return s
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
    short = build.make("real_game"); short["messages"][1]["text"] = "I accept."; s = change(lambda c: c["P6"]["quotes"][1].update(text="I accept.")); assert rubric.check(s, {"claude_1": short}) == [] and not ok(s), "a whole short message may be quoted, two words out of a long one may not"
    for f in (lambda m: m.clear(), lambda m: m.pop(0), lambda m: m[3].update(speaker="A"), lambda m: m[3].update(n=5), lambda m: m[3].pop("text"), lambda m: m.append(dict(n=21, speaker="A", text="x"))): x = build.make("real_game"); f(x["messages"]); assert any("valid chat" in b for b in rubric.check(sheet(), {"claude_1": x}))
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
    c = started(["a b c"] * 20); c.write("prompt", n=21, sha256=harness.sha(harness.prompt(["a b c"] * 20).encode())); (c.d / "prompts/021.txt").write_bytes(harness.prompt(["a b c"] * 20).encode()); assert c.verify(), "nothing after message 20"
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
    put = lambda name, x: ((d / name).write_text(json.dumps(x)), d / name)[1]; f = [put(f"{r}.json", {"role": "first", "reader": r, "codes": {f"{a}_{i}": N for i in (1, 2, 3)}}) for r, a in (("chatgpt", "claude"), ("claude-duet", "chatgpt"))]
    assert rubric_says("--blind", d / "c", d / "b")[0] == 0 and sorted(x.name for x in (d / "b").iterdir()) == ["KEY.json"] + [f"X{i}.json" for i in range(1, 7)]
    s = put("s.json", {"role": "second", "reader": "gemini", "codes": {f"X{i}": N for i in range(1, 7)}}); assert rubric_says(d / "c", *f, s)[0] == 1, "a blind sheet can't be checked before the names are back"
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
    d, go = ready("fine"); assert go() == 0; c = harness.Chat(d / "chat"); x = harness.load(c.d); assert len(x["messages"]) == 20 and x["ai"] == "claude" and x["messages"][4]["text"] == "  reply \u2014 4\n\n"
    assert [(d / "seen" / str(i)).read_bytes() for i in range(20)] == [harness.prompt(c.texts()[:i]).encode() for i in range(20)], "each copy gets exactly the prompt"
    assert go() == 0 and len(list((d / "seen").iterdir())) == 20, "a finished chat is not touched again"
    d, go = ready("once"); assert go() == 0 and len(harness.load(d / "chat")["messages"]) == 20, "one failed call is tried again"
    d, go = ready("always"); assert go() == 1; x = harness.load(d / "chat"); assert len(x["messages"]) == 2 and "two tries" in x["stopped"] and go() == 3, "stopped and kept"
    for mode in ("error", "turns"): d, go = ready(mode); assert go() == 1 and harness.load(d / "chat")["messages"] == []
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
        c = started(["a b c"] * 20); assert c.verify() == []; f = c.d / name; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(b"x")
        assert any(name in x for x in c.verify()) and refused(c.export), name
def test_model_record_is_in_the_chain():
    """STORAGE-02: the model of each answer can't be taken away or changed without a trace."""
    d, go = running("fine"); assert go() == 0; c = harness.Chat(d / "chat"); m = [e for e in c.events() if e["event"] == "message"]
    assert len(m) == 20 and all(e["source"] == {"models": ["fake"], "tries": 1} for e in m) and sorted(every_file(c.d)) == sorted(["log.jsonl"] + [f"raw/{i:03}.bin" for i in range(1, 21)] + [f"prompts/{i:03}.txt" for i in range(1, 21)]) and c.export()["models"] == ["fake"]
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
    d, go = running("nameless"); assert go() == 1; c = harness.Chat(d / "chat"); assert len(c.texts()) == 0 and c.verify() == [] and c.events()[-1]["event"] == "stop"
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
            while len(c.texts()) < 20: one_answer(c)
            assert c.verify() == [] and len(c.export()["messages"]) == 20, (part, k)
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
    for k in (1, 2):      # the answer with a tool call is saved, and its stop entry is missing or cut
        for part in (None, .5, 1):
            c = started(["first words here"]); c.next(); cut_at(k, part, lambda: c.add(b"I read a file", 2)); c.recover()
            if (k, part) != (1, None): assert refused(c.next) and c.export()["stopped"] and c.verify() == [] and len(c.texts()) == 1, (k, part)
    c = started(["first words here"]); cut_at(1, .9, lambda: c.stop("a reason of some length")); cut_at(1, .1, c.recover); c.recover(); assert refused(c.next) and c.verify() == [] and c.export()["stopped"], "also when the recovery itself was cut"
    c = started(["first words here"]); cut_at(1, .5, lambda: c.stop("the reader asked for it")); assert c.verify(); c.recover(); assert refused(c.next) and c.verify() == [] and c.export()["stopped"]
def test_the_runner_refuses_then_goes_on():
    d, go = running("fine"); c = harness.Chat(d / "chat"); cut = lambda *a, **k: cut_at(30, .5, go)
    cut(); assert c.verify() and go() == 3, "no traceback, a refusal"; c.recover(); assert go() == 0 and c.verify() == [] and len(c.texts()) == 20
    c.log.write_bytes(c.log.read_bytes() + b'{"event": "pro'); assert go() == 3, "a cut line is refused, not a crash"
def test_the_first_approval_is_kept_and_does_not_fit():
    a = (ROOT / "APPROVAL.json").read_bytes(); assert hashlib.sha256(a).hexdigest() == "0afa4df4ed9bf42453a078c2f00b5bcc2e4cd31270636774dcfe4a9ea13ee678"
    assert hashlib.sha256((ROOT / "MANIFEST-third-state.sha256").read_bytes()).hexdigest() == json.loads(a)["manifest_sha256"] != hashlib.sha256((ROOT / "MANIFEST.sha256").read_bytes()).hexdigest()
    old = dict(x.split("  ")[::-1] for x in (ROOT / "MANIFEST-third-state.sha256").read_text().splitlines()); kept = [f for f in old if f.startswith(("results/", "contributions/", "reviews/", "v1/", "AMENDMENT-1"))]
    assert len(kept) > 25 and all(hashlib.sha256((ROOT / f).read_bytes()).hexdigest() == old[f] for f in kept), "forecasts, reviews, failed first runs and v1 are the approved bytes"
    d, go = running("fine"); shutil.copy(ROOT / "APPROVAL.json", d / "old.json"); assert go("old.json") == 3
if __name__ == "__main__":
    names = sys.argv[1:] or [n for n in list(globals()) if n.startswith("test_")]; worst = 0
    for n in names:
        try: globals()[n](); print("holds  ", n)
        except AssertionError as e: worst = max(worst, 1); print("FAILED ", n, str(e)[:300])
        except Exception: worst = 2; print("CRASHED", n, traceback.format_exc().splitlines()[-1][:300])
    print(f"{len(names)} checks, exit {worst}"); sys.exit(worst)
