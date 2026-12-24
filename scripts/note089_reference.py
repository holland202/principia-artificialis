"""note089 reference code: can the library tell a paper that got a new title from an entry that was wrong?

  python scripts/note089_reference.py             P1 to P7, P11 and P12, then VERDICT; exit 0 only if all hold (about a minute; P11 needs node)
  python scripts/note089_reference.py --sabotage   the librarian does not ask for older versions; must exit 1
  python scripts/note089_reference.py --mutants    the 21 planted defects; exit 0 only if all are caught
  python scripts/note089_reference.py --older      the rest of P7: every recorded digest of note 082 again (minutes)
  python scripts/note089_reference.py --mutants088 are note 088's 41 planted defects caught in the code as it stands? (minutes)

No network. The titles are arXiv's own, stored in results/note089/count.json. A stand-in for arXiv answers from them, written after arXiv's manual
and answers seen on 2026-12-24. Every approval here is a stand-in written by Claude; none of them is an approval. Scratch copies only.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. Self-tested.
"""
import collections
import contextlib
import copy
import difflib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import note088_reference as R  # noqa: E402

COUNT, COUNT_SHA = os.path.join(R.ROOT, "results", "note089", "count.json"), "d25fa82e28be09afcaef72e819b56b09ec34004d0f822953362fabd87bf1ce25"
API = "https://export.arxiv.org/api/query?id_list="
OLD = R.CODE  # librarian 1.14 and examiner 6
S, T, U = "Notes on Things", "A Study of Things", "A Study of Other Things"
AT, LATER = "2026-12-24T01:00:00Z", "2026-12-24T02:00:00Z"
R.CODE = None  # from here on: the code as it stands


# ------------------------------------------------------------------------------------------------------------- the stand-in for arXiv

def feed(entries):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">%s</feed>' % "".join(
        "<entry><id>http://arxiv.org/abs/%s</id><title>%s</title></entry>" % (i, escape(t)) for i, t in entries)).encode()


class Arxiv:
    """papers: {id: titles, version 1 first}. spoilt: {(id, 1 or 2): what the first or second answer about that paper is instead}: bytes, or
    an HTTP status. An id without a version means the newest, nothing is listed twice, and ten entries are the limit unless asked otherwise."""

    def __init__(self, papers, spoilt=None):
        self.papers, self.spoilt, self.asked, self.waits = papers, spoilt or {}, [], 0

    def answer(self, url):
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
        wanted, found = q["id_list"][0].split(","), {}
        for i in wanted:
            base, v, n = i.rpartition("v")
            base, n = (base, int(n)) if v and base in self.papers else (i, len(self.papers.get(i, ())))
            if 1 <= n <= len(self.papers.get(base, ())):
                found["%sv%d" % (base, n)] = self.papers[base][n - 1]
        bad = self.spoilt.get((base, 1 if wanted == [base] else 2))
        return bad if bad is not None else feed(list(found.items())[:int(q.get("max_results", ["10"])[0])])

    def __call__(self, request, timeout=None):
        self.asked.append(request.full_url)
        if not request.full_url.startswith("https://export.arxiv.org/api/query?"):
            raise urllib.error.URLError("only arXiv is played here")
        got = self.answer(request.full_url)
        if isinstance(got, int):
            raise urllib.error.HTTPError(request.full_url, got, "", {}, None)
        body = io.BytesIO(got)
        body.status = 200
        return body

    @contextlib.contextmanager
    def played(self):
        real = urllib.request.urlopen, time.sleep

        def sleep(seconds):
            self.waits += 1
        urllib.request.urlopen, time.sleep = self, sleep
        try:
            yield self
        finally:
            urllib.request.urlopen, time.sleep = real


# ----------------------------------------------------------------------------------------------------------------------- the shelves

def paper(i, title):
    """A candidate as the crawler writes it."""
    return {"kind": "paper", "claim": "arXiv:%s is titled “%s”." % (i, title), "title": title, "source_label": "PREPRINT (not peer reviewed)",
            "source": {"url": "https://arxiv.org/abs/" + i, "ref": "arXiv:" + i},
            "check": {"type": "api_field", "format": "atom", "field": "entry/title", "url": API + i, "equals": title}}


def lines(events):
    return b"".join((R.canon(e) + "\n").encode() for e in events)


def shelf(entries, librarian=None, admitted=True):
    """A scratch library with these entries: on the shelf behind the boundary, or waiting at the door."""
    L = R.from_source(R.source("librarian.py"), "librarian")
    q = [{"event": "QUARANTINE", "id": L.entry_id(c["kind"], c["source"]["ref"], c["claim"]), "at": "2026-12-05T00:00:00Z", "entry": c} for c in entries]
    a = [{"event": "ADMIT", "id": e["id"], "at": "2026-12-05T01:00:00Z", "twin": "FAIL", "note": ""} for e in q] if admitted else []
    return R.Shelf(lines(q + a), len(q + a), librarian).approve()


