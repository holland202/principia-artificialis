"""Ollivier-Ricci curvature, exact. kappa(u,v)=1-W1(mu_u,mu_v), graph distance, mu_u = a at u, (1-a)/deg on each neighbour.
Exact transport: masses are integers over a common denominator; solved as an assignment (Hungarian) on unit masses after
cancelling what both walks share (allowed, because the cost is a metric)."""
import math
from fractions import Fraction as Fr
def hungarian(C):
    n=len(C); INF=10**9; u=[0]*(n+1); v=[0]*(n+1); p=[0]*(n+1); way=[0]*(n+1)
    for i in range(1,n+1):
        p[0]=i; j0=0; mn=[INF]*(n+1); used=[False]*(n+1)
        while True:
            used[j0]=True; i0=p[j0]; d=INF; j1=0; row=C[i0-1]
            for j in range(1,n+1):
                if not used[j]:
                    c=row[j-1]-u[i0]-v[j]
                    if c<mn[j]: mn[j]=c; way[j]=j0
                    if mn[j]<d: d=mn[j]; j1=j
            for j in range(n+1):
                if used[j]: u[p[j]]+=d; v[j]-=d
                else: mn[j]-=d
            j0=j1
            if p[j0]==0: break
        while j0: p[j0]=p[way[j0]]; j0=way[j0]
    return sum(C[p[j]-1][j-1] for j in range(1,n+1))
def dist(adj,x,y):                                 # neighbours of an edge's ends are at most 3 apart
    if x==y: return 0
    if y in adj[x]: return 1
    return 2 if adj[x]&adj[y] else 3
CACHE={}
def edge(adj,u,v,a=Fr(1,2)):
    m={}
    for w,s in ((u,1),(v,-1)):
        m[w]=m.get(w,0)+s*a
        for y in adj[w]: m[y]=m.get(y,0)+s*(1-a)/len(adj[w])
    P=[(x,q) for x,q in m.items() if q>0]; N=[(x,-q) for x,q in m.items() if q<0]
    if not P: return Fr(1)
    D=[[dist(adj,x,y) for y,_ in N] for x,_ in P]
    key=tuple(sorted((q,tuple(sorted(zip((r for _,r in N),row)))) for (_,q),row in zip(P,D)))
    k2=(key,tuple(sorted((r,tuple(sorted(zip((q for _,q in P),(D[i][j] for i in range(len(P))))))) for j,(_,r) in enumerate(N))))
    full=(tuple(q for _,q in P),tuple(r for _,r in N),tuple(map(tuple,D)))
    if full in CACHE: return CACHE[full]
    L=1
    for _,q in P+N: L=L*q.denominator//math.gcd(L,q.denominator)
    g=0
    for _,q in P+N: g=math.gcd(g,int(q*L))
    C=[]
    cols=[j for j,(_,r) in enumerate(N) for _ in range(int(r*L)//g)]
    for i,(_,q) in enumerate(P):
        for _ in range(int(q*L)//g): C.append([D[i][j] for j in cols])
    CACHE[full]=r=1-Fr(hungarian(C)*g,L)
    return r
def node(adj,a=Fr(1,2)):
    e={}
    for u in range(len(adj)):
        for v in adj[u]:
            if u<v: e[u,v]=edge(adj,u,v,a)
    return [float(sum(e[min(u,v),max(u,v)] for v in adj[u])/len(adj[u])) if adj[u] else 0.0 for u in range(len(adj))]
def g(n,E):
    A=[set() for _ in range(n)]
    for x,y in E: A[x].add(y); A[y].add(x)
    return A
if __name__=="__main__":
    ok=True
    def chk(name,adj,u,v,a,want):
        global ok; got=edge(adj,u,v,a); ok&=got==want; print("%-34s %-6s want %-6s %s"%(name,got,want,"ok" if got==want else "WRONG"))
    H=Fr(1,2); Z=Fr(0)
    # by hand: complete graph K_n: kappa_0=(n-2)/(n-1), lazy(1/2)= n/(2(n-1)); long path 0; 4-cycle kappa_0=0 -> lazy 1/2; star edge kappa_0=0 -> lazy 1/2... tree 3-3: -2/3 -> -1/3
    chk("triangle, no stay",g(3,[(0,1),(1,2),(0,2)]),0,1,Z,Fr(1,2)); chk("triangle, lazy",g(3,[(0,1),(1,2),(0,2)]),0,1,H,Fr(3,4))
    P=g(8,[(i,i+1) for i in range(7)]); chk("long path, no stay",P,3,4,Z,Fr(0)); chk("long path, lazy",P,3,4,H,Fr(0))
    C4=g(4,[(0,1),(1,2),(2,3),(3,0)]); chk("4-cycle, no stay",C4,0,1,Z,Fr(0)); chk("4-cycle, lazy",C4,0,1,H,Fr(1,2))
    T=g(6,[(0,1),(0,2),(0,3),(1,4),(1,5)]); chk("tree 3-3, no stay",T,0,1,Z,Fr(-2,3)); chk("tree 3-3, lazy",T,0,1,H,Fr(-1,3))
    S=g(4,[(0,1),(0,2),(0,3)]); chk("star of 3, no stay",S,0,1,Z,Fr(0)); chk("star of 3, lazy",S,0,1,H,Fr(1,3))
    K=g(6,[(i,j) for i in range(6) for j in range(i)]); chk("K6, no stay",K,0,1,Z,Fr(4,5)); chk("K6, lazy",K,0,1,H,Fr(3,5))
    # exact against brute force over all assignments on random small problems
    import itertools,random
    random.seed(1); bad=0
    for _ in range(500):
        n=random.randint(1,6); C=[[random.randint(0,3) for _ in range(n)] for _ in range(n)]
        bad+=hungarian(C)!=min(sum(C[i][p[i]] for i in range(n)) for p in itertools.permutations(range(n)))
    print("transport against brute force: %d of 500 wrong"%bad); print("CONTROLS","PASS" if ok and not bad else "FAIL")
