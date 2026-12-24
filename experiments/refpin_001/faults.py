#!/usr/bin/env python3
"""REFPIN-001: plant one fault at a time in each reference script and see whether the exit code notices.
Registered in docs/REFPIN-001_PREREG.md.   python experiments/refpin_001/faults.py OUT.json   (about 10 minutes, needs numpy, scipy, matplotlib)
Works in scratch copies of the repository; the repository itself is not changed. The honest run is made first."""
import ast, collections, concurrent.futures as cf, json, os, random, re, shutil, subprocess, sys, tempfile, time, queue

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import check_reference_outputs as C

SLOW = {"note064", "note065", "note066"}
CMP = {ast.Lt: ">=", ast.GtE: "<", ast.Gt: "<=", ast.LtE: ">", ast.Eq: "!=", ast.NotEq: "=="}
ARI = {ast.Add: "-", ast.Sub: "+", ast.Mult: "/", ast.Div: "*"}
OPS = {ast.Lt: "<", ast.GtE: ">=", ast.Gt: ">", ast.LtE: "<=", ast.Eq: "==", ast.NotEq: "!=",
       ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/"}
WORDS = re.compile(r"\b(True|False|HELD|REFUTED|PASS|FAIL)\b")


def sites(src):
    """(start, end, replacement, kind) in utf-8 byte offsets, in source order."""
    raw = src.encode()
    starts = [0]
    for line in raw.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))
    pos = lambda l, c: starts[l - 1] + c
    infstr = [(pos(n.lineno, n.col_offset), pos(n.end_lineno, n.end_col_offset)) for n in ast.walk(ast.parse(src)) if isinstance(n, ast.JoinedStr)]
    out = []
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Constant) and type(n.value) in (int, float):
            a, b = pos(n.lineno, n.col_offset), pos(n.end_lineno, n.end_col_offset)
            v = n.value + 1 if type(n.value) is int else (0.1 if n.value == 0 else n.value * 1.1)
            out.append((a, b, repr(v), "constant"))
        elif isinstance(n, (ast.Compare, ast.BinOp)):
            left, right = (n.left, n.comparators[0]) if isinstance(n, ast.Compare) else (n.left, n.right)
            op = n.ops[0] if isinstance(n, ast.Compare) else n.op
            new = (CMP if isinstance(n, ast.Compare) else ARI).get(type(op))
            if new is None:
                continue
            a, b = pos(left.end_lineno, left.end_col_offset), pos(right.lineno, right.col_offset)
            m = re.search(re.escape(OPS[type(op)]).encode(), raw[a:b])
            if m:
                out.append((a + m.start(), a + m.end(), new, "comparison" if isinstance(n, ast.Compare) else "arithmetic"))
    good = []
    for a, b, new, kind in sorted(set(out)):
        try:
            ast.parse(raw[:a] + new.encode() + raw[b:])
            good.append((a, b, new, kind))
        except (SyntaxError, ValueError):
            pass
    return raw, good