def run(s, web, step="recheck_admitted", at=AT):
    with web.played():
        return s.step(step, s.L.Observer(repo=s.root), at)


def said(made, s):
    """{paper id: what the decision says}, in the order decided."""
    ref = {e["id"]: e["entry"]["source"]["ref"].split(":", 1)[-1] for e in s.L.read_ledger() if e["event"] == "QUARANTINE"}
    return {ref[e["id"]]: e.get("reason") if e["event"] == "REJECT" else e.get("outcome") or e["event"] for e in made}


def counted():
    d = json.loads(R.read(COUNT))
    assert R.sha(R.read(COUNT)) == COUNT_SHA, "count.json is not the registered one"
    t = collections.defaultdict(dict)
    for n in d["newest"] + d["older"]:
        t[n["id"]][n["v"]] = n["title"]
    return {i: [v[k] for k in range(1, len(v) + 1)] for i, v in t.items()}


def on_the_shelf():
    """The committed ledger's own lines about its admitted papers, and {arXiv id: the library's title} in its order."""
    raw = R.ledger_as_registered().splitlines(keepends=True)
    ev = [json.loads(x) for x in raw]
    entry = {e["id"]: e["entry"] for e in ev if e["event"] == "QUARANTINE" and e["entry"]["kind"] == "paper"}
    ours = dict.fromkeys(e["id"] for e in ev if e["event"] == "ADMIT" and e["id"] in entry)
    title = {entry[i]["source"]["ref"].split(":", 1)[1]: entry[i]["check"]["equals"] for i in ours}
    assert len(title) == len(ours) == 179 and title.keys() <= ARXIV.keys()
    return [x for x, e in zip(raw, ev) if e["id"] in ours], title


ARXIV = counted()
LEDGER, TITLE = on_the_shelf()
SEVERAL = [i for i in TITLE if len(ARXIV[i]) > 1]
NEXT = {i: TITLE[j] for i, j in zip(SEVERAL, SEVERAL[1:] + SEVERAL[:1])}
SHORT = {i: ARXIV[i][-1].rsplit(" ", 1)[0] for i in SEVERAL}
CHANGED = [i for i in TITLE if ARXIV[i][-1] != TITLE[i]]


def tally(d):
    return R.canon(dict(sorted(collections.Counter(d.values()).items())))


REBUILT = {}  # P5's first half: which runs of P1 to P4 the examiner rebuilt in full


def rebuilt(name, s, X):
    rows, code, _ = s.examine(X)
    t = R.tally(rows, s.contract["boundary"]["lines"])
    REBUILT[name] = t.keys() <= {"RECONSTRUCTED", "RECORD"} and t.get("RECONSTRUCTED", 0) > 0 and code == 0
    return "%s: %s; exit %d" % (X.VERSION, R.canon(t), code)


# --------------------------------------------------------------------------------------------------- P1, P2, P6: real titles, wrong titles

def p1(X, librarian=None, quiet=False):
    s, web = R.Shelf(b"".join(LEDGER), len(LEDGER), librarian).approve(), Arxiv(ARXIV)
    new = said(run(s, web), s)
    text = rebuilt("P1", s, X)
    ok = {"1.15": tally(new) == '{"PASS":173,"RENAMED":6}' and [i for i in new if new[i] == "RENAMED"] == [i for i in new if i in CHANGED]}
    if not quiet:
        o = R.Shelf(b"".join(LEDGER), len(LEDGER), R.git(OLD + ":library/librarian.py")).approve()
        old = said(run(o, Arxiv(ARXIV)), o)
        ok["1.14"] = tally(old) == '{"FAIL":6,"PASS":173}'
        print("P1 librarian 1.14 on %d papers: %s" % (len(old), tally(old)))
        print("P1 librarian 1.15 on %d papers: %s; %d questions, %d waits" % (len(new), tally(new), len(web.asked), web.waits))
        print("   " + text)
    ok["waits"] = web.waits >= len(web.asked) - 1
    return all(ok.values()), [k for k in ok if not ok[k]]


