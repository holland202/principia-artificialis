import os; os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
from concurrent.futures import ProcessPoolExecutor
src=open('/root/scratch/pa/scripts/note040_reference.py').read(); src=src[:src.index('def _midrank')]; N={}; exec(src,N); H=20
S=open('/root/scratch/pa/scripts/note045_reference.py').read().split('rows=[]')[0]; M={}; exec(S,M); sp=M["spearman"]
sig=lambda z:1/(1+np.exp(-z))
def frag(seed,lam,steps=2600,bs=64,lr=.3):
    r=np.random.default_rng(seed); p=[r.normal(0,.4,(4,H)),np.zeros(H),r.normal(0,.4,(H,1)),np.zeros(1)]; v=np.zeros(H); vb=0.
    for _ in range(steps):
        X,y=N["data"](bs,r); h=np.tanh(X@p[0]+p[1]); g=(sig((h@p[2]+p[3]).ravel())-y)/bs
        k=np.argsort(r.random((bs,H)),1)<5; hk=h*k; q=lam*(sig(hk@v+vb)-y)/bs
        gH=(np.outer(g,p[2].ravel())+q[:,None]*v*k)*(1-h**2); gv=hk.T@q/max(lam,1e-9); gb=q.sum()/max(lam,1e-9)
        p[0]-=lr*X.T@gH; p[1]-=lr*gH.sum(0); p[2]-=lr*h.T@g[:,None]; p[3]-=lr*g.sum(); v-=lr*gv; vb-=lr*gb
    return p
def surv(p):
    X,y=N["data"](3000,np.random.default_rng(4)); h=np.tanh(X@p[0]+p[1]); r=np.random.default_rng(5); o=[]
    for m in (8,14):
        o.append(np.mean([(((h*(np.isin(np.arange(H),r.choice(H,m,replace=False),invert=True)))@p[2]+p[3]).ravel()>0)==(y==1) for _ in range(200)]))
    return o
def one(a):
    k,s=a; p=frag(s,float(k)) if k[0].isdigit() else N["train"](k,s); N["rng"]=np.random.default_rng(31)
    return k,s,N["acc"](p),N["p_crit_knockout"](p),*surv(p),N["redundancy"](p)
def five(a):
    k,s=a; p=N["train"](k,1000+s); N["rng"]=np.random.default_rng(31); R=N["redundancy"](p); rf=[]
    for t in range(12):
        q=[w.copy() for w in p]; f=np.random.default_rng(600+t).random(q[0].shape)<.2; q[0][f]*=-1; N["rng"]=np.random.default_rng(31+t)
        rf.append(N["redundancy"](q,n=3000,reps=20))
    return k,N["acc"](p),R,np.mean(rf),N["p_crit_flip"](p),N["p_crit_knockout"](p)
if __name__=="__main__":
    with ProcessPoolExecutor(4) as ex:
        A=list(ex.map(one,[(k,s) for k in ("plain","dropout","0.3","1","3","10") for s in range(2000,2010)])); print("R7, picking the strength on seeds 2000 to 2009")
        f=lambda A,k:np.array([a[2:] for a in A if a[0]==k]); nm="accuracy, tolerance (note's p_crit), accuracy with 8 of 20 lost, with 14 lost, redundancy"
        print("   ",nm)
        for k in ("plain","dropout","0.3","1","3","10"): print("   %-8s"%k,np.round(f(A,k).mean(0),4))
        best=max(("0.3","1","3","10"),key=lambda k:f(A,k)[:,1].mean()+f(A,k)[:,2].mean()/100); print("picked",best)
        B=list(ex.map(one,[(k,s) for k in ("plain","dropout",best) for s in range(2010,2030)])); print("judged on seeds 2010 to 2029")
        for k in ("plain","dropout",best): print("   %-8s"%k,np.round(f(B,k).mean(0),4),"min accuracy %.3f"%f(B,k)[:,0].min())
        for o in ("dropout","plain"):
            D=f(B,best)-f(B,o); print("   term minus",o,[("%+.4f [%+.4f, %+.4f]"%(m,m-2.093*s,m+2.093*s)) for m,s in zip(D.mean(0),D.std(0,ddof=1)/20**.5)])
        F=list(ex.map(five,[(k,s) for k in ("sparse","plain","dropout") for s in range(20)])); F=[x for x in F if x[1]>=.95]; g=np.array([x[0] for x in F]); V=np.array([x[1:] for x in F],float)
    print("R5,",len(F),"networks; rho with tolerance to sign flips")
    for i,n in ((1,"redundancy"),(2,"redundancy under 20% flips"),(0,"accuracy")):
        print("   %-28s all %+.3f | inside %s"%(n,sp(V[:,i],V[:,3])," ".join("%s %+.2f"%(k,sp(V[g==k,i],V[g==k,3])) for k in ("sparse","plain","dropout"))))
    print("   distinct tolerance values",np.unique(V[:,3].round(3)))
