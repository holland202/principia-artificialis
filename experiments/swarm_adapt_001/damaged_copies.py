"""SWARM-ADAPT-001: damaged copies of the registered evidence, each given to score.py from the shell. Only the untouched copy may be judged.
The first two are ChatGPT's, from its audit (note swarm/chatgpt/012). The scorer of the run commit 07f0e1d7 let both through.

  python -B experiments/swarm_adapt_001/damaged_copies.py                  all of them through score.py, standard library only, half a minute
  python -B experiments/swarm_adapt_001/damaged_copies.py --door           the three that only a walk can expose, through verify.py, which has no fingerprint of its own
  python -B experiments/swarm_adapt_001/damaged_copies.py old/score.py     through another scorer
Exit 0: every damaged copy was refused, and the untouched one was judged."""
import csv, io, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent; STORED = HERE.parents[1] / 'results/swarm_adapt_001/registered'; FILES = ('raw_a.csv', 'raw_b.csv', 'maps.jsonl.gz', 'prefix.jsonl.gz')
def rows(data): return list(csv.DictReader(io.StringIO(data.decode())))
def text(table): out = io.StringIO(); w = csv.DictWriter(out, list(table[0]), lineterminator='\n'); w.writeheader(); w.writerows(table); return out.getvalue().encode()
def add(r, *names): r.update({x: str(int(r[x]) + 1) for x in names})

def digest(d): t = rows(d['raw_b.csv']); t[0]['input_sha'] = '0' * 16; d['raw_b.csv'] = text(t)
def finds(d):
    t = rows(d['raw_b.csv']); hit = [r for r in t if (r['pair'], r['layout'], r['cue']) == ('B3', 'scattered', '1')]; assert len(hit) == 29
    for r in hit: add(r, 'delayed_found', 'cue_found')
    d['raw_b.csv'] = text(t)
def one_find(d): t = rows(d['raw_a.csv']); add(t[0], 'call_found'); d['raw_a.csv'] = text(t)
def one_call(d): t = rows(d['raw_b.csv']); add(next(r for r in t if int(r['call_calls']) < int(r['call_found'])), 'call_calls'); d['raw_b.csv'] = text(t)
def arms(d): t = rows(d['raw_a.csv']); r = next(r for r in t if r['visits_found'] != r['call_found']); r['visits_found'], r['call_found'] = r['call_found'], r['visits_found']; d['raw_a.csv'] = text(t)
def row(d): d['raw_b.csv'] = d['raw_b.csv'].rsplit(b'\n', 2)[0] + b'\n'
def broken(d): x = bytearray(d['maps.jsonl.gz']); x[len(x) // 2] ^= 255; d['maps.jsonl.gz'] = bytes(x)
COPIES = [('untouched', None), ('one input digest changed (ChatGPT)', digest), ('29 finds added where the cue turned on scattered B3, in both columns (ChatGPT)', finds), ('one find more in panel A', one_find), ('one call more in panel B', one_call),
          ('the two arms of one map in panel A exchanged', arms), ('the last row of panel B missing', row), ('one byte of the packed maps flipped', broken)]

def main(scorer, copies=COPIES):
    good = True
    for name, change in copies:
        d = {x: (STORED / x).read_bytes() for x in FILES}; box = Path(tempfile.mkdtemp()) / 'copy'; shutil.copytree(STORED, box)
        if change: change(d)
        for x in FILES: (box / x).write_bytes(d[x])
        r = subprocess.run([sys.executable, '-B', str(scorer), str(box)], capture_output=True, text=True); judged = 'PANEL' in r.stdout; ok = (r.returncode == 0 and judged) if change is None else (r.returncode == 1 and not judged and r.stdout.startswith('GATE: FAIL')); good &= ok
        print(f"{'as it should' if ok else 'WRONG':12s}  exit code {r.returncode}  {name}\n              {(r.stdout.splitlines() or r.stderr.splitlines()[-1:] or ['nothing printed'])[0][:170]}")
        for x in r.stdout.splitlines():
            if change and ('  B-S3' in x or 'Registered decision' in x): print('             ' + x)
    return 0 if good else 1

if __name__ == '__main__':
    if sys.argv[1:] == ['--door']: sys.exit(main(HERE / 'verify.py', [c for c in COPIES if c[1] in (None, finds, one_find, one_call)]))
    sys.exit(main(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE / 'score.py'))
