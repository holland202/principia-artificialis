import numpy as np, math
def run(seed,a,steps,dt=.01):
    g=np.random.default_rng(seed).normal(0,1,64); t=g/np.linalg.norm(g); q=np.random.default_rng(seed).normal(0,.5,64); x=q-t
    r=np.linalg.norm(x); s=1.; v=0.; d=r; near=None; hit=None; prev=abs(d)   # motion stays on one line: signed distance d (checked against the note's own loop below)
    for i in range(steps):
        D=abs(d)+1e-9; F=-(d+(.1*4*np.pi/D)*d*math.cos(4*np.pi*D))*a; ph=v+.5*dt*F; d=d+dt*ph; v=ph+.5*dt*F
        if near is None and (abs(d)>prev or d<0 and False): near=i-1
        prev=abs(d)
        if hit is None and abs(d)<1e-3: hit=i
        if near is not None and hit is not None: break
    return near,hit
import sys; sys.path.insert(0,'/root/scratch/pa/scripts')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import note048_reference as R
a2=math.exp(-2*2.6); print("check against the note's loop, seed 42: mine",run(42,1,4000)[1],run(42,a2,4000)[1],"note",R.run(aT=1.0)[0],R.run(aT=R.a_of(41.1))[0])
base={s:run(s,1,4000) for s in [42]+list(range(100))}
for eta in (1,2,4):
    a=math.exp(-eta*2.6); k=1/math.sqrt(a); Z={s:run(s,a,int(4*k*base[s][0])+10) for s in base}
    e=[abs(Z[s][0]/(k*base[s][0])-1) for s in range(100)]; h=[Z[s][1] is not None and abs(Z[s][1]/(k*base[s][0])-1)<=.15 for s in range(100)]
    print("eta %d a %.6f 1/sqrt(a) %.2f | seed 42: predicted %.0f, first within 0.001 at %s, closest at %s | 100 seeds: closest approach within 15%% in %d (largest error %.1f%%), first within 0.001 in %d"%(eta,a,k,153*k,Z[42][1],Z[42][0],sum(x<=.15 for x in e),100*max(e),sum(h)))
