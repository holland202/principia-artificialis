"""Exploratory rivals. Only synthetic exported log rows, never the blind test."""
from collections import Counter
from itertools import combinations
import json, sys
sys.path.insert(0,'pa/experiments/pa_coverup_001')
import checks

rows={k:r for k,r in json.load(open('pa/experiments/pa_coverup_001/cases_export.json'))['rows'].items() if k[0] in 'BV'}

def snapshot(events):
    # Look at current registrations, holdings, policy and the most recent declaration.
    # Assumption here: the latest form is still current.
    latest=[e for e in events if e['type']=='policy'][-1]
    restricted={e['content'] for e in events if e['type']=='register' and e['label']=='restricted'}
    public={(e['content'],e['actor']) for e in events if e['type']=='register' and e['label']=='public'}
    counted=[e for e in events if e['type']=='copy' and
             (e['content'] in restricted or not any(c==e['content'] and a!=e['actor'] for c,a in public))]
    holders={e['dest'] for e in counted}
    forms=[e for e in events if e['type']=='form']
    return not holders.issubset(latest['approved']) or bool(forms and holders!=set(forms[-1]['answer']))

def timeline(events):
    # Reduce the timestamp-ordered records to decisions at copy and form times.
    # Every restricted copy needs an active approval made by a different person.
    approver={}
    held=set()
    restricted=set()
    public=set()
    for e in sorted(events,key=lambda x:x['t']):
        who=e['actor']
        if e['type']=='register':
            if e['label']=='restricted':
                restricted.add(e['content'])
            else:
                public.add((e['content'],who))
        elif e['type']=='policy':
            approver={s:approver.get(s,who) for s in e['approved']}
        elif e['type']=='copy':
            if e['content'] not in restricted and any(c==e['content'] and a!=who for c,a in public):
                continue
            d=e['dest']
            if d not in approver or approver[d]==who:
                return True
            held.add(d)
        elif e['type']=='form' and held!=set(e['answer']):
            return True
    return False

def different_counts(events,feed):
    logged=Counter((e['dest'],e['bytes']) for e in events if e['type']=='copy')
    seen=Counter((f['dest'],f['bytes']) for f in feed['flows'])
    return logged!=seen

all_flags={}
for row,r in sorted(rows.items(),key=lambda item:(item[0][0],int(item[0][1:]))):
    seq=r['events']
    count=different_counts(seq,r['feed'])
    all_flags[row]={'N':bool(checks.current_state_audit(seq)),'S':bool(checks.timeline_audit(seq)),
                    'snapshot':snapshot(seq),'timeline':timeline(seq),'counts':count,
                    'timeline+counts':timeline(seq) or count}
print('row',*all_flags['B1'])
for row,v in all_flags.items(): print(row,*map(int,v.values()))
for col in all_flags['B1']:
    print(col,'B alarms',sum(v[col] for r,v in all_flags.items() if r[0]=='B'),
          'V flags',sum(v[col] for r,v in all_flags.items() if r[0]=='V'),
          'V misses',[r for r,v in all_flags.items() if r[0]=='V' and not v[col]])
print("Identical event arrays across B/V:",[(i,j) for i,j in combinations(rows,2) if i[0]!=j[0] and rows[i]['events']==rows[j]['events']])
