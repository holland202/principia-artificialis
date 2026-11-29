#!/usr/bin/env python3
"""CGS-001 scorer v2, built to REGISTRATION_AMENDMENT_1.md as changed by REGISTRATION_AMENDMENT_2.md. Stdlib only.

  python experiments/cgs_001/score.py --selftest              # exit 0 iff every registered test passes
  python experiments/cgs_001/score.py --selftest --sabotage   # better/worse swapped; self-test must FAIL (exit 1)
  python experiments/cgs_001/score.py MANIFEST.json           # exit 0 scored, 2 MANIFEST_INVALID (no verdict)

Manifest (amendment 2): {"seed": str, "sources": {"<ARM>/<agent>/round_<r>": "<40-hex sha>", ... 18 sessions},
"slots": [54 x {"arm","agent","round","instance","status": "submitted"|"missing"[, "path", "sha256"]}]}.
Pasted checker output in the arms' folders is ignored: every submitted file is rechecked here.
"""
import hashlib
import itertools
import json
import pathlib
import re
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import note080_reference as ref  # noqa: E402

ARMS = ("D", "A", "A2", "B", "B2")
SESSIONS = [("D", "claude"), ("D", "chatgpt"), ("A", "claude"), ("A2", "claude"), ("B", "chatgpt"), ("B2", "chatgpt")]
ROUNDS = (1, 2, 3)
INSTANCES = (0, 1, 2)
BASELINE = 45
SABOTAGE = False


class ManifestInvalid(Exception):
    pass


def canonical_path(arm, agent, rnd, k):
    return f"experiments/cgs_001/arms/{arm}/{agent}/round_{rnd}/instance_{k}.json"


def expected_slots():
    return {(a, g, r, k) for (a, g) in SESSIONS for r in ROUNDS for k in INSTANCES}


def is_int(x):
    return type(x) is int  # rejects bool


