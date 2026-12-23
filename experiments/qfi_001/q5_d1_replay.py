"""Q5_D1_REPLAY_PLAN.md. No model or test split."""
import hashlib
import io
import subprocess
import sys
import types
import numpy as np

NPZ = "0940fd2:results/qfi_001/q5/interchange_subset.npz"
SOLVER = "bc26124fdbe908b17c502dd9d1bf07d1fed0287c:experiments/qfi_001/d1_sld.py"
EXPECTED = "082a0338a0aaeeae694655cee9d8aa880c108bc122d8ebc12d0545f0523d5661"
KEYS = ("F_Q", "F_C", "F_R")
SHAPE = (2, 3, 7)

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def blob(ref):
    return subprocess.check_output(["git", "show", ref])

def close(a, b):
    return np.isfinite(a) and np.isfinite(b) and abs(a-b) <= 1e-9+1e-7*max(abs(a),abs(b))

def flags(rho, A):
    p = np.linalg.eigvalsh(rho)
    kernel = p <= 5e-13
    pos = p[~kernel]
    groups = np.split(np.arange(len(p)), np.flatnonzero(np.diff(p)>1e-12)+1)
    tied_other = any(len(g)>1 and not np.all(kernel[g]) for g in groups)
    gap_pos = np.min(np.diff(pos)) if len(pos)>1 else np.inf
    gap_ks = pos[0]-p[kernel].max() if kernel.any() and len(pos) else np.inf
    support = bool(not tied_other and gap_pos>1e-6 and gap_ks>1e-6)
    q4 = bool(support and kernel.sum()==A.shape[1]-np.unique(A,axis=0).shape[0]
              and not np.any((p>5e-13)&(p<=1e-6)))
    return support, q4

def main():
    print("Python", sys.version.split()[0], "NumPy", np.__version__, flush=True)
    raw=blob(NPZ)
    sha=hashlib.sha256(raw).hexdigest()
    print("artifact", len(raw), sha)
    require(len(raw)==481809 and sha==EXPECTED, "artifact identity mismatch")
    source=blob(SOLVER)
    print("solver", SOLVER, hashlib.sha256(source).hexdigest())
    solver=types.ModuleType("pinned_d1")
    exec(compile(source,SOLVER,"exec"),solver.__dict__)
    with np.load(io.BytesIO(raw),allow_pickle=False) as f:
        A,dA,dA2=(f[k] for k in ("A","dA","dA_h2"))
        require(A.ndim==5 and A.shape[:3]==SHAPE and A.shape[-1]==128 and A.shape[-2]>0
                and A.shape==dA.shape==dA2.shape,"bad shapes")
        require(all(np.isfinite(x).all() for x in (A,dA,dA2)),"nonfinite input")
        require(np.array_equal(f["theta"],[0.,0.5,1.]),"bad theta")
        require(f["h"].item()==1e-4 and f["h2"].item()==1e-5,"bad steps")
        refs={k:f["ref_"+k] for k in KEYS+("split_resolved_support","split_resolved_q4")}
        require(all(x.shape==SHAPE and np.isfinite(x).all() for x in refs.values()),"bad refs")
        require(all(np.isin(refs[k],[0,1]).all() for k in ("split_resolved_support","split_resolved_q4")),"bad flags")
        print("shape",A.shape,"models",f["models"],"pair",f["pair"])
    maxerr=np.zeros(3)
    residuals=np.zeros(2)
    good=0
    fullflags=0
    scalar_control=flag_control=0
    for idx in np.ndindex(SHAPE):
        a,da=A[idx],dA[idx]
        m=a.T@a
        dm=da.T@a+a.T@da
        t=np.trace(m)
        require(np.isfinite(t) and t>0,"bad trace")
        rho=m/t
        d=dm/t-rho*np.trace(dm)/t
        rho=(rho+rho.T)/2
        d=(d+d.T)/2
        q,_=np.linalg.qr(np.column_stack((a.T,da.T)),mode="reduced")
        rr,dd=q.T@rho@q,q.T@d@q
        res=np.array([np.linalg.norm(rho-q@rr@q.T),np.linalg.norm(d-q@dd@q.T)])
        residuals=np.maximum(residuals,res)
        result=solver.qfi_split_ex(rr,dd)
        fullflags+=bool(result["split_resolved"])
        s,q4=flags(rho,a)
        ref=[float(refs[k][idx]) for k in KEYS]
        val=[result[k] for k in KEYS]
        maxerr=np.maximum(maxerr,np.abs(np.subtract(val,ref)))
        scalar_control+=not close(2*val[0],ref[0])
        flag_control+=bool(refs["split_resolved_support"][idx])
        ok=all(close(x,y) for x,y in zip(val,ref)) and bool(np.all(res<=1e-10)) and s==bool(refs["split_resolved_support"][idx]) and q4==bool(refs["split_resolved_q4"][idx])
        good+=ok
        if not ok:
            print("DISAGREEMENT",idx,"computed",val,s,q4,"saved",ref,refs["split_resolved_support"][idx],refs["split_resolved_q4"][idx],"res",res)
    print("POINTS",good,"/ 42")
    print("MAX_ABS_ERR",maxerr.tolist(),"MAX_PROJECTION_RESIDUAL",residuals.tolist())
    print("REDUCED_D1_FULL_SPECTRUM_TRUE",fullflags)
    print("CONTROLS detections",scalar_control,flag_control)
    require(good==42 and scalar_control>0 and flag_control>0,"D1 failed")
    print("D1 Q5 AGREEMENT PASS (dev only)")

if __name__=="__main__":
    main()
