"""The Veritas Library examiner (note082 Amendment 10, P16; examiner 1).

Reconstructs, for every decision in a library ledger, which policy, declarations, code and observation allowed it,
from the ledger, the content-addressed policy store, the policy log and the observation store only. It never imports
library/librarian.py from the working tree and never reads library/mutable.json: it loads the librarian source pinned
by the cited policy, by hash, and passes the pinned declarations explicitly.

Registered in research_notes/note082_veritas_library.md: Amendment 10 (b8f97ea), clarification C1 (a878340) and
clarification C2 (aca131d), before this file existed. Where they differ, C2 governs, then C1.

  python library/examiner.py CONTRACT.json [--sabotage | --rival] [--json]

Exit 0: the legacy boundary matches, at least one decision follows it, every decision after it is RECONSTRUCTED.
Exit 3: the boundary matches and no record follows it that is a decision (and none is MALFORMED).
Exit 1: anything else. Authority is reported as DECLARED: an approval reference is present and its approver is listed;
nothing here verifies who wrote it.
"""
import hashlib
import json
import os
import sys
import types

DECISIONS = ("ADMIT", "REJECT", "CHECK", "SUPERSEDE", "RESOLVE")
EVENTS = ("QUARANTINE",) + DECISIONS
REQUIRED = {"ADMIT": ("policy", "plog", "obs"), "REJECT": ("policy", "plog", "obs"), "CHECK": ("policy", "plog", "obs"),
            "SUPERSEDE": ("policy", "plog", "obs", "by"),
            "RESOLVE": ("policy", "plog", "review", "decision", "by", "approval_ref")}
