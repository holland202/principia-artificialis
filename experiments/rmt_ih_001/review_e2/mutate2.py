"""Switch every rule of amendment 2 off, one at a time: at least one test has to notice. python3 mutate2.py FOLDER (needs torch)
The first line is the control: the unchanged copy has to pass. Without it a broken test file would 'see' everything, which happened once."""
import concurrent.futures as cf, os, shutil, subprocess, sys, tempfile
src = os.path.abspath(sys.argv[1])
M = [("check_e.py", "TINY = 1e-6", "TINY = 1e-6"),
     ("hold_e.py", 'if not APPROVAL.is_file(): raise ValueError("there is no APPROVAL_E.json")', "if not APPROVAL.is_file(): return 'a' * 64"), ("hold_e.py", 'if len(obj) != len(pairs)', "if False"),
     ("hold_e.py", 'if type(doc) is not dict or set(doc) != {"approved_by", "date", "files"}', "if False"), ("hold_e.py", 'if doc["approved_by"] != "Chad Holland"', 'if not str(doc["approved_by"]).startswith("Chad Holland")'),
     ("hold_e.py", 'if doc["approved_by"] != "Chad Holland"', "if False"), ("hold_e.py", 'if type(day) is not str or not re.fullmatch(r"\\d{4}-\\d\\d-\\d\\d", day, re.ASCII)', 'if False'),
     ("hold_e.py", "if not PLANNED <= day <= datetime.datetime.now(datetime.timezone.utc).date()", "if not PLANNED <= day"), ("hold_e.py", "if not PLANNED <= day <= ", "if not day <= "),
     ("hold_e.py", 'or doc["files"] != {name: digest(name) for name in FILES}', 'or set(doc["files"]) != set(FILES)'), ("hold_e.py", 'or doc["files"] != {name: digest(name) for name in FILES}', 'or any(doc["files"].get(n, digest(n)) != digest(n) for n in FILES)'),
     ("check_e.py", "plan = None if args.exploration else hold_e.held()", "plan = ('a' * 64, 'c' * 40)"), ("check_e.py", '(d["made"]["plan"], d["made"]["lock"]) == plan', "True"), ("check_e.py", '(d["made"]["plan"], d["made"]["lock"]) == plan', 'd["made"]["plan"] == plan[0]'), ("check_e.py", 'type(plan) is tuple and None not in plan and ', ""), ("check_e.py", 'number(end["relabel"]["acc"], 0, 1)', "pass"), ("check_e.py", "lock=plan[1], ", "lock=None, "),
     ("hold_e.py", "return approval(), lock()", "return approval(), 'c' * 40"), ("hold_e.py", "return approval(), lock()", "return 'a' * 64, lock()"), ("hold_e.py", "if len(commits) != 1", "if len(commits) < 1"), ("hold_e.py", "if not re.fullmatch(REPOSITORY,", "if False and not re.fullmatch(REPOSITORY,"),
     ("hold_e.py", 'if git("show", f"{commits[0]}:./{name}") != (HERE / name).read_bytes()', "if False"), ("hold_e.py", '"origin/main"', '"main"'),
     ("heads_e.py", "ln(start + keys) if keys is not None and li == 1", "ln(h + keys) if keys is not None and li == 1"), ("heads_e.py", "(x - 1 + by) % n + 1", "(x + by) % n"), ("heads_e.py", "y.transpose(1, 2).reshape(b, t, h * d)", "y.reshape(b, t, h * d)"), ("check_e.py", "require(len(places) <= 1,", "require(True,"),
     ("check_e.py", "if (first is None) != args.first:", "if False:"), ("check_e.py", "if (first is None) != args.first:", "if args.first and first is not None:"), ("check_e.py", 'with open(FIRST, "x"', 'with open(FIRST, "w"'),
     ("check_e.py", "for k in now} != now:", "for k in now} == 0:"), ("check_e.py", 'traces=sorted(shas)', 'traces=len(shas)'), ("check_e.py", "return float(f[j]), int(x[: j + 1].argmax())", "return float(f[j]), int(j - x[: j + 1][::-1].argmax())"),
     ("check_e.py", "j = int(f.argmax())", "j = int(len(f) - 1 - f[::-1].argmax())"), ("check_e.py", 'max(abs(v) for v in r["content"])', 'max(r["content"])'), ("check_e.py", 'a < b and out["E1"][0] and out["E2"][0]', 'a < b and out["E1"][0]'),
     ("check_e.py", 'a < b and out["E1"][0] and out["E2"][0]', 'a < b and out["E2"][0]'), ("check_e.py", 'a < b and out["E1"][0]', 'out["E1"][0]'), ("heads_e.py", "if a.seed not in C.SEEDS: return None", "return None"), ("heads_e.py", "approved = hold_e.held()", "approved = ('a' * 64, 'c' * 40)"),
     ("heads_e.py", 'C.require(a.arm in C.ARMS,', "C.require(True,"), ("heads_e.py", "C.require({k: getattr(a, k) for k in C.SETTINGS} == C.SETTINGS,", "C.require(True,"), ("heads_e.py", 'a.out.endswith(".json") and not Path(a.out).exists()', 'a.out.endswith(".json")'),
     ("heads_e.py", 'a.out.endswith(".json") and not Path(a.out).exists()', 'not Path(a.out).exists()')]
def one(i):
    f, a, b = M[i]
    with tempfile.TemporaryDirectory() as t:
        for name in ("experiments/rmt_ih_001", "experiments/rmt_037", "results/rmt_ih_001/partE_exploration"): shutil.copytree(f"{src}/../../{name}", f"{t}/{name}", ignore=shutil.ignore_patterns("__pycache__"))
        d = t + "/experiments/rmt_ih_001"; s = open(f"{d}/{f}", encoding="utf8").read(); assert s.count(a) >= 1, a; open(f"{d}/{f}", "w", encoding="utf8").write(s.replace(a, b, 1))
        env = dict(os.environ, OMP_NUM_THREADS="1"); r = [subprocess.run([sys.executable, *c], cwd=d, env=env, capture_output=True).returncode for c in (["-m", "unittest", "test_hold_e", "test_check_e"], ["test_heads_e.py"])]
    if a == b: return f"{'CONTROL FAILED' if any(r) else 'control passes'} {r} nothing changed"
    return f"{'seen  ' if any(r) else 'MISSED'} {r} {f}: {a[:60]} -> {b[:50]}"
if __name__ == "__main__":
    with cf.ThreadPoolExecutor(4) as ex: out = list(ex.map(one, range(len(M))))
    print("\n".join(out)); print(f"{sum(o.startswith('seen') for o in out)} of {len(out) - 1} seen")
