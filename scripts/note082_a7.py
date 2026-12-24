"""note082 Amendment 7 (P13): librarian 1.9 records drift and supersedes a drifted finding instead of
duplicating it. Registered in research_notes/note082_veritas_library.md (commit 3f5c253) before this file.

  python scripts/note082_a7.py --record     run the estate crawl live once; write results/note082/a7/observations.json
  python scripts/note082_a7.py              replay: constructed cases + the real case + old replays (P13-P1..P9)
  python scripts/note082_a7.py --selftest   constructed cases only (P13-P1..P3; deterministic, for CI)
  --sabotage                                 librarian 1.8 behaviour (no DRIFT, no SUPERSEDE): must exit 1

Writes nothing under library/.

Deviation (2026-12-14, registered in Amendment 8 before it was made): every call passes guard=False so this
harness keeps replaying librarian 1.9 under librarian 1.10. Its self-test digests must not change. Without the recorded observations the real case prints BLOCKED and exits 2.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "library"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import librarian as L  # noqa: E402
import note082_a6 as A6  # noqa: E402

RES = os.path.join(ROOT, "results", "note082", "a7")
OBS = os.path.join(RES, "observations.json")
AT = "2026-12-15T00:00:00Z"
CLOCK = L.parse_iso(AT)
N058 = (json.dumps(["python", "scripts/note058_reference.py"]), "P2")
BASE_LINES = 1491
RECORDED = "c377dbe9f2c5bab3c7beddbf27225aa25d37e20fdd21081aa5987d0c94c67a86"  # results/note082/a7/run_after_refold.txt


def entry(kind, cmd, line):
    claim = "Running %s prints “%s”." % (cmd[1], line)
    return {"kind": kind, "claim": claim, "title": line[:40], "source": {"url": "https://example.invalid/" + cmd[1],
            "ref": cmd[1]}, "check": {"type": "reproduce", "cmd": cmd, "expect_line": line}}


def q(e, at):
    return {"event": "QUARANTINE", "id": L.entry_id(e["kind"], e["source"]["ref"], e["claim"]), "at": at, "entry": e}


def key(cmd):
    return "reproduce:" + json.dumps(cmd)


def p1(drift):
    """DRIFT folds to DRIFTED (last_pass_at kept); a later PASS is FRESH; a FAIL is FAILED."""
    X = ["python", "x.py"]
    e = entry("finding", X, "P1: HELD (5 of 7)")
    base = [q(e, "2026-12-14T00:00:00Z"), {"event": "ADMIT", "id": q(e, "")["id"], "at": "2026-12-14T00:00:01Z"}]
    out = {}
    for name, lines in (("drift", ["P1: HELD (6 of 7)"]), ("fail", ["P1: REFUTED (5 of 7)"])):
        ob = L.Observer(replay={key(X): {"rc": 0, "lines": lines}})
        ev = base + L.recheck_admitted(base, ob, "2026-12-14T12:00:00Z", drift=drift, guard=False)
        out[name] = (L.fold(ev, CLOCK)["entries"][0], ev)
    d, ev = out["drift"]
    ob = L.Observer(replay={key(X): {"rc": 0, "lines": ["P1: HELD (5 of 7)"]}})
    back = L.fold(ev + L.recheck_admitted(ev, ob, "2026-12-14T18:00:00Z", drift=drift, guard=False), CLOCK)["entries"][0]
    f = out["fail"][0]
    print("  P13-P1 drift -> %s (last_pass_at %s); then exact again -> %s; changed verdict -> %s"
          % (d["state"], d.get("last_pass_at"), back["state"], f["state"]))
    return d["state"] == "DRIFTED" and d.get("last_pass_at") == "2026-12-14T00:00:01Z" \
        and back["state"] == "FRESH" and f["state"] == "FAILED"


def p2(supersede):
    """Same (cmd, prediction id) supersedes; a different id, a different script, or a fact does not."""
    X, Y = ["python", "x.py"], ["python", "y.py"]
    a = entry("finding", X, "P2: HELD (10 files)")
    b = entry("finding", X, "P2: HELD (11 files)")
    c = entry("finding", X, "P3: HELD (1)")
    d = entry("finding", Y, "P2: HELD (11 files)")
    f = entry("fact", X, "VERDICT 2 of 2 as registered")
    ida = q(a, "")["id"]
    ev = [q(a, "2026-12-14T00:00:00Z"), {"event": "ADMIT", "id": ida, "at": "2026-12-14T00:00:01Z"}]
    ev += [q(x, "2026-12-14T01:00:00Z") for x in (b, c, d, f)]
    ob = L.Observer(replay={key(X): {"rc": 0, "lines": [b["check"]["expect_line"], c["check"]["expect_line"],
                                                         f["check"]["expect_line"]]},
                            key(Y): {"rc": 0, "lines": [d["check"]["expect_line"]]}})
    new = L.admit_pending(ev, ob, "2026-12-14T02:00:00Z", supersede=supersede, guard=False)
    sup = [(n["id"], n["by"]) for n in new if n["event"] == "SUPERSEDE"]
    admitted = sum(n["event"] == "ADMIT" for n in new)
    print("  P13-P2 admitted %d of 4 pending; SUPERSEDE events %s" % (admitted, sup))
    return admitted == 4 and sup == [(ida, q(b, "")["id"])]


def p3():
    cases = A6.CASES + [A6.X1]
    diff = [c for c, k, e, o, w in cases if L.drift_class(k, e, o) != A6.drift_class(k, e, o)]
    print("  P13-P3 librarian drift_class vs A6 on %d cases: %d differ %s" % (len(cases), len(diff), diff))
    return not diff


def crawl_as_registered(ob):
    """Deviation (2026-12-23, note 088): the crawl reads the note index as it stood when this run was recorded (cba081f).
    It used to read today's, so every new note moved the DIGEST below, and nothing compared it."""
    with tempfile.TemporaryDirectory(prefix="a7_") as d:
        shutil.copy(os.path.join(RES, "note_index_as_registered.txt"), os.path.join(d, "NOTES_INDEX.md"))
        os.symlink(os.path.join(ROOT, "scripts"), os.path.join(d, "scripts"))
        today, L.REPO = L.REPO, d
        try:
            return L.crawl_estate(ob)
        finally:
            L.REPO = today


