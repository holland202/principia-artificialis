"""note082 Amendment 10 (P16), clarifications C8 and C8.1: run an examiner on the registered manifest and controls.

Registered before this file existed: C8 at 7b7f868 (manifest, matrix, planted defects) and C8.1 at 9fbb4f0 (scope,
pinned controls S1-S35, scoring exclusions), reviewed by ChatGPT (OpenAI) in library/chatgpt/031 and /033.

  python scripts/note082_a10_c8_run.py                      P16-P10, P16-P11, P16-P12 on library/examiner.py
  python scripts/note082_a10_c8_run.py --examiner PATH      the same against another examiner file (P16-P13 uses
                                                            examiner 3 as committed at 9fbb4f0)
  python scripts/note082_a10_c8_run.py --sabotage           the examiner's --sabotage switch: must fail P16-P10
  python scripts/note082_a10_c8_run.py --mutants            planted defects M23-M38 against their named cases
  python scripts/note082_a10_c8_run.py --rival              the simplest rival (M14), reported, not scored
  python scripts/note082_a10_c8_run.py --show CASE          print one case's expected and observed rows

Every case fixture is rebuilt from the base and its registered edit alone (scripts/note082_a10_c8_manifest.py
apply_edit), its tree identity checked against the registered one, written to a scratch directory, and examined
by a separate `python -I` process; a run with no canonical output (a traceback, no JSON, no NO_RESULT line) fails
its case. Writes nothing under library/ or results/ unless --out is given.
"""
import concurrent.futures
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import note082_a10_c8_manifest as G  # noqa: E402  (base fixture, edit format and tree rule only)

C8 = os.path.join(ROOT, "results", "note082", "a10", "c8")
MANIFEST, C81 = os.path.join(C8, "manifest.json"), os.path.join(C8, "c8_1.json")
MANIFEST_SHA = "c1c42d982da6e756a5bf996521e12d2a9e4fbbc616717ed7e99aea8a672696bb"
C81_SHA = "802ef45ae96a5b544954f5382881a02d1375bcbd69a1a1a79e3dacfab80515a2"
WRITER = os.path.join(ROOT, "library", "librarian.py")
# Deviation (2026-12-23, note 088): this run rests on the writer's intake rule, so it pins that part of the file. It used to
# pin the whole file (librarian 1.13, 28d40c6e...), and stopped at the first change anywhere in it.
INTAKE_SHA = "802dbf14fc6c775d328a6f486333afb9d39baebd0719dbce936da1fbdc694560"  # of librarian 1.13
EXAMINER = os.path.join(ROOT, "library", "examiner.py")
EXCLUDED = ("C8-0510", "C8-0511", "C8-2045", "C8-2046")  # C8.1 item 5 (G2, G7): reported, not scored
UNSCORED_CONTROLS = ("S30",)                              # G7
MASK = {"S28": (11,)}                                     # G13: masked before rows are compared
P13_NAMED = ("C8-0172", "C8-0762")
RECORDED = "a4a59ac02307750893f7d34fa94f7f20cf69e97d29dc5181eb0bcdfe264f9252"  # W4 pin of the C8 run at 25bcd0a


def sha(b):
    return hashlib.sha256(b).hexdigest()


def load():
    mb, cb = open(MANIFEST, "rb").read(), open(C81, "rb").read()
    if sha(mb) != MANIFEST_SHA or sha(cb) != C81_SHA:
        raise SystemExit("REGISTERED INPUT CHANGED: manifest %s, c8_1 %s" % (sha(mb), sha(cb)))
    return json.loads(mb), json.loads(cb)


def write_tree(files, d):
    for p, b in files.items():
        full = os.path.join(d, p)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as fh:
            fh.write(b)


