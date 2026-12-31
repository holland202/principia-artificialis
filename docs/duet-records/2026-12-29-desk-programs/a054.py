import numpy as np, itertools, math
from collections import deque
N={"__name__":"x"}; exec(open('/root/scratch/pa/scripts/note054_reference.py').read(),N)
def hungarian(C):
    n=len(C); u=np.zeros(n+1); v=np.zeros(n+1); p=np.zeros(n+1,int); way=np.zeros(n+1,int); I=1e18
    for i in range(1,n+1):
        p[0]=i; j0=0; mv=np.full(n+1,I); us=np.zeros(n+1,bool)
        while True:
            us[j0]=True; i0=p[j0]; cur=C[i0-1]-u[i0]-v[1:]; f=~us[1:]; b=f&(cur<mv[1:]); mv[1:][b]=cur[b]; way[1:][b]=j0
            t=np.where(f,mv[1:],I); j1=int(t.argmin())+1; d=t[j1-1]; u[p[us]]+=d; v[us]-=d; mv[~us]-=d; j0=j1
            if p[j0]==0: break
        while j0: j1=way[j0]; p[j0]=p[j1]; j0=j1
    return sum(C[p[j]-1][j-1] for j in range(1,n+1))
r=np.random.default_rng(0)
for _ in range(200):
    C=r.integers(0,4,(5,5)).astype(float); assert abs(hungarian(C)-min(sum(C[i,q[i]] for i in range(5)) for q in itertools.permutations(range(5))))<1e-9
adj,region,n=N["build_graph"]()
def bfs(s,m=3):
    d={s:0};q=deque([s])
    while q:
        a=q.popleft()
        if d[a]<m:
            for b in adj[a]:
                if b not in d: d[b]=d[a]+1;q.append(b)
    return d
D=[bfs(i) for i in range(n)]
def orc(u,v):
    A=sorted(adj[u]);B=sorted(adj[v]);L=math.lcm(len(A),len(B)); a=[x for x in A for _ in range(L//len(A))]; b=[x for x in B for _ in range(L//len(B))]
    return 1-hungarian(np.array([[D[x][y] for y in b] for x in a],float))/L
ed={(u,v):orc(u,v) for u in range(n) for v in adj[u] if u<v}
OR=np.array([np.mean([ed[min(i,j),max(i,j)] for j in adj[i]]) for i in range(n)]); F=N["forman_curvature"](adj); deg=np.array([len(a) for a in adj],float)
print("known cases: clique edge %.3f (theory 0.8 for a lone K6), inner grid edge %.3f (theory 0), inner tree edge %.3f (theory -0.667)"%(ed[min(k for k in ed if region[k[0]]==region[k[1]]==2 and deg[k[0]]==deg[k[1]]==5)],ed[(12*5+5,12*5+6)],ed[(144+1,144+3)]))
for g,nm in enumerate(("grid","tree","cliques")): print("   %-8s needs radius %d | Forman mean %+.2f | Ollivier mean %+.3f | degree %.2f"%(nm,{0:3,1:2,2:1}[g],F[region==g].mean(),OR[region==g].mean(),deg[region==g].mean()))
neigh=N["hop_sets"](adj,4); cost=[[len(neigh[i][q]) for q in range(5)] for i in range(n)]
rc=np.array([{0:3,1:2,2:1}[g] for g in region]); rd=np.random.default_rng(7).permutation(rc); sr=np.random.default_rng(11); X=[sr.standard_normal(n) for _ in range(40)]; B=sum(cost[i][rc[i]] for i in range(n))
def table(k,rt,seed=0):
    k=np.round(k,6); h=np.random.default_rng(seed).random(n)<.5; m=rt[h].mean(); T={x:rt[h&(k==x)].mean() if (h&(k==x)).any() else m for x in np.unique(k)}; return np.array([T[x] for x in k]),~h
mse=lambda s,rt:N["run_arm"](N["greedy_allocate"](s,cost,B,1,4)[0],neigh,X,rt)
for cn,rt in(("coupled",rc),("decoupled",rd)):
    U=mse(np.zeros(n),rt); print("%s: uniform %.6f; rank correlation with the needed radius: Forman %+.4f, Ollivier %+.4f, degree %+.4f"%(cn,U,N["spearman"](F,rt),N["spearman"](OR,rt),N["spearman"](deg,rt)))
    for nm,s in(("Forman",F),("Ollivier",OR),("minus Ollivier",-OR),("degree",deg),("minus degree",-deg)): m=mse(s,rt); print("   %-28s %.6f  gain %+.4f"%(nm,m,1-m/U))
    for nm,k in(("Forman",F),("Ollivier",OR),("degree",deg)):
        w=[]
        for sd in range(20): t,h=table(k,rt,sd); w.append(1-mse(t,rt)/U)
        print("   table on %-19s gain %+.4f (%+.4f to %+.4f over 20 splits), %d values"%(nm,np.mean(w),min(w),max(w),len(np.unique(np.round(k,6)))))
