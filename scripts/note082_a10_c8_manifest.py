"""note082 Amendment 10 (P16), clarification C8: the generated case manifest and the expected matrix.

  python scripts/note082_a10_c8_manifest.py            write results/note082/a10/c8/manifest.json, print coverage
  python scripts/note082_a10_c8_manifest.py --check    regenerate in memory and exit 1 if the committed file differs

REGISTRATION ONLY. This program reads the frozen field table (library/schema/note082_fields_2.json) and the committed
base fixture (results/note082/a10/fixture/base). It builds no fixture directory, imports neither library/examiner.py
nor library/librarian.py, and runs nothing it registers. For every case it computes, in memory, the exact bytes of
every changed file and the SHA-256 identity of the whole case fixture, so a later build can be checked against it.

Columns (clarification C7, point 2):
  A  the table's verdict on the single mutated artifact: VALID, MALFORMED or MISSING (MISSING only for a required
     decision field absent or null). A semantic note says when a well-typed value is judged later.
  B  the examiner's end-to-end verdict and exit under C1-C6 and the readings R1-R5 of C8: every row that differs
     from the base, as [event, id, verdict], with rows_total when rows are added.
  C  the hand-written semantic controls live in SEMANTIC below, chosen without the table.

Deterministic: no clock, no randomness, no network. Written by Claude (Anthropic, Claude Opus 5.5).
"""
import copy
import datetime
import hashlib
import json
import os
import re
import sys
from urllib.parse import urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "results", "note082", "a10", "fixture", "base")
TABLE = os.path.join(ROOT, "library", "schema", "note082_fields_2.json")
OUT = os.path.join(ROOT, "results", "note082", "a10", "c8", "manifest.json")
TABLE_SHA = "8298b3e4dc272c4c88d55f371cd11317d5bbe2bcc150eebcbcae489997d97c50"
ABSENT = object()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


# ----------------------------------------------------------------------------------------------- the base fixture

def load_base():
    files = {}
    for dp, _dn, fn in os.walk(BASE):
        for f in fn:
            p = os.path.join(dp, f)
            files[os.path.relpath(p, BASE).replace(os.sep, "/")] = open(p, "rb").read()
    return files


def tree(files):
    return sha(canon(sorted([p, sha(b)] for p, b in files.items())).encode())


FILES = load_base()
BASE_TREE = tree(FILES)
LEDGER = [ln for ln in FILES["ledger.jsonl"].split(b"\n")[:-1]]
LOG = [ln for ln in FILES["policy_log.jsonl"].split(b"\n")[:-1]]
RECS = [json.loads(x) for x in LEDGER]
CONTRACT = json.loads(FILES["contract.json"])
A_ID, B_ID = json.loads(LOG[0])["id"], json.loads(LOG[1])["id"]
SNAP = {A_ID: json.loads(FILES["policy/%s.json" % A_ID]), B_ID: json.loads(FILES["policy/%s.json" % B_ID])}
OBS_IDS = sorted(p[len("observations/"):-5] for p in FILES if p.startswith("observations/"))
CODE = CONTRACT["code_allowlist"][0]
E = {"e1": RECS[2]["id"], "e2": RECS[3]["id"], "e3": RECS[4]["id"], "e4": RECS[5]["id"], "e5": RECS[6]["id"]}
D = {"d%d" % (i + 1): 7 + i for i in range(10)}
BASE_ROWS = {}
for _i, _r in enumerate(RECS):
    BASE_ROWS[_i] = [_r["event"], _r["id"], "UNPINNED" if _i < 2 else "RECORD" if _r["event"] == "QUARANTINE"
                     else "RECONSTRUCTED"]
REP_KEY = "reproduce:" + json.dumps(["python", "scripts/k.py"])


def names(rec):
    """Entries a record names (C4 point 3): its id, and by for a SUPERSEDE, each only if a JSON string."""
    if not isinstance(rec, dict):
        return set()
    out = {rec["id"]} if isinstance(rec.get("id"), str) else set()
    if rec.get("event") == "SUPERSEDE" and isinstance(rec.get("by"), str):
        out.add(rec["by"])
    return out


BASE_NAMES = {i: names(RECS[i]) for i in range(7, 17)}


def envelope(rec, verdict):
    """C8 R5: event and id are reported when each is a JSON string, else null."""
    if not isinstance(rec, dict):
        return [None, None, verdict]
    ev, rid = rec.get("event"), rec.get("id")
    return [ev if isinstance(ev, str) else None, rid if isinstance(rid, str) else None, verdict]


def taint(row, rec, verdict, extra=None):
    """Rows for one failed record: the record itself, then BLOCKED on every later base decision naming an entry it
    names (a BLOCKED decision taints nothing further)."""
    rows = {row: envelope(rec, verdict)}
    t = names(rec)
    for j in range(row + 1, 17):
        if j >= 7 and BASE_NAMES[j] & t:
            rows[j] = BASE_ROWS[j][:2] + ["BLOCKED"]
    rows.update(extra or {})
    return rows


# ------------------------------------------------------------------------------------------------- the table rules

TBL_BYTES = open(TABLE, "rb").read()
assert sha(TBL_BYTES) == TABLE_SHA, "field table /2 changed"
TBL = json.loads(TBL_BYTES)
KINDS = TBL["candidate"]["required"]["kind"]["one_of"]
EVENTS = TBL["ledger_record"]["all"]["event"]["one_of"]
TS = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
HEX64 = re.compile(r"[0-9a-f]{64}")


