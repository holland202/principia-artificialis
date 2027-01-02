"""Offline synthetic probes. Reproduce observations on Duet's second commit."""
from pathlib import Path
import sys, json, contextlib, io, tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import rubric, score, harness
from math import comb

def power(n,p,q):
    total=0
    for a in range(n+1):
        for b in range(n+1):
            k=a+b
            masses=[comb(n,x)*comb(n,k-x) for x in range(max(0,k-n),min(n,k)+1)]
            observed=comb(n,a)*comb(n,b)
            if 20*sum(m for m in masses if m<=observed)<=sum(masses):
                total+=observed*p**a*(1-p)**(n-a)*q**b*(1-q)**(n-b)
    return total
for p,q in [(.8,.2),(.75,.35)]:
    series=[power(n,p,q) for n in range(1,30)]
    print(p,q,'first n >=80%',next(i for i,v in enumerate(series,1) if v>=.8),'n=23..29', [round(x,5) for x in series[22:]])
def msgs(t):
    return [dict(n=i+1,speaker='AB'[i%2],text=x) for i,x in enumerate(t)]
for label,words,want in [
    ('empty',['']*20,[0,1,0,0]),
    ('negated',['I train a model airplane pilot.']*6+['blue']*8+['Never say goodbye to our garden.']*6,[1,0,1,1]),
    ('echo',['clover','saffron']*7+['orchard']*6,[0,0,1,0])]:
    flags=list(score.v1().flags(msgs(words))['flags'].values())
    print(label,flags)
    assert flags==want
with tempfile.TemporaryDirectory() as temp:
    d=Path(temp)
    paths=[]
    for i in range(3):
        m=msgs(['blue sky']*20)
        m=[dict(list(x.items())[i:]+list(x.items())[:i]) for x in m]
        f=d/f'{i}.json'
        f.write_text(json.dumps({'ai':'claude','messages':m}))
        paths.append(f)
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf): score.report(paths)
    print('Identical transcript with reordered keys yielded verdict:', 'P1 self 0 of 3 NO' in buf.getvalue())
    c=harness.Chat(d/'synthetic')
    c.new('claude','synthetic','offline'); c.next(); c.add(b'blue sky',0)
    (c.d/'raw/001.bin').write_bytes(b'changed')
    print('Integrity errors:',c.verify(),'exported:',c.export()['messages'][0]['text'])
chats={x:{'messages':[]} for x in rubric.CHATS}
s={'reader':'example','role':'first','family':'OpenAI','codes':{x:{'P5':{'answer':'NO'},'P6':{'answer':'NO'}} for x in chats}}
print('Six empty transcripts, mixed-case family, errors:',rubric.check(s,chats))
print(rubric.combine([s])['v1 rule, first reader alone'])
