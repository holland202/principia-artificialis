"""note082 Amendment 9 (P15): librarian 1.11's strict class, closing the four gaps ChatGPT found in 1.10
(library/chatgpt/018). Registered in research_notes/note082_veritas_library.md (commit 2c3b0b9) before this
file existed.

  python scripts/note082_a9.py              P15-P1..P7 (constructed cases, Amendment 7's recorded observations
                                            (seen), old replays)
  python scripts/note082_a9.py --selftest   constructed cases only (P15-P1..P4; deterministic, for CI)
  --sabotage                                 strict=False (librarian 1.10): must exit 1
  python scripts/note082_a9.py --mutants    the registered planted defects M1-M7 against P15-P1..P4
  python scripts/note082_a9.py --attack [librarian.py]   W5 attack cases found after the run (self-tested,
                                            not scored); optionally against another librarian source

Writes nothing under library/.
"""
import hashlib
import json
import os
import subprocess
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "library"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import librarian as L0  # noqa: E402
import note082_a7 as A7  # noqa: E402

OBS = os.path.join(ROOT, "results", "note082", "a7", "observations.json")
AT = A7.AT
BASE_LINES = 1491
K = ["python", "scripts/k.py"]
U = ["python", "scripts/u.py"]
DECL = {"scripts/k.py P2": [{"unit": "repos", "min": 1, "at": 0}, {"unit": "files", "min": 1, "at": 0}]}
N058 = A7.N058
DIGESTS = {"note082_a7.py --selftest": "3b9d79fa0e6283df278810187e890720353d9b44b6e7314f88b170e04ea14732",
           "note082_a7.py --selftest --sabotage": "3e1c378e9a8fbd5b5b5e405736385d505a326ad5057bbc4b21950e2709c4c620",
           "note082_a8.py --selftest": "593f3528fc84930f2cc1cb24f7631e30b81ee07366b01138ea0781a84dacecd2",
           "note082_a8.py --selftest --sabotage": "85c4ba798edd0bb69e583c0e6592f02f370e38b15dbd1ab7997b58845ad31697",
           "note082_a8.py": "aa3f941cd279ea3730f5fa13fe125eeb6ac2e9d59bb31f46cca99da263660de9"}

G1 = "P2: CONFIRMED -- x (13 repos, 559 files)"
G1D = "P2: CONFIRMED -- x (14 repos, 602 files)"
R = "P2: REFUTED -- x (13 repos, 559 files)"
C = "P2: CONFIRMED -- x (13 repos, 559 files; minimum 10 repos)"
MINUS = "−"
H = [  # case, expected, printed, registered 1.11 class
    ("h1", G1, [G1, R], "REVIEW_REQUIRED"),
    ("h2", G1, [G1, G1], "REVIEW_REQUIRED"),
    ("h3", G1, [G1D, R], "REVIEW_REQUIRED"),
    ("h4", "P2: CONFIRMED -- x (-13 repos, 559 files)", ["P2: CONFIRMED -- x (-14 repos, 559 files)"], "REVIEW_REQUIRED"),
    ("h5", C, ["P2: CONFIRMED -- x (13 repos, 559 files; minimum 100 repos)"], "REVIEW_REQUIRED"),
    ("h6", C, ["P2: CONFIRMED -- x (14 repos, 602 files; minimum 10 repos)"], "DRIFTED"),
    ("h7", "P2: CONFIRMED -- x (%s13 repos, 559 files)" % MINUS, ["P2: CONFIRMED -- x (%s14 repos, 559 files)" % MINUS],
     "REVIEW_REQUIRED"),
    ("h8", G1, ["P2: CONFIRMED -- x (13.5 repos, 559 files)"], "REVIEW_REQUIRED"),
    ("h9", "P2: CONFIRMED -- x (13 repos, 1,234 files)", ["P2: CONFIRMED -- x (13 repos, 1,299 files)"], "REVIEW_REQUIRED"),
    ("h10", G1, [G1D, "P3: CONFIRMED -- other (1 repos)"], "DRIFTED"),
]
# W4 pin (appended after the run, commit 77af733's outputs): the harness exits 0 only on the recorded outcome.
RECORDED = {"--selftest": (4, "688bcae5b474f5775db62f1090af27244cdbb9e8d093edaf940c3c66bc4bd532"),
            "full": (7, "1610b388ee04be487288085daf08e2eb4a8d198d5234ab10e209f0e27f41b955")}