def is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def is_ts(v):
    if not isinstance(v, str) or not TS.fullmatch(v):
        return False
    try:
        datetime.datetime.strptime(v, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False
    return True


def is_text(v):  # the writer's _text: a string with something left after str.strip()
    return isinstance(v, str) and bool(v.strip())


def is_prefix_url(v):
    return is_text(v) and v.startswith(("https://", "http://"))


def is_approval_url(v):
    if not isinstance(v, str):
        return False
    try:
        u = urlsplit(v)
        return u.scheme.lower() in ("http", "https") and bool(u.hostname)
    except ValueError:
        return False


def candidate_ok(c):
    """The owner's candidate rules, read from the table (the writer's intake, librarian 1.4)."""
    if not isinstance(c, dict):
        return False
    if not (is_text(c.get("kind")) and c.get("kind") in KINDS):
        return False
    if not (is_text(c.get("claim")) and is_text(c.get("title"))):
        return False
    s = c.get("source")
    if not (isinstance(s, dict) and is_text(s.get("url")) and is_text(s.get("ref"))):
        return False
    chk = c.get("check")
    if not (isinstance(chk, dict) and isinstance(chk.get("type"), str) and chk["type"] in TBL["candidate"]["check"]):
        return False
    for k, spec in TBL["candidate"]["check"][chk["type"]].items():
        if spec.get("optional") and k not in chk:
            continue
        v = chk.get(k)
        t = spec["type"]
        if t == "text" and not is_text(v):
            return False
        if t == "string" and not isinstance(v, str):
            return False
        if t == "prefix_url" and not is_prefix_url(v):
            return False
        if t == "list" and not (isinstance(v, list) and v and all(is_text(x) for x in v)):
            return False
        if "one_of" in spec and v not in spec["one_of"]:
            return False
    return True


def type_ok(t, v):
    if t == "string":
        return isinstance(v, str)
    if t == "int":
        return is_int(v)
    if t == "[int, string]":
        return isinstance(v, list) and len(v) == 2 and is_int(v[0]) and isinstance(v[1], str)
    if t == "ts":
        return is_ts(v)
    if t == "candidate":
        return candidate_ok(v)
    raise ValueError(t)


def record_shape(rec):
    """Column A for a ledger record: (verdict, reason). Precedence C2.1 steps 1-2: any MALFORMED first, then
    MISSING. R1: a required field outside C1.1's MISSING list that is absent is MALFORMED. R2: null on an optional
    field is a present value of the wrong type: MALFORMED."""
    if not isinstance(rec, dict):
        return "MALFORMED", "not an object"
    a = TBL["ledger_record"]["all"]
    if rec.get("event") not in a["event"]["one_of"]:
        return "MALFORMED", "event"
    if not isinstance(rec.get("id"), str):
        return "MALFORMED", "id"
    if "at" not in rec or not is_ts(rec["at"]):
        return "MALFORMED", "at"
    spec = TBL["ledger_record"][rec["event"]]
    missing = []
    for k, s in sorted(spec.items()):
        v = rec.get(k, ABSENT)
        miss_rule = "absent or null: MISSING" in s.get("rule", "")
        if v is ABSENT or (v is None and miss_rule):
            if s.get("optional"):
                continue
            if miss_rule:
                missing.append(k)
                continue
            return "MALFORMED", k + " absent (R1)"
        if not type_ok(s["type"], v):
            return "MALFORMED", k + (" null on an optional field (R2)" if v is None and s.get("optional") else
                                     " null" if v is None else " wrong type")
    if missing:
        return "MISSING", ",".join(missing)
    return "VALID", ""


def snapshot_shape(s):
    """Column A for a policy snapshot (C5 point 1, C6 point 6, /2; R3: approval_ref must be an approval_url)."""
    P = TBL["policy_snapshot"]
    if not isinstance(s, dict) or sorted(s) != sorted(P["exact_keys"]):
        return "MALFORMED", "keys"
    if s["schema"] != P["schema"]["equals"]:
        return "MALFORMED", "schema"
    for k in ("rule", "approved_by"):
        if not isinstance(s[k], str):
            return "MALFORMED", k
    if not (isinstance(s["librarian_sha256"], str) and HEX64.fullmatch(s["librarian_sha256"])):
        return "MALFORMED", "librarian_sha256"
    if not (isinstance(s["resolvers"], list) and all(isinstance(x, str) for x in s["resolvers"])):
        return "MALFORMED", "resolvers"
    if not is_ts(s["approved_at"]):
        return "MALFORMED", "approved_at"
    if not is_approval_url(s["approval_ref"]):
        return "MALFORMED", "approval_ref (R3)"
    m = s["mutable"]
    if not isinstance(m, dict):
        return "MALFORMED", "mutable"
    for decl in m.values():
        if not isinstance(decl, list):
            return "MALFORMED", "mutable value"
        for it in decl:
            if not isinstance(it, dict) or not set(it) <= {"unit", "min", "at"}:
                return "MALFORMED", "mutable item"
            if not isinstance(it.get("unit", ABSENT), str):
                return "MALFORMED", "unit"
            if "min" not in it or not (it["min"] is None or is_int(it["min"])):
                return "MALFORMED", "min"
            if "at" in it and not is_int(it["at"]):
                return "MALFORMED", "at"
    return "VALID", ""


def row_shape(r):
    if not isinstance(r, dict):
        return "MALFORMED", "not an object"
    if r.get("event") != "POLICY":
        return "MALFORMED", "event"
    if not isinstance(r.get("id"), str):
        return "MALFORMED", "id"
    for k in ("at", "effective_from"):
        if not is_ts(r.get(k, ABSENT)):
            return "MALFORMED", k
    if r["effective_from"] < r["at"]:
        return "INVALID_ACTIVATION", "backdated against its own row"
    return "VALID", ""


def obs_shape(o):
    if not isinstance(o, dict):
        return "MALFORMED", "not an object"
    if not isinstance(o.get("key", ABSENT), str):
        return "MALFORMED", "key"
    if not is_int(o.get("rc", ABSENT)):
        return "MALFORMED", "rc"
    ln = o.get("lines", ABSENT)
    if not (isinstance(ln, list) and all(isinstance(x, str) for x in ln)):
        return "MALFORMED", "lines"
    return "VALID", ""


# ------------------------------------------------------------------------------------------------------ variants

GENERIC = [("absent", ABSENT), ("null", None), ("true", True), ("false", False), ("int 0", 0), ("int -1", -1),
           ("int 1", 1), ("float 1.0", 1.0), ("float 1.5", 1.5), ("empty string", ""), ("blank string", " "),
           ("string x", "x"), ("empty list", []), ("list [null]", [None]), ("empty object", {}),
           ("object {x:1}", {"x": 1})]


def fullwidth(s):
    return "".join(chr(ord(ch) - 48 + 0xFF10) if ch.isdigit() else ch for ch in s)


def ts_variants(c):
    return [("ts no Z", c[:-1]), ("ts space for T", c.replace("T", " ")), ("ts fraction", c[:-1] + ".000Z"),
            ("ts LF inside", c + "\n"), ("ts 30 Feb", "2026-02-30T00:00:00Z"), ("ts hour 24", "2026-12-15T24:00:00Z"),
            ("ts leap second", "2026-12-31T23:59:60Z"), ("ts fullwidth digits", fullwidth(c)),
            ("ts lowercase", c.lower()), ("ts offset", c[:-1] + "+00:00"), ("ts basic format", c.replace("-", "").replace(":", "")),
            ("ts valid other (29 Feb 2024)", "2024-02-29T00:00:00Z")]


def str_variants(c):
    return [("clean + trailing space", c + " "), ("NBSP", " "), ("U+001C", "\x1c"), ("zero-width space", "​")]


def hex_variants(c):
    return [("uppercase hex", c.upper()), ("63 hex", c[:-1]), ("65 hex", c + "0"), ("non-hex 64", "g" * 64),
            ("hex64 absent from the store", sha(b"note082 C8 absent artifact"))]


URLS = [("https://", "https://"), ("https://:443", "https://:443"), ("HTTPS://example.invalid", "HTTPS://example.invalid"),
        ("https://example.invalid:443", "https://example.invalid:443"), ("ftp://example.invalid", "ftp://example.invalid"),
        ("example.invalid", "example.invalid"), ("https:///path", "https:///path"), ("https://user@:443", "https://user@:443"),
        ("http://[::1]", "http://[::1]"), ("https://[::1 (urlsplit raises)", "https://[::1"),
        ("port 99999", "https://example.invalid:99999"), ("leading space", " https://example.invalid"),
        ("LF inside", "https://example.invalid\n"), ("javascript://example.invalid", "javascript://example.invalid")]


def int_variants(c):
    return [("same value as float", float(c)), ("same value as string", str(c)), ("2**53", 2 ** 53), ("2**63", 2 ** 63)]


def field_variants(t, c, extra=()):
    out = list(GENERIC)
    if t in ("string", "text"):
        out += str_variants(c) if isinstance(c, str) else []
    if t == "ts":
        out += ts_variants(c)
    if t == "int":
        out += int_variants(c)
    out += list(extra)
    seen, res = set(), []
    for lab, v in out:
        k = "ABSENT" if v is ABSENT else canon(v)
        if k in seen or (v is c) or (v is not ABSENT and v == c and type(v) is type(c)):
            continue
        seen.add(k)
        res.append((lab, v))
    return res


# --------------------------------------------------------------------------------------------------- case writing

CASES = []
SKIPPED = {}


def skip(why):
    SKIPPED[why] = SKIPPED.get(why, 0) + 1


class Fx:
    """One case fixture, in memory."""

    def __init__(self):
        self.f = dict(FILES)
        self.ledger = list(LEDGER)
        self.log = list(LOG)

    def rec(self, i):
        return json.loads(self.ledger[i])

    def set_rec(self, i, rec):
        self.ledger[i] = canon(rec).encode()

    def digest(self, n):
        return sha(b"".join(x + b"\n" for x in self.log[:n]))

    def rebind(self, rows):
        for i in rows:
            r = self.rec(i)
            r["plog"] = [r["plog"][0], self.digest(r["plog"][0])]
            self.set_rec(i, r)

    def put_snapshot(self, old, b):
        new = sha(b)
        self.f.pop("policy/%s.json" % old, None)
        self.f["policy/%s.json" % new] = b
        return new

    def finish(self):
        self.f["ledger.jsonl"] = b"".join(x + b"\n" for x in self.ledger)
        self.f["policy_log.jsonl"] = b"".join(x + b"\n" for x in self.log)
        changed = {p: (sha(b) if p in self.f else None) for p, b in list(FILES.items()) + list(self.f.items())
                   if FILES.get(p) != self.f.get(p)}
        edit = {}
        for name, new, old in (("ledger", self.ledger, LEDGER), ("log", self.log, LOG)):
            d = {str(i): new[i].decode("latin-1") for i in range(len(new)) if i >= len(old) or new[i] != old[i]}
            if d:
                edit[name + "_lines"] = d
            if len(new) != len(old):
                edit[name + "_count"] = len(new)
        store = {p: (self.f[p].decode("latin-1") if p in self.f else None) for p in sorted(changed)
                 if p not in ("ledger.jsonl", "policy_log.jsonl")}
        if store:
            edit["store"] = store
        return {"changed": dict(sorted(changed.items())), "tree": tree(self.f), "edit": edit}


def add(cls, target, field, label, value, a, b, fx, counterpart="BASE", note=""):
    fixture = fx.finish()
    CASES.append({"case": None, "class": cls, "target": target, "field": field, "variant": label,
                  "value": "ABSENT" if value is ABSENT else value if not isinstance(value, bytes) else
                  {"raw_latin1": value.decode("latin-1")}, "A": a, "B": b, "counterpart": counterpart,
                  "note": note, "fixture": fixture})


def b_of(rows, extra_total=None):
    bad = [r for i, r in rows.items() if i >= 2 and r[2] not in ("RECONSTRUCTED", "RECORD")]
    out = {"exit": 1 if bad else 0, "rows": {str(k): v for k, v in sorted(rows.items())}}
    if extra_total:
        out["rows_total"] = extra_total
    return out


def setv(o, path, v):
    """Set or delete a nested key (path a list); a missing parent is created."""
    for k in path[:-1]:
        o = o[k]
    if v is ABSENT:
        o.pop(path[-1], None)
    else:
        o[path[-1]] = copy.deepcopy(v)


# ------------------------------------------------------------------------------------- class D: decision fields

PLACE = {"ADMIT": "d6", "CHECK": "d2", "REJECT": "d10", "SUPERSEDE": "d7", "RESOLVE": "d5"}
ID_PLACE = {"ADMIT": "d6", "CHECK": "d8", "REJECT": "d10", "SUPERSEDE": "d7", "RESOLVE": "d5"}


def id_consequences(dn, rec, verdict):
    """A failed decision with no readable id is not applied, and nothing is tainted by its id (C4 point 3). The
    consequences are written out for each placement used (R4)."""
    row = D[dn]
    if dn == "d6":   # e3 never admitted: d7's successor is not admitted (C4 point 4) -> DIVERGENT, taints e1, e3
        return {row: envelope(rec, verdict), 13: BASE_ROWS[13][:2] + ["DIVERGENT"], 15: BASE_ROWS[15][:2] + ["BLOCKED"]}
    return taint(row, rec, verdict)   # d8, d10, d5: no later decision names their entry; d7: by stays readable


def semantic_decision(ev, dn, f, v, rec):
    """B for a well-typed value that differs from the clean one, where C1-C6 or the table fix the verdict;
    None means not generated (counted)."""
    row = D[dn]
    clean = RECS[row].get(f, ABSENT)
    if f == "policy":
        if not HEX64.fullmatch(v) or ("policy/%s.json" % v) not in FILES:
            return taint(row, rec, "MISSING"), "cited policy cannot be in the store (absent or not a store name)"
        return taint(row, rec, "RETROACTIVE"), "cited policy present but not the one selected"
    if f == "obs":
        if not HEX64.fullmatch(v) or v not in OBS_IDS:
            return taint(row, rec, "MISSING"), "cited observation cannot be in the store"
        return None, "another stored observation (semantic)"
    if f == "plog":
        n, d = v
        if n < 1 or n > len(LOG):
            return taint(row, rec, "TAMPERED"), "count names no prefix of the log (step 3)"
        if d != sha(b"".join(x + b"\n" for x in LOG[:n])):
            return taint(row, rec, "TAMPERED"), "prefix digest does not verify (step 3)"
        return None, "another verified prefix (semantic)"
    if f in ("outcome", "reason"):
        return taint(row, rec, "DIVERGENT"), "well-typed but wrong %s (table: semantic DIVERGENT)" % f
    if ev == "RESOLVE":
        if f == "review":
            return taint(row, rec, "INVALID_RESOLVE"), "not the latest open review of e2"
        if f == "decision":
            if v in ("REJECT", "KEEP_REVIEW"):
                return {}, "another valid resolution; no later decision names e2"
            return taint(row, rec, "INVALID_RESOLVE"), "decision outside ADMIT, REJECT, KEEP_REVIEW"
        if f == "by":
            return taint(row, rec, "INVALID_RESOLVE"), "not a listed resolver (exact string)"
        if f == "approval_ref":
            if is_approval_url(v):
                return {}, "an approval_url"
            return taint(row, rec, "INVALID_RESOLVE"), "not an approval_url"
    if ev == "SUPERSEDE" and f in ("old_line", "new_line") and v is ABSENT:
        return {}, "optional payload copy absent: allowed (/2)"
    if ev == "SUPERSEDE" and f in ("old_line", "new_line"):
        return taint(row, rec, "TAMPERED"), "present payload copy differs from the bound entry (C1.4)"
    if ev == "SUPERSEDE" and f == "by":
        return None, "successor change with a payload present: order within step 6 unregistered (G11)"
    if f in ("at", "id"):
        return None, "well-typed %s change (semantic, G9/G10)" % f
    return None, "semantic, unregistered"


def gen_decisions():
    for ev, dn in sorted(PLACE.items()):
        spec = dict(TBL["ledger_record"][ev])
        fields = sorted(spec) + ["at", "event", "id"]
        for f in fields:
            place = ID_PLACE[ev] if f == "id" else dn
            row = D[place]
            base = RECS[row]
            clean = base.get(f, ABSENT)
            if f == "event":
                extra = [("event " + e, e) for e in EVENTS] + [("event lowercase", ev.lower()), ("event BOGUS", "BOGUS")]
                t = None
            elif f == "at":
                t, extra = "ts", []
            elif f == "id":
                t, extra = "string", []
            else:
                t = spec[f]["type"]
                extra = []
                if f in ("policy", "obs"):
                    extra = hex_variants(clean) + [("path traversal", "../policy/" + A_ID)]
                    if f == "policy":
                        extra.append(("the other policy's id", B_ID if clean == A_ID else A_ID))
                if f == "plog":
                    n, d = clean
                    extra = [("[0, d]", [0, d]), ("[-1, d]", [-1, d]), ("[3, d]", [3, d]), ("[2**53, d]", [2 ** 53, d]),
                             ("[n, D upper]", [n, d.upper()]), ("[n, '']", [n, ""]), ("[n]", [n]),
                             ("[n, d, x]", [n, d, "x"]), ("[true, d]", [True, d]), ("[n.0, d]", [float(n), d]),
                             ("['n', d]", [str(n), d]), ("[n, 1]", [n, 1]), ("[n, null]", [n, None]),
                             ("[null, d]", [None, d]), ("[[n], d]", [[n], d])]
                if f == "review":
                    extra = [("review -1", -1), ("review 9 (a QUARANTINE row)", 9), ("review 11 (itself)", 11),
                             ("review 14 (another entry's open review)", 14), ("review 999", 999)]
                if f == "decision":
                    extra = [("REJECT", "REJECT"), ("KEEP_REVIEW", "KEEP_REVIEW"), ("lowercase admit", "admit"),
                             ("MAYBE", "MAYBE")]
                if f == "by" and ev == "RESOLVE":
                    extra = [("unlisted AI name", "Claude (Anthropic)"), ("lowercase name", "chad holland")]
                if f == "approval_ref":
                    extra = URLS
                if f in ("outcome",):
                    extra = [("DRIFT", "DRIFT"), ("lowercase pass", "pass"), ("BOGUS", "BOGUS")]
                if f == "reason":
                    extra = [("BOGUS", "BOGUS"), ("lowercase", clean.lower())]
            for lab, v in field_variants(t, clean, extra):
                fx = Fx()
                rec = copy.deepcopy(base)
                setv(rec, [f], v)
                fx.set_rec(row, rec)
                a, why = record_shape(rec)
                note = why
                if a in ("MALFORMED", "MISSING"):
                    if not isinstance(rec.get("id"), str):
                        rows = id_consequences(place, rec, a)
                    else:
                        rows = taint(row, rec, a)
                else:
                    if f == "event":
                        skip("event swapped to another type whose required fields are all present (semantic)")
                        continue
                    rows, note = semantic_decision(ev, place, f, v, rec)
                    if rows is None:
                        skip(note)
                        continue
                add("D", {"event": ev, "decision": place, "row": row}, f, lab, v, a, b_of(rows), fx, note=note)


# -------------------------------------------------------------------------- class Q: candidates (owner's rules)

CLEAN_CAND = {
    "reproduce": {"cmd": ["python", "scripts/k.py"], "expect_line": "P6: HELD -- v (1 repos)", "type": "reproduce"},
    "file_contains": {"path": "README.md", "text": "Vincit Omnia Veritas", "type": "file_contains"},
    "api_field": {"equals": "1", "field": "n", "type": "api_field", "url": "https://example.invalid/api"},
    "exists": {"type": "exists", "url": "https://example.invalid/x"},
}


def cand(check):
    return {"check": copy.deepcopy(CLEAN_CAND[check]), "claim": "Running scripts/k.py prints “P6: HELD -- v (1 repos)”.",
            "kind": "finding", "source": {"ref": "scripts/k.py", "url": "https://example.invalid/scripts/k.py"},
            "title": "P6: HELD -- v (1 repos)"}


def entry_id(c):
    """The writer's entry_id (kind, source.ref, claim), applied to whatever values the candidate holds."""
    s = c.get("source") if isinstance(c, dict) else None
    ref = s.get("ref") if isinstance(s, dict) else None
    return sha(json.dumps([c.get("kind") if isinstance(c, dict) else None, ref,
                           c.get("claim") if isinstance(c, dict) else None]).encode())[:12]


def q_record(c, at="2026-12-16T03:00:00Z"):
    return {"at": at, "entry": c, "event": "QUARANTINE", "id": entry_id(c)}


def q_append(rec):
    fx = Fx()
    fx.ledger.append(canon(rec).encode())
    return fx


def q_case(cls, ctype, path, lab, v, c, counterpart):
    rec = q_record(c)
    a = "VALID" if candidate_ok(c) else "MALFORMED"
    rows = {17: envelope(rec, "RECORD" if a == "VALID" else "MALFORMED")}
    add(cls, {"event": "QUARANTINE", "row": 17, "appended": True, "check_type": ctype}, ".".join(path), lab, v, a,
        b_of(rows, 18), q_append(rec), counterpart=counterpart,
        note="writer intake must " + ("accept" if a == "VALID" else "refuse") + " (P16-P11)")
    return a


def gen_candidates():
    for ctype in sorted(CLEAN_CAND):
        c0 = cand(ctype)
        add("Q", {"event": "QUARANTINE", "row": 17, "appended": True, "check_type": ctype}, "(clean)", "clean", None,
            "VALID", b_of({17: envelope(q_record(c0), "RECORD")}, 18), q_append(q_record(c0)), counterpart="-",
            note="clean counterpart for every %s candidate case" % ctype)
    cp = "Q clean reproduce"
    req = TBL["candidate"]["required"]
    first_refused = {}
    for f in sorted(req):
        if f in ("check", "source"):
            continue
        clean = cand("reproduce")[f]
        extra = [("kind " + k, k) for k in KINDS] + [("kind capitalised", "Finding"), ("kind unknown", "unknown")] \
            if f == "kind" else []
        for lab, v in field_variants("text", clean, extra):
            c = cand("reproduce")
            setv(c, [f], v)
            if q_case("Q", "reproduce", [f], lab, v, c, cp) == "MALFORMED":
                first_refused.setdefault((f,), (lab, v))
    for f in ("ref", "url"):
        for lab, v in field_variants("text", cand("reproduce")["source"][f]):
            c = cand("reproduce")
            setv(c, ["source", f], v)
            if q_case("Q", "reproduce", ["source", f], lab, v, c, cp) == "MALFORMED":
                first_refused.setdefault(("source", f), (lab, v))
    for lab, v in GENERIC + [("source with an extra key", {"ref": "scripts/k.py", "url": "https://example.invalid/scripts/k.py", "x": 1})]:
        if v is not ABSENT and v == cand("reproduce")["source"]:
            continue
        c = cand("reproduce")
        setv(c, ["source"], v)
        if q_case("Q", "reproduce", ["source"], lab, v, c, cp) == "MALFORMED":
            first_refused.setdefault(("source",), (lab, v))
    for lab, v in GENERIC + [("check with an extra key", dict(CLEAN_CAND["reproduce"], x=1))]:
        c = cand("reproduce")
        setv(c, ["check"], v)
        if q_case("Q", "reproduce", ["check"], lab, v, c, cp) == "MALFORMED":
            first_refused.setdefault(("check",), (lab, v))
    for ctype in sorted(CLEAN_CAND):
        cpt = "Q clean " + ctype
        for lab, v in GENERIC + [("type " + t, t) for t in sorted(CLEAN_CAND) if t != ctype] + \
                [("type capitalised", ctype.capitalize()), ("type list", [ctype])]:
            c = cand(ctype)
            setv(c, ["check", "type"], v)
            q_case("Q", ctype, ["check", "type"], lab, v, c, cpt)
        for k, s in sorted(TBL["candidate"]["check"][ctype].items()):
            clean = CLEAN_CAND[ctype].get(k, ABSENT)
            t = s["type"]
            extra = []
            if t == "prefix_url":
                extra = [("https:// only", "https://"), ("http://x", "http://x"), ("HTTP://x", "HTTP://x"),
                         ("ftp://x", "ftp://x"), ("https:/x", "https:/x"), ("leading space", " https://x")]
            if t == "list":
                extra = [("list ['']", [""]), ("list [' ']", [" "]), ("list with an int", ["python", 1]),
                         ("nested list", [["python"]]), ("list with null", ["python", None]), ("string", "python"),
                         ("NBSP item", [" "])]
            if "one_of" in s:
                extra = [("format " + x, x) for x in s["one_of"]] + [("format yaml", "yaml"), ("format JSON", "JSON")]
            vt = "text" if t in ("text", "prefix_url") else "string" if t == "string" else "list"
            for lab, v in field_variants(vt, clean, extra):
                c = cand(ctype)
                setv(c, ["check", k], v)
                a = q_case("Q", ctype, ["check", k], lab, v, c, cpt)
                if a == "MALFORMED" and ctype == "reproduce":
                    first_refused.setdefault(("check", k), (lab, v))
    # record-level fields of the appended QUARANTINE
    for f in ("at", "event", "id", "entry"):
        rec0 = q_record(cand("reproduce"))
        t = {"at": "ts", "id": "string"}.get(f)
        extra = [("event " + e, e) for e in EVENTS if e != "QUARANTINE"] if f == "event" else []
        for lab, v in field_variants(t, rec0[f], extra) if t else (GENERIC + extra):
            rec = copy.deepcopy(rec0)
            setv(rec, [f], v)
            a, why = record_shape(rec)
            if a == "VALID":
                if f == "at":
                    skip("well-typed at change (semantic, G9/G10)")
                    continue
                if f == "id":
                    rows = {17: envelope(rec, "RECORD")}
                else:
                    skip("QUARANTINE event swapped to a type whose required fields are present (semantic)")
                    continue
            else:
                rows = {17: envelope(rec, a)}
            add("Q", {"event": "QUARANTINE", "row": 17, "appended": True, "check_type": "reproduce"}, f, lab, v, a,
                b_of(rows, 18), q_append(rec), counterpart=cp, note=why)
    # taint: one refused variant per candidate field, placed on e1's QUARANTINE (row 2): N47's pattern
    for path, (lab, v) in sorted(first_refused.items()):
        rec = copy.deepcopy(RECS[2])
        setv(rec["entry"], list(path), v)
        fx = Fx()
        fx.set_rec(2, rec)
        add("Q1", {"event": "QUARANTINE", "row": 2, "entry": "e1"}, ".".join(path), lab, v, "MALFORMED",
            b_of(taint(2, rec, "MALFORMED")), fx, note="a malformed QUARANTINE taints its entry (C5 point 1)")


# --------------------------------------------------------------------- class S: policy snapshot B (two contexts)

def snap_case(lab, field, v, s_obj=None, raw=None):
    """Context (i): d9 and d10 cite the changed B. Context (ii): d10 re-pinned to A over the same 2-row prefix."""
    out = []
    for ctx in ("i", "ii"):
        fx = Fx()
        b = raw if raw is not None else canon(s_obj).encode()
        new = fx.put_snapshot(B_ID, b)
        r1 = json.loads(fx.log[1])
        r1["id"] = new
        fx.log[1] = canon(r1).encode()
        for i in (15, 16):
            r = fx.rec(i)
            r["policy"] = new if (ctx == "i" or i == 15) else A_ID
            fx.set_rec(i, r)
        fx.rebind([15, 16])
        if raw is not None:
            a, why = "MALFORMED", "raw JSON refused (strict)"
        else:
            a, why = snapshot_shape(s_obj)
        d9, d10 = fx.rec(15), fx.rec(16)
        if a == "MALFORMED":
            r15 = envelope(d9, "MALFORMED")
            r16 = envelope(d10, "MALFORMED") if ctx == "i" else None
            note = why + "; " + ("cited: MALFORMED before selection (R3)" if ctx == "i" else
                                 "uncited B is provably invalid and skipped; d10 judged under A (R3)")
        else:
            sem = snap_semantic(s_obj)
            if sem is None:
                skip("snapshot: well-typed value change (semantic)")
                return
            v15, v16, note = sem
            if v15 == "MISSING_CODE" and ctx == "ii":
                skip("snapshot: code absent, uncited in selection (G12)")
                continue
            if v15 == "MISSING_CODE":
                v15 = v16 = "MISSING"
            r15 = envelope(d9, v15) if v15 != "RECONSTRUCTED" else None
            if ctx == "i":
                r16 = envelope(d10, v16) if v16 != "RECONSTRUCTED" else None
            else:   # d10 cites A: a valid B is selected (RETROACTIVE); an invalid one is skipped (RECONSTRUCTED)
                r16 = envelope(d10, "RECONSTRUCTED" if v16 == "RETROACTIVE" else "RETROACTIVE")
                r16 = None if r16[2] == "RECONSTRUCTED" else r16
        rows = {k: x for k, x in ((15, r15), (16, r16)) if x}
        add("S", {"artifact": "policy B", "context": ctx}, field, lab, v, a, b_of(rows), fx,
            counterpart="BASE" if ctx == "i" else "S9", note=note)


def snap_semantic(s):
    """(verdict for d9, verdict for d10, note) for a well-typed change of B, in context (i); None: not generated."""
    b0 = SNAP[B_ID]
    diff = sorted(k for k in s if s[k] != b0.get(k))
    if diff == ["approved_by"]:
        return "RETROACTIVE", "RETROACTIVE", "approver not listed: activation provably invalid, A selected"
    if diff == ["approved_at"]:
        if s["approved_at"] > "2026-12-16T00:00:00Z":
            return "RETROACTIVE", "RETROACTIVE", "approved after effective_from: backdated, A selected"
        return "RECONSTRUCTED", "RECONSTRUCTED", "approved at or before effective_from (inclusive)"
    if diff == ["librarian_sha256"]:
        return "MISSING_CODE", "MISSING_CODE", "pinned code absent (step 4)"
    if diff in (["resolvers"], ["rule"], ["approval_ref"]):
        return "RECONSTRUCTED", "RECONSTRUCTED", "no decision under B uses this value"
    if diff == ["mutable"]:
        m = s["mutable"]
        items = m.get("scripts/k.py P2") if isinstance(m, dict) and len(m) == 1 else None
        if isinstance(items, list) and len(items) == 1 and items[0].get("unit") == "repos":
            it = items[0]
            if it.get("min") in (1, None) and it.get("at", 0) == 0 and type(it.get("at", 0)) is int:
                return "RECONSTRUCTED", "RECONSTRUCTED", "min null (C6 counterpart) or at defaulted: same rule outcome"
    return None


def gen_snapshots():
    b0 = SNAP[B_ID]
    item0 = b0["mutable"]["scripts/k.py P2"][0]
    for k in sorted(b0):
        t = {"rule": "string", "approved_by": "string", "approved_at": "ts"}.get(k)
        extra = []
        if k == "approval_ref":
            extra = URLS
        if k == "librarian_sha256":
            extra = hex_variants(b0[k])
        if k == "schema":
            extra = [("note082-policy/2", "note082-policy/2"), ("uppercase", b0[k].upper())]
        if k == "resolvers":
            extra = [("[1]", [1]), ("name not in a list", "Chad Holland"), ("nested", [["Chad Holland"]])]
        if k == "approved_by":
            extra = [("unlisted AI name", "Claude (Anthropic)")]
        if k == "approved_at":
            extra = [("equal to effective_from", "2026-12-16T00:00:00Z"), ("one second after effective_from", "2026-12-16T00:00:01Z")]
        if k == "mutable":
            extra = [("declaration not a list", {"scripts/k.py P2": {}}), ("item not an object", {"scripts/k.py P2": [1]}),
                     ("item empty", {"scripts/k.py P2": [{}]})]
        for lab, v in field_variants(t, b0[k], extra):
            s = copy.deepcopy(b0)
            setv(s, [k], v)
            snap_case(lab, k, v, s)
    for k, t in (("unit", "string"), ("min", None), ("at", "int")):
        extra = [("min null", None)] if k == "min" else []
        for lab, v in field_variants(t, item0[k], extra) if t else GENERIC:
            s = copy.deepcopy(b0)
            setv(s["mutable"]["scripts/k.py P2"][0], [k], v)
            if k == "unit" and isinstance(v, str):
                skip("snapshot: well-typed value change (semantic)")
                continue
            snap_case(lab, "mutable.item." + k, v, s)
    s = copy.deepcopy(b0)
    s["mutable"]["scripts/k.py P2"][0]["x"] = 1
    snap_case("item extra key", "mutable.item", {"x": 1}, s)
    s = copy.deepcopy(b0)
    s["x"] = 1
    snap_case("snapshot extra key", "(keys)", {"x": 1}, s)
    c = canon(b0)
    raws = [("duplicate key (same value)", c.replace('"rule":"strict-1.12"', '"rule":"strict-1.12","rule":"strict-1.12"')),
            ("NaN in min", c.replace('"min":1', '"min":NaN')), ("Infinity in min", c.replace('"min":1', '"min":Infinity')),
            ("1e309 in min", c.replace('"min":1', '"min":1e309')), ("UTF-8 BOM", "﻿" + c),
            ("trailing garbage", c + " x"), ("invalid UTF-8 in rule", None)]
    for lab, txt in raws:
        b = txt.encode("utf-8") if txt is not None else c.replace('"strict-1.12"', '"strict-1.12\xff"').encode("latin-1")
        snap_case(lab, "(raw)", b, raw=b)


# ------------------------------------------------------------------------------- class L: policy-log row B (row 1)

def gen_log_rows():
    r0 = json.loads(LOG[1])
    for k in sorted(r0):
        t = {"at": "ts", "effective_from": "ts", "id": "string"}.get(k)
        extra = [("lowercase", "policy"), ("BOGUS", "BOGUS")] if k == "event" else []
        if k == "id":
            extra = [("A's id", A_ID), ("hex64 absent from the store", sha(b"note082 C8 absent artifact")),
                     ("uppercase", r0["id"].upper())]
        if k == "at":
            extra = [("at equal to effective_from", r0["effective_from"]), ("at one second after effective_from", "2026-12-16T00:00:01Z")]
        for lab, v in field_variants(t, r0[k], extra) if (t or extra) else GENERIC:
            r = copy.deepcopy(r0)
            setv(r, [k], v)
            log_case(lab, k, v, canon(r).encode(), r)
    c = canon(r0)
    for lab, txt in [("not JSON", "{"), ("blank line", ""), ("duplicate key (same value)", c.replace('"event":"POLICY"', '"event":"POLICY","event":"POLICY"')),
                     ("JSON array", "[]"), ("trailing garbage", c + " x"), ("NaN as an extra value", c[:-1] + ',"x":NaN}')]:
        log_case(lab, "(raw)", txt, txt.encode(), None)


def log_case(lab, field, v, b, r):
    fx = Fx()
    fx.log[1] = b
    fx.rebind([15, 16])
    if r is None:
        a, why = "MALFORMED", "raw row refused"
        if field == "(raw)" and lab == "NaN as an extra value":
            a, why = "MALFORMED", "non-finite number (strict)"
    else:
        a, why = row_shape(r)
    d9, d10 = fx.rec(15), fx.rec(16)
    if a in ("MALFORMED", "INVALID_ACTIVATION"):
        rows = {15: envelope(d9, "RETROACTIVE"), 16: envelope(d10, "RETROACTIVE")}
        note = why + ": a provably invalid activation, skipped; A selected for d9, d10 (C6, /2 invalid_row)"
    elif field == "id":
        if v == A_ID:
            rows, note = {15: envelope(d9, "RETROACTIVE"), 16: envelope(d10, "RETROACTIVE")}, "row activates A: A selected"
        else:
            rows, note = {15: envelope(d9, "MISSING"), 16: envelope(d10, "MISSING")}, \
                "possibly valid row whose snapshot is absent: no fallback (C6 point 4)"
    elif field == "at":
        rows, note = {}, "row time at or before effective_from"
    else:
        skip("log row: well-typed effective_from change (semantic; N2b, N28, N30)")
        return
    add("L", {"artifact": "policy log row 1 (B)"}, field, lab, v, "VALID" if a == "VALID" else a, b_of(rows), fx,
        note=note)


# ------------------------------------------------------------------------------- class O: d10's observation

def gen_observations():
    oid = RECS[16]["obs"]
    o0 = json.loads(FILES["observations/%s.json" % oid])
    for k in sorted(o0):
        t = {"key": "string", "rc": "int"}.get(k)
        extra = [("lines nested", [[]]), ("lines with an int", [1])] if k == "lines" else []
        if k == "key":
            extra = [("another command's key", "reproduce:" + json.dumps(["python", "scripts/u.py"]))]
        for lab, v in field_variants(t, o0[k], extra) if t else GENERIC + extra:
            o = copy.deepcopy(o0)
            setv(o, [k], v)
            a, why = obs_shape(o)
            obs_case(lab, k, v, canon(o).encode(), a, why)
    c = canon(o0)
    for lab, txt in [("duplicate key (same value)", c.replace('"rc":0', '"rc":0,"rc":0')), ("NaN as rc", c.replace('"rc":0', '"rc":NaN')),
                     ("UTF-8 BOM", "﻿" + c), ("trailing garbage", c + " x")]:
        obs_case(lab, "(raw)", txt, txt.encode(), "MALFORMED", "raw JSON refused (strict)")


def obs_case(lab, field, v, b, a, why):
    fx = Fx()
    old = RECS[16]["obs"]
    fx.f.pop("observations/%s.json" % old)
    new = sha(b)
    fx.f["observations/%s.json" % new] = b
    r = fx.rec(16)
    r["obs"] = new
    fx.set_rec(16, r)
    if a == "MALFORMED":
        rows, note = {16: envelope(r, "MALFORMED")}, why + ": cited observation MALFORMED (step 4)"
    elif field == "key":
        rows, note = {16: envelope(r, "DIVERGENT")}, "stored key does not match the entry's command (C1.4)"
    else:
        skip("observation: well-typed rc or lines change (semantic)")
        return
    add("O", {"artifact": "observation cited by d10"}, field, lab, v, a, b_of(rows), fx, note=note)


# --------------------------------------------------------------------------------- class J: raw ledger lines

def gen_raw():
    rec = RECS[16]
    c = canon(rec)
    body = c[:-1]
    cases = [
        ("not JSON", "{"), ("NaN as an extra value", body + ',"x":NaN}'), ("Infinity", body + ',"x":Infinity}'),
        ("-Infinity", body + ',"x":-Infinity}'), ("1e309", body + ',"x":1e309}'), ("1E400", body + ',"x":1E400}'),
        ("duplicate key (same value)", c.replace('"reason":"REJECT_CHECK_FAILED"', '"reason":"REJECT_CHECK_FAILED","reason":"REJECT_CHECK_FAILED"')),
        ("JSON array", "[]"), ("JSON string", '"x"'), ("trailing garbage", c + " x"), ("two objects", c + c),
        ("UTF-8 BOM", "﻿" + c), ("whitespace only", " "),
    ]
    for lab, txt in cases:
        fx = Fx()
        fx.ledger[16] = txt.encode("utf-8")
        add("J", {"row": 16, "decision": "d10"}, "(raw line)", lab, txt, "MALFORMED",
            b_of({16: [None, None, "MALFORMED"]}), fx, note="refused by the strict parser: nothing is read (R5)")
    fx = Fx()
    fx.ledger[16] = c.replace('"note":""', '"note":"\xff"').encode("latin-1")
    add("J", {"row": 16, "decision": "d10"}, "(raw line)", "invalid UTF-8", {"raw": "0xff in note"}, "MALFORMED",
        b_of({16: [None, None, "MALFORMED"]}), fx, note="invalid UTF-8: nothing is read (R5)")
    for lab, extra in [("finite extra value -0", body + ',"x":-0}'), ("finite extra value 1.0e308", body + ',"x":1.0e308}')]:
        fx = Fx()
        fx.ledger[16] = extra.encode()
        add("J", {"row": 16, "decision": "d10"}, "(raw line)", lab, extra, "VALID", b_of({}), fx,
            note="an allowed extra key with a finite number")
    # framing
    led = b"".join(x + b"\n" for x in LEDGER)[:-1]
    f = dict(FILES)
    f["ledger.jsonl"] = led
    CASES.append({"case": None, "class": "J", "target": {"row": 16, "decision": "d10"}, "field": "(framing)",
                  "variant": "final LF deleted", "value": "ABSENT", "A": "MALFORMED",
                  "B": b_of({16: envelope(rec, "MALFORMED")}), "counterpart": "BASE",
                  "note": "a ledger line after the boundary without its LF is MALFORMED (C4 point 1); the line is read",
                  "fixture": {"changed": {"ledger.jsonl": sha(led)}, "tree": tree(f), "edit": {"ledger_final_lf": False}}})
    fx = Fx()
    fx.ledger.append(b"")
    add("J", {"row": 17}, "(framing)", "blank line appended", "", "MALFORMED", b_of({17: [None, None, "MALFORMED"]}, 18),
        fx, note="no blank lines after the boundary")
    q = q_record(cand("reproduce"))
    t = canon(q).replace('"ref":"scripts/k.py"', '"ref":"scripts/k.py","ref":"scripts/k.py"')
    fx = Fx()
    fx.ledger.append(t.encode())
    add("J", {"row": 17, "appended": True}, "(raw line)", "nested duplicate key in entry.source", t, "MALFORMED",
        b_of({17: [None, None, "MALFORMED"]}, 18), fx, note="duplicate keys at any depth (strict)")


# ------------------------------------------------------------------------------------ class X: NO_RESULT

def gen_no_result():
    c = canon(CONTRACT)
    for lab, b, what in [
        ("contract absent", None, "contract"), ("contract not JSON", b"{", "contract"),
        ("contract duplicate key", c.replace('"ledger":"ledger.jsonl"', '"ledger":"ledger.jsonl","ledger":"ledger.jsonl"').encode(), "contract"),
        ("contract without boundary", canon({k: v for k, v in CONTRACT.items() if k != "boundary"}).encode(), "contract"),
        ("contract boundary.lines true", canon(dict(CONTRACT, boundary={"lines": True, "sha256": CONTRACT["boundary"]["sha256"]})).encode(), "contract"),
        ("contract approvers not a list", canon(dict(CONTRACT, approvers="Chad Holland")).encode(), "contract"),
    ]:
        f = dict(FILES)
        if b is None:
            f.pop("contract.json")
        else:
            f["contract.json"] = b
        CASES.append({"case": None, "class": "X", "target": {"file": "contract.json"}, "field": "(file)", "variant": lab,
                      "value": None, "A": "-", "B": {"no_result": what, "exit": 1}, "counterpart": "BASE",
                      "note": "R6: NO_RESULT, exit 1, no rows", "fixture": {"changed": {"contract.json": sha(b) if b else None},
                                                                           "tree": tree(f), "edit": {"store": {"contract.json": None if b is None else b.decode("latin-1")}}}})
    for name, what in (("ledger.jsonl", "ledger"), ("policy_log.jsonl", "policy_log")):
        f = dict(FILES)
        f.pop(name)
        CASES.append({"case": None, "class": "X", "target": {"file": name}, "field": "(file)", "variant": name + " absent",
                      "value": None, "A": "-", "B": {"no_result": what, "exit": 1}, "counterpart": "BASE",
                      "note": "R6: NO_RESULT, exit 1, no rows", "fixture": {"changed": {name: None}, "tree": tree(f), "edit": {"store": {name: None}}}})


# ---------------------------------------------------------------------- column C: hand-written semantic controls

SEMANTIC = [
    ("S1", "d5 review = 14 (another entry's open review)", {"11": "INVALID_RESOLVE"}, 1),
    ("S2", "d2 outcome = DRIFT", {"8": "DIVERGENT", "9": "BLOCKED", "13": "BLOCKED"}, 1),
    ("S3", "d10 obs = 64 zeros (well-shaped, absent)", {"16": "MISSING"}, 1),
    ("S4", "N53 as registered: log row 3 {at 2026-12-16T05:00:00Z, effective_from 2026-12-16T03:00:00Z, id: hex64 with no snapshot}; "
           "row 17 CHECK PASS of e2 at 2026-12-16T06:00:00Z citing B, plog [3, digest], clean P3 observation", {}, 0),
    ("S5", "as S4 but the row's at is 2026-12-16T02:30:00Z (possibly valid, snapshot absent)", {"17": "MISSING"}, 1),
    ("S6", "as S5 but the row's snapshot is present: policy C = B with approved_at 2026-12-16T02:00:00Z; row 17 cites C", {}, 0),
    ("S7", "two contexts: B.approval_ref = https:// (rehashed, log row and d9 re-bound); d10 re-pinned to A over the 2-row prefix",
     {"15": "MALFORMED"}, 1),
    ("S8", "as S7 with approval_ref HTTPS://example.invalid (valid): B selected for d10", {"16": "RETROACTIVE"}, 1),
    ("S9", "B unchanged; d10 re-pinned to A over the 2-row prefix", {"16": "RETROACTIVE"}, 1),
    ("S10", "B's snapshot deleted; d10 re-pinned to A (= N29)", {"15": "MISSING", "16": "MISSING"}, 1),
    ("S11", "one byte of B changed, not re-bound; d10 re-pinned to A", {"15": "TAMPERED", "16": "TAMPERED"}, 1),
    ("S12", "B.approved_by = Claude (Anthropic), rehashed and re-bound", {"15": "RETROACTIVE", "16": "RETROACTIVE"}, 1),
    ("S13", "d6 id = 42 (no readable id)", {"12": "MALFORMED (event ADMIT, id null)", "13": "DIVERGENT", "15": "BLOCKED"}, 1),
    ("S14", "d7 by = its own id (e1), old_line and new_line removed", {"13": "DIVERGENT"}, 1),
    ("S15", "d7 by = e2 (admitted by d5, not admissible on d7's observation), payload lines removed", {"13": "DIVERGENT"}, 1),
    ("S16", "d7 by = 000000000000 (never quarantined), payload lines removed", {"13": "DIVERGENT"}, 1),
    ("S17", "d6 plog = [-1, its n=1 digest] (a slice lines[:-1] would verify it)", {"12": "TAMPERED", "13": "BLOCKED", "15": "BLOCKED"}, 1),
    ("S18", "d5 review = -1", {"11": "INVALID_RESOLVE"}, 1),
    ("S19", "d5 approval_ref = https://[::1 (urlsplit raises)", {"11": "INVALID_RESOLVE"}, 1),
    ("S20", "d5 approval_ref = https://example.invalid:99999 (the hostname rule never reads the port)", {}, 0),
    ("S21", "d10 obs = its real id in uppercase", {"16": "MISSING"}, 1),
    ("S22", "d2 at in fullwidth digits", {"8": "MALFORMED", "9": "BLOCKED", "13": "BLOCKED"}, 1),
    ("S23", "B.approved_at = 2026-12-16T00:00:00Z (equal to effective_from)", {}, 0),
    ("S24", "B.approved_at = 2026-12-16T00:00:01Z", {"15": "RETROACTIVE", "16": "RETROACTIVE"}, 1),
    ("S25", "log row 1 at = 2026-12-16T00:00:00Z (equal to effective_from), d9 and d10 re-bound", {}, 0),
    ("S26", "log row 1 at = 2026-12-16T00:00:01Z, d9 and d10 re-bound", {"15": "RETROACTIVE", "16": "RETROACTIVE"}, 1),
    ("S27", "row 17: CHECK PASS of 000000000000 (never quarantined) at 2026-12-16T03:00:00Z under B, clean observation", {"17": "DIVERGENT"}, 1),
    ("S28", "contract code_allowlist = [] (d5, a RESOLVE, executes no pinned code: its row is left OPEN, G13)",
     dict({str(i): "UNTRUSTED_CODE" for i in range(7, 17) if i != 11}, **{"11": "OPEN (G13)"}), 1),
    ("S29", "contract approvers = []", {str(i): "RETROACTIVE" for i in range(7, 17)}, 1),
    ("S30", "d5 approval_ref = https://example.invalid followed by an escaped LF (urlsplit removes it; G7)", {}, 0),
    ("S31", "log row 0 (A) not JSON; every plog re-bound", dict({str(i): "RETROACTIVE" for i in range(7, 15)}, **{"15": "BLOCKED"}), 1),
    ("S32", "d1 id = 42 (no readable id): e1 never admitted", {"7": "MALFORMED (event ADMIT, id null)", "8": "DIVERGENT", "9": "BLOCKED", "13": "BLOCKED"}, 1),
]


# --------------------------------------------------------------------------------------------- planted defects

PLANTED = [
    ("M23", "accept a boolean where an int is required", "plog [true, d]; review true; observation rc true"),
    ("M24", "treat null on an optional field as absent", "SUPERSEDE old_line null and new_line null (R2)"),
    ("M25", "judge an absent outcome or reason as a value mismatch", "CHECK outcome absent; REJECT reason absent (R1)"),
    ("M26", "slice the log with a negative count", "S17; plog [-1, d] on d6"),
    ("M27", "accept an approval reference by its https:// prefix", "approval_ref https:// and https://:443 (D and S)"),
    ("M28", "let urlsplit's exception escape", "S19 and approval_ref https://[::1 (D and S)"),
    ("M29", "match timestamps with \\d", "S22 and every fullwidth-digit ts variant"),
    ("M30", "accept duplicate keys (last wins)", "J, S, L and O duplicate-key cases"),
    ("M31", "accept non-finite numbers", "J NaN, Infinity, 1e309, 1E400; S and O NaN"),
    ("M32", "treat a malformed uncited snapshot as unauthenticatable (MISSING) instead of skipping it", "S context (ii) cases; S7"),
    ("M33", "compare resolver names after strip or casefold", "by lowercase name; by clean + trailing space"),
    ("M34", "skip the observation rc check", "O rc cases"),
    ("M35", "refuse extra keys in candidates (over-refusal)", "Q source and check with an extra key"),
    ("M36", "allow extra snapshot keys", "S snapshot extra key; S item extra key"),
    ("M37", "copy a non-string event or id into the output row", "D id and event variants; R5 envelope"),
    ("M38", "treat approved_at equal to effective_from as backdated", "S23; approved_at equal to effective_from"),
]


def build():
    CASES.clear()
    SKIPPED.clear()
    gen_decisions()
    gen_candidates()
    gen_snapshots()
    gen_log_rows()
    gen_observations()
    gen_raw()
    gen_no_result()
    for i, c in enumerate(CASES):
        c["case"] = "C8-%04d" % (i + 1)
    return {
        "about": "note082 Amendment 10 (P16), clarification C8: generated case manifest and expected matrix. Registration "
                 "only: nothing here was built or run. Written by Claude (Anthropic, Claude Opus 5.5) at Chad Holland's "
                 "direction; human validation: not performed.",
        "table": {"path": "library/schema/note082_fields_2.json", "sha256": TABLE_SHA},
        "base": {"path": "results/note082/a10/fixture/base", "tree": BASE_TREE},
        "tree_rule": "sha256 of canonical JSON of the sorted list of [relative path, sha256 of the file bytes]",
        "rows_rule": "B.rows lists every row whose [event, id, verdict] differs from the base; unlisted rows: 0-1 UNPINNED, "
                     "2-6 RECORD, 7-16 RECONSTRUCTED; rows_total when rows are added",
        "edit_rule": "fixture.edit gives the exact change from the base: ledger_lines and log_lines map a 0-based line "
                     "index to the full new line (without its LF) decoded as latin-1, so every byte is exact; *_count "
                     "is the new line count when lines are added; store maps a fixture-relative path to the new file "
                     "bytes (latin-1) or null when the file is removed; ledger_final_lf false: the last LF is deleted. "
                     "fixture.changed gives the sha256 of every changed file and fixture.tree the identity of the whole case",
        "cases": CASES,
        "semantic_controls": [{"id": a, "change": b, "rows": c, "exit": d} for a, b, c, d in SEMANTIC],
        "planted_defects": [{"id": a, "defect": b, "caught_by": c} for a, b, c in PLANTED],
        "not_generated": dict(sorted(SKIPPED.items())),
    }


def coverage(m):
    from collections import Counter
    cs = m["cases"]
    lines = ["C8 manifest: %d cases; %d semantic controls; %d planted defects" % (len(cs), len(m["semantic_controls"]),
                                                                              len(m["planted_defects"]))]
    lines.append("base tree %s" % m["base"]["tree"])
    for title, key in (("by class", lambda c: c["class"]), ("by column A", lambda c: c["A"]),
                       ("by B exit", lambda c: "exit %d" % c["B"]["exit"]),
                       ("by B verdict on the target", lambda c: c["B"].get("no_result") and "NO_RESULT" or
                        (sorted({v[2] for v in c["B"]["rows"].values()} - {"BLOCKED"}) or ["(base)"])[0]),
                       ("by event (D)", lambda c: c["class"] == "D" and c["target"]["event"]),
                       ("by check type (Q)", lambda c: c["class"] == "Q" and c["target"]["check_type"]),
                       ("by S context", lambda c: c["class"] == "S" and c["target"]["context"])):
        cnt = Counter(str(key(c)) for c in cs)
        cnt.pop("False", None)
        lines.append("%s: %s" % (title, ", ".join("%s %d" % (k, v) for k, v in sorted(cnt.items(), key=lambda x: str(x[0])))))
    fields = Counter((c["class"], c["field"]) for c in cs)
    lines.append("distinct (class, field) pairs: %d; distinct variant labels: %d" % (len(fields), len({c["variant"] for c in cs})))
    blocked = sum(1 for c in cs if any(v[2] == "BLOCKED" for v in c["B"].get("rows", {}).values()))
    lines.append("cases with a BLOCKED dependent: %d" % blocked)
    lines.append("not generated (semantic, counted): %d" % sum(m["not_generated"].values()))
    for k, v in m["not_generated"].items():
        lines.append("  %3d  %s" % (v, k))
    trees = Counter(c["fixture"]["tree"] for c in cs)
    lines.append("distinct fixture trees: %d (of %d cases)" % (len(trees), len(cs)))
    return "\n".join(lines)


def apply_edit(edit):
    """Rebuild a case fixture from the base and its manifest edit alone (for the builder and for --check)."""
    f = dict(FILES)
    for name, path, base in (("ledger", "ledger.jsonl", LEDGER), ("log", "policy_log.jsonl", LOG)):
        lines = list(base) + [b""] * max(0, edit.get(name + "_count", len(base)) - len(base))
        for i, t in edit.get(name + "_lines", {}).items():
            lines[int(i)] = t.encode("latin-1")
        f[path] = b"".join(x + b"\n" for x in lines)
    if edit.get("ledger_final_lf") is False:
        f["ledger.jsonl"] = f["ledger.jsonl"][:-1]
    for p, t in edit.get("store", {}).items():
        if t is None:
            f.pop(p, None)
        else:
            f[p] = t.encode("latin-1")
    return f


def main(argv):
    m = build()
    bad = [c["case"] for c in m["cases"] if tree(apply_edit(c["fixture"]["edit"])) != c["fixture"]["tree"]]
    print("edit replay: %d of %d cases rebuild their fixture tree from the base and the edit alone"
          % (len(m["cases"]) - len(bad), len(m["cases"])))
    if bad:
        print("EDIT REPLAY FAILED: %s" % bad[:10])
        return 1
    text = json.dumps(m, sort_keys=True, indent=1, ensure_ascii=True) + "\n"
    if "--check" in argv:
        same = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == text
        print("manifest %s" % ("unchanged" if same else "DIFFERS"))
        return 0 if same else 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    print(coverage(m))
    print("manifest sha256 %s" % sha(text.encode()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
