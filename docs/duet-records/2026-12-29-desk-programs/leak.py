import sys; sys.path.insert(0,'/root/scratch/pa/scripts'); import numpy as np, note055_reference as R
from collections import Counter,defaultdict
rng=np.random.default_rng(5201); T=defaultdict(Counter); F=defaultdict(Counter)
for g in range(240):
    a,r=R.build_graph(rng); nb=R.hop_sets(a,R.CMAX); Z=R.features(a,nb); rng.permutation(r)
    for z,x in zip(Z,r): T[tuple(z[3:6])][x]+=1; F[round(float(z[0]),4)][x]+=1
n=sum(sum(c.values()) for c in T.values())
for nme,D in (('ball sizes',T),('Forman value',F)): print(nme,len(D),'different values; region guessed right from it for',round(100*sum(max(c.values()) for c in D.values())/n,2),'% of',n,'nodes')
