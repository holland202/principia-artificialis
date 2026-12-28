"""Does score_rebuild.py refuse records and weight files that do not belong together? Run from the repository root; exit 0 only if so.
The real weights are not in this repository. Stand-in files take their place, and the copy's own list names the stand-ins:
this tests the scorer, not the weights."""
import hashlib, json, os, shutil, subprocess, sys, tempfile

SCORER = os.path.abspath("experiments/tiny_lm/score_rebuild.py")


def run(change):
    with tempfile.TemporaryDirectory() as d:
        w = os.path.join(d, "w"); shutil.copytree("results/tiny_lm/004_rebuild", w)
        lines = []
        for s in (41, 42):
            data = b"stand-in for seed %d" % s
            open(w + "/runs/t%d.pt" % s, "wb").write(data)
            lines.append("%s  runs/t%d.pt\n" % (hashlib.sha256(data).hexdigest(), s))
        open(w + "/SHA256SUMS_weights.txt", "w").writelines(lines)
        change(w)
        r = subprocess.run([sys.executable, SCORER], cwd=w, capture_output=True, text=True)
        return r.returncode, ((r.stdout + r.stderr).strip().splitlines() or [""])[-1]


def edit(name, key, value):
    def change(w):
        p = w + "/runs/" + name; x = json.load(open(p)); x[key] = value; json.dump(x, open(p, "w"))
    return change


def empty(w):
    for s in (41, 42): open(w + "/runs/t%d.pt" % s, "w").close()


def swapped(w):
    os.rename(w + "/runs/t41.pt", w + "/x"); os.rename(w + "/runs/t42.pt", w + "/runs/t41.pt"); os.rename(w + "/x", w + "/runs/t42.pt")


CASES = [
    ("nothing wrong", lambda w: None, 0, "PUBLISH"),
    ("both weight files empty", empty, 1, "NO VERDICT: runs/t41.pt is not"),
    ("the two weight files swapped", swapped, 1, "NO VERDICT: runs/t41.pt is not"),
    ("the list of weight files empty", lambda w: open(w + "/SHA256SUMS_weights.txt", "w").close(), 1, "NO VERDICT: runs/t41.pt is not"),
    ("seed 41 recorded as 42", edit("t41.json", "seed", 42), 1, "NO VERDICT: runs/t41.json is the record of seed 42"),
    ("samples of seed 41 missing", lambda w: os.remove(w + "/runs/t41.samples.txt"), 1, "NO VERDICT: runs/t41.samples.txt is missing"),
    ("a weight file missing", lambda w: os.remove(w + "/runs/t42.pt"), 1, "FileNotFoundError"),
    ("seed 41 just outside Q1", edit("t41.json", "valid_bpb_common", 0.8493), 1, "DO NOT PUBLISH"),
    ("seed 42 copies too much", edit("t42.gen.json", "copied_span_rate", 0.2001), 1, "DO NOT PUBLISH"),
]
wrong = 0
for name, change, code, start in CASES:
    got, last = run(change)
    ok = got == code and last.startswith(start); wrong += not ok
    print("%s  %s: exit %d, %s" % ("ok   " if ok else "WRONG", name, got, last))
print("%d of %d as they must be" % (len(CASES) - wrong, len(CASES)))
sys.exit(1 if wrong else 0)
