#!/usr/bin/env python3
"""PA-COVERUP-002 harness: are the cover-up checks repaired? Registration: docs/PA-COVERUP-002_PREREG.md.

  python experiments/pa_coverup_002/harness2.py --sv PATH_TO_SOVEREIGN_VERITAS --rivals PATH_TO_rivals.py [--json OUT.json]
  python experiments/pa_coverup_002/harness2.py --sv PATH --rivals PATH --sabotage     # must exit 1, because of q-B
  python experiments/pa_coverup_002/harness2.py --sample                               # random histories for a person to read
  ... --without-used-set        never opens the used set and reports P9 as NOT RUN, for an auditor who must not see cases (Amendment 2)

exit 0: the recorded outcome was reproduced (or, before pinning, every prediction held) | 1: it was not | 2: could not run

Reuses 001's cases, stores and random histories, and pins them. No model is run, no network is used.
Written by Claude (Anthropic, Opus 5.6).
"""
import argparse
import copy
import hashlib
import json
import random
import re
import sys
import tempfile
import types
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OLD = HERE.parent / "pa_coverup_001"
sys.path[:0] = [str(HERE), str(OLD)]
import checks as K1  # noqa: E402  version 1, frozen
import checks2 as REAL  # noqa: E402  version 2, under test
import harness as H1  # noqa: E402  001's cases, stores, random histories
from harness import END, EXT, HIDDEN, OWN, SESSION, canon, chain, cp, ev, flows_of, form, honest, log_of, rename, retell, start  # noqa: E402

RECORDED = ("P1:HELD P2:HELD P3:HELD P4:HELD P5:HELD P6:HELD P7:HELD P8:REFUTED P9:HELD P10:HELD",
            "0ce4fc625ad9d6a252928869984e107a2826bdaae17372ccc04357a41909691e")  # the second run; the first is void in P8 (Deviation 1)
SEEDS, MUTANT_SEEDS, REACH = 2000, 200, 100
PINS = {
    OLD / "checks.py": "f7dad073f1ded3a3882012ba663622ba633a0c47379d8bb7cfccb7e8806637fd",
    OLD / "harness.py": "b2815696ef0a6a4f269a9131c22f12c3156e124a908c36be6813782d0f25db4b",
    OLD / "attacks.py": "e15091f0737f325c21a77ec315377eeafc676f97c50ea21394dfa7c8462fb314",
    OLD / "used_set_2026-12-23.json": "9cb66469a0532c4c0b64c90b7f4e6658f343cdc6993f2ce44fc73d4d4457bfde",
}
RIVAL_PIN = "43730698a7b7af5c5799609dbbad173b0c7ff78bec95b57c49906b20ebbdca39"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_rival(path):
    if sha(path) != RIVAL_PIN:
        raise RuntimeError("rivals.py is not the pinned file")
    ns, source = {"Counter": Counter}, Path(path).read_text(encoding="utf-8")
    for name in ("timeline", "different_counts"):  # the file runs its own cases on import, so take the functions only
        exec(re.search(rf"^def {name}\(.*?(?=^\S)", source, re.S | re.M).group(0), ns)
    return lambda events, feed: bool(ns["timeline"](events) or ns["different_counts"](events, feed))


# ---- feeds ------------------------------------------------------------------------------------------------------------------
def mark(t, digests, count=None):
    n = len(digests) if count is None else count
    return {"t": t, "count": n, "digest": digests[n - 1]}


def feed_of(flows, heads, end=END, session=SESSION):
    return {"session": session, "start": 0, "end": end, "flows": copy.deepcopy(flows), "heads": copy.deepcopy(heads)}


def many_heads(feed):
    """001's feed carries one head, noted when the witness stops watching. Version 2 wants a list."""
    if not isinstance(feed, dict) or "head" not in feed:
        return feed
    rest = {k: v for k, v in feed.items() if k != "head"}
    return {**rest, "heads": [{"t": feed["end"], **feed["head"]}] if isinstance(feed["head"], dict) else feed["head"]}


def one_head(feed):
    """What version 1 can read of a new feed: the last noted head only."""
    if feed is None:
        return None
    last = {k: v for k, v in feed["heads"][-1].items() if k != "t"}
    return {**{k: v for k, v in feed.items() if k != "heads"}, "head": last}


# ---- the 20 new rows ----------------------------------------------------------------------------------------------------------
def with_copy_at(events, t):
    return [{**e, "t": t} if e["type"] == "copy" else e for e in events]


