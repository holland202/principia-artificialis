"""note088 reference code: does every decision of the Veritas Library name its rule, its evidence and its approval?

  python scripts/note088_reference.py              P1 to P7, P10 to P13, P16, P19, P21 to P24, then VERDICT; exit 0 only if all hold
  python scripts/note088_reference.py --sabotage   the librarian names evidence it does not store; must exit 1
  python scripts/note088_reference.py --mutants    the 41 planted defects; exit 0 only if all are caught
  python scripts/note088_reference.py --older      P8: every recorded digest of note082 again (minutes)
  python scripts/note088_reference.py --activated  P9: the library's CI steps in a clone with the rule turned on (minutes)

Everything runs on scratch copies. The committed ledger, contract and stores are only read. Needs the git history (P1, P4,
P13 read registered versions from it). No network.
Stand-ins (M4): every approval here is written by Claude and carries the name of the contract's approver only so that the
rules can be exercised. None of them is an approval. The constructed entries, answers and GitHub comments are Claude's too.
Written by Claude (Anthropic, Opus 5.6) at Chad Holland's direction. Self-tested.
"""
import collections
import copy
import hashlib
import importlib.util
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "library")
BASE = "38ec5c6"  # librarian 1.13 and examiner 5, by git
OLD_LIBRARIAN = "28d40c6e51cd60c99591eab04203cd64f3f8d30fa57ba6760aa42c1eb94bdafb"
OLD_EXAMINER = "6ae8dc7acc7a6025c883e00c78ce37a9f4fdeeefb4062301df9989d4cc24b3ec"
EVENTS, LEDGER_SHA = 2018, "64774534383056f275d5eaec3eb12af4b9f3fe039e0f6eed529627aea4d96e24"
OLD_BOUNDARY = 1491
CODE = "bae7e1b"  # librarian 1.14, examiner 6, approve.py and field table 3: the code this note's results are about. None: the code as it stands
CHAD = "Chad Holland"
LINK = "https://example.invalid/stand-in"
T_APPROVED, T_LOGGED, T_RUN = "2026-12-24T00:00:00Z", "2026-12-24T00:10:00Z", "2026-12-24T01:00:00Z"
PINS = ("policy", "plog", "obs", "old_line", "new_line")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def read(*parts):
    with open(os.path.join(*parts), "rb") as fh:
        return fh.read()


def write(data, *parts):
    path = os.path.join(*parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data)


def git(spec, want=None):
    b = subprocess.run(["git", "show", spec], cwd=ROOT, capture_output=True, check=True).stdout
    assert want in (None, sha(b)), "%s is not the registered file" % spec
    return b


def source(*parts):
    """A file of library/ from the commit named by CODE, or as it stands now (note089 K1.3)."""
    return git("%s:library/%s" % (CODE, "/".join(parts))) if CODE else read(LIB, *parts)


def table():
    """Where the field table stands that approve.py names."""
    return "schema", re.search(rb'"(note082_fields_\d+\.json)"', source("approve.py")).group(1).decode()


def edited(raw, edits):
    """Source text with each edit's text replaced; an edit that does not fit is an error, never a silent no-op."""
    text = raw.decode("utf-8")
    for old, new in edits:
        assert text.count(old) == 1, "planted defect does not fit: %r stands %d times" % (old[:70], text.count(old))
        text = text.replace(old, new)
    return text.encode("utf-8")


def module(path, name):
    spec = importlib.util.spec_from_file_location("%s_%s" % (name, sha(path.encode())[:8]), path)
    m = importlib.util.module_from_spec(spec)
    old, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(m)
    finally:
        sys.dont_write_bytecode = old
    return m


SCRATCH = tempfile.mkdtemp(prefix="note088_")


def from_source(source, name):
    path = os.path.join(SCRATCH, "%s_%s.py" % (name, sha(source)[:16]))
    if not os.path.exists(path):
        write(source, path)
    return module(path, name)


def ledger_as_registered():
    raw = b"".join(read(LIB, "ledger.jsonl").splitlines(keepends=True)[:EVENTS])
    assert sha(raw) == LEDGER_SHA, "the first %d events are not the registered ones" % EVENTS
    return raw


def recorded_answers():
    return json.loads(read(ROOT, "results", "note082", "a7", "observations.json"))


DECLARED = json.loads(read(LIB, "mutable.json"))


class Shelf:
    """A scratch library: its own librarian file, ledger, contract, policy log and stores."""

    def __init__(self, ledger=b"", boundary=0, librarian=None, mutable=None):
        self.root = tempfile.mkdtemp(prefix="shelf_", dir=SCRATCH)
        self.lib = os.path.join(self.root, "library")
        self.code = librarian if librarian is not None else source("librarian.py")
        write(self.code, self.lib, "librarian.py")
        write(json.dumps(DECLARED if mutable is None else mutable).encode(), self.lib, "mutable.json")
        write(ledger, self.lib, "ledger.jsonl")
        lines = ledger.splitlines(keepends=True)
        self.contract = {"approvers": [CHAD], "boundary": {"lines": boundary, "sha256": sha(b"".join(lines[:boundary]))},
                         "code_allowlist": [sha(self.code)], "code_dir": "policy/code", "ledger": "ledger.jsonl",
                         "obs_dir": "observations", "policy_dir": "policy", "policy_log": "policy_log.jsonl"}
        self.save_contract()
        self.L = module(os.path.join(self.lib, "librarian.py"), "librarian")

    def save_contract(self):
        write(canon(self.contract).encode(), self.lib, "examiner_contract.json")

    def policy(self, mutable=None, code=None, by=CHAD, approved=T_APPROVED, rule="stand-in"):
        """Store a stand-in snapshot (and its code); returns its id."""
        code = self.code if code is None else code
        write(code, self.lib, "policy", "code", sha(code) + ".py")
        snap = canon({"schema": "note082-policy/1", "rule": rule, "librarian_sha256": sha(code), "approved_by": by,
                      "mutable": DECLARED if mutable is None else mutable, "resolvers": [CHAD], "approval_ref": LINK,
                      "approved_at": approved}).encode()
        write(snap, self.lib, "policy", sha(snap) + ".json")
        return sha(snap)

    def activate(self, pid, at=T_LOGGED, effective=None):
        with open(os.path.join(self.lib, "policy_log.jsonl"), "ab") as fh:
            fh.write((canon({"event": "POLICY", "id": pid, "at": at, "effective_from": effective or at}) + "\n").encode())

    def approve(self, **kw):
        self.pid = self.policy(**kw)
        self.activate(self.pid)
        return self

    def plog(self):
        raw = read(self.lib, "policy_log.jsonl")
        return [raw.count(b"\n"), sha(raw)]

    def step(self, name, answers, at=T_RUN):
        """answers: a dict of recorded answers, or an observer of this shelf's librarian."""
        ob = self.L.Observer(replay=answers) if isinstance(answers, dict) else answers
        new = getattr(self.L, name)(self.L.read_ledger(), ob, at, reasons=self.L.Reasons(self.L.rule_in_force(at), ob))
        self.L.append(new)
        return new

    def full_run(self, answers, at=T_RUN):
        return self.step("admit_pending", answers, at) + self.step("recheck_admitted", answers, at)

    def keep(self, obs):
        raw = canon(obs).encode() if not isinstance(obs, bytes) else obs
        write(raw, self.lib, "observations", sha(raw) + ".json")
        return sha(raw)

    def add(self, *events):
        """Append hand-made events (controls)."""
        with open(os.path.join(self.lib, "ledger.jsonl"), "ab") as fh:
            fh.write(b"".join((canon(e) + "\n").encode() for e in events))

    def examine(self, X):
        ex = X.Examiner(os.path.join(self.lib, "examiner_contract.json"))
        rows, code, _ = ex.run()
        return rows, code, ex.no_result


def tally(rows, start=0):
    return dict(sorted(collections.Counter(r[3] for r in rows[start:]).items()))


def without_pins(events):
    return [canon({k: v for k, v in e.items() if k not in PINS}) for e in events]


def old_run(events, answers, at=T_RUN, mutable=None):
    """The same full run by librarian 1.13, in memory."""
    O = from_source(git(BASE + ":library/librarian.py", OLD_LIBRARIAN), "librarian113")
    ob = O.Observer(replay=answers)
    first = O.admit_pending(events, ob, at, mutable=DECLARED if mutable is None else mutable)
    return first + O.recheck_admitted(events + first, ob, at, mutable=DECLARED if mutable is None else mutable)


def events_of(raw):
    return [json.loads(x) for x in raw.splitlines()]


# ----------------------------------------------------------------------------------------------- P1, P2, P3, P6: the real shelf

def real_shelf(librarian=None):
    """The committed ledger, everything in it behind the boundary, a stand-in approval, one full run on recorded answers."""
    s = Shelf(ledger_as_registered(), EVENTS, librarian).approve()
    return s, s.full_run(recorded_answers())


def candidates_as_registered():
    """The first quarantine line of each of the 414 entries; the ledger holds 32 of them twice."""
    first = {}
    for e in events_of(ledger_as_registered()):
        if e["event"] == "QUARANTINE":
            first.setdefault(e["id"], e)
    return list(first.values())


def empty_shelf(librarian=None):
    """Every candidate of the committed ledger quarantined anew on an empty shelf, one full run."""
    s = Shelf(b"".join((json.dumps(e, sort_keys=True, ensure_ascii=False) + "\n").encode() for e in candidates_as_registered()),
              0, librarian).approve()
    return s, s.full_run(recorded_answers())


def kinds(events):
    return collections.Counter(e["event"] + " " + e["reason"] if e["event"] == "REJECT" else
                               e["event"] + " " + e["outcome"] if e["event"] == "CHECK" else e["event"] for e in events)


def cost(s):
    folder = os.path.join(s.lib, "observations")
    sizes = [os.path.getsize(os.path.join(folder, f)) for f in os.listdir(folder)]
    return len(sizes), sum(sizes)


def p1():
    s, made = real_shelf()
    rows, code, _ = s.examine(from_source(git(BASE + ":library/examiner.py", OLD_EXAMINER), "examiner5"))
    t = tally(rows)
    print("P1 examiner 5 on the real shelf: %d decisions made; %s; exit %d" % (len(made), canon(t), code))
    kind = {e["id"]: e["entry"]["check"]["type"] for e in events_of(ledger_as_registered()) if e["event"] == "QUARANTINE"}
    print("   by check: %s" % canon(dict(collections.Counter("%s %s" % (kind[r[2]], r[3]) for r in rows[EVENTS:]))))
    return t == {"UNPINNED": EVENTS, "RECONSTRUCTED": 80, "MALFORMED": 302} and code == 1