def run_one(args):
    """Rebuild one fixture, check its identity, run the examiner on it; return the observation."""
    cid, fx, examiner, flags = args
    files = G.apply_edit(fx["edit"])
    if G.tree(files) != fx["tree"]:
        return cid, {"error": "fixture tree differs from the registered identity"}
    d = tempfile.mkdtemp(prefix="c8_")
    try:
        write_tree(files, d)
        r = subprocess.run([sys.executable, "-I", examiner, os.path.join(d, "contract.json"), "--json"] + flags,
                           capture_output=True, text=True, timeout=120, cwd=d)
    except subprocess.TimeoutExpired:
        return cid, {"error": "timeout"}
    finally:
        shutil.rmtree(d, ignore_errors=True)
    out = r.stdout.strip().splitlines()
    obs = {"exit": r.returncode}
    if "Traceback" in r.stderr:
        obs["traceback"] = r.stderr.strip().splitlines()[-1].split(":")[0][:80]  # the exception type only (M5)
    if len(out) == 1 and out[0].startswith("NO_RESULT "):
        obs["no_result"] = out[0][len("NO_RESULT "):]
    elif len(out) == 1:
        try:
            j = json.loads(out[0])
            obs["rows"], obs["digest"] = j["rows"], j["digest"]
            if j["exit"] != r.returncode:
                obs["error"] = "printed exit %r differs from process exit %d" % (j["exit"], r.returncode)
        except (ValueError, KeyError, TypeError):
            obs["error"] = "no canonical output"
    else:
        obs["error"] = "no canonical output (%d stdout lines)" % len(out)
    return cid, obs


def compare(spec, obs, mask=()):
    """Differences between a registered B (exit, rows, rows_total or no_result) and an observation; [] = meets."""
    bad = []
    for k in ("error", "traceback"):
        if k in obs:
            bad.append("%s: %s" % (k, obs[k]))
    if obs.get("exit") != spec["exit"]:
        bad.append("exit %r, registered %r" % (obs.get("exit"), spec["exit"]))
    if "no_result" in spec:
        if obs.get("no_result") != spec["no_result"]:
            bad.append("NO_RESULT %r, registered %r" % (obs.get("no_result"), spec["no_result"]))
        return bad
    if "rows" not in obs:
        bad.append("no rows")
        return bad
    got = {r[0]: r[1:] for r in obs["rows"]}
    if [r[0] for r in obs["rows"]] != list(range(len(obs["rows"]))):
        bad.append("row indices not 0..n-1")
    want_total = spec.get("rows_total", 17)
    if len(obs["rows"]) != want_total:
        bad.append("rows %d, registered %d" % (len(obs["rows"]), want_total))
    for i in range(want_total):
        if i in mask:
            continue
        want = spec["rows"].get(str(i)) or G.BASE_ROWS.get(i)
        if want is None:
            bad.append("row %d has no registered value" % i)
        elif got.get(i) != want:
            bad.append("row %d %s, registered %s" % (i, json.dumps(got.get(i)), json.dumps(want)))
    return bad


def jobs(m, c81, examiner, flags, only=None):
    out = []
    for c in m["cases"]:
        if only is None or c["case"] in only:
            out.append((c["case"], c["fixture"], examiner, flags))
    for s in c81["semantic_controls"]:
        if only is None or s["id"] in only:
            out.append((s["id"], s["fixture"], examiner, flags))
    return out


def run_all(m, c81, examiner, flags=(), only=None):
    js = jobs(m, c81, examiner, list(flags), only)
    with concurrent.futures.ThreadPoolExecutor(max(2, (os.cpu_count() or 2) * 2)) as ex:
        return dict(ex.map(run_one, js))


def score(m, c81, obs):
    """Per-case misses for P16-P10 (manifest) and P16-P12 (controls), with exclusions reported apart."""
    p10, p12, excluded = {}, {}, {}
    for c in m["cases"]:
        if c["case"] not in obs:
            continue
        if c["case"] in EXCLUDED:
            alts = c81["scoring_exclusions"][c["case"]]["alternatives"]
            excluded[c["case"]] = [k for k, v in sorted(alts.items()) if not compare(v, obs[c["case"]])] or ["neither"]
        else:
            p10[c["case"]] = compare(c["B"], obs[c["case"]])
    for s in c81["semantic_controls"]:
        if s["id"] not in obs:
            continue
        if s["id"] in UNSCORED_CONTROLS:
            alts = {k: {"exit": 1 if v else 0, "rows": {i: G.BASE_ROWS[int(i)][:2] + [x] for i, x in v.items()}}
                    for k, v in s["alternatives"].items()}
            excluded[s["id"]] = [k for k, v in sorted(alts.items()) if not compare(v, obs[s["id"]])] or ["neither"]
        else:
            p12[s["id"]] = compare(s["B"], obs[s["id"]], MASK.get(s["id"], ()))
    if "S28" in obs:
        r11 = [r for r in obs["S28"].get("rows", []) if r[0] == 11]
        excluded["S28 row 11"] = [r11[0][3] if r11 else "absent"]
    return p10, p12, excluded


