import random,csv
cells=list(range(1600))
def xy(x,y):return x%40+40*(y%40)
nbr=[[xy(z%40+a,z//40+b) for a,b in [(0,1),(1,0),(0,-1),(-1,0)]] for z in cells]
near=[{xy(z%40+a,z//40+b) for a in range(-6,7) for b in range(-6,7) if abs(a)+abs(b)<=6} for z in cells]
def run(seed,mode,loss,off=False):
 r=random.Random(seed)
 req=[-1]*800+[0]*400+[1]*400;r.shuffle(req)
 pos=r.sample([z for z in cells if req[z]<0],8)
 if seed<10000: targets=set(r.sample(cells,80))
 else:
  centers=r.sample(cells,8);targets=set()
  while len(targets)<80:
   z=r.choice(centers);targets.add(xy(z%40+round(r.gauss(0,2)),z//40+round(r.gauss(0,2))))
 know=[set() for _ in pos];blocked=[set() for _ in pos];gap=[set() for _ in pos]
 first={};sent=repeat=fail=0
 rng=random.Random(70000+seed)
 live=range(8)
 for t in range(160):
  if t==80:
   lost={z for z,i in first.items() if i<2}
   retained=len(lost & set.union(*know[2:]))
   if loss:live=range(2,8)
  events=[]
  for i in range(8):
   u=rng.random()
   if i not in live:continue
   options=nbr[pos[i]]
   # Known inaccessible cells are last resort if trapped.
   ranks=[-1 if z in blocked[i] else 0 if z in know[i] else 2 if z in gap[i] else 1 for z in options]
   best=max(ranks);ties=[z for z,v in zip(options,ranks) if v==best]
   z=ties[int(u*len(ties))]
   bad=req[z] not in (-1,i%2)
   if bad:blocked[i].add(z);fail+=1
   else:
    pos[i]=z;know[i].add(z);repeat+=z in first;first.setdefault(z,i)
   if not off and (mode in 'DE' or (mode=='C' and (bad or z not in targets)) or (mode=='B' and not bad and z in targets)):
    events.append((i,z,bad))
  for i,z,bad in events:
   for j in live:
    if i==j:continue
    if mode=='E' and (pos[j] not in near[z] or z in know[j] or (bad and (req[z]!=j%2 or z in gap[j]))):continue
    sent+=1
    if not bad:know[j].add(z)
    elif req[z]==j%2:gap[j].add(z)
    else:blocked[j].add(z)
 assert len(first)+repeat+fail==(1120 if loss else 1280)
 assert all(know[i]<=first.keys() for i in live)
 return [len(targets.intersection(first)),len(first),sum(len(know[i]) for i in live)/len(live),repeat,fail,sent,len(lost),retained]
with open('raw.csv','w') as f:
 w=csv.writer(f);w.writerow('layout seed loss mode targets unique known repeats blocks deliveries lost_first retained'.split())
 for layout,start in [('uniform',0),('clusters',10000)]:
  for seed in range(start,start+128):
   for loss in [0,1]:
    a=run(seed,'A',loss)
    if seed==start:
     for m in 'BCDE':assert run(seed,m,loss,True)==a
    for m in 'ABCDE':
     row=a if m=='A' else run(seed,m,loss)
     if m=='D':assert row[-1]==row[-2] and row[1]==row[2]
     w.writerow([layout,seed,loss,m,*row])
print('16 zero-delivery controls passed; accounting and broadcast retention checks passed')
