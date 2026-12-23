"""KERNEL-BOARD-002. Python 3.12. Run from any directory, no dependencies.

OpenAI ChatGPT (Codex, GPT-6) under Chad Holland's direction. Review and
responsibility are documented in docs/KERNEL-BOARD-002_PREREG.md.
"""
import argparse
import csv
import hashlib
import importlib.util
import io
import itertools
import platform
import sys
from pathlib import Path
from unittest.mock import patch

BASE = Path(__file__).resolve().parents[1] / "kernel_board_001"
INPUTS = {
    "pilot.py": "eca6d68fba7b6001f31a55fb61941869eb6a7638d1895d0eaa9ba4dade5bc307",
    "timings.csv": "b2095a799a42102aaee6d1d5ccf223786f92c66647ff2406f7eeb0da63c21a04",
    "repeat2/timings.csv": "5c0f31a3329fd3ac0f56a79efc5ed509dc0e0dc1f3d8747febad16679076da01",
    "repeat3/timings.csv": "55bdc450a6744afcdf66d402b568ccc730bb08f91ce18252e9eea49a8f5bf122",
    "repeat4/timings.csv": "85738b99b5d1abe8d6f5be4e1beb4b073c409338a6079ff5e3aaeb99df1dad11",
}
ARMS = ("private", "coordinates", "shared")
CELLS = tuple(itertools.product(range(1, 5), (1, 3)))
TRIALS = range(300, 500)
EXPECTED = {(t, d, i, a) for t, d in CELLS for i in TRIALS for a in ARMS}
RECORDED = (('HELD', 'HELD', 'HELD', 'REFUTED'),
            "532ddda860f7c1d4ec840dec97dbb33fece84bc6e0d6d03c793d48efc973ce98")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inputs(base=BASE):
    for name, expected in INPUTS.items():
        require(hashlib.sha256((base / name).read_bytes()).hexdigest() == expected,
                f"input mismatch {name}")
    spec = importlib.util.spec_from_file_location("pilot", base / "pilot.py")
    p = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(p)
    return p, [p.load_times(base / f) for f in INPUTS if f.endswith(".csv")]


def visibility(original, sabotage):
    def view(log, role, rnd, delay, mode, search):
        if mode != "coordinates":
            return original(log, role, rnd, delay, mode, search)
        history = original(log, role, rnd, delay, "shared", search)
        if not sabotage:
            for item in history:
                if item["role"] != role:
                    item["ns"] = None
        return history
    return view


def metrics(tiles):
    require(len(tiles) == 18, "expected 18 proposals")
    u = len(set(tiles))
    s = sum(3 - len(set(tiles[i:i+3])) for i in range(0, 18, 3))
    return u, s, 18 - u - s


def simulate(p, tables, sabotage):
    data = {}
    with patch.object(p, "visible", visibility(p.visible, sabotage)):
        for table, delay in CELLS:
            search, holdout = tables[table - 1]
            for trial, arm in itertools.product(TRIALS, ARMS):
                key = table, delay, trial, arm
                log = []
                result = p.run_team(trial, delay, arm, (search, holdout), log.append)
                tiles = tuple(e["tile"] for e in log)
                u, s, r = metrics(tiles)
                for j, item in enumerate(log):
                    rnd, worker = j // 3 + 1, j % 3
                    require((item["role"], item["round"], item["seed"], item["status"]) ==
                            ("ABC"[worker], rnd, 10000+100*trial+10*rnd+worker, "proposal")
                            and tiles[j] in search, f"bad event {key} {j}")
                winner = min(tiles, key=lambda t: (search[t], t))
                ns = holdout[winner]
                hit = int(10 * ns <= 11 * min(holdout.values()))
                require((result["unique"], result["rows"], result["cols"],
                         result["holdout_ns"], result["hit"]) == (u, *winner, ns, hit),
                        f"selector mismatch {key}")
                require(key not in data, f"duplicate key {key}")
                data[key] = (u, s, r, *winner, ns, hit, tiles)
    return data


def serialize(data):
    require(data.keys() == EXPECTED, "incomplete or unexpected team keys")
    f = io.StringIO()
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(["table", "delay", "trial", "arm", "U", "S", "R", "rows",
                     "cols", "holdout_ns", "hit", "tiles_in_round_then_ABC_order"])
    for k in sorted(data):
        *fields, path = data[k]
        writer.writerow([*k, *fields, " ".join(f"{x}x{y}" for x, y in path)])
    return f.getvalue().encode("ascii")


