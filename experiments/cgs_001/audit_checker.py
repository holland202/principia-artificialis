"""CGS-001 cross-author audit: scalar enumeration; synthetic fixtures only.
Usage: python audit_checker.py /path/to/note080_reference.py
No study seed, no study instances, no network search.
"""
import importlib.util
import itertools
import random
import sys


def verify(net, forbidden=()):
    if type(net) is not list:
        return False
    blocked = set(map(tuple, forbidden))
    for pair in net:
        if type(pair) not in (list, tuple) or len(pair) != 2:
            return False
        i, j = pair
        if type(i) is not int or type(j) is not int:
            return False
        if not 0 <= i < j < 10 or (i, j) in blocked:
            return False
    for bits in itertools.product((0, 1), repeat=10):
        row = list(bits)
        for i, j in net:
            if row[i] > row[j]:
                row[i], row[j] = row[j], row[i]
        if row != sorted(bits):
            return False
    return len(net) >= 29


def fixtures():
    rng = random.Random(80317)
    # Fixed insertion network, different from the reference odd-even baseline.
    base = [[j - 1, j] for i in range(1, 10) for j in range(i, 0, -1)]
    nonadj = [(i, j) for i in range(10) for j in range(i + 2, 10)]
    for _ in range(200):
        blocked = [p for p in nonadj if rng.randrange(2)]
        allowed = [p for p in itertools.combinations(range(10), 2) if p not in blocked]
        prefix = [list(rng.choice(allowed)) for _ in range(rng.randrange(16))]
        net = prefix + base
        yield 'random', net, blocked
        cut = rng.randrange(len(net))
        yield 'random', net[:cut] + net[cut + 1:], blocked
        yield 'random', [list(rng.choice(allowed)) for _ in range(rng.randrange(80))], blocked
        if blocked:
            yield 'random', [list(blocked[0])] + net, blocked
    for x in (None, {}, 'x', 12, True, (), [None], [[0]], [[0, 1, 2]], [[True, 2]], [[0, 1.0]], [[0, '1']], [[-1, 0]], [[0, 10]], [[2, 1]], [[1, 1]], [{'i': 0, 'j': 1}]):
        yield 'malformed', x + base if isinstance(x, list) else x, []
    yield 'control', base, []
    yield 'control', [], []
    yield 'control', base, [(0, 2)]
    yield 'control', [[0, 2]] + base, [(0, 2)]


def main():
    spec = importlib.util.spec_from_file_location('reference', sys.argv[1])
    ref = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ref)
    totals = {k: [0, 0, 0] for k in ('random', 'malformed', 'control')}
    for kind, net, blocked in fixtures():
        ours = verify(net, blocked)
        theirs = ref.check(net, n=10, forbidden=blocked)[0]
        counts = totals[kind]
        counts[0] += 1
        counts[1] += ours
        counts[2] += ours != theirs
    for kind, (n, accepted, differences) in totals.items():
        print(f'{kind}: {n} cases; accepted={accepted}; disagreements={differences}')
    print(f'TOTAL disagreements={sum(v[2] for v in totals.values())}')
    return int(any(v[2] for v in totals.values()) or not 0 < totals['random'][1] < totals['random'][0] or totals['malformed'][1] != 0 or totals['control'] != [4, 2, 0])


if __name__ == '__main__':
    sys.exit(main())
