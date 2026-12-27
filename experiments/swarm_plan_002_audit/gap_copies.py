"""35 changed copies of the second checker that its first 18 tests let through.

  python -B gap_copies.py         test_gaps.py must notice every one by a failed assertion, and pass on the unchanged files
  python -B gap_copies.py --old   the 18 older tests, for comparison: they notice none

Copies 1 to 34 are rows 1 and 2 of note swarm/claude/010: they accept something wrong, exit 0 after a failure, or judge by
another rule than the registered one. Cosmic Ray 8.9.0 and a script of Claude's made them among 4,986 changes. Copy 35 was
made by hand. A list of known gaps, not an estimate of coverage. Claude (Anthropic, Opus 5.6), direction only.
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ["test_bars", "test_csv_audit", "test_replay", "test_verify"]
FILES = {
    'csv_audit.py': '89c08c744f60fc1502d080df8719b954fcb93fa6f51df14430eea26be7ec6760',
    'verify.py': '094519488eac2604466efa118a8c9a177bc2882893d0effe628407804765fd3b',
}
# file, first line, how many lines go, what comes instead
COPIES = [
    ('csv_audit.py', 101, 1, '    p5 = t[S, B, "5", "Team"] % t[S, B, "0", "Team"]'),
    ('csv_audit.py', 102, 1, '    p6 = sum(t[S, k, "0", "Loner"] % t[S, k, "0", "Avoid"] for k in (A, B))'),
    ('csv_audit.py', 102, 1, '    p6 = sum(t[S, k, "0", "Loner"] - t[S, k, "0", "Avoid"] for k in list((A, B))[:-1])'),
    ('csv_audit.py', 102, 1, '    p6 = sum(t[S, k, "0", "Loner"] - t[S, k, "0", "Avoid"] for k in (A,))'),
    ('csv_audit.py', 104, 1, '        "P1": lead(S, A, "0", \'Plan+position\', "*", 15) and lead(S, B, "0", "Plan", "*", 2),'),
    ('csv_audit.py', 104, 1, '        "P1": lead(S, A, "0", "Plan", "*", 15) and lead(S, B, "0", \'Plan+position\', "*", 2),'),
    ('csv_audit.py', 110, 1, '        "P7": lead(S, A, "lost", \'Plan+position\', "*", 5),'),
    ('csv_audit.py', 112, 1, '        "P9": all(lead(L, k, "0", \'Plan+position\', "*", 0) for k in (A, B))'),
    ('csv_audit.py', 132, 1, 'if __name__ < "__main__":'),
    ('csv_audit.py', 132, 8, 'pass'),
    ('csv_audit.py', 132, 1, 'if False:'),
    ('csv_audit.py', 133, 7, '    pass'),
    ('csv_audit.py', 134, 1, '        if not len(sys.argv) != 1:'),
    ('csv_audit.py', 134, 1, '        if len(sys.argv) != 2:'),
    ('csv_audit.py', 134, 1, '        if len(sys.argv) == 1:'),
    ('csv_audit.py', 134, 1, '        if len(sys.argv) < 1:'),
    ('csv_audit.py', 134, 1, '        if len(sys.argv) <= 1:'),
    ('csv_audit.py', 134, 2, '        pass'),
    ('csv_audit.py', 134, 1, '        if False:'),
    ('csv_audit.py', 135, 1, '            pass'),
    ('csv_audit.py', 136, 1, '        pass'),
    ('csv_audit.py', 136, 1, '        print()'),
    ('csv_audit.py', 136, 1, '        print((CSV.read_bytes()))'),
    ('csv_audit.py', 139, 1, '        sys.exit( 0)'),
    ('csv_audit.py', 139, 1, '        pass'),
    ('csv_audit.py', 139, 1, '        sys.exit()'),
    ('csv_audit.py', 139, 1, '        (1)'),
    ('verify.py', 143, 1, '    require(fresh >= frozen[RAW], "fresh CSV")'),
    ('verify.py', 196, 1, 'if __name__ < "__main__":'),
    ('verify.py', 196, 2, 'pass'),
    ('verify.py', 196, 1, 'if False:'),
    ('verify.py', 197, 1, '    pass'),
    ('verify.py', 197, 1, '    sys.exit()'),
    ('verify.py', 197, 1, '    (main())'),
    ('verify.py', 177, 1, '        validate(child.returncode, child.stderr, frozen[RAW], stdout, frozen, maps, ground, answers)'),
]


def tried(copy, tests):
    """Run the tests on a changed copy in a folder of its own. Returns the tests that failed and those that crashed."""
    with tempfile.TemporaryDirectory() as tmp:
        here = Path(tmp) / HERE.relative_to(ROOT)
        shutil.copytree(HERE, here, ignore=shutil.ignore_patterns("__pycache__"))
        for name in PINNED:
            (Path(tmp) / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / name, Path(tmp) / name)
        if copy:
            file, line, count, new = copy
            text = (here / file).read_text(encoding="utf-8").split("\n")
            text[line - 1:line - 1 + count] = new.split("\n")
            (here / file).write_text("\n".join(text), encoding="utf-8")
        done = subprocess.run([sys.executable, "-B", "-m", "unittest", *tests], cwd=here, capture_output=True, text=True,
                              errors="replace", timeout=900)
    failed, crashed = (sorted(set(re.findall(f"^{word}: (\\w+)", done.stderr, re.M))) for word in ("FAIL", "ERROR"))
    ran = re.search(r"^Ran (\d+) tests? in", done.stderr, re.M)
    if not ran or (done.returncode == 0) != (not failed and not crashed):
        raise SystemExit("the tests did not run to their end:\n" + done.stderr[-2000:])
    return failed, crashed, int(ran[1])


def main():
    if sys.argv[1:] not in ([], ["--old"]):
        raise SystemExit("arguments: none, or --old")
    for name, pin in FILES.items():
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != pin:
            raise SystemExit(f"{name} is not the file this list was made for")
    tests, old = (OLD, True) if sys.argv[1:] else (["test_gaps"], False)
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        clean, *results = pool.map(lambda copy: tried(copy, tests), [None, *COPIES])
    print(f"unchanged files: {clean[2]} tests, failed {len(clean[0])}, crashed {len(clean[1])}")
    noticed = 0
    for i, ((file, line, count, new), (failed, crashed, _)) in enumerate(zip(COPIES, results), 1):
        noticed += bool(failed)
        what = "; ".join(x.strip() for x in new.split("\n"))
        print(f"{i:2d} {file}:{line} {what[:88]}\n     " + (", ".join(failed) or "NOT NOTICED") + (" (crashed: " + ", ".join(crashed) + ")" if crashed else ""))
    print(f"noticed {noticed} of {len(COPIES)} by a failed assertion")
    good = not clean[0] and not clean[1] and noticed == (0 if old else len(COPIES))
    return 0 if good else 1


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    from verify import PINS as PINNED
    sys.exit(main())