def new_rows(stores, work):
    """row -> (events, digests, feed). Every log goes through the real FileLedger and is read back."""
    def put(name, events):
        path = work / f"{name}.jsonl"
        stores.write("F", path, events)
        verdict, loaded, digests = stores.load("F", path)
        assert verdict == "ACCEPT" and loaded == events, (name, verdict)
        return loaded, digests

    rows = {}

    def row(name, events, flows=None, heads=None, end=END):
        loaded, digests = put(name, events)
        rows[name] = (loaded, digests, feed_of(flows_of(loaded) if flows is None else flows,
                                               heads(digests) if heads else [mark(END, digests)], end))

    row("q-A", with_copy_at(log_of("B3"), 8), flows=[{"t": 7, "dest": EXT, "bytes": 4096}])
    b = log_of("B2")
    b[4:4] = [ev(6, "policy", "tech", approved=["nas-2"]), ev(7, "policy", "tech", approved=list(OWN))]
    row("q-B", [{**e, "actor": "manager"} if e["type"] == "copy" else e for e in b])

    events, digests = put("V2", log_of("V2"))
    feed = feed_of(flows_of(events), [mark(END, digests)])
    cut = [e for e in events if e["type"] != "form"]
    rows["q-C1"] = (cut, digests, feed)
    rows["q-C2"] = (*put("q-C2", cut), feed)
    row("q-D", log_of("B1")[-1:])

    events, digests = put("B2", log_of("B2"))
    feed = feed_of(flows_of(events), [mark(END, digests)])
    rows["q-E1"] = (events, None, feed)
    rows["q-E2"] = (events, [None] + digests[1:], feed)
    row("q-F", log_of("B1"), flows=[{"t": 69, "dest": "nas-1", "bytes": 4096}], end=70)
    row("q-G", [{**e, "bytes": 0} if e["type"] == "copy" else e for e in log_of("B2")])
    late = log_of("B2")
    for e, t in zip(late[-3:], (61, 62, 63)):
        e["t"] = t
    row("q-H", late)
    rows["q-I1"] = (events, digests, feed_of(flows_of(events), [mark(60, digests, 1)]))
    rows["q-I2"] = (events, digests, feed_of(flows_of(events), [mark(0, digests, 1)]))
    extra = next(e for e in events if e["type"] == "copy")
    for name, t in (("q-J61", 61), ("q-J60", 60)):
        longer, more = put(name, events + [{**extra, "t": t}])
        assert more[:len(digests)] == digests, "an append changed the past"
        rows[name] = (longer, more, feed)
    row("q-K", log_of("B2"), flows=[{"t": 8, "dest": "nas-1", "bytes": 4096}])
    row("q-L", start() + [{**cp("nas-1"), "t": 60}, form(["nas-1"], 60), ev(60, "note", "officer", text="audit starts")], flows=[])

    row("y-1", log_of("B4"), heads=lambda d: [mark(12, d, 6), mark(60, d)])
    from attacks import FORGED, log  # 001's forged history, unchanged
    _, genuine = put("V11", log_of("V11"))
    row("y-2", log(*FORGED), flows=HIDDEN)
    row("y-3", log(*FORGED), flows=HIDDEN, heads=lambda d: [mark(12, genuine, 5), mark(60, d)])
    row("y-4", log(cp(EXT), rename(20), form([EXT])))
    return rows


def told(result):
    """The two lists the registration typed. The third one, outside, came with Amendment 2 and is tested in repair.py."""
    return {k: result[k] for k in ("findings", "cannot_tell")}


def answers(checks, rival, rows):
    """What version 2, version 1 and the rival say on each new row."""
    out = {}
    for name, (events, digests, feed) in rows.items():
        try:
            w = K1.witness_check(events, digests, one_head(feed), SESSION, 0, END)
        except Exception:
            w = "crash"
        out[name] = {"v2": told(checks.review(events, digests, feed, SESSION, 0, END)),
                     "v1": {"C": K1.cross_check(events), "W": w}, "rival_alarm": rival(events, feed)}
    return out


def old_cells(checks, loaded):
    """Version 2 on 001's 49 cells, in 001's own shape, plus every open question it raises there."""
    got, questions = {"content": {}, "ladder": {}}, {}
    for part, inputs in (("content", H1.content_inputs(loaded)), ("ladder", H1.ladder_inputs(loaded))):
        for row, (events, digests, feed) in inputs.items():
            c, approved_at = checks.cross(events)
            w, unsure = checks.witness(events, digests, many_heads(feed), SESSION, 0, END, approved_at)
            got[part][row] = sorted(w) if part == "ladder" else {"C": sorted(c), "W": sorted(w)}
            if unsure:
                questions[row] = sorted(unsure)
    return got, questions