def pipeline(events, ob, mode):
    """The weekly workflow's estate steps on an in-memory ledger. mode: 1.9, 1.8 or rival."""
    ev = list(events)
    qs = L.first_seen(L.quarantine_events(L.crawl_estate(ob) if ob.replay is None else crawl_as_registered(ob), AT), ev)
    if mode == "rival":  # skip admitting a finding whose key already has an admitted, live entry
        live = {L.finding_key(e) for e in L.fold(ev, CLOCK)["entries"]
                if L.finding_key(e) and e.get("admitted_at") and not e.get("superseded_by")}
        qs = [x for x in qs if L.finding_key(x["entry"]) not in live]
    ev += qs
    ev += L.admit_pending(ev, ob, AT, supersede=(mode == "1.9"), guard=False)
    ev += L.recheck_admitted(ev, ob, AT, drift=(mode != "1.8"), guard=False)
    return ev, L.fold(ev, CLOCK)


def main(argv):
    sabotage = "--sabotage" in argv
    mode = "1.8" if sabotage else "1.9"
    print("note082 A7 | %s | rules %s%s" % (L.VERSION, mode, " (SABOTAGE)" if sabotage else ""))
    # Deviation (2026-12-23): the ledger as registered is its first BASE_LINES events (append-only; A5-P2
    # compares those lines with the registered commits). Later growth is not part of this replay.
    events = L.read_ledger()[:BASE_LINES]
    if "--record" in argv:
        rec = {}
        pipeline(events, L.Observer(record=rec), "1.9")  # one live observer: each check runs once
        os.makedirs(RES, exist_ok=True)
        with open(OBS, "w", encoding="utf-8") as fh:
            json.dump(rec, fh, sort_keys=True, ensure_ascii=False)
        print("recorded %d observations to %s" % (len(rec), os.path.relpath(OBS, ROOT)))
        return 0

    res = {"P13-P1": p1(mode == "1.9"), "P13-P2": p2(mode == "1.9"), "P13-P3": p3()}
    record = {"constructed": [res["P13-P1"], res["P13-P2"], res["P13-P3"]]}
    if "--selftest" not in argv:
        if not os.path.exists(OBS):
            print("BLOCKED: no recorded observations (run --record first)")
            return 2
        with open(OBS, encoding="utf-8") as fh:
            replay = json.load(fh)
        runs = {m: pipeline(events, L.Observer(replay=replay), m) for m in ("1.9", "1.8", "rival")}
        ev, cat = runs[mode]
        new = ev[len(events):]
        ents = {e["id"]: e for e in cat["entries"]}
        n058 = [e for e in cat["entries"] if L.finding_key(e) == N058 and e.get("admitted_at")]
        live = [e for e in n058 if not e.get("superseded_by")]
        old = {"27be1da4cb66", "00e0b940056a", "1cb18ee7feb6"}
        fail_old = [n for n in new if n["event"] == "CHECK" and n["id"] in old and n["outcome"] == "FAIL"]
        print("  real run (%s): appended %d events: %s" % (mode, len(new), json.dumps(
            {k: sum(n["event"] == k for n in new) for k in ("QUARANTINE", "ADMIT", "REJECT", "CHECK", "SUPERSEDE")})))
        print("  outcomes appended: %s" % json.dumps({o: sum(n.get("outcome") == o for n in new if n["event"] == "CHECK")
                                                     for o in ("PASS", "DRIFT", "FAIL", "UNREACHABLE")}))
        for e in sorted(n058, key=lambda e: e["admitted_at"]):
            print("  note058 P2 %s %-10s %s" % (e["id"], e["state"], e["check"]["expect_line"][-22:]))
        res["P13-P4"] = len(live) == 1 and live[0]["state"] == "FRESH" and \
            all(ents[i]["state"] == "SUPERSEDED" for i in old) and not fail_old
        sup = [n for n in new if n["event"] == "SUPERSEDE"]
        res["P13-P5"] = len(sup) == 3 and all(L.finding_key(ents[n["id"]]) == N058 for n in sup)
        s19 = {e["id"]: e["state"] for e in runs["1.9"][1]["entries"]}
        s18 = {e["id"]: e["state"] for e in runs["1.8"][1]["entries"]}
        diff = sorted(i for i in s19 if L.finding_key(ents.get(i, {})) != N058 and s19[i] != s18.get(i))
        print("  P13-P6 ids (not note058 P2) whose state differs 1.9 vs 1.8: %d %s" % (len(diff), diff[:5]))
        res["P13-P6"] = not diff
        res["P13-P7"] = ev[:BASE_LINES] == events[:BASE_LINES] and len(events) == BASE_LINES
        rc = runs["rival"][1]
        rlive = [e for e in rc["entries"] if L.finding_key(e) == N058 and e.get("admitted_at")
                 and not e.get("superseded_by")]
        print("  P13-P9 rival: note058 P2 live entries %d, FRESH %d (%s)"
              % (len(rlive), sum(e["state"] == "FRESH" for e in rlive), ", ".join(e["state"] for e in rlive)))
        res["P13-P9"] = len(rlive) == 3 and not any(e["state"] == "FRESH" for e in rlive)
        olds = []
        for args, want in ((["note082_reference.py"], 0), (["note082_reference.py", "--set", "a1"], 0),
                           (["note082_a4.py"], 0), (["note082_a5.py"], 0), (["note082_a6.py", "--selftest"], 0),
                           (["note082_reference.py", "--sabotage"], 1),
                           (["note082_reference.py", "--set", "a1", "--sabotage"], 1),
                           (["note082_a4.py", "--sabotage"], 1), (["note082_a5.py", "--sabotage"], 1),
                           (["note082_a6.py", "--selftest", "--sabotage"], 1)):
            r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", args[0])] + args[1:], cwd=ROOT,
                               capture_output=True, text=True)
            olds.append(r.returncode == want)
            print("  P13-P8 %-42s exit %d (want %d)" % (" ".join(args), r.returncode, want))
        res["P13-P8"] = all(olds)
        record["real"] = {"appended": len(new), "states": {e["id"]: e["state"] for e in n058},
                          "supersede": sorted((n["id"], n["by"]) for n in sup)}
    order = ["P13-P%d" % i for i in range(1, 10)]
    n = 0
    for p in order:
        v = res.get(p)
        print("  %s  %s" % (p, "NOT RUN" if v is None else ("HELD" if v else "REFUTED")))
        n += bool(v)
    ran = sum(res.get(p) is not None for p in order)
    print("VERDICT %d of %d as registered" % (n, len(order)))
    digest = hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()
    print("DIGEST", digest)
    if not sabotage and "--selftest" not in argv and digest != RECORDED:
        print("RECORDED differs: %s" % RECORDED)
        return 1
    return 0 if n == ran else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