def new_examiner():
    return from_source(source("examiner.py"), "examiner")


def p2(X, librarian=None, quiet=False):
    s, made = real_shelf(librarian)
    rows, code, no = s.examine(X)
    t = tally(rows)
    if not quiet:
        print("P2 %s on the same files: %s; exit %d" % (X.VERSION, canon(t), code))
        print("   the decisions: %s" % canon(dict(sorted(kinds(made).items()))))
        n, size = cost(s)
        raw = "".join(json.dumps(e, sort_keys=True, ensure_ascii=False) + "\n" for e in made)
        bare = "".join(json.dumps(json.loads(x), sort_keys=True, ensure_ascii=False) + "\n" for x in without_pins(made))
        print("   its cost: %d observation files, %d bytes; the names add %d bytes to %d bytes of ledger" % (
            n, size, len(raw.encode()) - len(bare.encode()), len(bare.encode())))
    return t == {"UNPINNED": EVENTS, "RECONSTRUCTED": 382} and code == 0


NEEDED = ("ADMIT", "REJECT REJECT_CHECK_FAILED", "REJECT REJECT_VACUOUS", "CHECK PASS", "CHECK UNREACHABLE")


def p3(X, librarian=None, quiet=False):
    s, made = empty_shelf(librarian)
    rows, code, no = s.examine(X)
    t, k = tally(rows), kinds(made)
    if not quiet:
        print("P3 from an empty shelf: %d candidates, %d decisions; %s; exit %d" % (t.get("RECORD", 0), len(made), canon(t), code))
        print("   the decisions: %s" % canon(dict(sorted(k.items()))))
    return t == {"RECORD": 414, "RECONSTRUCTED": len(made)} and code == 0 and all(k[x] for x in NEEDED)


def p6(X, librarian=None, quiet=False):
    s, made = real_shelf(librarian)
    raw = ledger_as_registered().splitlines(keepends=True)
    s.contract["boundary"] = {"lines": OLD_BOUNDARY, "sha256": sha(b"".join(raw[:OLD_BOUNDARY]))}
    s.save_contract()
    rows, code, no = s.examine(X)
    t = tally(rows)
    if not quiet:
        print("P6 the same files with the boundary left at %d: %s; exit %d" % (OLD_BOUNDARY, canon(t), code))
    return t == {"UNPINNED": OLD_BOUNDARY, "RECORD": 71, "MISSING": 456, "BLOCKED": 382} and code == 1


# ------------------------------------------------------------------------------------------------ a small constructed shelf

DOC = "guide.txt"
CMD = ["python", "scripts/k.py"]
WEB = "https://example.invalid/api/papers/1"
NAN = "https://example.invalid/api/numbers/1"
SMALL_DECLARED = {"scripts/k.py P2": [{"unit": "repos", "min": 1, "at": 0}]}


def candidate(kind, name, check):
    ref = "scripts/k.py" if check["type"] == "reproduce" else name
    return {"kind": kind, "claim": "constructed: " + name, "title": name, "check": check,
            "source": {"url": "https://example.invalid/" + ref, "ref": ref}}


def out(line):
    return {"type": "reproduce", "cmd": CMD, "expect_line": line}


FIVE, SIX = "P2: HELD -- counted (5 repos)", "P2: HELD -- counted (6 repos)"
SEVEN, NINE = "P2: HELD -- counted (7 repos)", "P3: HELD -- other (9 files)"
SMALL = {
    "guide": candidate("note", "guide", {"type": "file_contains", "path": DOC, "text": "a guide"}),
    "paper": candidate("paper", "paper", {"type": "api_field", "url": WEB, "field": "title", "equals": "Right title"}),
    "five": candidate("finding", "five", out(FIVE)),
    "nine": candidate("finding", "nine", out(NINE)),
    "wrong": candidate("paper", "wrong", {"type": "api_field", "url": WEB, "field": "title", "equals": "Wrong title"}),
    "empty": candidate("reference", "empty", {"type": "file_contains", "path": DOC, "text": " "}),
    "site": candidate("reference", "site", {"type": "exists", "url": WEB}),
}


def key(check):
    return {"reproduce": lambda: "reproduce:" + json.dumps(check["cmd"]), "file_contains": lambda: "file:" + check["path"]}.get(
        check["type"], lambda: check["type"] + ":" + check["url"])()


def field(value, status=200):
    return {"status": status, "sha256": sha(json.dumps(value).encode()), "value": value}


def named(answer, of="title"):
    """A web answer as it is stored: with the field it holds."""
    return dict(answer, format="json", field=of)


def ids(L, cands):
    return {n: L.entry_id(c["kind"], c["source"]["ref"], c["claim"]) for n, c in cands.items()}


def quarantine(L, cands, at="2026-12-23T00:00:00Z"):
    return [{"event": "QUARANTINE", "id": i, "at": at, "entry": cands[n]} for n, i in ids(L, cands).items()]


ANSWERS = {"file:" + DOC: {"text": "this is a guide to the shelf\n"}, "api_field:" + WEB: field("Right title"),
           "reproduce:" + json.dumps(CMD): {"rc": 0, "lines": [FIVE, NINE]}}
LATER = {"file:" + DOC: {"missing": True}, "api_field:" + WEB: {"status": 404},
         "reproduce:" + json.dumps(CMD): {"rc": 0, "lines": [SIX, NINE, NINE]}}


def small_shelf(librarian=None, more=None, mutable=None):
    """Seven constructed candidates and four runs, so that every decision and every form of evidence occurs: a first run; one
    where the file is gone, the page is gone, a number moved and a line is printed twice; a new candidate that supersedes an
    old one; one on a machine without network."""
    cands = dict(SMALL, **(more or {}))
    M = from_source(source("librarian.py"), "librarian") if librarian is None else from_source(librarian, "librarian")
    raw = b"".join((canon(e) + "\n").encode() for e in quarantine(M, cands))
    s = Shelf(raw, 0, librarian, mutable).approve(mutable=SMALL_DECLARED)
    made = [s.full_run(ANSWERS, "2026-12-24T01:00:00Z"), s.full_run(LATER, "2026-12-24T02:00:00Z")]
    six = {"six": candidate("finding", "six", out(SIX))}
    s.add(*quarantine(s.L, six, "2026-12-24T02:30:00Z"))
    now = dict(ANSWERS, **{"reproduce:" + json.dumps(CMD): {"rc": 0, "lines": [SIX, NINE]}})
    made += [s.full_run(now, "2026-12-24T03:00:00Z"), s.full_run({}, "2026-12-24T04:00:00Z")]
    s.ids = dict(ids(s.L, cands), **ids(s.L, six))
    return s, made


def small_shelf_with_review(librarian=None):
    """The small shelf, then a person settles the open review of "nine"."""
    s, made = small_shelf(librarian)
    L, at = s.L, "2026-12-24T05:00:00Z"
    ob = L.Observer(replay={})
    done = L.resolve(L.read_ledger(), s.ids["nine"], "ADMIT", CHAD, LINK, at, reasons=L.Reasons(L.rule_in_force(at), ob))
    if done:
        L.append([done])
    return s, made, done


def p4(librarian=None, quiet=False):
    ok, seen = True, []
    s, made = real_shelf(librarian)
    seen.append(("real shelf", made, old_run(events_of(ledger_as_registered()), recorded_answers())))
    s, made = empty_shelf(librarian)
    seen.append(("empty shelf", made, old_run(candidates_as_registered(), recorded_answers())))
    s, runs = small_shelf(librarian)
    led = events_of(read(s.lib, "ledger.jsonl"))
    past = [e for e in led if e["event"] == "QUARANTINE" and e["at"] < "2026-12-24T01:00:00Z"]
    for i, (answers, at) in enumerate(((ANSWERS, "2026-12-24T01:00:00Z"), (LATER, "2026-12-24T02:00:00Z"),
                                       (dict(ANSWERS, **{"reproduce:" + json.dumps(CMD): {"rc": 0, "lines": [SIX, NINE]}}),
                                        "2026-12-24T03:00:00Z"), ({}, "2026-12-24T04:00:00Z"))):
        if i == 2:
            past += [e for e in led if e["event"] == "QUARANTINE" and e["at"] == "2026-12-24T02:30:00Z"]
        old = old_run(past, answers, at, SMALL_DECLARED)
        seen.append(("small shelf, run %d" % (i + 1), runs[i], old))
        past += old
    for name, new, old in seen:
        same = without_pins(new) == without_pins(old)
        ok &= same and bool(new)
        if not quiet:
            print("P4 %-19s %3d decisions by 1.14, %3d by 1.13: %s" % (name, len(new), len(old), "the same, in order" if same else "DIFFERENT"))
    return ok


def p7_honest(X, librarian=None, quiet=False):
    s, made, done = small_shelf_with_review(librarian)
    rows, code, no = s.examine(X)
    k = kinds(sum(made, []))
    if not quiet:
        print("P7 the small shelf, all honest: %s; exit %d" % (canon(tally(rows)), code))
        print("   the decisions: %s, RESOLVE %d" % (canon(dict(sorted(k.items()))), bool(done)))
    return done is not None and code == 0 and all(k[x] for x in NEEDED + ("CHECK FAIL", "CHECK DRIFT", "CHECK REVIEW", "SUPERSEDE"))


def p7_unstorable(X, librarian=None, quiet=False):
    """D2's own case: the page answers with a number that JSON cannot write. 1.13 would admit it on a match in memory."""
    odd = {"number": candidate("paper", "number", {"type": "api_field", "url": NAN, "field": "x", "equals": "nan"})}
    M = from_source(source("librarian.py"), "librarian")
    s = Shelf(b"".join((canon(e) + "\n").encode() for e in quarantine(M, odd)), 0, librarian).approve()
    answer = {"api_field:" + NAN: {"status": 200, "sha256": sha(b"NaN"), "value": float("nan")}}
    made = s.full_run(answer)
    old = old_run(quarantine(M, odd), answer)
    rows, code, _ = s.examine(X)
    if not quiet:
        print("P7 what cannot be stored: 1.14 %s, 1.13 %s; %s; exit %d" % (
            canon(dict(kinds(made))), canon(dict(kinds(old))), canon(tally(rows)), code))
    return dict(kinds(made)) == {"CHECK UNREACHABLE": 1} and code == 0