def verdict(cells):
    require(set(cells) == set(CELLS), "expected all eight cells")
    tests = (
        all(c["C"] > c["S"] for c in cells.values()),
        all(c["C"] > c["P"] for c in cells.values()),
        all(c["prefix"] == 200 and c["R"] == 0 for c in cells.values()),
        all(c["CH"] >= c["SH"] for c in cells.values()),
    )
    return tuple("HELD" if value else "REFUTED" for value in tests)


def compare(data):
    require(data.keys() == EXPECTED, "incomplete or unexpected team keys")
    print("teams", len(data), "decisions", len(data)*18,
          "distinct ordered paths", len({r[-1] for r in data.values()}))
    print("t d | P C S each U,same-round,cross-round,hits,misses,paths | C vs S U +/=/- | hits C-only/S-only/both/neither | equal prefixes | identical paths")
    cells = {}
    for t, d in CELLS:
        batches = [[data[t, d, i, a] for i in TRIALS] for a in ARMS]
        counts = []
        for batch in batches:
            hits = sum(r[6] for r in batch)
            counts.append((*[sum(r[j] for r in batch) for j in (0, 1, 2)],
                           hits, len(batch)-hits, len({r[-1] for r in batch})))
        p, c, s = counts
        pairs = list(zip(batches[1], batches[2], strict=True))
        diffs = [(x[0] > y[0]) - (x[0] < y[0]) for x, y in pairs]
        hits = [(x[6], y[6]) for x, y in pairs]
        prefix = sum(x[-1][:3*d] == y[-1][:3*d] for x, y in pairs)
        same = sum(x[-1] == y[-1] for x, y in pairs)
        cells[t, d] = dict(P=p[0], C=c[0], S=s[0], CH=c[3], SH=s[3],
                           prefix=prefix, R=c[2]+s[2], same=same)
        print(t, d, "|", *[",".join(map(str, a)) for a in counts], "|",
              *(diffs.count(v) for v in (1, 0, -1)), "|",
              *(hits.count(v) for v in ((1, 0), (0, 1), (1, 1), (0, 0))),
              "|", prefix, "|", same)
    print("C minus S total U by cell", *[v["C"]-v["S"] for v in cells.values()])
    print("C minus P total U by cell", *[v["C"]-v["P"] for v in cells.values()])
    print("C minus S hits by cell", *[v["CH"]-v["SH"] for v in cells.values()])
    return cells


def check_pin(outcomes, digest, recorded):
    if (outcomes, digest) != recorded:
        print("RECORDED OUTCOME MISMATCH")
        return 1
    print("RECORDED OUTCOME reproduced")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sabotage", action="store_true")
    ap.add_argument("--csv", type=Path, help="write a new file only")
    args = ap.parse_args()
    print(platform.python_implementation(), platform.python_version(), sys.platform)
    require(sys.version_info[:2] == (3, 12) and platform.python_implementation() == "CPython"
            and sys.platform == "linux", "requires CPython 3.12 on Linux")
    p, tables = inputs()
    if args.sabotage:
        print("SABOTAGE Coordinates receives the full Shared view")
    data = simulate(p, tables, args.sabotage)
    raw = serialize(data)
    cells = compare(data)
    outcomes = verdict(cells)
    digest = hashlib.sha256(raw + (" ".join(outcomes)+"\n").encode("ascii")).hexdigest()
    for idx, outcome in enumerate(outcomes, 1):
        print(f"P{idx}", outcome)
    print("VERDICT", outcomes.count("HELD"), "of", len(outcomes), "as registered")
    print("DIGEST", digest)
    if args.csv is not None:
        with args.csv.open("xb") as f:
            f.write(raw)
    if args.sabotage:
        require(all(c["same"] == 200 for c in cells.values()) and outcomes[0] == "REFUTED",
                "sabotage failed to induce the expected tie")
        return 1
    return check_pin(outcomes, digest, RECORDED)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyError, OSError, ValueError, csv.Error, TypeError, IndexError) as exc:
        print("COULD NOT RUN AS REGISTERED", exc)
        sys.exit(2)