def p2(X, librarian=None, quiet=False):
    ok = {}
    for name, wrong in (("the next one's title", NEXT), ("today's title without its last word", SHORT)):
        s = shelf([paper(i, t) for i, t in wrong.items()], librarian)
        got = said(run(s, Arxiv(ARXIV)), s)
        text = rebuilt("P2 " + name, s, X)
        ok[name] = tally(got) == '{"FAIL":31}'
        if not quiet:
            print("P2 %-36s %d wrong entries: %s; %s" % (name, len(wrong), tally(got), text))
            if "--titles" in sys.argv:
                for i, t in wrong.items():
                    print("     arXiv:%s  given: %s\n%23s today: %s" % (i, t, "", ARXIV[i][-1]))
    return all(ok.values()), [k for k in ok if not ok[k]]


def p6():
    """What each rule says about a paper whose title today is not the library's: True for "renamed"."""
    rules = {"A an older version exists": lambda i, t: len(ARXIV[i]) > 1,
             "B the titles look alike": lambda i, t: difflib.SequenceMatcher(None, t.lower(), ARXIV[i][-1].lower()).ratio() >= 0.6,
             "D2 an older title is equal": lambda i, t: t in ARXIV[i][:-1]}
    sets = [({i: TITLE[i] for i in CHANGED}, True), (NEXT, False), (SHORT, False)]
    right = {name: [sum(rule(i, t) == renamed for i, t in titles.items()) for titles, renamed in sets] for name, rule in rules.items()}
    for name, n in right.items():
        print("P6 %-28s right on %d of 6 renamed, %2d of 31 with another's title, %2d of 31 with a word missing" % ((name,) + tuple(n)))
    a, b, d = right.values()
    return a == [6, 0, 0] and b[0] <= 5 and b[1] >= 29 and b[2] <= 2 and d == [6, 31, 31]


# ------------------------------------------------------------------------------------------------------------- P3: constructed papers

ELSE = "9999.99999"
CASES = {  # name -> (arXiv's titles, what is spoilt, at the re-check, at the door, by librarian 1.14 at the re-check)
    "R0": ([T], {}, "PASS", "ADMIT", "PASS"),
    "R1": ([T, U], {}, "RENAMED", "REJECT_CHECK_FAILED", "FAIL"),
    "R2": ([U, T], {}, "PASS", "ADMIT", "PASS"),
    "R3": ([S, T, U], {}, "RENAMED", "REJECT_CHECK_FAILED", "FAIL"),
    "R4": ([T, U, T], {}, "PASS", "ADMIT", "PASS"),
    "R5": ([S, U], {}, "FAIL", "REJECT_CHECK_FAILED", "FAIL"),
    "R6": ([U], {}, "FAIL", "REJECT_CHECK_FAILED", "FAIL"),
    "R7": ([T] + ["%s, part %d" % (U, n) for n in range(2, 13)], {}, "RENAMED", "REJECT_CHECK_FAILED", "FAIL"),
    "R8": ([T, "A study of things"], {}, "RENAMED", "REJECT_CHECK_FAILED", "FAIL"),
    "R9": (["A Study\n    of  Things", U], {}, "RENAMED", "REJECT_CHECK_FAILED", "FAIL"),
    "R10": ([T + " Again", U], {}, "FAIL", "REJECT_CHECK_FAILED", "FAIL"),
    "R11": ([T, U], {}, "RENAMED", "REJECT_CHECK_FAILED", "FAIL"),
    "R12": ([T], {1: feed([])}, "UNREACHABLE", "UNREACHABLE", "FAIL"),
    "R13": ([U], {1: feed([(ELSE + "v1", T)])}, "UNREACHABLE", "UNREACHABLE", "PASS"),
    "R14": ([T, U], {2: 429}, "UNREACHABLE", "UNREACHABLE", "FAIL"),
    "R15": ([S, T, U], {2: "without v2"}, "UNREACHABLE", "UNREACHABLE", "FAIL"),
    "R16": ([T], {1: b"<html>Please come back later"}, "UNREACHABLE", "UNREACHABLE", "FAIL"),
    "R17": ([T], {1: 404}, "UNREACHABLE", "UNREACHABLE", "FAIL"),  # registered as FAIL, corrected by K2.1
    "R18": ([T], {1: "twice"}, "UNREACHABLE", "UNREACHABLE", "PASS"),
    "R19": ([T], {1: "markup"}, "UNREACHABLE", "UNREACHABLE", "FAIL"),  # K3
}
ID = {name: "hep-th/9901001" if name == "R11" else "9999.%05d" % (n + 1) for n, name in enumerate(CASES)}


def constructed():
    papers, spoilt = {ID[c]: CASES[c][0] for c in CASES}, {}
    for c, (titles, bad, _, _, _) in CASES.items():
        for n, what in bad.items():
            spoilt[ID[c], n] = {"without v2": feed([(ID[c] + "v1", titles[0])]), "twice": feed([(ID[c] + "v1", T), (ID[c] + "v1", U)]),
                               "markup": feed([(ID[c] + "v1", T)]).replace(b"A Study", b"A <i>Study</i>")}.get(what, what)
    return Arxiv(papers, spoilt)


