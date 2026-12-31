import numpy as np, io, contextlib
N={}; s=open('/root/scratch/pa/scripts/note053_reference.py').read().split('# ---------- P0 anti-vacuity')[0]
with contextlib.redirect_stdout(io.StringIO()): exec(s,N)
def exact(S,R=1.0):
    """edges (i,j) whose border inside the disk of radius R has positive length; returns {(i,j): (a,b,p,d)}"""
    g=1/np.sqrt(1-(S**2).sum(1)); A=S*g[:,None]; E={}
    # d(x,i) smaller <=> f_i(x)=g_i-<A_i,x> smaller
    n=len(S)
    for i in range(n):
        for j in range(i+1,n):
            a=A[i]-A[j]; c=g[i]-g[j]; q=a@a
            if q<1e-18: continue
            p=a*c/q; d=np.array([-a[1],a[0]])/np.sqrt(q)      # points p+t d have f_i=f_j
            h=R*R-p@p
            if h<=0: continue
            lo,hi=-np.sqrt(h),np.sqrt(h)
            for k in range(n):
                if k in(i,j): continue
                u=(g[k]-A[k]@p)-(g[i]-A[i]@p); v=-(A[k]-A[i])@d  # need u+v t>=0
                if abs(v)<1e-15:
                    if u<0: lo=hi+1
                elif v>0: lo=max(lo,-u/v)
                else: hi=min(hi,-u/v)
                if lo>=hi: break
            if hi-lo>1e-12: E[i,j]=(lo,hi,p,d)
    return E
def score(E,l): return 1-sum(l[i]!=l[j] for i,j in E)/len(E)
def gridE(S,res):
    g,k,r=N["disk_grid"](res); lab=np.argmin(N["klein_dist"](g,S),1); F=np.full(r*r,-1); F[k]=lab; L=F.reshape(r,r); e=set()
    for a,b in((L[:,:-1],L[:,1:]),(L[:-1],L[1:])):
        m=(a>=0)&(b>=0)&(a!=b); e|={(min(u,v),max(u,v)) for u,v in zip(a[m],b[m])}
    return e
def limit(S,l,E,R=.985):
    T=H=0.
    for (i,j),(lo,hi,p,d) in exact(S,R).items():
        t=np.linspace(lo,hi,2001); x=p+t[:,None]*d; e=1e-5; nn=np.array([-d[1],d[0]])
        D=lambda y:N["klein_dist"](y,S[[i,j]])
        q=lambda y:(D(y)**2)@np.array([1,-1]); w=1/np.maximum(np.abs(q(x+e*nn)-q(x-e*nn))/(2*e),1e-12); m=((w[1:]+w[:-1])/2*np.diff(t)).sum(); T+=m; H+=m*(l[i]!=l[j])
    return 1-H/T
def length(S,l,R=.985):
    E=exact(S,R); w={k:v[1]-v[0] for k,v in E.items()}; return 1-sum(w[i,j]*(l[i]!=l[j]) for i,j in w)/sum(w.values())
S,l=N["two_clusters"](.30); g,k,r=N["disk_grid"](); soft=lambda S,l,t,G=g:N["soft_hyperdga"](S,l,G,t)
E=exact(S); E9=exact(S,.985); G=gridE(S,180)
print("the note's points: exact edges %d (inside the note's radius 0.985: %d), grid edges %d; grid misses %s, grid invents %s"%(len(E),len(E9),len(G),sorted(set(E)-G),sorted(G-set(E))))
print("   shortest exact borders:",[round(x,4) for x in sorted(v[1]-v[0] for v in E.values())[:5]]," grid step %.4f"%(2*.985/179))
print("   score: grid %.4f  exact %.4f  exact in 0.985 %.4f  soft(0.01) %.4f  gap to grid %.4f  gap to exact %.4f"%(N["hard_hyperdga"](S,l,g,r,k),score(E,l),score(E9,l),soft(S,l,.01),abs(soft(S,l,.01)-score(G,l)),abs(soft(S,l,.01)-score(E,l))))
gf=N["disk_grid"](1000)[0]
print("   soft on a 1000 grid, tau 0.01 0.003 0.001:",*["%.4f"%soft(S,l,t,gf) for t in(.01,.003,.001)]," predicted limit %.4f, plain length ratio %.4f"%(limit(S,l,E),length(S,l)))
print("pulling apart"); X=[]
for sep in np.linspace(.05,.6,8):
    s2,l2=N["two_clusters"](sep); X.append([sep,soft(s2,l2,.02),score(gridE(s2,180),l2),score(exact(s2),l2)]); print("   sep %.2f soft %.4f grid %.4f exact %.4f"%tuple(X[-1]))
X=np.array(X); print("   drops: soft %d, grid %d, exact %d"%tuple((np.diff(X[:,i])<0).sum() for i in(1,2,3)))
Q=[]; dr=[]
for sd in range(100,200):
    s2,l2=N["two_clusters"](.30,seed=sd); e=exact(s2); ge=gridE(s2,180); so=soft(s2,l2,.01); Q.append([abs(so-score(e,l2)),abs(so-score(ge,l2)),len(set(e)-ge),len(ge-set(e)),so-score(e,l2),abs(so-limit(s2,l2,e))])
    dr.append((np.diff([score(exact(N["two_clusters"](x,seed=sd)[0]),l) for x in np.linspace(.05,.6,8)])<-1e-12).any())
Q=np.array(Q); print("100 other point sets: gap above 0.05: to exact %d, to grid %d; median gap %.4f and %.4f; soft above exact in %d; grid misses edges in %d sets, invents in %d; exact score drops somewhere in the sweep in %d; soft(0.01) within 0.02 of the predicted limit in %d"%((Q[:,0]>.05).sum(),(Q[:,1]>.05).sum(),np.median(Q[:,0]),np.median(Q[:,1]),(Q[:,4]>0).sum(),(Q[:,2]>0).sum(),(Q[:,3]>0).sum(),sum(dr),(Q[:,5]<.02).sum()))