RIVAL_18 = {"h1": "PASS", "h2": "PASS"}  # registered: every other case FAILED under 1.8


def cls(L, strict, kind, cmd, exp, obs, decl=DECL):
    return L.strict_class(kind, cmd, exp, obs, decl) if strict else L.guard_class(kind, cmd, exp, obs, decl)


def p1(L, strict, quiet=False):
    got = {}
    for c, exp, lines, want in H:
        obs = {"rc": 0, "lines": lines}
        g = cls(L, strict, "finding", K, exp, obs)
        old = L.guard_class("finding", K, exp, obs, DECL)
        r18 = "PASS" if L.judge({"type": "reproduce"}, obs, exp) == "PASS" else "FAILED"
        got[c] = g
        if not quiet:
            print("  P15-P1 %-3s %-15s (registered %-15s | 1.10 %-15s | rival 1.8 %s)" % (c, g, want, old, r18))
    rival = {c: ("PASS" if L.judge({"type": "reproduce"}, {"rc": 0, "lines": ln}, e) == "PASS" else "FAILED")
             for c, e, ln, _ in H}
    rival_ok = all(rival[c] == RIVAL_18.get(c, "FAILED") for c in rival)
    if not quiet:
        print("  rival 1.8 (arm, not scored): %s registered expectation" % ("matches" if rival_ok else "DIFFERS FROM"))
    return all(got[c] == w for c, _, _, w in H), got, rival


def p2(L, strict, quiet=False):
    import note082_a8 as A8
    got = {}
    for c, kind, cmd, exp, obs, want in A8.GUARD_CASES:
        got[c] = cls(L, strict, kind, cmd, exp, obs, A8.DECL)
        if not quiet:
            print("  P15-P2 %-3s %-15s (registered A8 %s)" % (c, got[c], want))
    return all(got[c] == w for c, _, _, _, _, w in A8.GUARD_CASES), got


def ent(cmd, line, ref):
    claim = "Running %s prints “%s”." % (cmd[1], line)
    return {"kind": "finding", "claim": claim, "title": line[:40],
            "source": {"url": "https://example.invalid/" + ref, "ref": ref},
            "check": {"type": "reproduce", "cmd": cmd, "expect_line": line}}


def qv(e, at):
    return {"event": "QUARANTINE", "id": L0.entry_id(e["kind"], e["source"]["ref"], e["claim"]), "at": at, "entry": e}


