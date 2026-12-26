"""Generate a complete panel in memory, validate, then report. No network."""
import argparse
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
import sys

from engine import LAYOUTS, POLICIES, SEEDS, Marks, choose, collect, draw_table, pilot, run

RECORDED = (("HELD", "HELD", "REFUTED"),
            "eae55552093b7151bdb52d5d6702aee698aa7d2dd8f676aebd921ca481a948bf")
COLUMNS = ("layout", "seed", "policy", "found160", "coverage", "found40", "active", "changed")
KEYS = [(l, s, p) for l in LAYOUTS for s in SEEDS for p in POLICIES]


def require(ok, why):
    if not ok:
        raise ValueError(why)


def probes(sabotage):
    clear = (False,) * 4
    # One adjacent scent direction is preferred only at the two-find boundary.
    for n, expected in [(1, (0, False, False)), (2, (1, True, True))]:
        got = choose("switch", clear, clear, (1, 3, 1, 1), n, 0.0, sabotage=sabotage)
        require(got == expected, f"switch probe: nearby={n} expected={expected} got={got}")
    for p in POLICIES:
        require(choose(p, clear, clear, (0,) * 4, 0, 0.75)[0] == 3, "zero scent")
    marks = Marks()
    marks.advance(1, [pilot.cell(0, 0)])
    for t in range(2, 21):
        marks.advance(t, [])
    require(marks.strength[pilot.cell(39, 0)] == 4 and marks.count[pilot.cell(0, 36)] == 1
            and marks.count[pilot.cell(0, 35)] == 0, "wrap or lifetime")
    marks.advance(21, [])
    require(not any(marks.count) and not any(marks.strength), "stale trace")
    left = {17, 18}
    require(collect(left, [17] * 8) == [17] and left == {18}, "double collection")


def generate():
    rows, kinds = [], {}
    for layout in LAYOUTS:
        seen = set()
        for seed in SEEDS:
            targets = pilot.world(seed, layout)
            seen.add(frozenset(targets))
            draws = draw_table(seed)
            for p in POLICIES:
                scores = run(targets, draws, p)
                if seed <= 2002 and p in POLICIES[:3]:
                    require(scores[:3] == pilot.run(targets, draws, p), f"pilot {layout} {seed} {p}")
                rows.append((layout, seed, p, *scores))
        kinds[layout] = len(seen)
    return rows, kinds


def validate(rows):
    require(isinstance(rows, list) and len(rows) == len(KEYS), "missing or extra rows")
    for key, row in zip(KEYS, rows):
        require(isinstance(row, tuple) and len(row) == len(COLUMNS) and row[:3] == key
                and type(row[1]) is int, "bad key, duplicate or order")
        require(all(type(n) is int for n in row[3:]), "malformed count")
        found, cells, early, active, changed = row[3:]
        require(0 <= early <= found <= 80 and max(1, found) <= cells <= 1281
                and 0 <= changed <= active <= 1280 and (key[2] == "switch" or active == 0),
                "impossible count")
    require(any(r[-1] for r in rows), "no changed switch actions")


def csv_bytes(rows):
    stream = StringIO(newline="")
    out = csv.writer(stream, lineterminator="\n")
    out.writerow(COLUMNS)
    out.writerows(rows)
    return stream.getvalue().encode("ascii")


def thresholds(delta):
    return tuple("HELD" if v >= floor else "REFUTED"
                 for v, floor in zip(delta, (410, -204, 205), strict=True))


def report(rows, kinds):
    validate(rows)
    digest = sha256(csv_bytes(rows)).hexdigest()
    scores = {(l, s, p): f for l, s, p, f, *_ in rows}
    total = {}
    print("controls OK: switch boundary, zero scent, wrap, expiry, shared pickup; 18 pilot matches")
    print("layout policy targets/20480 found% mean_cells mean_found40 active changed")
    for l in LAYOUTS:
        print(f"{l}: {kinds[l]} distinct target sets / {len(SEEDS)}")
        for p in POLICIES:
            values = [r[3:] for r in rows if r[0] == l and r[2] == p]
            n, cells, early, active, changed = map(sum, zip(*values))
            total[l, p] = n
            print(f"{l} {p} {n} {n/204.8:.4f} {cells/256:.3f} {early/256:.3f} {active} {changed}")
        for p in ("avoid", "combine"):
            diffs = [scores[l, s, "switch"] - scores[l, s, p] for s in SEEDS]
            w, t, b = sum(d > 0 for d in diffs), diffs.count(0), sum(d < 0 for d in diffs)
            print(f"{l} switch vs {p} wins/ties/losses {w}/{t}/{b}")
    pooled = {p: sum(total[l, p] for l in LAYOUTS) for p in POLICIES}
    best = max(POLICIES[:-1], key=pooled.get)
    print(f"pooled switch {pooled['switch']}/40960; best fixed {best} {pooled[best]}/40960")
    delta = (total["clustered", "switch"] - total["clustered", "avoid"],
             total["uniform", "switch"] - total["uniform", "avoid"],
             pooled["switch"] - pooled[best])
    outcomes = thresholds(delta)
    for i, (d, outcome, bound, denom) in enumerate(zip(delta, outcomes, (410, -204, 205),
                                                      (20480, 20480, 40960)), 1):
        print(f"P{i} {outcome}: {d:+d} targets ({100*d/denom:+.4f} pp), required >= {bound:+d}")
    print(f"VERDICT {outcomes.count('HELD')} of 3 as registered")
    print("DIGEST", digest)
    return outcomes, digest


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--sabotage", action="store_true", help="disable the switch; expect exit 1")
    cli.add_argument("--out", type=Path, help="create a NEW CSV, never overwrite")
    args = cli.parse_args()
    probes(args.sabotage)
    if args.sabotage:
        print("SABOTAGE SURVIVED", file=sys.stderr)
        return 2
    rows, kinds = generate()
    result = report(rows, kinds)
    if RECORDED is not None:
        require(result == RECORDED, "recorded predictions or digest differ")
    if args.out:
        with args.out.open("xb") as stream:
            stream.write(csv_bytes(rows))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError) as error:
        print("UNVERIFIED:", error, file=sys.stderr)
        sys.exit(1)
