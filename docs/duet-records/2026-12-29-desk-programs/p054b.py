"""AFTER the result of p054 (one graph): does '-OR lazy beats uniform' hold on other graphs of the same family? closed-form loss of note 055."""
import sys; sys.path.insert(0,'/root/scratch/pa/scripts')
import numpy as np, note054_reference as R4, note055_reference as R5, orc
from fractions import Fraction as Fr
arms=("forman","-degree","-OR stay 0","-OR stay 1/4","-OR stay 1/2","-OR stay 3/4","OR stay 1/2")
res={c:{a:[] for a in arms} for c in ("coupled","shuffled need")}
for k in range(40):
    rng=np.random.default_rng(6101+k); adj,reg=R5.build_graph(rng); nb=R5.hop_sets(adj,4); rc=np.array([{0:3,1:2,2:1}[x] for x in reg]); rd=rng.permutation(rc)
    deg=np.array([len(a) for a in adj],float); V={"forman":R4.forman_curvature(adj),"-degree":-deg}
    for q in (Fr(0),Fr(1,4),Fr(1,2),Fr(3,4)): V["-OR stay %s"%q]=-np.array(orc.node(adj,q))
    V["OR stay 1/2"]=-V["-OR stay 1/2"]
    for cond,r in (("coupled",rc),("shuffled need",rd)):
        L,E,C=R5.exact_labels(nb,r); cost=[[int(x) for x in row] for row in C]; B=int(sum(C[i,rc[i]] for i in range(len(r))))
        f=lambda v:R5.arm_loss(R4.greedy_allocate(v,cost,B,1,4)[0],L); u=f(np.zeros(len(r)))
        for a in arms: res[cond][a].append((u-f(V[a]))/u)
for c in res:
    print("---",c,"(40 random graphs)")
    for a in arms: v=np.array(res[c][a]); print("  %-13s median gain %+.4f  range %+.4f to %+.4f  above 0 in %d, above +0.10 in %d"%(a,np.median(v),v.min(),v.max(),(v>0).sum(),(v>.1).sum()))