def p3(X, librarian=None, quiet=False):
    ok, got = {}, {}
    old = R.git(OLD + ":library/librarian.py")
    for where, code, step, admitted, col in (("re-check", librarian, "recheck_admitted", True, 2), ("door", librarian, "admit_pending", False, 3),
                                             ("1.14", old, "recheck_admitted", True, 4)):
        if where == "1.14" and quiet:
            continue
        s = shelf([paper(ID[c], T) for c in CASES], code, admitted)
        r = said(run(s, constructed(), step), s)
        got[where] = {c: r.get(ID[c]) for c in CASES}
        for c in CASES:
            ok["%s %s" % (c, where)] = got[where][c] == CASES[c][col]
        if where != "1.14":
            text = rebuilt("P3 " + where, s, X)
            if not quiet:
                print("P3 %-9s %s" % (where, text))
    if not quiet:
        for c in CASES:
            print("P3 %-4s re-check %-12s door %-20s librarian 1.14: %-5s %s" % (
                c, got["re-check"][c], got["door"][c], got["1.14"][c], "as registered" if all(ok[c + " " + w] for w in got) else "DIFFERS"))
    return all(ok.values()), [k for k in ok if not ok[k]]


# ----------------------------------------------------------------------------------------------------------------- P4: the catalogue

def p4(X, librarian=None, quiet=False):
    ok, i = {}, ID["R1"]

    def note(name, good, text):
        ok[name] = bool(good)
        if not quiet:
            print("P4 %-10s %-150s %s" % (name, text, "as registered" if good else "DIFFERS"))

    def book(s, at):
        cat = s.L.fold(s.L.read_ledger(), s.L.parse_iso(at))
        return cat, cat["entries"][0]
    s = shelf([paper(i, T)], librarian)
    _, before = book(s, AT)
    run(s, Arxiv({i: [T, U]}))
    cat, e = book(s, AT)
    found = [x["id"] for x in s.L.query(cat, ["study", "things"])] == [e["id"]]
    note("renamed", (e["state"], e["last_pass_at"], cat["counts"], found) == ("RENAMED", before["last_pass_at"], {"RENAMED": 1}, True),
         "state %s, last passing check %s as before, counted %s, found by a search: %s" % (e["state"], e["last_pass_at"], R.canon(cat["counts"]), found))
    run(s, Arxiv({i: [T, U, T]}), at=LATER)
    _, e = book(s, LATER)
    note("back", (e["state"], e["last_pass_at"]) == ("FRESH", LATER), "the old title returns: %s, last passing check %s" % (e["state"], e["last_pass_at"]))
    rebuilt("P4 1", s, X)

    s = shelf([paper(i, T)], librarian, admitted=False)
    first = said(run(s, Arxiv({i: [T]}, {(i, 1): feed([])}), "admit_pending"), s)[i]
    state = book(s, AT)[1]["state"]
    then = said(run(s, Arxiv({i: [T]}), "admit_pending", LATER), s)[i]
    note("waits", (first, state, then) == ("UNREACHABLE", "UNREACHABLE", "ADMIT"), "an empty answer: %s, the candidate stays %s; asked again: %s" % (first, state, then))
    rebuilt("P4 2", s, X)

    s = shelf([paper(i, ARXIV[i][-1]) for i in TITLE], librarian, admitted=False)
    new = tally(said(run(s, Arxiv(ARXIV), "admit_pending"), s))
    rebuilt("P4 3", s, X)
    s = shelf([paper(i, TITLE[i]) for i in CHANGED], librarian, admitted=False)
    old = tally(said(run(s, Arxiv(ARXIV), "admit_pending"), s))
    rebuilt("P4 4", s, X)
    note("door", (new, old) == ('{"ADMIT":179}', '{"REJECT_CHECK_FAILED":6}'), "today's titles: %s; the six old titles: %s" % (new, old))
    return all(ok.values()), [k for k in ok if not ok[k]]


# ----------------------------------------------------------------------------------------------------- P5: evidence that does not fit

LICENCE = {"kind": "model", "claim": "constructed: licence", "title": "licence", "source": {"url": "https://example.invalid/m", "ref": "hf:m"},
           "check": {"type": "api_field", "format": "json", "field": "tags", "url": "https://example.invalid/api/m", "equals": "license:mit"}}
FIXED = paper("9999.00100v1", T)  # one fixed version: about a title, but not about a paper by the note's definition


