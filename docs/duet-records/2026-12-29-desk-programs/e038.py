import numpy as np
d=8
def proj(V):
    u=-np.sort(-V,1); c=np.cumsum(u,1); k=np.arange(1,d+1); r=(np.where(u+(1-c)/k>0,k,0)).max(1); th=(1-c[np.arange(len(V)),r-1])/r; return np.maximum(V+th[:,None],0)
rng=np.random.default_rng(38); w=np.random.default_rng(7).dirichlet(np.ones(d)); print("distance of the note's own truth to its projection",np.abs(proj(w[None])-w).max())
def errs(t,n,B=4000):
    # OLS with random normal design: w_ols - t = L^-T z, exact in law via Wishart; draw X directly for small n
    r=p=0
    X=rng.normal(size=(B,n,d)) if n<=640 else None
    if X is not None: G=np.einsum('bij,bik->bjk',X,X)
    else: Z=rng.normal(size=(B,d,d)); G=n*np.eye(d)+np.sqrt(n)*(Z+Z.transpose(0,2,1))/np.sqrt(2)*1.0
    L=np.linalg.cholesky(G); z=.5*rng.normal(size=(B,d)); e=np.linalg.solve(L.transpose(0,2,1),z[:,:,None])[:,:,0]
    V=t+e; return (e**2).sum(1).mean(),((proj(V)-t)**2).sum(1).mean()
N=[10,20,40,80,160,320,640]
print("well-specified: benefit / raw error by n:",[round(1-b/a,3) for a,b in (errs(w,n) for n in N)])
for kind in ("sum too large","one weight negative"):
    for D in (.1,.2,.4):
        if kind=="sum too large": t=w+D/np.sqrt(d)
        else: t=w.copy(); j=t.argmin(); t[j]=-D*np.sqrt((d-1)/d); t+= (1-t.sum())/(d-1)*(np.arange(d)!=j)
        dist=np.linalg.norm(proj(t[None])[0]-t); R=[errs(t,n) for n in N]; x=[a-b for a,b in R]; c=None
        for i in range(len(N)-1):
            if x[i]>0>=x[i+1]: c=np.exp(np.log(N[i])+(np.log(N[i+1])-np.log(N[i]))*x[i]/(x[i]-x[i+1])); break
        print(f"{kind:20s} distance {dist:.3f} raw-projected by n:",[round(v,4) for v in x],"crossing n",None if c is None else round(c),"n*d^2",None if c is None else round(c*dist**2,2))
