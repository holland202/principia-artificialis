"""The Veritas Library examiner (note082 Amendment 10, P16; examiner 7, note 089).

Reconstructs, for every decision in a library ledger, which policy, declarations, code and observation allowed it,
from the ledger, the content-addressed policy store, the policy log and the observation store only. It never imports
library/librarian.py from the working tree and never reads library/mutable.json: it loads the librarian source pinned
by the cited policy, by hash, and executes it only when the contract's owner-set allowlist names that hash.

Registered in research_notes/note082_veritas_library.md: Amendment 10 (b8f97ea), clarifications C1 (a878340),
C2 (aca131d), C3 (5e74d3c), C4 (f94fef5), C5 (1878567), C6 (ecb37f2), C7 (e2bc4e8), C7.1 (52fa014), C8 (7b7f868)
and C8.1 (9fbb4f0), before the code each governs. Where they differ, the later governs. Examiners 1 (653d8c6),
2 (84f7a70) and 3 (5c915e2) are kept in history. Examiner 4 is the repair under C6-C8.1: input shapes follow the
frozen field table library/schema/note082_fields_2.json (SHA-256 8298b3e4...97c50; the owner's intake rules for
candidates, C1-C6 for the rest), raw JSON is strict (duplicate keys and non-finite numbers refused, C7), selection
skips provably invalid activations before any snapshot lookup (C6 point 4, C8 R3), and the readings R1-R7 of C8
are applied as registered. Every run ends with canonical rows and an exit code, or with one NO_RESULT line (R6).
Examiner 4 (25bcd0a) is kept in history. Examiner 5 is the repair under C9-C9.5: the contract's boundary must lie
inside the ledger (R8), a second QUARANTINE that gives an id a different entry is IDENTITY_CONFLICT (R9'), and a
decision cannot rest on a policy-log row written after it (G14), nor can such a prefix raise the count (R10, C9.5 b).
Examiner 5 (ed42637) is kept in history. Examiner 6 reads what the librarian saw in files and web answers too, under field
table library/schema/note082_fields_3.json (note 088 D4 and K1, 131f7fe: PROPOSED until Chad Holland approves it): an observation
is exactly one of seven forms, the entry's check decides which are allowed, and one that says nobody looked cannot carry a
decision for which the rule looks.
Examiner 6 (bae7e1b) is kept in history. Examiner 7 knows an eighth form, the titles of all versions of an arXiv paper, under field
table library/schema/note082_fields_4.json (note 089 D5, K2 and K3: PROPOSED until Chad Holland approves it).

  python library/examiner.py CONTRACT.json [--sabotage | --rival] [--json]

Exit 0: the legacy boundary matches, at least one decision follows it, every decision after it is RECONSTRUCTED.
Exit 3: the boundary matches and nothing after it is a decision or malformed.
Exit 1: anything else, NO_RESULT included. Authority is reported as DECLARED: an approval reference is present and
its approver is listed; nothing here verifies who wrote it. Accepted code runs in this process; isolating it is an
open door.
"""
import hashlib
import json
import math
import os
import re
import sys
import types
from datetime import datetime
from urllib.parse import urlsplit

VERSION = "examiner 7"
TABLE_SHA256 = "e86f6e49981b3ddbd5ee240cf07dd02ca307f696716334917e3c7581f5a6dd09"  # note082-fields/4, transcribed below
DECISIONS = ("ADMIT", "REJECT", "CHECK", "SUPERSEDE", "RESOLVE")
EVENTS = ("QUARANTINE",) + DECISIONS
PINS = {"ADMIT": ("policy", "plog", "obs"), "REJECT": ("policy", "plog", "obs"), "CHECK": ("policy", "plog", "obs"),
        "SUPERSEDE": ("policy", "plog", "obs", "by"),
        "RESOLVE": ("policy", "plog", "review", "decision", "by", "approval_ref")}  # absent or null: MISSING (C1.1)
