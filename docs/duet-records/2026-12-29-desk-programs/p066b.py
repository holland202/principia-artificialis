"""Note 066, EXPLORATORY: is the engine's surrogate honest beyond its own design? All seeds climb in lock step (same rule as
note066_reference.optimise, one generator per seed); transfer matrices as a real recursion."""
import sys; sys.path.insert(0,'/root/scratch/pa/scripts')
import numpy as np, note066_reference as R
from concurrent.futures import ProcessPoolExecutor
def T(M,W):                                    # M (B,N) masses, W (B,F) frequencies -> (B,F)
    w2=W**2; a,b,c,d=np.ones_like(W),np.zeros_like(W),np.zeros_like(W),np.ones_like(W)
    for k in range(M.shape[1]):
        t=2-M[:,k:k+1]*w2; a,b,c,d=t*a-c,t*b-d,a,b
    q=np.arccos(1-R.M0*w2/2); e=np.exp(1j*q); f=np.conj(e)   # W=P^-1 M P, P=[[e,f],[1,1]]; W11=(-(a f+b)+e(c f+d))/(e-f)
    return np.abs((e-f)/(-(a*f+b)+e*(c*f+d)))**2
G=R.GRID
def opt(S,seeds):
    B=len(seeds); rg=[np.random.default_rng(s) for s in seeds]; m=np.full((B,R.N),2.); best=T(m,S).mean(1); r=np.arange(B)[:,None]
    for _ in range(R.GENS):
        ix=[];st=[]
        for g in rg: ix.append(g.choice(R.N,R.MUT,replace=False)); st.append(g.normal(0,R.SIGMA,R.MUT))
        ix=np.array(ix); c=m.copy(); c[r,ix]=np.clip(c[r,ix]+np.array(st),1,3); v=T(c,S).mean(1); ok=v<=best; m[ok]=c[ok]; best[ok]=v[ok]
    return m
def full(m): return T(m,np.tile(G,(len(m),1)))
def arms(seeds):
    B=len(seeds); s0=np.tile(np.array(R.S0),(B,1)); m0=opt(s0,seeds); f0=full(m0); rr=[np.random.default_rng(1000+s) for s in seeds]; out={"round0":(m0,s0)}
    rr2=[np.random.default_rng(7000+s) for s in seeds]
    for a in ("ENGINE","RANDOM","EVEN","MIXED"):
        S,m,f=s0,m0,f0
        if a=="EVEN":
            S=np.hstack([s0,np.tile(.05+.45*(np.arange(R.ROUNDS)+.5)/R.ROUNDS,(B,1))]); m=opt(S,seeds); out[a]=(m,S); continue
        for q in range(R.ROUNDS):
            add=G[f.argmax(1)] if a=="ENGINE" or (a=="MIXED" and q%2==0) else np.array([g.uniform(.05,.5) for g in (rr if a=="RANDOM" else rr2)])
            S=np.hstack([S,add[:,None]]); m=opt(S,seeds); f=full(m)
        out[a]=(m,S)
    return out
def panel(seeds):                              # other designs: climbed against ten random frequencies each, other seeds
    S=np.array([np.random.default_rng(50000+s).uniform(.05,.5,10) for s in seeds]); return opt(S,seeds)
def job(x): return (arms if x[0]=="a" else panel)(x[1])
if __name__=="__main__":
    check=sys.argv[1:]==["check"]; seeds=list(range(10)) if check else list(range(2000,2040))
    k=np.array_split(seeds,2 if check else 3)
    with ProcessPoolExecutor(4) as ex: r=list(ex.map(job,[("a",list(map(int,s))) for s in k]+[("p",list(range(3000,3030)))]))
    D=r.pop(); A={a:(np.vstack([x[a][0] for x in r]),np.vstack([x[a][1] for x in r])) for a in r[0]}
    n=len(seeds); tr={a:full(m).mean(1) for a,(m,S) in A.items()}; ts={a:T(m,S).mean(1) for a,(m,S) in A.items()}; gap={a:tr[a]-ts[a] for a in A}
    N=("round0","ENGINE","RANDOM","EVEN","MIXED"); w=lambda x,y:"%d of %d"%((x<y).sum(),n)
    rng=np.random.default_rng(77); X={"other climbed designs":D,"random chains":rng.uniform(1,3,(30,R.N))}; E={}
    for nm,x in X.items():
        t=full(x).mean(1)
        for a in N: Y=np.array([T(x,np.tile(s_,(len(x),1))).mean(1) for s_ in A[a][1]]); E[nm,a]=(abs(Y-t).mean(1),(Y-t).mean(1))
    for a in N: print("%-7s own gap %+.4f  design T_full %.4f | error on other climbed designs %.4f (bias %+.4f), on random chains %.4f (bias %+.4f)"%(a,gap[a].mean(),tr[a].mean(),*[q for nm in X for q in (E[nm,a][0].mean(),E[nm,a][1].mean())]))
    R_,V,M,K="RANDOM","EVEN","MIXED","ENGINE"; o="other climbed designs"
    print("H1 own gap EVEN < RANDOM",w(gap[V],gap[R_])," | without the sign",w(abs(gap[V]),abs(gap[R_]))); print("H2 error on others EVEN < RANDOM",w(E[o,V][0],E[o,R_][0])); print("H3 design EVEN better than RANDOM",w(tr[V],tr[R_]),"| than ENGINE",w(tr[V],tr[K]))
    print("H4 own gap MIXED < RANDOM",w(gap[M],gap[R_]),"| error on others RANDOM < MIXED",w(E[o,R_][0],E[o,M][0]))