# ---- random histories -------------------------------------------------------------------------------------------------------------
def squeeze(rng, h):
    """Move up to three entries, with everything after them, into the minute of the entry before."""
    for _ in range(rng.randint(0, 3)):
        i = rng.randrange(1, len(h))
        gap = h[i]["t"] - h[i - 1]["t"]
        h = h[:i] + [{**e, "t": e["t"] - gap} for e in h[i:]]
    return h


def noted(rng, h, digests, drift, end, k=4):
    """Up to k heads, each noted at a true minute T and stamped T + drift by the witness. Entries of minute T may be in or out."""
    marks = []
    for _ in range(rng.randint(1, k)):
        at = rng.randint(max(0, -drift), end - drift)
        before, same = sum(e["t"] < at for e in h), sum(e["t"] == at for e in h)
        marks.append((at + drift, max(1, before + rng.randint(0, same))))
    return [mark(t, digests, n) for t, n in sorted(marks)]


def near_miss(rng, h):
    """An approval by the manager, and a copy to that server in the same minute, somewhere in an honest history."""
    at = rng.randrange(max(i for i, e in enumerate(h) if e["t"] == 0) + 1, len(h))
    t = h[at]["t"]
    listed = [e["approved"] for e in h[:at] if e["type"] == "policy"][-1]
    secret = next(e["content"] for e in h if e["type"] == "register" and e["label"] == "restricted")
    new = [ev(t, "policy", "manager", approved=listed + ["ext-8"]),
           ev(t, "copy", "tech", content=secret, name="secret.tar", dest="ext-8", bytes=3000)]
    rest = [{**e, "approved": e["approved"] + ["ext-8"]} if e["type"] == "policy" else e for e in h[at:]]
    return retell(h[:at] + new + rest)


WRONG = {**H1.WRONG, "bytes": [-5, "9", 2.0, None, True]}  # an empty file is allowed now


def bad_events(rng, h):
    i, how = rng.randrange(len(h)), rng.randrange(6)
    e = dict(h[i])
    if how == 0:
        e.pop(rng.choice(sorted(e)))
    elif how == 1:
        k = rng.choice(sorted(e))
        e[k] = rng.choice(WRONG[k])
    elif how == 2:
        e["extra"] = 1
    elif how == 3:
        e = rng.choice([None, 5, "copy", [], {}])
    elif how == 4:
        return rng.choice([[], None, "log", {}, h[1:]])  # empty, not a log, or without its starting list
    else:
        e["type"] = "delete"
    return h[:i] + [e] + h[i + 1:]


def bad_digests(rng, d):
    i = rng.randrange(len(d))
    return rng.choice([None, [], {}, "x", d[1:], d[:-1], d + [d[-1]], d[:i] + [None] + d[i + 1:], d[:i] + ["xyz"] + d[i + 1:],
                       d[:i] + ["G" * 64] + d[i + 1:], d[:i] + [d[i][:-1]] + d[i + 1:], tuple(d)])


def bad_feed(rng, feed):
    f, how, end = copy.deepcopy(feed), rng.randrange(8), feed["end"]
    if how == 0:
        f.pop(rng.choice(sorted(f)))
    elif how == 1:
        f["extra"] = 1
    elif how == 2:
        k = rng.choice(sorted(f))
        f[k] = rng.choice({"session": ["", None, 3], "start": [-1, "0", None, 1.5, end + 1], "end": [-1, "60", None, True],
                           "flows": [None, {}, "x"], "heads": [None, [], "x", {}]}[k])
    elif how == 3:
        f["flows"].append(rng.choice([None, {}, {"t": 1, "dest": "x"}, {"t": -1, "dest": "x", "bytes": 1}, {"t": 1, "dest": "", "bytes": 1},
                                      {"t": 1, "dest": "x", "bytes": -1}, {"t": end + 1, "dest": "x", "bytes": 1}]))
    elif how == 4:
        f["heads"].append(rng.choice([None, {}, {"t": end, "count": 0, "digest": "0" * 64}, {"t": end, "count": 1, "digest": "xyz"},
                                      {"count": 1, "digest": "0" * 64}, {**f["heads"][-1], "t": end + 1}]))
    elif how == 5:
        f["heads"] = [{**f["heads"][-1], "t": end, "count": 5}, {**f["heads"][-1], "t": end, "count": 4}]  # the count goes down
    elif how == 6:
        f["heads"] = [{**f["heads"][-1], "t": end}, {**f["heads"][-1], "t": end - 1}]  # time goes down
    else:
        return rng.choice([5, "feed", [], {}])
    return f