def p3(L, strict, quiet=False):
    def run(old, new, printed):
        ev = []
        if old is not None:
            ev += [qv(old, "2026-12-15T00:00:00Z"), {"event": "ADMIT", "id": qv(old, "")["id"], "at": "2026-12-15T00:00:01Z"}]
        ev.append(qv(new, "2026-12-15T01:00:00Z"))
        ob = L.Observer(replay={A7.key(new["check"]["cmd"]): {"rc": 0, "lines": printed}})
        n1 = L.admit_pending(ev, ob, "2026-12-15T02:00:00Z", mutable=DECL, strict=strict)
        n2 = L.admit_pending(ev + n1, ob, "2026-12-15T03:00:00Z", mutable=DECL, strict=strict)
        st = {e["id"]: e["state"] for e in L.fold(ev + n1, L.parse_iso(AT), durable=False)["entries"]}
        cnt = lambda ns, k, o=None: sum(n["event"] == k and (o is None or n.get("outcome") == o) for n in ns)
        return {"admit": cnt(n1, "ADMIT"), "supersede": cnt(n1, "SUPERSEDE"), "review": cnt(n1, "CHECK", "REVIEW"),
                "new_state": st[qv(new, "")["id"]], "again": cnt(n2, "ADMIT") + cnt(n2, "SUPERSEDE")}
    out = {
        "a1": run(None, ent(K, G1, "rev-a"), [G1, R]),
        "a2": run(None, ent(K, G1, "rev-a"), [G1]),
        "a3": run(ent(K, G1, "old-revision"), ent(K, G1D, "new-revision"), [G1D, R]),
        "a4": run(ent(K, G1, "old-revision"), ent(K, G1D, "new-revision"), [G1D]),
        "a5": run(ent(K, G1, "same-revision"), ent(K, G1D, "same-revision"), [G1D]),
        "a6": run(ent(K, C, "same-revision"), ent(K, "P2: CONFIRMED -- x (14 repos, 602 files; minimum 100 repos)",
                                                  "same-revision"),
                  ["P2: CONFIRMED -- x (14 repos, 602 files; minimum 100 repos)"]),
    }
    if not quiet:
        for k, v in out.items():
            print("  P15-P3 %s %s" % (k, json.dumps(v, sort_keys=True)))
    ok = (out["a1"]["admit"] == 0 and out["a1"]["review"] == 1 and out["a1"]["new_state"] == "QUARANTINE"
          and out["a2"]["admit"] == 1
          and (out["a3"]["admit"], out["a3"]["supersede"]) == (0, 0)
          and (out["a4"]["admit"], out["a4"]["supersede"]) == (1, 0)
          and (out["a5"]["admit"], out["a5"]["supersede"]) == (1, 1)
          and (out["a6"]["admit"], out["a6"]["supersede"]) == (1, 0)
          and all(out[k]["again"] == 0 for k in ("a2", "a4", "a5", "a6")))
    return ok, out


def p4(L, strict, quiet=False):
    e = ent(K, G1, "rev-a")
    base = [qv(e, "2026-12-15T00:00:00Z"), {"event": "ADMIT", "id": qv(e, "")["id"], "at": "2026-12-15T00:00:01Z"}]
    out = {}
    for name, lines in (("dup", [G1, G1]), ("exact", [G1]), ("drift", [G1D])):
        ob = L.Observer(replay={A7.key(K): {"rc": 0, "lines": lines}})
        n = L.recheck_admitted(base, ob, "2026-12-15T06:00:00Z", mutable=DECL, strict=strict)
        out[name] = (n[0]["outcome"], L.fold(base + n, L.parse_iso(AT))["entries"][0]["state"])
    if not quiet:
        print("  P15-P4 %s" % json.dumps(out, sort_keys=True))
    return out["dup"] == ("REVIEW", "REVIEW_REQUIRED") and out["exact"][0] == "PASS" and out["drift"][0] == "DRIFT", out


def constructed(L, strict, quiet=False):
    res, record = {}, {}
    res["P15-P1"], record["class"], record["rival_18"] = p1(L, strict, quiet)
    res["P15-P2"], record["a8_cases"] = p2(L, strict, quiet)
    res["P15-P3"], record["admission"] = p3(L, strict, quiet)
    res["P15-P4"], record["recheck"] = p4(L, strict, quiet)
    return res, record


MUTANTS = [  # registered in Amendment 9: (name, old text, new text)
    ("M1 drop the one-line-per-id check from the class", "    if len(same) > 1:\n", "    if len(same) > 99:\n"),
    ("M2 drop it from admission only", "len(same_id_lines(obs, m.group(1))) != 1", "len(same_id_lines(obs, m.group(1))) < 1"),
    ("M3 accept a sign", r'_TYPED = re.compile(r"(?<![^\s(\[])', r'_TYPED = re.compile(r"(?<![^\s(\[+\-' + "−" + "])"),
    ("M4 accept decimals", r'([0-9]{1,18})(?![0-9])(\s+)', r'([0-9]{1,18})(?:\.[0-9]+)?(\s+)'),
    ("M5 mask every occurrence of a unit", "        if (unit, at) in spec:\n", "        if any(u == unit for u, _ in spec):\n"),
    ("M6 drop the source from the lineage key", "    if source:\n        src =", "    if False:\n        src ="),
    ("M7 let a digit run follow a comma", r'_TYPED = re.compile(r"(?<![^\s(\[])', r'_TYPED = re.compile(r"(?<![^\s(\[,])'),
]