def evidence(titles, i, **kw):
    """What the librarian stores after it has seen these titles."""
    return dict({"key": "api_field:" + API + i, "status": 200, "sha256": "0" * 64, "format": "atom", "field": "entry/title",
                 "value": titles[-1], "version": len(titles), "older": titles[:-1]}, **kw)


def without(o, *keys):
    return {k: v for k, v in o.items() if k not in keys}


def v_cases():
    """name -> (entry, decision, evidence, the verdict it must get, the honest evidence or decision that belongs there)"""
    r0, r1, r5, r3 = ID["R0"], ID["R1"], ID["R5"], ID["R3"]
    tag = {"key": "api_field:" + LICENCE["check"]["url"], "status": 200, "sha256": "0" * 64, "format": "json", "field": "tags", "value": ["license:mit"]}
    fixed = without(evidence([T], "9999.00100v1"), "version", "older")
    one, three = evidence([T, U], r1), evidence([S, T, U], r3)
    return {
        "V1": ("R1", "FAIL", without(one, "version", "older"), "DIVERGENT", ("RENAMED", one)),
        "V2": ("R3", "RENAMED", dict(three, older=[T]), "MALFORMED", ("RENAMED", three)),
        "V3": ("R0", "PASS", evidence([T], r0, version=0), "MALFORMED", ("PASS", evidence([T], r0))),
        "V4": ("licence", "PASS", dict(evidence([T], "x"), key=tag["key"], value="license:mit"), "DIVERGENT", ("PASS", tag)),
        "V5": ("R1", "FAIL", one, "DIVERGENT", ("RENAMED", one)),
        "V6": ("R5", "RENAMED", evidence([S, U], r5), "DIVERGENT", ("FAIL", evidence([S, U], r5))),
        "V7": ("R0", "RENAMED", evidence([T], r0), "DIVERGENT", ("PASS", evidence([T], r0))),
        "V8": ("R0", "FAIL", evidence([S, U], r5), "DIVERGENT", ("PASS", evidence([T], r0))),
        "V9": ("R1", "RENAMED", dict(one, note="x"), "MALFORMED", ("RENAMED", one)),
        "V10": ("R1 waiting", "ADMIT", one, "DIVERGENT", ("REJECT_CHECK_FAILED", one)),
        "V11": ("fixed", "PASS", evidence([T], "9999.00100v1"), "DIVERGENT", ("PASS", fixed)),
        "V12": ("R0", "FAIL", {"key": "api_field:" + API + r0, "status": 404}, "DIVERGENT", ("PASS", evidence([T], r0))),
        "V13": ("R1", "FAIL", dict(one, older=[" "]), "MALFORMED", ("RENAMED", one)),  # V13 to V15: K3
        "V14": ("R0", "FAIL", evidence([""], r0), "MALFORMED", ("PASS", evidence([T], r0))),
        "V15": ("R1", "RENAMED", dict(one, parse_error="x"), "MALFORMED", ("RENAMED", one)),
        "VR": ("R1", "FAIL", dict(one, older=[S]), "RECONSTRUCTED", ("RENAMED", one)),
    }


def p5(X, librarian=None, quiet=False):
    if not REBUILT:  # asked for alone
        for fn in (p1, p2, p3, p4):
            fn(X, librarian, quiet=True)
    ok, shelves = dict(REBUILT), {}
    REBUILT.clear()
    if not quiet:
        print("P5 runs of P1 to P4 that %s rebuilds in full: %d of %d" % (X.VERSION, sum(ok.values()), len(ok)))
    entry = dict({c: paper(ID[c], T) for c in ("R0", "R1", "R3", "R5")}, licence=LICENCE, fixed=FIXED)
    for name, (which, word, obs, verdict, twin) in v_cases().items():
        got = []
        for decision, seen in ((word, obs), twin):
            waiting = which.endswith(" waiting")
            if which not in shelves:
                shelves[which] = shelf([entry[which.split()[0]]], librarian, not waiting)
            s = copy.copy(shelves[which])
            s.root = tempfile.mkdtemp(prefix="shelf_", dir=R.SCRATCH)
            s.lib = os.path.join(s.root, "library")
            shutil.copytree(shelves[which].lib, s.lib)
            e = {"id": R.events_of(R.read(s.lib, "ledger.jsonl"))[0]["id"], "at": AT, "policy": s.pid, "plog": s.plog(), "obs": s.keep(seen)}
            e.update({"event": "ADMIT"} if decision == "ADMIT" else {"event": "REJECT", "reason": decision} if waiting else {"event": "CHECK", "outcome": decision})
            s.add(e)
            rows, code, _ = s.examine(X)
            got.append((rows[-1][3], code))
        ok[name] = got == [(verdict, 0 if verdict == "RECONSTRUCTED" else 1), ("RECONSTRUCTED", 0)]
        if not quiet:
            print("P5 %-4s %-10s with that evidence: %-13s exit %d; its honest twin %s: %s exit %d   %s" % (
                name, word, got[0][0], got[0][1], twin[0], got[1][0], got[1][1], "as registered" if ok[name] else "DIFFERS, wanted " + verdict))
    return all(ok.values()), [k for k in ok if not ok[k]]


