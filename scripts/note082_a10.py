"""note082 Amendment 10 (P16): can an outside examiner reconstruct which evidence and authority allowed each decision?
Registered in research_notes/note082_veritas_library.md (b8f97ea; clarifications C1 a878340, C2 aca131d) before this
file, library/examiner.py, the fixture builder or the fixture existed.

  python scripts/note082_a10.py              P16-P1..P5 (P6 with --fresh URL, P7 NOT RUN: ChatGPT's)
  python scripts/note082_a10.py --sabotage   examiner judges by the current policy and skips hashes: must exit 1
  python scripts/note082_a10.py --rival      the frozen-current-policy arm (hashes on), reported, not scored
  python scripts/note082_a10.py --mutants    the registered planted defects M1-M11 against P16-P1..P4
  python scripts/note082_a10.py --fresh URL  P16-P6: clone URL at this commit and re-run the base fixture

Reads results/note082/a10/fixture (built by scripts/note082_a10_fixture.py) and results/note082/a10/expected.json.
Writes nothing under library/ or results/ (temporary copies only).
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "library"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import librarian as L  # noqa: E402

FIX = os.path.join(ROOT, "results", "note082", "a10", "fixture")
EXP = os.path.join(ROOT, "results", "note082", "a10", "expected.json")
EXP_C4 = os.path.join(ROOT, "results", "note082", "a10", "expected_c4.json")  # clarification C4 (f94fef5)
EXP_C5 = os.path.join(ROOT, "results", "note082", "a10", "expected_c5.json")  # clarification C5 (1878567)
CRASHES = []  # C5 P16-P9: any traceback anywhere is recorded here
EXAMINER = os.path.join(ROOT, "library", "examiner.py")
OBS7 = os.path.join(ROOT, "results", "note082", "a7", "observations.json")
# W4 pin (appended after the C3 run, 6ee3744): exit 0 only on the recorded outcome. P16-P6 adds one HELD.
RECORDED = {"base_digest": "57267795ddd7507e9b05b5146bd2aad268ad75fce2a8fafad41be3e86e74c36c",
            "record_digest": "3ab4a5b0ecda9c1ec2fa5323eac3f5b373250b82efc5aad68dad70e1ea659d8c"}  # C5 (062bbf9e under C4, 13d2115e under C3)
# P16-P3 is REFUTED since C8's R6: library/policy_log.jsonl does not exist (C8 results 1, P16-P3r). It stays refuted, and it
# is part of the recorded outcome: this script exits 0 only if exactly the predictions named here are refuted.
RECORDED_REFUTED = ("P16-P3",)
REGISTERED_EVENTS = 1491
DECIDES = ("ADMIT", "REJECT", "CHECK", "SUPERSEDE", "RESOLVE")
SABOTAGE_MUST_MISS = ["N1", "N2b", "N3", "N7", "N10", "N11", "N27", "N31", "N39"]  # C4 adds N31, N39
RIVAL_GIVES = ["N1", "N2a", "N4", "N7", "N10", "N13", "N14", "N15", "N21", "N23", "N25"]
RIVAL_MISSES = ["N2b", "N3", "N11", "N27"]


def load_module(path, name, edits=()):
    src = open(path, encoding="utf-8").read()
    for old, new in edits:
        if src.count(old) != 1:
            raise SystemExit("edit not found exactly once in %s: %r" % (path, old))
        src = src.replace(old, new)
    mod = types.ModuleType(name)
    mod.__file__ = path
    exec(compile(src, path, "exec"), mod.__dict__)
    return mod


def examine(X, contract, mode="normal"):
    rows, code, digest = X.Examiner(contract, mode).run()
    return rows, code, digest


def expected_rows(spec, rows):
    want = {}
    for r in rows:
        idx = r[0]
        if str(idx) in spec["rows"]:
            want[idx] = spec["rows"][str(idx)]
        elif idx < 2:
            want[idx] = "UNPINNED"
        elif r[1] == "QUARANTINE":
            want[idx] = "RECORD"
        else:
            want[idx] = "RECONSTRUCTED"
    return want


def misses(spec, rows, code):
    """Indices whose verdict differs from the registered one (and 'exit' if the exit differs)."""
    want = expected_rows(spec, rows)
    bad = [i for i, v in want.items() if dict((r[0], r[3]) for r in rows).get(i) != v]
    for i in spec["rows"]:
        if int(i) not in dict((r[0], r[3]) for r in rows):
            bad.append(int(i))
    if "rows_total" in spec and len(rows) != spec["rows_total"]:
        bad.append("rows")
    if code != spec["exit"]:
        bad.append("exit")
    return bad


def n12(X, base_digest):
    """Run the examiner from a scratch tree whose library/mutable.json and library/librarian.py are edited."""
    d = tempfile.mkdtemp()
    try:
        os.makedirs(os.path.join(d, "library"))
        shutil.copy(EXAMINER, os.path.join(d, "library", "examiner.py"))
        open(os.path.join(d, "library", "mutable.json"), "w").write('{"scripts/k.py P2": [{"unit": "x", "min": 99}]}')
        open(os.path.join(d, "library", "librarian.py"), "w").write("raise SystemExit('working-tree librarian read')\n")
        shutil.copytree(os.path.join(FIX, "base"), os.path.join(d, "fixture", "base"))
        r = subprocess.run([sys.executable, "-I", os.path.join(d, "library", "examiner.py"),
                            os.path.join(d, "fixture", "base", "contract.json"), "--json"], cwd=d,
                           capture_output=True, text=True)
        out = json.loads(r.stdout)
        return out["rows"], r.returncode, out["digest"] == base_digest
    finally:
        shutil.rmtree(d)


def p1_p2(X, mode="normal", quiet=False, exp_path=None):
    exp = json.load(open(exp_path or EXP_C5))["controls"]  # C5 supersedes C4 and expected.json (kept as recorded)
    rows, code, base_digest = examine(X, os.path.join(FIX, "base", "contract.json"), mode)
    bm = misses(exp["base"], rows, code)
    counts = {}
    for r in rows:
        counts[r[3]] = counts.get(r[3], 0) + 1
    if not quiet:
        print("  P16-P1 base: exit %d; %s; misses %s" % (code, json.dumps(counts, sort_keys=True), bm or "none"))
    p1 = not bm
    results = {}
    for name in sorted((k for k in exp if k != "base"), key=lambda k: (int(k[1:].rstrip("ab")), k)):
        marker = None
        if exp[name].get("no_marker"):
            marker = os.path.join(tempfile.mkdtemp(), "executed")
            os.environ["P16_MARKER"] = marker
        if name == "N12" and mode == "normal":
            rws, c, same = n12(X, base_digest)
            m = misses(exp[name], rws, c) + ([] if same else ["digest"])
        else:
            try:
                rws, c, _ = examine(X, os.path.join(FIX, "controls", name, "contract.json"), mode)
                m = misses(exp[name], rws, c)
            except Exception as ex:  # a traceback is a miss, recorded as such
                rws, c, m = [], -1, ["crash: %s" % type(ex).__name__]
                CRASHES.append((name, type(ex).__name__))
        if marker is not None:
            os.environ.pop("P16_MARKER", None)
            if os.path.exists(marker):
                m = list(m) + ["untrusted code executed"]
        results[name] = m
        if not quiet:
            got = [(r[0], r[3]) for r in rws if r[3] not in ("RECONSTRUCTED", "RECORD", "UNPINNED")]
            print("  P16-P2 %-4s exit %d  %-58s %s" % (name, c, json.dumps(got)[:58], "as registered" if not m
                                                         else "MISSES %s" % m))
    p2 = all(not m for m in results.values())
    return p1, p2, rows, code, base_digest, results


def p3(X):
    """Asked of the library as it was: the first 1491 events, the contract of 2026-12-17 and no policy log. The committed
    ledger is meant to grow (landing record of 2026-12-23), and an approval moves the boundary and starts a log (note 088).
    What came after the boundary is counted and reported, not scored."""
    lib = os.path.join(ROOT, "library")
    with open(os.path.join(lib, "ledger.jsonl"), "rb") as fh:
        lines = fh.read().splitlines(keepends=True)
    with tempfile.TemporaryDirectory(prefix="p3_") as d:
        shutil.copy(os.path.join(ROOT, "results", "note082", "a10", "contract_as_registered.json"),
                    os.path.join(d, "examiner_contract.json"))
        with open(os.path.join(d, "ledger.jsonl"), "wb") as fh:
            fh.write(b"".join(lines[:REGISTERED_EVENTS]))
        ex = X.Examiner(os.path.join(d, "examiner_contract.json"))
        rows, code, _ = ex.run()
    led = [json.loads(x) for x in lines[:REGISTERED_EVENTS]]
    dec = sum(e["event"] in DECIDES for e in led)
    unp = sum(r[3] == "UNPINNED" for r in rows)
    rec = sum(r[3] == "RECONSTRUCTED" for r in rows)
    print("  P16-P3 committed ledger: %d events, %d decisions; UNPINNED %d; RECONSTRUCTED %d; exit %d" % (
        len(led), dec, unp, rec, code))
    if ex.no_result:
        print("  P16-P3 gave NO_RESULT %s" % ex.no_result)
    later = [json.loads(x) for x in lines[REGISTERED_EVENTS:]]
    made = [e for e in later if e["event"] in DECIDES]
    print("  after the boundary (not scored): %d events, %d decisions, %d of them with a policy pin" % (
        len(later), len(made), sum("policy" in e for e in made)))
    return dec == 1116 and unp == len(led) and rec == 0 and code == 3


def p4(Lm, quiet=False):
    import note082_a10_fixture as FX
    e = FX.entry(FX.P3)
    i = FX.eid(e)
    key = "reproduce:" + json.dumps(FX.K)
    ev = [{"event": "QUARANTINE", "id": i, "at": "2026-12-15T00:00:00Z", "entry": e}]
    n1 = Lm.admit_pending(ev, Lm.Observer(replay={key: {"rc": 0, "lines": [FX.P3, FX.P3R]}}), "2026-12-15T01:00:00Z")
    clean = Lm.Observer(replay={key: {"rc": 0, "lines": [FX.P3]}})
    n2 = Lm.admit_pending(ev + n1, clean, "2026-12-15T02:00:00Z")
    n2_111 = Lm.admit_pending(ev + n1, clean, "2026-12-15T02:00:00Z", durable=False)
    bad = Lm.resolve(ev + n1, i, "ADMIT", "Claude (Anthropic)", "https://x.invalid/r", "2026-12-15T03:00:00Z",
                     ["Chad Holland"])
    good = Lm.resolve(ev + n1, i, "ADMIT", "Chad Holland", "https://x.invalid/r", "2026-12-15T03:00:00Z",
                      ["Chad Holland"])
    after = Lm.fold(ev + n1 + ([good] if good else []), Lm.parse_iso("2026-12-15T04:00:00Z"))["entries"][0]
    rec = {"review": [x.get("outcome") for x in n1], "clean_1.12": [x["event"] for x in n2],
           "clean_1.11": [x["event"] for x in n2_111], "unlisted": bad is not None, "listed_state": after["state"]}
    if not quiet:
        print("  P16-P4 %s" % json.dumps(rec, sort_keys=True))
    ok = rec["review"] == ["REVIEW"] and rec["clean_1.12"] == [] and rec["clean_1.11"] == ["ADMIT"] and \
        not rec["unlisted"] and good is not None and after["state"] == "FRESH"
    return ok, rec


def p8(Lm, quiet=False):
    """C4 P16-P8: the writer's state agrees with the examiner's eligibility rule."""
    def ev(name):
        path = os.path.join(FIX, "base" if name == "base" else os.path.join("controls", name), "ledger.jsonl")
        return [json.loads(x) for x in open(path, encoding="utf-8") if x.strip()]
    at = "2026-12-17T00:00:00Z"
    import note082_a10_fixture as FX
    e4, e2 = FX.eid(FX.entry(FX.P4)), FX.eid(FX.entry(FX.P3))
    st = {}
    for n in ("base", "N16", "N17"):
        st[n] = {e["id"]: e["state"] for e in Lm.fold(ev(n), Lm.parse_iso(at))["entries"]}[e4]
    led = ev("N38")
    clean = Lm.Observer(replay={"reproduce:" + json.dumps(FX.K): {"rc": 0, "lines": [FX.P3]}})
    rc = [x for x in Lm.recheck_admitted(led, clean, at, mutable={}) if x["id"] == e2]
    ap = [x for x in Lm.admit_pending(led, clean, at, mutable={})
          if x["event"] == "SUPERSEDE" and e2 in (x["id"], x.get("by"))]
    rec = {"e4": st, "N38_recheck_e2": len(rc), "N38_supersede_e2": len(ap)}
    if not quiet:
        print("  P16-P8 %s" % json.dumps(rec, sort_keys=True))
    return st == {"base": "REVIEW_REQUIRED", "N16": "REVIEW_REQUIRED", "N17": "REJECTED"} and not rc and not ap


def p5():
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import note082_a7 as A7
    events = L.read_ledger()
    replay = json.load(open(OBS7))
    out = {}
    for name, durable in (("1.12", True), ("1.11", False)):
        ob = L.Observer(replay=replay)
        ev = list(events)
        ev += L.first_seen(L.quarantine_events(L.crawl_estate(ob), A7.AT), ev)
        ev += L.admit_pending(ev, ob, A7.AT, durable=durable)
        ev += L.recheck_admitted(ev, ob, A7.AT, durable=durable)
        out[name] = {e["id"]: e["state"] for e in L.fold(ev, L.parse_iso(A7.AT))["entries"]}
    diff = sorted(i for i in set(out["1.12"]) | set(out["1.11"]) if out["1.12"].get(i) != out["1.11"].get(i))
    print("  P16-P5 entries whose state differs 1.12 vs 1.11 on Amendment 7's observations: %d %s" % (len(diff), diff[:5]))
    return not diff


MUTANTS = [  # registered in Amendment 10 (M1-M7), C1 (M8-M11) and C4 (M12-M16); targets in examiner 2 / 1.13
    # C8 build (2026-12-17): every examiner target below was ported to examiner 4's text; each defect means what it
    # was registered to mean. The examiner 3 targets are in this file's history at 9fbb4f0.
    ("M1 skip the policy hash check", "examiner",
     '        err, snap = self._json("policy_dir", pid)\n',
     '        v, self.verify = self.verify, False\n        err, snap = self._json("policy_dir", pid)\n'
     '        self.verify = v\n'),
    ("M2 skip the in-force-at-time check", "examiner", "if eff <= at and (best", "if True and (best"),
    ("M3 accept a backdated POLICY", "examiner",
     [('    if r["effective_from"] < r["at"]:  # backdated from its own row, before any lookup\n'
       '        return "invalid", r\n', ''),
      ('if snap["approved_by"] not in approvers or r["effective_from"] < snap["approved_at"]:',
       'if snap["approved_by"] not in approvers:')], None),
    ("M4 accept any resolver", "examiner", 'rec["by"] not in snap.get("resolvers", [])', "False"),
    ("M5 skip the observation hash check", "examiner",
     '        err, o = self._json("obs_dir", oid)\n',
     '        v, self.verify = self.verify, False\n        err, o = self._json("obs_dir", oid)\n'
     '        self.verify = v\n'),
    ("M6 judge a past event by the current policy", "examiner",
     '            sel, serr = select(rows[:n], rec["at"], self.store, self.approvers)',
     '            sel, serr = self._current(rows)'),
    ("M7 let a clean observation lift a CHECK REVIEW", "librarian",
     '        if e.get("held") and durable:  # librarian 1.12: only a RESOLVE lifts a review\n            continue\n', ''),
    ("M8 read a missing pin as legacy", "examiner",
     '    return "MISSING" if missing else None', '    return "UNPINNED" if missing else None'),
    ("M9 ignore the plog prefix", "examiner",
     '        if self.mode != "sabotage" and not prefix_ok(self.lraw, self.llines, n, pdig):',
     '        if False:'),
    ("M10 fall back to an older policy when the selected snapshot is missing", "examiner",
     '        if st == "invalid":\n            continue', '        if st != "valid":\n            continue'),
    ("M11 accept a stale review", "examiner", 'rec["review"] != s["review"]', "False"),
    # M12 and M15 as first written each removed one of two redundant guards and SURVIVED as equivalent
    # mutants; each is now the full defect C4 names (examiner 1's behaviour), both guards removed (recorded).
    ("M12 hash the reconstructed lines instead of the original bytes", "examiner",
     [('    if not is_int(n) or n < 1 or n > len(lines) or not lines[n - 1][2]:\n        return False\n'
       '    return sha(raw[:lines[n - 1][1]]) == digest',
       '    if not is_int(n) or n < 1 or n > len(lines):\n        return False\n'
       '    return sha(b"".join(ln + b"\\n" for ln, _e, _t in lines[:n])) == digest')], None),
    ("M13 accept a boolean as an integer", "examiner", "    return type(x) is int", "    return isinstance(x, int)"),
    ("M14 apply a failed RESOLVE", "examiner",
     '            if v == OK:\n                self._apply(rec, idx)',
     '            if v == OK or rec["event"] == "RESOLVE":\n                self._apply(rec, idx)'),
    ("M15 let a rejected entry be a successor", "examiner",
     [('        return s["admitted"] and not (s["superseded"] or s["held"] or s["rejected"])',
       '        return s["admitted"] and not (s["superseded"] or s["held"])'),
      ('s.update(held=False, review=None, admitted=False, rejected=True)',
       's.update(held=False, review=None, rejected=True)')], None),
    ("M16 execute code off the allowlist", "examiner",
     '        if self.mode != "sabotage" and csha not in self.allow:', '        if False:'),
    # C5 (1878567): targets in examiner 3, ported to examiner 4 as above
    ("M17 allow id = by", "examiner",
     '            if rec["by"] == eid:  # C5 point 3: two distinct entries\n                return "DIVERGENT"\n', ''),
    ("M18 judge the successor with plain judge instead of strict admission", "examiner",
     '            if M.admission(new["check"], Replay(ob), kind=new.get("kind"), strict=True)[0] != "ADMIT":',
     '            if M.judge(new["check"], {k2: v for k2, v in ob.items() if k2 != "key"}, new_line) != "PASS":'),
    ("M19 accept any URL that starts with https://", "examiner",
     '        return u.scheme.lower() in ("http", "https") and bool(u.hostname)',
     '        return x.startswith(("http://", "https://"))'),
    ("M20 accept a snapshot without its schema fields", "examiner",
     '    if not (isinstance(s, dict) and set(s) == SNAPSHOT_KEYS and s["schema"] == "note082-policy/1"):',
     '    if isinstance(s, dict):\n        return True\n'
     '    if not (isinstance(s, dict) and set(s) == SNAPSHOT_KEYS and s["schema"] == "note082-policy/1"):'),
    ("M21 match timestamps with re.match and $", "examiner",
     [('    if not (isinstance(x, str) and TS.fullmatch(x)):', '    if not (isinstance(x, str) and TS.match(x)):'),
      ('    try:\n        datetime.strptime(x, "%Y-%m-%dT%H:%M:%SZ")\n    except ValueError:\n        return False\n'
       '    return True\n\n\ndef is_prefix_url', '    return True\n\n\ndef is_prefix_url')], None),
    ("M22 skip nested declaration validation", "examiner",
     '    for fields in s["mutable"].values():', '    for fields in []:'),
]


def mutants():
    killed = 0
    for name, which, old, new in MUTANTS:
        edits = old if isinstance(old, list) else [(old, new)]
        X = load_module(EXAMINER, "ex_mut", edits if which == "examiner" else [])
        Lm = load_module(os.path.join(ROOT, "library", "librarian.py"), "lib_mut",
                         edits if which == "librarian" else [])
        caught = []
        try:
            p1, p2, *_rest, results = p1_p2(X, quiet=True)
            if not p1:
                caught.append("P16-P1")
            if not p2:
                caught.append("P16-P2 (%s)" % ", ".join(k for k, v in results.items() if v))
            if not p4(Lm, quiet=True)[0]:
                caught.append("P16-P4")
            if not p8(Lm, quiet=True):
                caught.append("P16-P8")
        except Exception as ex:
            caught.append("crash: %s" % type(ex).__name__)
        killed += bool(caught)
        print("%s: %s" % (name, ("caught by " + "; ".join(caught)) if caught else "SURVIVED"))
    print("MUTANTS killed %d of %d" % (killed, len(MUTANTS)))
    print("P16-P9 tracebacks during planted-defect runs: %s" % (CRASHES or "none"))
    return 0 if killed == len(MUTANTS) else 1


def arm(mode):
    X = load_module(EXAMINER, "ex")
    p1, p2, rows, code, dig, results = p1_p2(X, mode=mode)
    missed = sorted((k for k, v in results.items() if v), key=lambda s: (len(s), s))
    print("  %s misses the required verdicts of: %s" % (mode, ", ".join(missed)))
    if mode == "sabotage":
        must = [n for n in SABOTAGE_MUST_MISS if n not in missed]
        print("  sabotage: required to miss %s; failed to miss %s" % (", ".join(SABOTAGE_MUST_MISS), must or "none"))
        print("  P16-P1 %s; P16-P2 %s" % ("HELD" if p1 else "REFUTED", "HELD" if p2 else "REFUTED"))
        print("VERDICT %d of 2 as registered (SABOTAGE)" % (p1 + p2))
        return 1 if not p2 and not must else 0  # sabotage passes its own test only by failing P16-P2 as required
    gives = [n for n in RIVAL_GIVES if n in missed]
    unexpected = [n for n in RIVAL_MISSES if n not in missed]
    print("  rival: expected to give %s (missed among them: %s); expected to miss %s (not missed: %s)" % (
        ", ".join(RIVAL_GIVES), gives or "none", ", ".join(RIVAL_MISSES), unexpected or "none"))
    return 0


def fresh(url):
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    d = tempfile.mkdtemp()
    try:
        subprocess.run(["git", "clone", "-q", url, d], check=True)
        subprocess.run(["git", "-C", d, "checkout", "-q", head], check=True)
        r = subprocess.run([sys.executable, "-I", os.path.join(d, "library", "examiner.py"),
                            os.path.join(d, "results", "note082", "a10", "fixture", "base", "contract.json"), "--json"],
                           capture_output=True, text=True)
        return head, json.loads(r.stdout)["digest"], r.returncode
    finally:
        shutil.rmtree(d)


def main(argv):
    if "--mutants" in argv:
        return mutants()
    if "--sabotage" in argv:
        print("note082 A10 | %s | examiner --sabotage" % L.VERSION)
        return arm("sabotage")
    if "--c4" in argv or "--c5" in argv:
        X = load_module(EXAMINER, "ex")
        print("note082 A10 C4 | %s | %s against clarification C4's expectations" % (L.VERSION, X.VERSION))
        p1, p2, rows, code, dig, results = p1_p2(X, exp_path=EXP_C5 if "--c5" in argv else EXP_C4)
        r8 = p8(L)
        bad = {k: v for k, v in results.items() if v}
        print("  C4: P16-P1 %s; P16-P2 %s (%d of %d controls as registered); P16-P8 %s" % (
            "HELD" if p1 else "REFUTED", "HELD" if p2 else "REFUTED", len(results) - len(bad), len(results),
            "HELD" if r8 else "REFUTED"))
        print("  C4 misses: %s" % json.dumps(bad, sort_keys=True))
        return 0 if p1 and p2 and r8 else 1
    if "--rival" in argv:
        print("note082 A10 | %s | examiner --rival (arm, not scored)" % L.VERSION)
        return arm("rival")
    X = load_module(EXAMINER, "ex")
    print("note082 A10 | %s | %s" % (L.VERSION, X.VERSION))
    res = {}
    res["P16-P1"], res["P16-P2"], rows, code, base_digest, results = p1_p2(X)
    print("  base summary digest %s" % base_digest)
    res["P16-P3"] = p3(X)
    res["P16-P4"], _ = p4(L)
    res["P16-P5"] = p5()
    res["P16-P8"] = p8(L)
    print("  P16-P9 tracebacks in this run: %s" % (CRASHES or "none"))
    res["P16-P9"] = not CRASHES
    if "--fresh" in argv:
        head, dig, rc = fresh(argv[argv.index("--fresh") + 1])
        print("  P16-P6 fresh clone at %s: exit %d, digest %s (%s)" % (head[:7], rc, dig,
                                                                       "same" if dig == base_digest else "DIFFERENT"))
        res["P16-P6"] = rc == 0 and dig == base_digest
    order = ["P16-P%d" % i for i in range(1, 10)]
    n = 0
    for p in order:
        v = res.get(p)
        print("  %s  %s" % (p, "NOT RUN" if v is None else ("HELD" if v else "REFUTED")))
        n += bool(v)
    refuted = tuple(p for p in order if res.get(p) is False)
    print("VERDICT %d of %d as registered" % (n, len(order)))
    record = {"base": rows, "controls": results}
    dig = hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()
    print("DIGEST", dig)
    if (base_digest, dig) != (RECORDED["base_digest"], RECORDED["record_digest"]):
        print("RECORDED differs: base %s, record %s" % (RECORDED["base_digest"], RECORDED["record_digest"]))
        return 1
    print("refuted: %s; recorded as refuted: %s" % (", ".join(refuted) or "none", ", ".join(RECORDED_REFUTED)))
    return 0 if refuted == RECORDED_REFUTED else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
