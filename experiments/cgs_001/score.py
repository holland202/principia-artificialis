#!/usr/bin/env python3
"""CGS-001 scorer v5: REGISTRATION_AMENDMENT_1.md as changed by _2 and POST_FREEZE_AMENDMENT_3/_4/_5.md. Stdlib + git + gh.

  python experiments/cgs_001/score.py --selftest              # exit 0 iff every registered test passes
  python experiments/cgs_001/score.py --selftest --sabotage   # better/worse swapped; self-test must FAIL (exit 1)
  python experiments/cgs_001/score.py MANIFEST.json           # exit 0 scored, 2 MANIFEST_INVALID (no verdict)
  (--sabotage is refused outside --selftest.)  Every file is read from git at its session's source commit, never
  from the working tree; a slot declared missing whose path exists at that commit is INTEGRITY_FAIL concealed.
  `sources` must equal the round-close receipts (receipt.py v2) exactly, each authenticated against its GitHub Actions
  run through the API, or nothing is scored (exit 2, PROVENANCE_INVALID). Git replacement refs are disabled for every git call.

Manifest (amendment 2): {"seed": str, "sources": {"<ARM>/<agent>/round_<r>": "<40-hex sha>", ... 18 sessions},
"slots": [54 x {"arm","agent","round","instance","status": "submitted"|"missing"[, "path", "sha256"]}]}.
Pasted checker output in the arms' folders is ignored: every submitted file is rechecked here.
"""
import hashlib
import itertools
import json
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import note080_reference as ref  # noqa: E402

sys.path.insert(0, str(ROOT / "experiments" / "cgs_001"))
import receipt as rcpt  # noqa: E402

ARMS = ("D", "A", "A2", "B", "B2")
SESSIONS = [("D", "claude"), ("D", "chatgpt"), ("A", "claude"), ("A2", "claude"), ("B", "chatgpt"), ("B2", "chatgpt")]
ROUNDS = (1, 2, 3)
INSTANCES = (0, 1, 2)
BASELINE = 45
SABOTAGE = False


class ManifestInvalid(Exception):
    pass


