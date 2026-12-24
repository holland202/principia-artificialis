"""Attack on note 089, round 1. Cases: docs/NOTE089_ATTACK_1.md (597c832), written before the code was opened.

  python experiments/note089_attack/attack.py             every case; one line each; exit 1 if any differs from its expectation
  python experiments/note089_attack/attack.py --broken    two broken librarians; exit 0 only if section A catches both

No network: this file's own stand-in answers for arXiv (the one in scripts/note089_reference.py is its author's and is not used for section A).
Scratch copies only; every approval is a stand-in. Written by Claude (Anthropic, Opus 5.6), a run that did not build note 089, at Chad Holland's direction.
"""
import collections
import contextlib
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import note089_reference as N  # noqa: E402

R = N.R
T, U, S = "Alpha & Beta of Things", "Gamma of Things", "Delta of Things"
PID, OTHER = "2401.01234", "2401.09999"
AT, LATER, LAST = "2026-12-24T01:00:00Z", "2026-12-24T02:00:00Z", "2026-12-24T03:00:00Z"
ESC = "Alpha &amp; Beta of Things"
NEVER_AGAINST = {"PASS", "RENAMED", "UNREACHABLE"}


def entry(name, title_xml, base="http://arxiv.org/abs/"):
    return "<entry><id>%s%s</id><title>%s</title></entry>" % (base, name, title_xml)


def page(*entries):
    return ('<?xml version="1.0" encoding="UTF-8"?><feed xmlns="http://www.w3.org/2005/Atom"><title>query</title>%s</feed>' % "".join(entries)).encode()


class Answers:
    """The first, second, ... question gets the first, second, ... answer: bytes, an HTTP status, or an exception."""

    def __init__(self, *answers):
        self.answers, self.asked = answers, []

    def __call__(self, request, timeout=None):
        got = self.answers[len(self.asked)]
        self.asked.append(request.full_url)
        if isinstance(got, BaseException):
            raise got
        if isinstance(got, int):
            raise urllib.error.HTTPError(request.full_url, got, "", {}, None)
        body = io.BytesIO(got)
        body.status = 200
        return body

    @contextlib.contextmanager
    def played(self):
        real = urllib.request.urlopen, time.sleep
        urllib.request.urlopen, time.sleep = self, lambda seconds: None
        try:
            yield self
        finally:
            urllib.request.urlopen, time.sleep = real


def v(n, t, i=PID):
    return entry("%sv%d" % (i, n), t)


OLDSTYLE = "math.GT/0309136"
A = {  # case -> (paper id, answers, allowed outcomes at the re-check)
    "A1": (PID, [page(entry("incorrect_id_format_for_x", "Error", "http://arxiv.org/api/errors#"))], {"UNREACHABLE"}),
    "A2": (PID, [page(entry(PID, U))], {"UNREACHABLE"}),
    "A3": (PID, [page(v(1, " "))], {"UNREACHABLE"}),
    "A4": (PID, [page(v(2, U)), page(v(1, ""))], {"UNREACHABLE"}),
    "A5": (OLDSTYLE, [page(v(1, ESC, "math/0309136"))], NEVER_AGAINST),
    "A6": (PID, [page(v(3, U)), page(v(2, S), v(1, ESC))], {"RENAMED"}),
    "A7": (PID, [page(v(2, U)), page(v(1, ESC, OTHER))], {"UNREACHABLE"}),
    "A8": (PID, [page(v(2, U)), 404], {"UNREACHABLE"}),
    "A9 500": (PID, [page(v(2, U)), 500], {"UNREACHABLE"}),
    "A9 timeout": (PID, [page(v(2, U)), TimeoutError("timed out")], {"UNREACHABLE"}),
    "A10 301": (PID, [301], {"UNREACHABLE"}),
    "A10 304": (PID, [304], {"UNREACHABLE"}),
    "A10 400": (PID, [400], {"UNREACHABLE"}),
    "A10 403": (PID, [403], {"UNREACHABLE"}),
    "A10 500": (PID, [500], {"UNREACHABLE"}),
    "A11": (PID, [page(v(1, ESC, OTHER), v(1, U))], {"FAIL", "UNREACHABLE"}),
    "A12": (PID, [page(v(1, ESC), v(2, U))], {"RENAMED", "UNREACHABLE"}),
    "A13": (PID, [page(v(1, ESC, PID + "0"))], {"UNREACHABLE"}),
    "A14": (PID, [page(v(0, ESC))], {"UNREACHABLE"}),
    "A15 space": (PID, [page(v(1, ESC.replace(" of ", " of\u00a0")))], {"PASS"}),
    "A15 entity": (PID, [page(v(1, "Alpha &#38; Beta of Things"))], {"PASS"}),
    "A15 cdata": (PID, [page(v(1, "<![CDATA[Alpha & Beta of Things]]>"))], {"PASS"}),
    "A16": (PID, [page(v(1, "Alpha &amp; Beta <i>of</i> Things"))], NEVER_AGAINST),
    "A17": (PID, [page(v(1, ESC))[:-20]], {"UNREACHABLE"}),
    "A18": (PID, [page(v(60, U)), page(v(1, ESC), *[v(k, "%s %d" % (S, k)) for k in range(2, 60)])], {"RENAMED"}),
}


