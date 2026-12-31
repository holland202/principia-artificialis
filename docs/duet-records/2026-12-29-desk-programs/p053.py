"""Note 053 P4, EXPLORATORY: exact hyperbolic Delaunay (n=2) in the Klein disk against the grid reference.
cosh d(x,p) = (1-<x,p>)/sqrt((1-|x|^2)(1-|p|^2)), so at fixed x the nearest site minimises f_p(x)=g_p(1-<x,p>), g_p=1/sqrt(1-|p|^2):
f is affine in x, cells are intersections of half planes, and (i,j) is an edge iff the line f_i=f_j has a piece of positive
length inside the disk on which no other f_k is smaller."""
import io, sys, contextlib, math
import numpy as np
sys.path.insert(0,'/root/scratch/pa/scripts')
with contextlib.redirect_stdout(io.StringIO()):
    import note053_reference as R

def facets(S, rmax=1.0):
    n=len(S); g=1/np.sqrt(1-(S**2).sum(1)); A=-g[:,None]*S; b=g   # f_k(x)=A_k.x+b_k
    out=[]
    for i in range(n):
        for j in range(i+1,n):
            a=A[i]-A[j]; c=b[i]-b[j]; na=np.linalg.norm(a)
            if na<1e-15: continue
            x0=-c*a/na**2; u=np.array([-a[1],a[0]])/na
            h=rmax**2-x0@x0                                   # |x0+t u|<rmax, x0 orthogonal to u
            if h<=0: continue
            lo,hi=-math.sqrt(h),math.sqrt(h)
            for k in range(n):
                if k in (i,j): continue
                p=(A[k]-A[i])@u; q=(A[k]-A[i])@x0+b[k]-b[i]     # need q+t p>=0
                if abs(p)<1e-15:
                    if q<0: lo,hi=1,0
                elif p>0: lo=max(lo,-q/p)
                else: hi=min(hi,-q/p)
                if hi-lo<=1e-12: break
            if hi-lo>1e-12: out.append((i,j,x0,u,lo,hi))
    return out
def score(ed,lab): return 1-sum(lab[i]!=lab[j] for i,j in ed)/len(ed)
def grid_edges(S,res):
    G,keep,r=R.disk_grid(res); D=R.klein_dist(G,S); L=np.full(r*r,-1); L[keep]=D.argmin(1); L=L.reshape(r,r); E=set()
    for a,b in ((L[:,:-1],L[:,1:]),(L[:-1],L[1:])):
        m=(a>=0)&(b>=0)&(a!=b); E|={(min(u,v),max(u,v)) for u,v in zip(a[m].tolist(),b[m].tolist())}
    return E
def limit(S,lab,rmax=0.985,m=400):
    """tau->0 limit of soft: across the border p_i p_j integrates to tau/|grad(d_i^2-d_j^2)| per unit length"""
    het=tot=0
    for i,j,x0,u,lo,hi in facets(S,rmax):
        t=lo+(np.arange(m)+.5)*(hi-lo)/m; X=x0+t[:,None]*u; e=1e-5
        nrm=np.array([-u[1],u[0]])
        def q(Y): D=R.klein_dist(Y,S[[i,j]])**2; return D[:,0]-D[:,1]
        gr=np.abs(q(X+e*nrm)-q(X-e*nrm))/(2*e); w=(1/gr).mean()*(hi-lo)
        tot+=w; het+=w*(lab[i]!=lab[j])
    return 1-het/tot
if __name__=="__main__":
    grid,keep,res=R.disk_grid()
    S,lab=R.two_clusters(0.30)
    # control: exact against a fine grid. The grid can invent an edge only near a point where 4 cells almost meet, or miss a short border
    F=facets(S); E={(f[0],f[1]) for f in F}; F9=facets(S,.985); E9={(f[0],f[1]) for f in F9}
    print("edges exact %d (inside 0.985: %d), planar bound 3n-3-h=%d"%(len(E),len(E9),3*len(S)-6))
    for r in (180,720,2400):
        g=grid_edges(S,r); L={(f[0],f[1]):f[5]-f[4] for f in F9}
        print("  grid res %4d: %d edges, missing %s, extra %s"%(r,len(g),[(e,round(L[e],5)) for e in sorted(E9-g)],sorted(g-E9)))
    s=R.soft_hyperdga(S,lab,grid,.01)
    print("NOTE'S CASE soft(0.01) %.4f | grid %.4f gap %.4f | exact %.4f gap %.4f | exact inside 0.985 %.4f gap %.4f"%(s,R.hard_hyperdga(S,lab,grid,res,keep),abs(s-R.hard_hyperdga(S,lab,grid,res,keep)),score(E,lab),abs(s-score(E,lab)),score(E9,lab),abs(s-score(E9,lab))))
    gg=[];ge=[];diff=0
    for k in range(1,101):
        S2,l2=R.two_clusters(.30,seed=3+1000*k); s2=R.soft_hyperdga(S2,l2,grid,.01); h=R.hard_hyperdga(S2,l2,grid,res,keep); E2={(f[0],f[1]) for f in facets(S2)}; x=score(E2,l2)
        gg.append(abs(s2-h)); ge.append(abs(s2-x)); diff+= grid_edges(S2,180)!=E2
    gg=np.array(gg);ge=np.array(ge)
    print("100 SETS gap>=0.05: grid %d, exact %d | median grid %.4f exact %.4f | max grid %.4f exact %.4f | edge sets differ in %d"%((gg>=.05).sum(),(ge>=.05).sum(),np.median(gg),np.median(ge),gg.max(),ge.max(),diff))
    print("SWEEP sep: grid exact soft(0.02)"); P=[]
    for sep in np.linspace(.05,.60,8):
        a,l=R.two_clusters(sep); P.append((score({(f[0],f[1]) for f in facets(a)},l))); print("  %.2f %.4f %.4f %.4f"%(sep,R.hard_hyperdga(a,l,grid,res,keep),P[-1],R.soft_hyperdga(a,l,grid,.02)))
    print("  exact falls %d times"%sum(b<a-1e-12 for a,b in zip(P,P[1:])))
    lim=limit(S,lab); print("LIMIT weighted by border %.4f (m=1600: %.4f)"%(lim,limit(S,lab,m=1600)))
    for r,t in ((180,.01),(700,.01),(1400,.003),(2400,.001)):
        G=R.disk_grid(r)[0]; W=np.zeros((len(S),)*2)
        for c in range(0,len(G),200000):
            P_=R.softmax_rows(-(R.klein_dist(G[c:c+200000],S)**2)/t); W+=P_.T@P_
        np.fill_diagonal(W,0); print("  soft res %4d tau %.3f = %.4f"%(r,t,1-2*W[np.ix_(lab==0,lab==1)].sum()/W.sum()))
