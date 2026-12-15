"""The Veritas Library examiner (note082 Amendment 10, P16; examiner 2).

Reconstructs, for every decision in a library ledger, which policy, declarations, code and observation allowed it,
from the ledger, the content-addressed policy store, the policy log and the observation store only. It never imports
library/librarian.py from the working tree and never reads library/mutable.json: it loads the librarian source pinned
by the cited policy, by hash, and executes it only when the contract's owner-set allowlist names that hash.

Registered in research_notes/note082_veritas_library.md: Amendment 10 (b8f97ea), clarifications C1 (a878340),
C2 (aca131d), C3 (5e74d3c) and C4 (f94fef5), before the code each governs. Where they differ, the later governs.
Examiner 1 (653d8c6) is kept in history; examiner 2 is its repair under C4.

  python library/examiner.py CONTRACT.json [--sabotage | --rival] [--json]

Exit 0: the legacy boundary matches, at least one decision follows it, every decision after it is RECONSTRUCTED.
Exit 3: the boundary matches and nothing after it is a decision or malformed.
Exit 1: anything else. Authority is reported as DECLARED: an approval reference is present and its approver is listed;
nothing here verifies who wrote it. Accepted code runs in this process; isolating it is an open door.
"""
import hashlib
import json
import os
import re
import sys
import types

VERSION = "examiner 2"
DECISIONS = ("ADMIT", "REJECT", "CHECK", "SUPERSEDE", "RESOLVE")
EVENTS = ("QUARANTINE",) + DECISIONS
REQUIRED = {"ADMIT": ("policy", "plog", "obs"), "REJECT": ("policy", "plog", "obs"), "CHECK": ("policy", "plog", "obs"),
            "SUPERSEDE": ("policy", "plog", "obs", "by"),
            "RESOLVE": ("policy", "plog", "review", "decision", "by", "approval_ref")}
