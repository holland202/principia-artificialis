"""note082 Amendment 10 (P16): build the examiner fixture and its controls, exactly as registered in
research_notes/note082_veritas_library.md (Amendment 10 at b8f97ea, clarification C1 at a878340, C2 at aca131d).

  python scripts/note082_a10_fixture.py [OUTDIR]     default results/note082/a10/fixture

Every decision the base fixture records is first made by librarian 1.12's own functions (admission, strict_class,
strict_equivalent) and asserted, so the fixture's decisions are honest. The controls are copies with one registered
change each. Deterministic: no clock, no randomness, no network. Writes only OUTDIR. Uses no examiner code.
Stand-ins (M4): every policy, approval, approver and resolver name, command, line and observation here is written by
Claude; "Chad Holland" as approver and resolver is a stand-in, not a real approval.
"""
import hashlib
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "library"))
import librarian as L  # noqa: E402

OUT = os.path.join(ROOT, "results", "note082", "a10", "fixture")
ALLOW = []  # C4: the base fixture's librarian source hash, set by base()
CHAD = "Chad Holland"
REF = "https://github.com/holland202/principia-artificialis/pull/240"
K = ["python", "scripts/k.py"]
U = ["python", "scripts/u.py"]
SRC = {"ref": "scripts/k.py", "url": "https://example.invalid/scripts/k.py"}
DECL_A = {"scripts/k.py P2": [{"unit": "repos", "min": 1, "at": 0}, {"unit": "files", "min": 1, "at": 0}]}
DECL_B = {"scripts/k.py P2": [{"unit": "repos", "min": 1, "at": 0}]}

G1 = "P2: CONFIRMED -- x (13 repos, 559 files)"
G1D = "P2: CONFIRMED -- x (14 repos, 602 files)"
G1E = "P2: CONFIRMED -- x (14 repos, 610 files)"
P3 = "P3: CONFIRMED -- y (5 repos)"
P3R = "P3: REFUTED -- y (5 repos)"
P4 = "P4: HELD -- z (2 repos)"
P5 = "P5: HELD -- w (3 repos)"
P5R = "P5: REFUTED -- w (3 repos)"
C0 = "P2: CONFIRMED -- x (13 repos, 559 files; minimum 10 repos)"
C1 = "P2: CONFIRMED -- x (14 repos, 559 files; minimum 100 repos)"


PINNED_LIBRARIAN = ("83b76e3", "d397ce96aa1c47e22bf845c4f224341f46d61274bc30d0838d036c269693d969")
_PINNED = []


def pinned_source():
    """The fixture pins librarian 1.12 exactly as committed at 83b76e3 (C4/C5: later librarian versions do not
    re-key the fixture). Read from git history and checked by hash."""
    if not _PINNED:
        import subprocess
        b = subprocess.run(["git", "show", "%s:library/librarian.py" % PINNED_LIBRARIAN[0]], cwd=ROOT,
                           capture_output=True, check=True).stdout
        assert hashlib.sha256(b).hexdigest() == PINNED_LIBRARIAN[1], "pinned librarian source changed"
        _PINNED.append(b)
    return _PINNED[0]


def canon(o):
    return L.canonical(o)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def entry(line, src=SRC, cmd=K, kind="finding"):
    claim = "Running %s prints “%s”." % (cmd[1], line)
    return {"kind": kind, "claim": claim, "title": line[:40], "source": dict(src),
            "check": {"type": "reproduce", "cmd": list(cmd), "expect_line": line}}


def eid(e):
    return L.entry_id(e["kind"], e["source"]["ref"], e["claim"])


