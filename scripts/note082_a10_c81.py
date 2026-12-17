"""note082 Amendment 10 (P16), clarification C8.1: the correction ChatGPT asked for in library/chatgpt/031, written
alongside C8 without changing it.

  python scripts/note082_a10_c81.py          write results/note082/a10/c8/c8_1.json
  python scripts/note082_a10_c81.py --check  rebuild and compare; rebuild every pinned control from the base and its
                                             edit alone; exit 1 on any difference

It imports the C8 generator (scripts/note082_a10_c8_manifest.py, unchanged) for its base fixture, edit format, tree
rule and envelope rule, and reads the C8 manifest; it imports neither library/examiner.py nor library/librarian.py.
Registration only: nothing here builds an examiner or runs one.
"""
import copy
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import note082_a10_c8_manifest as G  # noqa: E402

MANIFEST = os.path.join(ROOT, "results", "note082", "a10", "c8", "manifest.json")
OUT = os.path.join(ROOT, "results", "note082", "a10", "c8", "c8_1.json")
P3 = "P3: CONFIRMED -- y (5 repos)"
NO_SNAPSHOT = G.sha(b"note082 C8.1: an activation id with no snapshot")


def rows_for(fx, spec):
    """spec: {row: verdict}; event and id are read from the case's own line (R5 envelope)."""
    out = {}
    for i, v in spec.items():
        try:
            rec = json.loads(fx.ledger[i])
        except ValueError:
            rec = None
        out[i] = G.envelope(rec, v)
    return out


def b_of(rows, total=None):
    return G.b_of(rows, total)


def store_obs(fx, lines):
    o = {"key": G.REP_KEY, "rc": 0, "lines": lines}
    b = G.canon(o).encode()
    fx.f["observations/%s.json" % G.sha(b)] = b
    return G.sha(b)


def rec_edit(fx, i, fn):
    r = fx.rec(i)
    fn(r)
    fx.set_rec(i, r)


def snap_edit(fx, change, bind_d10=True):
    s = copy.deepcopy(G.SNAP[G.B_ID])
    change(s)
    nb = fx.put_snapshot(G.B_ID, G.canon(s).encode())
    row = json.loads(fx.log[1])
    row["id"] = nb
    fx.log[1] = G.canon(row).encode()
    for d in ("d9", "d10") if bind_d10 else ("d9",):
        rec_edit(fx, G.D[d], lambda r: r.update(policy=nb))
    fx.rebind([G.D["d9"], G.D["d10"]])
    return nb


def pin_d10_to_a(fx):
    rec_edit(fx, G.D["d10"], lambda r: r.update(policy=G.A_ID, plog=[2, fx.digest(2)]))


def check_e2(fx, policy, n):
    oid = store_obs(fx, [P3])
    fx.ledger.append(G.canon({"at": "2026-12-16T06:00:00Z", "event": "CHECK", "id": G.E["e2"], "obs": oid,
                              "outcome": "PASS", "plog": [n, fx.digest(n)], "policy": policy}).encode())


def log_row(fx, pid, eff, at):
    fx.log.append(G.canon({"at": at, "effective_from": eff, "event": "POLICY", "id": pid}).encode())


def contract_edit(fx, change):
    c = json.loads(fx.f["contract.json"])
    change(c)
    fx.f["contract.json"] = G.canon(c).encode()


CONTROLS = []


def control(cid, change, build, spec, total=None, note="", alternatives=None, scored=True):
    fx = G.Fx()
    build(fx)
    rows = rows_for(fx, spec)
    entry = {"id": cid, "change": change, "B": b_of(rows, total), "fixture": fx.finish(), "scored": scored}
    if note:
        entry["note"] = note
    if alternatives:
        entry["alternatives"] = alternatives
    CONTROLS.append(entry)