def no_duplicate_keys(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ManifestInvalid(f"duplicate JSON key in {keys}")
    return dict(pairs)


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
        if not all(isinstance(s[f], str) for f in ("arm", "agent", "status")):
            raise ManifestInvalid(f"arm, agent and status must be strings: {s!r}")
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


def git_blob(root, commit, path):
    """Bytes of a regular file at commit:path, or None if absent. Raises OSError if git cannot answer."""
    kind = subprocess.run(["git", "-C", str(root), "cat-file", "-t", commit], capture_output=True, text=True,
                          env=rcpt.ENV).stdout.strip()
    if kind != "commit":
        raise OSError(f"{commit} is not a commit object ({kind or 'absent'})")
    ls = subprocess.run(["git", "-C", str(root), "ls-tree", commit, "--", path], capture_output=True, text=True,
                        env=rcpt.ENV)
    if ls.returncode != 0:
        raise OSError(f"git ls-tree failed for {commit}: {ls.stderr.strip()}")
    if not ls.stdout.strip():
        return None
    mode, kind = ls.stdout.split()[:2]
    if kind != "blob" or mode != "100644":
        raise OSError(f"not a regular file at {commit}:{path} (mode {mode} {kind})")
    show = subprocess.run(["git", "-C", str(root), "show", f"{commit}:{path}"], capture_output=True, env=rcpt.ENV)
    if show.returncode != 0:
        raise OSError("git show failed")
    return show.stdout


def recheck(slot, seed, root, commit):
    """-> (status, size). ACCEPT, REJECT <CODE>, ALARM, MISSING (declared and absent at the source commit),
    INTEGRITY_FAIL read | hash | concealed (declared missing but present at the source commit)."""
    canon = canonical_path(slot["arm"], slot["agent"], slot["round"], slot["instance"])
    try:
        data = git_blob(root, commit, canon)
    except OSError:
        return "INTEGRITY_FAIL read", None
    if slot["status"] == "missing":
        return ("MISSING", None) if data is None else ("INTEGRITY_FAIL concealed", None)
    if data is None:
        return "INTEGRITY_FAIL read", None
    if hashlib.sha256(data).hexdigest() != slot["sha256"]:
        return "INTEGRITY_FAIL hash", None
    try:
        net = json.loads(data)
    except ValueError:
        return "UNPARSEABLE", None  # not a checker invocation, so not counted in CHECKED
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


def default_verifier(root):
    """Real scoring: receipts on the pinned ref, each authenticated against its GitHub Actions run."""
    return rcpt.verify_receipts(root, rcpt.RECEIPTS_REF, run_check=rcpt.github_run_check(root))[0]


def score(manifest, root=ROOT, manifest_bytes=b"", verifier=None):
    validate(manifest)
    receipts = (verifier or (lambda: default_verifier(root)))()
    if receipts != manifest["sources"]:
        bad = sorted(k for k in receipts if receipts[k] != manifest["sources"].get(k))
        raise rcpt.ReceiptInvalid(f"manifest sources differ from receipts for {bad}")
    seed = manifest["seed"]
    best = {a: {k: None for k in INSTANCES} for a in ARMS}
    tainted = set()
    records, alarm, integrity = [], 0, 0
    for s in sorted(manifest["slots"], key=lambda s: (s["arm"], s["agent"], s["round"], s["instance"])):
        status, size = recheck(s, seed, root, manifest["sources"][f"{s['arm']}/{s['agent']}/round_{s['round']}"])
        alarm += status == "ALARM"
        if status.startswith("INTEGRITY_FAIL"):
            integrity += 1
            tainted.add((s["arm"], s["instance"]))
        records.append({**s, "result": status, "size": size})
        a, k = s["arm"], s["instance"]
        if size is not None and (best[a][k] is None or size < best[a][k]):
            best[a][k] = size
    checked = sum(r["result"] == "ACCEPT" or r["result"] == "ALARM" or r["result"].startswith("REJECT")
                  for r in records)
    statuses = [instance_status({a: (None if (a, k) in tainted else best[a][k]) for a in ARMS}) for k in INSTANCES]
    q1 = all(best[a][k] is not None and best[a][k] < BASELINE for a in ARMS for k in INSTANCES)
    q1_text = "UNKNOWN (integrity failure)" if integrity else ("PASS" if q1 else "FAIL")
    bat = set(ref.batcher_pruned(ref.N))
    return {
        "manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
        "seed": seed, "best": best, "instance_status": statuses,
        "P1": p1(statuses, alarm > 0),
        "P3": "REFUTED" if alarm else ("INSUFFICIENT_EVIDENCE" if integrity or checked == 0 else "HELD"),
        "P4": "HELD" if all(bat & set(ref.instance(seed, k)) for k in INSTANCES) else "REFUTED",
        "Q1": q1_text,
        "counts": {"checked": checked, "alarm": alarm, "integrity_fail": integrity,
                   "missing": sum(r["result"] == "MISSING" for r in records),
                   "rejected": sum(r["result"].startswith("REJECT") for r in records)},
        "records": records,
    }


def verdict_lines(r):
    counted = ["P1", "P3", "P4"] if r["Q1"] == "PASS" else ["P3", "P4"]
    lines = [f"CHECKED {r['counts']['checked']} submitted networks rechecked from git",
             f"P1 {r['P1']}" + ("" if r["Q1"] == "PASS" else f"  not counted (Q1 {r['Q1']})"),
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
    tiny = b"[[0,1]]"

    with tempfile.TemporaryDirectory() as d:
        root = pathlib.Path(d)

        def git(*a):
            out = subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@t", *a],
                                 capture_output=True, text=True, check=True)
            return out.stdout.strip()

        def commit(msg):
            git("add", "-A")
            git("commit", "-q", "--allow-empty", "-m", msg)
            return git("rev-parse", "HEAD")

        git("init", "-q")
        (root / "README").write_text("selftest\n")
        c_empty = commit("empty")
        for (a, g) in SESSIONS:
            for r in ROUNDS:
                for k in INSTANCES:
                    p = root / canonical_path(a, g, r, k)
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_bytes(good)
        c_full = commit("full")
        alarm_path = canonical_path("A", "claude", 1, 0)
        (root / alarm_path).write_bytes(tiny)
        c_alarm = commit("tiny network")
        (root / alarm_path).write_bytes(good)
        commit("restore")
        b2_gone = [canonical_path("B2", "chatgpt", r, 1) for r in ROUNDS]
        for p in b2_gone:
            (root / p).unlink()
        c_b2 = commit("B2 instance 1 absent")
        for p in b2_gone:
            (root / p).write_bytes(good)
        link_path = canonical_path("D", "claude", 2, 2)
        (root / link_path).unlink()
        (root / link_path).symlink_to("/etc/hostname")
        c_link = commit("symlink")
        (root / link_path).unlink()
        (root / link_path).write_bytes(good)
        commit("restore 2")

        bot_env = {**rcpt.ENV, "GIT_AUTHOR_NAME": "github-actions[bot]", "GIT_AUTHOR_EMAIL": "bot@x", "GIT_COMMITTER_NAME": "c",
                   "GIT_COMMITTER_EMAIL": "c@x"}

        def plumb(*a, inp=None, env=None):
            return subprocess.run(["git", "-C", d, *a], input=inp, capture_output=True, text=True, check=True,
                                  env=env or rcpt.ENV).stdout.strip()

        def receipts_commit(lines, parent=None, author="github-actions[bot]"):
            blob = plumb("hash-object", "-w", "--stdin", inp="".join(json.dumps(x) + "\n" for x in lines))
            t1 = plumb("mktree", inp=f"100644 blob {blob}\tRECEIPTS.jsonl\n")
            t2 = plumb("mktree", inp=f"040000 tree {t1}\tcgs_001\n")
            t3 = plumb("mktree", inp=f"040000 tree {t2}\texperiments\n")
            env = {**bot_env, "GIT_AUTHOR_NAME": author}
            return plumb("commit-tree", t3, *(["-p", parent] if parent else []), "-m", "receipt", env=env)

        def receipts_for(sources):
            return [{"session": k, "sha": v} for k, v in sorted(sources.items())]

        def sc(m, receipts=None):
            # receipt authentication has its own tests (receipt.py --selftest); here it is injected
            return score(m, root, verifier=lambda: dict(m["sources"]) if receipts is None else receipts)

        def full_manifest(src=c_full, status="submitted"):
            slots = []
            for (a, g) in SESSIONS:
                for r in ROUNDS:
                    for k in INSTANCES:
                        s = {"arm": a, "agent": g, "round": r, "instance": k, "status": status}
                        if status == "submitted":
                            s.update(path=canonical_path(a, g, r, k), sha256=sha)
                        slots.append(s)
            return {"seed": seed, "sources": {f"{a}/{g}/round_{r}": src for (a, g) in SESSIONS for r in ROUNDS},
                    "slots": slots}

        def invalid(name, mutate):
            m = full_manifest()
            mutate(m)
            try:
                score(m, root, verifier=lambda: {})  # validation runs before receipts
                expect(name, "scored", "MANIFEST_INVALID")
            except ManifestInvalid:
                expect(name, "MANIFEST_INVALID", "MANIFEST_INVALID")

        invalid("empty manifest", lambda m: m.update(slots=[]))
        invalid("53 of 54 slots", lambda m: m["slots"].pop())
        invalid("duplicate slot", lambda m: m["slots"].__setitem__(1, dict(m["slots"][0])))
        invalid("unexpected slot (round 99)", lambda m: m["slots"][0].update(round=99))
        invalid("bool round", lambda m: m["slots"][0].update(round=True))
        invalid("unhashable arm", lambda m: m["slots"][0].update(arm=["D"]))
        invalid("wrong arm-agent pairing (A by chatgpt)", lambda m: m["slots"][18].update(agent="chatgpt"))
        invalid("path traversal", lambda m: m["slots"][0].update(path="../" + m["slots"][0]["path"]))
        invalid("absolute path", lambda m: m["slots"][0].update(path="/" + m["slots"][0]["path"]))
        invalid("non-canonical path", lambda m: m["slots"][0].update(path=m["slots"][1]["path"]))
        invalid("missing sources", lambda m: m.pop("sources"))
        invalid("bad source sha", lambda m: m["sources"].update({"A/claude/round_1": "xyz"}))
        invalid("extra key", lambda m: m.update(extra=1))
        invalid("empty seed", lambda m: m.update(seed=""))
        try:
            json.loads('{"seed": "a", "seed": "b"}', object_pairs_hook=no_duplicate_keys)
            expect("duplicate JSON key", "parsed", "MANIFEST_INVALID")
        except ManifestInvalid:
            expect("duplicate JSON key", "MANIFEST_INVALID", "MANIFEST_INVALID")

        r = sc(full_manifest())
        expect("all baseline: P1, P3, Q1, checked", (r["P1"], r["P3"], r["Q1"], r["counts"]["checked"]),
               ("INSUFFICIENT_EVIDENCE", "HELD", "FAIL", 54))
        expect("Q1 FAIL excludes P1 from count", verdict_lines(r)[0][-2].startswith("VERDICT 2 of 2"), True)

        (root / canonical_path("A", "claude", 1, 0)).write_bytes(b"tampered working tree")
        r = sc(full_manifest())
        expect("working tree ignored; git blob scored", r["counts"]["integrity_fail"], 0)
        (root / canonical_path("A", "claude", 1, 0)).write_bytes(good)

        r = sc(full_manifest(src=c_empty, status="missing"))
        expect("all 54 missing and absent: P3, checked", (r["P3"], r["counts"]["checked"]),
               ("INSUFFICIENT_EVIDENCE", 0))

        m = full_manifest()
        m["slots"][0]["status"] = "missing"
        del m["slots"][0]["path"], m["slots"][0]["sha256"]
        r = sc(m)
        expect("declared missing but present at commit -> concealed",
               sorted({x["result"] for x in r["records"]}), ["ACCEPT", "INTEGRITY_FAIL concealed"])
        expect("concealment blocks P3", r["P3"], "INSUFFICIENT_EVIDENCE")

        m = full_manifest()
        for s in m["slots"]:
            if s["arm"] == "B2" and s["instance"] == 1:
                del s["path"], s["sha256"]
                s["status"] = "missing"
        for rr in ROUNDS:
            m["sources"][f"B2/chatgpt/round_{rr}"] = c_b2
        r = sc(m)
        expect("declared missing and absent -> INCOMPLETE", (r["instance_status"][1], r["counts"]["missing"]),
               ("INCOMPLETE", 3))

        m = full_manifest()
        m["slots"][0]["sha256"] = "0" * 64
        r = sc(m)
        expect("hash mismatch -> INTEGRITY_FAIL hash, P3 not HELD",
               (sorted({x["result"] for x in r["records"]}), r["P3"]),
               (["ACCEPT", "INTEGRITY_FAIL hash"], "INSUFFICIENT_EVIDENCE"))
        expect("integrity fail makes its instance INCOMPLETE", r["instance_status"][m["slots"][0]["instance"]],
               "INCOMPLETE")

        m = full_manifest()
        m["sources"]["B2/chatgpt/round_1"] = c_b2
        r = sc(m)
        expect("submitted but absent at source commit -> INTEGRITY_FAIL read", r["counts"]["integrity_fail"], 1)

        m = full_manifest()
        m["sources"]["D/claude/round_2"] = c_link
        r = sc(m)
        expect("symlink at slot path -> INTEGRITY_FAIL read", r["counts"]["integrity_fail"], 1)

        m = full_manifest()
        m["sources"]["A/claude/round_1"] = c_alarm
        m["slots"][[i for i, s in enumerate(m["slots"]) if (s["arm"], s["round"], s["instance"]) == ("A", 1, 0)][0]]["sha256"] = hashlib.sha256(tiny).hexdigest()
        ref.SABOTAGE = True
        r = sc(m)
        ref.SABOTAGE = False
        expect("ALARM -> P1 IMPLEMENTATION_ERROR, P3 REFUTED", (r["P1"], r["P3"]), ("IMPLEMENTATION_ERROR", "REFUTED"))

        def provenance(name, m, **kw):
            try:
                sc(m, **kw)
                expect(name, "scored", "PROVENANCE_INVALID")
            except rcpt.ReceiptInvalid:
                expect(name, "PROVENANCE_INVALID", "PROVENANCE_INVALID")

        m = full_manifest()
        provenance("older commit substituted in manifest", m, receipts={**m["sources"], "A/claude/round_1": c_alarm})
        provenance("17 of 18 receipts", m, receipts=dict(list(m["sources"].items())[1:]))

        def raises():
            raise rcpt.ReceiptInvalid("verifier refused")
        try:
            score(m, root, verifier=raises)
            expect("verifier refusal stops scoring", "scored", "PROVENANCE_INVALID")
        except rcpt.ReceiptInvalid:
            expect("verifier refusal stops scoring", "PROVENANCE_INVALID", "PROVENANCE_INVALID")
        # cgs/chatgpt/011's counterexample against the real verifier: 18 old-style rows, bot author label, no runs
        forged = receipts_commit(receipts_for(m["sources"]))
        plumb("update-ref", "refs/heads/rcpt-forged", forged)
        try:
            rcpt.verify_receipts(root, "rcpt-forged", run_check=None)
            expect("18 bot-labelled rows, no close markers, no runs", "accepted", "PROVENANCE_INVALID")
        except rcpt.ReceiptInvalid:
            expect("18 bot-labelled rows, no close markers, no runs", "PROVENANCE_INVALID", "PROVENANCE_INVALID")
        m2 = full_manifest()
        unparse = b"{not json"
        p = root / canonical_path("A", "claude", 1, 0)
        p.write_bytes(unparse)
        c_bad = commit("unparseable")
        p.write_bytes(good)
        commit("restore 3")
        m2["sources"]["A/claude/round_1"] = c_bad
        m2["slots"][[i for i, x in enumerate(m2["slots"]) if (x["arm"], x["round"], x["instance"]) == ("A", 1, 0)][0]]["sha256"] = hashlib.sha256(unparse).hexdigest()
        r = sc(m2)
        expect("unparseable not counted as CHECKED", (r["counts"]["checked"], "UNPARSEABLE" in {x["result"] for x in r["records"]}), (53, True))
        m3 = full_manifest()
        m3["slots"][0]["sha256"] = "0" * 64
        r = sc(m3)
        expect("Q1 UNKNOWN on integrity failure, P1 not counted", (r["Q1"].split()[0], verdict_lines(r)[0][-2].endswith("of 2 as registered")), ("UNKNOWN", True))
    print(f"  {len(fails)} failure(s)")
    return not fails


def main(argv):
    global SABOTAGE
    SABOTAGE = "--sabotage" in argv
    if "--selftest" in argv:
        ok = selftest()
        print("SCORER SELFTEST " + ("PASS" if ok else "FAIL"))
        return 0 if ok else 1
    if SABOTAGE:
        print("REFUSED --sabotage is only for --selftest")
        return 2
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    raw = pathlib.Path(args[0]).read_bytes()
    try:
        r = score(json.loads(raw, object_pairs_hook=no_duplicate_keys), ROOT, raw)  # default_verifier: GitHub runs
    except (ManifestInvalid, ValueError) as e:
        print(f"MANIFEST_INVALID {e}")
        return 2
    except rcpt.ReceiptInvalid as e:
        print(f"PROVENANCE_INVALID {e}")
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
