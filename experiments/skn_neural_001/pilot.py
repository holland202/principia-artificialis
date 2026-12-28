import random,csv,statistics as st
from collections import deque
adj=[[(z//100+dy)%100*100+(z%100+dx)%100 for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))] for z in range(10000)]
def world(seed,stable):
 r=random.Random(seed); rates=[.55,.25,.1,.02];r.shuffle(rates)
 maps=[]
 for m in range(4):
  if m==2 and not stable:rates.reverse()
  cue=[r.randrange(4) if r.random()>.08 else -1 for _ in adj]
  food={i for i,k in enumerate(cue) if k>=0 and r.random()<rates[k]}
  starts=r.sample([z for z,k in enumerate(cue) if k>=0],8)
  maps.append((cue,food,starts))
 return maps
import numpy as np, scipy, time, hashlib, sys
from scipy.special import erf
from pathlib import Path
import json
print(sys.version.split()[0],np.__version__,scipy.__version__)
def kernel(x):
 x=x/np.linalg.norm(x,axis=1,keepdims=True)
 return x@x.T
def features(path,sha):
 b=path.read_bytes()
 assert hashlib.sha256(b).hexdigest()==sha
 h=int.from_bytes(b[:8],'little');meta=json.loads(b[8:h+8])
 W={k:np.frombuffer(b,'<f',count=np.prod(m['shape']),offset=8+h+m['data_offsets'][0]).reshape(m['shape']) for k,m in meta.items() if k!='__metadata__'}
 def ln(x,k):
  return (x-x.mean(-1,keepdims=True))/np.sqrt(x.var(-1,keepdims=True)+1e-5)*W[k+'.weight']+W[k+'.bias']
 start=time.perf_counter()
 x=W['emb.weight'][[33,34,35,36]].copy()
 for l in range(5):
  p=f'blocks.{l}.'
  # Four independent length-one sequences: attention weight exactly one.
  x+=(ln(x,p+'ln1')@W[p+'qkv.weight'][240:].T)@W[p+'o.weight'].T
  y=ln(x,p+'ln2')@W[p+'up.weight'].T
  x+=(.5*y*(1+erf(y/np.float32(2**.5))))@W[p+'down.weight'].T
 x=ln(x,'lnf').astype(float)
 print(path.name,'seconds',time.perf_counter()-start,'parameters',sum(a.size for a in W.values()))
 return kernel(x)
root=Path(sys.argv[1])
K=[features(root/'model.safetensors','e14dc28706e3d65e005af322c959aecd6a5d2bae7d5717ca3e484e7f4d86b55a'),
 features(root/'seed42.safetensors','b9e7b36328291cf8f79a485c714cada9f10582a99b3ae79c5a80b7021f11110d'),
 kernel(np.random.default_rng(51000).normal(size=(4,120))),np.eye(4)]
assert all(np.linalg.eigvalsh(k).min()>0 for k in K)
class Learner:
 def __init__(self,k):
  self.c=K[k].copy()/2;self.p=np.full(4,.25)
 def add(self,k,y):
  v=self.c[:,k].copy()
  gain=v/(1+v[k])
  self.p+=gain*(y-self.p[k])
  self.c-=np.outer(gain,v)
test=Learner(3)
for y in (1,0,1):test.add(1,y)
assert np.allclose(test.p,[.25,.5,.25,.25])
def run(seed,maps,arm):
 rng=random.Random(seed+90000)
 def new(i):
  return Learner(3 if arm in 'APR' else 2 if arm=='X' else 0 if arm=='B' else 1 if arm=='C' else i%2)
 hub=arm in 'EPFRX'
 scores=[0]*4;err=n=msg=out=0
 for t in range(320):
  m=t//80
  if t%80==0:
   cue,food,starts=maps[m];food=food.copy();pos=starts[:];seen=[set() for _ in pos]
   if not t or arm in 'FRLX':
    team=[new(i) for i in range(8)]
    pooled=[new(i) for i in range(2)]
  if t==120:team[0]=new(0);seen[0]=set()
  online=hub and t<280
  events=[]
  for i,z in enumerate(pos):
   u=rng.random()
   opts=[w for w in adj[z] if cue[w]>=0] or [z]
   opts=[w for w in opts if w not in seen[i]] or opts
   p=(pooled[i%2] if online else team[i]).p
   if u>=.15:
    best=max(p[cue[w]] for w in opts)
    opts=[w for w in opts if p[cue[w]]>=best-1e-10]
    u=(u-.15)/.85
   w=pos[i]=opts[min(len(opts)-1,int(u*len(opts)))]
   if w in seen[i]:continue
   seen[i].add(w);y=int(w in food);food.discard(w)
   scores[m]+=y;out+=y*(t>=280)
   k=cue[w];err+=(min(1,max(0,p[k]))-y)**2;n+=1
   events.append((i,k,y))
  if online:
   msg+=16
   for i,k,y in events:
    for b in pooled:b.add(k,y)
   if t==279:
    import copy
    team=[copy.deepcopy(pooled[i%2]) for i in range(8)]
  else:
   for i,k,y in events:
    team[i].add(k,y)
    if hub:
     msg+=2
     for j in ((i+1)%8,(i-1)%8):team[j].add(k,y)
 assert sum(scores)<=sum(len(f) for _,f,_ in maps)
 return [sum(scores),*scores,err/n,msg,out,n]
d={}
with open('raw.csv','w') as f:
 w=csv.writer(f);w.writerow('seed stable arm total m1 m2 m3 m4 brier packets outage observations'.split())
 for seed in range(51000,51064):
  for stable in (0,1):
   maps=world(seed,stable)
   for a in 'ABCDE FPRLX'.replace(' ',''):
    row=run(seed,maps,a);d[seed,stable,a]=row;w.writerow([seed,stable,a,*row])
   for a,b in ('EF','PR','DL'):assert d[seed,stable,a][1]==d[seed,stable,b][1]
for a in 'ABCDEFPRLX':
 print(a,*[round(st.mean(d[s,h,a][0] for s in range(51000,51064)),3) for h in (0,1)])
for a,b in ('DA','ED','FE','FR','FX','FL'):
 v=[st.mean(d[s,h,a][0]-d[s,h,b][0] for h in ([0] if a+b=='FE' else [0,1])) for s in range(51000,51064)]
 print(a,b,st.mean(v),'+/-',round(1.96*st.stdev(v)/8,3))
