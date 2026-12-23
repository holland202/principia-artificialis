"""note082 Amendment 10 (P16), clarifications C9 to C9.4: run an examiner on the registered controls S36 to S39e.

Registered before this file existed: C9 (e7f258d), C9.1 (5765205), C9.2 (3d2e805), C9.3 (4b954f5) and C9.4 (3c3cfa9),
reviewed by ChatGPT (OpenAI) in library/chatgpt/035 to /038. The controls scored are those of C9.1 except its S39c,
which C9.2 replaced, plus C9.2's S39c and S39d and C9.3's S39e: eleven. C9.5's S40 and S41, registered before the
repair but read by nobody except their author, are scored apart as P16-P16.

  python scripts/note082_a10_c9_run.py                   the control half of P16-P14 on library/examiner.py
  python scripts/note082_a10_c9_run.py --examiner PATH   the same against another examiner file
  python scripts/note082_a10_c9_run.py --p15             P16-P15: the examiner before repair must miss S36 and S38
  python scripts/note082_a10_c9_run.py --sabotage        the examiner's --sabotage switch: must fail
  python scripts/note082_a10_c9_run.py --mutants         planted defects M39-M49 against the controls they name

P16-P14 also needs scripts/note082_a10_c8_run.py (P16-P10, P16-P12, M23-M38) and note082_a10_c94.py --check.
Fixtures, process isolation and comparison are the C8 runner's, imported unchanged.
"""
import json
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import note082_a10_c8_run as R  # noqa: E402

C9 = os.path.join(ROOT, "results", "note082", "a10", "c9")
PINNED = {"c9_1.json": "4c48ffc5e6db6b417bfa92b3ed394fc8368c9603da79cd1c2ac490e46b3d41cc",
          "c9_2.json": "35507b910d903f22c15e2322edf066f4ca1380a54bf7ec23b4190288b35d2c6b",
          "c9_3.json": "bc1fb72da3b649f10b06dd0010f499eeb0b518c1ef65b08c41e362db0a7e0c2e"}
APART = "c9_5.json", "7bf5ad956d9165732a6111c7c01279ef1efa809a4b19ea29ddf4bb51394f9802"  # C9.5: P16-P16, scored apart
REPLACED = {("c9_1.json", "S39c")}  # C9.2 withdrew this expectation
P15_NAMED = ("S36", "S38")
COUNT = "                max_n = max(max_n, verified_n)\n"
KEEP = "            verified = None if late else n  # C9.5 (b): an impossible prefix never counts, whatever the verdict below\n"
JUDGED = "            return self._judge(rec, idx, max_n, n, late), verified\n"
RANGE = ('        if not 0 <= c["boundary"]["lines"] <= len(frame(out[0])):  # C9 R8, before the policy log is asked for (C9.5 a)\n'
         '            raise NoResult("contract")\n')
LOG = '        out.append(self._file("policy_log"))\n'
FIRST = '        first = self.entries.setdefault(rec["id"], rec["entry"])\n'
SAME = '            return "RECORD" if canonical(first) == canonical(rec["entry"]) else "IDENTITY_CONFLICT"\n'
# (id, the controls its registered text names, source edits of library/examiner.py, examiner 5); "-b" is a second form of the
# same defect. Killed means: every control it names misses, and none by a crash.
MUTANTS = [
    ("M39", ["S36", "S37"], [(RANGE, "")]),
    ("M40", ["S38", "S38b"], [(SAME, '            return "RECORD"\n')]),
    ("M41", ["S38c"], [(FIRST, '        if rec["id"] in self.entries:\n            return "IDENTITY_CONFLICT"\n' + FIRST)]),
    ("M42", ["S39"], [('                return "TAMPERED", None\n', '                return "TAMPERED", n\n')]),
    ("M43", ["S38t"], [('                if v != "RECORD":\n', '                if v == "ERROR":\n')]),
    ("M44", ["S39d"], [(COUNT, "                pass\n")]),
    ("M44-b", ["S39d"], [(COUNT, "                max_n = max(max_n, min(verified_n, 1))\n")]),
    ("M45", ["S39c"], [('            late = self.mode == "normal" and self.later_row(n, rec["at"])\n', "            late = False\n")]),
    ("M46", ["S39c"], [(KEEP, "            verified = n\n")]),
    ("M47", ["S39e"], [('r["at"] > at', 'r["at"] >= at')]),
    ("M48", ["S40"], [(RANGE + LOG, LOG + RANGE)]),
    ("M49", ["S41"], [(KEEP + JUDGED, "            verified = n\n            v = self._judge(rec, idx, max_n, n, late)\n"
                                      '            return v, None if late and v == "RETROACTIVE" else n\n')]),
]
RECORDED = "5f64bea17144c1e9e68cc0b34ba9f92c3f3ec3df2be18d825dd2a7b3952cb963"  # W4 pin of the run after repair


