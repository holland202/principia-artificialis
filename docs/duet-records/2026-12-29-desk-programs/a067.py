import sys; sys.path.insert(0,'/root/scratch/pa/scripts'); import note067_reference as R
from math import comb
def pm(n,q): return [R.binom_cdf(x,n,q)-R.binom_cdf(x-1,n,q) for x in range(n+1)]
def miss(real,can,p,K=20,N=600,A=.05):
    J=pm(N,real*p); C=pm(K,can); lo=[R.lower(c,K,A/2) for c in range(K+1)]; t=0
    U=[R.upper(x,N,A/2) for x in range(120)]; F=[0]
    for x in J: F.append(F[-1]+x)
    for c in range(K+1):
        if lo[c]<=0: continue
        k=sum(u<p*lo[c] for u in U); t+=C[c]*F[k]
    return t
print("control, note P4 cells (same sensitivity): ",{(s,p):round(miss(s,s,p),4) for s in (1.0,.9,.5,.1) for p in (.005,.04)})
print("note P6 cell (real 0.1, canaries always caught):",round(miss(.1,1.0,.04),4))
print("D2: real 0.6, canaries 0.95, p 0.04: miss",round(miss(.6,.95,.04),4))
print("more canaries:",{K:round(miss(.6,.95,.04,K),4) for K in (10,20,50,100,200,500)})
print("real sensitivity, canaries 0.95, K=20:",{r:round(miss(r,.95,.04),4) for r in (.95,.9,.8,.75,.7,.65,.6,.5,.4)})
print("the same with K=200:",{r:round(miss(r,.95,.04,200),4) for r in (.95,.9,.85,.8,.75,.7,.65,.6,.5)})
print("other rates, real 0.6, K=20:",{p:round(miss(.6,.95,p),4) for p in (.005,.01,.02,.04,.08,.12)})
