import numpy as np
r=np.random.default_rng(38); d=8
def simplex(V,s=1.0):
    u=-np.sort(-V,1); c=np.cumsum(u,1); k=np.arange(1,d+1); rho=((u+(s-c)/k)>0).sum(1)-1
    th=(s-c[np.arange(len(V)),rho])/(rho+1); return np.maximum(V+th[:,None],0)
def solid(V):
    W=np.maximum(V,0); m=W.sum(1)>1; W[m]=simplex(V[m]); return W
def ball(V):
    n=np.linalg.norm(V,axis=1,keepdims=True); return V/np.maximum(n,1)
def plane(V): return V+((1-V.sum(1))/d)[:,None]
e=np.zeros(d); e[0]=1; f=np.zeros(d); f[:4]=.25; u=np.ones(d)/np.sqrt(d)
nt=np.random.default_rng(7).dirichlet(np.ones(d))
C=[("plane sum=1, any truth",plane,nt),("simplex, note's truth (min %.3f)"%nt.min(),simplex,nt),("simplex, truth on a face",simplex,f),("simplex, truth on a corner",simplex,e),
("ball, truth on the edge",ball,u),("ball, truth inside (0.5)",ball,.5*u),("w>=0 and sum<=1, truth on a corner",solid,e),("w>=0 and sum<=1, truth inside",solid,np.full(d,.09))]
G=[10,30,100,300,1000,3000,10000,30000,100000]; T=20000
print("%-38s"%"benefit (raw minus projected error)"," ".join("%9d"%n for n in G),"  slope 100->1000, 10000->100000")
for nm,P,w in []:
    B=[];V=[]
    for n in G:
        X=w+r.normal(0,1/np.sqrt(n),(T,d)); Y=P(X); B.append((((X-w)**2).sum(1)-((Y-w)**2).sum(1)).mean()); V.append(100*(np.abs(X-Y).max(1)>1e-12).mean())
    s=lambda a,b: "%+.2f"%(np.log10(B[b]/B[a])/np.log10(G[b]/G[a])) if B[b]>0 else "none left"
    print("%-38s"%nm," ".join("%9.2e"%b for b in B)," ",s(2,4),s(6,8)); print("%-38s"%"   violated, %"," ".join("%9.1f"%v for v in V))
print("\nP6: note's regression, 400 trials; mean squared error")
def proj1(v): return simplex(v[None])[0]
for rho in (.9,):
    L=np.linalg.cholesky(.9**np.abs(np.subtract.outer(np.arange(d),np.arange(d))))
    for n in (10,20,40,80,160,320,640,1280):
        a=[];
        for t in range(400):
            X=r.normal(size=(n,d))@L.T; y=X@nt+r.normal(0,.5,n); A=X.T@X/n; b=X.T@y/n; w0=np.linalg.lstsq(X,y,rcond=None)[0]; st=1/np.linalg.eigvalsh(A)[-1]
            w=proj1(w0); z=w; q=1.
            for _ in range(600):
                wn=proj1(z-st*(A@z-b)); q2=(1+np.sqrt(1+4*q*q))/2; z=wn+(q-1)/q2*(wn-w); 
                if np.abs(wn-w).max()<1e-10: w=wn;break
                w=wn;q=q2
            a.append([((x-nt)**2).sum() for x in (w0,proj1(w0),w)])
        a=np.array(a); m=a.mean(0); D=a[:,2]-a[:,1]; print("rho %.1f n %5d raw %.5f once at the end %.5f every step %.5f  every/once %.3f  (difference %.1e +- %.1e)"%(rho,n,*m,m[2]/m[1],D.mean(),1.96*D.std()/20))
