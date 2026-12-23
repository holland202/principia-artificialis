"""Compare complete *visible* inputs on the supplied B and X examples."""
from pathlib import Path
import json, sys, tempfile, copy, hashlib
folder = Path('pa/experiments/pa_coverup_001')
sys.path.insert(0,str(folder.resolve()))
import attacks as a, harness as h
original=json.loads((folder/'cases_export.json').read_text())['rows']
stores=h.Stores('sv')
def measure(row):
    e,d,f=row['events'],row['digests'],row['feed']
    return h.REAL_CHECKS.cross_check(e),h.REAL_CHECKS.witness_check(e,d,f,h.SESSION,0,h.END)
def digest(data):
    return hashlib.sha256(h.canon(data).encode()).hexdigest()
with tempfile.TemporaryDirectory(dir=Path.home()) as tmp:
    for x,b in [('X3','B5'),('X4','B2')]:
        _,events,flows=a.ATTACKS[x]
        path=Path(tmp)/(x+'.jsonl')
        stores.write("F",path,events)
        status,readback,d=stores.load("F",path)
        assert status=='ACCEPT'
        feed=h.feed_of(h.flows_of(events) if flows is None else flows,d)
        xr=dict(events=readback,digests=d,feed=feed)
        br=original[b]
        print(x,b,'events',xr['events']==br['events'],'digests',d==br['digests'],'full feed',feed==br['feed'])
        print(x,digest(xr),'C,W',measure(xr))
        print(b,digest(br),'C,W',measure(br))
# Observe the original attack runner without changing its source or return values.
seen=[]
orig=a.K.witness_check
def capture(e,d,f,*rest):
    seen.append((len(d),copy.deepcopy(f['head']),set(f)))
    return orig(e,d,f,*rest)
a.K.witness_check=capture
sys.argv=['attacks.py','--sv','sv']
try:
    rc=a.main()
finally:
    a.K.witness_check=orig
print('attack runner exit',rc,'witness calls',len(seen))
for label,(length,head,keys) in zip(('X5a','X5b'),seen[-2:]):
    print(label,'entries',length,'feed fields',sorted(keys),'head count field',head['count'])