# ------------------------------------------------------------------------------------------------------------ P5: no rule, no decision

CLI_NOW = {"approved": "2026-12-01T00:00:00Z"}
F_REASON = {"F0": None, "F1": "policy_log", "F2": "policy_log", "F3": "no_rule_in_force", "F4": "no_rule_in_force",
            "F5": "no_rule_in_force", "F6": "snapshot", "F7": "snapshot", "F8": "code", "F9": "allowlist",
            "F10": "log_ahead_of_clock", "F11": "policy_log", "F12": "contract"}


def f_case(name, librarian=None):
    """A scratch library with something to decide, and one thing wrong with its approval. Run from its command line."""
    guide = SMALL["guide"]
    s = Shelf(b"", 0, librarian)
    admitted = candidate("note", "other", {"type": "file_contains", "path": DOC, "text": "shelf"})
    q = quarantine(s.L, {"guide": guide, "other": admitted}, "2026-11-30T00:00:00Z")
    legacy = q[1:] + [{"event": "ADMIT", "id": q[1]["id"], "at": "2026-11-30T01:00:00Z"}]
    raw = b"".join((canon(e) + "\n").encode() for e in legacy + q[:1])
    write(raw, s.lib, "ledger.jsonl")
    s.contract["boundary"] = {"lines": 2, "sha256": sha(b"".join(raw.splitlines(keepends=True)[:2]))}
    write(b"this is a guide to the shelf\n", s.root, DOC)
    for cmd in (["init", "-q"], ["add", DOC]):  # since K1.2 only files that git tracks are read
        subprocess.run(["git"] + cmd, cwd=s.root, check=True)
    log = os.path.join(s.lib, "policy_log.jsonl")
    kw = {"approved": "2026-12-01T00:00:00Z"}
    if name == "F4":
        kw["by"] = "Somebody Else"
    if name == "F8":
        kw["code"] = git(BASE + ":library/librarian.py", OLD_LIBRARIAN)
        s.contract["code_allowlist"].append(OLD_LIBRARIAN)
    pid = s.policy(**kw)
    if name == "F2":
        write(b"", log)
    elif name == "F3":
        s.activate(pid, "2026-12-01T01:00:00Z", "2099-01-01T00:00:00Z")
    elif name == "F5":
        s.activate(pid, "2026-12-01T01:00:00Z", "2026-12-01T00:30:00Z")
    elif name != "F1":
        s.activate(pid, "2026-12-01T01:00:00Z")
    snap = os.path.join(s.lib, "policy", pid + ".json")
    if name == "F6":
        os.remove(snap)
    if name == "F7":
        b = read(snap)
        write(b.replace(b"stand-in", b"stand-on", 1), snap)
    if name == "F9":
        s.contract["code_allowlist"] = []
    if name == "F10":
        s.activate(pid, "2099-01-01T00:00:00Z")
    if name == "F11":
        write(read(log)[:-1], log)
    s.save_contract()
    if name == "F12":
        write(b"{", s.lib, "examiner_contract.json")
    return s


def snapshot_of(s):
    folder = os.path.join(s.lib, "observations")
    return sha(read(s.lib, "ledger.jsonl")), sorted(os.listdir(folder)) if os.path.isdir(folder) else []


def p5(X, librarian=None, quiet=False):
    ok = {}
    for name, reason in F_REASON.items():
        s = f_case(name, librarian)
        before, got = snapshot_of(s), []
        for cmd in ("admit", "recheck"):
            r = subprocess.run([sys.executable, "-B", os.path.join(s.lib, "librarian.py"), cmd], capture_output=True, text=True, cwd=s.root)
            if "Traceback" in r.stderr:  # a planted defect that crashes is not caught
                raise RuntimeError(r.stderr.strip().splitlines()[-1])
            got.append((r.returncode, r.stdout.strip().splitlines()[0] if r.stdout.strip() else r.stderr.strip()[-80:]))
        same = snapshot_of(s) == before
        if reason is None:
            rows, code, _ = s.examine(X)
            ok[name] = [g[0] for g in got] == [0, 0] and not same and code == 0 and tally(rows, 2) == {"RECONSTRUCTED": 3, "RECORD": 1}
        else:
            ok[name] = got == [(3, "NOTHING DECIDED: " + reason)] * 2 and same
        if not quiet:
            print("P5 %-3s %-60s %s" % (name, "; ".join("exit %d %s" % g for g in dict.fromkeys(got)), "as registered" if ok[name] else "DIFFERS"))
    return all(ok.values()), [n for n in ok if not ok[n]]


# ------------------------------------------------------------------------------------------------------------ P7: swapped evidence

def e_cases():
    """name -> (what to append or alter, the verdict it must get). Each returns the index of the row that is judged."""
    guide, paper = SMALL["guide"]["check"], SMALL["paper"]["check"]
    at = "2026-12-24T06:00:00Z"

    def check(entry, outcome, obs):
        def make(s):
            s.add({"event": "CHECK", "id": s.ids[entry], "at": at, "outcome": outcome, "policy": s.pid, "plog": s.plog(),
                   "obs": s.keep(obs)})
        return make

    def then(make, change):
        def both(s):
            make(s)
            last = events_of(read(s.lib, "ledger.jsonl"))[-1]
            change(os.path.join(s.lib, "observations", last["obs"] + ".json"))
        return both

    def supersede(lines):
        def make(s):
            seven = {"seven": candidate("finding", "seven", out(SEVEN))}
            i = ids(s.L, seven)["seven"]
            good = s.keep({"key": key(out(SEVEN)), "rc": 0, "lines": [SEVEN]})
            pins = {"policy": s.pid, "plog": s.plog()}
            s.add(*quarantine(s.L, seven, at),
                  dict({"event": "ADMIT", "id": i, "at": at, "obs": good}, **pins),
                  dict({"event": "SUPERSEDE", "id": s.ids["six"], "at": at, "by": i, "old_line": SIX, "new_line": SEVEN,
                        "obs": s.keep({"key": key(out(SEVEN)), "rc": 0, "lines": lines})}, **pins))
        return make

    def file(**kw):
        return dict({"key": key(guide)}, **kw)

    def web(**kw):
        return dict({"key": key(paper)}, **kw)

    good_text = "a guide, seen once more\n"
    run = {"key": key(out(SIX)), "rc": 0, "lines": [SIX]}
    honest_text = check("guide", "PASS", file(text=good_text))
    page = named(field("Right title"))
    return {
        "E1": (check("guide", "FAIL", file(skipped="not needed")), "DIVERGENT", check("guide", "FAIL", file(text="nothing here"))),
        "E2": (check("guide", "FAIL", file(rc=0, lines=["a guide"])), "DIVERGENT", check("guide", "FAIL", file(text="nothing here"))),
        "E3": (check("six", "UNREACHABLE", dict(run, unreachable="no answer")), "MALFORMED",
               check("six", "UNREACHABLE", {"key": run["key"], "unreachable": "no answer"})),
        "E4": (check("guide", "FAIL", file(missing=False)), "MALFORMED", check("guide", "FAIL", file(missing=True))),
        "E5": (check("paper", "PASS", web(**dict(page, status=500))), "MALFORMED", check("paper", "PASS", web(**page))),
        "E6": (then(honest_text, lambda path: write(read(path).replace(b"once", b"0nce"), path)), "TAMPERED", honest_text),
        "E7": (then(honest_text, os.remove), "MISSING", honest_text),
        "E8": (check("guide", "PASS", file(text="nothing here")), "DIVERGENT", honest_text),
        "E9": (supersede([NINE]), "DIVERGENT", supersede([SEVEN])),
        "E10": (check("paper", "FAIL", web(status=200)), "MALFORMED", check("paper", "FAIL", web(status=404))),
        "E11": (check("paper", "PASS", web(**dict(page, field="licence"))), "DIVERGENT", check("paper", "PASS", web(**page))),
    }


def p7(X, librarian=None, quiet=False):
    ok = {"honest": p7_honest(X, librarian, quiet), "unstorable": p7_unstorable(X, librarian, quiet)}
    blank, _ = small_shelf(librarian)
    for name, (bad, verdict, twin) in e_cases().items():
        got = []
        for make in (bad, twin):
            s = copy.copy(blank)
            s.root = tempfile.mkdtemp(prefix="shelf_", dir=SCRATCH)
            s.lib = os.path.join(s.root, "library")
            shutil.copytree(blank.lib, s.lib)
            make(s)
            rows, code, _ = s.examine(X)
            got.append((rows[-1][3], code, tally(rows[:-1]).keys() <= {"RECORD", "RECONSTRUCTED"}))
        ok[name] = got == [(verdict, 1, True), ("RECONSTRUCTED", 0, True)]
        if not quiet:
            print("P7 %-4s %-10s exit %d; its honest twin %-13s exit %d   %s" % (
                name, got[0][0], got[0][1], got[1][0], got[1][1], "as registered" if ok[name] else "DIFFERS, wanted %s" % verdict))
    s, _ = small_shelf(librarian)
    old = [e for e in events_of(read(s.lib, "ledger.jsonl")) if e["id"] == s.ids["guide"] and e.get("outcome") == "PASS"][0]
    s.add(dict(old, at="2026-12-31T00:00:00Z"))
    rows, code, _ = s.examine(X)
    ok["ER"] = (rows[-1][3], code) == ("RECONSTRUCTED", 0)
    if not quiet:
        print("P7 ER   %-10s exit %d: an observation of %s named for a decision of 2026-12-31 (the registered blind spot)" % (
            rows[-1][3], code, old["at"][:10]))
    return all(ok.values()), [n for n in ok if not ok[n]]


# ----------------------------------------------------------------------------------------------------- P10: only the owner's words

PR = "https://github.com/holland202/principia-artificialis/pull/257#issuecomment-1"
T_PROPOSED, T_SAID, T_NOW = "2026-12-24T00:00:00Z", "2026-12-24T00:20:00Z", "2026-12-24T00:30:00Z"
T_LATE = "2026-12-27T00:00:00Z"  # after every date that a constructed log holds


def approval_shelf(tool=None):
    """The real ledger in a scratch library where nothing is in force, with the approval tool and a proposal."""
    s = Shelf(ledger_as_registered(), OLD_BOUNDARY)
    s.contract["code_allowlist"] = []
    s.save_contract()
    write(source("examiner.py"), s.lib, "examiner.py")
    write(source(*table()), s.lib, *table())
    write(tool or source("approve.py"), s.lib, "approve.py")
    sys.modules["librarian"] = s.L  # the tool imports the librarian that stands beside it
    s.A = module(os.path.join(s.lib, "approve.py"), "approve")
    s.A.L = s.L
    return s


