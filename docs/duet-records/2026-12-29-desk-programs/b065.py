import sys,random; sys.path[:0]=['/root/scratch/pa/scripts','/root/scratch/pa']; import note065_reference as R
from concurrent.futures import ProcessPoolExecutor
U={t:R.utility(t) for t in R.GRID}
def one(a):
    w,seed=a; cases=R.world(seed); g=random.Random(900_000+seed)
    for c in cases:
        c["seen"]=g.random()<w
    rows,root=R.batch(cases,"AUDIT_AWARE"); by={ (c["s"]):c for c in cases}
    for r in rows:                     # a witnessed report stands as committed: src1; an unwitnessed one is revised after the draw: src1v
        r["rep"]["mix"]=r["rep"]["src1"] if by[r["s"]]["seen"] else r["rep"]["src1v"]
    return w,seed,R.run_ppi(rows,"mix",seed,R.ARMS.index("R3v")),R.run_arm("R3v",rows,root,seed),R.run_ppi(rows,"src1",seed,R.ARMS.index("R3v")),R.run_arm("R3c",rows,root,seed)
if __name__=="__main__":
    W=(0,.1,.2,.3,.4,.5,.6,.8,1); S=range(100)
    with ProcessPoolExecutor(4) as ex: Z=list(ex.map(one,[(w,s) for w in W for s in S],chunksize=5))
    h=lambda v:sum(U[t]<U[.7]-1e-12 for t in v); m=lambda v:sum(U[t]-U[.7] for t in v)/len(v)
    z=[x for x in Z if x[0]==0]; print("as in the note: R3v harmful",h([x[3] for x in z]),"mean change %.4f"%m([x[3] for x in z]),"| R3c harmful",h([x[5] for x in z]),"mean change %.4f"%m([x[5] for x in z]))
    for w in W: v=[x for x in Z if x[0]==w]; print("witnessed %.0f%%: harmful %d of 100, mean change %+.4f, no change in %d"%(100*w,h([x[2] for x in v]),m([x[2] for x in v]),sum(x[2]==.7 for x in v)),"| same as R3v" if all(x[2]==x[3] for x in v) else "","| same as committed" if all(x[2]==x[4] for x in v) else "")
