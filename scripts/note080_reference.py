#!/usr/bin/env python3
"""note080 / CGS-001 instrument: exact checker for restricted sorting networks.

Standard library only. No model, network or arm is run by this script.

Modes
  (no args)                 self-test + feasibility counts; exit 0 only if every self-test passes
  --sabotage                same, with the sorting check disabled; the self-test must then FAIL (exit 1)
  instance SEED K           print instance K's forbidden pairs for the study seed SEED
  check SEED K FILE.json    check a network (JSON list of [i, j] pairs) against instance K
                            exit 0 ACCEPT, 1 REJECT <CODE>, 2 ERROR, 3 ALARM

Problem (registered in research_notes/note080_shared_wiki_search.md):
  N = 10 wires. A comparator (i, j), 0 <= i < j < N, puts min on wire i and max on wire j.
  Adjacent pairs (j = i + 1) are always allowed, so odd-even transposition sort is always a valid
  baseline. Every non-adjacent pair is forbidden independently with probability P_FORBID, drawn from
  a SHA-256-seeded RNG. A network is ACCEPTED iff it is well formed, uses no forbidden pair, and sorts
  all 2**N inputs of 0s and 1s (0-1 principle). Score = number of comparators (lower is better).
"""
import argparse
import hashlib
import itertools
import json
import random
import sys

N = 10
P_FORBID = 0.5
INSTANCES = 3
KNOWN_OPTIMUM_UNRESTRICTED = {10: 29}   # Codish, Cruz-Filipe, Frank, Schneider-Kamp (arXiv:1405.5754)
DEV_SEEDS = 1000                        # feasibility only; the dev namespace never equals a study seed

SABOTAGE = False


def instance(seed, k, n=N, p=P_FORBID, namespace="cgs-001"):
    """Forbidden non-adjacent pairs for instance k of the given seed. Deterministic on every platform."""
    h = hashlib.sha256(f"{namespace}|{seed}|{k}".encode()).hexdigest()
    rng = random.Random(int(h, 16))
    return sorted((i, j) for i in range(n) for j in range(i + 2, n) if rng.random() < p)


def sorts_all_01(network, n):
    """Bit-parallel 0-1 check: wire w holds one bit per input vector (2**n of them)."""
    if SABOTAGE:
        return True
    full = 1 << n
    wires = []
    for w in range(n):
        bits = 0
        for v in range(full):
            if (v >> w) & 1:
                bits |= 1 << v
        wires.append(bits)
    for i, j in network:
        a, b = wires[i], wires[j]
        wires[i], wires[j] = a & b, a | b
    # sorted ascending: a 1 on wire w forces a 1 on wire w+1, for every input vector
    return all(wires[w] & ~wires[w + 1] == 0 for w in range(n - 1))


def check(network, n=N, forbidden=()):
    """Return (accepted, reason). Fail-closed: anything not proven valid is rejected.
    A rejected reason always starts with one code: MALFORMED, RANGE, FORBIDDEN, UNSORTED or ALARM."""
    forb = set(map(tuple, forbidden))
    if not isinstance(network, list):
        return False, "MALFORMED not a list"
    pairs = []
    for c in network:
        if (not isinstance(c, (list, tuple)) or len(c) != 2
                or not all(isinstance(x, int) and not isinstance(x, bool) for x in c)):
            return False, f"MALFORMED comparator {c!r}"
        i, j = c
        if not (0 <= i < j < n):
            return False, f"RANGE out of range or i >= j: {c!r}"
        if (i, j) in forb:
            return False, f"FORBIDDEN pair {c!r}"
        pairs.append((i, j))
    if not sorts_all_01(pairs, n):
        return False, "UNSORTED does not sort every 0-1 input"
    if n in KNOWN_OPTIMUM_UNRESTRICTED and len(pairs) < KNOWN_OPTIMUM_UNRESTRICTED[n]:
        return False, "ALARM below the proven unrestricted optimum; checker or input defect"
    return True, f"size {len(pairs)}"


def transposition(n):
    return [(i, i + 1) for r in range(n) for i in range(r % 2, n - 1, 2)]


def batcher_pruned(n):
    """Batcher odd-even merge sort built for the next power of two, comparators touching wires >= n dropped."""
    m = 1
    while m < n:
        m *= 2
    net = []
    p = 1
    while p < m:
        k = p
        while k >= 1:
            for j in range(k % p, m - k, 2 * k):
                for i in range(min(k, m - j - k)):
                    if (i + j) // (2 * p) == (i + j + k) // (2 * p):
                        net.append((i + j, i + j + k))
            k //= 2
        p *= 2
    return [(i, j) for i, j in net if j < n]


def sorts_by_permutations(network, n):
    """Independent oracle: apply the network to every permutation of range(n)."""
    target = list(range(n))
    for perm in itertools.permutations(range(n)):
        x = list(perm)
        for i, j in network:
            if x[i] > x[j]:
                x[i], x[j] = x[j], x[i]
        if x != target:
            return False
    return True


