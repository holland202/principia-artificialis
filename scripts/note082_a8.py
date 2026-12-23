"""note082 Amendment 8 (P14): librarian 1.10's fail-closed guard on which numbers may drift.
Registered in research_notes/note082_veritas_library.md (commit ca66c1c) before this file existed.

  python scripts/note082_a8.py              constructed cases + the real case (Amendment 7's recorded
                                            observations, seen) + old replays (P14-P1..P7)
  python scripts/note082_a8.py --selftest   constructed cases only (P14-P1, P14-P2; deterministic, for CI)
  --sabotage                                 guard off (librarian 1.9 behaviour): must exit 1

Writes nothing under library/.

Deviation (note082 Amendment 9, registered 2c3b0b9): the four admit_pending / recheck_admitted calls pass
strict=False, so this harness keeps replaying librarian 1.10 under librarian 1.11.
"""
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "library"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import librarian as L  # noqa: E402
import note082_a7 as A7  # noqa: E402

OBS = os.path.join(ROOT, "results", "note082", "a7", "observations.json")
AT = A7.AT
CLOCK = L.parse_iso(AT)
BASE_LINES = 1491
K = ["python", "scripts/k.py"]
U = ["python", "scripts/u.py"]
DECL = {"scripts/k.py P2": [{"unit": "repos", "min": 1}, {"unit": "files", "min": 1}]}
N058 = A7.N058
A7_DIGESTS = {"--selftest": "3b9d79fa0e6283df278810187e890720353d9b44b6e7314f88b170e04ea14732",
              "--selftest --sabotage": "3e1c378e9a8fbd5b5b5e405736385d505a326ad5057bbc4b21950e2709c4c620"}

G1 = "P2: CONFIRMED -- x (13 repos, 559 files)"
G1D = "P2: CONFIRMED -- x (14 repos, 602 files)"
GUARD_CASES = [  # case, kind, cmd, expected, observation, registered class
    ("g1", "finding", K, G1, {"rc": 0, "lines": [G1D]}, "DRIFTED"),
    ("g2", "finding", K, G1, {"rc": 0, "lines": ["P2: CONFIRMED -- x (0 repos, 0 files)"]}, "REVIEW_REQUIRED"),
    ("g3", "finding", U, "P5: HELD -- error rate 0.01 (limit 0.05)",
     {"rc": 0, "lines": ["P5: HELD -- error rate 0.99 (limit 0.05)"]}, "REVIEW_REQUIRED"),
    ("g4", "finding", K, "P2: CONFIRMED -- x (13 repos, 559 files, limit 5)",
     {"rc": 0, "lines": ["P2: CONFIRMED -- x (13 repos, 559 files, limit 6)"]}, "REVIEW_REQUIRED"),
    ("g5", "finding", K, G1, {"rc": 0, "lines": ["P2: REFUTED -- x (13 repos, 559 files)"]}, "FAILED"),
    ("g6", "finding", K, G1, {"rc": 0, "lines": ["unrelated"]}, "FAILED"),
    ("g7", "finding", K, G1, {"rc": 1, "lines": [G1D]}, "FAILED"),
    ("g8", "fact", K, "VERDICT 6 of 6 as registered", {"rc": 0, "lines": ["VERDICT 5 of 6 as registered"]}, "FAILED"),
    ("g9", "finding", K, G1, {"rc": 0, "lines": [G1D, "P2: CONFIRMED -- x (15 repos, 610 files)"]}, "REVIEW_REQUIRED"),
    ("g10", "finding", K, G1, {"rc": 0, "lines": [G1]}, "PASS"),
    ("g11", "finding", K, G1, {"rc": 0, "lines": ["P2: CONFIRMED -- y (13 repos, 559 files)"]}, "REVIEW_REQUIRED"),
]


