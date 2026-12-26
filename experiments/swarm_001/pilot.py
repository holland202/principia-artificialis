"""Run with Python 3.12: python pilot.py > summary.txt"""
from random import Random
from statistics import mean,stdev
from math import sqrt
import csv
N=40
def cell(x,y):return (x%N)*N+y%N
cells=range(N*N)
def around(i,r):
    x,y=divmod(i,N)
    return [cell(x+a,y+b) for a in range(-r,r+1) for b in range(-r,r+1)]
adj=[[cell(x+a,y+b) for a,b in [(1,0),(-1,0),(0,1),(0,-1)]] for x,y in map(lambda i:divmod(i,N),cells)]
def scent(i):
    x,y=divmod(i,N)
    return [(cell(x+a,y+b),5-abs(a)-abs(b)) for a in range(-4,5) for b in range(-4,5) if abs(a)+abs(b)<5]
def world(seed,layout):
    r=Random(seed)
    if layout=='uniform':return set(r.sample(cells,80))
    targets=set()
    for _ in range(4):
        while True:
            pool=[j for j in around(r.choice(cells),3) if j not in targets]
            if len(pool)>=20:break
        targets.update(r.sample(pool,20))
    return targets
def run(targets,draws,mode,life=20,k=8):
    start=cell(20,20)
    pos=[start]*k
    own=[{start:0} for _ in pos]
    last={start:0}
    left=targets-{start}
    finds=[(0,start)] if start in targets else []
    field=[0]*(N*N)
    expiry={}
    for t,u in enumerate(draws,1):
        if mode=='follow' and life:
            for j,w in expiry.pop(t,[]):field[j]-=w
            for _,i in finds:
                for j,w in scent(i):
                    field[j]+=w
                    expiry.setdefault(t+life,[]).append((j,w))
        new=[]
        for a,i in enumerate(pos):
            opts=[j for j in adj[i] if t-own[a].get(j,-100)>20] or adj[i]
            if mode=='avoid':
                opts=[j for j in opts if t-last.get(j,-100)>life] or opts
            if mode=='follow':
                best=max(field[j] for j in opts)
                opts=[j for j in opts if field[j]==best]
            new.append(opts[int(u[a]*len(opts))])
        pos=new
        finds=[]
        for a,i in enumerate(pos):
            own[a][i]=last[i]=t
            if i in left:
                left.remove(i);finds.append((t,i))
        if t==40:early=80-len(left)
    assert 0<=early<=80-len(left)<=min(len(last),80)
    return 80-len(left),len(last),early
if __name__=='__main__':
    with open('raw.csv','w',newline='') as f:
        out=csv.writer(f);out.writerow(['layout','seed','mode','found160','coverage','found40'])
        for layout in ('uniform','clustered'):
            arms={a:[] for a in ('personal','avoid','follow')}
            for seed in range(100):
                r=Random(10000+seed)
                draws=[[r.random() for _ in range(8)] for _ in range(160)]
                targets=world(seed,layout)
                assert len(targets)==80
                for mode in arms:
                    row=run(targets,draws,mode)
                    arms[mode].append(row)
                    out.writerow([layout,seed,mode,*row])
                for mode in ('avoid','follow'):
                    assert run(targets,draws,mode,0)==arms['personal'][-1]
                assert run(targets,draws,'personal',k=1)==run(targets,draws,'avoid',k=1)
            print(layout,'controls passed: 2 zero-trace and 1 solo per seed x 100 seeds')
            for mode,rows in arms.items():
                x,y,z=map(mean,zip(*rows))
                print(mode,'found %.3f%% coverage %.2f cells early %.2f targets'%(x*1.25,y,z))
                if mode!='personal':
                    d=[1.25*(b[0]-a[0]) for a,b in zip(arms['personal'],rows)]
                    m=mean(d);h=1.96*stdev(d)/sqrt(len(d))
                    print('paired difference %.3f pp [%.3f, %.3f]'%(m,m-h,m+h))
