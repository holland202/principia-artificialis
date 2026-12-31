import sys, os; sys.path.insert(0,'/root/scratch/pa/scripts')
os.environ.setdefault("OMP_NUM_THREADS","1")
import numpy as np, note055_reference as R, orc
from concurrent.futures import ProcessPoolExecutor
SETS=("nine","nine, OR for Forman","eight, no curvature","OR alone","Forman alone","degree alone")
def one(seed,G=240,EP=40):
    rng=np.random.default_rng(seed); rr={0:3,1:2,2:1}; P=[]
    for g in range(G):                                   # same order of random draws as the note's main()
        adj,reg=R.build_graph(rng); nb=R.hop_sets(adj,R.CMAX); Z=R.features(adj,nb); rc=np.array([rr[x] for x in reg]); rng.permutation(rc)
        L,E,C=R.exact_labels(nb,rc); K=np.array(orc.node(adj),np.float32)[:,None]; P.append((Z,K,L,E,C,rc))
    nv=max(1,int(.15*G)); o=np.random.default_rng(seed+1).permutation(G); va=sorted(o[:nv].tolist()); tr=sorted(o[nv:].tolist())
    def F(p,s):
        Z,K=p[0],p[1]
        return {"nine":Z,"nine, OR for Forman":np.hstack([K,Z[:,1:]]),"eight, no curvature":Z[:,1:],"OR alone":K,"Forman alone":Z[:,:1],"degree alone":Z[:,1:2]}[s]
    E=np.concatenate([P[i][3] for i in tr]); Ev=np.concatenate([P[i][3] for i in va]); out={}
    def alloc(fn):
        t=0;n=0
        for gi in va:
            Z,K,L,e,C,rc=P[gi]; c,_=R.allocate(fn(P[gi],gi),C,float(C[np.arange(len(L)),rc].sum())); t+=R.arm_loss(c,L)*len(L); n+=len(L)
        return t/n
    u=alloc(lambda p,g:np.tile(np.arange(R.CMAX,0,-1,dtype=np.float32),(len(p[2]),1)))
    for s in SETS:
        X=np.concatenate([F(P[i],s) for i in tr]); mu,sd=X.mean(0),X.std(0)+1e-8; Xv=(np.concatenate([F(P[i],s) for i in va])-mu)/sd
        m=R.train((X-mu)/sd,E,Xv,Ev,64,EP,.02,seed,quiet=True)
        out[s]=(u-alloc(lambda p,g:m.forward((F(p,s)-mu)/sd)))/u
        if s=="OR alone": out["OR alone, shuffled"]=(u-alloc(lambda p,g:m.forward(((F(p,s)-mu)/sd)[np.random.default_rng(seed+g).permutation(len(p[2]))])))/u
    out["oracle"]=(u-alloc(lambda p,g:p[3]))/u
    return seed,out
if __name__=="__main__":
    a=sys.argv[1:]
    if a==["check"]:
        s,o=one(20260808); print(s,{k:round(float(v),4) for k,v in o.items()},"| the note prints -0.2932 for nine"); sys.exit()
    with ProcessPoolExecutor(4) as ex: Rz=list(ex.map(one,range(5101,5111)))
    keys=list(Rz[0][1]); print("%-22s"%"gain over uniform"+" ".join("%8d"%s for s,_ in Rz)+"   median  wins")
    for k in keys: v=np.array([o[k] for _,o in Rz]); print("%-22s"%k+" ".join("%+8.4f"%x for x in v)+"  %+.4f  %d"%(np.median(v),(v>0).sum()))
    g=lambda k:np.array([o[k] for _,o in Rz])
    d=g("nine, OR for Forman")-g("nine"); print("C1 median change %+.4f, range %+.4f to %+.4f"%(np.median(d),d.min(),d.max()))
    print("C2 OR alone beats degree alone in %d of 10; Forman alone in %d; median OR-degree %+.4f"%((g("OR alone")>g("degree alone")).sum(),(g("OR alone")>g("Forman alone")).sum(),np.median(g("OR alone")-g("degree alone"))))
    print("C3 OR alone loses to uniform in %d of 10"%(g("OR alone")<0).sum())
