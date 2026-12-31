# EXPLORATORY, D27: does the crowd "divide the field", do shared finds "pull walkers together"? Same program, its own trace, the first maps of the registered base.
import sys; sys.path.insert(0,'/root/scratch/pa/experiments/swarm_share_001')
import run, numpy as np
from multiprocessing import Pool
plan=run.plan
def one(a):
    name,side,k,ticks,kind,m=a
    f=plan.Field(side,k,80,4,ticks=ticks)
    targets,lot=plan.pilot.world(m,run.KINDS[kind]) ,plan.lots(f,m)
    out={}
    for v,flag in run.VERSIONS.items():
        tr=[]; found,cells,_=run.search(f,targets,lot,flag,trace=tr)
        pos=[f.start]*k; seen=[{f.start} for _ in range(k)]; dist=[]
        for t,row in enumerate(tr,1):
            pos=[f.next[p][d] for p,d in zip(pos,row)]
            for s,p in zip(seen,pos): s.add(p)
            if t%10==0:
                xy=np.array([divmod(p,side) for p in pos]); d=np.abs(xy[:,None]-xy[None]); d=np.minimum(d,side-d).sum(-1); dist.append(d[np.triu_indices(k,1)].mean())
        n=sum(map(len,seen)); assert len(set().union(*seen))==cells
        out[v]=(100*cells/side**2, 100*n/k/side**2, n/cells, np.mean(dist))
    return a[:1]+(kind,),out
if __name__=='__main__':
    jobs=[(n,40,k,t,kind,run.BASE+off+i) for n,k,t,off in (('first',8,160,0),('crowd',32,40,4000)) for kind in run.KINDS for i in range(100)]
    with Pool(4) as p: res=p.map(one,jobs,chunksize=10)
    for key in dict.fromkeys(r[0] for r in res):
        rows=[r[1] for r in res if r[0]==key]
        for v in run.VERSIONS:
            a=np.array([r[v] for r in rows]); m=a.mean(0); se=a.std(0,ddof=1)/10
            print(f"{key[0]:6}{key[1]:10}{v:14} together {m[0]:6.2f}%  each walker {m[1]:5.2f}%  walkers per visited cell {m[2]:.3f} (se {se[2]:.3f})  mean distance {m[3]:.2f} (se {se[3]:.2f})")