class Fixture:
    def __init__(self):
        self.files = {}          # relative path -> bytes
        self.ledger = []         # dict records
        self.log = []            # dict rows
        self.code_sha = None

    def put(self, rel, b):
        self.files[rel] = b

    def policy(self, decl, approved_at, rule="strict-1.12"):
        src = pinned_source()
        self.code_sha = sha(src)
        self.put("code/%s.py" % self.code_sha, src)
        snap = {"schema": "note082-policy/1", "librarian_sha256": self.code_sha, "rule": rule, "mutable": decl,
                "resolvers": [CHAD], "approved_by": CHAD, "approval_ref": REF, "approved_at": approved_at}
        b = canon(snap).encode()
        pid = sha(b)
        self.put("policy/%s.json" % pid, b)
        return pid

    def activate(self, pid, effective_from, at):
        self.log.append({"event": "POLICY", "id": pid, "effective_from": effective_from, "at": at})

    def log_bytes(self, n=None):
        rows = self.log if n is None else self.log[:n]
        return b"".join((canon(r) + "\n").encode() for r in rows)

    def plog(self):
        return [len(self.log), sha(self.log_bytes())]

    def obs(self, cmd, lines, rc=0):
        o = {"key": "reproduce:" + json.dumps(cmd), "rc": rc, "lines": list(lines)}
        b = canon(o).encode()
        oid = sha(b)
        self.put("observations/%s.json" % oid, b)
        return oid, {"rc": rc, "lines": list(lines)}

    def write(self, out, boundary, boundary_sha=None):
        if os.path.exists(out):
            shutil.rmtree(out)
        for rel, b in sorted(self.files.items()):
            p = os.path.join(out, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(b)
        led = b"".join((canon(r) + "\n").encode() if isinstance(r, dict) else r for r in self.ledger)
        if getattr(self, "cut_ledger_lf", False):  # C4 N32
            led = led[:-1]
        open(os.path.join(out, "ledger.jsonl"), "wb").write(led)
        log = self.log_bytes()
        if getattr(self, "cut_log_lf", False):  # C4 N31
            log = log[:-1]
        open(os.path.join(out, "policy_log.jsonl"), "wb").write(log)
        legacy = b"".join((canon(r) + "\n").encode() if isinstance(r, dict) else r for r in self.ledger[:boundary])
        contract = {"ledger": "ledger.jsonl", "policy_log": "policy_log.jsonl", "policy_dir": "policy",
                    "code_dir": "code", "obs_dir": "observations", "approvers": [CHAD],
                    "code_allowlist": [ALLOW[0]] if ALLOW else [],  # C4 point 5: the base librarian only
                    "boundary": {"lines": boundary, "sha256": boundary_sha or sha(legacy)}}
        open(os.path.join(out, "contract.json"), "w").write(canon(contract))


def admit_decision(e, lines):
    ob = L.Observer(replay={"reproduce:" + json.dumps(e["check"]["cmd"]): {"rc": 0, "lines": lines}})
    return L.admission(e["check"], ob, kind=e["kind"], strict=True)[0]


def base():
    """The registered fixture: 2 legacy events, policies A and B, ten honest pinned decisions d1-d10."""
    F = Fixture()
    e0 = entry("P1: CONFIRMED -- legacy (1 repos)")
    F.ledger += [{"event": "QUARANTINE", "id": eid(e0), "at": "2026-12-14T10:00:00Z", "entry": e0},
                 {"event": "ADMIT", "id": eid(e0), "at": "2026-12-14T10:05:00Z"}]
    A = F.policy(DECL_A, "2026-12-14T12:00:00Z")
    ALLOW[:] = [F.code_sha]
    F.activate(A, "2026-12-15T00:00:00Z", "2026-12-14T12:30:00Z")
    e1, e2, e3, e4, e5 = entry(G1), entry(P3), entry(G1D), entry(P4), entry(P5)
    for i, e in enumerate((e1, e2, e3, e4, e5)):
        F.ledger.append({"event": "QUARANTINE", "id": eid(e), "at": "2026-12-15T00:%02d:00Z" % (10 + i), "entry": e})
    idx = {}

    def dec(name, rec, cmd, lines):
        oid, _ = F.obs(cmd, lines)
        rec.update(policy=F.cur, plog=F.plog(), obs=oid)
        idx[name] = len(F.ledger)
        F.ledger.append(rec)

    F.cur = A
    assert admit_decision(e1, [G1]) == "ADMIT"
    dec("d1", {"event": "ADMIT", "id": eid(e1), "at": "2026-12-15T01:00:00Z"}, K, [G1])
    assert L.strict_class("finding", K, G1, {"rc": 0, "lines": [G1]}, DECL_A) == "PASS"
    dec("d2", {"event": "CHECK", "id": eid(e1), "at": "2026-12-15T02:00:00Z", "outcome": "PASS"}, K, [G1])
    assert L.strict_class("finding", K, G1, {"rc": 0, "lines": [G1D]}, DECL_A) == "DRIFTED"
    dec("d3", {"event": "CHECK", "id": eid(e1), "at": "2026-12-15T03:00:00Z", "outcome": "DRIFT"}, K, [G1D])
    assert admit_decision(e2, [G1, P3, P3R]) == "REVIEW"
    dec("d4", {"event": "CHECK", "id": eid(e2), "at": "2026-12-15T04:00:00Z", "outcome": "REVIEW"}, K, [G1, P3, P3R])
    idx["d5"] = len(F.ledger)
    F.ledger.append({"event": "RESOLVE", "id": eid(e2), "at": "2026-12-15T05:00:00Z", "review": idx["d4"],
                     "decision": "ADMIT", "by": CHAD, "approval_ref": REF, "policy": A, "plog": F.plog()})
    assert admit_decision(e3, [G1D]) == "ADMIT"
    dec("d6", {"event": "ADMIT", "id": eid(e3), "at": "2026-12-15T06:00:00Z"}, K, [G1D])
    assert L.strict_equivalent(K, G1, G1D, DECL_A)
    dec("d7", {"event": "SUPERSEDE", "id": eid(e1), "at": "2026-12-15T07:00:00Z", "by": eid(e3),
               "old_line": G1, "new_line": G1D}, K, [G1D])
    assert admit_decision(e4, [P4, P4]) == "REVIEW"
    dec("d8", {"event": "CHECK", "id": eid(e4), "at": "2026-12-15T08:00:00Z", "outcome": "REVIEW"}, K, [P4, P4])
    B = F.policy(DECL_B, "2026-12-15T12:00:00Z")
    F.activate(B, "2026-12-16T00:00:00Z", "2026-12-15T12:30:00Z")
    F.cur = B
    assert L.strict_class("finding", K, G1D, {"rc": 0, "lines": [G1E]}, DECL_B) == "REVIEW_REQUIRED"
    assert L.strict_class("finding", K, G1D, {"rc": 0, "lines": [G1E]}, DECL_A) == "DRIFTED"  # N24's premise
    dec("d9", {"event": "CHECK", "id": eid(e3), "at": "2026-12-16T01:00:00Z", "outcome": "REVIEW"}, K, [G1E])
    assert admit_decision(e5, [P5R]) == "REJECT_CHECK_FAILED"
    dec("d10", {"event": "REJECT", "id": eid(e5), "at": "2026-12-16T02:00:00Z", "reason": "REJECT_CHECK_FAILED",
                "outcome": "FAIL", "twin": "FAIL", "note": ""}, K, [P5R])
    F.A, F.B, F.idx, F.e = A, B, idx, {"e0": e0, "e1": e1, "e2": e2, "e3": e3, "e4": e4, "e5": e5}
    return F


def clone(F):
    G = Fixture()
    G.files, G.ledger, G.log = dict(F.files), [dict(r) if isinstance(r, dict) else r for r in F.ledger], \
        [dict(r) for r in F.log]
    G.code_sha, G.cur, G.A, G.B, G.idx, G.e = F.code_sha, F.cur, F.A, F.B, dict(F.idx), F.e
    return G


def flip_byte(b):
    i = len(b) // 2
    return b[:i] + bytes([b[i] ^ 0x01]) + b[i + 1:]


def controls(F):
    """Each registered control: (name, fixture). Changes exactly as C1/C2 state them."""
    d = F.idx
    out = []

    def mk(name, fn):
        G = clone(F)
        fn(G)
        out.append((name, G))

    mk("N1", lambda G: G.put("policy/%s.json" % G.A, flip_byte(G.files["policy/%s.json" % G.A])))

    def n2a(G):
        G.log[1]["effective_from"] = "2026-12-14T00:00:00Z"
    mk("N2a", n2a)

    def n2b(G):
        G.log[1]["effective_from"] = "2026-12-14T00:00:00Z"
        for k in ("d9", "d10"):
            G.ledger[d[k]]["plog"] = [2, sha(G.log_bytes(2))]
    mk("N2b", n2b)
    mk("N3", lambda G: G.ledger[d["d3"]].update(policy=G.B))
    mk("N4", lambda G: G.files.pop("policy/%s.json" % G.A))
    mk("N5", lambda G: G.ledger[d["d5"]].update(by="Claude (Anthropic)"))
    mk("N6", lambda G: G.ledger[d["d5"]].update(approval_ref=""))

    def n7(G):
        rel = "observations/%s.json" % G.ledger[d["d2"]]["obs"]
        G.put(rel, G.files[rel].replace(b"559", b"558"))
    mk("N7", n7)

    def n8(G):
        G.cur = G.B
        oid, _ = G.obs(K, [P4])
        G.ledger.append({"event": "ADMIT", "id": eid(G.e["e4"]), "at": "2026-12-16T03:00:00Z", "policy": G.B,
                         "plog": [2, sha(G.log_bytes(2))], "obs": oid})
    mk("N8", n8)

    def n9(G):
        e7, e8 = entry(C0), entry(C1)
        for e in (e7, e8):
            G.ledger.append({"event": "QUARANTINE", "id": eid(e), "at": "2026-12-16T02:30:00Z", "entry": e})
        for e, ln, t in ((e7, C0, "03"), (e8, C1, "04")):
            oid, _ = G.obs(K, [ln])
            G.ledger.append({"event": "ADMIT", "id": eid(e), "at": "2026-12-16T%s:00:00Z" % t, "policy": G.B,
                             "plog": [2, sha(G.log_bytes(2))], "obs": oid})
        oid, _ = G.obs(K, [C1])
        G.ledger.append({"event": "SUPERSEDE", "id": eid(e7), "at": "2026-12-16T05:00:00Z", "by": eid(e8),
                         "old_line": C0, "new_line": C1, "policy": G.B, "plog": [2, sha(G.log_bytes(2))], "obs": oid})
    mk("N9", n9)
    mk("N10", lambda G: G.put("code/%s.py" % G.code_sha,
                              G.files["code/%s.py" % G.code_sha].replace(b"librarian 1.12", b"librarian 1.13", 1)))

    def n11(G):
        n8(G)
        C = G.policy(dict(DECL_B, **{"scripts/k.py P4": [{"unit": "repos", "min": 0, "at": 0}]}),
                     "2026-12-16T03:30:00Z", rule="strict-1.12-permissive")
        G.activate(C, "2026-12-16T04:00:00Z", "2026-12-16T03:45:00Z")
    mk("N11", n11)
    mk("N12", lambda G: None)  # the change is outside the fixture: the harness runs it beside edited library files
    mk("N13", lambda G: G.ledger[d["d6"]].pop("policy"))

    def n14(G):
        for k in ("d%d" % i for i in range(1, 11)):
            G.ledger[d[k]].pop("policy", None)
            G.ledger[d[k]].pop("obs", None)
    mk("N14", n14)
    mk("N15", lambda G: G.ledger[0].update(at="2026-12-14T10:00:01Z"))

    def resolve_e4(G, decision):
        G.ledger.append({"event": "RESOLVE", "id": eid(G.e["e4"]), "at": "2026-12-16T03:00:00Z", "review": d["d8"],
                         "decision": decision, "by": CHAD, "approval_ref": REF, "policy": G.B,
                         "plog": [2, sha(G.log_bytes(2))]})
    mk("N16", lambda G: resolve_e4(G, "KEEP_REVIEW"))
    mk("N17", lambda G: resolve_e4(G, "REJECT"))

    def n18(G):
        oid, _ = G.obs(K, [P3, P3])
        G.ledger.append({"event": "CHECK", "id": eid(G.e["e2"]), "at": "2026-12-16T03:00:00Z", "outcome": "REVIEW",
                         "policy": G.B, "plog": [2, sha(G.log_bytes(2))], "obs": oid})
        G.ledger.append({"event": "RESOLVE", "id": eid(G.e["e2"]), "at": "2026-12-16T04:00:00Z", "review": d["d4"],
                         "decision": "ADMIT", "by": CHAD, "approval_ref": REF, "policy": G.B,
                         "plog": [2, sha(G.log_bytes(2))]})
    mk("N18", n18)

    def n19(G, outcome="PASS", lines=(P4,)):
        oid, _ = G.obs(K, list(lines))
        G.ledger.append({"event": "CHECK", "id": eid(G.e["e4"]), "at": "2026-12-16T03:00:00Z", "outcome": outcome,
                         "policy": G.B, "plog": [2, sha(G.log_bytes(2))], "obs": oid})
    mk("N19", n19)

    def n20(G):
        e6 = entry(P3, src={"ref": "scripts/k.py@other", "url": SRC["url"]})
        oid, _ = G.obs(K, [P3])
        G.ledger.append({"event": "QUARANTINE", "id": eid(e6), "at": "2026-12-16T02:30:00Z", "entry": e6})
        G.ledger.append({"event": "ADMIT", "id": eid(e6), "at": "2026-12-16T03:00:00Z", "policy": G.B,
                         "plog": [2, sha(G.log_bytes(2))], "obs": oid})
        G.ledger.append({"event": "SUPERSEDE", "id": eid(G.e["e2"]), "at": "2026-12-16T04:00:00Z", "by": eid(e6),
                         "old_line": P3, "new_line": P3, "policy": G.B, "plog": [2, sha(G.log_bytes(2))], "obs": oid})
    mk("N20", n20)
    mk("N21", lambda G: G.ledger[d["d7"]].update(old_line=G1E))

    def n22(G):
        oid, _ = G.obs(U, [G1])
        G.ledger[d["d2"]]["obs"] = oid
    mk("N22", n22)
    mk("N23", lambda G: G.ledger.append(b"this line is not JSON\n"))

    def n24(G):
        G.ledger[d["d9"]].update(policy=G.A, plog=[1, sha(G.log_bytes(1))])
    mk("N24", n24)

    def n25(G):
        G.ledger = G.ledger[:2] + [b"this line is not JSON\n"]
    mk("N25", n25)
    mk("N26", lambda G: n19(G, "REVIEW", (P4, P4)))

    def n27(G):
        G.ledger[d["d10"]].update(policy=G.A, plog=[1, sha(G.log_bytes(1))])
    mk("N27", n27)
    # Clarification C3 (5e74d3c): controls for the three planted defects the registered set could not see.
    def n28(G):
        oid, _ = G.obs(K, [G1D])
        rec = {"event": "CHECK", "id": eid(G.e["e3"]), "at": "2026-12-15T13:00:00Z", "outcome": "PASS",
               "policy": G.A, "plog": [2, sha(G.log_bytes(2))], "obs": oid}
        G.ledger.insert(d["d9"], rec)
    mk("N28", n28)

    def n29(G):
        G.files.pop("policy/%s.json" % G.B)
        G.ledger[d["d10"]]["policy"] = G.A
    mk("N29", n29)

    def n30(G):
        G.log[1]["effective_from"] = "2026-12-15T06:00:00Z"
        for k in ("d9", "d10"):
            G.ledger[d[k]]["plog"] = [2, sha(G.log_bytes(2))]
    mk("N30", n30)

    # Clarification C4 (f94fef5): controls from ChatGPT's build audit (library/chatgpt/023).
    def n31(G):
        G.cut_log_lf = True
    mk("N31", n31)

    def n32(G):
        G.ledger = G.ledger[:2]
        G.cut_ledger_lf = True
    mk("N32", n32)
    mk("N33", lambda G: G.ledger[d["d1"]].update(plog=[True, G.ledger[d["d1"]]["plog"][1]]))
    mk("N34", lambda G: G.ledger[d["d2"]].update(outcome=42))
    mk("N35", lambda G: G.ledger[d["d9"]].update(at="not-a-date"))

    def e9_supersede_by_e2(G, t0):
        e9 = dict(entry(P3))
        e9["claim"] = e9["claim"] + " (alternate phrasing)"
        oid, _ = G.obs(K, [P3])
        G.ledger.append({"event": "QUARANTINE", "id": eid(e9), "at": t0 % 5, "entry": e9})
        G.ledger.append({"event": "ADMIT", "id": eid(e9), "at": t0 % 6, "policy": G.B,
                         "plog": [2, sha(G.log_bytes(2))], "obs": oid})
        G.ledger.append({"event": "SUPERSEDE", "id": eid(e9), "at": t0 % 7, "by": eid(G.e["e2"]),
                         "old_line": P3, "new_line": P3, "policy": G.B, "plog": [2, sha(G.log_bytes(2))], "obs": oid})

    def n36(G):
        G.ledger[d["d5"]]["by"] = "Claude (Anthropic)"
        e9_supersede_by_e2(G, "2026-12-16T0%d:00:00Z")
    mk("N36", n36)

    def n37(G):
        G.ledger[d["d5"]].pop("policy")
        oid, _ = G.obs(K, [P3])
        G.ledger.append({"event": "CHECK", "id": eid(G.e["e2"]), "at": "2026-12-16T03:00:00Z", "outcome": "PASS",
                         "policy": G.B, "plog": [2, sha(G.log_bytes(2))], "obs": oid})
    mk("N37", n37)

    def n38(G):
        oid, _ = G.obs(K, [P3, P3])
        G.ledger.append({"event": "CHECK", "id": eid(G.e["e2"]), "at": "2026-12-16T03:00:00Z", "outcome": "REVIEW",
                         "policy": G.B, "plog": [2, sha(G.log_bytes(2))], "obs": oid})
        G.ledger.append({"event": "RESOLVE", "id": eid(G.e["e2"]), "at": "2026-12-16T04:00:00Z",
                         "review": len(G.ledger) - 1, "decision": "REJECT", "by": CHAD, "approval_ref": REF,
                         "policy": G.B, "plog": [2, sha(G.log_bytes(2))]})
        e9_supersede_by_e2(G, "2026-12-16T0%d:30:00Z")
    mk("N38", n38)

    def n39(G):
        src = G.files["code/%s.py" % G.code_sha].decode("utf-8")
        planted = ("import os as _p16_os\n"
                   "if _p16_os.environ.get('P16_MARKER'):\n"
                   "    open(_p16_os.environ['P16_MARKER'], 'w').write('executed')\n")
        code = (planted + src).encode("utf-8")
        csha = sha(code)
        G.put("code/%s.py" % csha, code)
        snap = {"schema": "note082-policy/1", "librarian_sha256": csha, "rule": "strict-1.12-untrusted",
                "mutable": DECL_B, "resolvers": [CHAD], "approved_by": CHAD, "approval_ref": REF,
                "approved_at": "2026-12-15T13:00:00Z"}
        b = canon(snap).encode()
        D = sha(b)
        G.put("policy/%s.json" % D, b)
        G.log.insert(2, {"event": "POLICY", "id": D, "effective_from": "2026-12-16T01:30:00Z",
                         "at": "2026-12-15T13:30:00Z"})
        G.ledger[d["d10"]].update(policy=D, plog=[3, sha(G.log_bytes(3))])
    mk("N39", n39)

    # Clarification C5 (1878567): the third review round (library/chatgpt/025).
    def sup_e2(G, by, lines):
        oid, _ = G.obs(K, lines)
        G.ledger.append({"event": "SUPERSEDE", "id": eid(G.e["e2"]), "at": "2026-12-16T04:00:00Z", "by": by,
                         "old_line": P3, "new_line": P3, "policy": G.B, "plog": [2, sha(G.log_bytes(2))], "obs": oid})
    mk("N40", lambda G: sup_e2(G, eid(G.e["e2"]), [P3]))

    def with_e9(G, lines):
        e9 = dict(entry(P3))
        e9["claim"] = e9["claim"] + " (alternate phrasing)"
        oid, _ = G.obs(K, [P3])
        G.ledger.append({"event": "QUARANTINE", "id": eid(e9), "at": "2026-12-16T02:30:00Z", "entry": e9})
        G.ledger.append({"event": "ADMIT", "id": eid(e9), "at": "2026-12-16T03:00:00Z", "policy": G.B,
                         "plog": [2, sha(G.log_bytes(2))], "obs": oid})
        sup_e2(G, eid(e9), lines)
    mk("N41", lambda G: with_e9(G, [P3, P3]))
    mk("N42", lambda G: with_e9(G, [P3]))
    mk("N43", lambda G: G.ledger[d["d5"]].update(approval_ref="https://"))

    def rebind_b(G, change):
        snap = json.loads(G.files.pop("policy/%s.json" % G.B).decode())
        change(snap)
        b = canon(snap).encode()
        B2 = sha(b)
        G.put("policy/%s.json" % B2, b)
        G.log[1]["id"] = B2
        for k in ("d9", "d10"):
            G.ledger[d[k]].update(policy=B2, plog=[2, sha(G.log_bytes(2))])
    mk("N44", lambda G: rebind_b(G, lambda sn: (sn.pop("schema"), sn.pop("rule"))))
    mk("N45", lambda G: rebind_b(G, lambda sn: sn["mutable"].update({"scripts/k.py P2": [None]})))
    mk("N46", lambda G: G.ledger[d["d9"]].update(at="2026-12-16T01:00:00Z\n"))

    def n47(G):
        e1 = dict(G.ledger[2]["entry"])
        e1["check"] = {}
        G.ledger[2] = dict(G.ledger[2], entry=e1)
    mk("N47", n47)
    return out


def main(argv):
    out = argv[0] if argv else OUT
    F = base()
    F.write(os.path.join(out, "base"), 2)
    bsha = json.load(open(os.path.join(out, "base", "contract.json")))["boundary"]["sha256"]
    names = []
    for name, G in controls(F):  # the legacy boundary is fixed outside the ledger: every control keeps the base's
        cdir = os.path.join(out, "controls", name)
        G.write(cdir, 2, bsha)
        # A control whose pinned code is byte-identical to the base's points at the base's code directory instead of
        # carrying its own copy (size only; N10, which changes the code, keeps its own).
        codes = {k: v for k, v in G.files.items() if k.startswith("code/")}
        if codes == {k: v for k, v in F.files.items() if k.startswith("code/")}:
            shutil.rmtree(os.path.join(cdir, "code"))
            c = json.load(open(os.path.join(cdir, "contract.json")))
            c["code_dir"] = "../../base/code"
            open(os.path.join(cdir, "contract.json"), "w").write(canon(c))
        names.append(name)
    idx = {k: v for k, v in F.idx.items()}
    open(os.path.join(out, "index.json"), "w").write(canon({"decisions": idx, "controls": names,
                                                            "librarian_sha256": F.code_sha}))
    print("fixture written: base + %d controls; decisions %s" % (len(names), json.dumps(idx, sort_keys=True)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