def classify(kind, cmd, exp, obs, guard):
    if guard:
        return L.guard_class(kind, cmd, exp, obs, DECL)
    return {"DRIFTED": "DRIFTED"}.get(L.drift_class(kind, exp, obs), L.drift_class(kind, exp, obs))


def p1(guard):
    got = [(c, classify(k, cmd, e, o, guard), w) for c, k, cmd, e, o, w in GUARD_CASES]
    for c, g, w in got:
        print("  P14-P1 %-3s %-15s (registered %s)" % (c, g, w))
    return all(g == w for _, g, w in got), {c: g for c, g, _ in got}


def p2(guard):
    """s1-s4 supersession; s5 idempotence."""
    out = {}
    def run(old_cmd, old_line, new_cmd, new_line):
        a, b = A7.entry("finding", old_cmd, old_line), A7.entry("finding", new_cmd, new_line)
        ida = A7.q(a, "")["id"]
        ev = [A7.q(a, "2026-12-14T00:00:00Z"), {"event": "ADMIT", "id": ida, "at": "2026-12-14T00:00:01Z"},
              A7.q(b, "2026-12-14T01:00:00Z")]
        ob = L.Observer(replay={A7.key(new_cmd): {"rc": 0, "lines": [new_line]}})
        new = L.admit_pending(ev, ob, "2026-12-14T02:00:00Z", guard=guard, mutable=DECL, strict=False)
        again = L.admit_pending(ev + new, ob, "2026-12-14T03:00:00Z", guard=guard, mutable=DECL, strict=False)
        return sum(n["event"] == "SUPERSEDE" for n in new), sum(n["event"] in ("ADMIT", "SUPERSEDE") for n in again)
    out["s1"] = run(K, G1, K, G1D)
    out["s2"] = run(K, G1, K, "P2: REFUTED -- x (13 repos, 559 files)")
    out["s3"] = run(U, "P5: HELD -- error rate 0.01 (limit 0.05)", U, "P5: HELD -- error rate 0.99 (limit 0.05)")
    out["s4"] = run(K, G1, ["python", "scripts/other.py"], G1D)
    print("  P14-P2 (SUPERSEDE, admit/supersede on a second pass): %s" % json.dumps(out))
    ok = out["s1"][0] == 1 and out["s2"][0] == 0 and out["s3"][0] == 0 and out["s4"][0] == 0 \
        and all(v[1] == 0 for v in out.values())
    return ok, out


def pipeline(events, ob, guard, mutable, mode="1.10"):
    ev = list(events)
    ev += L.first_seen(L.quarantine_events(L.crawl_estate(ob), AT), ev)
    sup = mode != "1.8"
    ev += L.admit_pending(ev, ob, AT, supersede=sup, guard=guard, mutable=mutable, strict=False)
    ev += L.recheck_admitted(ev, ob, AT, drift=sup, guard=guard, mutable=mutable, strict=False)
    return ev, L.fold(ev, CLOCK)


def n058(cat):
    es = [e for e in cat["entries"] if L.finding_key(e) == N058 and e.get("admitted_at")]
    live = [e for e in es if not e.get("superseded_by")]
    return es, live