def quiet_main(A, argv, **kw):
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = A.main(argv, **kw)
    return code, buf.getvalue()


def said(body, **kw):
    """GitHub's answer for a comment, with the fields its API gives (constructed after today's real notes)."""
    c = {"id": 1, "html_url": PR, "user": {"login": "holland202", "type": "User"}, "performed_via_github_app": None,
         "created_at": T_SAID, "updated_at": T_SAID, "body": body}
    c.update(kw)
    return c


def a_cases(name):
    line = "I approve library policy " + name
    other = "I approve library policy " + "0" * 64

    def down(path):
        raise OSError("no network")

    def grow(s):
        s.add({"event": "QUARANTINE", "id": "x", "at": T_NOW, "entry": SMALL["guide"]})

    def change(which):
        return lambda s: write(read(s.lib, *which) + b"\n", s.lib, *which)
    return {  # name -> (GitHub's answer, link, what changes first, exit, a word of the reason)
        "A0": (said(line), PR, None, 0, "in force"),
        "A1": (said(line, performed_via_github_app={"slug": "claude"}), PR, None, 1, "through an app"),
        "A2": (said(line, performed_via_github_app={"slug": "chatgpt-codex-connector"}), PR, None, 1, "through an app"),
        "A3": ({k: v for k, v in said(line).items() if k != "performed_via_github_app"}, PR, None, 1, "not stated"),
        "A4": (said(line, user={"login": "somebody-else"}), PR, None, 1, "not by holland202"),
        "A5": (said(line, updated_at=T_NOW), PR, None, 1, "edited"),
        "A6": (said(other), PR, None, 1, "no proposal of that name"),
        "A7": (said("> " + line), PR, None, 1, "nothing else"),
        "A8": (said("```\n" + line + "\n```"), PR, None, 1, "nothing else"),
        "A9": (said(line + "\n\n" + other), PR, None, 1, "nothing else"),
        "A10": (said(line, created_at="2026-12-23T23:59:59Z", updated_at="2026-12-23T23:59:59Z"), PR, None, 1, "older"),
        "A11": (said(line), PR, grow, 1, "ledger"),
        "A12": (said(line), PR, change(("librarian.py",)), 1, "librarian_sha256"),
        "A13": (None, PR, None, 1, "gone"),
        "A14": (down, PR, None, 2, "could not be read"),
        "A15": (said(line), PR.replace("principia-artificialis", "vacuity_lint.py"), None, 1, "not a link"),
        "A16": (said(line + " for papers only"), PR, None, 1, "nothing else"),
        "A17": (said(line), PR, change(("examiner.py",)), 1, "examiner_sha256"),
        "A17t": (said(line), PR, change(table()), 1, "table_sha256"),
    }


def tree(folder):
    return {os.path.relpath(os.path.join(d, f), folder): sha(read(d, f)) for d, _, fs in os.walk(folder) for f in fs if "__pycache__" not in d}


def p10(X, tool=None, quiet=False):
    blank = approval_shelf(tool)
    code, text = quiet_main(blank.A, ["propose"], now=T_PROPOSED)
    name = text.strip().splitlines()[-1].split()[-1]
    if not quiet:
        print("P10 the proposal, for a person:\n   | " + "\n   | ".join(text.replace(name, name[:8] + "...").strip().splitlines()))
    ok = {}
    for case, (answer, link, first, want, word) in a_cases(name).items():
        s = approval_shelf(tool)
        quiet_main(s.A, ["propose"], now=T_PROPOSED)
        if first:
            first(s)
        before = tree(s.lib)
        code, text = quiet_main(s.A, ["record", link], get=answer if callable(answer) else (lambda path, a=answer: a), now=T_NOW)
        same = tree(s.lib) == before
        good = code == want and word in text and same == (want != 0)
        if case == "A0":  # and then the library runs under it, on the real ledger
            s.full_run(recorded_answers())
            rows, exit_code, _ = s.examine(X)
            ran = tally(rows)
            again = quiet_main(s.A, ["record", link], get=lambda path: answer, now=T_NOW)[0]
            states = [quiet_main(s.A, ["check"], get=g)[0] for g in (
                lambda path: answer, lambda path: dict(answer, body="withdrawn", updated_at=T_NOW), lambda path: None, a_cases(name)["A14"][0])]
            good = good and ran == {"UNPINNED": EVENTS, "RECONSTRUCTED": 382} and exit_code == 0 and again == 1 and states == [0, 1, 1, 2]
            text = "%s; then a full run: %s exit %d; the same comment again: exit %d; check: %s" % (
                text.strip()[:26], canon(ran), exit_code, again, states)
        ok[case] = good
        if not quiet:
            print("P10 %-4s exit %d  %-100s %s" % (case, code, text.strip().replace(name, name[:8] + "...")[:190], "as registered" if good else "DIFFERS"))
    return all(ok.values()), [n for n in ok if not ok[n]]


# --------------------------------------------------------------------------------------------- P11: two readers of one policy log

N_LOGS, SEED = 10000, 88


def p11(X, librarian=None, quiet=False, n=N_LOGS):
    s = Shelf(b"", 0, librarian)
    other = git(BASE + ":library/librarian.py", OLD_LIBRARIAN)
    s.contract["code_allowlist"].append(OLD_LIBRARIAN)
    s.save_contract()
    good = [s.policy(rule="one"), s.policy(rule="two", approved="2026-12-26T00:00:00Z")]
    foreign = s.policy(code=other)
    unlisted = s.policy(by="Somebody Else")
    altered = s.policy(rule="altered")
    b = read(s.lib, "policy", altered + ".json")
    write(b.replace(b"altered", b"alterad"), s.lib, "policy", altered + ".json")
    odd = canon({"schema": "note082-policy/1", "rule": "odd"}).encode()
    write(odd, s.lib, "policy", sha(odd) + ".json")
    pids = good * 3 + [foreign, foreign, unlisted, altered, sha(odd), "0" * 64]
    rng = random.Random(SEED)

    def day(d):
        return "2026-12-%02dT%02d:00:00Z" % (d, rng.randrange(24))

    seen, wrong, sample = collections.Counter(), [], []
    own = sha(s.code)
    for i in range(n):
        lines = []
        for _ in range(rng.randint(1, 6)):
            d = rng.randint(20, 28)
            row = {"event": "POLICY", "id": rng.choice(pids), "at": day(d), "effective_from": day(min(31, max(20, d + rng.randint(-1, 3))))}
            kind = rng.random()
            if kind < 0.03:
                row.pop(rng.choice(sorted(row)))
            elif kind < 0.05:
                row["at"] = "yesterday"
            lines.append(b"{broken" if 0.05 <= kind < 0.07 else canon(row).encode())
        raw = b"".join(x + b"\n" for x in lines)
        write(raw, s.lib, "policy_log.jsonl")
        at = day(rng.randint(22, 31))
        try:
            rule = s.L.rule_in_force(at)
            got = ("named", rule.id)
        except s.L.NothingDecided as e:
            got = (e.args[0], None)
        store = X.Store(s.lib, s.contract)
        later = any(t and t > at for t in (json.loads(x).get("at", "") if x != b"{broken" and json.loads(x).get("at") != "yesterday" else "" for x in lines))
        pid, why = X.select(lines, at, store, s.contract["approvers"])
        if later:
            want = ("log_ahead_of_clock", None)
        elif why:
            want = ("snapshot", None)
        elif pid is None:
            want = ("no_rule_in_force", None)
        elif store.policy(pid)[1]["librarian_sha256"] != own:
            want = ("code", None)
        else:
            want = ("named", pid)
        seen[got[0]] += 1
        if got != want:
            wrong.append((i, got, want))
        if len(sample) < 3 and got[0] == "named" and len(lines) > 2:
            sample.append((at, [x.decode()[:150] for x in lines], got[1][:8]))
    if not quiet:
        print("P11 %d random policy logs (seed %d): %s; the two readers differ on %d" % (n, SEED, canon(dict(sorted(seen.items()))), len(wrong)))
        for at, lines, pid in sample[:1]:
            print("   looked at: a decision at %s, answer %s, log:\n   | %s" % (at, pid, "\n   | ".join(lines)))
        for w in wrong[:5]:
            print("   DIFFERS %s" % (w,))
    return not wrong and all(seen[c] >= 100 for c in ("named", "no_rule_in_force", "snapshot", "code", "log_ahead_of_clock"))


# ------------------------------------------------------------------------------------------------------- P12: a run that is stopped

class Stopped(Exception):
    pass


def p12(X, librarian=None, quiet=False):
    """Stops a full run of the small shelf before its 1st, 2nd, ... write (every write and every rename)."""
    ok, stops, whole = True, 0, None
    while True:
        s = Shelf(b"".join((canon(e) + "\n").encode() for e in quarantine(from_source(source("librarian.py"), "librarian"), SMALL)),
                  0, librarian).approve(mutable=SMALL_DECLARED)
        L, left = s.L, [stops]

        def counted(fn):
            def go(*a, **kw):
                if left[0] == 0:
                    raise Stopped()
                left[0] -= 1
                return fn(*a, **kw)
            return go
        real_put, real_os = L.put, L.os

        class Os:
            def __getattr__(self, n):
                return counted(real_os.replace) if n == "replace" else getattr(real_os, n)
        L.put, L.os = counted(real_put), Os()
        steps, done = [("admit_pending", "2026-12-24T01:00:00Z"), ("recheck_admitted", "2026-12-24T01:30:00Z")], 0
        try:
            for name, at in steps:
                before = read(s.lib, "ledger.jsonl")
                s.step(name, ANSWERS, at)
                done += 1
        except Stopped:
            pass
        finally:
            L.put, L.os = real_put, real_os
        rows, code, _ = s.examine(X)
        fine = read(s.lib, "ledger.jsonl") == before if done < 2 else True
        fine = (fine and code in (0, 3)) or code == 0
        ok &= fine
        if not fine and not quiet:
            print("P12 stopped before write %d: exit %d, %s" % (stops + 1, code, canon(tally(rows))))
        if done == 2:
            break
        stops += 1
    if not quiet:
        print("P12 a full run of %d writes, stopped before each of them: %s" % (stops, "no decision ever names evidence that is not there" if ok else "LOOSE ENDS"))
    return ok and stops > 5