STRINGS = ("policy", "obs", "by", "decision", "approval_ref", "outcome", "reason", "old_line", "new_line")
TS = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
OK = "RECONSTRUCTED"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canonical(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def is_int(x):
    return type(x) is int  # a JSON boolean is not an integer (C4 point 2)


def is_ts(x):
    return isinstance(x, str) and bool(TS.match(x))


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
    """The first n lines, as the original bytes, each ending with its LF, hash to digest."""
    if not is_int(n) or n < 0 or n > len(lines):
        return False
    if n and not lines[n - 1][2]:
        return False
    return sha(raw[:lines[n - 1][1]] if n else b"") == digest


class Store:
    """Reads stored artifacts by id; reports MISSING, TAMPERED or MALFORMED instead of returning bad content."""

    def __init__(self, root, contract, verify=True):
        self.root, self.c, self.verify = root, contract, verify
        self._mods = {}

    def _path(self, key, name):
        return os.path.join(self.root, self.c[key], name)

    def read(self, key, ident, suffix):
        if not isinstance(ident, str) or not re.match(r"^[0-9a-f]{64}$", ident):
            return "MISSING", None
        p = self._path(key, ident + suffix)
        if not os.path.exists(p):
            return "MISSING", None
        b = open(p, "rb").read()
        if self.verify and sha(b) != ident:
            return "TAMPERED", None
        return None, b

    def _json(self, key, ident):
        err, b = self.read(key, ident, ".json")
        if err:
            return err, None
        try:
            return None, json.loads(b.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return "MALFORMED", None

    def policy(self, pid):
        err, snap = self._json("policy_dir", pid)
        if err:
            return err, None
        if not (isinstance(snap, dict) and isinstance(snap.get("librarian_sha256"), str)
                and isinstance(snap.get("mutable", {}), dict) and isinstance(snap.get("resolvers", []), list)):
            return "MALFORMED", None
        return None, snap

    def obs(self, oid):
        err, o = self._json("obs_dir", oid)
        if err:
            return err, None
        if not (isinstance(o, dict) and isinstance(o.get("key"), str) and is_int(o.get("rc"))
                and isinstance(o.get("lines"), list) and all(isinstance(x, str) for x in o["lines"])):
            return "MALFORMED", None
        return None, o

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
    """'valid', 'invalid' (provably: malformed, backdated, approver not listed, empty reference) or MISSING /
    TAMPERED / MALFORMED (the snapshot cannot be authenticated or read)."""
    try:
        r = json.loads(row_bytes.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return "invalid", None
    if not (isinstance(r, dict) and r.get("event") == "POLICY" and isinstance(r.get("id"), str)
            and is_ts(r.get("effective_from")) and is_ts(r.get("at"))):
        return "invalid", None
    err, snap = store.policy(r["id"])
    if err:
        return err, r
    ref = snap.get("approval_ref")
    if snap.get("approved_by") not in approvers or not (isinstance(ref, str) and ref.startswith(("http://", "https://"))):
        return "invalid", r
    if not is_ts(snap.get("approved_at")):
        return "invalid", r
    if r["effective_from"] < r["at"] or r["effective_from"] < snap["approved_at"]:
        return "invalid", r
    return "valid", r


def select(rows, at, store, approvers):
    """The last activation in the given rows that is not provably invalid with effective_from <= at (later row on
    ties). Returns (policy id, None), (None, MISSING/TAMPERED/MALFORMED) when that activation cannot be
    authenticated, or (None, None) when nothing applies. Never falls back to an older policy."""
    best = None
    for i, row in enumerate(rows):
        st, r = activation_status(row, store, approvers)
        if st == "invalid" or r is None:
            continue
        eff = r["effective_from"]
        if eff <= at and (best is None or (eff, i) >= (best[0], best[1])):
            best = (eff, i, st, r["id"])
    if best is None:
        return None, None
    if best[2] != "valid":
        return None, best[2]
    return best[3], None


def malformed(rec):
    if not isinstance(rec, dict) or rec.get("event") not in EVENTS or not isinstance(rec.get("id"), str):
        return True
    if not is_ts(rec.get("at")):
        return True
    if rec["event"] == "QUARANTINE":
        e = rec.get("entry")
        return not (isinstance(e, dict) and isinstance(e.get("check"), dict))
    for f in STRINGS:
        if f in rec and rec[f] is not None and not isinstance(rec[f], str):
            return True
    if "review" in rec and rec["review"] is not None and not is_int(rec["review"]):
        return True
    pl = rec.get("plog")
    if pl is not None and not (isinstance(pl, list) and len(pl) == 2 and is_int(pl[0]) and isinstance(pl[1], str)):
        return True
    return False


def names(rec):
    out = [rec.get("id")]
    if rec.get("event") == "SUPERSEDE":
        out.append(rec.get("by"))
    return [x for x in out if isinstance(x, str)]


class Replay:
    def __init__(self, obs):
        self.o = obs

    def observe(self, check):
        return {k: v for k, v in self.o.items() if k != "key"}


class Examiner:
    def __init__(self, contract_path, mode="normal"):
        self.root = os.path.dirname(os.path.abspath(contract_path))
        with open(contract_path, encoding="utf-8") as fh:
            self.c = json.load(fh)
        self.mode = mode
        self.store = Store(self.root, self.c, verify=(mode != "sabotage"))
        self.approvers = self.c.get("approvers", [])
        self.allow = set(self.c.get("code_allowlist", []))

    def _state(self, eid):
        return self.st.setdefault(eid, {"admitted": False, "held": False, "review": None, "superseded": False,
                                        "tainted": False, "rejected": False})

    def _apply(self, rec, idx):
        """Only RECONSTRUCTED decisions (and legacy ones) change the examiner's state (C4 point 3)."""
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
        c = self.c
        raw = open(os.path.join(self.root, c["ledger"]), "rb").read()
        lines = frame(raw)
        nb = c["boundary"]["lines"]
        boundary_ok = prefix_ok(raw, lines, nb, c["boundary"]["sha256"])
        lp = os.path.join(self.root, c["policy_log"])
        self.lraw = open(lp, "rb").read() if os.path.exists(lp) else b""
        self.llines = frame(self.lraw)
        self.st, self.entries = {}, {}
        rows, max_n, decisions = [], 0, 0
        for idx, (ln, _end, term) in enumerate(lines):
            try:
                rec = json.loads(ln.decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                rec = None
            if idx < nb:
                if isinstance(rec, dict) and rec.get("event") == "QUARANTINE" and isinstance(rec.get("entry"), dict):
                    self.entries[rec["id"]] = rec["entry"]
                if isinstance(rec, dict) and rec.get("event") in DECISIONS and isinstance(rec.get("id"), str):
                    self._apply(rec, idx)
                rows.append([idx, (rec or {}).get("event") if isinstance(rec, dict) else None,
                             (rec or {}).get("id") if isinstance(rec, dict) else None,
                             "UNPINNED" if boundary_ok else "TAMPERED_LEGACY"])
                continue
            if rec is None or not term or malformed(rec):
                if isinstance(rec, dict) and rec.get("event") in DECISIONS:
                    for x in names(rec):
                        self._state(x)["tainted"] = True
                ev = rec.get("event") if isinstance(rec, dict) and isinstance(rec.get("event"), str) else None
                rid = rec.get("id") if isinstance(rec, dict) and isinstance(rec.get("id"), str) else None
                rows.append([idx, ev, rid, "MALFORMED"])
                continue
            if rec["event"] == "QUARANTINE":
                self.entries.setdefault(rec["id"], rec["entry"])
                rows.append([idx, "QUARANTINE", rec["id"], "RECORD"])
                continue
            decisions += 1
            v = self.judge(rec, idx, max_n)
            if is_int((rec.get("plog") or [None])[0]):
                max_n = max(max_n, rec["plog"][0])
            if v == OK:
                self._apply(rec, idx)
            elif v != "BLOCKED":
                for x in names(rec):
                    self._state(x)["tainted"] = True
            rows.append([idx, rec["event"], rec["id"], v])
        bad = [r for r in rows[nb:] if r[3] not in (OK, "RECORD")]
        if not boundary_ok or bad:
            code = 1
        elif decisions == 0:
            code = 3
        else:
            code = 0
        return rows, code, sha(canonical(rows).encode())

    # ---- C2.1 precedence, with C4's changes, for one decision ----
    def judge(self, rec, idx, max_n):
        for f in REQUIRED[rec["event"]]:
            if rec.get(f) is None:
                return "MISSING"
        n, pdig = rec["plog"]
        if self.mode != "sabotage" and not prefix_ok(self.lraw, self.llines, n, pdig):
            return "TAMPERED"
        err, snap = self.store.policy(rec["policy"])
        if err:
            return err
        csha = snap["librarian_sha256"]
        err, code = self.store.code_bytes(csha)
        if err:
            return err
        ob = None
        if "obs" in REQUIRED[rec["event"]]:
            err, ob = self.store.obs(rec["obs"])
            if err:
                return err
        rows = [ln for ln, _e, _t in self.llines]
        if self.mode in ("sabotage", "rival"):
            sel, serr = self._current(rows)
        else:
            if n < max_n:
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
        return self.reexecute(rec, idx, snap, mod, ob)

    def _current(self, rows):
        """Sabotage and rival: the last activation in the whole log, ignoring time and the bound prefix."""
        for row in reversed(rows):
            try:
                r = json.loads(row.decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                continue
            if isinstance(r, dict) and r.get("event") == "POLICY" and isinstance(r.get("id"), str):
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
        if k == "RESOLVE":
            if not s["held"] or rec["review"] != s["review"]:
                return "INVALID_RESOLVE"
            ref = rec["approval_ref"]
            if rec["by"] not in snap.get("resolvers", []) or not ref.startswith(("http://", "https://")):
                return "INVALID_RESOLVE"
            if rec["decision"] not in ("ADMIT", "REJECT", "KEEP_REVIEW"):
                return "INVALID_RESOLVE"
            return OK
        if s["held"] or s["superseded"] or s["rejected"]:
            return "DIVERGENT"
        if k == "SUPERSEDE":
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
            if M.judge(new["check"], {k2: v for k2, v in ob.items() if k2 != "key"}, new_line) != "PASS":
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