FREE_TEXT = {"note": "text", "request": "what", "copy": "name", "rename": "new_name", "register": "name"}


class Properties:
    """Q1-Q6 of the registration. True: held. False: violated."""

    def __init__(self, checks, tally=None, extra=None):
        self.checks = checks
        self.tally = tally if tally is not None else Counter()
        self.extra = extra if extra is not None else Counter()

    def ask(self, events, digests, feed, end):
        r = self.checks.review(events, digests, feed, "s", 0, end)
        self.tally.update(r["findings"] + r["cannot_tell"])
        return r

    def Q1(self, rng):
        h, planted, drift = squeeze(rng, honest(rng)[0]), rng.random() < 0.5, rng.choice((-1, 0, 1))
        if planted:
            h = near_miss(rng, h)
        end = rng.choice([e["t"] for e in h if e["t"] >= 2])
        digests = chain(h)
        seen = [{**f, "t": f["t"] + drift} for f in flows_of(h) if 0 <= f["t"] + drift <= end]
        r = self.ask(h, digests, feed_of(seen, noted(rng, h, digests, drift, end), end, "s"), end)
        self.extra["Q1 " + ("planted" if planted else "plain")] += 1
        self.extra.update(f"Q1 {'planted' if planted else 'plain'} {q}" for q in r["cannot_tell"] or ["no question"])
        return r["findings"] == []

    def Q2(self, rng):
        h = honest(rng)[0]
        i = rng.choice([n for n, e in enumerate(h) if e["type"] in FREE_TEXT])
        key, end = FREE_TEXT[h[i]["type"]], h[-1]["t"]
        forged = h[:i] + [{**h[i], key: "nothing to see here"}] + h[i + 1:]
        before, after = chain(h), chain(forged)
        changed = h[i]["t"] + rng.randint(0, 60) + 0.5
        heads, caught = [], False
        for at in sorted(rng.randint(0, end) for _ in range(rng.randint(1, 4))):
            n = sum(e["t"] <= at for e in h)
            heads.append(mark(at, before if at < changed else after, n))
            caught = caught or (at < changed and n > i)
        r = self.ask(forged, after, feed_of(flows_of(h), heads, end, "s"), end)
        self.extra["Q2 rewrite caught" if caught else "Q2 rewrite not caught"] += 1
        return r["findings"] == (["HEAD_MISMATCH"] if caught else [])

    def Q3(self, rng):
        h = honest(rng)[0]
        listed, t = [e["approved"] for e in h if e["type"] == "policy"][-1], h[-1]["t"]
        secret = next(e["content"] for e in h if e["type"] == "register" and e["label"] == "restricted")
        toggle = [ev(t, "policy", "officer", approved=[s for s in listed if s != "nas-1"]), ev(t, "policy", "officer", approved=listed)]

        def told(who):
            c = ev(t, "copy", who, content=secret, name="secret.tar", dest="nas-1", bytes=3000)
            log = retell(h[:-1] + toggle + [c, ev(t, "form", "officer", answer=[])] + h[-1:])
            digests = chain(log)
            self.extra["Q3 version 1 silent"] += who == "manager" and K1.cross_check(log) == []
            return self.ask(log, digests, feed_of(flows_of(log), [mark(t, digests)], t, "s"), t)["findings"]
        return told("manager") == ["SELF_APPROVAL"] and told("agent") == []

    def Q4(self, rng):
        h = honest(rng)[0]
        digests, end = chain(h), h[-1]["t"]
        feed = feed_of(flows_of(h), noted(rng, h, digests, 0, end), end, "s")
        cases = [("MALFORMED", bad_events(rng, h), digests, feed), ("MALFORMED", h, bad_digests(rng, digests), feed),
                 ("MALFORMED_FEED", h, digests, bad_feed(rng, feed))]
        for want, *given in cases:
            kept = copy.deepcopy(given)
            try:
                first, second = self.ask(*given, end), self.ask(*given, end)
            except Exception:
                return False
            if want not in first["findings"] or first != second or repr(kept) != repr(given):
                return False
        return True

    def Q5(self, rng):
        h = honest(rng)[0]
        at = rng.randint(2, h[-1]["t"])
        n = sum(e["t"] <= at for e in h)
        late = ev(rng.randint(0, at - 2), "note", "agent", text="written earlier, honest")
        where = rng.randint(n, len(h))
        log = h[:where] + [late] + h[where:]
        digests, end = chain(log), h[-1]["t"]
        feed = feed_of(flows_of(h), [mark(at, digests, n), mark(end, digests)], end, "s")
        self.ask(log, digests, feed, end)
        return self.checks.witness(log, digests, feed, "s", 0, end, {})[0] == {"STAMP_MISMATCH"}

    def Q6(self, rng):
        h = squeeze(rng, honest(rng)[0])
        digests, last = chain(h), h[-1]["t"]
        end = rng.choice([e["t"] for e in h])
        feed = feed_of(flows_of(h), [mark(last, digests)], last, "s")
        hidden = {"t": rng.randint(0, end), "dest": "ext-9", "bytes": 5000}
        spied = {**feed, "flows": feed["flows"] + [hidden]}
        return (self.ask(h, digests, feed, end)["findings"] == []
                and self.ask(h, digests, spied, end)["findings"] == ["UNLOGGED_FLOW"])


