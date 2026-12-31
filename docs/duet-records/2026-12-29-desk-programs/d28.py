# EXPLORATORY, D28: is E11's test too easy? The wrong path's distance shrinks from "at least 20" to exactly d. Same bench as fer.py, own random stream (77).
import sys; sys.path.insert(0,'/root/scratch/pa/experiments/fer_001')
import numpy as np, fer
F=fer.note.free_energy
def pair(rng,d):
    W=50
    def path(k):
        s=int(rng.integers(0,W)); ok=[w for w in (s-k,s+k) if 0<=w<W]
        return fer.smooth(fer.peaked(s,.9),fer.peaked(int(rng.choice(ok)),rng.uniform(.7,.9)))
    return path(1),path(d)
def go(d,seed,noise,n=400):
    rng=np.random.default_rng([77,d,seed]); P=[[fer.noisy(p,rng,noise) for p in pair(rng,d)] for _ in range(n)]
    return fer.auc([F(p[0]) for p in P],[F(p[1]) for p in P]), fer.auc([fer.movement(p[0]) for p in P],[fer.movement(p[1]) for p in P])
for noise in (.1,.3):
    for d in (1,2,3,5,8,12,20):
        r=np.array([go(d,s,noise,200) for s in range(5)])
        print(f"noise {noise}  distance {d:2d}   F {np.median(r[:,0]):.4f} [{r[:,0].min():.4f}, {r[:,0].max():.4f}]   movement {np.median(r[:,1]):.4f}",flush=True)