# --------------------------------------------------------------------------------------- P11: the page, P12: two rules in one ledger (K2)

PAGE = """const now = Date.parse(%s); %s
console.log(JSON.stringify(%s.map((e) => live(e)[0])));"""


def books():
    """One entry in each state the librarian can give, folded by the librarian itself."""
    L, now = R.from_source(R.source("librarian.py"), "librarian"), "2026-12-24T01:00:00Z"
    long_ago = {"AGING": "2026-08-20T00:00:00Z", "STALE": "2025-12-24T00:00:00Z"}
    after = {"FAILED": "FAIL", "DRIFTED": "DRIFT", "RENAMED": "RENAMED", "REVIEW_REQUIRED": "REVIEW", "UNREACHABLE": "UNREACHABLE"}
    ev = []
    for state in ("FRESH", "AGING", "STALE", "FAILED", "DRIFTED", "RENAMED", "REVIEW_REQUIRED", "UNREACHABLE", "REJECTED", "QUARANTINE", "SUPERSEDED"):
        e = {"id": state, "at": long_ago.get(state, "2026-12-23T00:00:00Z")}
        ev.append(dict(e, event="QUARANTINE", entry=paper(state, T)))
        if state == "REJECTED":
            ev.append(dict(e, event="REJECT", reason="REJECT_CHECK_FAILED", outcome="FAIL", twin="FAIL", note=""))
        elif state != "QUARANTINE":
            ev.append(dict(e, event="ADMIT", twin="FAIL", note=""))
        if state in after:
            ev.append(dict(e, event="CHECK", outcome=after[state]))
        if state == "SUPERSEDED":
            ev.append(dict(e, event="SUPERSEDE", by="FRESH"))
    es = L.fold(ev, L.parse_iso(now))["entries"]
    assert all(e["state"] == e["id"] for e in es) and len(es) == 11
    return now, es


def p11(X, librarian=None, quiet=False, page=None):
    """The state on the page's stamp, worked out by the page's own function."""
    if not shutil.which("node"):
        return None, ["it needs node"]
    text = (page or R.read(R.ROOT, "library.html")).decode()
    start = text.index("function live(e) {")
    now, es = books()
    program = PAGE % (json.dumps(now), text[start:text.index("\n}\n", start) + 3], json.dumps(es))
    shown = json.loads(subprocess.run(["node", "-e", program], capture_output=True, check=True).stdout)
    wrong = ["%s shown as %s" % (e["state"], x) for e, x in zip(es, shown) if x != e["state"]]
    if not quiet:
        print("P11 the page and the librarian agree on %d of %d states%s" % (len(es) - len(wrong), len(es), "".join("; " + w for w in wrong)))
    return not wrong, wrong


def p12(X, librarian=None, quiet=False):
    s = R.Shelf(b"".join(LEDGER), len(LEDGER), R.git(OLD + ":library/librarian.py")).approve()
    first = tally(said(run(s, Arxiv(ARXIV)), s))
    s.code = librarian or R.source("librarian.py")
    R.write(s.code, s.lib, "librarian.py")
    s.L = R.module(os.path.join(s.lib, "librarian.py"), "librarian")
    s.contract["code_allowlist"].append(R.sha(s.code))
    s.save_contract()
    s.pid = s.policy(approved="2026-12-24T01:30:00Z")
    s.activate(s.pid, at="2026-12-24T01:30:00Z")
    then = tally(said(run(s, Arxiv(ARXIV), at=LATER), s))
    rows, code, _ = s.examine(X)
    t = R.tally(rows, len(LEDGER))
    if not quiet:
        print("P12 under librarian 1.14: %s; after a second approval, under 1.15: %s; %s: %s; exit %d" % (first, then, X.VERSION, R.canon(t), code))
    ok = {"decisions": (first, then) == ('{"FAIL":6,"PASS":173}', '{"PASS":173,"RENAMED":6}'), "examined": t == {"RECONSTRUCTED": 358} and code == 0}
    return all(ok.values()), [k for k in ok if not ok[k]]


# ------------------------------------------------------------------------------------------------------------- P7: nothing older changes