def show(rows):
    bad = [r for r in rows if not r[3]]
    for name, got, want, ok in rows:
        print("%-22s %-58s expected %-44s %s" % (name, got, want, "as expected" if ok else "DIFFERS"))
    return bad


def section_a(X, librarian=None):
    rows = []
    for name, (i, answers, want) in A.items():
        s = N.shelf([N.paper(i, T)], librarian)
        web = Answers(*answers)
        got = list(N.said(N.run(s, web), s).values())[0]
        ex, code, _ = s.examine(X)
        d = N.shelf([N.paper(i, T)], librarian, admitted=False)
        door = list(N.said(N.run(d, Answers(*answers), "admit_pending"), d).values())[0]
        door_ok = {"PASS": "ADMIT", "UNREACHABLE": "UNREACHABLE"}.get(got, "REJECT_CHECK_FAILED") == door
        rows.append((name, "%s, door %s, examiner %s" % (got, door, ex[-1][3]), "/".join(sorted(want)), got in want and door_ok and ex[-1][3] == "RECONSTRUCTED" and code == 0))
        if name == "A6":
            e = json.loads(R.read(s.lib, "observations", R.events_of(R.read(s.lib, "ledger.jsonl"))[-1]["obs"] + ".json"))
            rows.append(("A6 order", R.canon(e["older"]), R.canon([T, S]), e["older"] == [T, S]))
    return rows


def judged(X, e, outcome, obs):
    s = N.shelf([e])
    s.add({"event": "CHECK", "id": R.events_of(R.read(s.lib, "ledger.jsonl"))[0]["id"], "at": AT, "policy": s.pid, "plog": s.plog(), "obs": s.keep(obs), "outcome": outcome})
    return s.examine(X)[0][-1][3]


def section_b(X):
    e, one = N.paper(PID, T), N.evidence([T, U], PID)
    first = N.evidence([T], PID)
    tag = {"key": "api_field:" + N.LICENCE["check"]["url"], "status": 200, "sha256": "0" * 64, "format": "json", "field": "tags", "value": ["license:gpl"]}
    key = {"key": one["key"]}
    M, D = {"MALFORMED"}, {"DIVERGENT"}
    not_ok = {"MALFORMED", "DIVERGENT"}
    cases = {
        "B0 honest": (e, "RENAMED", one, {"RECONSTRUCTED"}),
        "B1": (e, "PASS", dict(first, version=True), M),
        "B2": (e, "RENAMED", dict(one, version=2.0), M),
        "B3": (e, "RENAMED", dict(one, older="T"), M),
        "B4 null": (e, "FAIL", dict(one, older=[None]), M),
        "B4 number": (e, "FAIL", dict(one, older=[7]), M),
        "B5 short": (e, "RENAMED", dict(one, sha256="0" * 63), M),
        "B5 capitals": (e, "RENAMED", dict(one, sha256="A" * 64), M),
        "B6 text": (e, "RENAMED", dict(one, status="200"), M),
        "B6 true": (e, "RENAMED", dict(one, status=True), M),
        "B6 304": (e, "RENAMED", dict(one, status=304), M),
        "B7": (e, "RENAMED", dict(one, field="entry/id"), not_ok),
        "B8": (e, "FAIL", dict(one, older=[""]), not_ok),
        "B9": (N.LICENCE, "RENAMED", tag, D),
        "B10 FAIL": (e, "FAIL", dict(key, unreachable="x"), D),
        "B10 RENAMED": (e, "RENAMED", dict(key, unreachable="x"), D),
        "B11": (e, "FAIL", dict(first, value=""), not_ok),
        "B12 (later)": (e, "RENAMED", dict(one, parse_error="x"), M),  # added after the code was opened: V9's rule with another key
    }
    return [(n, g, "/".join(sorted(w)), g in w) for n, (en, out, ob, w) in cases.items() for g in [judged(X, en, out, ob)]]