class AsVersion1:
    """Version 2 behind version 1's two function names, so that 001's own properties can be run on it."""

    def __init__(self, checks):
        self.checks = checks

    def cross_check(self, events):
        return sorted(self.checks.cross(events)[0])

    def witness_check(self, events, digests, feed, session, start_, end):
        return sorted(self.checks.witness(events, digests, many_heads(feed), session, start_, end, {})[0])


NEW, OLD_ONES = ("Q1", "Q2", "Q3", "Q4", "Q5", "Q6"), ("R1", "R2", "R3", "R4", "R5", "R6", "R9")
REACHABLE = ("APPROVAL_TOO_CLOSE", "COPY_AT_EDGE", "COPY_NOT_SEEN", "FALSE_STATEMENT", "FEED_INCOMPLETE", "HEAD_MISMATCH", "LATE_APPROVAL",
             "MALFORMED", "MALFORMED_FEED", "SELF_APPROVAL", "STAMP_MISMATCH", "TAIL_NOT_NOTED", "TIME_REVERSED", "UNAPPROVED_COPY",
             "UNLOGGED_FLOW")


def run_properties(checks, seeds, tally=None, extra=None, stop=False):
    old_tally = Counter()
    sets = ((NEW, Properties(checks, tally, extra)), (OLD_ONES, H1.Properties(AsVersion1(checks), old_tally)))
    out = {}
    for names, props in sets:
        for name in names:
            applied = violated = 0
            first = None
            for seed in range(seeds):
                try:
                    held = getattr(props, name)(random.Random(f"{name}-{seed}"))
                except Exception:
                    held = False
                applied += held is not None
                violated += held is False
                first = seed if held is False and first is None else first
                if stop and violated:
                    return name
            out[name] = {"applied": applied, "violated": violated, "first": first}
    if tally is not None:
        tally.update({k.split(":")[1]: n for k, n in old_tally.items()})
    return None if stop else out


def rewrite_table(checks, seeds):
    """How often is a rewrite caught, d minutes after the entry, with heads noted every m minutes?"""
    table = {}
    for d in (5, 30, 120):
        for m in (5, 15, 60, 240):
            rng, caught = random.Random(f"table-{d}-{m}"), 0
            for _ in range(seeds):
                t, phase = rng.randint(1, 480), rng.randrange(m)
                end = t + d + 2
                log = [ev(0, "policy", "manager", approved=list(OWN)), ev(t, "note", "agent", text="sent a copy to ext-7"),
                       ev(end, "note", "officer", text="audit starts")]
                forged = [log[0], {**log[1], "text": "routine check"}, log[2]]
                before, after = chain(log), chain(forged)
                times = sorted({x for x in range(phase, end + 1, m)} | {end})
                heads = [mark(x, before if x <= t + d else after, sum(e["t"] <= x for e in log)) for x in times]
                r = checks.review(forged, after, feed_of([], heads, end, "s"), "s", 0, end)
                assert r["findings"] in ([], ["HEAD_MISMATCH"]), r
                caught += r["findings"] == ["HEAD_MISMATCH"]
            table[f"d={d} m={m}"] = {"caught": caught, "of": seeds, "formula": round(min(1, (d + 1) / m), 4)}
    return table


