import sys,random; sys.path[:0]=['/root/scratch/pa/scripts','/root/scratch/pa']; import note064_reference as R
def lb(rng,d): b=sorted(sum(rng.choices(d,k=len(d)))/len(d) for _ in range(R.BOOT)); return b[int(.025*R.BOOT)]
T={}
for seed in range(100):
    st,cs=R.feedback_batch(seed,"DRIFT"); T[seed]=R.run_arm("B3",st,cs,seed,"DRIFT")
print("changes that B3 lets through before the probe:",sum(t!=.7 for t in T.values()),"harmful under drift:",sum(R.utility(t,.75)<R.utility(.7,.75) for t in T.values()))
for c,nm in ((.75,"after the drift (change is harmful)"),(.45,"no drift (change is good)"),(.60,"half the drift")):
    print(nm,"true change per case at 0.45: %+.4f"%(R.utility(.45,c)-R.utility(.7,c)))
    for n in (5,10,20,50,100,200,400):
        ok=0
        for seed,t in T.items():
            if t==.7: continue
            r=random.Random(700_000+seed); d=[]
            for _ in range(n): s=r.random(); y=r.random()<R.p_success(s,c); d.append(((s>t)-(s>.7))*(2*y-1))
            ok+=lb(random.Random(800_000+seed),d)>0
        print("   %3d fresh cases: change goes through in %d of %d"%(n,ok,sum(t!=.7 for t in T.values())))