# Field types per event, from the table's ledger_record section. "pin": absent or null is MISSING; "req": absent or
# null is MALFORMED (C8 R1); "opt": absent is allowed, null or a wrong type is MALFORMED (C8 R2).
FIELDS = {
    "ADMIT": {"policy": ("pin", "string"), "plog": ("pin", "plog"), "obs": ("pin", "string")},
    "REJECT": {"policy": ("pin", "string"), "plog": ("pin", "plog"), "obs": ("pin", "string"),
               "reason": ("req", "string")},
    "CHECK": {"policy": ("pin", "string"), "plog": ("pin", "plog"), "obs": ("pin", "string"),
              "outcome": ("req", "string")},
    "SUPERSEDE": {"policy": ("pin", "string"), "plog": ("pin", "plog"), "obs": ("pin", "string"),
                  "by": ("pin", "string"), "old_line": ("opt", "string"), "new_line": ("opt", "string")},
    "RESOLVE": {"policy": ("pin", "string"), "plog": ("pin", "plog"), "review": ("pin", "int"),
                "decision": ("pin", "string"), "by": ("pin", "string"), "approval_ref": ("pin", "string")},
    "QUARANTINE": {"entry": ("req", "candidate")},
}
KINDS = ("paper", "model", "dataset", "note", "finding", "fact", "reference")
SNAPSHOT_KEYS = {"schema", "rule", "librarian_sha256", "mutable", "resolvers", "approved_by", "approval_ref",
                 "approved_at"}
