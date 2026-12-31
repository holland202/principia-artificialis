"""Switch every new rule off, one at a time: at least one test has to notice."""
import concurrent.futures as cf, os, shutil, subprocess, sys, tempfile
src = sys.argv[1]
M = [("check_e.py", 'number(d["gap64"], 0, 1e-9)', "pass"), ("check_e.py", 'require({k: made[k] for k in SETTINGS} == SETTINGS,', "require(True,"), ("check_e.py", 'require(made["sources"] == sources(),', "require(True,"),
     ("check_e.py", "require(trace not in traces,", "require(True,"), ("check_e.py", "require(len(plans) <= 1,", "require(True,"), ("check_e.py", "if bool(RECORDED) == args.first:", "if False:"), ("check_e.py", "TINY = 1e-6 ", "TINY = 0 "),
     ("check_e.py", "CONTENT, FOLLOW = 0.3, 0.5", "CONTENT, FOLLOW = 0.3, 0.3"), ("check_e.py", ' and r["borrowed"]["own"] >= 0.7', ""), ("heads_e.py", "if seed not in C.SEEDS: return None", "return None"),
     ("heads_e.py", "APPROVED by Chad Holland on", "APPROVED by "), ("heads_e.py", "d = copy.deepcopy(m).double()", "d = copy.deepcopy(m)"), ("check_e.py", "number(d[\"gap\"], 0, 1e-4)", "pass"), ("check_e.py", 'require(set(R) == set(ARMS)', "require(True or set(R) == set(ARMS)")]
def one(i):
    f, a, b = M[i]
    with tempfile.TemporaryDirectory() as t:
        shutil.copytree(src, t + "/rmt_ih_001", ignore=shutil.ignore_patterns("__pycache__")); shutil.copytree(src + "/../rmt_037", t + "/rmt_037", ignore=shutil.ignore_patterns("__pycache__")); d = t + "/rmt_ih_001"
        s = open(f"{d}/{f}").read(); assert s.count(a) >= 1, a; open(f"{d}/{f}", "w").write(s.replace(a, b))
        env = dict(os.environ, OMP_NUM_THREADS="1"); r = [subprocess.run([sys.executable, *c], cwd=d, env=env, capture_output=True).returncode for c in (["-m", "unittest", "test_check_e"], ["test_heads_e.py"])]
    return f"{'seen  ' if any(r) else 'MISSED'} {r} {f}: {a[:70]}"
with cf.ThreadPoolExecutor(4) as ex: print("\n".join(ex.map(one, range(len(M)))))
