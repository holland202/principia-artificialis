import sys; sys.path.insert(0,'/root/scratch/pa/scripts'); import note067_reference as R
def pm(n,q): return [R.binom_cdf(x,n,q)-R.binom_cdf(x-1,n,q) for x in range(n+1)]
for f in (0.,.01,.03):
    for p in (.005,.04):
        N,K,A=600,20,.05; J=pm(N,.9*p+f*(1-p)); C=pm(K,.9); lo=[R.lower(c,K,A/2) for c in range(K+1)]; U=[R.upper(x,N,A/2) for x in range(130)]; V=[R.upper(x,N,A) for x in range(130)]
        s=sum(J[x] for x in range(130) if V[x]<p); c=sum(J[x]*C[k] for x in range(130) for k in range(K+1) if lo[k]>0 and U[x]/lo[k]<p)
        w=sorted((U[x]/lo[k],J[x]*C[k]) for x in range(130) for k in range(K+1) if lo[k]>0); t=0
        for v,q in w:
            t+=q
            if t>=.5: break
        print(f"false alarms {f:.2f} p {p}: S3P misses {s:.4f}, repaired bound misses {c:.4f}, its median {v:.4f} = {v/p:.1f} times the true rate")
