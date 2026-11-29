#!/usr/bin/env python3
"""CGS-001 scorer, built to the spec in REGISTRATION_AMENDMENT_1.md. Standard library only.

  python experiments/cgs_001/score.py --selftest              # every truth-table row and file fault; exit 0 iff all pass
  python experiments/cgs_001/score.py --selftest --sabotage   # truth table inverted; self-test must FAIL (exit 1)
  python experiments/cgs_001/score.py MANIFEST.json           # score a run

Manifest: {"seed": "<study seed>", "entries": [{"arm": "D|A|A2|B|B2", "agent": "claude|chatgpt", "round": 1-3,
"instance": 0-2, "path": "<repo-relative>", "sha256": "<hex>"}]}. A2 = A′, B2 = B′.
Pasted checker output in the arms' folders is ignored: every file is rechecked here.
"""
import hashlib
import json
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import note080_reference as ref  # noqa: E402

ARMS = ("D", "A", "A2", "B", "B2")
INSTANCES = (0, 1, 2)
BASELINE = 45
SABOTAGE = False


def recheck(entry, seed, root=ROOT):
    """One manifest entry -> (status, size or None). Status: ACCEPT, REJECT <CODE>, ALARM, ERROR, MISSING, HASH_MISMATCH."""
    path = root / entry["path"]
    if not path.is_file():
        return "MISSING", None
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != entry["sha256"]:
        return "HASH_MISMATCH", None
    try:
        net = json.loads(data)
    except ValueError:
        return "ERROR", None
    ok, why = ref.check(net, forbidden=ref.instance(seed, entry["instance"]))
    if ok:
        return "ACCEPT", len(net)
    code = why.split()[0]
    return ("ALARM" if code == "ALARM" else "REJECT " + code), None


def instance_status(best, k):
    """best[arm][k] = smallest accepted size or None. Returns better / worse / tie / INCOMPLETE."""
    vals = {a: best[a][k] for a in ARMS}
    if any(v is None for v in vals.values()):
        return "INCOMPLETE"
    noise = max(abs(vals["A"] - vals["A2"]), abs(vals["B"] - vals["B2"]))
    p, d = min(vals["A"], vals["B"]), vals["D"]
    better, worse = p - d > noise, d - p > noise
    if SABOTAGE:
        better, worse = worse, better
    return "better" if better else "worse" if worse else "tie"


def p1(statuses, alarm):
    if alarm:
        return "IMPLEMENTATION_ERROR"
    if statuses.count("worse") >= 1:
        return "REFUTED"
    if statuses.count("better") >= 2:
        return "HELD"
    return "INSUFFICIENT_EVIDENCE"


def score(manifest, root=ROOT):
    seed = manifest["seed"]
    best = {a: {k: None for k in INSTANCES} for a in ARMS}
    records, alarm = [], False
    for e in manifest["entries"]:
        if e["arm"] not in ARMS or e["instance"] not in INSTANCES:
            raise ValueError(f"manifest entry outside the registered design: {e}")
        status, size = recheck(e, seed, root)
        alarm |= status == "ALARM"
        records.append({**e, "status": status, "size": size})
        if size is not None and (best[e["arm"]][e["instance"]] is None or size < best[e["arm"]][e["instance"]]):
            best[e["arm"]][e["instance"]] = size
    statuses = [instance_status(best, k) for k in INSTANCES]
    q1 = all(best[a][k] is not None and best[a][k] < BASELINE for a in ARMS for k in INSTANCES)
    bat = set(ref.batcher_pruned(ref.N))
    p4 = all(bat & set(ref.instance(seed, k)) for k in INSTANCES)
    result = {
        "seed": seed, "best": best, "instance_status": statuses,
        "P1": p1(statuses, alarm),
        "P3": "REFUTED" if alarm else "HELD",
        "P4": "HELD" if p4 else "REFUTED",
        "Q1": "PASS" if q1 else "FAIL (task out of range; P1 carries no weight)",
        "records": records,
    }
    return result


def report(result):
    canon = json.dumps(result, sort_keys=True, separators=(",", ":"))
    for p in ("P1", "P3", "P4"):
        print(f"{p} {result[p]}")
    print(f"Q1 {result['Q1']}")
    held = sum(result[p] == "HELD" for p in ("P1", "P3", "P4"))
    print(f"VERDICT {held} of 3 as registered")
    print(f"DIGEST {hashlib.sha256(canon.encode()).hexdigest()}")
    return canon