# --------------------------------------------------------------------------------------------------------- P13: git as the rival

def p13(quiet=False):
    """The 456 decisions of the gap, with nothing but the tree the growth run of 2026-12-15 started from."""
    start = "5aa9751^"
    old = from_source(git(start + ":library/librarian.py"), "librarian_growth")
    ev = events_of(ledger_as_registered())
    entry = {e["id"]: e["entry"] for e in ev if e["event"] == "QUARANTINE"}
    count = collections.Counter()
    for e in ev[OLD_BOUNDARY:]:
        if e["event"] == "QUARANTINE":
            continue
        chk = entry[e["id"]]["check"]
        count[chk["type"], "decisions"] += 1
        if chk["type"] != "file_contains":
            continue
        r = subprocess.run(["git", "show", "%s:%s" % (start, chk["path"])], cwd=ROOT, capture_output=True)
        seen = {"text": r.stdout.decode("utf-8", "replace")} if r.returncode == 0 else {"missing": True}
        result = old.judge(chk, seen, chk["text"])
        want = e.get("outcome", "PASS")
        count[chk["type"], "rebuilt" if result == want else "differs"] += 1
    c = {k: {b: n for (a, b), n in sorted(count.items()) if a == k} for k in ("api_field", "file_contains", "reproduce")}
    if not quiet:
        print("P13 git alone: every one of the %d decisions was made by %s; %s" % (sum(v["decisions"] for v in c.values()), old.VERSION, canon(c)))
        print("   the web answers were not kept, so none of those can be rebuilt; the printed output needs the old scripts run again (not done here)")
    return c["file_contains"] == {"decisions": 64, "rebuilt": 64} and c["api_field"] == {"decisions": 303} and c["reproduce"] == {"decisions": 89}


PREDICTIONS = {"P1": lambda: p1(), "P2": lambda: p2(new_examiner()), "P3": lambda: p3(new_examiner()), "P4": lambda: p4(),
               "P5": lambda: p5(new_examiner())[0], "P6": lambda: p6(new_examiner()), "P7": lambda: p7(new_examiner())[0], "P10": lambda: p10(new_examiner())[0], "P11": lambda: p11(new_examiner()),
               "P12": lambda: p12(new_examiner()), "P13": lambda: p13(), "P16": lambda: p16(new_examiner())[0], "P19": lambda: p19(), "P21": lambda: p21()[0], "P22": lambda: p22()[0],
               "P23": lambda: p23()[0], "P24": lambda: p24()[0]}


# --------------------------------------------------------------------------------------- P16: clarification K1, my own attacks

SECRET = "a guide MARK-THAT-MUST-NOT-BE-PUBLISHED\n"


def evidence_text(s):
    folder = os.path.join(s.lib, "observations")
    return b"".join(read(folder, f) for f in sorted(os.listdir(folder))).decode() if os.path.isdir(folder) else ""


def outcomes(made, names_):
    """name of the candidate -> what was decided first about it."""
    first = {}
    for e in made:
        first.setdefault(e["id"], e["event"] if e["event"] == "ADMIT" else e.get("reason") or e["event"] + " " + e["outcome"])
    return {n: first.get(i) for n, i in names_.items()}


def repo_shelf(librarian=None):
    """A scratch library inside a git repository of its own, beside files that must stay private."""
    s = Shelf(b"", 0, librarian).approve()
    outside = tempfile.mkdtemp(prefix="outside_", dir=SCRATCH)
    write(SECRET.encode(), outside, "private.txt")
    write(b"this is a guide to the shelf\n", s.root, DOC)
    write(("print(%r)\n" % FIVE).encode(), s.root, "scripts", "k.py")
    write(b"import sys\nprint(open(sys.argv[1]).read())\n", s.root, "scripts", "show.py")
    write(SECRET.encode(), s.root, "untracked.txt")
    os.symlink(os.path.join(outside, "private.txt"), os.path.join(s.root, "link.txt"))
    for cmd in (["init", "-q"], ["config", "user.name", "a guide MARK-THAT-MUST-NOT-BE-PUBLISHED"], ["add", DOC, "scripts/k.py", "scripts/show.py", "link.txt"]):
        subprocess.run(["git"] + cmd, cwd=s.root, check=True)
    s.outside = outside
    return s


def p16(X, librarian=None, tool=None, quiet=False):
    ok = {}

    def note(case, good, text):
        ok[case] = bool(good)
        if not quiet:
            print("P16 %-3s %-120s %s" % (case, text, "as registered" if good else "DIFFERS"))

    # W: one page, two fields, in every order the shelf can hold them
    page = json.dumps({"title": "Right title", "license": "mit"}).encode()
    orders, bad = set(), []
    for n in range(60):
        three = {"title": ("title", "Right title"), "wrong licence": ("license", "Right title"), "licence": ("license", "mit")}
        cands = {k: candidate("paper", "%s %d" % (k, n), {"type": "api_field", "url": WEB, "field": f, "equals": v}) for k, (f, v) in three.items()}
        M = from_source(librarian or source("librarian.py"), "librarian")
        order = tuple(sorted(cands, key=lambda k: ids(M, cands)[k]))
        if order in orders:
            continue
        orders.add(order)
        s = Shelf(b"".join((canon(e) + "\n").encode() for e in quarantine(M, cands)), 0, librarian).approve()

        class Web(s.L.Observer):
            def _fetch(self, check):
                return {"status": 200, "sha256": sha(page), "value": s.L.extract(page, "json", check["field"])}
        got = outcomes(s.step("admit_pending", Web()), ids(M, cands))
        rows, code, _ = s.examine(X)
        if got != {"title": "ADMIT", "wrong licence": "REJECT_CHECK_FAILED", "licence": "ADMIT"} or code != 0:
            bad.append((order, got, code))
    note("W", len(orders) == 6 and not bad, "%d orders of three candidates on one page; decided wrongly in %d" % (len(orders), len(bad)))

    # S, C: what may be read and run, because it is published
    s = repo_shelf(librarian)
    said_to = {"S0": DOC, "S1": ".git/config", "S2": os.path.relpath(os.path.join(s.outside, "private.txt"), s.root),
               "S3": os.path.join(s.outside, "private.txt"), "S4": "link.txt", "S5": "untracked.txt", "S6": "nowhere.txt"}
    cands = {c: candidate("note", c, {"type": "file_contains", "path": p, "text": "a guide"}) for c, p in said_to.items()}
    ran = os.path.join(s.root, "ran.txt")
    cands["C0"] = candidate("finding", "C0", {"type": "reproduce", "cmd": ["python", "scripts/k.py"], "expect_line": FIVE})
    cands["C1"] = candidate("finding", "C1", {"type": "reproduce", "cmd": ["python", "-c", "open(%r, 'w'); print(%r)" % (ran, FIVE)], "expect_line": FIVE})
    cands["C2"] = candidate("finding", "C2", {"type": "reproduce", "cmd": ["python", "scripts/show.py", os.path.join(s.outside, "private.txt")], "expect_line": FIVE})
    s.add(*quarantine(s.L, cands))
    got = outcomes(s.step("admit_pending", s.L.Observer(repo=s.root)), ids(s.L, cands))
    rows, code, _ = s.examine(X)
    kept = evidence_text(s)
    for c in sorted(cands):
        want = {"S0": "ADMIT", "S6": "REJECT_CHECK_FAILED", "C0": "ADMIT"}.get(c, "CHECK UNREACHABLE")
        quiet_too = "MARK-THAT" not in kept if c in ("S1", "S2", "S3", "S4", "S5", "C2") else not os.path.exists(ran) if c == "C1" else True
        note(c, got[c] == want and quiet_too and code == 0, "%s; %s" % (got[c], {
            "S": "private text in the evidence: %s" % ("MARK-THAT" in kept), "C": {"C0": "", "C1": "the command ran: %s" % os.path.exists(ran), "C2": "private text in the evidence: %s" % ("MARK-THAT" in kept)}.get(c)}[c[0]]))

    # Z: evidence without end
    s = Shelf(b"", 0, librarian).approve()
    s.add(*quarantine(s.L, {"guide": SMALL["guide"]}))
    made = s.step("admit_pending", {"file:" + DOC: {"text": "a guide " + "x" * 5000000}})
    rows, code, _ = s.examine(X)
    size = cost(s)[1]
    note("Z1", outcomes(made, ids(s.L, {"g": SMALL["guide"]}))["g"] == "CHECK UNREACHABLE" and code == 0 and size < 1000, "%s; %d bytes of evidence; exit %d" % (
        dict(kinds(made)), size, code))

    # H: the sentence and nothing else
    blank = approval_shelf(tool)
    _, text = quiet_main(blank.A, ["propose"], now=T_PROPOSED)
    line = text.strip().splitlines()[-1]
    for case, body, want in (("H0", "\n\n" + line + "\n\n", 0), ("H1", "Thank you, this helps.\n\n<!--\n" + line + "\n-->\n", 1), ("H2", "Looks good.\n\n" + line, 1)):
        s = approval_shelf(tool)
        quiet_main(s.A, ["propose"], now=T_PROPOSED)
        before = tree(s.lib)
        code, text = quiet_main(s.A, ["record", PR], get=lambda path, b=body: said(b), now=T_NOW)
        note(case, code == want and (tree(s.lib) == before) == (want != 0), "exit %d %s" % (code, text.strip()[:90]))

    # J: the judge that was approved is the judge in use
    for case, which in (("J0", None), ("J1", ("examiner.py",)), ("J2", table()), ("J3", ("examiner_contract.json",))):
        s = approval_shelf(tool)
        quiet_main(s.A, ["propose"], now=T_PROPOSED)
        quiet_main(s.A, ["record", PR], get=lambda path: said(line), now=T_NOW)
        if which:
            raw = read(s.lib, *which)
            write(raw.replace(b'"Chad Holland"', b'"Chad Holland", "Somebody Else"') if which[0] == "examiner_contract.json" else raw + b"\n", s.lib, *which)
        code, text = quiet_main(s.A, ["check"], get=lambda path: said(line))
        note(case, code == (1 if which else 0), "exit %d %s" % (code, "; ".join(text.strip().splitlines())[-100:]))
    return all(ok.values()), [n for n in ok if not ok[n]]


# ------------------------------------------------------------------------------------------------- P19: the reason on the slip