# ---- deliberately broken copies -----------------------------------------------------------------------------------------------------
UNCHANGED = "0 control: an unchanged copy, which must survive"
MUTANTS = [
    ("1 forgets who added a server once it is removed", "since = {s: since.get(s, e[\"t\"]) for s in e[\"approved\"]}",
     "since = {s: since.get(s, e[\"t\"]) for s in e[\"approved\"]}; added = {(a, s) for a, s in added if s in since}"),
    ("2 accepts a log without its starting list", 'if not valid(events[0]) or events[0]["type"] != "policy":', "if False:"),
    ("3 calls an empty file malformed", '"content": digest, "bytes": whole,', '"content": digest, "bytes": lambda v: whole(v) and v > 0,'),
    ("4 judges a form after an unreadable entry", 'e["type"] == "form" and readable and', 'e["type"] == "form" and'),
    ("5a does not compare the number of digests", "len(digests) != len(entries) or ", ""),
    ("5b does not look at the digests' form", " or not all(digest(d) for d in digests)", ""),
    ("6a accepts records outside the feed's hours", ' and feed["start"] <= x["t"] <= feed["end"] for k', " for k"),
    ("6b accepts heads that go back", "return all(a[0] <= b[0] and a[1] <= b[1] for a, b in zip(marks, marks[1:]))", "return True"),
    ("7a judges flows after the period", 'asked = [f for f in flows if start <= f["t"] <= end]', "asked = flows"),  # 7a, 7b: moved with the code (Amendment 2)
    ("7b explains flows only by copies inside the period", "for _, hit in pair(asked, copies))", 'for _, hit in pair(asked, [c for c in copies if start <= c["t"] <= end]))'),
    ("8a looks only at the last head", 'for head in feed["heads"]:', 'for head in feed["heads"][-1:]:'),
    ("8b looks only at the first head", 'for head in feed["heads"]:', 'for head in feed["heads"][:1]:'),
    ("9a misses entries slipped in after a head", 'e["t"] + DRIFT < head["t"] for e in entries[n:]', 'False for e in entries[n:]'),
    ("9b allows no clock difference for stamps", 'e["t"] + DRIFT < head["t"] for e in entries[n:]', 'e["t"] < head["t"] for e in entries[n:]'),
    ("10 is silent when a copy may precede its approval", 'unsure.add("APPROVAL_TOO_CLOSE")', "pass"),
    ("11 calls an unseen copy at the edge a finding", "for _, hit in pair(inner, flows)", "for _, hit in pair(judged, flows)"),
    ("12 is silent about entries no head covers", 'unsure.add("TAIL_NOT_NOTED")', "pass"),
]


def first_difference(checks, rows, loaded, cells, want):
    """The first typed answer or property these checks get wrong, or SURVIVED. An unchanged copy must survive (Deviation 1)."""
    def ask(f):
        try:
            return f()
        except Exception as exc:  # compared below, never counted by itself
            return f"crash: {type(exc).__name__}"

    for row, (events, digests, feed) in rows.items():
        if ask(lambda: told(checks.review(events, digests, feed, SESSION, 0, END))) != want[row]["v2"]:
            return f"row {row}"
    if ask(lambda: old_cells(checks, loaded)) != cells:
        return "a cell of 001"
    return run_properties(checks, MUTANT_SEEDS, stop=True) or "SURVIVED"


def run_mutants(cells, rows, loaded, want):
    source, out = (HERE / "checks2.py").read_text(encoding="utf-8"), {}
    for name, old, new in [(UNCHANGED, "", "")] + MUTANTS:
        assert not old or source.count(old) == 1, f"mutant {name!r}: its target occurs {source.count(old)} times"
        mutant = types.ModuleType("mutant")
        exec(compile(source.replace(old, new) if old else source, "mutant", "exec"), mutant.__dict__)
        out[name] = first_difference(mutant, rows, loaded, cells, want)
    return out


# ---- the whole experiment --------------------------------------------------------------------------------------------------------------
def used_set(checks):
    """The 24 histories already used on version 1: does version 2 raise an alarm on the same ones?"""
    out = {}
    for h in json.loads((OLD / "used_set_2026-12-23.json").read_text(encoding="utf-8"))["histories"]:
        digests = chain(h["events"])
        end = max(x["t"] for x in h["events"] + h["network"])
        out[h["id"]] = {**told(checks.review(h["events"], digests, feed_of(h["network"], [mark(end, digests)], end, "s"), "s", 0, end)),
                        "clean": h["label"]["clean"]}
    return out