def with_versions(answers):
    """The recorded answers of note 082's Amendment 7, each paper's title given version 1 and no older titles."""
    L = R.from_source(R.source("librarian.py"), "librarian")

    def about(k):
        return L.paper_of({"type": "api_field", "format": "atom", "field": "entry/title", "url": k.split(":", 1)[1]}) if k.startswith("api_field:") else None
    return {k: dict(o, version=1, older=[]) if about(k) and isinstance(o.get("value"), str) else o for k, o in answers.items()}


def p7():
    own = subprocess.run([sys.executable, "-B", os.path.join(R.ROOT, "scripts", "note088_reference.py")], capture_output=True)
    same = own.returncode == 0 and own.stdout == R.read(R.ROOT, "results", "note088", "run.txt")
    print("P7 note 088's script on its own code (%s) prints results/note088/run.txt: %s" % (OLD, same))
    recorded, held = R.recorded_answers, {}
    R.recorded_answers = lambda: with_versions(recorded())
    try:
        for name, fn in R.PREDICTIONS.items():
            with contextlib.redirect_stdout(io.StringIO()):
                held[name] = bool(fn())
    finally:
        R.recorded_answers = recorded
    print("P7 note 088's predictions on the code as it stands: %d of %d hold%s" % (sum(held.values()), len(held), "".join("; %s REFUTED" % n for n in held if not held[n])))
    a, b = json.loads(R.read(R.LIB, "schema", "note082_fields_3.json")), json.loads(R.read(R.LIB, "schema", "note082_fields_4.json"))
    o = b["observation"]
    new = [o["forms"].pop("paper", None), o["rules"].pop("paper", None), o["allowed_for"]["api_field"].remove("paper")]
    b["schema"], b["about"] = a["schema"], a["about"]
    print("P7 field table 4 without the form paper is field table 3: %s; the examiner names table 4: %s" % (
        a == b and None not in new[:2], new_examiner().TABLE_SHA256 == R.sha(R.read(R.LIB, "schema", "note082_fields_4.json"))))
    return same and all(held.values()) and a == b and new_examiner().TABLE_SHA256 == R.sha(R.read(R.LIB, "schema", "note082_fields_4.json"))


def new_examiner():
    return R.new_examiner()


# ------------------------------------------------------------------------------------------------------------ sabotage, planted defects

NOT_ASKED = [("        if n > 1:\n            ids =", "        if False:\n            ids =")]
MUTANTS = [
    ("N1 any older version is enough for RENAMED", "librarian", [('return "RENAMED" if any(norm(t) == norm(expected) for t in obs.get("older", ())) else "FAIL"', 'return "RENAMED" if obs.get("older") else "FAIL"')]),
    ("N2 the verdict ignores the older titles", "librarian", [('return "RENAMED" if any(norm(t) == norm(expected) for t in obs.get("older", ())) else "FAIL"', 'return "FAIL"')]),
    ("N3 the door lets an old title in", "librarian", [('if outcome in ("FAIL", "RENAMED"):', 'if outcome == "FAIL":')]),
    ("N4 the catalogue does not know the outcome", "librarian", [('if last == "RENAMED":', 'if last == "NEVER":')]),
    ("N5 RENAMED counts as a passing check", "librarian", [('            if ev["outcome"] == "PASS":\n', '            if ev["outcome"] in ("PASS", "RENAMED"):\n')]),
    ("N6 an answer about another paper is taken", "librarian", [('re.fullmatch(re.escape(paper) + r"v([1-9]\\d*)"', 're.fullmatch(r".*v([1-9]\\d*)"')]),
    ("N7 a missing version is ignored", "librarian", [("if set(held) != set(ids):", "if not held:"), ("[held[i] for i in ids]", "[held[i] for i in ids if i in held]")]),
    ("N8 no more than ten versions are asked for", "librarian", [('query?max_results=%d&id_list=%s" % (n, ",".join(ids))', 'query?id_list=%s" % ",".join(ids)')]),
    ("N9 letter case is ignored", "librarian", [("        if v is not None and norm(v) == norm(expected):", "        if v is not None and norm(v).lower() == norm(expected).lower():")]),
    ("N10 an empty answer means no such paper", "librarian", [("        if not m:  # nothing,", "        if not new:\n            return dict(obs, value=None)\n        if not m:  # nothing,")]),
    ("N11 a 404 counts against a paper", "librarian", [('return {"unreachable": "HTTP %d" % got["status"]} if paper and "status" in got else got', "return got")]),
    ("N12 the last of two titles wins", "librarian", [("if not _text(title.text) or len(title) or name in out:", "if not _text(title.text) or len(title):")]),
    ("N13 markup in a title is ignored", "librarian", [("if not _text(title.text) or len(title) or name in out:", "if not _text(title.text) or name in out:")]),
    ("X7 takes the old form for a paper", "examiner", [('(("field", "gone") if paper else ("paper",))', '(("gone",) if paper else ("paper",))')]),
    ("X8 does not count the older titles", "examiner", [('return form if form != "paper" or len(rest["older"]) == rest["version"] - 1 else None', "return form")]),
    ("X9 takes the form paper for any check", "examiner", [('(("field", "gone") if paper else ("paper",))', '(("field", "gone") if paper else ())')]),
    ("X10 takes the form gone for a paper", "examiner", [('(("field", "gone") if paper else ("paper",))', '(("field",) if paper else ("paper",))')]),
    ("X11 asks an older librarian for it, too", "examiner", [('hasattr(M, "paper_of") and M.paper_of(chk)', 'chk.get("field") == "entry/title"')]),
    ("X12 accepts an empty title", "examiner", [('all(is_text(x) for x in v))  # K3.1', 'all(is_str(x) for x in v))')]),
    ("X13 accepts one key too many", "examiner", [('"value" in rest and "older" not in rest and', '"value" in rest and')]),
    ("Z1 the page works out the state by itself", "page", [('if (!["FRESH", "AGING", "STALE"].includes(e.state)) return [e.state, null];', 'if (e.last_outcome === "FAIL") return ["FAILED", null];')]),
]