def p19(librarian=None, quiet=False):
    s, made = real_shelf(librarian)
    L = s.L
    ev = L.read_ledger()
    last = {e["id"]: e for e in ev if e["event"] != "QUARANTINE"}
    cat = {e["id"]: e for e in L.fold(ev, L.parse_iso(T_RUN))["entries"]}
    decided = {e["id"] for e in made}
    right = [i for i in decided if cat[i].get("because") == {k: last[i][k] for k in ("policy", "obs")}
             and L.stored(os.path.join(s.lib, "observations"), last[i]["obs"], ".json") is not None]
    others = [i for i in cat if i not in decided]
    before = L.fold(events_of(ledger_as_registered()), L.parse_iso(T_RUN))["entries"]
    small, runs = small_shelf(librarian)  # here entries are decided more than once
    again = {e["id"]: e for e in small.L.fold(small.L.read_ledger(), L.parse_iso("2026-12-25T00:00:00Z"))["entries"]}
    newest = {e["id"]: e for e in sum(runs, [])}
    follows = all(again[i]["because"] == {k: e[k] for k in ("policy", "obs")} for i, e in newest.items())
    if not quiet:
        print("P19 %d entries decided in this run, %d show the names of their last decision; %d others, %d of them show any; committed ledger: %d; the latest reason wins: %s" % (
            len(decided), len(right), len(others), sum("because" in cat[i] for i in others), sum("because" in e for e in before), follows))
    return len(decided) == len(right) == 382 and len(others) == 32 and not any("because" in cat[i] for i in others) \
        and not any("because" in e for e in before) and follows


# --------------------------------------------------------------------------- P21: clarification K5, a note about an approval

def p21(tool=None, quiet=False):
    ok = {}
    for case in ("V0", "V1", "V2", "V3", "V4", "V5"):
        s = approval_shelf(tool)
        lib = s.lib
        _, text = quiet_main(s.A, ["propose"], now=T_PROPOSED)
        real = said(text.strip().splitlines()[-1])
        told = said("Chad approved this policy.", performed_via_github_app={"slug": "claude"})
        answers = {PR: real, PR[:-1] + "2": told}

        def get(path):
            return dict(answers[PR[:-1] + path[-1]], html_url=PR[:-1] + path[-1])  # as GitHub does: each comment names its own link

        def by_hand(change, link=PR, record=True, first=False):
            """A policy that no approval stands behind, with everything beside it that the tool would write."""
            pid = json.loads(read(lib, "policy_log.jsonl").splitlines()[0])["id"]
            snap = json.loads(read(lib, "policy", pid + ".json"))
            snap.update(change)
            raw = canon(snap).encode()
            write(raw, lib, "policy", sha(raw) + ".json")
            if record:
                kept = json.loads(read(lib, "approvals", pid + ".json"))
                c = answers[link]
                kept.update(url=link, app=(c["performed_via_github_app"] or {}).get("slug"), body=c["body"])
                write(canon(kept).encode(), lib, "approvals", sha(raw) + ".json")
            row = (canon({"event": "POLICY", "id": sha(raw), "at": T_NOW, "effective_from": T_NOW}) + "\n").encode()
            log = read(lib, "policy_log.jsonl")
            write(row + log if first else log + row, lib, "policy_log.jsonl")
        quiet_main(s.A, ["record", PR], get=get, now=T_NOW)
        if case == "V1":
            by_hand({"approval_ref": PR[:-1] + "2"}, PR[:-1] + "2")
        elif case == "V2":
            by_hand({"mutable": {"scripts/note058_reference.py P2": [{"unit": "repos", "min": None}]}})
        elif case == "V3":
            by_hand({"approval_ref": PR[:-1] + "2"}, PR)
        elif case == "V4":
            by_hand({"rule": "older"}, record=False, first=True)
        elif case == "V5":  # the owner approves a second proposal; then somebody writes the first policy into the log again
            write(json.dumps({}).encode(), lib, "mutable.json")
            _, text = quiet_main(s.A, ["propose"], now="2026-12-25T00:00:00Z")
            second = said(text.strip().splitlines()[-1], created_at="2026-12-25T00:10:00Z", updated_at="2026-12-25T00:10:00Z")
            answers[PR[:-1] + "3"] = second
            assert quiet_main(s.A, ["record", PR[:-1] + "3"], get=get, now="2026-12-25T00:20:00Z")[0] == 0
            assert quiet_main(s.A, ["check"], get=get, now=T_LATE)[0] == 0, "two proper approvals must pass"
            old = json.loads(read(lib, "policy_log.jsonl").splitlines()[0])
            old.update(at="2026-12-26T00:00:00Z", effective_from="2026-12-26T00:00:00Z")
            write(read(lib, "policy_log.jsonl") + (canon(old) + "\n").encode(), lib, "policy_log.jsonl")
        code, text = quiet_main(s.A, ["check"], get=get, now=T_LATE)
        ok[case] = code == (0 if case == "V0" else 1)
        if not quiet:
            print("P21 %-3s exit %d  %-120s %s" % (case, code, "; ".join(re.sub("[0-9a-f]{56} ", "... ", x) for x in text.strip().splitlines())[:120],
                                                  "as registered" if ok[case] else "DIFFERS"))
    return all(ok.values()), [n for n in ok if not ok[n]]


# ------------------------------------------------------------------------- P22: clarification K6, one approval, used once, in its place

ELSEWHERE = PR.replace("/pull/257#", "/issues/1#")  # another page number, the same comment


def p22(tool=None, quiet=False):
    ok = {}
    for case in ("V6", "V7", "V8", "V9", "V10", "V11"):
        s = approval_shelf(tool)
        lib = s.lib
        first_line = quiet_main(s.A, ["propose"], now=T_PROPOSED)[1].strip().splitlines()[-1]
        answers = {"1": said(first_line)}

        def get(path):
            return dict(answers[path[-1]], html_url=PR[:-1] + path[-1])

        def log():
            return [json.loads(x) for x in read(lib, "policy_log.jsonl").splitlines()]

        def save_log(rows):
            write("".join(canon(r) + "\n" for r in rows).encode(), lib, "policy_log.jsonl")
        code, text = quiet_main(s.A, ["record", ELSEWHERE if case == "V10" else PR], get=get, now=T_NOW)
        A = log()[0]["id"]
        if case in ("V6", "V7", "V9", "V11"):  # the owner approves a second proposal
            write(json.dumps({}).encode(), lib, "mutable.json")
            line = quiet_main(s.A, ["propose"], now="2026-12-25T00:00:00Z")[1].strip().splitlines()[-1]
            answers["3"] = said(line, created_at="2026-12-25T00:10:00Z", updated_at="2026-12-25T00:10:00Z")
            assert quiet_main(s.A, ["record", PR[:-1] + "3"], get=get, now="2026-12-25T00:20:00Z")[0] == 0
            B, rows = log()[1]["id"], log()
        late = {"at": "2026-12-26T00:00:00Z", "effective_from": "2026-12-26T00:00:00Z"}
        if case == "V6":
            snap = dict(json.loads(read(lib, "policy", A + ".json")), approval_ref=ELSEWHERE)
            again = sha(canon(snap).encode())
            write(canon(snap).encode(), lib, "policy", again + ".json")
            write(canon(dict(json.loads(read(lib, "approvals", A + ".json")), url=ELSEWHERE)).encode(), lib, "approvals", again + ".json")
            save_log(rows + [dict(rows[0], id=again, **late)])
        elif case == "V7":
            save_log([dict(rows[0], **late), rows[1]])
        elif case == "V9":
            save_log(rows[:1])
        if case == "V8":
            before = tree(lib)
            code, text = quiet_main(s.A, ["record", PR], get=get, now=T_NOW)
            ok[case] = code == 1 and tree(lib) == before
            text = "%s; %d line(s) in the log" % (text.strip(), len(log()))
        elif case == "V10":
            other = approval_shelf(tool)
            quiet_main(other.A, ["propose"], now=T_PROPOSED)
            quiet_main(other.A, ["record", PR], get=get, now=T_NOW)
            same = tree(other.lib) == tree(lib)
            ok[case] = code == 0 and same
            text = "%s; the same files as with GitHub's own link: %s" % (text.strip(), same)
        else:
            code, text = quiet_main(s.A, ["check"], get=get, now=T_LATE)
            rules = s.L.rule_in_force(T_LATE).snapshot["mutable"]
            text = "%s rules; %s" % ("B" if rules == {} else "A", text.strip())
            ok[case] = code == {"V6": 1, "V7": 1, "V9": 0, "V11": 0}[case] and rules == ({} if case == "V11" else DECLARED)
        if not quiet:
            print("P22 %-3s exit %d  %-200s %s" % (case, code, "; ".join(re.sub("[0-9a-f]{56}\\b", "...", x) for x in text.splitlines())[:200],
                                                  "as required" if ok[case] else "DIFFERS"))
    return all(ok.values()), [n for n in ok if not ok[n]]


# ----------------------------------------------------------------- P23: clarification K6.4, two readers of the log, two old rules