def mutant_module(old, new):
    path = os.path.join(ROOT, "library", "librarian.py")
    src = open(path, encoding="utf-8").read()
    if src.count(old) != 1:
        raise SystemExit("mutant text not found exactly once: %r" % old)
    mod = types.ModuleType("librarian_mutant")
    mod.__file__ = path
    exec(compile(src.replace(old, new), path, "exec"), mod.__dict__)
    return mod


def mutants():
    killed = 0
    for name, old, new in MUTANTS:
        try:
            res, _ = constructed(mutant_module(old, new), True, quiet=True)
            caught = [p for p, v in res.items() if not v]
        except Exception as ex:  # a crash also flips the verdict; reported as such
            caught = ["crash: %s" % type(ex).__name__]
        killed += bool(caught)
        print("%s: %s" % (name, ("caught by " + ", ".join(caught)) if caught else "SURVIVED"))
    print("MUTANTS killed %d of %d" % (killed, len(MUTANTS)))
    return 0 if killed == len(MUTANTS) else 1


ATTACK = [  # W5, after the run (self-tested, not scored): case, printed line for expected G1, wanted class
    ("x1 a 4,301-digit count", "P2: CONFIRMED -- x (%s repos, 559 files)" % ("1" * 4301), "REVIEW_REQUIRED"),
    ("x2 Unicode digits", "P2: CONFIRMED -- x (\u0661\u0664 repos, 559 files)", "REVIEW_REQUIRED"),
    ("x3 a tab before the unit", "P2: CONFIRMED -- x (14\trepos, 559 files)", "REVIEW_REQUIRED"),
    ("x4 zero-padded count", "P2: CONFIRMED -- x (013 repos, 559 files)", "DRIFTED"),
]


def attack(path=None):
    """path: another librarian.py source to attack (e.g. the build as first run, from git show 5fb0cd4)."""
    L = L0
    if path:
        L = types.ModuleType("librarian_other")
        L.__file__ = path
        exec(compile(open(path, encoding="utf-8").read(), path, "exec"), L.__dict__)
    print("attack | %s | %s" % (L.VERSION, path or "library/librarian.py"))
    bad = 0
    for name, line, want in ATTACK:
        try:
            got = L.strict_class("finding", K, G1, {"rc": 0, "lines": [line]}, DECL)
        except Exception as ex:
            got = "EXCEPTION %s" % type(ex).__name__
        bad += got != want
        print("  ATTACK %-24s %-15s (wanted %s)" % (name, got, want))
    print("ATTACK %d of %d as wanted" % (len(ATTACK) - bad, len(ATTACK)))
    return 0 if not bad else 1


def pipeline(L, events, ob, mutable, strict):
    ev = list(events)
    ev += L.first_seen(L.quarantine_events(L.crawl_estate(ob), AT), ev)
    ev += L.admit_pending(ev, ob, AT, mutable=mutable, strict=strict)
    ev += L.recheck_admitted(ev, ob, AT, mutable=mutable, strict=strict)
    return ev, L.fold(ev, L.parse_iso(AT))


