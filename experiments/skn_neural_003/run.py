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
import numpy as np, sys
def predict(x,w):
 a,b,c,d=w
 h=np.tanh(x@a+b)
 return h,1/(1+np.exp(-(h@c+d)))
def features(n,y):
 return np.concatenate(((y+.5)/(n+2),np.log1p(n)/7),axis=-1)
def train(seed):
 r=np.random.default_rng(seed)
 w=[r.normal(0,.4,(8,24)),np.zeros(24),r.normal(0,.2,(24,4)),np.zeros(4)]
 initial=[p.copy() for p in w]
 m=[np.zeros_like(p) for p in w];v=[p.copy() for p in m]
 for t in range(1,1501):
  target=np.array([.55,.25,.1,.02])[r.random((128,4)).argsort(1)]
  n=np.floor(np.exp(r.uniform(0,6.5,(128,4)))-1).astype(int)
  x=features(n,r.binomial(n,target))
  h,p=predict(x,w)
  e=(p-target)/128
  dh=(e@w[2].T)*(1-h*h)
  for i,g in enumerate([x.T@dh,dh.sum(0),h.T@e,e.sum(0)]):
   m[i]=.9*m[i]+.1*g;v[i]=.999*v[i]+.001*g*g
   w[i]-=.005*m[i]/(1-.9**t)/(np.sqrt(v[i]/(1-.999**t))+1e-8)
 return initial,w
import hashlib,json,itertools
from pathlib import Path
from scipy.special import softmax,erf
def load():
 b=Path(sys.argv[1]).read_bytes()
 assert hashlib.sha256(b).hexdigest()=='e14dc28706e3d65e005af322c959aecd6a5d2bae7d5717ca3e484e7f4d86b55a'
 h=int.from_bytes(b[:8],'little')
 return {k:np.frombuffer(b,'<f',count=np.prod(m['shape']),offset=8+h+m['data_offsets'][0]).reshape(m['shape']).copy() for k,m in json.loads(b[8:h+8]).items() if k!='__metadata__'}
def cache(W):
 def ln(x,k):
  return (x-x.mean(-1,keepdims=True))/np.sqrt(x.var(-1,keepdims=True)+1e-5)*W[k+'.weight']+W[k+'.bias']
 a=np.arange(6,dtype='f')[:,None]/(10000**(np.arange(0,30,2,dtype='f')/30))
 def rope(x):
  c,s=np.cos(a),np.sin(a);p,q=x[...,::2],x[...,1::2]
  return np.stack([p*c-q*s,p*s+q*c],-1).reshape(x.shape)
 ids=list(itertools.product(*([[16,17]]*4),range(33,37),[16,17]))
 x=W['emb.weight'][np.array(ids)]
 for l in range(5):
  p=f'blocks.{l}.'
  q,k,v=(ln(x,p+'ln1')@W[p+'qkv.weight'].T).reshape(128,6,3,4,30).transpose(2,0,3,1,4)
  att=rope(q)@rope(k).swapaxes(-1,-2)/np.float32(30**.5)
  att[:,:,*np.triu_indices(6,1)]=-np.inf
  x+=(softmax(att,axis=-1)@v).transpose(0,2,1,3).reshape(x.shape)@W[p+'o.weight'].T
  y=ln(x,p+'ln2')@W[p+'up.weight'].T
  x+=(.5*y*(1+erf(y/np.float32(2**.5))))@W[p+'down.weight'].T
 return softmax(ln(x[:,-1],'lnf')@W['emb.weight'][33:37].T,axis=1)
def play(seed,maps,arm):
 rng=random.Random(seed+90000);scores=[];path=[]
 for cue,initial,starts in maps:
  pos=starts[:];food=initial.copy();seen=[set() for _ in pos];last=[0]*8
  n=np.zeros(4);y=np.zeros(4)
  for t in range(80):
   x=features(n,y);mask=sum((x[k]>=.25)<<(3-k) for k in range(4))
   if arm in ('trained','hybrid'):base=predict(x,w)[1]
   for i,z in enumerate(pos):
    u=rng.random();opts=[a for a in adj[z] if cue[a]>=0] or [z]
    opts=[a for a in opts if a not in seen[i]] or opts
    lm=tables[i if arm=='copies' else 8][mask*8+last[i]]
    p=x[:4] if arm=='rule' else base if arm=='trained' else .8*base+.2*lm if arm=='hybrid' else lm
    if u>=.15:
     best=max(p[cue[a]] for a in opts)
     opts=[a for a in opts if p[cue[a]]>=best-1e-10];u=(u-.15)/.85
    z=pos[i]=opts[min(len(opts)-1,int(u*len(opts)))];path.append(z)
    if z in seen[i]:continue
    seen[i].add(z);k=cue[z];hit=int(z in food);food.discard(z)
    n[k]+=1;y[k]+=hit;last[i]=2*k+hit
  scores.append(len(initial)-len(food));assert y.sum()==scores[-1]
 return [sum(scores),*scores],path
models=[load() for _ in range(9)]
tables=[cache(m) for m in models]
assert all(np.array_equal(t,tables[8]) for t in tables)
print('weight bytes each',sum(x.nbytes for x in models[0].values()))
w=train(41)[1]
d={a:[] for a in ['copies','shared','hybrid','trained','rule']}
with open('raw.csv','w') as f:
 writer=csv.writer(f);writer.writerow('seed arm total m1 m2 m3 m4 path_sha256'.split())
 for seed in range(53000,53064):
  maps=world(seed,False)
  for arm in d:
   row,path=play(seed,maps,arm)
   if arm=='copies':ref=path
   if arm=='shared':assert path==ref
   d[arm].append(row[0]);writer.writerow([seed,arm,*row,hashlib.sha256(np.array(path,'<u2').tobytes()).hexdigest()])
print('64/64 identical paths')
for a in d:print(a,st.mean(d[a]))
for a,b in [('hybrid','trained'),('trained','shared'),('trained','rule')]:
 v=np.subtract(d[a],d[b]);print(a,b,v.mean(),'+/-',1.96*v.std(ddof=1)/8)
