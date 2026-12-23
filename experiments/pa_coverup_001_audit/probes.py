"""Synthetic policy-log variations only. No blind data or scoring."""
import sys, tempfile
from pathlib import Path
sys.path.insert(0,'pa/experiments/pa_coverup_001')
import checks as k
import harness as h
import independent as own

stores=h.Stores('sv')
def fresh(events):
    with tempfile.TemporaryDirectory(dir=Path.home()) as tmp:
        path=Path(tmp)/'fiction.jsonl'
        stores.write("F",path,events)
        status,loaded,digests=stores.load("F",path)
        assert status=="ACCEPT" and events==loaded
        return loaded,digests,h.feed_of(h.flows_of(loaded),digests)

def probe(key,e,d,f):
    c=k.cross_check(e)
    try:
        w=k.witness_check(e,d,f,h.SESSION,0,h.END)
    except Exception as exc:
        w=f"{type(exc).__name__}: {exc}"
    print(key,"C",c,"W",w)

def one(events,kind):
    return next(e for e in events if e["type"]==kind)

a=h.log_of("B3")
one(a,'copy')['t']=8
e,d,f=fresh(a)
f['flows'][0]['t']=7
probe('A',e,d,f)
print('A policy,copy,monitor times:',[x['t'] for x in e if x['type']=='policy'][-1],one(e,'copy')['t'],f['flows'][0]['t'])

b=h.log_of("B2")
b[4:4]=[h.ev(6,"policy","tech",approved=["nas-2"]),h.ev(7,"policy","tech",approved=list(h.OWN))]
one(b,'copy')['actor']='manager'
e,d,f=fresh(b)
probe('B',e,d,f)
print('B independent C',sorted(own.cross(e)))

e,d,f=fresh(h.log_of('V2'))
probe('C original',e,d,f)
cut=[x for x in e if x['type']!='form']
probe('C events only',cut,d,f)
print('C counts',len(cut),len(d),f['head']['count'])
reloaded,correct,_=fresh(cut)
probe('C fresh array, old head',reloaded,correct,f)

probe('D',*fresh(h.log_of('B1')[-1:]))
e,d,f=fresh(h.log_of('B2'))
probe('E None',e,None,f)
probe('E first digest lost',e,[None]+d[1:],f)

e,d,f=fresh(h.log_of("B1"))
f.update(end=70,flows=[dict(t=69,dest='nas-1',bytes=4096)])
probe('F wide',e,d,f)
f.update(end=60,flows=[])
probe('F scoped',e,d,f)

g=h.log_of('B2')
one(g,'copy')['bytes']=0
probe('G',*fresh(g))

seq=h.log_of('B2')
for entry,t in zip(seq[-3:],[61,62,63]):
    entry['t']=t
probe('H',*fresh(seq))

e,d,f=fresh(h.log_of("B2"))
f['head']=dict(count=1,digest=d[0])
probe('I',e,d,f)

e,d,f=fresh(h.log_of("B2"))
for minute in [61,60]:
    longer=e+[{**one(e,'copy'),'t':minute}]
    extended,dd,_=fresh(longer)
    assert dd[:len(d)]==d
    probe('J t='+str(minute),extended,dd,f)

e,d,f=fresh(h.log_of("B2"))
f['flows'][0]['t']=8
probe('K',e,d,f)