def main(argv):
    sabotage = "--sabotage" in argv
    guard = not sabotage
    print("note082 A8 | %s | guard %s%s" % (L.VERSION, "on" if guard else "off (1.9)", " (SABOTAGE)" if sabotage else ""))
    res, record = {}, {}
    res["P14-P1"], record["guard"] = p1(guard)
    res["P14-P2"], record["supersede"] = p2(guard)
    if "--selftest" not in argv:
        # Deviation (2026-12-23): the ledger as registered is its first BASE_LINES events (append-only; A5-P2
        # compares those lines with the registered commits). Later growth is not part of this replay.
        events = L.read_ledger()[:BASE_LINES]
        with open(OBS, encoding="utf-8") as fh:
            replay = json.load(fh)
        decl = L.load_mutable()
        print("  declared: %s" % json.dumps(decl))
        ev, cat = pipeline(events, L.Observer(replay=replay), guard, decl)
        new = ev[len(events):]
        es, live = n058(cat)
        sup = [n for n in new if n["event"] == "SUPERSEDE"]
        for e in sorted(es, key=lambda e: e["admitted_at"]):
            print("  P14-P3 note058 P2 %s %-16s %s" % (e["id"], e["state"], e["check"]["expect_line"][-22:]))
        res["P14-P3"] = len(live) == 1 and live[0]["state"] == "FRESH" and len(sup) == 3 and \
            sum(e["state"] == "SUPERSEDED" for e in es) == 3
        ev0, cat0 = pipeline(events, L.Observer(replay=replay), guard, {})
        es0, live0 = n058(cat0)
        sup0 = [n for n in ev0[len(events):] if n["event"] == "SUPERSEDE"]
        print("  P14-P4 no declaration: SUPERSEDE %d; live %d; states %s" % (
            len(sup0), len(live0), sorted(e["state"] for e in es0)))
        res["P14-P4"] = len(sup0) == 0 and len(live0) == 4 and \
            sorted(e["state"] for e in es0) == ["FRESH", "REVIEW_REQUIRED", "REVIEW_REQUIRED", "REVIEW_REQUIRED"]
        ev18, cat18 = pipeline(events, L.Observer(replay=replay), False, {}, mode="1.8")
        s10 = {e["id"]: e["state"] for e in cat["entries"]}
        s18 = {e["id"]: e["state"] for e in cat18["entries"]}
        ids058 = {e["id"] for e in es}
        diff = sorted(i for i in s10 if i not in ids058 and s10[i] != s18.get(i))
        print("  P14-P5 ids (not note058 P2) whose state differs 1.10 vs 1.8: %d %s" % (len(diff), diff[:5]))
        res["P14-P5"] = not diff
        res["P14-P6"] = len(events) == BASE_LINES and ev[:BASE_LINES] == events
        oks = []
        for args, want in ((["note082_reference.py"], 0), (["note082_reference.py", "--set", "a1"], 0),
                           (["note082_a4.py"], 0), (["note082_a5.py"], 0), (["note082_a6.py", "--selftest"], 0),
                           (["note082_reference.py", "--sabotage"], 1),
                           (["note082_reference.py", "--set", "a1", "--sabotage"], 1),
                           (["note082_a4.py", "--sabotage"], 1), (["note082_a5.py", "--sabotage"], 1),
                           (["note082_a6.py", "--selftest", "--sabotage"], 1)):
            r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", args[0])] + args[1:], cwd=ROOT,
                               capture_output=True, text=True)
            oks.append(r.returncode == want)
            print("  P14-P7 %-42s exit %d (want %d)" % (" ".join(args), r.returncode, want))
        for flags, dig in A7_DIGESTS.items():
            r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "note082_a7.py")] + flags.split(),
                               cwd=ROOT, capture_output=True, text=True)
            got = [ln.split()[1] for ln in r.stdout.splitlines() if ln.startswith("DIGEST")]
            oks.append(got == [dig])
            print("  P14-P7 note082_a7.py %-24s digest %s" % (flags, "as recorded" if got == [dig] else "CHANGED " + str(got)))
        res["P14-P7"] = all(oks)
        record["real"] = {"states": {e["id"]: e["state"] for e in es}, "supersede": len(sup),
                          "no_decl": sorted(e["state"] for e in es0)}
    order = ["P14-P%d" % i for i in range(1, 8)]
    n = 0
    for p in order:
        v = res.get(p)
        print("  %s  %s" % (p, "NOT RUN" if v is None else ("HELD" if v else "REFUTED")))
        n += bool(v)
    ran = sum(res.get(p) is not None for p in order)
    print("VERDICT %d of %d as registered" % (n, len(order)))
    print("DIGEST", hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest())
    return 0 if n == ran else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
