"""Do the checks of FER-002, FER-003 and FER-004 (refusals.sh) notice a control that did not run as it should?
Run from the repository root: python experiments/fer_002/faults.py. Exit 0 only if every fault is refused for its own reason
and every script passes without one. The faults are ChatGPT's (fer/chatgpt/003, fer-refusals/chatgpt/001); this code is Claude's.
Nothing in the studies is changed: a stand-in for `python` or `sed` is put in front of the real one and does one thing wrong."""
import os, subprocess, sys, tempfile

PY, ROOT = sys.executable, os.getcwd()
STAND_IN = {  # what the stand-in does before the real program would start; `a` holds the arguments after the program's name
    "none": "",
    "the shuffle is never run, the planted run takes its place": "if a[1:] == ['--sabotage']: a[1:] = ['--planted'] + ['F'] * ('fer_004' in a[0])",
    "the planted run crashes after its last line": "late = a[1:2] == ['--planted']",
    "the shuffled run crashes after its last line": "late = a[1:] == ['--sabotage']",
    "a copy ends at once, without a word": "if os.getcwd() != %r: sys.exit(2)" % ROOT,
    "only one of the two edits happens": "if 'measured_test' in a[-1]: sys.exit(1)",
    "that edit does nothing and says it worked": "if 'measured_test' in a[-1]: sys.exit(0)",
}
BODY = """#!%s
import os, subprocess, sys
a, late = sys.argv[1:], False
%s
code = subprocess.run([%r] + a).returncode
if late:
    sys.stderr.write("RuntimeError: put in after the last line\\n"); code = 1
sys.exit(code)
"""
SILENT = "invalid control: an unchanged copy does not give the recorded result"
CASES = [(n, "none", 0, last) for n, last in ((2, "refused three times, as it must"), (3, "refused seven times, as it must"), (4, "refused ten times, as it must"))]
CASES += [(n, "the shuffle is never run, the planted run takes its place", 1, "invalid control: --sabotage did not give its stored output") for n in (3, 4)]
CASES += [(n, "the planted run crashes after its last line", 1, "invalid control: the judge wrote to stderr (--planted%s)" % (" F" if n == 4 else "")) for n in (2, 3, 4)]
CASES += [(n, "the shuffled run crashes after its last line", 1, "invalid control: the judge wrote to stderr (--sabotage)") for n in (2, 3, 4)]
CASES += [(n, "a copy ends at once, without a word", 1, SILENT) for n in (2, 3, 4)]
CASES += [(2, "only one of the two edits happens", 1, "edit failed: measured"), (2, "that edit does nothing and says it worked", 1, "nothing was broken: measured")]

wrong = 0
for n, fault, code, last in CASES:
    with tempfile.TemporaryDirectory() as d:
        name = os.path.join(d, "sed" if "edit" in fault else "python")
        with open(name, "w") as f:
            real = subprocess.run(["which", "sed"], capture_output=True, text=True).stdout.strip() if "edit" in fault else PY
            f.write(BODY % (PY, STAND_IN[fault], real))
        os.chmod(name, 0o755)
        r = subprocess.run(["bash", "experiments/fer_00%d/refusals.sh" % n], capture_output=True, text=True, env={**os.environ, "PATH": d + os.pathsep + os.environ["PATH"]})
    said = (r.stdout.strip().splitlines() or [""])[-1]
    ok = (r.returncode, said) == (code, last)
    wrong += not ok
    print("%s  FER-00%d  %s: exit %d, %s" % ("ok   " if ok else "WRONG", n, fault, r.returncode, said))
print("%d of %d as they must be" % (len(CASES) - wrong, len(CASES)))
sys.exit(1 if wrong else 0)
