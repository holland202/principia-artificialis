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
    for a in ("ENGINE","RANDOM"):
        S,m,f=s0,m0,f0
        for _ in range(R.ROUNDS):
            add=G[f.argmax(1)] if a=="ENGINE" else np.array([g.uniform(.05,.5) for g in rr])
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
    print("gap round0 %.4f | ENGINE %.4f RANDOM %.4f"%tuple(gap[a].mean() for a in ("round0","ENGINE","RANDOM")),"| T_full ENGINE %.4f RANDOM %.4f"%(tr["ENGINE"].mean(),tr["RANDOM"].mean()))
    print("D1 engine gap smaller in %d of %d"%((gap["ENGINE"]<gap["RANDOM"]).sum(),n)); print("D2 without the sign %d of %d (mean %.4f against %.4f)"%((abs(gap["ENGINE"])<abs(gap["RANDOM"])).sum(),n,abs(gap["ENGINE"]).mean(),abs(gap["RANDOM"]).mean()))
    print("D4 engine design better in %d of %d"%((tr["ENGINE"]<tr["RANDOM"]).sum(),n))
    rng=np.random.default_rng(77); P={"30 other climbed designs":D,"30 random chains":rng.uniform(1,3,(30,R.N))}
    for name,X in P.items():
        t=full(X).mean(1); E={}
        for a in ("round0","ENGINE","RANDOM"):
            S=A[a][1]; Y=np.array([T(X,np.tile(s,(len(X),1))).mean(1) for s in S]); E[a]=(abs(Y-t).mean(1),(Y-t).mean(1),np.array([np.corrcoef(y,t)[0,1] for y in Y]))
        print("%s: mean truth %.4f"%(name,t.mean()))
        for a in E: print("   %-7s mean error %.4f  bias %+.4f  correlation with the truth %.3f"%(a,E[a][0].mean(),E[a][1].mean(),np.median(E[a][2])))
        print("   engine's instrument has the smaller error in %d of %d, the higher correlation in %d"%((E["ENGINE"][0]<E["RANDOM"][0]).sum(),n,(E["ENGINE"][2]>E["RANDOM"][2]).sum()))
    print("mean frequency added: ENGINE %.3f RANDOM %.3f (middle of the band 0.275)"%(A["ENGINE"][1][:,4:].mean(),A["RANDOM"][1][:,4:].mean()))