def main(argv):
    if "--mutants" in argv:
        return mutants()
    if "--attack" in argv:
        rest = [a for a in argv if a != "--attack"]
        return attack(rest[0] if rest else None)
    L = L0
    sabotage = "--sabotage" in argv
    strict = not sabotage
    print("note082 A9 | %s | strict %s%s" % (L.VERSION, "on" if strict else "off (1.10)", " (SABOTAGE)" if sabotage else ""))
    res, record = constructed(L, strict)
    if "--selftest" not in argv:
        # Deviation (2026-12-23): the ledger as registered is its first BASE_LINES events (append-only; A5-P2
        # compares those lines with the registered commits). Later growth is not part of this replay.
        events = L.read_ledger()[:BASE_LINES]
        with open(OBS, encoding="utf-8") as fh:
            replay = json.load(fh)
        decl = L.load_mutable()
        print("  declared: %s" % json.dumps(decl))
        ev, cat = pipeline(L, events, L.Observer(replay=replay), decl, strict)
        new = ev[len(events):]
        es = [e for e in cat["entries"] if L.finding_key(e) == N058 and e.get("admitted_at")]
        live = [e for e in es if not e.get("superseded_by")]
        sup = [n for n in new if n["event"] == "SUPERSEDE"]
        for e in sorted(es, key=lambda e: e["admitted_at"]):
            print("  P15-P5 note058 P2 %s %-16s %s" % (e["id"], e["state"], e["check"]["expect_line"][-22:]))
        print("  P15-P5 SUPERSEDE events: %d" % len(sup))
        res["P15-P5"] = len(live) == 1 and live[0]["state"] == "FRESH" and len(sup) == 3 and \
            sum(e["state"] == "SUPERSEDED" for e in es) == 3
        ev10, cat10 = pipeline(L, events, L.Observer(replay=replay), decl, False)
        s11 = {e["id"]: e["state"] for e in cat["entries"]}
        s10 = {e["id"]: e["state"] for e in cat10["entries"]}
        diff = sorted(i for i in set(s11) | set(s10) if s11.get(i) != s10.get(i))
        print("  P15-P6 entries whose state differs 1.11 vs 1.10: %d %s" % (
            len(diff), [(i, s10.get(i), s11.get(i)) for i in diff[:8]]))
        res["P15-P6"] = not diff
        oks = [len(events) == BASE_LINES and ev[:BASE_LINES] == events]
        print("  P15-P7 ledger: %d committed events, simulated ledger begins with them: %s" % (len(events), oks[0]))
        for args, want in ((["note082_reference.py"], 0), (["note082_reference.py", "--set", "a1"], 0),
                           (["note082_a4.py"], 0), (["note082_a5.py"], 0), (["note082_a6.py", "--selftest"], 0),
                           (["note082_reference.py", "--sabotage"], 1),
                           (["note082_reference.py", "--set", "a1", "--sabotage"], 1),
                           (["note082_a4.py", "--sabotage"], 1), (["note082_a5.py", "--sabotage"], 1),
                           (["note082_a6.py", "--selftest", "--sabotage"], 1)):
            r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", args[0])] + args[1:], cwd=ROOT,
                               capture_output=True, text=True)
            oks.append(r.returncode == want)
            print("  P15-P7 %-42s exit %d (want %d)" % (" ".join(args), r.returncode, want))
        for flags, dig in DIGESTS.items():
            parts = flags.split()
            r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", parts[0])] + parts[1:], cwd=ROOT,
                               capture_output=True, text=True)
            got = [ln.split()[1] for ln in r.stdout.splitlines() if ln.startswith("DIGEST")]
            oks.append(got == [dig])
            print("  P15-P7 %-38s digest %s" % (flags, "as recorded" if got == [dig] else "CHANGED " + str(got)))
        res["P15-P7"] = all(oks)
        record["real"] = {"states": {e["id"]: e["state"] for e in es}, "supersede": len(sup), "collateral": diff}
    order = ["P15-P%d" % i for i in range(1, 8)]
    n = 0
    for p in order:
        v = res.get(p)
        print("  %s  %s" % (p, "NOT RUN" if v is None else ("HELD" if v else "REFUTED")))
        n += bool(v)
    ran = sum(res.get(p) is not None for p in order)
    print("VERDICT %d of %d as registered" % (n, len(order)))
    dig = hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()
    print("DIGEST", dig)
    if sabotage:
        return 0 if n == ran else 1
    want = RECORDED["--selftest" if "--selftest" in argv else "full"]
    if (n, dig) != want:
        print("RECORDED differs: want %d held, digest %s" % want)
        return 1
    return 0 if n == ran else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