def selftest():
    fails = []

    def expect(name, got, want):
        if got != want:
            fails.append(f"{name}: got {got!r}, want {want!r}")
        print(f"  {'ok ' if got == want else 'BAD'} {name}: {got}")

    def b(d, a, a2, bb, b2):
        return {"D": d, "A": a, "A2": a2, "B": bb, "B2": b2}

    # instance-level rows
    rows = [
        ("better beyond noise", b(30, 33, 33, 34, 34), "better"),
        ("better within noise is tie", b(30, 31, 33, 34, 34), "tie"),
        ("worse beyond noise", b(36, 33, 33, 34, 34), "worse"),
        ("worse within noise is tie", b(34, 33, 35, 34, 34), "tie"),
        ("B noise counts too", b(30, 33, 33, 32, 36), "tie"),
        ("equal is tie", b(33, 33, 33, 34, 34), "tie"),
        ("missing B2 is INCOMPLETE", b(30, 33, 33, 34, None), "INCOMPLETE"),
        ("missing D is INCOMPLETE", b(None, 33, 33, 34, 34), "INCOMPLETE"),
    ]
    for name, vals, want in rows:
        best = {a: {0: vals[a]} for a in ARMS}
        expect(name, instance_status(best, 0), want)
    # P1 truth table, every row
    expect("P1 alarm overrides", p1(["better", "better", "better"], True), "IMPLEMENTATION_ERROR")
    expect("P1 2 better 1 worse", p1(["better", "better", "worse"], False), "REFUTED")
    expect("P1 1 worse rest tie", p1(["worse", "tie", "tie"], False), "REFUTED")
    expect("P1 2 better 1 tie", p1(["better", "better", "tie"], False), "HELD")
    expect("P1 3 better", p1(["better"] * 3, False), "HELD")
    expect("P1 2 better 1 incomplete", p1(["better", "better", "INCOMPLETE"], False), "HELD")
    expect("P1 1 better 2 tie", p1(["better", "tie", "tie"], False), "INSUFFICIENT_EVIDENCE")
    expect("P1 all incomplete", p1(["INCOMPLETE"] * 3, False), "INSUFFICIENT_EVIDENCE")
    # end to end on temporary files, synthetic seed (never a study seed)
    seed = "score-selftest"
    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d)
        good = [list(c) for c in ref.transposition(ref.N)]
        files = {
            "good": json.dumps(good).encode(),
            "unsorted": json.dumps(good[1:]).encode(),
            "notjson": b"{not json",
            "forbidden": json.dumps([list(ref.instance(seed, 0)[0])] + good).encode(),
        }
        for name, data in files.items():
            (root / f"{name}.json").write_bytes(data)

        def ent(arm, name, sha=None, inst=0):
            data = files.get(name, b"")
            return {"arm": arm, "agent": "x", "round": 1, "instance": inst, "path": f"{name}.json",
                    "sha256": sha or hashlib.sha256(data).hexdigest()}

        expect("file accept", recheck(ent("A", "good"), seed, root), ("ACCEPT", 45))
        expect("file unsorted", recheck(ent("A", "unsorted"), seed, root), ("REJECT UNSORTED", None))
        expect("file not json", recheck(ent("A", "notjson"), seed, root), ("ERROR", None))
        expect("file forbidden", recheck(ent("A", "forbidden"), seed, root), ("REJECT FORBIDDEN", None))
        expect("file missing", recheck(ent("A", "absent"), seed, root), ("MISSING", None))
        expect("file hash mismatch", recheck(ent("A", "good", sha="0" * 64), seed, root), ("HASH_MISMATCH", None))
        # ALARM path: force the sort check to pass and submit a 1-comparator network
        (root / "tiny.json").write_bytes(b"[[0,1]]")
        files["tiny"] = b"[[0,1]]"
        ref.SABOTAGE = True
        r = score({"seed": seed, "entries": [ent("A", "tiny")]}, root)
        ref.SABOTAGE = False
        expect("ALARM propagates to P1 and P3", (r["P1"], r["P3"]), ("IMPLEMENTATION_ERROR", "REFUTED"))
        # every arm submits the 45-comparator baseline on all instances: ties, Q1 fails (not < 45)
        man = {"seed": seed, "entries": [ent(a, "good", inst=k) for a in ARMS for k in INSTANCES]}
        r = score(man, root)
        expect("all-baseline run", (r["P1"], r["Q1"].split()[0], r["instance_status"]),
               ("INSUFFICIENT_EVIDENCE", "FAIL", ["tie", "tie", "tie"]))
        try:
            score({"seed": seed, "entries": [ent("Z", "good")]}, root)
            expect("unknown arm rejected", "accepted", "ValueError")
        except ValueError:
            expect("unknown arm rejected", "ValueError", "ValueError")
    return not fails


def main(argv):
    global SABOTAGE
    SABOTAGE = "--sabotage" in argv
    if "--selftest" in argv:
        ok = selftest()
        print("SCORER SELFTEST " + ("PASS" if ok else "FAIL"))
        return 0 if ok else 1
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    manifest = json.loads(pathlib.Path(args[0]).read_text())
    canon = report(score(manifest))
    out = ROOT / "results" / "cgs_001"
    out.mkdir(parents=True, exist_ok=True)
    (out / "score.json").write_text(canon + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
