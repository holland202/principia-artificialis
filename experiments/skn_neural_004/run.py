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
def features(n,y,a,b):
 p=(y+.5)/(n+2)
 q=(y+b+.5)/(n+a+2)
 return np.stack(np.broadcast_arrays(np.log1p(n)/6,p,np.log1p(a)/3,(b+.5)/(a+2),q,abs(q-p)),axis=-1)
def train(seed):
 r=np.random.default_rng(seed)
 w=[r.normal(0,.5,(6,16)),np.zeros(16),r.normal(0,.2,16),np.zeros(())]
 m=[np.zeros_like(p) for p in w];v=[p.copy() for p in m]
 for t in range(1,2001):
  rate=r.choice([.55,.25,.1,.02],256)
  n=np.floor(np.exp(r.uniform(0,6.5,256))-1).astype(int)
  a=r.integers(1,17,256)
  x=features(n,r.binomial(n,rate),a,r.binomial(a,rate))
  target=20*((x[:,1]-rate)**2-(x[:,4]-rate)**2)
  h=np.tanh(x@w[0]+w[1])
  e=(h@w[2]+w[3]-target)/256
  dh=e[:,None]*w[2]*(1-h*h)
  for i,g in enumerate([x.T@dh,dh.sum(0),h.T@e,e.sum()]):
   m[i]=.9*m[i]+.1*g;v[i]=.999*v[i]+.001*g*g
   w[i]-=.004*m[i]/(1-.9**t)/(np.sqrt(v[i]/(1-.999**t))+1e-8)
 return w
def run(seed,maps,arm,w):
 r=random.Random(seed+90000);tie=np.random.default_rng(seed+190000)
 scores=[];reports=0
 for cue,orig,start in maps:
  pos=start[:];food=orig.copy();seen=[set() for _ in pos]
  n=np.zeros(4);y=n.copy();a=np.zeros((8,4));b=a.copy()
  for t in range(80):
   p=(y+b+.5)/(n+a+2)
   for i,z in enumerate(pos):
    u=r.random()
    opts=[j for j in adj[z] if cue[j]>=0] or [z]
    opts=[j for j in opts if j not in seen[i]] or opts
    if u>=.15:
     best=max(p[i,cue[j]] for j in opts)
     opts=[j for j in opts if p[i,cue[j]]==best];u=(u-.15)/.85
    z=pos[i]=opts[min(len(opts)-1,int(u*len(opts)))]
    if z in seen[i]:continue
    seen[i].add(z);k=cue[z];a[i,k]+=1;b[i,k]+=z in food;food.discard(z)
   if (t+1)%8 or t==79 or arm=='silent':continue
   send=a>0
   if arm!='full':
    jitter=tie.random(a.shape)
    if arm=='random':value=jitter
    elif arm=='largest':value=a
    elif arm=='shift':value=abs((y+b+.5)/(n+a+2)-(y+.5)/(n+2))
    else:value=np.tanh(features(n,y,a,b)@w[0]+w[1])@w[2]+w[3]
    chosen=np.where(send,value+1e-12*jitter,-np.inf).argmax(1)
    send &= np.arange(4)==chosen[:,None]
    assert not (send.sum(1)>1).any()
   reports+=int(send.sum());n+=(a*send).sum(0);y+=(b*send).sum(0)
   a[send]=0;b[send]=0
  scores.append(len(orig)-len(food))
  assert y.sum()+b.sum()==scores[-1] and n.sum()+a.sum()==sum(map(len,seen))
 return [sum(scores),reports,*scores]
nets={s:train(s) for s in (41,42,43)}
print(sys.version.split()[0],np.__version__)
d={k:[] for k in 'silent full random largest shift learned'.split()}
with open('raw.csv','w') as f:
 writer=csv.writer(f);writer.writerow('world arm init finds reports m1 m2 m3 m4'.split())
 for seed in range(54000,54128):
  maps=world(seed,False)
  for arm in d:
   rows=[]
   for init in (nets if arm=='learned' else [0]):
    row=run(seed,maps,arm,nets.get(init));rows.append(row)
    writer.writerow([seed,arm,init,*row])
   d[arm].append(np.mean(rows,axis=0))
for arm in d:
 d[arm]=np.array(d[arm]);print(arm,d[arm].mean(0)[:2])
for arm in ('largest','random','shift'):
 v=d['learned'][:,0]-d[arm][:,0]
 print('learned minus',arm,v.mean(),'+/-',1.96*v.std(ddof=1)/np.sqrt(len(v)))
print('report ratio',d['learned'][:,1].sum()/d['full'][:,1].sum())
