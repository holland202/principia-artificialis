import os; os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np
from concurrent.futures import ProcessPoolExecutor
S=open('/root/scratch/pa/scripts/note045_reference.py').read().split('rows=[]')[0]; M={}; exec(S,M); sp=M["spearman"]
def mi(y,Hs,fr):
    pat=((Hs[:,fr]>0)@(1<<np.arange(len(fr)))).astype(int); I=0.
    for s in np.unique(pat):
        m=pat==s; ps=m.mean()
        for c in (0,1):
            j=(m&(y==c)).mean()
            if j>0: I+=j*np.log2(j/(ps*(y==c).mean()))
    return I
def one(a):
    s,n=a; r=np.random.default_rng(3900+s); X=r.normal(0,1,(n,4)); y=(X[:,0]>0)*1; p=[r.normal(0,.5,(4,16)),np.zeros(16),r.normal(0,.5,(16,1)),np.zeros(1)]
    f=lambda Z:(np.tanh(Z@p[0]+p[1])@p[2]+p[3]).ravel()
    for _ in range(2500):
        H=np.tanh(X@p[0]+p[1]); g=(1/(1+np.exp(-(H@p[2]+p[3]).ravel()))-y)/n; G=np.outer(g,p[2].ravel())*(1-H**2)
        p[0]-=.35*X.T@G; p[1]-=.35*G.sum(0); p[2]-=.35*H.T@g[:,None]; p[3]-=.35*g.sum()
    tr=((f(X)>0)==y).mean(); Z=np.random.default_rng(1).normal(0,1,(6000,4)); te=((f(Z)>0)==(Z[:,0]>0)).mean(); Hs=np.tanh(Z@p[0]+p[1]); q=np.random.default_rng(2); F=[q.choice(16,4,replace=False) for _ in range(40)]
    R=[np.mean([mi((Z[:,b]>0)*1,Hs,fr)-mi((q.permutation(Z[:,b])>0)*1,Hs,fr) for fr in F]) for b in range(4)]
    W=(p[0]**2).sum(1); return tr,te,R[0],np.mean(R[1:]),W[0]/W.sum()
if __name__=="__main__":
    with ProcessPoolExecutor(4) as ex:
        for n in (24,100):
            V=np.array(list(ex.map(one,[(s,n) for s in range(100)]))); gap=V[:,0]-V[:,1]
            print("%d examples: training accuracy %.3f, fresh %.3f (%.3f to %.3f), redundancy task %.3f distractors %.3f"%(n,V[:,0].mean(),V[:,1].mean(),V[:,1].min(),V[:,1].max(),V[:,2].mean(),V[:,3].mean()))
            for i,nm in ((2,"redundancy of the task bit"),(3,"redundancy of the distractors"),(4,"share of the weights on x1")): print("   %-30s rho with fresh accuracy %+.3f, with the gap %+.3f"%(nm,sp(V[:,i],V[:,1]),sp(V[:,i],gap)))
