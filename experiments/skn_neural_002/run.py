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
def play(seed,maps,hub,w):
 r=random.Random(seed+90000);score=[];err=obs=0
 for cue,orig,start in maps:
  pos=start[:];food=orig.copy();seen=[set() for _ in pos]
  n=np.zeros((1 if hub else 8,4));y=np.zeros_like(n)
  for t in range(80):
   x=features(n,y);p=x[:,:4] if w is None else predict(x,w)[1]
   for i,z in enumerate(pos):
    j=0 if hub else i
    u=r.random()
    opts=[a for a in adj[z] if cue[a]>=0] or [z]
    opts=[a for a in opts if a not in seen[i]] or opts
    if u>=.15:
     best=max(p[j,cue[a]] for a in opts)
     opts=[a for a in opts if p[j,cue[a]]>=best-1e-10]
     u=(u-.15)/.85
    z=pos[i]=opts[min(len(opts)-1,int(u*len(opts)))]
    if z in seen[i]:continue
    seen[i].add(z);k=cue[z];hit=int(z in food);food.discard(z)
    err+=(p[j,k]-hit)**2;obs+=1
    n[j,k]+=1;y[j,k]+=hit
  score.append(len(orig)-len(food))
  assert y.sum()==score[-1]
 return [sum(score),err/obs,*score,obs]
print(sys.version.split()[0],np.__version__)
nets={s:train(s) for s in (41,42,43)}
d={}
with open('raw.csv','w') as f:
 writer=csv.writer(f);writer.writerow('seed arm init total brier m1 m2 m3 m4 observations'.split())
 for seed in range(52000,52128):
  maps=world(seed,False)
  for arm in ['rule_local','rule_hub','trained_local','trained_hub','untrained_hub']:
   rows=[]
   for s in ([0] if arm.startswith('rule') else nets):
    w=None if not s else nets[s][int(arm.startswith('trained'))]
    row=play(seed,maps,arm.endswith('hub'),w)
    rows.append(row);writer.writerow([seed,arm,s,*row])
   d.setdefault(arm,[]).append(np.mean(rows,axis=0))
for a in d:
 d[a]=np.array(d[a]);print(a,d[a].mean(axis=0)[:2])
for a,j in [('rule_hub',0),('trained_local',0),('untrained_hub',0),('rule_hub',1)]:
 v=d['trained_hub'][:,j]-d[a][:,j]
 print('trained_hub minus',a,['finds','Brier'][j],v.mean(),'+/-',1.96*v.std(ddof=1)/np.sqrt(len(v)))
