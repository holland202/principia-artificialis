import sys,os; os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
from concurrent.futures import ProcessPoolExecutor
src=open('/root/scratch/pa/scripts/note045_reference.py').read().split('rows=[]')[0]; N={}; exec(src,N)
def one(a):
    g,s=a; N["rng"]=np.random.default_rng(31); p=N["train"](g,1000+s); ac=N["acc"](p)
    X,_=N["data"](3000,np.random.default_rng(4)); y=X[:,0]>0; H=np.tanh(X@p[0]+p[1]); L=(H@p[2]+p[3]).ravel()
    c=np.abs(p[2].ravel())*H.std(0); eff=c.sum()**2/(c**2).sum(); r=np.random.default_rng(5); d=[]
    for _ in range(200):
        k=np.ones(20); k[r.choice(20,8,replace=False)]=0; d.append((((H*k)@p[2]+p[3]).ravel()>0)==y)
    return g,ac,N["redundancy"](p),N["steps_to_forget"](p),np.abs(L).mean(),np.sqrt((p[2]**2).sum()),eff,np.mean(d)
if __name__=="__main__":
    J=[(g,s) for g in ("sparse","plain","dropout") for s in range(20)]
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(one,J))
    R=[r for r in R if r[1]>=.95]; g=np.array([r[0] for r in R]); V=np.array([r[1:] for r in R],float); sp=N["spearman"]
    nm=("accuracy","redundancy","steps to forget","mean |logit|","output weight norm","effective units","survives damage"); print(len(R),"networks")
    for k in ("sparse","plain","dropout"): print(k,(g==k).sum(),{n:round(float(V[g==k,i].mean()),3) for i,n in enumerate(nm)})
    for t in (2,6):
        print("rho with",nm[t])
        for i in (1,3,4,5,0):
            w=[sp(V[g==k,i],V[g==k,t]) for k in ("sparse","plain","dropout")]; print("   %-20s all %+.3f | inside sparse %+.2f plain %+.2f dropout %+.2f, mean %+.2f"%(nm[i],sp(V[:,i],V[:,t]),*w,np.mean(w)))
