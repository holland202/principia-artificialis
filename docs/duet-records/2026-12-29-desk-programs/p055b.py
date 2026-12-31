import sys, os; sys.path.insert(0,'/root/scratch/pa/scripts'); os.environ.setdefault("OMP_NUM_THREADS","1"); os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
import numpy as np, note055_reference as R, time
from concurrent.futures import ProcessPoolExecutor
def one(a):
    seed,turn,eps=a; G=240; rng=np.random.default_rng(seed); rr={0:1,1:2,2:3} if turn else {0:3,1:2,2:1}; P=[]
    for g in range(G):
        adj,reg=R.build_graph(rng); nb=R.hop_sets(adj,R.CMAX); Z=R.features(adj,nb); rc=np.array([rr[x] for x in reg]); rng.permutation(rc)
        L,E,C=R.exact_labels(nb,rc); P.append((Z,L,E,C,rc))
    nv=max(1,int(.15*G)); o=np.random.default_rng(seed+1).permutation(G); va=sorted(o[:nv].tolist()); tr=sorted(o[nv:].tolist())
    F={"nine":lambda Z:Z,"Forman":lambda Z:Z[:,:1],"degree":lambda Z:Z[:,1:2],"neighbours' degree":lambda Z:4-Z[:,:1]-Z[:,1:2]}
    E=np.concatenate([P[i][2] for i in tr]); Ev=np.concatenate([P[i][2] for i in va]); out={}
    def alloc(fn):
        t=n=0
        for gi in va:
            Z,L,e,C,rc=P[gi]; c,_=R.allocate(fn(Z,e,gi),C,float(C[np.arange(len(L)),rc].sum())); t+=R.arm_loss(c,L)*len(L); n+=len(L)
        return t/n
    u=alloc(lambda Z,e,g:np.tile(np.arange(R.CMAX,0,-1,dtype=np.float32),(len(Z),1))); gain=lambda fn:(u-alloc(fn))/u
    for ep in eps:
        for s in F:
            if ep>40 and s not in ("nine","Forman"): continue
            X=np.concatenate([F[s](P[i][0]) for i in tr]); mu,sd=X.mean(0),X.std(0)+1e-8; Xv=(np.concatenate([F[s](P[i][0]) for i in va])-mu)/sd
            m=R.train((X-mu)/sd,E,Xv,Ev,64,ep,.02,seed,quiet=True); out[f"{s}, {ep} epochs"]=gain(lambda Z,e,g:m.forward((F[s](Z)-mu)/sd))
    def table(key):
        S={}; 
        for i in tr:
            for k,e in zip(map(tuple,np.round(key(P[i][0]),4).tolist()),P[i][2]): q=S.setdefault(k,[0,0]); q[0]=q[0]+e; q[1]+=1
        return {k:v[0]/v[1] for k,v in S.items()}
    T1=table(lambda Z:Z[:,:1]); T3=table(lambda Z:Z[:,3:6]); mean=E.mean(0); miss=[0,0]
    look1=lambda Z:np.array([T1.get((round(float(z),4),),mean) for z in np.round(Z[:,0],4)],np.float32)
    def look3(Z):
        b=look1(Z); 
        for j,k in enumerate(map(tuple,np.round(Z[:,3:6],4).tolist())):
            miss[1]+=1
            if k in T3: b[j]=T3[k]
            else: miss[0]+=1
        return b
    out["table by Forman"]=gain(lambda Z,e,g:look1(Z)); out["table by ball sizes"]=gain(lambda Z,e,g:look3(Z)); out["unseen triples"]=miss[0]/miss[1]; out["oracle"]=gain(lambda Z,e,g:e)
    return out
if __name__=="__main__":
    t=time.time(); Sd=range(5201,5211); jobs=[(s,0,(40,400)) for s in Sd]+[(s,1,(40,)) for s in Sd]
    with ProcessPoolExecutor(4) as ex: Rz=list(ex.map(one,jobs))
    for turn in (0,1):
        A=Rz[10*turn:10*turn+10]; print("needs","turned round" if turn else "as in the note")
        for k in A[0]: v=np.array([o[k] for o in A]); print("  %-32s"%k+" ".join("%+.3f"%x for x in v)+"  median %+.4f  above 0 in %d"%(np.median(v),(v>0).sum()))
        g=lambda k:np.array([o[k] for o in A])
        print("  Forman beats nine at 40:",(g("Forman, 40 epochs")>g("nine, 40 epochs")).sum()," neighbours' part beats own degree:",(g("neighbours' degree, 40 epochs")>g("degree, 40 epochs")).sum()," Forman table >= Forman network:",(g("table by Forman")>=g("Forman, 40 epochs")).sum()," ball table beats all 40-epoch networks:",sum(all(o["table by ball sizes"]>o[k] for k in o if "40 epochs" in k) for o in A))
        if not turn: print("  nine beat Forman at 400:",(g("nine, 400 epochs")>g("Forman, 400 epochs")).sum()," ball table beats nine at 400:",(g("table by ball sizes")>g("nine, 400 epochs")).sum())
    print("%.0f s"%(time.time()-t))
