"""SWARM-PLAN-002-AUDIT: full replay, not a replacement study verdict.
ChatGPT (OpenAI GPT-6.2); direction only. See integration registration.
Run on Linux with Python 3.11+. No network or repo writes.
"""
import hashlib
import math
import re
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path

import csv_audit as audit

ROOT = Path(__file__).resolve().parents[2]
ENGINE = "experiments/swarm_plan_001/run.py"
RUN = "experiments/swarm_plan_002/run.py"
REG = "docs/SWARM-PLAN-002_PREREG.md"
RAW = "results/swarm_plan_002/raw.csv"
LOG = "results/swarm_plan_002/rerun_2.txt"
PINS = {
    REG: "b20748a4eb734016fd9e434109a2108e522e1b92112706eb50abc16f3c4eb14b",
    RAW: audit.PIN,
    LOG: "04534a35028cfe6211c1a6274195d126c36f2f0a0a2370e2d20ba74af7c4fc27",
    RUN: "40584822ff2871649cd4cde442d5aa0d7f1984bc6d8b72d037fbb7de2ebff1fa",
    ENGINE: "dc889d9e48957966693c25017fac5341914b0ea3c0477460dc860eb74a2b7206",
    "experiments/swarm_001/pilot.py": "4bffc6ab24c3934ab881f948d5b4a72ef7d39fe136c140f25d2cbc47c0952f0c",
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def inputs(root):
    frozen = {}
    for name, pin in PINS.items():
        data = (root / name).read_bytes()
        if name == LOG:
            data = b"".join(data.splitlines(keepends=True)[1:68])
        require(sha(data) == pin, "pin: " + name)
        frozen[name] = data
    return frozen


def count_maps(engine):
    """Use real generators, but neither study() nor its count field."""
    counts = {}
    for field, n, walkers, targets, patches, start, size in (
        ("small", 40, 8, 80, 4, 0, 512), ("large", 60, 16, 180, 9, 600, 256)
    ):
        grid = engine.Field(n, walkers, targets, patches)
        for kind, layout in (("scattered", "uniform"), ("patches", "clustered")):
            worlds = set()
            for i in range(start, start + size):
                seed = 158246432000 + i
                cells = frozenset(grid.world(seed, kind))
                require(len(cells) == targets and
                        all(type(c) is int and 0 <= c < n*n for c in cells), "bad map")
                if field == "small":
                    require(cells == engine.pilot.world(seed, layout), "pilot map")
                worlds.add(tuple(sorted(cells)))
            require(len(worlds) == size, "repeated map")
            counts[field, kind] = len(worlds)
    return "Different maps: " + ", ".join(
        f"{f} {k} {v}" for (f, k), v in counts.items())


def keys(panel):
    """Translate CSV spelling into the first checker's key convention."""
    return {(f, k, c if c == "lost" else int(c), r): value
            for (f, k, c, r), value in panel.items()}


def match(expected, observed, label):
    pairs = list(observed)
    require(len(pairs) == len(expected), label + " count")
    seen = set()
    for key, value in pairs:
        # In Python True and 1 compare equal; do not allow aliases.
        require(key in expected and type(key[2]) is (str if key[2] == "lost" else int),
                label + " key")
        require(key not in seen, label + " duplicate")
        seen.add(key)
        target = expected[key]
        require(type(value) is type(target), label + " type")
        if type(value) is float:
            require(math.isfinite(value) and f"{value:.6f}" == f"{target:.6f}",
                    f"{label} mismatch: {key}")
        else:
            require(value == target, f"{label} mismatch: {key}")
    require(seen == expected.keys(), label + " missing")



def accounting(data, original):
    """Independent CSV decisions first. Then compare original functions on the
    same data. No tick-40 evidence here: G1/G2 belong to the real replay.
    """
    groups = audit.read(data)
    totals, a, b = audit.compare(groups)
    answers = audit.predictions(totals)
    require(set(answers) == {f"P{i}" for i in range(1, 11)} and
            all(x is True for x in answers.values()), "CSV predictions")
    totals, a, b = keys(totals), keys(a), keys(b)
    require((len(totals), len(a), len(b)) == (162, 108, 27), "panel coverage")

    rows = []
    for line in data.decode("ascii").splitlines()[1:]:
        f, k, m, c, *cells = line.split(",")
        v = {rule: (int(x), int(y), None) for rule, x, y in
             zip(audit.RULES, cells[::2], cells[1::2], strict=True)}
        rows.append((f, k, int(m), c if c == "lost" else int(c), v))
    first = original["totals"](rows)
    ga, gb = original["yardstick"](rows)
    match(totals, first.items(), "totals")
    match(a, ((key, x) for x, key in ga), "G3a")
    match(b, ((key, x) for x, key in gb), "G3b")
    other = original["judge"](first)
    require(other.keys() == answers.keys() and
            all(other[q] is answers[q] for q in answers), "original predictions")

    lines = [f"{key} {x}" for key, x in totals.items()]
    for panel in (a, b):
        lines.extend(f"{key} {x:.6f}" for key, x in panel.items())
    return sha("\n".join(sorted(lines)).encode("ascii")), answers


def fingerprints(stdout, ground):
    return [line for line in stdout.splitlines() if line.startswith(
        (b"DIGEST ", b"GROUND "))] == [
            b"DIGEST " + audit.PIN.encode(), b"GROUND " + ground.encode()]


def validate(rc, stderr, fresh, stdout, frozen, maps, ground, answers):
    require(rc == 0 and stderr == b"", "child process")
    require(fresh == frozen[RAW], "fresh CSV")
    require(fingerprints(stdout, ground), "fingerprints")
    text = stdout.decode("ascii").splitlines()
    require([x for x in text if x.startswith("Different maps:")] == [maps], "map counts")
    require([x for x in text if re.match(r"^P\d+", x)] ==
            [f"P{i} " + ("HELD" if answers[f"P{i}"] else "REFUTED")
             for i in range(1, 11)], "printed predictions")
    require(stdout == frozen[LOG], "full stdout")


def replay(sabotage):
    frozen = inputs(ROOT)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        for name, data in frozen.items():
            if name.endswith(".py"):
                file = root / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(data)
        # The new directory contains only the three pinned sources. No
        # previous raw.csv, log, package search path or inherited credentials.
        child = subprocess.run([sys.executable, "-I", "-B", "-S", RUN, "--save"],
                               cwd=root, env={}, capture_output=True, timeout=1800)
        require(child.returncode == 0 and not child.stderr, "fresh run failed")
        fresh = (root / RAW).read_bytes()
        original = runpy.run_path(str(root / RUN))
        maps = count_maps(original["one"])
        ground, answers = accounting(frozen[RAW], original)
        stdout = child.stdout
        if sabotage:
            wrong = b"Different maps: small scattered 73, small patches 231, large scattered 59, large patches 127"
            stdout = stdout.replace(maps.encode(), wrong, 1)
            require(stdout != child.stdout, "sabotage not applied")
        print("Fingerprint-only rival:", fingerprints(stdout, ground))
        validate(child.returncode, child.stderr, fresh, stdout, frozen, maps, ground, answers)
        print(maps)
        print("Fresh CSV 7680 rows:", sha(fresh))
        print("Fresh stdout 67 lines:", sha(stdout))
        print("162 totals, 108 G3a, 27 G3b; GROUND", ground)
        print("P1-P10: exact set, all HELD; G1/G2 replayed, not independently proved")


def main():
    try:
        require(sys.argv[1:] in ([], ["--sabotage"]), "arguments")
        replay(bool(sys.argv[1:]))
    except Exception as exc:
        print("GATE: FAIL", str(exc))
        return 1
    print("GATE: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