TYPES = {"policy": str, "obs": str, "by": str, "review": int, "decision": str, "approval_ref": str}
OK = "RECONSTRUCTED"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def canonical(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


class Store:
    """Reads stored artifacts by id; reports MISSING or TAMPERED instead of returning bad bytes."""

    def __init__(self, root, contract, verify=True):
        self.root, self.c, self.verify = root, contract, verify
        self._mods = {}

    def _path(self, key, name):
        return os.path.join(self.root, self.c[key], name)

    def read(self, key, ident, suffix):
        p = self._path(key, ident + suffix)
        if not os.path.exists(p):
            return "MISSING", None
        b = open(p, "rb").read()
        if self.verify and sha(b) != ident:
            return "TAMPERED", None
        return None, b

    def policy(self, pid):
        err, b = self.read("policy_dir", pid, ".json")
        if err:
            return err, None
        try:
            return None, json.loads(b.decode("utf-8"))
        except ValueError:
            return "TAMPERED", None

    def code(self, csha):
        if csha in self._mods:
            return None, self._mods[csha]
        err, b = self.read("code_dir", csha, ".py")
        if err:
            return err, None
        mod = types.ModuleType("pinned_librarian_" + csha[:12])
        mod.__file__ = "<pinned %s>" % csha
        exec(compile(b.decode("utf-8"), mod.__file__, "exec"), mod.__dict__)
        self._mods[csha] = mod
        return None, mod

    def obs(self, oid):
        err, b = self.read("obs_dir", oid, ".json")
        if err:
            return err, None
        try:
            return None, json.loads(b.decode("utf-8"))
        except ValueError:
            return "TAMPERED", None


def load_log(root, c):
    p = os.path.join(root, c["policy_log"])
    raw = open(p, "rb").read() if os.path.exists(p) else b""
    lines = raw.split(b"\n")
    if lines and lines[-1] == b"":
        lines = lines[:-1]
    return [ln + b"\n" for ln in lines]


def activation_status(row, store, approvers):
    """'valid', 'invalid' (provably: backdated, approver not listed, empty reference) or MISSING / TAMPERED."""
    try:
        r = json.loads(row.decode("utf-8"))
    except ValueError:
        return "invalid", None
    if r.get("event") != "POLICY" or not isinstance(r.get("id"), str):
        return "invalid", r
    err, snap = store.policy(r["id"])
    if err:
        return err, r
    ref = snap.get("approval_ref")
    if snap.get("approved_by") not in approvers or not (isinstance(ref, str) and ref.startswith(("http://", "https://"))):
        return "invalid", r
    eff = r.get("effective_from") or ""
    if eff < (r.get("at") or "") or eff < (snap.get("approved_at") or ""):
        return "invalid", r
    return "valid", r


def select(prefix, at, store, approvers):
    """C2.1 step 5: the last activation in the prefix that is not provably invalid with effective_from <= at (later
    row on ties). Returns (policy id, None) or (None, MISSING/TAMPERED) when that activation cannot be authenticated,
    or (None, None) when nothing applies. Never falls back to an older policy."""
    best = None
    for i, row in enumerate(prefix):
        st, r = activation_status(row, store, approvers)
        if st == "invalid" or r is None:
            continue
        eff = r.get("effective_from") or ""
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
    if not isinstance(rec.get("at", ""), str):
        return True
    if rec["event"] == "QUARANTINE" and not isinstance(rec.get("entry"), dict):
        return True
    for f, t in TYPES.items():
        if rec.get(f) is not None and not isinstance(rec[f], t):
            return True
    pl = rec.get("plog")
    if pl is not None and not (isinstance(pl, list) and len(pl) == 2 and isinstance(pl[0], int)
                               and isinstance(pl[1], str)):
        return True
    return False


class Replay:
    def __init__(self, obs):
        self.o = obs

    def observe(self, check):
        return {k: v for k, v in self.o.items() if k != "key"}


class Examiner:
    def __init__(self, contract_path, mode="normal"):
        self.cpath = contract_path
        self.root = os.path.dirname(os.path.abspath(contract_path))
        with open(contract_path, encoding="utf-8") as fh:
            self.c = json.load(fh)
        self.mode = mode
        self.store = Store(self.root, self.c, verify=(mode != "sabotage"))
        self.approvers = self.c.get("approvers", [])

    # ---- state the examiner keeps for itself (from the record, not the librarian's fold) ----
    def _state(self, eid):
        return self.st.setdefault(eid, {"admitted": False, "held": False, "review": None, "superseded": False,
                                        "tainted": False, "rejected": False})

    def _apply(self, rec, idx):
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
                s.update(held=False, review=None, rejected=True)

    def run(self):
        c = self.c
        raw = open(os.path.join(self.root, c["ledger"]), "rb").read()
        lines = raw.split(b"\n")
        if lines and lines[-1] == b"":
            lines = lines[:-1]
        nb = c["boundary"]["lines"]
        legacy = b"".join(ln + b"\n" for ln in lines[:nb])
        boundary_ok = len(lines) >= nb and sha(legacy) == c["boundary"]["sha256"]
        log = load_log(self.root, c)
        self.st, self.entries = {}, {}
        rows, max_n, decisions = [], 0, 0
        for idx, ln in enumerate(lines):
            try:
                rec = json.loads(ln.decode("utf-8"))
            except ValueError:
                rec = None
            if idx < nb:
                if isinstance(rec, dict) and rec.get("event") == "QUARANTINE" and isinstance(rec.get("entry"), dict):
                    self.entries[rec["id"]] = rec["entry"]
                if isinstance(rec, dict) and rec.get("event") in DECISIONS:
                    self._apply(rec, idx)
                rows.append([idx, (rec or {}).get("event"), (rec or {}).get("id"),
                             "UNPINNED" if boundary_ok else "TAMPERED_LEGACY"])
                continue
            if rec is None or malformed(rec):
                rows.append([idx, None, None, "MALFORMED"])
                continue
            if rec["event"] == "QUARANTINE":
                self.entries.setdefault(rec["id"], rec["entry"])
                rows.append([idx, "QUARANTINE", rec["id"], "RECORD"])
                continue
            decisions += 1
            v = self.judge(rec, idx, log, max_n)
            if isinstance(rec.get("plog"), list):
                max_n = max(max_n, rec["plog"][0])
            if v == "INVALID_RESOLVE":
                self._state(rec["id"])["tainted"] = True
            self._apply(rec, idx)
            rows.append([idx, rec["event"], rec["id"], v])
        post = rows[nb:]
        bad = [r for r in post if r[3] not in (OK, "RECORD")]
        if not boundary_ok or bad:
            code = 1
        elif decisions == 0:
            code = 3
        else:
            code = 0
        digest = sha(canonical(rows).encode())
        return rows, code, digest

    # ---- C2.1 precedence for one decision ----
    def judge(self, rec, idx, log, max_n):
        for f in REQUIRED[rec["event"]]:
            if rec.get(f) is None:
                return "MISSING"
        n, pdig = rec["plog"]
        if self.mode != "sabotage":
            if n > len(log) or n < 0 or sha(b"".join(log[:n])) != pdig:
                return "TAMPERED"
        err, snap = self.store.policy(rec["policy"])
        if err:
            return err
        err, mod = self.store.code(snap.get("librarian_sha256", ""))
        if err:
            return err
        ob = None
        if "obs" in REQUIRED[rec["event"]]:
            err, ob = self.store.obs(rec["obs"])
            if err:
                return err
        if self.mode == "sabotage" or self.mode == "rival":
            sel, serr = self._current(log)
        else:
            if n < max_n:
                return "RETROACTIVE"
            sel, serr = select(log[:n], rec.get("at", ""), self.store, self.approvers)
        if serr:
            return serr
        if self.mode == "rival":
            err, snap = self.store.policy(sel) if sel else ("MISSING", None)
            if err:
                return err
        elif sel != rec["policy"] and self.mode != "sabotage":
            return "RETROACTIVE"
        if self.mode == "sabotage" and sel:
            _, s2 = self.store.policy(sel)
            snap = s2 or snap
        return self.reexecute(rec, idx, snap, mod, ob)

    def _current(self, log):
        """Sabotage and rival: the last activation in the whole log, ignoring time and the bound prefix."""
        for row in reversed(log):
            try:
                r = json.loads(row.decode("utf-8"))
            except ValueError:
                continue
            if r.get("event") == "POLICY" and isinstance(r.get("id"), str):
                return r["id"], None
        return None, "MISSING"

    def reexecute(self, rec, idx, snap, M, ob):
        k, eid = rec["event"], rec["id"]
        decl = snap.get("mutable", {})
        e = self.entries.get(eid)
        s = self._state(eid)
        if e is None:
            return "DIVERGENT"
        if s["tainted"] and k != "RESOLVE":
            return "BLOCKED"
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
            if new is None or not s["admitted"] or not ns["admitted"] or ns["held"] or ns["superseded"]:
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
        print("EXAMINER mode %s; counts %s; authority DECLARED" % (mode, json.dumps(counts, sort_keys=True)))
        print("EXIT %d" % code)
        print("DIGEST %s" % digest)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