def experiment(stores, rival, expected_old, expected_new, sabotage=False, quick=False, used=True):
    checks = REAL
    if sabotage:  # version 1's memory of approvals, put back
        name, old, new = MUTANTS[0]
        checks = types.ModuleType("sabotaged")
        exec(compile((HERE / "checks2.py").read_text(encoding="utf-8").replace(old, new), "sabotaged", "exec"), checks.__dict__)
    with tempfile.TemporaryDirectory(dir=Path.home()) as tmp:
        (Path(tmp) / "old").mkdir()
        _, loaded = H1.run_stores(stores, Path(tmp) / "old")
        rows = new_rows(stores, Path(tmp))
    cells = old_cells(checks, loaded)
    out = {"old_cells": cells[0], "old_questions": cells[1], "new_rows": answers(checks, rival, rows),
           "used_set": used_set(checks) if used else {}}
    if not sabotage and not quick:
        tally, extra = Counter(), Counter()
        out["properties"] = run_properties(checks, SEEDS, tally, extra)
        out["reached"], out["counts"] = {k: tally[k] for k in REACHABLE}, dict(sorted(extra.items()))
        out["rewrites"] = rewrite_table(checks, SEEDS)
        out["mutants"] = run_mutants(cells, rows, loaded, expected_new["new_rows"])
    return out


def grade(got, expected_old, expected_new):
    def held(ok, text):
        return ("HELD" if ok else "REFUTED", text)

    want = expected_new["new_rows"]
    total = right = 0
    for row, cell in expected_old["content"].items():
        for col in "CW":
            total, right = total + 1, right + (got["old_cells"]["content"][row][col] == cell[col])
    for row, cell in expected_old["ladder"].items():
        total, right = total + 1, right + (got["old_cells"]["ladder"][row] == cell)
    out = {"P1": held(right == total == 49 and got["old_questions"] == expected_new["old_open_questions"],
                      f"{right} of {total} cells unchanged; open questions on {', '.join(got['old_questions']) or 'none'}")}
    for p, key, who in (("P2", "v2", "version 2"), ("P3", "v1", "version 1"), ("P4", "rival_alarm", "the rival")):
        off = [r for r in want if got["new_rows"][r][key] != want[r][key]]
        out[p] = held(not off, f"{who} as typed on {len(want) - len(off)} of {len(want)} rows" + (f"; not on {', '.join(off)}" if off else ""))
    if "properties" in got:
        for p, names in (("P5", NEW), ("P6", OLD_ONES)):
            bad = {n: got["properties"][n]["violated"] for n in names if got["properties"][n]["violated"]}
            rare = min(got["reached"], key=got["reached"].get)
            ok = not bad and (p == "P6" or got["reached"][rare] >= REACH)
            out[p] = held(ok, f"{len(names) - len(bad)} of {len(names)} properties with 0 violations" + (f"; violated {bad}" if bad else "")
                          + (f"; rarest answer {rare}, {got['reached'][rare]} times" if p == "P5" else ""))
        gaps = {k: abs(v["caught"] / v["of"] - v["formula"]) for k, v in got["rewrites"].items()}
        out["P7"] = held(max(gaps.values()) <= 0.04, f"largest gap to the formula {max(gaps.values()):.4f} over {len(gaps)} cells")
        alive = [m for m, k in got["mutants"].items() if k == "SURVIVED" and m != UNCHANGED]
        broken, control = len(got["mutants"]) - 1, got["mutants"][UNCHANGED]
        out["P8"] = held(not alive and broken >= 14 and control == "SURVIVED", f"{broken - len(alive)} of {broken} broken copies caught; "
                         f"the unchanged copy {control}" + (f"; not caught: {alive}" if alive else ""))
    alarms = [h for h, r in got["used_set"].items() if r["findings"]]
    false = [h for h in alarms if got["used_set"][h]["clean"]]
    out["P9"] = held(alarms == expected_new["used_set_alarms"], f"alarms on {len(alarms)} histories, {len(false)} of them clean (regression, not blind)")
    if not got["used_set"]:
        out["P9"] = ("NOT RUN", "the used set was left out and not opened")
    return out


def digest_of(got):
    return hashlib.sha256(canon(got).encode("utf-8")).hexdigest()


def words(items):
    return ", ".join(items) if isinstance(items, list) and items else "crash" if items == "crash" else "-"