def intake(src):
    """The shelves and the intake rule, as they stand in the librarian's file."""
    kinds = src[src.index(b"\nKINDS = "):]
    return kinds[:kinds.index(b"\n", 1)] + src[src.index(b"\ndef _text(v):"):src.index(b"\ndef first_seen(")]


def load_writer():
    got = sha(intake(open(WRITER, "rb").read()))
    if got != INTAKE_SHA:
        raise SystemExit("WRITER CHANGED: %s" % got)
    sys.path.insert(0, os.path.join(ROOT, "library"))
    import librarian  # noqa: E402  (the unchanged writer; intake rule only)
    return librarian


def p11(m, c81):
    """P16-P11: candidate_problems(entry) empty exactly when column A is VALID, on the 440 candidate-shape cases."""
    W = load_writer()
    byid = {c["case"]: c for c in m["cases"]}
    res = {}
    for group in ("candidate_shape", "q1"):
        ids = c81["p11_scope"].get(group) or [c["case"] for c in m["cases"] if c["class"] == "Q1"]
        dis, counts = [], {}
        for cid in ids:
            c = byid[cid]
            row = c["target"]["row"]
            line = c["fixture"]["edit"]["ledger_lines"][str(row)].encode("latin-1")
            entry = json.loads(line).get("entry")  # C8-1391 (entry absent) is judged as None: "not an object"
            ok = not W.candidate_problems(entry)
            counts[(c["A"], ok)] = counts.get((c["A"], ok), 0) + 1
            if ok != (c["A"] == "VALID"):
                dis.append(cid)
        res[group] = (len(ids), dis, counts)
    return res


