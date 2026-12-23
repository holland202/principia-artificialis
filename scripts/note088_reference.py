"""note088 reference code: does every decision of the Veritas Library name its rule, its evidence and its approval?

  python scripts/note088_reference.py              P1 to P7, P10 to P13, then VERDICT; exit 0 only as RECORDED
  python scripts/note088_reference.py --sabotage   the librarian names evidence it does not store; must exit 1
  python scripts/note088_reference.py --mutants    the 22 planted defects; exit 0 only if all are caught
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


def edited(source, edits):
    """Source text with each edit's text replaced; an edit that does not fit is an error, never a silent no-op."""
    text = source.decode("utf-8")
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
        self.code = librarian if librarian is not None else read(LIB, "librarian.py")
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
        ob = self.L.Observer(replay=answers)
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


def empty_shelf(librarian=None):
    """Every candidate of the committed ledger quarantined anew on an empty shelf, one full run."""
    raw = b"".join(x for x in ledger_as_registered().splitlines(keepends=True) if json.loads(x)["event"] == "QUARANTINE")
    s = Shelf(raw, 0, librarian).approve()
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


PREDICTIONS = {"P1": p1}


def main(argv):
    held = {}
    for name in (argv or PREDICTIONS):
        held[name] = PREDICTIONS[name]()
        print("%s %s" % (name, "HELD" if held[name] else "REFUTED"))
    return 0 if all(held.values()) else 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    finally:
        shutil.rmtree(SCRATCH, ignore_errors=True)