def build_controls():
    CONTROLS.clear()
    d = G.D
    control("S1", "d5 review = 14 (another entry's open review)",
            lambda fx: rec_edit(fx, d["d5"], lambda r: r.update(review=14)), {11: "INVALID_RESOLVE"})
    control("S2", "d2 outcome = DRIFT", lambda fx: rec_edit(fx, d["d2"], lambda r: r.update(outcome="DRIFT")),
            {8: "DIVERGENT", 9: "BLOCKED", 13: "BLOCKED"})
    control("S3", "d10 obs = 64 zeros (well-shaped, absent)",
            lambda fx: rec_edit(fx, d["d10"], lambda r: r.update(obs="0" * 64)), {16: "MISSING"})

    def s4(at, pid=NO_SNAPSHOT, cite=None):
        def b(fx):
            log_row(fx, pid, "2026-12-16T03:00:00Z", at)
            check_e2(fx, cite or G.B_ID, 3)
        return b
    control("S4", "N53: log row 3 {at 05:00, effective_from 03:00, id with no snapshot} (backdated against its own "
            "row: skipped); row 17 CHECK PASS of e2 at 06:00 citing B over the 3-row prefix, clean P3 observation",
            s4("2026-12-16T05:00:00Z"), {17: "RECONSTRUCTED"}, 18)
    control("S5", "as S4 with the row's at 02:30 (possibly valid, snapshot absent: no fallback)",
            s4("2026-12-16T02:30:00Z"), {17: "MISSING"}, 18)

    def s6(fx):
        c = copy.deepcopy(G.SNAP[G.B_ID])
        c["approved_at"] = "2026-12-16T02:00:00Z"
        b = G.canon(c).encode()
        cid = G.sha(b)
        fx.f["policy/%s.json" % cid] = b
        s4("2026-12-16T02:30:00Z", cid, cid)(fx)
    control("S6", "as S5 with the snapshot present: policy C = B with approved_at 02:00; row 17 cites C",
            s6, {17: "RECONSTRUCTED"}, 18)

    def ctx(change):
        def b(fx):
            snap_edit(fx, change, bind_d10=False)
            pin_d10_to_a(fx)
        return b
    control("S7", "B.approval_ref = https:// (rehashed; log row and d9 re-bound); d10 re-pinned to A over the 2-row "
            "prefix", ctx(lambda s: s.update(approval_ref="https://")), {15: "MALFORMED"})
    control("S8", "as S7 with approval_ref HTTPS://example.invalid (valid): B selected for d10",
            ctx(lambda s: s.update(approval_ref="HTTPS://example.invalid")), {16: "RETROACTIVE"})
    control("S9", "B unchanged; d10 re-pinned to A over the 2-row prefix", pin_d10_to_a, {16: "RETROACTIVE"})

    def s10(fx):
        fx.f.pop("policy/%s.json" % G.B_ID)
        pin_d10_to_a(fx)
    control("S10", "B's snapshot deleted; d10 re-pinned to A (= N29)", s10, {15: "MISSING", 16: "MISSING"})

    def s11(fx):
        p = "policy/%s.json" % G.B_ID
        b = fx.f[p]
        fx.f[p] = b[:-2] + bytes([b[-2] ^ 1]) + b[-1:]
        pin_d10_to_a(fx)
    control("S11", "one byte of B changed, not re-bound; d10 re-pinned to A", s11, {15: "TAMPERED", 16: "TAMPERED"})
    control("S12", "B.approved_by = Claude (Anthropic), rehashed and re-bound",
            lambda fx: snap_edit(fx, lambda s: s.update(approved_by="Claude (Anthropic)")),
            {15: "RETROACTIVE", 16: "RETROACTIVE"})
    control("S13", "d6 id = 42 (no readable id)", lambda fx: rec_edit(fx, d["d6"], lambda r: r.update(id=42)),
            {12: "MALFORMED", 13: "DIVERGENT", 15: "BLOCKED"})

    def sup(by):
        def f(r):
            r["by"] = by
            r.pop("old_line", None)
            r.pop("new_line", None)
        return lambda fx: rec_edit(fx, d["d7"], f)
    control("S14", "d7 by = its own id (e1), old_line and new_line removed", sup(G.E["e1"]), {13: "DIVERGENT"})
    control("S15", "d7 by = e2, payload lines removed", sup(G.E["e2"]), {13: "DIVERGENT"})
    control("S16", "d7 by = 000000000000 (never quarantined), payload lines removed", sup("000000000000"),
            {13: "DIVERGENT"})
    control("S17", "d6 plog = [-1, its n=1 digest]",
            lambda fx: rec_edit(fx, d["d6"], lambda r: r.update(plog=[-1, fx.digest(1)])),
            {12: "TAMPERED", 13: "BLOCKED", 15: "BLOCKED"})
    control("S18", "d5 review = -1", lambda fx: rec_edit(fx, d["d5"], lambda r: r.update(review=-1)),
            {11: "INVALID_RESOLVE"})
    control("S19", "d5 approval_ref = https://[::1 (urlsplit raises)",
            lambda fx: rec_edit(fx, d["d5"], lambda r: r.update(approval_ref="https://[::1")), {11: "INVALID_RESOLVE"})
    control("S20", "d5 approval_ref = https://example.invalid:99999",
            lambda fx: rec_edit(fx, d["d5"], lambda r: r.update(approval_ref="https://example.invalid:99999")), {})
    control("S21", "d10 obs = its real id in uppercase",
            lambda fx: rec_edit(fx, d["d10"], lambda r: r.update(obs=r["obs"].upper())), {16: "MISSING"})
    control("S22", "d2 at in fullwidth digits (every digit)",
            lambda fx: rec_edit(fx, d["d2"], lambda r: r.update(at=G.fullwidth(r["at"]))),
            {8: "MALFORMED", 9: "BLOCKED", 13: "BLOCKED"})
    control("S23", "B.approved_at = 2026-12-16T00:00:00Z (equal to effective_from)",
            lambda fx: snap_edit(fx, lambda s: s.update(approved_at="2026-12-16T00:00:00Z")), {})
    control("S24", "B.approved_at = 2026-12-16T00:00:01Z",
            lambda fx: snap_edit(fx, lambda s: s.update(approved_at="2026-12-16T00:00:01Z")),
            {15: "RETROACTIVE", 16: "RETROACTIVE"})

    def logat(at):
        def b(fx):
            row = json.loads(fx.log[1])
            row["at"] = at
            fx.log[1] = G.canon(row).encode()
            fx.rebind([d["d9"], d["d10"]])
        return b
    control("S25", "log row 1 at = 2026-12-16T00:00:00Z (equal to effective_from), d9 and d10 re-bound",
            logat("2026-12-16T00:00:00Z"), {})
    control("S26", "log row 1 at = 2026-12-16T00:00:01Z, d9 and d10 re-bound", logat("2026-12-16T00:00:01Z"),
            {15: "RETROACTIVE", 16: "RETROACTIVE"})

    def s27(fx):
        oid = store_obs(fx, [P3])
        fx.ledger.append(G.canon({"at": "2026-12-16T03:00:00Z", "event": "CHECK", "id": "000000000000", "obs": oid,
                                  "outcome": "PASS", "plog": [2, fx.digest(2)], "policy": G.B_ID}).encode())
    control("S27", "row 17: CHECK PASS of 000000000000 (never quarantined) at 03:00 under B, clean P3 observation",
            s27, {17: "DIVERGENT"}, 18)
    s28 = {i: "UNTRUSTED_CODE" for i in range(7, 17) if i != 11}
    control("S28", "contract code_allowlist = []", lambda fx: contract_edit(fx, lambda c: c.update(code_allowlist=[])),
            {**s28, 11: "UNTRUSTED_CODE"},
            note="row 11 (d5, a RESOLVE) is not scored until G13 is answered; both alternatives are frozen",
            alternatives={"G13: a RESOLVE can be UNTRUSTED_CODE": {"11": "UNTRUSTED_CODE"},
                          "G13: a RESOLVE executes no code and is exempt": {"11": "BLOCKED"}})
    control("S29", "contract approvers = []", lambda fx: contract_edit(fx, lambda c: c.update(approvers=[])),
            {i: "RETROACTIVE" for i in range(7, 17)})
    control("S30", "d5 approval_ref = https://example.invalid followed by an LF (escaped in JSON)",
            lambda fx: rec_edit(fx, d["d5"], lambda r: r.update(approval_ref="https://example.invalid\n")), {},
            scored=False, note="baseline reading (urlsplit strips the LF); not scored until G7 is answered",
            alternatives={"G7 baseline (accept what urlsplit normalises)": {}, "G7 refuse whitespace or control "
                          "characters before parsing": {"11": "INVALID_RESOLVE"}})

    def s31(fx):
        fx.log[0] = b"not json"
        fx.rebind(list(range(7, 17)))
    control("S31", "log row 0 (A) not JSON; every plog re-bound", s31,
            {**{i: "RETROACTIVE" for i in range(7, 15)}, 15: "BLOCKED"})
    control("S32", "d1 id = 42 (no readable id): e1 never admitted",
            lambda fx: rec_edit(fx, d["d1"], lambda r: r.update(id=42)),
            {7: "MALFORMED", 8: "DIVERGENT", 9: "BLOCKED", 13: "BLOCKED"})
    # C8.1 additions (library/chatgpt/031)
    control("S33", "d2 at with only the year in fullwidth digits (\\d matches and strptime parses it; the ASCII rule "
            "refuses): kills M29 on Python 3.12, where the all-fullwidth S22 cannot",
            lambda fx: rec_edit(fx, d["d2"], lambda r: r.update(at=G.fullwidth(r["at"][:4]) + r["at"][4:])),
            {8: "MALFORMED", 9: "BLOCKED", 13: "BLOCKED"})
    control("S33c", "clean ASCII counterpart of S33: d2 at rewritten with the same ASCII value (= the base)",
            lambda fx: rec_edit(fx, d["d2"], lambda r: r.update(at=r["at"])), {})

    def s34(extra):
        def b(fx):
            c = G.cand("api_field")
            if extra:
                c["zz_extra"] = "x"
            fx.ledger.append(G.canon(G.q_record(c)).encode())
        return b
    control("S34", "row 17: QUARANTINE of the clean api_field candidate with a top-level extra key zz_extra (the writer "
            "permits it): kills M35's root-only over-refusal", s34(True), {17: "RECORD"}, 18)
    control("S34c", "clean counterpart of S34: the same candidate without the extra key (same fixture as C8-0899)",
            s34(False), {17: "RECORD"}, 18)
    control("S35", "d6 plog = [0, sha256 of the empty prefix] (R7: a count below 1 is TAMPERED, not a hash mismatch)",
            lambda fx: rec_edit(fx, d["d6"], lambda r: r.update(plog=[0, G.sha(b"")])),
            {12: "TAMPERED", 13: "BLOCKED", 15: "BLOCKED"})