def section_c():
    L = R.from_source(R.source("librarian.py"), "librarian")
    ev = R.events_of(R.read(R.LIB, "ledger.jsonl"))
    checks = {e["id"]: e["entry"]["check"] for e in ev if e["event"] == "QUARANTINE"}
    title = [c for c in checks.values() if c.get("type") == "api_field" and "arxiv.org" in c["url"]]
    odd = [c["url"] for c in title if not L.paper_of(c)]
    rows = [("C1", "%d arXiv checks in the ledger, %d not about a paper" % (len(title), len(odd)), "0 not about a paper", not odd)]
    for name, url in (("http", N.API.replace("https", "http") + PID), ("max_results", N.API + PID + "&max_results=1"),
                      ("order", N.API.replace("id_list=", "max_results=1&id_list=") + PID)):
        c = N.paper(PID, T)
        c["check"]["url"] = url
        s = N.shelf([c], admitted=False)
        in_door = list(N.said(N.run(s, Answers(page(v(1, ESC))), "admit_pending"), s).values())[0]
        then = list(N.said(N.run(s, Answers(page(v(2, U)), page(v(1, ESC))), at=LATER), s).values())[-1]
        rows.append(("C2 " + name, "problems %s; door %s; after a new title %s" % (L.candidate_problems(c), in_door, then), "a known limit: ADMIT, then FAIL", (in_door, then) == ("ADMIT", "FAIL")))
    return rows


def states(s, at):
    return {e["claim"].split("“")[1].rstrip("”."): (e["state"], e["decision"]) for e in s.L.fold(s.L.read_ledger(), s.L.parse_iso(at))["entries"]}


def section_e(X):
    rows = []
    s = N.shelf([N.paper(PID, T)])
    renamed = [page(v(2, U)), page(v(1, ESC))]
    N.run(s, Answers(*renamed))
    a = states(s, AT)[T][0]
    N.run(s, Answers(503), at=LATER)
    b = states(s, LATER)[T][0]
    rows.append(("E1", "%s, then %s" % (a, b), "never FRESH", "FRESH" not in (a, b)))
    N.run(s, Answers(page(v(2, U)), page(v(1, S))), at=LAST)
    c = states(s, LAST)[T][0]
    rows.append(("E2", "after the old title is gone: " + c, "FAILED", c == "FAILED"))

    s = R.Shelf(N.lines([dict(event="QUARANTINE", id=x["id"], at=x["at"], entry=x["entry"]) if x["event"] == "QUARANTINE" else x
                         for x in R.events_of(R.read(N.shelf([N.paper(PID, T)]).lib, "ledger.jsonl"))]), 2, R.git(N.OLD + ":library/librarian.py")).approve()
    old = list(N.said(N.run(s, Answers(renamed[0])), s).values())[0]
    pid14 = s.pid

    def switch(code, approved):
        s.code = code
        R.write(code, s.lib, "librarian.py")
        s.L = R.module(os.path.join(s.lib, "librarian.py"), "librarian")
        s.contract["code_allowlist"] = sorted(set(s.contract["code_allowlist"]) | {R.sha(code)})
        s.save_contract()
        s.pid = s.policy(approved=approved)
        s.activate(s.pid, at=approved)
    switch(R.source("librarian.py"), "2026-12-24T01:30:00Z")
    new = list(N.said(N.run(s, Answers(*renamed), at=LATER), s).values())[0]
    st = states(s, LATER)[T][0]
    rows.append(("E3", "%s under 1.14, %s under 1.15, state %s" % (old, new, st), "FAIL, RENAMED, RENAMED", (old, new, st) == ("FAIL", "RENAMED", "RENAMED")))
    switch(R.git(N.OLD + ":library/librarian.py"), "2026-12-24T02:30:00Z")
    back = list(N.said(N.run(s, Answers(renamed[0]), at=LAST), s).values())[0]
    ex, code, _ = s.examine(X)
    t = R.tally(ex, 2)
    rows.append(("E5", "back under 1.14: %s; examiner %s exit %d" % (back, R.canon(t), code), "all RECONSTRUCTED", t == {"RECONSTRUCTED": 3} and code == 0 and pid14 != s.pid))

    both = N.shelf([N.paper(PID, T)])
    both.add({"event": "QUARANTINE", "id": both.L.entry_id("paper", "arXiv:" + PID, N.paper(PID, U)["claim"]), "at": AT, "entry": N.paper(PID, U)})
    N.run(both, Answers(*renamed), at=AT)
    N.run(both, Answers(*renamed), "admit_pending", at=LATER)
    st = {k: x[0] for k, x in states(both, LATER).items()}
    rows.append(("E4", R.canon(st), "the old one RENAMED, the new one FRESH", st == {T: "RENAMED", U: "FRESH"}))
    return rows