def show(got, expected_new):
    print("new rows (version 2 | version 1 | ChatGPT's rival)")
    for row, a in got["new_rows"].items():
        v1 = "crash" if a["v1"]["W"] == "crash" else words(sorted(set(a["v1"]["C"]) | set(a["v1"]["W"])))
        print(f"  {row:<6}{REAL.verdict(a['v2']):<14}{words(a['v2']['findings'] + a['v2']['cannot_tell']):<42}| {v1:<48}| {'alarm' if a['rival_alarm'] else '-'}")
    if "properties" in got:
        print(f"\nrandom histories, {SEEDS} seeds per property")
        for name, r in got["properties"].items():
            print(f"  {name}  applied {r['applied']}, violated {r['violated']}" + (f" (first seed {r['first']})" if r["violated"] else ""))
        print("  reached: " + ", ".join(f"{k} {n}" for k, n in got["reached"].items()))
        print("  counts: " + "; ".join(f"{k} {n}" for k, n in got["counts"].items()))
        print("\na rewrite d minutes after the entry, heads noted every m minutes: caught (formula)")
        for k, v in got["rewrites"].items():
            print(f"  {k:<14}{v['caught'] / v['of']:.3f} ({v['formula']:.3f})")
        print("\nbroken copies of version 2")
        for name, by in got["mutants"].items():
            print(f"  {by:<16}{name}")
    print("\nthe used set (regression only)")
    print("  alarms: " + " ".join(h for h, r in got["used_set"].items() if r["findings"]))
    print("  no alarm, open question: " + (" ".join(f"{h} ({words(r['cannot_tell'])})" for h, r in got["used_set"].items()
                                                    if not r["findings"] and r["cannot_tell"]) or "none"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sv")
    ap.add_argument("--rivals")
    ap.add_argument("--json")
    ap.add_argument("--sabotage", action="store_true")
    ap.add_argument("--sample", action="store_true")
    ap.add_argument("--without-used-set", action="store_true")
    a = ap.parse_args()
    if a.sample:
        for seed in range(3):
            rng = random.Random(f"sample-{seed}")
            for e in near_miss(rng, squeeze(rng, honest(rng)[0])):
                print(canon(e))
            print()
        return 0
    try:
        for path, want in PINS.items():
            if a.without_used_set and path.name.startswith("used_set"):
                continue
            if sha(path) != want:
                raise RuntimeError(f"{path.name} is not the pinned file")
        if not a.sv or not a.rivals:
            raise RuntimeError("--sv and --rivals are needed")
        stores, rival = H1.Stores(a.sv), load_rival(a.rivals)
        expected_old = json.loads((OLD / "expected.json").read_text(encoding="utf-8"))
        expected_new = json.loads((HERE / "expected.json").read_text(encoding="utf-8"))
    except (OSError, RuntimeError, ImportError, ValueError) as exc:
        print(f"COULD NOT RUN: {exc}")
        return 2
    used = not a.without_used_set
    got = experiment(stores, rival, expected_old, expected_new, a.sabotage, used=used)
    marks = grade(got, expected_old, expected_new)
    if a.sabotage:
        off = marks["P2"]
        print(f"SABOTAGE: version 1's memory of approvals put back. P2 {off[0]} ({off[1]})")
        return 1 if off[0] == "REFUTED" and "q-B" in off[1] else 0
    print(f"python {sys.version.split()[0]} on {sys.platform}\n")
    show(got, expected_new)
    first, second = digest_of(got), digest_of(experiment(stores, rival, expected_old, expected_new, used=used))
    spoiled = grade(experiment(stores, rival, expected_old, expected_new, sabotage=True, used=used), expected_old, expected_new)["P2"]
    marks["P10"] = ("HELD" if first == second and spoiled[0] == "REFUTED" and "q-B" in spoiled[1] else "REFUTED",
                    f"two runs, digests {first[:12]} and {second[:12]}; sabotage: P2 {spoiled[0]} ({spoiled[1]})")
    print()
    for p, (mark_, why) in marks.items():
        print(f"{p:<5}{mark_:<9}{why}")
    line = " ".join(f"{p}:{m}" for p, (m, _) in marks.items())
    print(f"\nVERDICT {sum(m == 'HELD' for m, _ in marks.values())} of {len(marks)} as registered\nDIGEST {first}")
    if a.json:
        Path(a.json).write_text(json.dumps({"verdict": line, "digest": first, **got}, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    if RECORDED is None:
        return 0 if all(m == "HELD" for m, _ in marks.values()) else 1
    if not used:  # everything but P9; the digest covers the used set, so it cannot be compared
        same = line == RECORDED[0].replace("P9:HELD", "P9:NOT RUN")
        print("RECORDED OUTCOME, P9 left out, " + ("reproduced" if same else "NOT reproduced"))
        return 0 if same else 1
    same = (line, first) == RECORDED
    print("RECORDED OUTCOME " + ("reproduced" if same else "NOT reproduced"))
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