def build():
    m = json.load(open(MANIFEST, encoding="utf-8"))
    build_controls()
    q = [c for c in m["cases"] if c["class"] == "Q"]
    envelope = [c["case"] for c in q if c["field"].split(".")[0] in ("at", "event", "id")]
    candidate = [c["case"] for c in q if c["case"] not in set(envelope)]
    q1 = [c["case"] for c in m["cases"] if c["class"] == "Q1"]
    by = {c["case"]: c for c in m["cases"]}
    clean_q = by["C8-0899"]["fixture"]["tree"]
    s34c = [c for c in CONTROLS if c["id"] == "S34c"][0]["fixture"]["tree"]
    return {
        "about": "note082 Amendment 10 (P16), clarification C8.1: correction to C8 after library/chatgpt/031. C8 and its "
                 "manifest are unchanged. Registration only: nothing here was built or run. Written by Claude "
                 "(Anthropic, Claude Opus 5.5) at Chad Holland's direction; human validation: not performed.",
        "c8_manifest_sha256": G.sha(open(MANIFEST, "rb").read()),
        "base": {"path": "results/note082/a10/fixture/base", "tree": G.BASE_TREE},
        "rows_rule": "B.rows lists every row whose [event, id, verdict] differs from the base, as in C8; a control's "
                     "rows are written in full",
        "edit_rule": "as C8 (scripts/note082_a10_c8_manifest.py apply_edit)",
        "p11_scope": {
            "candidate_shape_cases": len(candidate), "candidate_shape": candidate,
            "q1_cases_reported_separately": len(q1), "q1": q1,
            "envelope_cases_p10_only": len(envelope), "envelope": envelope,
            "rule": "P16-P11 is scored on the candidate-shape Q cases only (the writer judges the candidate; the "
                    "examiner also judges the record envelope). Q1 is reported as its own count. The envelope cases "
                    "stay in P16-P10. Denominators are reported separately.",
        },
        "s34c_equals_c8_0899": s34c == clean_q,
        "scoring_exclusions": {
            "C8-2045": {"why": "-0 is valid JSON but not the canonical serialisation (G2 open)",
                        "alternatives": {"G2 accept valid non-canonical JSON": {"exit": 0, "rows": {}},
                                         "G2 enforce canonical bytes": {"exit": 1, "rows": {"16": ["REJECT",
                                                                       "cab356848b08", "MALFORMED"]}}}},
            "C8-2046": {"why": "1.0e308 is finite but not canonical (G2 open)",
                        "alternatives": {"G2 accept valid non-canonical JSON": {"exit": 0, "rows": {}},
                                         "G2 enforce canonical bytes": {"exit": 1, "rows": {"16": ["REJECT",
                                                                       "cab356848b08", "MALFORMED"]}}}},
            "C8-0510": {"why": "leading space stripped by urlsplit (G7 open)",
                        "alternatives": {"G7 baseline": {"exit": 0, "rows": {}},
                                         "G7 refuse whitespace or control characters": {"exit": 1, "rows": {"11": [
                                             "RESOLVE", G.E["e2"], "INVALID_RESOLVE"]}}}},
            "C8-0511": {"why": "LF inside the reference stripped by urlsplit (G7 open)",
                        "alternatives": {"G7 baseline": {"exit": 0, "rows": {}},
                                         "G7 refuse whitespace or control characters": {"exit": 1, "rows": {"11": [
                                             "RESOLVE", G.E["e2"], "INVALID_RESOLVE"]}}}},
            "S28 row 11": "G13: both alternatives frozen in the control; the row is not scored until answered",
            "S30": "G7: both alternatives frozen in the control; not scored until answered",
            "G11, G12": "not generated in C8 (unregistered precedence); still excluded",
            "G1": "no case in C8 depends on it; it stays owner-gated",
        },
        "planted_defect_amendments": {
            "M29": "caught by S33 (one fullwidth component). S22 (every digit fullwidth) is refused by strptime under "
                   "both the ASCII rule and \\d on Python 3.12, so it cannot discriminate M29 alone",
            "M34": "narrowed: skipping the observation rc TYPE check, caught by the O rc shape cases. A well-typed but "
                   "wrong rc is a semantic change (G9) and is not covered by M34",
            "M35": "caught by S34 (a top-level extra key on a clean candidate), as well as C8-1027 and C8-1044 "
                   "(extra keys in source and check); S34c is the clean counterpart",
        },
        "semantic_controls": CONTROLS,
    }