def selftest():
    results = {}
    base = [list(c) for c in transposition(N)]
    t_inst = instance("selftest", 0)
    results["T1 baseline size"] = len(base)
    results["T1 baseline accepted (unrestricted, test instance)"] = (check(base)[0], check(base, forbidden=t_inst)[0])
    deletions = [check(base[:x] + base[x + 1:])[0] for x in range(len(base))]
    results["T2 single deletions rejected"] = f"{deletions.count(False)} of {len(base)}"
    bat = batcher_pruned(N)
    results["T3 pruned Batcher size, accepted"] = (len(bat), check(bat)[0])
    fp = t_inst[0]
    results["T4 forbidden pair rejected"] = check([list(fp)] + base, forbidden=t_inst)
    # each malformed comparator is prepended to a valid network, so only the well-formedness rules can reject it
    bad = [[[1, 0]] + base, [[0, 10]] + base, [[0, 1.0]] + base, [[True, 2]] + base, "x", [[0, 1, 2]] + base]
    results["T5 malformed rejected"] = f"{sum(not check(b)[0] for b in bad)} of {len(bad)}"
    # T6: bit-parallel checker vs permutation oracle on seeded random 6-wire networks
    rng = random.Random(80)
    agree = acc = 0
    trials = 300
    for _ in range(trials):
        # random prefix + a full transposition network (always sorts), then maybe delete one comparator,
        # so roughly half the cases sort and half do not
        net = [tuple(sorted(rng.sample(range(6), 2))) for _ in range(rng.randint(0, 6))] + transposition(6)
        if rng.random() < 0.5:
            del net[rng.randrange(len(net))]
        a = sorts_all_01(net, 6)
        b = sorts_by_permutations(net, 6)
        agree += a == b
        acc += b
    results["T6 agree with permutation oracle (n=6)"] = f"{agree} of {trials}; oracle-accepted {acc}"
    # T7: the ALARM branch is reachable. Force the sort check to pass on a 1-comparator network; it must
    # come back as ALARM, never as an accept. (Skipped under --sabotage, which is what it simulates.)
    global SABOTAGE
    saved, SABOTAGE = SABOTAGE, True
    alarm = check([[0, 1]])
    SABOTAGE = saved
    results["T7 forced pass below 29 gives ALARM"] = alarm[1].split()[0]
    ok = (results["T1 baseline accepted (unrestricted, test instance)"] == (True, True)
          and deletions.count(False) == len(base)
          and results["T3 pruned Batcher size, accepted"][1]
          and results["T4 forbidden pair rejected"][0] is False
          and sum(not check(b)[0] for b in bad) == len(bad)
          and agree == trials and 0 < acc < trials
          and alarm[0] is False and alarm[1].startswith("ALARM "))
    return ok, results


def feasibility():
    bat = set(batcher_pruned(N))
    nonadj = N * (N - 1) // 2 - (N - 1)
    bat_nonadj = sum(1 for i, j in bat if j - i >= 2)
    counts, batcher_blocked = [], 0
    for s in range(DEV_SEEDS):
        f = set(instance(f"dev-{s}", 0))
        counts.append(len(f))
        batcher_blocked += bool(f & bat)
    return {
        "non-adjacent pairs": nonadj,
        "pruned Batcher distinct non-adjacent pairs": bat_nonadj,
        "dev instances": DEV_SEEDS,
        "forbidden count min/mean/max": (min(counts), round(sum(counts) / len(counts), 2), max(counts)),
        "dev instances where pruned Batcher uses a forbidden pair": batcher_blocked,
        "P(Batcher survives) if independent": round((1 - P_FORBID) ** bat_nonadj, 6),
    }


def main():
    global SABOTAGE
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sabotage", action="store_true", help="disable the sorting check; self-test must fail")
    sub = ap.add_subparsers(dest="cmd")
    pi = sub.add_parser("instance")
    pi.add_argument("seed")
    pi.add_argument("k", type=int)
    pc = sub.add_parser("check")
    pc.add_argument("seed")
    pc.add_argument("k", type=int)
    pc.add_argument("file")
    a = ap.parse_args()
    SABOTAGE = a.sabotage
    if a.cmd == "instance":
        f = instance(a.seed, a.k)
        print(json.dumps({"n": N, "instance": a.k, "forbidden": f, "count": len(f)}))
        return 0
    if a.cmd == "check":
        try:
            with open(a.file) as fh:
                net = json.load(fh)
        except (OSError, ValueError) as e:
            print(f"ERROR unreadable: {e}")
            return 2
        ok, why = check(net, forbidden=instance(a.seed, a.k))
        print(("ACCEPT " if ok else "REJECT ") + why)
        # exit codes: 0 ACCEPT, 1 REJECT, 2 ERROR (could not check), 3 ALARM (checker or input defect)
        return 0 if ok else (3 if why.startswith("ALARM ") else 1)
    ok, res = selftest()
    print(f"note080 instrument  N={N}  P_FORBID={P_FORBID}  sabotage={SABOTAGE}")
    for k, v in res.items():
        print(f"  {k}: {v}")
    feas = feasibility()
    print("FEASIBILITY (dev seeds only; no study seed exists yet)")
    for k, v in feas.items():
        print(f"  {k}: {v}")
    digest = hashlib.sha256(json.dumps([res, feas], sort_keys=True, default=str).encode()).hexdigest()
    print(f"DIGEST {digest}")
    print("SELFTEST PASS" if ok else "SELFTEST FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