CONTRACT_PATHS = ("code_dir", "ledger", "obs_dir", "policy_dir", "policy_log")
TS = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")  # ASCII digits only (C8 S33)
HEX64 = re.compile(r"[0-9a-f]{64}")
OK = "RECONSTRUCTED"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canonical(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


# ---------------------------------------------------------------------------------------------- strict raw JSON (C7)

class Refused(ValueError):
    pass


def _pairs(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise Refused("duplicate key")
        out[k] = v
    return out


def _const(name):
    raise Refused("non-finite constant %s" % name)


def _float(s):
    v = float(s)
    if not math.isfinite(v):
        raise Refused("non-finite number")
    return v


def strict_loads(b):
    """UTF-8 bytes to a JSON value; invalid UTF-8, a BOM, duplicate keys at any depth, NaN, Infinity and any number
    that parses to a non-finite float are refused (raise ValueError)."""
    if not isinstance(b, (bytes, bytearray)):
        raise Refused("not bytes")
    text = bytes(b).decode("utf-8")  # UnicodeDecodeError is a ValueError
    return json.loads(text, object_pairs_hook=_pairs, parse_constant=_const, parse_float=_float)


def try_loads(b):
    try:
        return True, strict_loads(b)
    except (ValueError, RecursionError):
        return False, None


# ------------------------------------------------------------------------------------------------------ table types

def is_int(x):
    return type(x) is int  # a JSON boolean is not an integer (C4 point 2)


def is_str(x):
    return isinstance(x, str)


def is_text(x):
    return isinstance(x, str) and bool(x.strip())  # the writer's _text


def is_hex64(x):
    return isinstance(x, str) and HEX64.fullmatch(x) is not None


def is_ts(x):
    """The whole string in ASCII digits, and a real UTC date and time (C5 point 1; C8 S22, S33)."""
    if not (isinstance(x, str) and TS.fullmatch(x)):
        return False
    try:
        datetime.strptime(x, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False
    return True


def is_prefix_url(x):
    return is_text(x) and x.startswith(("https://", "http://"))  # candidates only (the writer's rule)


def approval_url(x):
    """C6 point 6: urlsplit parses it with scheme http or https (case-insensitive) and a non-empty hostname. The port
    is never read (C8 S20); a parse exception is a failure, never a traceback (C8 S19)."""
    if not isinstance(x, str):
        return False
    try:
        u = urlsplit(x)
        return u.scheme.lower() in ("http", "https") and bool(u.hostname)
    except ValueError:
        return False


def is_plog(x):
    return isinstance(x, list) and len(x) == 2 and is_int(x[0]) and isinstance(x[1], str)


TYPES = {"string": is_str, "int": is_int, "plog": is_plog}

CHECK_FIELDS = {  # the table's candidate.check section: (field, rule, optional)
    "reproduce": (("cmd", lambda v: isinstance(v, list) and bool(v) and all(is_text(x) for x in v), False),
                  ("expect_line", is_str, False)),
    "file_contains": (("path", is_text, False), ("text", is_str, False)),
    "api_field": (("url", is_prefix_url, False), ("field", is_text, False), ("equals", is_str, False),
                  ("format", lambda v: isinstance(v, str) and v in ("json", "atom"), True)),
    "exists": (("url", is_prefix_url, False),),
}


def valid_candidate(e):
    """The owner's candidate rules (C7): the writer's intake, unchanged; extra keys allowed."""
    if not isinstance(e, dict):
        return False
    if not all(is_text(e.get(k)) for k in ("kind", "claim", "title")) or e.get("kind") not in KINDS:
        return False
    src = e.get("source")
    if not (isinstance(src, dict) and is_text(src.get("url")) and is_text(src.get("ref"))):
        return False
    chk = e.get("check")
    if not (isinstance(chk, dict) and isinstance(chk.get("type"), str) and chk["type"] in CHECK_FIELDS):
        return False
    for f, rule, optional in CHECK_FIELDS[chk["type"]]:
        if optional and f not in chk:
            continue
        if not rule(chk.get(f)):
            return False
    return True


def record_shape(rec):
    """MALFORMED (shape), MISSING (a C1.1 pin absent or null) or None, for a parsed ledger record after the boundary.
    Shape is checked before MISSING (precedence in the table)."""
    if not isinstance(rec, dict):
        return "MALFORMED"
    ev = rec.get("event")
    if not (isinstance(ev, str) and ev in EVENTS):
        return "MALFORMED"
    if not isinstance(rec.get("id"), str) or not is_ts(rec.get("at")):
        return "MALFORMED"
    missing = False
    for f, (force, typ) in FIELDS[rec["event"]].items():
        if f not in rec or rec[f] is None:
            if force == "pin":
                missing = True
            elif force == "req" or (force == "opt" and f in rec):
                return "MALFORMED"
            continue
        ok = valid_candidate(rec[f]) if typ == "candidate" else TYPES[typ](rec[f])
        if not ok:
            return "MALFORMED"
    return "MISSING" if missing else None


def snapshot_shape(s):
    """The table's policy_snapshot section, the approval reference's parsed rule included (C5 cited shape)."""
    if not (isinstance(s, dict) and set(s) == SNAPSHOT_KEYS and s["schema"] == "note082-policy/1"):
        return False
    if not (is_str(s["rule"]) and is_hex64(s["librarian_sha256"]) and is_str(s["approved_by"])
            and approval_url(s["approval_ref"]) and is_ts(s["approved_at"])):
        return False
    if not (isinstance(s["resolvers"], list) and all(is_str(x) for x in s["resolvers"])):
        return False
    if not isinstance(s["mutable"], dict):
        return False
    for fields in s["mutable"].values():
        if not isinstance(fields, list):
            return False
        for f in fields:
            if not (isinstance(f, dict) and set(f) <= {"unit", "min", "at"} and "unit" in f and "min" in f):
                return False
            if not (is_str(f["unit"]) and (f["min"] is None or is_int(f["min"])) and ("at" not in f or is_int(f["at"]))):
                return False
    return True


OBS_FORMS = {  # the table's observation section: each form's keys beside "key", no others
    "run": {"rc": is_int, "lines": lambda v: isinstance(v, list) and all(is_str(x) for x in v)},
    "file": {"text": is_str},
    "no_file": {"missing": lambda v: v is True},
    "field": {"status": lambda v: is_int(v) and 200 <= v <= 299, "sha256": is_hex64, "value": lambda v: True,
              "format": lambda v: is_str(v) and v in ("json", "atom"), "field": is_str},
    "gone": {"status": lambda v: is_int(v) and v in (404, 410)},
    "unreachable": {"unreachable": is_str},
    "skipped": {"skipped": is_str},
}
OBS_FORMS["paper"] = dict(OBS_FORMS["field"], value=is_text, format=lambda v: v == "atom", field=lambda v: v == "entry/title",  # note 089 D5
                          version=lambda v: is_int(v) and v >= 1, older=lambda v: isinstance(v, list) and all(is_text(x) for x in v))  # K3.1
OBS_ALLOWED = {
    "reproduce": ("run", "unreachable", "skipped"),
    "file_contains": ("file", "no_file", "unreachable", "skipped"),
    "api_field": ("field", "paper", "gone", "unreachable", "skipped"),
    "exists": ("skipped",),
}


def obs_form(o):
    """The one form of the table an observation has, or None (MALFORMED)."""
    if not (isinstance(o, dict) and is_str(o.get("key"))):
        return None
    rest = {k: v for k, v in o.items() if k != "key"}
    if "value" in rest and "older" not in rest and is_str(rest.get("parse_error")):  # the one optional key, in the field form only
        del rest["parse_error"]
    for form, rules in OBS_FORMS.items():
        if set(rest) == set(rules) and all(rule(rest[k]) for k, rule in rules.items()):
            return form if form != "paper" or len(rest["older"]) == rest["version"] - 1 else None
    return None


def row_shape(r):
    return (isinstance(r, dict) and r.get("event") == "POLICY" and is_str(r.get("id")) and is_ts(r.get("at"))
            and is_ts(r.get("effective_from")))


def contract_shape(c):
    """C8 R6: the base contract's keys, each with its type."""
    if not isinstance(c, dict):
        return False
    if not (isinstance(c.get("approvers"), list) and all(is_str(x) for x in c["approvers"])):
        return False
    b = c.get("boundary")
    if not (isinstance(b, dict) and is_int(b.get("lines")) and is_hex64(b.get("sha256"))):
        return False
    if not (isinstance(c.get("code_allowlist"), list) and all(is_hex64(x) for x in c["code_allowlist"])):
        return False
    return all(is_str(c.get(k)) for k in CONTRACT_PATHS)


# -------------------------------------------------------------------------------------------------------- framing

def frame(raw):
    """Split bytes into lines, keeping where each ends and whether it ends with its own LF (C4 point 1)."""
    out, pos = [], 0
    while pos < len(raw):
        nl = raw.find(b"\n", pos)
        if nl < 0:
            out.append((raw[pos:], len(raw), False))
            break
        out.append((raw[pos:nl], nl + 1, True))
        pos = nl + 1
    return out


def prefix_ok(raw, lines, n, digest):
    """The first n lines (1 <= n <= the line count, C8 R7), as the original bytes, each ending with its LF, hash to
    digest. A count below 1 is never read as a slice."""
    if not is_int(n) or n < 1 or n > len(lines) or not lines[n - 1][2]:
        return False
    return sha(raw[:lines[n - 1][1]]) == digest


def boundary_ok(raw, lines, n, digest):
    if not is_int(n) or n < 0 or n > len(lines):
        return False
    if n and not lines[n - 1][2]:
        return False
    return sha(raw[:lines[n - 1][1]] if n else b"") == digest


def envelope(idx, rec, verdict):
    """C8 R5: event and id are copied only when each is a JSON string."""
    ev = rec.get("event") if isinstance(rec, dict) else None
    rid = rec.get("id") if isinstance(rec, dict) else None
    return [idx, ev if isinstance(ev, str) else None, rid if isinstance(rid, str) else None, verdict]


class Store:
    """Reads stored artifacts by id; reports MISSING, TAMPERED or MALFORMED instead of returning bad content."""

    def __init__(self, root, contract, verify=True):
        self.root, self.c, self.verify = root, contract, verify
        self._mods = {}

    def _path(self, key, name):
        return os.path.join(self.root, self.c[key], name)

    def read(self, key, ident, suffix):
        if not is_hex64(ident):  # C8 R7: an id that cannot name a stored file
            return "MISSING", None
        p = self._path(key, ident + suffix)
        if not os.path.isfile(p):
            return "MISSING", None
        with open(p, "rb") as fh:
            b = fh.read()
        if self.verify and sha(b) != ident:
            return "TAMPERED", None
        return None, b

    def _json(self, key, ident):
        err, b = self.read(key, ident, ".json")
        if err:
            return err, None
        ok, v = try_loads(b)
        return (None, v) if ok else ("MALFORMED", None)

    def policy(self, pid):
        err, snap = self._json("policy_dir", pid)
        if err:
            return err, None
        return (None, snap) if snapshot_shape(snap) else ("MALFORMED", None)

    def obs(self, oid):
        err, o = self._json("obs_dir", oid)
        if err:
            return err, None
        return (None, o) if obs_form(o) else ("MALFORMED", None)

    def code_bytes(self, csha):
        """Integrity only: the bytes are read and hashed, never executed here."""
        return self.read("code_dir", csha, ".py")

    def load(self, csha, b):
        """Execute accepted code (the caller has checked the allowlist)."""
        if csha not in self._mods:
            mod = types.ModuleType("pinned_librarian_" + csha[:12])
            mod.__file__ = "<pinned %s>" % csha
            exec(compile(b.decode("utf-8"), mod.__file__, "exec"), mod.__dict__)
            self._mods[csha] = mod
        return self._mods[csha]


def activation_status(row_bytes, store, approvers):
    """C6 point 4 and C8 R3. 'invalid' (provably: a row that is not strict JSON or fails its shape, a row backdated
    against its own time, then a snapshot that is present and hashes to its id but fails its shape, names an
    unlisted approver or was approved after it took effect), 'valid', or MISSING / TAMPERED when a possibly valid
    activation's snapshot is absent or does not hash to its id (unauthenticatable: selection stops there)."""
    ok, r = try_loads(row_bytes)
    if not ok or not row_shape(r):
        return "invalid", None
    if r["effective_from"] < r["at"]:  # backdated from its own row, before any lookup
        return "invalid", r
    err, b = store.read("policy_dir", r["id"], ".json")
    if err:
        return err, r
    ok, snap = try_loads(b)
    if not ok or not snapshot_shape(snap):
        return "invalid", r
    if snap["approved_by"] not in approvers or r["effective_from"] < snap["approved_at"]:
        return "invalid", r
    return "valid", r


def select(rows, at, store, approvers):
    """The last activation in the given rows that is not provably invalid with effective_from <= at (later row on
    ties). Returns (policy id, None), (None, MISSING/TAMPERED) when that activation cannot be authenticated, or
    (None, None) when nothing applies. Never falls back to an older policy."""
    best = None
    for i, row in enumerate(rows):
        st, r = activation_status(row, store, approvers)
        if st == "invalid":
            continue
        eff = r["effective_from"]
        if eff <= at and (best is None or (eff, i) >= (best[0], best[1])):
            best = (eff, i, st, r["id"])
    if best is None:
        return None, None
    if best[2] != "valid":
        return None, best[2]
    return best[3], None


def names(rec):
    """Entries a record names (C4 point 3; C8 R4): its id, and by for a SUPERSEDE, each only if a JSON string."""
    if not isinstance(rec, dict):
        return []
    out = [rec.get("id")]
    if rec.get("event") == "SUPERSEDE":
        out.append(rec.get("by"))
    return [x for x in out if isinstance(x, str)]


class NotLooked(Exception):
    pass


class Replay:
    def __init__(self, obs):
        self.o = obs

    def observe(self, check):
        if "skipped" in self.o:  # the rule asks what was seen, and the record says that nobody looked (note 088 D4)
            raise NotLooked()
        return {k: v for k, v in self.o.items() if k != "key"}


class NoResult(Exception):
    pass


class Examiner:
    def __init__(self, contract_path, mode="normal"):
        self.root = os.path.dirname(os.path.abspath(contract_path))
        self.contract_path, self.mode = contract_path, mode

    def _load(self):
        """C8 R6: an unreadable contract, ledger or policy log gives NO_RESULT."""
        try:
            with open(self.contract_path, "rb") as fh:
                ok, c = try_loads(fh.read())
        except OSError:
            raise NoResult("contract")
        if not ok or not contract_shape(c):
            raise NoResult("contract")
        self.c = c
        out = [self._file("ledger")]
        if not 0 <= c["boundary"]["lines"] <= len(frame(out[0])):  # C9 R8, before the policy log is asked for (C9.5 a)
            raise NoResult("contract")
        out.append(self._file("policy_log"))
        self.store = Store(self.root, c, verify=(self.mode != "sabotage"))
        self.approvers = list(c["approvers"])
        self.allow = set(c["code_allowlist"])
        return out

    def _file(self, key):
        p = os.path.join(self.root, self.c[key])
        if not os.path.isfile(p):
            raise NoResult(key)
        try:
            with open(p, "rb") as fh:
                return fh.read()
        except OSError:
            raise NoResult(key)

    def _state(self, eid):
        return self.st.setdefault(eid, {"admitted": False, "held": False, "review": None, "superseded": False,
                                        "tainted": False, "rejected": False})

    def _taint(self, rec):
        for x in names(rec):
            self._state(x)["tainted"] = True

    def _apply(self, rec, idx):
        """Only RECONSTRUCTED decisions (and legacy ones under a matching boundary) change the state (C4 point 3)."""
        k, s = rec["event"], self._state(rec["id"])
        if k == "ADMIT":
            s["admitted"] = True
        elif k == "REJECT":
            s["rejected"] = True
        elif k == "CHECK" and rec.get("outcome") == "REVIEW":
            if not s["held"]:
                s["held"], s["review"] = True, idx
        elif k == "SUPERSEDE":
            s["superseded"] = True
        elif k == "RESOLVE":
            if rec.get("decision") == "ADMIT":
                s.update(held=False, review=None, admitted=True)
            elif rec.get("decision") == "REJECT":
                s.update(held=False, review=None, admitted=False, rejected=True)

    def run(self):
        """(rows, exit, digest); on NO_RESULT (C8 R6) ([], 1, None) with self.no_result set, never an exception."""
        self.no_result = None
        try:
            raw, self.lraw = self._load()
        except NoResult as e:
            self.no_result = e.args[0]
            return [], 1, None
        c = self.c
        lines = frame(raw)
        nb = c["boundary"]["lines"]
        legacy_ok = boundary_ok(raw, lines, nb, c["boundary"]["sha256"])
        self.llines = frame(self.lraw)
        self.st, self.entries = {}, {}
        rows, max_n, decisions = [], 0, 0
        for idx, (ln, _end, term) in enumerate(lines):
            ok, rec = try_loads(ln)
            if not ok:
                rec = None
            if idx < nb:
                self._legacy(rec, idx, legacy_ok)
                rows.append(envelope(idx, rec, "UNPINNED" if legacy_ok else "TAMPERED_LEGACY"))
                continue
            if not isinstance(rec, dict):  # C8 R5: nothing is read from a line the strict parser refuses
                rows.append([idx, None, None, "MALFORMED"])
                continue
            shape = "MALFORMED" if not term else record_shape(rec)
            if shape == "MALFORMED":
                self._taint(rec)  # C5: a malformed record taints the entries it names (C8 R4: string names only)
                rows.append(envelope(idx, rec, "MALFORMED"))
                continue
            if rec["event"] == "QUARANTINE":
                v = self.identity(rec)
                if v != "RECORD":
                    self._taint(rec)
                rows.append([idx, "QUARANTINE", rec["id"], v])
                continue
            decisions += 1
            v, verified_n = (shape, None) if shape else self.judge(rec, idx, max_n)
            if verified_n is not None:  # only a count whose prefix verified moves the high-water mark (C8)
                max_n = max(max_n, verified_n)
            if v == OK:
                self._apply(rec, idx)
            elif v != "BLOCKED":
                self._taint(rec)
            rows.append([idx, rec["event"], rec["id"], v])
        bad = [r for r in rows[nb:] if r[3] not in (OK, "RECORD")] if nb >= 0 else rows
        if not legacy_ok or bad:
            code = 1
        elif decisions == 0:
            code = 3
        else:
            code = 0
        return rows, code, sha(canonical(rows).encode())

    def _legacy(self, rec, idx, legacy_ok):
        """C6 point 5: under a matching boundary, legacy entries are recorded and legacy decisions applied; if the
        digest fails, nothing is applied and every entry a legacy row names is tainted."""
        if not isinstance(rec, dict):
            return
        if not legacy_ok:
            self._taint(rec)
            return
        if rec.get("event") == "QUARANTINE" and isinstance(rec.get("id"), str) and isinstance(rec.get("entry"), dict):
            self.entries.setdefault(rec["id"], rec["entry"])
        elif rec.get("event") in DECISIONS and isinstance(rec.get("id"), str):
            self._apply(rec, idx)

    def identity(self, rec):
        """C9.1 R9': the first entry an id was quarantined with stays. The same entry again changes nothing; a different
        one is IDENTITY_CONFLICT; one that cannot be compared is ERROR (C9.5 c)."""
        first = self.entries.setdefault(rec["id"], rec["entry"])
        try:
            return "RECORD" if canonical(first) == canonical(rec["entry"]) else "IDENTITY_CONFLICT"
        except Exception:
            return "ERROR"

    def later_row(self, n, at):
        """C9.2 G14: do the first n policy-log rows hold one written after the decision? Equal times are allowed (C9.3).
        Rows whose own time is not a strict timestamp are left to the selection rules."""
        for ln, _end, _term in self.llines[:n]:
            ok, r = try_loads(ln)
            if ok and isinstance(r, dict) and is_ts(r.get("at")) and r["at"] > at:
                return True
        return False

    # ---- C2.1 precedence, with C4-C9.5's changes, for one well-shaped decision ----
    def judge(self, rec, idx, max_n):
        """Returns (verdict, the plog count if its prefix verified and holds no later row, else None). Any exception
        while judging is ERROR (C5 point 4), never a traceback."""
        verified = None
        try:
            n, pdig = rec["plog"]
            if self.mode != "sabotage" and not prefix_ok(self.lraw, self.llines, n, pdig):
                return "TAMPERED", None
            late = self.mode == "normal" and self.later_row(n, rec["at"])
            verified = None if late else n  # C9.5 (b): an impossible prefix never counts, whatever the verdict below
            return self._judge(rec, idx, max_n, n, late), verified
        except Exception:
            return "ERROR", verified

    def _judge(self, rec, idx, max_n, n, late):
        err, snap = self.store.policy(rec["policy"])
        if err:
            return err
        csha = snap["librarian_sha256"]
        err, code = self.store.code_bytes(csha)
        if err:
            return err
        ob = None
        if "obs" in PINS[rec["event"]]:
            err, ob = self.store.obs(rec["obs"])
            if err:
                return err
        rows = [ln for ln, _e, _t in self.llines]
        if self.mode in ("sabotage", "rival"):
            sel, serr = self._current(rows)
        else:
            if late or n < max_n:  # step 5: G14 first, then an older prefix than one already verified
                return "RETROACTIVE"
            sel, serr = select(rows[:n], rec["at"], self.store, self.approvers)
        if serr:
            return serr
        if self.mode == "rival":
            err, snap = self.store.policy(sel) if sel else ("MISSING", None)
            if err:
                return err
            csha = snap["librarian_sha256"]
            err, code = self.store.code_bytes(csha)
            if err:
                return err
        elif sel != rec["policy"] and self.mode != "sabotage":
            return "RETROACTIVE"
        if self.mode == "sabotage" and sel:
            _, s2 = self.store.policy(sel)
            if s2:
                snap, csha = s2, s2["librarian_sha256"]
                _, code = self.store.code_bytes(csha)
        if self.mode != "sabotage" and csha not in self.allow:
            return "UNTRUSTED_CODE"
        if code is None:
            return "MISSING"
        mod = self.store.load(csha, code)
        try:
            return self.reexecute(rec, idx, snap, mod, ob)
        except NotLooked:
            return "DIVERGENT"

    def _current(self, rows):
        """Sabotage and rival: the last activation in the whole log, ignoring time and the bound prefix."""
        for row in reversed(rows):
            ok, r = try_loads(row)
            if ok and isinstance(r, dict) and r.get("event") == "POLICY" and isinstance(r.get("id"), str):
                return r["id"], None
        return None, "MISSING"

    @staticmethod
    def _live(s):
        """C4 point 4: one eligibility rule."""
        return s["admitted"] and not (s["superseded"] or s["held"] or s["rejected"])

    def reexecute(self, rec, idx, snap, M, ob):
        k, eid = rec["event"], rec["id"]
        if any(self._state(x)["tainted"] for x in names(rec)):
            return "BLOCKED"
        decl = snap.get("mutable", {})
        e = self.entries.get(eid)
        s = self._state(eid)
        if e is None:
            return "DIVERGENT"
        chk = e.get("check", {})
        if k != "SUPERSEDE" and ob is not None and ob.get("key") != M.Observer.key(chk):
            return "DIVERGENT"
        if ob is not None and obs_form(ob) not in OBS_ALLOWED.get(chk.get("type"), ()):  # a SUPERSEDE's two entries share a check type
            return "DIVERGENT"
        if ob is not None and "field" in ob and (ob["format"], ob["field"]) != (chk.get("format", "json"), chk.get("field")):
            return "DIVERGENT"  # another field of the right page (K1.1)
        paper = hasattr(M, "paper_of") and M.paper_of(chk)  # a librarian from before note 089 knows no papers
        if ob is not None and obs_form(ob) in (("field", "gone") if paper else ("paper",)):
            return "DIVERGENT"  # nothing is said about a paper without all its titles (note 089 D5)
        if k == "RESOLVE":
            if not s["held"] or rec["review"] != s["review"]:
                return "INVALID_RESOLVE"
            if rec["by"] not in snap.get("resolvers", []) or not approval_url(rec["approval_ref"]):
                return "INVALID_RESOLVE"
            if rec["decision"] not in ("ADMIT", "REJECT", "KEEP_REVIEW"):
                return "INVALID_RESOLVE"
            return OK
        if s["held"] or s["superseded"] or s["rejected"]:
            return "DIVERGENT"
        if k == "SUPERSEDE":
            if rec["by"] == eid:  # C5 point 3: two distinct entries
                return "DIVERGENT"
            new = self.entries.get(rec["by"])
            ns = self._state(rec["by"])
            if new is None or not self._live(s) or not self._live(ns):
                return "DIVERGENT"
            old_line, new_line = chk.get("expect_line"), new.get("check", {}).get("expect_line")
            if ("old_line" in rec and rec["old_line"] != old_line) or ("new_line" in rec and rec["new_line"] != new_line):
                return "TAMPERED"
            if ob.get("key") != M.Observer.key(new.get("check", {})):
                return "DIVERGENT"
            if M.finding_key(e, source=True) is None or M.finding_key(e, source=True) != M.finding_key(new, source=True):
                return "DIVERGENT"
            # C5 point 3: the successor must be admissible, strictly, on the cited observation
            if M.admission(new["check"], Replay(ob), kind=new.get("kind"), strict=True)[0] != "ADMIT":
                return "DIVERGENT"
            return OK if M.strict_equivalent(chk.get("cmd"), old_line, new_line, decl) else "DIVERGENT"
        replay = Replay(ob)
        if not s["admitted"]:  # admission-time decisions
            dec, outcome, twin, note = M.admission(chk, replay, kind=e.get("kind"), strict=True)
            want = {"ADMIT": ("ADMIT", None), "REVIEW": ("CHECK", "REVIEW"), "UNREACHABLE": ("CHECK", "UNREACHABLE")}.get(
                dec, ("REJECT", dec))
            got = (k, rec.get("outcome") if k == "CHECK" else rec.get("reason") if k == "REJECT" else None)
            return OK if got == want else "DIVERGENT"
        if k != "CHECK":
            return "DIVERGENT"
        exp = str(chk.get(M.expected_of(chk)))
        if chk.get("type") == "reproduce":
            cls = M.strict_class(e.get("kind"), chk.get("cmd"), exp, replay.observe(chk), decl)
            out = {"PASS": "PASS", "DRIFTED": "DRIFT", "REVIEW_REQUIRED": "REVIEW", "FAILED": "FAIL",
                   "UNREACHABLE": "UNREACHABLE"}[cls]
        else:
            out = M.judge(chk, replay.observe(chk), exp)
        return OK if rec.get("outcome") == out else "DIVERGENT"


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    mode = "sabotage" if "--sabotage" in argv else "rival" if "--rival" in argv else "normal"
    ex = Examiner(argv[0], mode)
    rows, code, digest = ex.run()
    if ex.no_result:  # C8 R6: one line, no rows, exit 1
        print("NO_RESULT %s" % ex.no_result)
        return 1
    if "--json" in argv:
        print(json.dumps({"rows": rows, "exit": code, "digest": digest}))
    else:
        for r in rows:
            print("%5d %-10s %-14s %s" % (r[0], r[1], r[2], r[3]))
        counts = {}
        for r in rows:
            counts[r[3]] = counts.get(r[3], 0) + 1
        print("EXAMINER %s mode %s; counts %s; authority DECLARED" % (VERSION, mode, json.dumps(counts, sort_keys=True)))
        print("EXIT %d" % code)
        print("DIGEST %s" % digest)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
