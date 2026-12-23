"""note082 A10 C9.2: lists every registered fixture (C8 manifest, C8.1 and C9.1 controls, the C1-C5 fixture tree) in
which a decision verifies a policy-log prefix containing a row whose at is later than its own (G14). Reads fixtures only;
imports neither the examiner nor the librarian."""
import json, re, sys, hashlib
sys.path.insert(0, 'scripts')
import note082_a10_c8_manifest as G
TS = re.compile(r'\A[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z\Z')
def scan(files):
    led = files.get('ledger.jsonl'); log = files.get('policy_log.jsonl')
    if led is None or log is None: return []
    lines = led.split(b'\n'); 
    if lines and lines[-1] == b'': lines = lines[:-1]
    loglines = log.split(b'\n')
    if loglines and loglines[-1] == b'': loglines = loglines[:-1]
    hits = []
    for i, l in enumerate(lines):
        try: r = json.loads(l)
        except Exception: continue
        if not isinstance(r, dict) or r.get('event') in (None, 'QUARANTINE') or i < 2: continue
        p = r.get('plog'); at = r.get('at')
        if not (isinstance(p, list) and len(p) == 2 and type(p[0]) is int and isinstance(at, str) and TS.match(at)): continue
        n = p[0]
        if n < 1 or n > len(loglines): continue
        if hashlib.sha256(b''.join(x + b'\n' for x in loglines[:n])).hexdigest() != p[1]: continue
        for x in loglines[:n]:
            try: a = json.loads(x).get('at')
            except Exception: continue
            if isinstance(a, str) and TS.match(a) and a > at:
                hits.append(i); break
    return hits
def run(items, label):
    for cid, edit, B in items:
        f = G.apply_edit(edit)
        for i in scan(f):
            v = B.get('rows', {}).get(str(i))
            print(label, cid, 'row', i, 'B:', v[2] if v else 'base (RECONSTRUCTED)', 'exit', B.get('exit'))
m = json.load(open('results/note082/a10/c8/manifest.json'))
run([(c['case'], c['fixture']['edit'], c['B']) for c in m['cases']], 'C8')
for fn in ('results/note082/a10/c8/c8_1.json', 'results/note082/a10/c9/c9_1.json', 'results/note082/a10/c9/c9_2.json'):
    d = json.load(open(fn))
    run([(c['id'], c['fixture']['edit'], c['B']) for c in d['semantic_controls']], fn.split('/')[-1])
print('base hits', scan(G.apply_edit({})))
import os
root = 'results/note082/a10/fixture'
exp = {}
for fn in ('expected.json','expected_c4.json','expected_c5.json'):
    p = os.path.join('results/note082/a10', fn)
    if os.path.exists(p): exp[fn] = json.load(open(p))
for name in sorted(os.listdir(os.path.join(root, 'controls'))) + ['base']:
    d = os.path.join(root, 'controls', name) if name != 'base' else os.path.join(root, 'base')
    f = {}
    for dp, _, fs in os.walk(d):
        for x in fs:
            f[os.path.relpath(os.path.join(dp, x), d)] = open(os.path.join(dp, x), 'rb').read()
    h = scan(f)
    if h: print('C1-C5 fixture', name, 'rows', h)
print('fixture scan done')