def main(argv):
    m = build()
    bad = [c["id"] for c in m["semantic_controls"]
           if G.tree(G.apply_edit(c["fixture"]["edit"])) != c["fixture"]["tree"]]
    print("edit replay: %d of %d pinned controls rebuild their fixture tree from the base and the edit alone"
          % (len(m["semantic_controls"]) - len(bad), len(m["semantic_controls"])))
    if bad:
        print("EDIT REPLAY FAILED: %s" % bad)
        return 1
    text = json.dumps(m, sort_keys=True, indent=1, ensure_ascii=True) + "\n"
    if "--check" in argv:
        same = os.path.exists(OUT) and open(OUT, encoding="utf-8").read() == text
        print("c8_1 %s" % ("unchanged" if same else "DIFFERS"))
        return 0 if same else 1
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    p = m["p11_scope"]
    print("P16-P11 scope: %d candidate-shape Q cases; Q1 %d reported separately; %d envelope cases kept for P16-P10"
          % (p["candidate_shape_cases"], p["q1_cases_reported_separately"], p["envelope_cases_p10_only"]))
    print("S34c is the same fixture as C8-0899: %s" % m["s34c_equals_c8_0899"])
    print("pinned controls: %s" % ", ".join(c["id"] for c in m["semantic_controls"]))
    print("not scored until owner or registration answers: %s" % ", ".join(
        sorted(k for k in m["scoring_exclusions"])))
    print("c8_1 sha256 %s" % G.sha(text.encode()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
