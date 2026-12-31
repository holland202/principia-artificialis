import sys; sys.path.insert(0,'/root/scratch/pa/scripts')
from fractions import Fraction as Fr
import numpy as np, note054_reference as R, orc
adj,region,n=R.build_graph(); deg=np.array([len(a) for a in adj],float)
F=R.forman_curvature(adj); L=np.array(orc.node(adj)); Z=np.array(orc.node(adj,Fr(0)))
neigh=R.hop_sets(adj,R.CMAX); cost=[[len(neigh[i][r]) for r in range(R.CMAX+1)] for i in range(n)]
r=np.array([{0:3,1:2,2:1}[g] for g in region]); s=np.random.default_rng(11); X=[s.standard_normal(n) for _ in range(R.NSIG)]
B=sum(cost[i][r[i]] for i in range(n)); base=None
print("mean by region (grid, tree, clique): forman",[round(float(F[region==k].mean()),3) for k in range(3)],"lazy",[round(float(L[region==k].mean()),3) for k in range(3)],"no stay",[round(float(Z[region==k].mean()),3) for k in range(3)])
rng=np.random.default_rng(3)
for name,v in (("uniform",np.zeros(n)),("forman",F),("-forman",-F),("degree",deg),("-degree",-deg),("OR lazy",L),("-OR lazy",-L),("OR no stay",Z),("-OR no stay",-Z),("OR lazy shuffled",rng.permutation(L)),("oracle",r.astype(float))):
    c,sp=R.greedy_allocate(v,cost,B,R.CMIN,R.CMAX); m=R.run_arm(c,neigh,X,r); base=base or m
    print("%-17s rho %+.4f  MSE %.6f  gain %+.4f  spend %d  hops by region %s"%(name,R.spearman(v,r),m,(base-m)/base,sp,[round(float(c[region==k].mean()),2) for k in range(3)]))
print("Spearman with -degree: forman %+.4f, OR lazy %+.4f"%(R.spearman(F,-deg),R.spearman(L,-deg)))