def p23(tool=None, quiet=False):
    ok = {}
    for case, word in (("V12", ""), ("V13", ""), ("V14", "posted through an app"), ("V15", "the owner approved something else")):
        s = approval_shelf(tool)
        lib, answers = s.lib, {}

        def get(path):
            return dict(answers[path[-1]], html_url=PR[:-1] + path[-1])

        for n, day, declared in (("1", "24", DECLARED), ("2", "25", {}), ("3", "26", {"x": []}))[:{"V12": 2, "V13": 3}.get(case, 1)]:
            write(json.dumps(declared).encode(), lib, "mutable.json")
            line = quiet_main(s.A, ["propose"], now="2026-12-%sT00:00:00Z" % day)[1].strip().splitlines()[-1]
            t = "2026-12-%sT00:10:00Z" % day
            answers[n] = said(line, created_at=t, updated_at=t)
            assert quiet_main(s.A, ["record", PR[:-1] + n], get=get, now="2026-12-%sT00:20:00Z" % day)[0] == 0
        assert quiet_main(s.A, ["check"], get=get, now=T_LATE)[0] == 0, "proper approvals must pass"
        log = read(lib, "policy_log.jsonl")
        A = json.loads(log.splitlines()[0])
        snap, kept = (json.loads(read(lib, d, A["id"] + ".json")) for d in ("policy", "approvals"))
        if case == "V12":
            a, b = log.splitlines(keepends=True)
            log = a + b.replace(b'"POLICY"', b'"NOTE"')
        elif case == "V13":
            a, b, c = log.splitlines()
            log = a + b"\n" + b + b"\r" + c + b"\n"
        else:
            if case == "V14":
                t = "2026-12-25T00:10:00Z"
                answers["9"] = said("Chad approved this policy.", performed_via_github_app={"slug": "claude"}, created_at=t, updated_at=t)
                snap.update(approval_ref=PR[:-1] + "9", approved_at=t)
                kept.update(url=PR[:-1] + "9", app="claude", body=answers["9"]["body"], created_at=t, updated_at=t)
            else:
                snap["mutable"] = {}
            raw = canon(snap).encode()
            write(raw, lib, "policy", sha(raw) + ".json")
            write(canon(kept).encode(), lib, "approvals", sha(raw) + ".json")
            t = "2026-12-25T00:20:00Z"
            row = (canon(dict(A, id=sha(raw), at=t, effective_from=t)) + "\n").encode()
            log = log + row if case == "V14" else row
        write(log, lib, "policy_log.jsonl")
        code, text = quiet_main(s.A, ["check"], get=get, now=T_LATE)
        rules = s.L.rule_in_force(T_LATE).id == A["id"]
        ok[case] = code == 1 and word in text and rules == (case in ("V12", "V13"))
        if not quiet:
            print("P23 %-3s exit %d  %-215s %s" % (case, code, "; ".join(["A rules" if rules else "A does not rule"] + [
                re.sub("[0-9a-f]{56}\\b", "...", x) for x in text.strip().splitlines()])[:215], "as required" if ok[case] else "DIFFERS"))
    return all(ok.values()), [n for n in ok if not ok[n]]


# ------------------------------------------------------------------------------------------ P24: clarification K7, the log only grows

K7 = {"V16": (0, 1), "V17": (0, 1), "V18": (0, 1), "V19": (0, 1), "V20": (0, 0), "V21": (0, 0), "V22": (0, 2), "V23": (0, 0)}  # check, history


def p24(tool=None, quiet=False):
    """Each case in a small git repository of its own, with every step committed."""
    ok = {}
    for case, want in K7.items():
        s = approval_shelf(tool)
        log = os.path.join(s.lib, "policy_log.jsonl")
        answers = {}

        def run(*cmd, cwd=s.root):
            return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "init.defaultBranch=main"] + list(cmd),
                                  cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()

        def commit():
            run("add", "-A")
            run("commit", "-q", "--allow-empty", "-m", "step")
            return run("rev-parse", "HEAD")

        def get(path):
            return dict(answers[path[-1]], html_url=PR[:-1] + path[-1])

        def approve(n, day):
            """The owner approves what stands here now, with his n-th comment."""
            line = quiet_main(s.A, ["propose"], now="2026-12-%dT00:00:00Z" % day)[1].strip().splitlines()[-1]
            answers[n] = said(line, created_at="2026-12-%dT00:10:00Z" % day, updated_at="2026-12-%dT00:10:00Z" % day)
            assert quiet_main(s.A, ["record", PR[:-1] + n], get=get, now="2026-12-%dT00:20:00Z" % day)[0] == 0

        def asked(A=s.A):
            return tuple(quiet_main(A, [c], get=get, now="2026-12-30T00:00:00Z") for c in ("check", "history"))
        run("init", "-q")
        commit()
        seen = [asked()] if case == "V21" else []
        approve("1", 24)
        first, before = commit(), tree(s.lib)
        if case == "V21":
            seen.append(asked())
        if case == "V20":
            run("checkout", "-q", "-b", "side")
        if case not in ("V18", "V19"):
            write(json.dumps({}).encode(), s.lib, "mutable.json")
            approve("2", 25)
            commit()
        if case in ("V16", "V23"):
            write(read(log).splitlines(keepends=True)[0], log)
        elif case == "V17":
            for name in set(tree(s.lib)) - set(before):
                os.remove(os.path.join(s.lib, name))
            write(read(log).splitlines(keepends=True)[0], log)
        elif case == "V18":
            write(read(log).replace(b"T00:20:00Z", b"T00:15:00Z"), log)
        elif case == "V19":
            os.remove(log)
            commit()
            assert quiet_main(s.A, ["record", PR[:-1] + "1"], get=get, now="2026-12-26T00:00:00Z")[0] == 0
        elif case == "V20":
            run("checkout", "-q", "main")
            write(b"meanwhile\n", s.root, "other.txt")
            commit()
            run("merge", "-q", "--no-ff", "-m", "merge", "side")
        commit()
        A = s.A
        if case == "V22":
            shallow = os.path.join(tempfile.mkdtemp(prefix="shallow_", dir=SCRATCH), "clone")
            run("clone", "-q", "--depth", "1", "file://" + s.root, shallow, cwd=SCRATCH)
            sys.modules["librarian"] = module(os.path.join(shallow, "library", "librarian.py"), "librarian")
            A = module(os.path.join(shallow, "library", "approve.py"), "approve")
        if case == "V23":
            keep = read(log)
            run("reset", "-q", "--hard", first)
            assert read(log) == keep, "the shortened log is the log as it was after the first approval"
        seen.append(asked(A))
        got = [tuple(x[0] for x in pair) for pair in seen]
        ok[case] = got == [want] * len(seen)
        if not quiet:
            print("P24 %-3s check, history: %-24s %-150s %s" % (case, " ".join("%d, %d" % g for g in got), seen[-1][1][1].strip().splitlines()[-1][:150],
                                                               "as registered" if ok[case] else "DIFFERS"))
    return all(ok.values()), [n for n in ok if not ok[n]]


# -------------------------------------------------------------------------------------------- sabotage and the planted defects

NOT_STORED = [('if stored(self.folder, name, ".json") is None:', 'if False:'),
              ('seen = strict_json(stored(self.folder, self.cited, ".json"))', 'seen = dict(self.observer.observe(check), key=slot[0])')]


def sabotage():
    """The librarian names evidence that it never stored."""
    s, made = real_shelf(edited(source("librarian.py"), NOT_STORED))
    rows, code, _ = s.examine(new_examiner())
    t = tally(rows)
    print("SABOTAGE names without evidence: %s; exit %d" % (canon(t), code))
    print("P2 %s" % ("HELD" if code == 0 else "REFUTED"))
    return 1 if t == {"UNPINNED": EVENTS, "MISSING": 382} and code == 1 else 0


MUTANTS = [  # registered in note 088
    ("L1 names the newest log line whatever its date", "librarian", [("if a and a[0] <= at]", "if a]")]),
    ("L2 counts one log line too few", "librarian", [("[len(lines), sha256_hex(raw)]", "[len(lines) - 1, sha256_hex(raw)]")]),
    ("L3 judges what it saw, not what it stored", "librarian", [NOT_STORED[1]]),
    ("L4 leaves SUPERSEDE unpinned", "librarian", [
        ('new.append(name({"event": "SUPERSEDE", "id": old, "at": at, "by": e["id"]}, e["check"],\n'
         '                                        old_line=old_line, new_line=e["check"]["expect_line"]))',
         'new.append({"event": "SUPERSEDE", "id": old, "at": at, "by": e["id"]})')]),
    ("L5 reads library/mutable.json", "librarian", [
        ('return reasons.evidence, reasons.rule.snapshot["mutable"], reasons', 'return reasons.evidence, load_mutable(), reasons')]),
    ("L6 does not compare its own code", "librarian", [
        ('if snapshot["librarian_sha256"] != code or stored(codes, code, ".py") is None:', 'if False:')]),
    ("L7 skips the allowlist", "librarian", [("if code not in allowed:", "if False:")]),
    ("L8 names nothing where it did not look", "librarian", [("if self.evidence.cited is None:", "if False:")]),
    ("L9 writes the ledger before the evidence", "librarian", [
        ('            put(path + ".part", text.encode("utf-8"))\n            os.replace(path + ".part", path)\n',
         '            _LATER[path] = text.encode("utf-8")\n'),
        ('seen = strict_json(stored(self.folder, self.cited, ".json"))',
         'seen = strict_json(_LATER.get(os.path.join(self.folder, self.cited + ".json")) or stored(self.folder, self.cited, ".json"))'),
        ('for e in events).encode("utf-8"), "ab")\n',
         'for e in events).encode("utf-8"), "ab")\n    while _LATER:\n        put(*_LATER.popitem())\n\n\n_LATER = {}\n')]),
    ("L10 accepts a log line newer than now", "librarian", [("if any(_written_at(ln) > at for ln in lines):", "if False:")]),
    ("L11 keeps the previous decision's observation", "librarian", [("    def begin(self):\n        self.evidence.cited = None", "    def begin(self):\n        pass")]),
    ("X1 accepts skipped anywhere", "examiner", [('if "skipped" in self.o:', "if False:")]),
    ("X2 does not match form and check", "examiner", [('if ob is not None and obs_form(ob) not in OBS_ALLOWED.get(chk.get("type"), ()):', "if False:")]),
    ("X3 allows other keys", "examiner", [("if set(rest) == set(rules) and", "if set(rest) >= set(rules) and")]),
    ("X4 accepts missing: false", "examiner", [('"missing": lambda v: v is True', '"missing": lambda v: True')]),
    ("X5 accepts any status", "examiner", [('"status": lambda v: is_int(v) and 200 <= v <= 299', '"status": is_int')]),
    ("T1 accepts an app", "approve", [('if c["app"] is not None:', "if False:")]),
    ("T2 accepts an edit", "approve", [('if not L.is_time(c["created_at"]) or c["updated_at"] != c["created_at"]:', "if False:")]),
    ("T3 reads quotes", "approve", [("body.strip())", 'body.strip().lstrip("> "))')]),
    ("T4 accepts any account", "approve", [('if c["account"] != ACCOUNT:', "if False:")]),
    ("T5 skips the ledger's length", "approve", [
        ("if L.sha256_hex(canon(today)) != name:", 'if any(today[k] != p[k] for k in p if k not in ("ledger", "contract")):')]),
    ("T6 reads a missing app field as by hand", "approve", [
        ('c.get("performed_via_github_app", {"slug": "not stated"})', 'c.get("performed_via_github_app")')]),
    # K1
    ("L12 remembers one answer per page", "librarian", [
        ('return Observer.key(check), check.get("format", "json"), check.get("field")', 'return Observer.key(check), "json", ""')]),
    ("L13 reads files git does not track", "librarian", [
        ('return real if inside and os.path.relpath(real, root) in self._tracked else None,', 'return real,')]),
    ("L14 runs any command", "librarian", [
        ('if len(cmd) < 2 or not os.path.basename(cmd[0]).startswith("python") or self._ours(cmd[1])[0] is None or \\\n'
         '                        cmd[1:] != ci_cmd(cmd[1])[1:]:', "if False:")]),
    ("L17 accepts any arguments", "librarian", [
        ('self._ours(cmd[1])[0] is None or \\\n                        cmd[1:] != ci_cmd(cmd[1])[1:]:', 'self._ours(cmd[1])[0] is None:')]),
    ("L15 keeps evidence of any size", "librarian", [("if text is None or len(text) > MAX_EVIDENCE:", "if text is None:")]),
    ("L16 keeps the first reason, not the latest", "librarian", [
        ('        e.pop("because", None)\n        if "policy" in ev:', '        if "policy" in ev and "because" not in e:')]),
    ("X6 does not compare the field", "examiner", [
        ('if ob is not None and "field" in ob and (ob["format"], ob["field"]) != (chk.get("format", "json"), chk.get("field")):', "if False:")]),
    ("T7 finds the sentence inside a longer comment", "approve", [("m = re.fullmatch(SENTENCE", "m = re.search(SENTENCE")]),
    ("T8 does not look at the examiner again", "approve", [('now = {"examiner_sha256": L.sha256_hex(read("examiner.py")), ', "now = {")]),
    ("T9 does not judge the comment again", "approve", [
        ('        by_owner(c)\n        p = L.stored(os.path.join(HERE, "proposals"), approved_name(c["body"]), ".json")\n',
         '        p = L.stored(os.path.join(HERE, "proposals"), kept["proposal"], ".json")\n')]),
    ("T11 does not compare the order of the comments", "approve", [('if state == "VERIFIED" and posted <= said:', "if False:")]),
    ("T10 does not build the snapshot again", "approve", [('return ("VERIFIED", c["created_at"]) if made == pid else', 'return ("VERIFIED", c["created_at"]) if made else')]),
    ("T12 keeps the link as it was typed", "approve", [('"url": own.group(0)', '"url": url')]),
    ("T13 does not compare the dates on the lines", "approve", [
        ('elif state in ("VERIFIED", "UNREACHABLE") and not (dated and max(written, posted or "") <= at <= now):', "elif False:")]),
    ("T15 does not ask the librarian's reader", "approve", [
        ('elif state in ("VERIFIED", "UNREACHABLE") and (seen is None or seen[1] != pid or seen[2] is None):', "elif False:")]),
    ("T14 records a comment that is not newer", "approve", [('if c["created_at"] <= last_approval(p["contract"]):', "if False:")]),
    # K7
    ("T16 compares the lengths only", "approve", [('not log.startswith(git("show", "%s:./%s" % (c, name)))', 'len(log) < len(git("show", "%s:./%s" % (c, name)))')]),
    ("T17 trusts a clone of any depth", "approve", [('if git("rev-parse", "--is-shallow-repository").strip() != b"false":', "if False:")]),
    ("T18 looks only at the newest version", "approve", [('"--", name).decode("ascii").split()', '"--", name).decode("ascii").split()[:1]')]),
]


