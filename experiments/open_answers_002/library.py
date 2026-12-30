#!/usr/bin/env python3
"""OPEN-ANSWERS-002, part 3: note 088, the last unrun test of K6. An approval is cut off the log after decisions were made under it: does the examiner notice?

Works on temporary copies of library/. The second policy B is built here and approved by nobody; the first 480 decisions are the real ones.
Standard library only.    python experiments/open_answers_002/library.py [--sabotage]
"""
import collections
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); LIB = os.path.join(ROOT, 'library'); SAB = '--sabotage' in sys.argv; UNDER_B = 100; LAST = 2697  # the ledger as it stood on 2026-12-29
sha = lambda b: hashlib.sha256(b).hexdigest(); dump = lambda o: json.dumps(o, sort_keys=True, separators=(',', ':')).encode()
read = lambda *p: open(os.path.join(LIB, *p), 'rb').read()

ledger = read('ledger.jsonl').split(b'\n')[:LAST]; first = read('policy_log.jsonl').split(b'\n')[0] + b'\n'; A = json.loads(first)['id']; recs = [json.loads(x) for x in ledger]
mine = [i for i, r in enumerate(recs) if 'plog' in r and r.get('policy') == A][-UNDER_B:]; start = recs[mine[0]]['at']; b = dict(json.loads(read('policy', A + '.json')), approved_at='2026-12-27T00:00:00Z', approval_ref='https://example.org/built-for-this-test#nobody-approved-it'); snapshot = dump(b); B = sha(snapshot)
second = dump({'at': start, 'effective_from': start, 'event': 'POLICY', 'id': B}) + b'\n'; both = first + second


def under(policy, log):
    out = list(ledger)
    for i in mine: out[i] = json.dumps(dict(recs[i], policy=policy, plog=[log.count(b'\n'), sha(log)]), sort_keys=True).encode()
    return out


def examine(case):
    log, lines, mode = case
    with tempfile.TemporaryDirectory() as d:
        lib = os.path.join(d, 'library'); shutil.copytree(LIB, lib, ignore=shutil.ignore_patterns('__pycache__')); put = lambda n, x: open(os.path.join(lib, n), 'wb').write(x)
        put('policy_log.jsonl', log); put('ledger.jsonl', b'\n'.join(lines) + b'\n'); put(os.path.join('policy', B + '.json'), snapshot)
        p = subprocess.run([sys.executable, os.path.join(lib, 'examiner.py'), os.path.join(lib, 'examiner_contract.json'), '--json'] + mode, capture_output=True, text=True); o = json.loads(p.stdout); keep = set(mine)
        tell = lambda want: collections.Counter(r[3] for r in o['rows'] if (r[0] - o['rows'][0][0] in keep) == want and r[3] not in ('UNPINNED', 'RECORD')); return p.returncode, tell(True), tell(False)


CASES = [  # name, log, ledger, mode, does the examiner object?
    ('nothing cut', both, under(B, both), [], False),
    ("B's line cut off", first, under(B, both), [], True),
    ("B's line cut off, A's line written again in its place", first + first, under(B, both), [], True),
    ("B's line and its 100 decisions cut off", first, [x for i, x in enumerate(ledger) if i not in set(mine)], [], False),
    ("B's line cut off and the 100 decisions rewritten as if A had ruled", first, under(A, first), [], False),
    ("B's line cut off, an examiner that asks only for today's rule", first, under(B, both), ['--sabotage'], False)]

if __name__ == '__main__':
    print(f'note 088: {len(mine)} of {sum("plog" in r for r in recs)} decisions put under a second, built policy B'); good = 0
    if SAB: CASES = [(n, both if want else first, x if want else under(B, both), [], want) for n, _, x, _, want in CASES]  # cuts are undone, and whole logs are cut
    with ThreadPoolExecutor(min(6, os.cpu_count() or 1)) as ex:
        for (name, *_, want), (rc, his, rest) in zip(CASES, ex.map(examine, [c[1:4] for c in CASES])):
            good += (rc != 0) == want; show = lambda c: ', '.join(f'{v} {k}' for k, v in sorted(c.items())) or 'none left'; print(f'  {name}: exit {rc}; under B: {show(his)}; others: {show(rest)}  => {"noticed" if rc else "not noticed"}')
    print(f'\n{good} of {len(CASES)} outcomes as recorded')
    sys.exit((1 if good == 0 else 2) if SAB else int(good != len(CASES)))  # with --sabotage 1: every planted fault turned its answer; 2: one was missed
