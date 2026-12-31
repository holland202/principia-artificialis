import sys,random,math; sys.path[:0]=['/root/scratch/pa/scripts','/root/scratch/pa']; import note065_reference as R
from concurrent.futures import ProcessPoolExecutor
def ds(rows,names=("src1","src2","src3"),it=50):      # one-coin-per-class Dawid-Skene, started from the majority
    X=[[r["rep"][n] for n in names] for r in rows]; q=[sum(x)/3 for x in X]
    for _ in range(it):
        s1=sum(q)+1e-9; s0=len(q)-s1+2e-9; pi=min(max(s1/len(q),1e-6),1-1e-6)
        a=[min(max(sum(w*x[j] for w,x in zip(q,X))/s1,1e-4),1-1e-4) for j in range(3)]; b=[min(max(sum((1-w)*x[j] for w,x in zip(q,X))/s0,1e-4),1-1e-4) for j in range(3)]
        T={}
        for k in range(8):
            y=[k&1>0,k&2>0,k&4>0]; u=math.log(pi)+sum(math.log(a[j] if y[j] else 1-a[j]) for j in range(3)); v=math.log(1-pi)+sum(math.log(b[j] if y[j] else 1-b[j]) for j in range(3)); T[tuple(y)]=1/(1+math.exp(v-u))
        q=[T[tuple(x)] for x in X]
    return T,[(a[j]+1-b[j])/2 for j in range(3)]
def one(z):
    cond,seed=z; cases=R.world(seed)
    if cond=="UNEQUAL":
        for j,e in ((1,.02),(2,.20),(3,.35)):
            g=random.Random(400_000+10*seed+j)
            for c in cases:
                if c["acted"]: c["flip"][j]=g.random()<e
    rows,root=R.batch(cases,"CLEAN" if cond=="UNEQUAL" else cond); y={c["s"]:c["y"] for c in cases}
    T,w=ds(rows); L={"majority":R.majority,"Dawid-Skene":lambda r:T[tuple(r["rep"][n] for n in ("src1","src2","src3"))]>.5}
    for j in (1,2,3): L[f"source {j} alone"]=(lambda j:lambda r:r["rep"][f"src{j}"])(j)
    return cond,seed,w,{k:(sum(f(r)!=y[r["s"]] for r in rows)/len(rows),R.run_labels(rows,f,seed,4)) for k,f in L.items()}
if __name__=="__main__":
    U={t:R.utility(t) for t in R.GRID}
    with ProcessPoolExecutor(4) as ex: Z=list(ex.map(one,[(c,s) for c in ("UNEQUAL","ONE_CORRUPT","COMMON_HIDDEN") for s in range(100)],chunksize=5))
    for c in ("UNEQUAL","ONE_CORRUPT","COMMON_HIDDEN"):
        z=[x for x in Z if x[0]==c]; print(c,"trust that Dawid-Skene gives the sources:",[round(sum(x[2][j] for x in z)/100,3) for j in range(3)],"| fewer wrong labels than majority in",sum(x[3]["Dawid-Skene"][0]<x[3]["majority"][0] for x in z),"more in",sum(x[3]["Dawid-Skene"][0]>x[3]["majority"][0] for x in z))
        for k in z[0][3]: v=[x[3][k] for x in z]; print(f"   {k:16s} wrong labels {100*sum(a for a,_ in v)/100:.2f}%  mean change {sum(U[t]-U[.7] for _,t in v)/100:+.4f}  harmful {sum(U[t]<U[.7]-1e-12 for _,t in v)}")