def section_f(X):
    """Added after the code was opened: from note 088's rule to this one through approve.py itself, on the real ledger."""
    R.CODE = N.OLD
    s = R.approval_shelf()
    R.CODE = None

    def approve(at, now, link):
        name = R.quiet_main(s.A, ["propose"], now=at)[1].strip().splitlines()[-1].split()[-1]
        c = dict(R.said("I approve library policy " + name), html_url=link, created_at=now, updated_at=now)
        comments[link] = c
        return R.quiet_main(s.A, ["record", link], get=get, now=now)
    comments = {}

    def get(path):
        return next((c for k, c in comments.items() if k.endswith("-" + path.rsplit("/", 1)[1])), None)
    one = R.PR
    first = approve("2026-12-24T00:00:00Z", "2026-12-24T00:20:00Z", one)[0]
    s.full_run(R.recorded_answers())
    for f in (("examiner.py",), ("librarian.py",), ("approve.py",), ("schema", "note082_fields_4.json")):
        R.write(R.source(*f), s.lib, *f)
    s.L = R.module(os.path.join(s.lib, "librarian.py"), "librarian")
    sys.modules["librarian"] = s.L
    s.A = R.module(os.path.join(s.lib, "approve.py"), "approve")
    s.A.L = s.L
    between = R.quiet_main(s.A, ["check"], get=get, now=LATER)[0]
    try:
        s.L.rule_in_force(LATER)
        decided = "a rule is in force"
    except s.L.NothingDecided as e:
        decided = "nothing decided (%s)" % e.args[0]
    second = approve("2026-12-24T02:10:00Z", "2026-12-24T02:20:00Z", R.PR[:-1] + "2")
    after = R.quiet_main(s.A, ["check"], get=get, now=LAST)[0]
    s.full_run(N.with_versions(R.recorded_answers()), LAST)
    ex, code, _ = s.examine(X)
    t = R.tally(ex)
    return [("F1 between", "approvals %d, check exit %d, %s" % (first, between, decided), "0; check not 0; nothing decided", first == 0 and between != 0 and decided.startswith("nothing")),
            ("F2 after", "record exit %d, check exit %d, %s, exit %d" % (second[0], after, R.canon(t), code), "0, 0, nothing but RECONSTRUCTED and UNPINNED",
             (second[0], after, code) == (0, 0, 0) and set(t) <= {"RECONSTRUCTED", "UNPINNED", "RECORD"})]


BROKEN = {
    "unreadable counts as FAIL": [('            return {"unreachable": "%s: %s" % (type(e).__name__, str(e)[:160])}\n        return {"unreachable": "unknown check type"}',
                                   '            return {"status": 200, "sha256": "0" * 64, "value": "", "version": 1, "older": []}\n        return {"unreachable": "unknown check type"}')],
    "any paper will do": [('re.fullmatch(re.escape(paper) + r"v([1-9]\\d*)"', 're.fullmatch(r".*v([1-9]\\d*)"')],
}


def main():
    X = R.new_examiner()
    if "--broken" in sys.argv:
        caught = 0
        for name, edits in BROKEN.items():
            hit = [r[0] for r in section_a(X, R.edited(R.source("librarian.py"), edits)) if not r[3]]
            healthy = [r[0] for r in section_a(X) if not r[3]]
            new = [h for h in hit if h not in healthy]
            caught += bool(new)
            print("BROKEN %-28s caught by %s" % (name, ", ".join(new) or "NOTHING"))
        return 0 if caught == len(BROKEN) else 1
    rows = section_a(X) + section_b(X) + section_c() + section_e(X) + section_f(X)
    bad = show(rows)
    print("%d of %d as expected%s" % (len(rows) - len(bad), len(rows), "; DIFFERS: " + ", ".join(b[0] for b in bad) if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