def sabotage():
    X = new_examiner()
    s = R.Shelf(b"".join(LEDGER), len(LEDGER), R.edited(R.source("librarian.py"), NOT_ASKED)).approve()
    got = said(run(s, Arxiv(ARXIV)), s)
    rows, code, _ = s.examine(X)
    t = R.tally(rows, len(LEDGER))
    print("SABOTAGE older versions are not asked for: %s; %s: %s; exit %d" % (tally(got), X.VERSION, R.canon(t), code))
    print("P5 %s" % ("HELD" if code == 0 else "REFUTED"))
    return 1 if t == {"MALFORMED": 31, "RECONSTRUCTED": 148} and code == 1 else 0


def mutants():
    killed = 0
    for name, where, edits in MUTANTS:
        src = R.edited(R.read(R.ROOT, "library.html") if where == "page" else R.source(where + ".py"), edits)
        X, lib = (R.from_source(src, "examiner"), None) if where == "examiner" else (new_examiner(), src)
        tests = (("P1", p1), ("P2", p2), ("P3", p3), ("P4", p4), ("P5", p5), ("P12", p12))
        runs = [("P11", R.tried(lambda: p11(X, None, True, src)))] if where == "page" else [(p, R.tried(lambda fn=fn: fn(X, lib, quiet=True))) for p, fn in tests]
        caught = [(p, w) for p, w in runs if w and not w.startswith("crash")]
        crashed = [(p, w) for p, w in runs if w.startswith("crash")]
        killed += bool(caught)
        print("%-46s %s%s" % (name, "caught by " + "; ".join("%s (%s)" % c for c in caught) if caught else "SURVIVED",
                              "   [and %s]" % "; ".join("%s: %s" % c for c in crashed) if crashed else ""))
    print("planted defects caught %d of %d" % (killed, len(MUTANTS)))
    return 0 if killed == len(MUTANTS) else 1


def mutants088():
    recorded = R.recorded_answers
    R.recorded_answers = lambda: with_versions(recorded())
    return R.mutants()


def main(argv):
    for flag, go in (("--sabotage", sabotage), ("--mutants", mutants), ("--mutants088", mutants088), ("--older", R.older)):
        if flag in argv:
            return go()
    X = new_examiner()
    predictions = {"P1": lambda: p1(X)[0], "P2": lambda: p2(X)[0], "P3": lambda: p3(X)[0], "P4": lambda: p4(X)[0], "P5": lambda: p5(X)[0], "P6": p6, "P7": p7,
                   "P11": lambda: p11(X)[0], "P12": lambda: p12(X)[0]}
    held = {}
    for name in [a for a in argv if a in predictions] or predictions:
        held[name] = predictions[name]()
        print("%s %s" % (name, "HELD" if held[name] else "REFUTED" if held[name] is not None else "NOT RUN: it needs node"))
    print("VERDICT %d of %d as registered (P7's older digests: --older; P8 is the live run; P9 and P10 NOT RUN)" % (sum(map(bool, held.values())), len(held)))
    return 0 if all(held.values()) else 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    finally:
        shutil.rmtree(R.SCRATCH, ignore_errors=True)
