#!/usr/bin/env python3
"""RECHECK-007: the papers our texts cite that CITE-001 did not cover. Exploratory, 2026-12-30.

The papers were looked up by hand (Claude, with a page reader) and stored in results/recheck_007/lookups.json. This script needs no
network. It checks that our words still stand in the file, that the paper's number stands there too, and that every name and year our
words give belong to the paper. It also computes the counterexample for note 042. Standard library. --sabotage swaps the papers around.
"""
import json
import math
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BAD = '--sabotage' in sys.argv
rows = json.loads((ROOT / 'results/recheck_007/lookups.json').read_text(encoding='utf-8'))


def plain(s):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower())


if BAD:                                              # every paper gets the data of the one before it
    keep = [(r['authors'], r['title'], r['year']) for r in rows]
    for r, (a, t, y) in zip(rows, keep[-1:] + keep[:-1]):
        r['authors'], r['title'], r['year'] = a, t, y

bad = 0
count = {}
for r in rows:
    text = (ROOT / r['file']).read_text(encoding='utf-8')
    linked = r['verdict'] != 'WRONG' and not r.get('no_address')  # an entry without an address has no number to find
    problem = []
    if plain(r['our_words']) not in plain(text):
        problem.append('our words no longer stand in the file')
    if linked and not (r['id'] in text or '9780197501665' in text and r['id'] == '2105.02314'):
        problem.append('the number is not in the file')
    names = re.match(r"([A-Z][\w-]+(?:, [A-Z]\w+)*(?: (?:and|&) [A-Z]\w+)?)(?= et al| and others|, \d{4}| \d{4}|$)", r['our_words'])
    names = r['our_names'] if 'our_names' in r else re.findall(r'[A-Z][\w-]+', names.group(1)) if names and ' ' in r['our_words'] and r['verdict'] == 'RIGHT' else []
    names = [n for n in names if n not in ('Do', 'Detection', 'Voting', 'Bayesian', 'Learning', 'One', 'Cogitate', 'Consortium')]
    if any(plain(n) not in plain(text) for n in names):
        problem.append('a name is not in the file')
    if any(plain(n) not in plain(' '.join(r['authors'])) for n in names):
        problem.append(f'names {names} are not all authors')
    said = [int(y) for y in re.findall(r'\b(?:19|20)\d\d\b', r['our_words'])] if r['verdict'] == 'RIGHT' else []
    if said and said[-1] - r['year'] not in (0, 1):  # online in one year, in print in the next
        problem.append(f"the year is {r['year']}")
    if BAD and not names and plain(r['our_words']) not in plain(r['title']):
        problem.append('our words are not in the title')  # with the papers swapped, title words must not match either
    count[r['verdict']] = count.get(r['verdict'], 0) + 1
    bad += bool(problem)
    if problem or r['verdict'] != 'RIGHT':
        print(f"{r['verdict']:5} {r['id']}: {r['file'].split('/')[-1]}" + (f" | {r['note']}" if r.get('note') else '') + (f"  PROBLEM: {'; '.join(problem)}" if problem else ''))
print(f'\n{len(rows)} looked up: {count}; {bad} with a problem')
late = [r for r in rows if r.get('added')]
print(f"second batch: {len(late)}, of which {sum(bool(r.get('no_address')) for r in late)} without an address in our file")

# note 042, "the Fisher-Rao metric ... becomes the Wasserstein distance": two certain outcomes, a near and a far pair
fisher_rao = lambda p, q: 2 * math.acos(sum(math.sqrt(a * b) for a, b in zip(p, q)))
wasserstein = lambda p, q, x: sum(abs(sum(p[:i + 1]) - sum(q[:i + 1])) * (x[i + 1] - x[i]) for i in range(len(x) - 1))
one, two = (1.0, 0.0), (0.0, 1.0)
near, far = (0, 1), (0, 10 if not BAD else 1)
f, w = fisher_rao(one, two), (wasserstein(one, two, near), wasserstein(one, two, far))
print(f'note 042: outcomes 1 apart and {far[1]} apart. Fisher-Rao {f:.4f} and {f:.4f}, Wasserstein {w[0]:.4f} and {w[1]:.4f}')
sys.exit(bool(bad) or w[0] == w[1])