def pinned(fn, want):
    with open(os.path.join(C9, fn), "rb") as fh:
        b = fh.read()
    if R.sha(b) != want:
        raise SystemExit("REGISTERED INPUT CHANGED: %s %s" % (fn, R.sha(b)))
    return [c for c in json.loads(b)["semantic_controls"] if (fn, c["id"]) not in REPLACED]


def load():
    """(the eleven reviewed controls, C9.5's two)"""
    out = [c for fn, want in sorted(PINNED.items()) for c in pinned(fn, want)]
    apart = pinned(*APART)
    ids = [c["id"] for c in out + apart]
    if len(out) != 11 or len(apart) != 2 or len(set(ids)) != 13:
        raise SystemExit("expected eleven controls and two apart, all different, found %s" % ids)
    return sorted(out, key=lambda c: c["id"]), apart


def run(controls, examiner, flags=(), only=None):
    """{control: (differences from the registered rows and exit, the observation)}"""
    out = {}
    for c in controls:
        if only is None or c["id"] in only:
            _, obs = R.run_one((c["id"], c["fixture"], examiner, list(flags)))
            out[c["id"]] = (R.compare(c["B"], obs), obs)
    return out


def digest(res):
    canon = {k: [bad, o.get("exit"), o.get("no_result"), o.get("rows")] for k, (bad, o) in sorted(res.items())}
    return R.sha(json.dumps(canon, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode())


def run_mutants(controls):
    d, killed, variants = tempfile.mkdtemp(prefix="c9m_"), {}, 0
    try:
        for mid, named, edits in MUTANTS:
            path = os.path.join(d, "examiner_%s.py" % mid.replace("-", "_"))
            R.mutate(edits, path)
            res = run(controls, path, only=set(named))
            if set(res) != set(named):
                raise SystemExit("%s names a control that does not exist: %s" % (mid, named))
            caught = sorted(k for k, (bad, _o) in res.items() if bad)
            crashed = sorted(k for k, (_b, o) in res.items() if "traceback" in o or "error" in o)
            ok = caught == sorted(named) and not crashed
            variants += 1
            base = mid.split("-")[0]
            killed[base] = killed.get(base, True) and ok
            print("  %-6s %-8s by %s of the controls it names (%s)%s" % (
                mid, "KILLED" if ok else "SURVIVED", ", ".join(caught) or "none", ", ".join(named),
                "; CRASHED on " + ", ".join(crashed) if crashed else ""))
    finally:
        shutil.rmtree(d, ignore_errors=True)
    print("planted defects killed %d of %d (%d variants)" % (sum(killed.values()), len(killed), variants))
    return bool(killed) and all(killed.values())


def main(argv):
    reviewed, apart = load()
    controls = reviewed + apart
    examiner = os.path.abspath(argv[argv.index("--examiner") + 1]) if "--examiner" in argv else R.EXAMINER
    if "--mutants" in argv:
        return 0 if run_mutants(controls) else 1
    flags = ["--sabotage"] if "--sabotage" in argv else []
    label = "examiner %s%s" % (os.path.relpath(examiner, ROOT), " --sabotage" if flags else "")
    print("note082 A10 C9 run | %s | c9_1 %s c9_2 %s c9_3 %s" % ((label,) + tuple(v[:12] for _k, v in sorted(PINNED.items()))))
    res = run(controls, examiner, flags)
    alone = {c["id"] for c in apart}
    missed = [k for k, (bad, _o) in res.items() if bad and k not in alone]
    missed_apart = [k for k, (bad, _o) in res.items() if bad and k in alone]
    for k, (bad, o) in res.items():
        shown = "NO_RESULT %s" % o["no_result"] if "no_result" in o else "exit %s" % o.get("exit")
        print("  %-6s %-5s %s%s" % (k, "MISS" if bad else "meets", shown, ": " + "; ".join(bad)[:260] if bad else ""))
    print("controls met: %d of %d; C9.5's, apart: %d of %d"
          % (len(reviewed) - len(missed), len(reviewed), len(apart) - len(missed_apart), len(apart)))
    dg = digest(res)
    if flags:
        print("SABOTAGE: the controls %s" % ("fail (as required)" if missed else "are MET (sabotage is vacuous)"))
        print("DIGEST %s" % dg)
        return 1 if missed else 0
    if "--p15" in argv:
        held = all(k in missed for k in P15_NAMED)
        print("P16-P15 the examiner before repair does not meet %s: %s" % (" or ".join(P15_NAMED), "HELD" if held else "REFUTED"))
        print("DIGEST %s" % dg)
        return 0 if held else 1
    print("P16-P14, controls: %s" % ("HELD" if not missed else "REFUTED"))
    print("P16-P16, controls: %s" % ("HELD" if not missed_apart else "REFUTED"))
    print("DIGEST %s" % dg)
    if RECORDED is not None:
        return 0 if dg == RECORDED else 1
    return 0 if not missed + missed_apart else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
