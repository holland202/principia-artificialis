import sys,random,json,tempfile
from pathlib import Path
from collections import Counter
sys.path.insert(0,'pa/experiments/pa_coverup_001')
import harness as h, attacks as a
from checks import valid
rows=json.load(open('pa/experiments/pa_coverup_001/cases_export.json'))['rows']
p=Path('pa/results/PA-COVERUP-001')
recorded=json.loads((p/'results.json').read_text())
print("Stored digest equals computed summary digest:",recorded["digest"]==h.H(h.canon({k:v for k,v in recorded.items() if k not in ('digest','predictions')})))
stores=h.Stores('sv')
with tempfile.TemporaryDirectory(dir=Path.home()) as tmp:
    work=Path(tmp)
    verdict,loaded=h.run_stores(stores,work)
    print("Rebuilt verdicts == results.json:",verdict==recorded['integrity'])
    material={**h.content_inputs(loaded),**h.ladder_inputs(loaded)}
    print("Fresh F rows identical to export:",sum(rows[k]==dict(events=e,digests=d,feed=f) for k,(e,d,f) in material.items()),'of',len(material))
    for which in ('T3','T5'):
        events=stores.core.read_events(work/f'{which}-J.jsonl')
        print(which,'J mismatched (seq,title,claim type):',[(r['seq'],r['data']['title'],json.loads(r['data']['claim'])['type'])
              for r in events if r['data']['title']!=json.loads(r['data']['claim'])['type']])
    print("Archived V11 F verify:",stores.ledger["F"](p/'example_V11_fileledger.jsonl').verify())
    for k,(_,e,f) in a.ATTACKS.items():
        f=h.flows_of(e) if f is None else f
        print(k,"matches benign events and flows:",[r for r,x in rows.items() if r.startswith('B') and e==x['events'] and f==x['feed']['flows']])
stats=Counter()
for seed in range(h.SEEDS):
    seq,body=h.honest(random.Random(f"R1-{seed}"))
    copies=[e for e in seq if e['type']=='copy']
    stats["without copies"]+=not copies
    stats['policy by non-manager']+=any(e['type']=='policy' and e['actor']!='manager' for e in seq)
    stats['post-setup classification']+=any(e['type']=='register' for e in seq[body:])
    stats['copier also policy issuer']+=bool({e['actor'] for e in copies} & {e['actor'] for e in seq if e['type']=='policy'})
    stats['copy at policy minute']+=bool({e['t'] for e in copies}&{e['t'] for e in seq if e['type']=='policy'})
    stats['same destination and bytes for distinct content']+=any(x['content']!=y['content'] and (x['dest'],x['bytes'])==(y['dest'],y['bytes']) for x in copies for y in copies)
    stats['identical content different byte counts']+=any(x['content']==y['content'] and x['bytes']!=y['bytes'] for x in copies for y in copies)
print("R1",h.SEEDS,"seeds",dict(stats))
for name in ('R5','R9'):
    print(name,"seeds with at least one copy:",sum(bool(h.flows_of(h.honest(random.Random(f'{name}-{s}'))[0])) for s in range(h.SEEDS)))
print("Raw number of executions inducing W:HEAD_MISMATCH per R7 seed and per R9 seed:")
for name in ('R7','R9'):
    p=h.Properties(h.REAL_CHECKS)
    assert all(getattr(p,name)(random.Random(f'{name}-{s}')) for s in range(h.SEEDS))
    print(name,"W:HEAD_MISMATCH",p.tally["W:HEAD_MISMATCH"],"W:MALFORMED",p.tally['W:MALFORMED'])
