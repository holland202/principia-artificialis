"""SWAY-ELASTIC-001: optional probes, not real SWAY outcomes. Python 3.10+.
ChatGPT (OpenAI GPT-6.2), self-test. Human validation/editing: none.
Responsibility: Chad Holland, direction only. See docs/SWAY-ELASTIC-001_PREREG.md.
"""
import argparse
import hashlib
import json
import sys
from functools import lru_cache
from itertools import combinations, product
from math import comb

FILES = tuple(range(8))
CAPS = (6, 8, 10, 16)
ARMS = ("SPREAD", "FIFO", "FLAGS", "RESERVE", "SPLIT")
MIXED, ALIGNED = "1011", "1020"  # marked E, quiet E, marked L, quiet L
EXAMPLES = {"E.L.L...": "A", "..LEE...": "B", "....ELL.": "C"}
METRICS = ("batches", "checks", "early", "late", "all_late", "all_three", "none")
RECORDED = (
    ("REFUTED", "HELD", "HELD", "HELD", "HELD", "HELD", "HELD"),
    "668d7d1327671ec415120696ebe2162180d36a46619d77622354652bb195c170",
)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


@lru_cache(None)
def route(flags, arm):
    """Return pairs (file, probe number); stop a file when the probe reports a hit."""
    require(len(flags) == 4 and flags in MASKS and arm in ARMS, "unknown route")
    quiet = tuple(i for i in FILES if i not in flags)
    if arm == "SPREAD":
        return tuple((i, k) for k in (1, 2) for i in FILES)
    order = {
        "FIFO": FILES,
        "FLAGS": flags + quiet,
        "RESERVE": flags[:3] + quiet[:1] + flags[3:] + quiet[1:],
        "SPLIT": flags[:2] + quiet[:2] + flags[2:] + quiet[2:],
    }[arm]
    require(tuple(sorted(order)) == FILES, "incomplete route")
    return tuple((i, k) for i in order for k in (1, 2))


def spend(plan, cap, probe, log=None):
    # This function sees only a hit bit at the moment a unit is spent.
    require(cap in CAPS, "unknown cap")
    found = set()
    used = 0
    for i, k in plan:
        if used == cap:
            break
        if i in found:
            continue
        hit = probe(i, k)
        require(type(hit) is bool, "invalid observation")
        used += 1
        if log is not None:
            log.append(f"{i}.{k}" + ("+" if hit else "-"))
        if hit:
            found.add(i)
    return found, used


MASKS = tuple(combinations(FILES, 4))


def layouts():
    for affected in combinations(FILES, 3):
        for depths in product("EL", repeat=3):
            case = ["."] * 8
            for i, depth in zip(affected, depths):
                case[i] = depth
            yield "".join(case)


def check_case(case):
    require(isinstance(case, str) and len(case) == 8 and
            set(case) <= set(".EL") and case.count(".") == 5, "bad layout")


def possible_cells():
    # Independently count by choosing the affected indices in each half.
    counts = {}
    for a, b, c, d in product(range(4), repeat=4):
        if a + b + c + d == 3:
            counts[f"{a}{b}{c}{d}"] = (comb(8, 4) * comb(4, a) * comb(4-a, c)
                                       * comb(4, b) * comb(4-b, d))
    return counts


def simulate(sabotage=False):
    sizes = possible_cells()
    table = {f"{cap}/{arm}/{cell}": [0]*len(METRICS)
             for cap in CAPS for arm in ARMS for cell in sizes}
    traces = {}
    disagreements = 0
    cases = list(layouts())
    require(len(cases) == len(set(cases)) == 448 and len(set(MASKS)) == 70,
            "missing or repeated layouts")
    for case in cases:
        check_case(case)
        early = {i for i in FILES if case[i] == "E"}
        late = {i for i in FILES if case[i] == "L"}

        def probe(i, k):
            return case[i] == ("E" if k == 1 else "L")

        for flags in MASKS:
            a, c = len(early.intersection(flags)), len(late.intersection(flags))
            cell = f"{a}{len(early)-a}{c}{len(late)-c}"
            for cap in CAPS:
                hits = {}
                record = cap == 8 and flags == FILES[:4] and case in EXAMPLES
                for arm in ARMS:
                    plan = route(flags, "FLAGS" if sabotage and arm == "RESERVE" else arm)
                    log = [] if record else None
                    found, used = spend(plan, cap, probe, log)
                    require(used == min(cap, 16-len(early)), "incorrect spend")
                    require(found <= early | late, "impossible hit")
                    hits[arm] = found
                    if record:
                        traces[EXAMPLES[case]+"/"+arm] = " ".join(log)
                    row = table[f"{cap}/{arm}/{cell}"]
                    row[0] += 1
                    row[1] += used
                    row[2] += len(found & early)
                    row[3] += len(found & late)
                    row[4] += bool(late) and late <= found
                    row[5] += len(found) == 3
                    row[6] += not found
                if cap == 10 and cell == MIXED:
                    disagreements += hits["FLAGS"] != hits["RESERVE"]
    return dict(metrics=METRICS, cells=table, p5=disagreements, traces=traces)