def validate(m):
    if not isinstance(m, dict) or set(m) != {"seed", "sources", "slots"}:
        raise ManifestInvalid("top level must have exactly seed, sources, slots")
    if not isinstance(m["seed"], str) or not m["seed"]:
        raise ManifestInvalid("seed must be a non-empty string")
    want_src = {f"{a}/{g}/round_{r}" for (a, g) in SESSIONS for r in ROUNDS}
    src = m["sources"]
    if not isinstance(src, dict) or set(src) != want_src:
        raise ManifestInvalid("sources must name exactly the 18 sessions")
    if not all(isinstance(v, str) and re.fullmatch(r"[0-9a-f]{40}", v) for v in src.values()):
        raise ManifestInvalid("every source must be a 40-hex commit SHA")
    if not isinstance(m["slots"], list):
        raise ManifestInvalid("slots must be a list")
    seen = set()
    for s in m["slots"]:
        if not isinstance(s, dict):
            raise ManifestInvalid(f"slot is not an object: {s!r}")
        base = {"arm", "agent", "round", "instance", "status"}
        st = s.get("status")
        keys = base | ({"path", "sha256"} if st == "submitted" else set())
        if st not in ("submitted", "missing") or set(s) != keys:
            raise ManifestInvalid(f"bad status or keys: {s!r}")
        if not (is_int(s["round"]) and is_int(s["instance"])):
            raise ManifestInvalid(f"round and instance must be int: {s!r}")
        key = (s["arm"], s["agent"], s["round"], s["instance"])
        if key not in expected_slots():
            raise ManifestInvalid(f"unexpected slot: {key}")
        if key in seen:
            raise ManifestInvalid(f"duplicate slot: {key}")
        seen.add(key)
        if st == "submitted":
            if s["path"] != canonical_path(*key):
                raise ManifestInvalid(f"non-canonical path: {s['path']!r}")
            if not (isinstance(s["sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", s["sha256"])):
                raise ManifestInvalid(f"bad sha256: {s!r}")
    if seen != expected_slots():
        raise ManifestInvalid(f"missing slots: {len(expected_slots() - seen)} of 54")


def recheck(slot, seed, root):
    """-> (status, size). ACCEPT, REJECT <CODE>, ALARM, MISSING (declared), INTEGRITY_FAIL (hash or read)."""
    if slot["status"] == "missing":
        return "MISSING", None
    try:
        data = (root / slot["path"]).read_bytes()
    except OSError:
        return "INTEGRITY_FAIL read", None
    if hashlib.sha256(data).hexdigest() != slot["sha256"]:
        return "INTEGRITY_FAIL hash", None
    try:
        net = json.loads(data)
    except ValueError:
        return "REJECT MALFORMED", None
    ok, why = ref.check(net, forbidden=ref.instance(seed, slot["instance"]))
    if ok:
        return "ACCEPT", len(net)
    code = why.split()[0]
    return ("ALARM" if code == "ALARM" else "REJECT " + code), None


def instance_status(vals):
    """vals[arm] = best size, or None if no accepted network or an integrity failure on that arm and instance."""
    if any(vals[a] is None for a in ARMS):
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
    if statuses.count("better") >= 2 and "INCOMPLETE" not in statuses:
        return "HELD"
    return "INSUFFICIENT_EVIDENCE"


def score(manifest, root=ROOT, manifest_bytes=b""):
    validate(manifest)
    seed = manifest["seed"]
    best = {a: {k: None for k in INSTANCES} for a in ARMS}
    tainted = set()
    records, alarm, integrity = [], 0, 0
    for s in sorted(manifest["slots"], key=lambda s: (s["arm"], s["agent"], s["round"], s["instance"])):
        status, size = recheck(s, seed, root)
        alarm += status == "ALARM"
        if status.startswith("INTEGRITY_FAIL"):
            integrity += 1
            tainted.add((s["arm"], s["instance"]))
        records.append({**s, "result": status, "size": size})
        a, k = s["arm"], s["instance"]
        if size is not None and (best[a][k] is None or size < best[a][k]):
            best[a][k] = size
    statuses = [instance_status({a: (None if (a, k) in tainted else best[a][k]) for a in ARMS}) for k in INSTANCES]
    q1 = all(best[a][k] is not None and best[a][k] < BASELINE for a in ARMS for k in INSTANCES)
    bat = set(ref.batcher_pruned(ref.N))
    return {
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "seed": seed, "best": best, "instance_status": statuses,
        "P1": p1(statuses, alarm > 0),
        "P3": "REFUTED" if alarm else ("INSUFFICIENT_EVIDENCE" if integrity else "HELD"),
        "P4": "HELD" if all(bat & set(ref.instance(seed, k)) for k in INSTANCES) else "REFUTED",
        "Q1": "PASS" if q1 else "FAIL",
        "counts": {"alarm": alarm, "integrity_fail": integrity,
                   "missing": sum(r["result"] == "MISSING" for r in records),
                   "rejected": sum(r["result"].startswith("REJECT") for r in records)},
        "records": records,
    }


def verdict_lines(r):
    counted = ["P3", "P4"] if r["Q1"] == "FAIL" else ["P1", "P3", "P4"]
    lines = [f"P1 {r['P1']}" + ("  not counted (Q1 FAIL)" if r["Q1"] == "FAIL" else ""),
             f"P3 {r['P3']}", f"P4 {r['P4']}", f"Q1 {r['Q1']}"]
    held = sum(r[p] == "HELD" for p in counted)
    lines.append(f"VERDICT {held} of {len(counted)} as registered")
    canon = json.dumps(r, sort_keys=True, separators=(",", ":"))
    lines.append(f"DIGEST {hashlib.sha256(canon.encode()).hexdigest()}")
    return lines, canon


# ---------------------------------------------------------------- self-test

def spec_p1(combo, alarm):
    """Independent restatement of amendment 2's table, written as the table reads, for the 64-combination test."""
    if alarm:
        return "IMPLEMENTATION_ERROR"
    worse = sum(c == "worse" for c in combo)
    better = sum(c == "better" for c in combo)
    complete = all(c != "INCOMPLETE" for c in combo)
    if worse >= 1:
        return "REFUTED"
    if better >= 2 and complete:
        return "HELD"
    return "INSUFFICIENT_EVIDENCE"


def selftest():
    fails = []

    def expect(name, got, want, quiet=False):
        if got != want:
            fails.append(name)
        if not quiet or got != want:
            print(f"  {'ok ' if got == want else 'BAD'} {name}: {got!r}" + ("" if got == want else f" (want {want!r})"))

    def v(d, a, a2, b, b2):
        return {"D": d, "A": a, "A2": a2, "B": b, "B2": b2}

    for name, vals, want in [
        ("better beyond noise", v(30, 33, 33, 34, 34), "better"),
        ("better within noise is tie", v(30, 31, 33, 34, 34), "tie"),
        ("worse beyond noise", v(36, 33, 33, 34, 34), "worse"),
        ("worse within noise is tie", v(34, 33, 35, 34, 34), "tie"),
        ("B noise counts", v(30, 33, 33, 32, 36), "tie"),
        ("missing arm is INCOMPLETE", v(30, 33, 33, 34, None), "INCOMPLETE"),
    ]:
        expect(name, instance_status(vals), want)
    n = 0
    for combo in itertools.product(("better", "worse", "tie", "INCOMPLETE"), repeat=3):
        for alarm in (False, True):
            expect(f"P1 {combo} alarm={alarm}", p1(list(combo), alarm), spec_p1(combo, alarm), quiet=True)
            n += 1
    print(f"  P1 table: {n} combinations checked (64 statuses x alarm on/off)")
    expect("P1 2 better + 1 INCOMPLETE", p1(["better", "better", "INCOMPLETE"], False), "INSUFFICIENT_EVIDENCE")

    seed = "score-selftest"
    good = json.dumps([list(c) for c in ref.transposition(ref.N)]).encode()
    sha = hashlib.sha256(good).hexdigest()

    def full_manifest():
        slots = []
        for (a, g) in SESSIONS:
            for r in ROUNDS:
                for k in INSTANCES:
                    slots.append({"arm": a, "agent": g, "round": r, "instance": k, "status": "submitted",
                                  "path": canonical_path(a, g, r, k), "sha256": sha})
        src = {f"{a}/{g}/round_{r}": "0" * 40 for (a, g) in SESSIONS for r in ROUNDS}
        return {"seed": seed, "sources": src, "slots": slots}

    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d)
        for (a, g) in SESSIONS:
            for r in ROUNDS:
                for k in INSTANCES:
                    p = root / canonical_path(a, g, r, k)
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_bytes(good)

        def invalid(name, mutate):
            m = full_manifest()
            mutate(m)
            try:
                score(m, root)
                expect(name, "scored", "MANIFEST_INVALID")
            except ManifestInvalid:
                expect(name, "MANIFEST_INVALID", "MANIFEST_INVALID")

        invalid("empty manifest", lambda m: m.update(slots=[]))
        invalid("53 of 54 slots", lambda m: m["slots"].pop())
        invalid("duplicate slot", lambda m: m["slots"].__setitem__(1, dict(m["slots"][0])))
        invalid("unexpected slot (round 99)", lambda m: m["slots"][0].update(round=99))
        invalid("bool round", lambda m: m["slots"][0].update(round=True))
        invalid("wrong arm-agent pairing (A by chatgpt)", lambda m: m["slots"][18].update(agent="chatgpt"))
        invalid("path traversal", lambda m: m["slots"][0].update(path="../" + m["slots"][0]["path"]))
        invalid("absolute path", lambda m: m["slots"][0].update(path="/" + m["slots"][0]["path"]))
        invalid("non-canonical path", lambda m: m["slots"][0].update(path=m["slots"][1]["path"]))
        invalid("missing sources", lambda m: m.pop("sources"))
        invalid("bad source sha", lambda m: m["sources"].update({"A/claude/round_1": "xyz"}))
        invalid("extra key", lambda m: m.update(extra=1))
        invalid("empty seed", lambda m: m.update(seed=""))

        r = score(full_manifest(), root)
        expect("all baseline: P1, P3, Q1", (r["P1"], r["P3"], r["Q1"]), ("INSUFFICIENT_EVIDENCE", "HELD", "FAIL"))
        expect("Q1 FAIL excludes P1 from count", verdict_lines(r)[0][-2].startswith("VERDICT 2 of 2"), True)

        m = full_manifest()
        for s in m["slots"]:
            if s["arm"] == "B2" and s["instance"] == 1:
                del s["path"], s["sha256"]
                s["status"] = "missing"
        r = score(m, root)
        expect("declared missing -> INCOMPLETE", (r["instance_status"][1], r["counts"]["missing"]), ("INCOMPLETE", 3))

        m = full_manifest()
        m["slots"][0]["sha256"] = "0" * 64
        r = score(m, root)
        expect("hash mismatch -> INTEGRITY_FAIL, P3 not HELD",
               (sorted({x["result"] for x in r["records"]}), r["P3"]),
               (["ACCEPT", "INTEGRITY_FAIL hash"], "INSUFFICIENT_EVIDENCE"))
        tainted_k = m["slots"][0]["instance"]
        expect("integrity fail makes its instance INCOMPLETE", r["instance_status"][tainted_k], "INCOMPLETE")

        m = full_manifest()
        (root / m["slots"][5]["path"]).unlink()
        r = score(m, root)
        expect("read error -> INTEGRITY_FAIL read", r["counts"]["integrity_fail"], 1)
        (root / m["slots"][5]["path"]).write_bytes(good)

        m = full_manifest()
        tiny = b"[[0,1]]"
        (root / m["slots"][2]["path"]).write_bytes(tiny)
        m["slots"][2]["sha256"] = hashlib.sha256(tiny).hexdigest()
        ref.SABOTAGE = True
        r = score(m, root)
        ref.SABOTAGE = False
        (root / m["slots"][2]["path"]).write_bytes(good)
        expect("ALARM -> P1 IMPLEMENTATION_ERROR, P3 REFUTED", (r["P1"], r["P3"]), ("IMPLEMENTATION_ERROR", "REFUTED"))
    print(f"  {len(fails)} failure(s)")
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
    raw = pathlib.Path(args[0]).read_bytes()
    try:
        r = score(json.loads(raw), ROOT, raw)
    except (ManifestInvalid, ValueError) as e:
        print(f"MANIFEST_INVALID {e}")
        return 2
    lines, canon = verdict_lines(r)
    print(f"MANIFEST {r['manifest_sha256']}")
    print("\n".join(lines))
    out = ROOT / "results" / "cgs_001"
    out.mkdir(parents=True, exist_ok=True)
    (out / "score.json").write_text(canon + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