def execute(root, name, limit):
    env = dict(os.environ, MPLBACKEND="Agg", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    try:
        p = subprocess.run([sys.executable, f"scripts/{name}_reference.py"] + C.ARGS.get(name, []), cwd=root, env=env,
                           capture_output=True, timeout=limit)
        return p.returncode, p.stdout.decode("utf-8", "replace"), "Traceback" in p.stderr.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        return "timeout", "", False


def main(out):
    records = C.load(os.path.join(ROOT, "results", "reference_outputs"))
    pool, tmp = queue.Queue(), tempfile.mkdtemp(prefix="refpin_")
    workers = os.cpu_count() or 1
    for i in range(workers):
        shutil.copytree(ROOT, os.path.join(tmp, str(i)), symlinks=True)
        pool.put(os.path.join(tmp, str(i)))

    def one(job):
        name, i, (a, b, new, kind), raw, honest, limit = job
        root = pool.get()
        path = os.path.join(root, "scripts", name + "_reference.py")
        try:
            open(path, "wb").write(raw[:a] + new.encode() + raw[b:])
            code, text, crash = execute(root, name, limit)
        finally:
            open(path, "wb").write(raw)
            subprocess.run(["git", "checkout", "-q", "--", "."], cwd=root)
            pool.put(root)
        if code != 0:
            cls = "RED"
        elif text == honest:
            cls = "SILENT"
        else:
            cls = "GREEN-CHANGED" if C.compare(records[name], text, C.LOOSE.get(name, 0)) else "TOLERATED"
        line = raw[:a].count(b"\n") + 1
        return dict(script=name, line=line, kind=kind, old=raw[a:b].decode(), new=new, cls=cls, exit=code, crash=crash,
                    verdict=cls == "GREEN-CHANGED" and WORDS.findall(text) != WORDS.findall(honest),
                    diff=(C.compare(records[name], text, C.LOOSE.get(name, 0)) or "") if cls == "GREEN-CHANGED" else "")

    jobs, skipped, nsites = [], [], {}
    for name in sorted(set(C.names(ROOT)) - set(C.SKIP)):
        root = pool.get()
        t = time.time()
        code, honest, _ = execute(root, name, 900)
        t = time.time() - t
        pool.put(root)
        if code != 0 or C.compare(records[name], honest):
            skipped.append(name)
            continue
        raw, s = sites(open(os.path.join(ROOT, "scripts", name + "_reference.py"), encoding="utf-8").read())
        nsites[name] = len(s)
        k = min(3 if name in SLOW else 12, len(s))
        for i, site in enumerate(random.Random("REFPIN-001/" + name[4:]).sample(s, k)):
            jobs.append((name, i, site, raw, honest, 5 * t + 20))
    print(f"honest runs differ, not counted: {skipped or 'none'}; {len(jobs)} faults in {len(nsites)} scripts", flush=True)
    with cf.ThreadPoolExecutor(workers) as ex:
        rows = list(ex.map(one, jobs))
    shutil.rmtree(tmp)
    json.dump({"skipped": skipped, "sites": nsites, "rows": rows}, open(out, "w"), indent=1)
    report(rows)


def report(rows):
    c = collections.Counter(r["cls"] for r in rows)
    print("classes:", dict(sorted(c.items())), "| RED by crash:", sum(r["crash"] for r in rows if r["cls"] == "RED"),
          "| RED by timeout:", sum(r["exit"] == "timeout" for r in rows))
    for kind in ("constant", "comparison", "arithmetic"):
        print(f"  {kind}:", dict(sorted(collections.Counter(r["cls"] for r in rows if r["kind"] == kind).items())))
    by, blind = collections.defaultdict(collections.Counter), []
    for r in rows:
        by[r["script"]][r["cls"]] += 1
    for n, k in sorted(by.items()):
        eff = k["RED"] + k["GREEN-CHANGED"]
        if 2 * k["GREEN-CHANGED"] > eff:
            blind.append(n)
        print(f"  {n}: effective {eff}, missed by the exit code {k['GREEN-CHANGED']}")
    eff, green, verd = c["RED"] + c["GREEN-CHANGED"], c["GREEN-CHANGED"], sum(r["verdict"] for r in rows)
    print(f"P1 {'HELD' if eff and 10 * green >= 3 * eff else 'REFUTED'}: {green} of {eff} effective faults stay green ({100 * green / max(eff, 1):.1f}%)")
    print(f"P2 {'HELD' if len(blind) >= 12 else 'REFUTED'}: {len(blind)} scripts miss more than half: {' '.join(x[4:] for x in blind)}")
    print(f"P3 {'HELD' if verd >= 10 else 'REFUTED'}: {verd} green faults change a printed verdict")


if __name__ == "__main__":
    if sys.argv[1] == "--report":
        report(json.load(open(sys.argv[2]))["rows"])
    else:
        main(sys.argv[1])
