"""Rescore all supplied fixed-policy logs using only the raw timings and emitted actions."""
import csv
import hashlib
import json
from collections import defaultdict
from itertools import product
from pathlib import Path
from statistics import median, mean

ROOT = Path(__file__).resolve().parent
GRID = (4,8,12,16,24,32,48,64)


def check(ok, label):
    if not ok:
        raise ValueError(label)


def verify(base):
    d = base / 'observed'
    meta = json.loads((d/'setup.json').read_text())
    check(meta['stage'] == 'rules' and meta['trials']==list(range(200)), 'bad stage or IDs')
    for key,p in [('timing', base/'timings.csv'), ('plan', ROOT/'PLAN.md'), ('code', ROOT/'pilot.py')]:
        check(hashlib.sha256(p.read_bytes()).hexdigest()==meta[key+'_sha256'], 'changed '+key)
    def records(path):
        with path.open(newline='') as f:
            return list(csv.DictReader(f))
    times = defaultdict(list)
    for r in records(base / 'timings.csv'):
        times[r['split'], int(r['rows']), int(r['cols'])].append(int(r['ns']))
    check(set(times)==set(product(['search','holdout'],GRID,GRID)), 'settings')
    check(all(len(a)==9 and min(a)>0 for a in times.values()), 'measurements')
    table = {k: sorted(v)[4] for k,v in times.items()}
    best = min(v for k,v in table.items() if k[0]=='holdout')
    wanted = set(product([1,3], ['private','shared'], range(200)))
    teams = defaultdict(dict)
    with (d/'events.jsonl').open() as f:
        for line in f:
            r = json.loads(line)
            team = teams[r['delay'], r['mode'], r['trial']]
            turn = (r['round'], r['role'])
            check(turn not in team and r['status']=='proposal', 'bad action')
            team[turn]=tuple(r['tile'])
    check(set(teams)==wanted, 'arm coverage')
    scores = {}
    for r in records(d/'trials.csv'):
        k = int(r['delay']),r['mode'],int(r['trial'])
        check(k not in scores, 'duplicate row')
        actions=teams[k]
        check(set(actions)==set(product(range(1,7),'ABC')), 'turns')
        for (rnd,role),tile in actions.items():
            earlier = {v for (t,a),v in actions.items() if t<rnd and (k[1]=='shared' or a==role)}
            check(tile not in earlier, 'repeated a visible trial')
        tiles=set(actions.values())
        _,x,y=min((table['search',i,j],i,j) for i,j in tiles)
        value=table['holdout',x,y]
        hit=int(value*100<=best*110)
        check([int(r[a]) for a in ('rows','cols','unique','holdout_ns','hit','skips','invalid')]==
              [x,y,len(tiles),value,hit,0,0], 'trial mismatch')
        check(float(r['slowdown'])==value/best, 'slowdown')
        scores[k]=hit,len(tiles),value/best
    check(set(scores)==wanted, 'incomplete scores')
    report=json.loads((d/'summary.json').read_text())
    check(len(report['conditions'])==4 and len(report['pairs'])==2, 'summary shape')
    print(base.name, 'best holdout (ns)', best,
          'qualifying settings', sum(v*10<=11*best for k,v in table.items() if k[0]=='holdout'))
    for delay in [1,3]:
        counts=[]
        for mode in ['private','shared']:
            a=[scores[delay,mode,i] for i in range(200)]
            hits,distinct,slow=zip(*a)
            s,=[r for r in report['conditions'] if (r['delay'],r['mode'])==(delay,mode)]
            check((s['hits'],s['mean_distinct'],s['median_slowdown'])==
                  (sum(hits),mean(distinct),median(slow)), 'summary mismatch')
            counts.append(hits)
            print(delay,mode,sum(hits),mean(distinct),round(median(slow),4))
        diff=[b-a for a,b in zip(*counts)]
        p,=[p for p in report['pairs'] if p['delay']==delay]
        check([p['treatment_only'],p['control_only'],p['tied'],p['hit_diff_pp']]==
              [diff.count(1),diff.count(-1),diff.count(0),100*mean(diff)], 'pair mismatch')
        print('change (percentage points)',sum(diff)/2)


if __name__ == '__main__':
    for folder in [ROOT,ROOT/'repeat2',ROOT/'repeat3',ROOT/'repeat4']:
        verify(folder)
    print('Verified all measured tables and scores.')
