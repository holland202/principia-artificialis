# Written by ChatGPT (OpenAI, GPT-6.2) as a review of CALC-001, not by the author of the study. Copied unchanged below this header from
# https://github.com/holland202/principia-artificialis/issues/293#issuecomment-8110259874. Run from the root: python experiments/calc_001/chatgpt_replay.py
import re,gzip,json,sys,math
from fractions import Fraction as F
from collections import Counter,defaultdict
from itertools import combinations,product
num=r'(?:\d+(?:\.\d+)?|\.\d+)'
def expr(s):
    ts=re.findall(num+r'|[^\s]',s)
    assert ts
    p=0
    def eat(t):
        nonlocal p
        if p<len(ts) and ts[p]==t:
            p+=1
            return True
        return False
    def atom():
        nonlocal p
        if eat('-'): return -atom()
        if eat('('):
            v=add()
            assert eat(')')
        else:
            v=F(ts[p]);p+=1
        return v/100 if eat('%') else v
    def mul():
        a=atom()
        while True:
            if eat('*'): a*=atom()
            elif eat('/'): a/=atom()
            else: return a
    def add():
        a=mul()
        while True:
            if eat('+'): a+=mul()
            elif eat('-'): a-=mul()
            else: return a
    v=add()
    assert p==len(ts)
    return v
def read(s,half=False):
    sums=[]
    for line in s.splitlines():
        line2=re.sub(r'(?<=\d),(?=\d\d\d\b)','',line).translate(str.maketrans('×÷−','*/-','$'))
        line2=re.sub(r'(?<=[\d)%])\s*[xX]\s*(?=[(.\d])','*',line2)
        sides=line2.strip().rstrip('.;').split('=')
        for a,b in zip(sides,sides[1:]):
            if not re.search(r'[\d)%]\s*[-+*/]',a):continue
            b=re.sub(r'\s+[a-zA-Z]{2,}(?: [a-zA-Z]+)*[.]?$','',b).strip()
            try:
                left,right=expr(a),expr(b)
            except (AssertionError,IndexError,ValueError,ZeroDivisionError): continue
            if re.fullmatch(r'-?\s*'+num,b):
                d=F(1,2*10**len(b.partition('.')[2]))
                ok=abs(left-right)<d or (half and abs(left-right)==d)
            else: ok=abs(left-right)<max(1,abs(left))/10**6
            sums.append((ok,right,line))
    return sums
def answer(t,ss):
    if not t['finished']:return None
    a=re.findall(r'answer is[^\d-]*(-?\s*[\d,.]+)',t['text'])
    if a: return F(a[-1].replace(',','').replace(' ','').rstrip('.'))
    if ss:return ss[-1][1]
Q=[json.loads(l) for l in gzip.open('results/calc_001/tries.jsonl.gz')]
assert [q['line'] for q in Q]==list(range(560,1160)) and all(len(q['tries'])==8 for q in Q)
R=range(8)
def win(x,ii=R):
    c=Counter(x[i] for i in ii if x[i]!=None)
    return c.most_common(1)[0][0] if c else (None if ii==R else win(x))
def mark(x,ok):return win(x,[i for i in R if ok[i]])
def calc(rows):
    v=c=w=l=0
    for x,ok,k in rows:
        a=win(x)==k;b=mark(x,ok)==k
        v+=a;c+=b;w+=b and not a;l+=a and not b
    return 'vote=%d calc=%d W/L=%d/%d p=%.6g'%(v,c,w,l,sum(math.comb(w+l,i) for i in range(l+1))/2**(w+l))
own=[]; raw=[]
for q in Q:
    st=[read(t['text']) for t in q['tries']]
    raw.append(st)
    own.append(([answer(t,s) for t,s in zip(q['tries'],st)],[all(a for a,b,l in s) for s in st],F(q['key'])))
print('own',sum(len(s) for st in raw for s in st),calc(own))
sys.path.insert(0,'experiments/calc_001')
import arms
O=[]; nbad=ndiff=0; probs=defaultdict(list); counts=Counter(); more=[]; changed=[]
def sample(x,ok,k,g):
    groups=defaultdict(list)
    for i in R:groups[g[i]].append(i)
    subsets=[list(combinations(ii,sum(ok[i] for i in ii))) for ii in groups.values()]
    hits=[win(x,sorted(j for ii in deal for j in ii))==k for deal in product(*subsets)]
    return F(sum(hits),len(hits))
for q,st,(xx,oo,k) in zip(Q,raw,own):
    tr=q['tries']
    x=[arms.final(t['text']) if t['finished'] else None for t in tr]
    x=[F(a) if a!=None else None for a in x]
    ss=[arms.sums(t['text']) for t in tr]
    ok=[all(s[2] for s in v) for v in ss]
    O.append((x,ok,k))
    nbad+=sum(a!=b for a,b in zip(ok,oo));ndiff+=sum(a!=b for a,b in zip(x,xx))
    more.append((x,[a and b for a,b in zip(ok,oo)],k))
    changed.append((x,oo,k))
    if win(x)==k:
        counts['voteOK']+=1
        counts['atRisk']+=any(x[i]==k and not ok[i] for i in R)
        counts['lost']+=mark(x,ok)!=k
    counts['rejectedCorrect']+=sum(a==k and not b for a,b in zip(x,ok))
    counts['rejectedWrong']+=sum(a!=k and a!=None and not b for a,b in zip(x,ok))
    counts['noKeptAnswerButKept']+=any(ok) and not any(ok[i] and x[i]!=None for i in R) and any(a!=None for a in x)
    for name,groups in [('orig',[0]*8),('presence',[a!=None for a in x]),('presence+nchecks',[(a!=None,len(b)) for a,b in zip(x,ss)]),('frequency',[x.count(a) if a!=None else 0 for a in x]),('freq+nchecks',[(x.count(a) if a!=None else 0,len(b)) for a,b in zip(x,ss)]),('answer',x)]:
        probs[name].append(sample(x,ok,k,groups))
print('registered',calc(O),counts)
print('flagDiff',nbad,'ansDiff',ndiff,'ownFilter',calc(changed),'union',calc(more))
for name,ps in probs.items():
    d=[1];den=1
    for p in ps:
        a,b=p.numerator,p.denominator
        d=[u*(b-a)+v*a for u,v in zip(d+[0],[0]+d)];den*=b
    assert sum(d)==den
    print(name,'E=%.6f/600 P(>=175)=%.9g varying=%d'%(sum(ps),sum(d[175:])/den,sum(0<p<1 for p in ps)))
print('alwaysRightKept',calc([(x,[b or a==k for a,b in zip(x,ok)],k) for x,ok,k in O]))