def score(data):
    sizes = possible_cells()
    table = data["cells"]
    require(set(table) == {f"{b}/{r}/{s}" for b in CAPS for r in ARMS for s in sizes},
            "incomplete cells")
    require(set(data["traces"]) == {k+"/"+r for k in EXAMPLES.values() for r in ARMS},
            "missing trace")
    require(type(data["p5"]) is int and 0 <= data["p5"] <= sizes[MIXED], "bad P5")
    totals = {}
    for cap in CAPS:
        for arm in ARMS:
            rows = []
            for s, n in sizes.items():
                row = table[f"{cap}/{arm}/{s}"]
                e = int(s[0]) + int(s[1])
                require(len(row) == len(METRICS) and all(type(x) is int and x >= 0 for x in row)
                        and row[:2] == [n, n*min(cap, 16-e)] and row[2] <= e*n
                        and row[3] <= (3-e)*n and max(row[4:]) <= n, "invalid cell")
                rows.append(row)
            totals[cap, arm] = tuple(map(sum, zip(*rows)))
    r, f, q = (table[f"8/{arm}/{MIXED}"] for arm in ("RESERVE", "FLAGS", "FIFO"))
    ar, af = (table[f"8/{arm}/{ALIGNED}"] for arm in ("RESERVE", "FLAGS"))
    checks = (
        r[4] >= q[4],
        f[4] == 0 < r[4],
        r[5] > f[5] and r[2]+r[3] < f[2]+f[3],
        af[5] == af[0] and ar[5] < ar[0],
        data["p5"] == 0,
        all(totals[b, arm] == totals[b, "FIFO"] for b in CAPS for arm in ARMS[2:]),
        all(totals[16, arm][5] == 31360 for arm in ARMS)
        and all(table[f"8/SPREAD/{s}"][2:4] == [(int(s[0])+int(s[1]))*n, 0]
                for s, n in sizes.items())
    )
    return tuple("HELD" if x else "REFUTED" for x in checks), totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sabotage", action="store_true")
    parser.add_argument("--json", action="store_true", help="emit canonical table instead")
    args = parser.parse_args()
    data = simulate(args.sabotage)
    outcomes, totals = score(data)
    canonical = json.dumps(data, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(canonical.encode()).hexdigest()
    if args.json:
        print(canonical)
    else:
        print("SELF-TESTED; synthetic only; sabotage =", args.sabotage)
        print("distinct batches", sum(possible_cells().values()), "strata", len(possible_cells()))
        print("panel cap arm", *METRICS, "hits")
        for panel in (MIXED, ALIGNED, "pooled"):
            for b in CAPS:
                if panel == ALIGNED and b != 8:
                    continue
                for arm in ARMS:
                    row = totals[b, arm] if panel == "pooled" else data["cells"][f"{b}/{arm}/{panel}"]
                    print(panel, b, arm, *row, row[2]+row[3])
        print("mixed cap 10 FLAGS vs RESERVE different found sets", data["p5"])
        for k, v in sorted(data["traces"].items()):
            print(k, v)
        for i, result in enumerate(outcomes, 1):
            print(f"P{i}", result)
        print("VERDICT", outcomes.count("HELD"), "of", len(outcomes), "as registered")
        print("DIGEST", digest)
    if RECORDED is None:
        return int("REFUTED" in outcomes)
    return int((outcomes, digest) != RECORDED)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, TypeError, IndexError) as error:
        sys.exit("UNVERIFIED: " + str(error))
