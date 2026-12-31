"""Run only the refusal steps of repair B, the ones marked "a crash also ends with exit 1", each in its own copy.

Usage: python check_sabotage_steps.py PATH_TO_CLONE normal|crash      (branch checked out and committed; needs PyYAML, numpy, scipy, node)
normal: every step must exit 0.
crash:  python and node answer --sabotage with a traceback and exit 1, and every step must exit 1.
Heavy commands before the refusal are left out, so this checks the refusal lines and not the whole step.
"""
import glob, os, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
import yaml

tree, mode = os.path.abspath(sys.argv[1]), sys.argv[2]
MARK = "a crash also ends with exit 1"
SHIM = '''#!/bin/bash
for a in "$@"; do if [ "$a" = --sabotage ]; then echo "Traceback (most recent call last):" >&2; echo "RuntimeError: planted" >&2; exit 1; fi; done
exec REAL "$@"
'''
steps = [(os.path.basename(f), s) for f in sorted(glob.glob(tree + "/.github/workflows/*.yml"))
         for j in yaml.safe_load(open(f))["jobs"].values() for s in j.get("steps", []) if MARK in s.get("run", "")]


def run(item):
    file, step = item
    tmp = tempfile.mkdtemp()
    subprocess.run(["git", "clone", "-q", "--shared", tree, tmp + "/t"], check=True)
    os.mkdir(tmp + "/bin")
    for name, real in (("python", sys.executable), ("node", shutil.which("node") or "/bin/false")):
        with open(f"{tmp}/bin/{name}", "w") as out:
            out.write((SHIM if mode == "crash" else '#!/bin/bash\nexec REAL "$@"\n').replace("REAL", real))
        os.chmod(f"{tmp}/bin/{name}", 0o755)
    lines = [l for l in step["run"].splitlines() if "--sabotage" in l or not l.strip().startswith("python")]
    with open(tmp + "/step.sh", "w") as out:
        out.write("\n".join(lines))
    shell = ["bash", "--noprofile", "--norc", "-eo", "pipefail"] if step.get("shell") == "bash" else ["bash", "-e"]
    env = dict(os.environ, RUNNER_TEMP=tmp, PATH=tmp + "/bin:" + os.environ["PATH"], PYTHONDONTWRITEBYTECODE="1")
    start = time.time()
    try:
        r = subprocess.run(shell + [tmp + "/step.sh"], cwd=tmp + "/t", env=env, capture_output=True, text=True, errors="replace", timeout=300)
        code, tail = r.returncode, " / ".join((r.stdout + r.stderr).splitlines()[-2:])
    except subprocess.TimeoutExpired:
        code, tail = "TIMEOUT", ""
    shutil.rmtree(tmp, ignore_errors=True)
    want = 1 if mode == "crash" else 0
    return code == want, f"{'ok ' if code == want else 'BAD'} exit {code} {time.time() - start:6.1f}s {file}: {step.get('name', '')[:70]}" + ("" if code == want else "  | " + tail[:160])


with ThreadPoolExecutor(4) as pool:
    results = list(pool.map(run, steps))
print("\n".join(line for _, line in results))
print(f"{mode}: {sum(ok for ok, _ in results)} of {len(results)} steps as expected")
sys.exit(0 if results and all(ok for ok, _ in results) else 1)