def digest(p10, p12, excluded, obs):
    canon = json.dumps({"p10": p10, "p12": p12, "excluded": excluded,
                        "rows": {k: [v.get("exit"), v.get("no_result"), v.get("rows")] for k, v in sorted(obs.items())}},
                       sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return sha(canon.encode())


def report(label, p10, p12, excluded, show=12):
    f10 = sorted(k for k, v in p10.items() if v)
    f12 = sorted((k for k, v in p12.items() if v), key=lambda k: (int(k[1:].rstrip("c")), k))
    print("%s: P16-P10 manifest %d of %d scored cases meet column B (%d excluded, reported below)"
          % (label, len(p10) - len(f10), len(p10), len([k for k in excluded if k.startswith("C8-")])))
    for k in f10[:show]:
        print("  MISS %s: %s" % (k, "; ".join(p10[k])[:240]))
    if len(f10) > show:
        print("  ... %d more" % (len(f10) - show))
    print("%s: P16-P12 controls %d of %d scored controls meet their rows and exit (S28 row 11 masked)"
          % (label, len(p12) - len(f12), len(p12)))
    for k in f12:
        print("  MISS %s: %s" % (k, "; ".join(p12[k])[:240]))
    for k in sorted(excluded):
        print("  not scored %s: meets %s" % (k, ", ".join(excluded[k])))
    return f10, f12


def miss_by_class(m, p10):
    out = {}
    cls = {c["case"]: c["class"] for c in m["cases"]}
    for k, v in p10.items():
        if v:
            out[cls[k]] = out.get(cls[k], 0) + 1
    return out


# ---------------------------------------------------------------- planted defects (C8 M23-M38, as amended in C8.1)
# Each defect is a source edit of library/examiner.py; it is killed when at least one of the cases its registered
# "caught_by" text names misses column B. The case selectors below translate that text; they were written from the
# registration (C8 manifest planted_defects, C8.1 planted_defect_amendments) and are reported with the result.

def select(m, pred):
    return [c["case"] for c in m["cases"] if pred(c)]


def selectors(m):
    """The cases each registered "caught_by" text names (C8 manifest planted_defects; C8.1 amendments)."""
    return {
        "M23": select(m, lambda c: (c["class"], c["field"], c["variant"]) in
                      (("D", "plog", "[true, d]"), ("D", "review", "true"), ("O", "rc", "true"))),
        "M24": select(m, lambda c: c["class"] == "D" and c["field"] in ("old_line", "new_line")
                      and c["variant"] == "null"),
        "M25": select(m, lambda c: c["class"] == "D" and c["field"] in ("outcome", "reason")
                      and c["variant"] == "absent"),
        "M26": ["S17"] + select(m, lambda c: c["class"] == "D" and c["field"] == "plog"
                                and c["variant"] == "[-1, d]" and c["target"].get("decision") == "d6"),
        "M27": select(m, lambda c: c["field"] == "approval_ref" and c["value"] in ("https://", "https://:443")),
        "M28": ["S19"] + select(m, lambda c: c["field"] == "approval_ref" and c["value"] == "https://[::1"),
        "M29": ["S22", "S33"] + select(m, lambda c: "fullwidth" in c["variant"]),
        "M30": select(m, lambda c: c["class"] in ("J", "S", "L", "O") and "duplicate" in c["variant"]),
        "M31": select(m, lambda c: (c["class"] == "J" and c["variant"] in
                                    ("NaN as an extra value", "Infinity", "-Infinity", "1e309", "1E400"))
                      or (c["class"] in ("S", "O") and "NaN" in c["variant"])),
        "M32": ["S7"] + select(m, lambda c: c["class"] == "S" and c["target"].get("context") == "ii"),
        "M33": select(m, lambda c: c["class"] == "D" and c["field"] == "by"
                      and c["target"].get("event") == "RESOLVE"
                      and c["variant"] in ("lowercase name", "clean + trailing space")),
        "M34": select(m, lambda c: c["class"] == "O" and c["field"] == "rc"),
        "M35": ["S34"] + select(m, lambda c: c["class"] == "Q" and c["field"] in ("source", "check")
                                and "extra key" in c["variant"]),
        "M36": select(m, lambda c: c["class"] == "S" and c["variant"] in ("snapshot extra key", "item extra key")),
        "M37": select(m, lambda c: c["class"] == "D" and c["field"] in ("id", "event")),
        "M38": ["S23"],
    }


TS_ASCII = 'TS = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")'
TS_D = 'TS = re.compile(r"\\d{4}-\\d{2}-\\d{2}T\\d{2}:\\d{2}:\\d{2}Z")'
OPT_NULL = ('            elif force == "req" or (force == "opt" and f in rec):\n',
            '            elif force == "req":\n')
MUTANTS = {  # each: source edits of library/examiner.py (written for examiner 4, unchanged for 5), each old text found exactly once
    "M23": [("    return type(x) is int  #", "    return isinstance(x, int)  #")],
    "M24": [OPT_NULL],
    "M25": [('"reason": ("req", "string")}', '"reason": ("opt", "string")}'),
            ('"outcome": ("req", "string")}', '"outcome": ("opt", "string")}')],
    "M26": [("    if not is_int(n) or n < 1 or n > len(lines) or not lines[n - 1][2]:\n        return False\n"
             "    return sha(raw[:lines[n - 1][1]]) == digest",
             "    if not is_int(n) or n > len(lines):\n        return False\n"
             "    return sha(b\"\".join(x + b\"\\n\" for x, _e, _t in lines[:n])) == digest")],
    "M27": [('        u = urlsplit(x)\n        return u.scheme.lower() in ("http", "https") and bool(u.hostname)',
             '        return x.lower().startswith(("http://", "https://"))')],
    "M28": [('and bool(u.hostname)\n    except ValueError:', 'and bool(u.hostname)\n    except KeyError:')],
    "M29": [(TS_ASCII, TS_D)],
    "M30": [("object_pairs_hook=_pairs, ", "")],
    "M31": [(", parse_constant=_const, parse_float=_float", "")],
    "M32": [('    if not ok or not snapshot_shape(snap):\n        return "invalid", r',
             '    if not ok or not snapshot_shape(snap):\n        return "MISSING", r')],
    "M33": [('if rec["by"] not in snap.get("resolvers", [])',
             'if rec["by"].strip().casefold() not in [x.strip().casefold() for x in snap.get("resolvers", [])]')],
    "M34": [('"run": {"rc": is_int, ', '"run": {"rc": lambda v: True, ')],  # ported to examiner 6's table of forms (note 088)
    "M35": [('    src = e.get("source")\n',
             '    if set(e) - {"kind", "claim", "title", "source", "check"}:\n        return False\n'
             '    src = e.get("source")\n    if isinstance(src, dict) and set(src) - {"url", "ref"}:\n        return False\n'),
            ('    for f, rule, optional in CHECK_FIELDS[chk["type"]]:\n',
             '    if set(chk) - {"type"} - {f for f, _r, _o in CHECK_FIELDS[chk["type"]]}:\n        return False\n'
             '    for f, rule, optional in CHECK_FIELDS[chk["type"]]:\n')],
    "M36": [("set(s) == SNAPSHOT_KEYS", "set(s) >= SNAPSHOT_KEYS"),
            ('isinstance(f, dict) and set(f) <= {"unit", "min", "at"} and "unit" in f', 'isinstance(f, dict) and "unit" in f')],
    "M37": [("    return [idx, ev if isinstance(ev, str) else None, rid if isinstance(rid, str) else None, verdict]",
             "    return [idx, ev, rid, verdict]")],
    "M38": [('r["effective_from"] < snap["approved_at"]', 'r["effective_from"] <= snap["approved_at"]')],
}
# M35 is also run as a top-level-only over-refusal (C8.1: S34 is the case that can catch it); reported apart.
MUTANTS_EXTRA = {"M35-root": [('    src = e.get("source")\n',
                                '    if set(e) - {"kind", "claim", "title", "source", "check"}:\n        return False\n'
                                '    src = e.get("source")\n')]}
RIVAL = [  # M14: the writer's candidate_problems, plain json.loads and isinstance checks, without the table
    ("    return json.loads(text, object_pairs_hook=_pairs, parse_constant=_const, parse_float=_float)",
     "    return json.loads(text)"),
    ('    """The owner\'s candidate rules (C7): the writer\'s intake, unchanged; extra keys allowed."""\n',
     '    """RIVAL: the writer itself."""\n    return not _WRITER.candidate_problems(e)\n'),
    ("    return type(x) is int  #", "    return isinstance(x, int)  #"),
    OPT_NULL,
    ('            elif force == "req":\n                return "MALFORMED"\n', ""),
    ('VERSION = "examiner 5"', 'VERSION = "examiner 5 RIVAL"\nsys.path.insert(0, %r)\nimport librarian as _WRITER  # noqa'
     % os.path.join(ROOT, "library")),
]


def mutate(edits, path):
    src = open(EXAMINER, encoding="utf-8").read()
    for old, new in edits:
        if src.count(old) != 1:
            raise SystemExit("mutant edit not found exactly once: %r" % old[:80])
        src = src.replace(old, new)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(src)


def run_mutants(m, c81):
    sel = selectors(m)
    d = tempfile.mkdtemp(prefix="c8m_")
    killed, lines = 0, []
    try:
        for mid in sorted(MUTANTS) + sorted(MUTANTS_EXTRA):
            edits = MUTANTS.get(mid) or MUTANTS_EXTRA[mid]
            cases = sel["M35"] if mid == "M35-root" else sel[mid]
            path = os.path.join(d, "examiner_%s.py" % mid.replace("-", "_"))
            mutate(edits, path)
            obs = run_all(m, c81, path, only=set(cases))
            p10, p12, _ = score(m, c81, obs)
            caught = sorted(k for k, v in list(p10.items()) + list(p12.items()) if v)
            ok = bool(caught)
            if mid in MUTANTS:
                killed += ok
            lines.append("  %-8s %-8s by %d of %d named cases%s" % (mid, "KILLED" if ok else "SURVIVED", len(caught),
                         len(cases), (": " + ", ".join(caught[:6]) + (" ..." if len(caught) > 6 else "")) if caught else ""))
    finally:
        shutil.rmtree(d, ignore_errors=True)
    print("planted defects M23-M38 (each run on the cases its registered text names):")
    print("\n".join(lines))
    print("planted defects killed %d of %d (M35-root reported apart)" % (killed, len(MUTANTS)))
    return killed == len(MUTANTS)


def run_rival(m, c81):
    d = tempfile.mkdtemp(prefix="c8r_")
    try:
        path = os.path.join(d, "examiner_rival.py")
        mutate(RIVAL, path)
        obs = run_all(m, c81, path)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    p10, p12, excluded = score(m, c81, obs)
    report("rival (M14, reported, not scored)", p10, p12, excluded, show=0)
    cand = set(c81["p11_scope"]["candidate_shape"])
    byid = {c["case"]: c for c in m["cases"]}
    miss_cand = sorted(k for k in cand if p10.get(k))
    print("rival: candidate-shape Q cases missed %d of %d (registered: meets every one)" % (len(miss_cand), len(cand)))
    groups = {}
    for k, v in p10.items():
        if v:
            c = byid[k]
            key = "%s %s %s" % (c["class"], c["field"], c["variant"])
            groups[key] = groups.get(key, 0) + 1
    for key in sorted(groups):
        print("  rival misses %-60s %d" % (key, groups[key]))
    print("rival: misses by class %s" % json.dumps(miss_by_class(m, p10), sort_keys=True))
    return 0


def main(argv):
    m, c81 = load()
    examiner = EXAMINER
    if "--examiner" in argv:
        examiner = os.path.abspath(argv[argv.index("--examiner") + 1])
    if "--show" in argv:
        cid = argv[argv.index("--show") + 1]
        obs = run_all(m, c81, examiner, only={cid})[cid]
        spec = next((c["B"] for c in m["cases"] if c["case"] == cid), None) or \
            next(s["B"] for s in c81["semantic_controls"] if s["id"] == cid)
        print("registered", json.dumps(spec, sort_keys=True))
        print("observed  ", json.dumps(obs, sort_keys=True))
        print("misses    ", compare(spec, obs, MASK.get(cid, ())))
        return 0
    if "--mutants" in argv:
        return 0 if run_mutants(m, c81) else 1
    if "--rival" in argv:
        return run_rival(m, c81)
    flags = ["--sabotage"] if "--sabotage" in argv else []
    label = "examiner %s%s" % (os.path.relpath(examiner, ROOT), " --sabotage" if flags else "")
    print("note082 A10 C8 run | %s | manifest %s | c8_1 %s" % (label, MANIFEST_SHA[:12], C81_SHA[:12]))
    obs = run_all(m, c81, examiner, flags)
    p10, p12, excluded = score(m, c81, obs)
    f10, f12 = report(label, p10, p12, excluded)
    print("misses by class: %s" % json.dumps(miss_by_class(m, p10), sort_keys=True))
    tb = sorted(k for k, v in obs.items() if "traceback" in v or "error" in v)
    print("runs without canonical output: %d%s" % (len(tb), (" " + ", ".join(tb[:10])) if tb else ""))
    dg = digest(p10, p12, excluded, obs)
    if "--out" in argv:
        with open(argv[argv.index("--out") + 1], "w", encoding="utf-8") as fh:
            json.dump(obs, fh, sort_keys=True, indent=0)
    outcomes = {}
    if flags:
        outcomes["sabotage fails P16-P10"] = bool(f10)
        print("SABOTAGE: P16-P10 %s" % ("fails (as required)" if f10 else "MET (sabotage is vacuous)"))
        print("DIGEST %s" % dg)
        return 1 if f10 else 0
    if "--p13" in argv:
        named = [k for k in P13_NAMED if p10.get(k)]
        held = bool(f10) and len(named) == len(P13_NAMED)
        print("P16-P13 examiner before repair does not meet P16-P10, and %s differ: %s"
              % (" and ".join(P13_NAMED), "HELD" if held else "REFUTED"))
        print("DIGEST %s" % dg)
        return 0 if held else 1
    w = p11(m, c81)
    n, dis, counts = w["candidate_shape"]
    p11_held = not dis
    print("P16-P11 writer candidate_problems vs column A: %d of %d candidate-shape cases agree; (A, writer accepts) "
          "counts %s" % (n - len(dis), n, json.dumps({"%s,%s" % k: v for k, v in sorted(counts.items())})))
    n1, dis1, counts1 = w["q1"]
    print("  Q1 (reported apart): %d of %d agree; %s" % (n1 - len(dis1), n1,
                                                         json.dumps({"%s,%s" % k: v for k, v in sorted(counts1.items())})))
    res = [("P16-P10", not f10), ("P16-P11", p11_held), ("P16-P12", not f12)]
    for k, v in res:
        print("%s %s" % (k, "HELD" if v else "REFUTED"))
    print("VERDICT %d of %d as registered (P16-P13 is scored on examiner 3 with --p13; sabotage, mutants and rival "
          "are separate runs)" % (sum(v for _, v in res), len(res)))
    print("DIGEST %s" % dg)
    if RECORDED is not None:
        return 0 if dg == RECORDED else 1
    return 0 if all(v for _, v in res) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