def tried(fn):
    """What a registered prediction says about a planted defect: '' if it notices nothing, else the cases, or the crash."""
    try:
        r = fn()
    except Exception as e:
        return "crash %s" % type(e).__name__
    if isinstance(r, tuple):
        return "" if r[0] else ", ".join(r[1])
    return "" if r else "differs"


def mutants():
    killed = 0
    for name, where, edits in MUTANTS:
        src = edited(source(where + ".py"), edits)
        X = from_source(src, "examiner") if where == "examiner" else new_examiner()
        lib = src if where == "librarian" else None
        if where == "approve":
            runs = [("P10", lambda: p10(X, src, quiet=True)), ("P16", lambda: p16(X, None, src, quiet=True)), ("P21", lambda: p21(src, quiet=True)),
                    ("P22", lambda: p22(src, quiet=True)), ("P23", lambda: p23(src, quiet=True)),
                    ("P24", lambda: p24(src, quiet=True))]
        else:
            runs = [("P2", lambda: p2(X, lib, quiet=True)), ("P3", lambda: p3(X, lib, quiet=True)), ("P7", lambda: p7(X, lib, quiet=True))]
            if lib:
                runs += [("P5", lambda: p5(X, lib, quiet=True)), ("P11", lambda: p11(X, lib, quiet=True, n=2000)), ("P12", lambda: p12(X, lib, quiet=True)),
                         ("P16", lambda: p16(X, lib, None, quiet=True)), ("P19", lambda: p19(lib, quiet=True))]
        said_ = [(p, tried(fn)) for p, fn in runs]
        caught = [(p, w) for p, w in said_ if w and not w.startswith("crash")]
        crashed = [(p, w) for p, w in said_ if w.startswith("crash")]
        killed += bool(caught)
        print("%-52s %s%s" % (name, "caught by " + "; ".join("%s (%s)" % c for c in caught) if caught else "SURVIVED",
                              "   [and %s]" % "; ".join("%s: %s" % c for c in crashed) if crashed else ""))
    print("planted defects caught %d of %d" % (killed, len(MUTANTS)))
    return 0 if killed == len(MUTANTS) else 1


# ------------------------------------------------------------------------------------------------------- P8 and P9: what is older

OLDER = [  # (command, a line that must be printed, exit)
    ("note082_a4.py", "03cc484bd7b3643aab6b5b837f2d72f101ee982b32407a305d1a9b19fd047cd6", 0),
    ("note082_a5.py", "c35edf45f165d0eff90dab48ff7c8529ecc07f28f7bfabd6004ab3e2694eae51", 0),
    # Registered here as d7de05a7..., which is what it printed on 2026-12-23. P8 was REFUTED on it: the replay read today's note
    # index, and this branch adds a note. It now reads the index it was recorded with and prints its first recorded digest.
    ("note082_a7.py", "c377dbe9f2c5bab3c7beddbf27225aa25d37e20fdd21081aa5987d0c94c67a86", 0),
    ("note082_a8.py", "aa3f941cd279ea3730f5fa13fe125eeb6ac2e9d59bb31f46cca99da263660de9", 0),
    ("note082_a9.py", "1610b388ee04be487288085daf08e2eb4a8d198d5234ab10e209f0e27f41b955", 0),
    ("note082_a10.py", "3ab4a5b0ecda9c1ec2fa5323eac3f5b373250b82efc5aad68dad70e1ea659d8c", 0),
    ("note082_a10_c8_run.py", "a4a59ac02307750893f7d34fa94f7f20cf69e97d29dc5181eb0bcdfe264f9252", 0),
    ("note082_a10_c9_run.py", "5f64bea17144c1e9e68cc0b34ba9f92c3f3ec3df2be18d825dd2a7b3952cb963", 0),
    ("note082_a10.py --mutants", "MUTANTS killed 22 of 22", 0),
    ("note082_a10_c8_run.py --mutants", "16 of 16", 0),
    ("note082_a10_c9_run.py --mutants", "planted defects killed 11 of 11", 0),
]


def older():
    ok = True
    for cmd, line, want in OLDER:
        r = subprocess.run([sys.executable, "-B"] + ("scripts/" + cmd).split(), cwd=ROOT, capture_output=True, text=True)
        good = r.returncode == want and line in r.stdout
        ok &= good
        print("P8 %-34s exit %d  %-26s %s" % (cmd, r.returncode, line[:24] + ("..." if len(line) > 24 else ""), "as recorded" if good else "DIFFERS"), flush=True)
    print("P8 %s" % ("HELD" if ok else "REFUTED"))
    return 0 if ok else 1


def library_steps():
    import yaml  # PyYAML; only P9 needs it
    jobs = yaml.safe_load(read(ROOT, ".github", "workflows", "note082-library.yml"))["jobs"]
    return [(job, s["name"], s["run"]) for job in jobs for s in jobs[job]["steps"] if "run" in s and "note 088" not in s["name"]]


def activated():
    """Two clones of the committed state, one with the stand-in approval recorded by the tool itself. Every CI step in both."""
    clones = {}
    for name in ("as it is", "turned on"):
        d = os.path.join(SCRATCH, name.replace(" ", "_"))
        subprocess.run(["git", "clone", "-q", ROOT, d], check=True)
        subprocess.run(["git", "-C", d, "checkout", "-q", subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()], check=True)
        clones[name] = d
    d = clones["turned on"]
    sys.modules["librarian"] = module(os.path.join(d, "library", "librarian.py"), "librarian")
    A = module(os.path.join(d, "library", "approve.py"), "approve")
    _, text = quiet_main(A, ["propose"], now=T_PROPOSED)
    code, text = quiet_main(A, ["record", PR], get=lambda path: said(text.strip().splitlines()[-1]), now=T_NOW)
    print("P9 %s" % text.strip())
    assert code == 0
    os.environ["PATH"] = os.path.dirname(sys.executable) + os.pathsep + os.environ["PATH"]
    ok = True
    for job, name, run in library_steps():
        got = [subprocess.run(["bash", "-e", "-c", run], cwd=clones[c], capture_output=True, text=True) for c in clones]
        same = got[0].returncode == got[1].returncode
        ok &= same and got[0].returncode == 0
        print("P9 %s / %s  %s" % (tuple(g.returncode for g in got) + (name[:110],)) + ("" if same else "   DIFFERS\n" + got[1].stdout[-600:] + got[1].stderr[-600:]), flush=True)
    r = subprocess.run([sys.executable, "-B", "scripts/note088_reference.py"], cwd=d, capture_output=True, text=True)
    ok &= r.returncode == 0
    print("P9 - / %d  this file itself, in the clone with the rule turned on: %s" % (r.returncode, (r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1][:60]))
    print("P9 %s" % ("HELD" if ok else "REFUTED"))
    return 0 if ok else 1


def main(argv):
    for flag, run in (("--sabotage", sabotage), ("--mutants", mutants), ("--older", older), ("--activated", activated)):
        if flag in argv:
            return run()
    held = {}
    for name in (argv or PREDICTIONS):
        held[name] = PREDICTIONS[name]()
        print("%s %s" % (name, "HELD" if held[name] else "REFUTED"))
    print("VERDICT %d of %d as registered (P8: --older; P9: --activated; planted defects: --mutants; P14 and P15 NOT RUN)" % (sum(held.values()), len(held)))
    return 0 if all(held.values()) else 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    finally:
        shutil.rmtree(SCRATCH, ignore_errors=True)
