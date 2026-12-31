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

src2=open('/root/scratch/pa/scripts/note040_reference.py').read(); src2=src2[:src2.index('def _midrank')]
def dr(a):
    q,s=a
    if q=="term": p=frag(s,3.)
    else:
        L={}; exec(src2.replace("(r.random(H) > 0.4) / 0.6","(r.random(H) > %s) / %s"%(q,round(1-float(q),4))),L); p=L["train"]("dropout",s)
    N["rng"]=np.random.default_rng(31); return q,s,N["acc"](p),N["p_crit_knockout"](p),*surv(p),N["redundancy"](p)
if __name__=="__main__":
    Q=("0.2","0.4","0.6","0.75","0.85")
    with ProcessPoolExecutor(4) as ex:
        A=list(ex.map(dr,[(q,s) for q in Q for s in range(2000,2010)])); f=lambda A,k:np.array([a[2:] for a in A if a[0]==k])
        for q in Q: print("   dropout",q,np.round(f(A,q).mean(0),4))
        b=max(Q,key=lambda k:f(A,k)[:,1].mean()+f(A,k)[:,2].mean()/100); print("picked",b)
        B=list(ex.map(dr,[(q,s) for q in (b,"term") for s in range(2010,2030)])); D=f(B,"term")-f(B,b)
        for q in (b,"term"): print("   ",q,np.round(f(B,q).mean(0),4))
        print("   term minus tuned dropout",["%+.4f [%+.4f, %+.4f]"%(m,m-2.093*s,m+2.093*s) for m,s in zip(D.mean(0),D.std(0,ddof=1)/20**.5)])
        F=list(ex.map(five,[(k,s) for k in ("sparse","plain","dropout") for s in range(20)])); F=[x for x in F if x[1]>=.95]; g=np.array([x[0] for x in F]); V=np.array([x[1:] for x in F],float)
    print("60 networks: redundancy with lost units %+.3f, with sign flips %+.3f"%(sp(V[:,1],V[:,4]),sp(V[:,1],V[:,3]))); r=np.random.default_rng(0); O=[]
    for _ in range(5000):
        j=np.concatenate([r.choice(np.where(g==k)[0],4,replace=False) for k in ("sparse","plain","dropout")]); O.append([sp(V[j,1],V[j,4]),sp(V[j,1],V[j,3]),sp(V[j,2],V[j,3])])
    O=np.array(O); print("12 networks as in the note, share under +0.7: lost units %.1f%%, sign flips %.1f%%, corrected redundancy on flips %.1f%%"%tuple(100*(O<.7).mean(0)),"medians",np.round(np.median(O,0),3))
