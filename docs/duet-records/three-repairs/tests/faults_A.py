"""Small faults in the three notes that `make synthetic` runs, before and after repair A. Usage: faults_A.py NUMBER PATCHED_REPO
PATCHED_REPO needs old_run.py in its root: the unpatched scripts/run_all_notes.py. test_all.sh puts it there."""
import ast, copy, random, subprocess, sys, os, shutil, tempfile, trace
R=os.path.abspath(sys.argv[2]); F=["note041","note042","note043"]; SW={ast.Lt:ast.LtE,ast.LtE:ast.Lt,ast.Gt:ast.GtE,ast.GtE:ast.Gt,ast.Eq:ast.NotEq,ast.NotEq:ast.Eq,ast.Add:ast.Sub,ast.Sub:ast.Add,ast.Mult:ast.Div,ast.Div:ast.Mult}
def hit(f):
    c="import sys,trace,io,contextlib; sys.path.insert(0,'scripts'); t=trace.Trace(count=1,trace=0)\nwith contextlib.redirect_stdout(io.StringIO()): t.runfunc(__import__('runpy').run_path,'scripts/%s_reference.py',run_name='__main__')\nprint(sorted({l for (p,l) in t.results().counts if p.endswith('%s_reference.py')}))"%(f,f)
    return set(eval(subprocess.run([sys.executable,"-c",c],cwd=R,capture_output=True,text=True).stdout))
sites=[]
for f in F:
    src=open(f"{R}/scripts/{f}_reference.py").read(); lines=hit(f); T=ast.parse(src)
    for i,n in enumerate(ast.walk(T)):
        if getattr(n,"lineno",0) not in lines: continue
        if isinstance(n,ast.Compare) and type(n.ops[0]) in SW: sites.append((f,i,"compare"))
        elif isinstance(n,ast.BinOp) and type(n.op) in SW: sites.append((f,i,"arithmetic"))
        elif isinstance(n,ast.Constant) and isinstance(n.value,bool): sites.append((f,i,"True/False"))
        elif isinstance(n,ast.Constant) and type(n.value) in(int,float): sites.append((f,i,"number"))
def broken(f,i):
    T=ast.parse(open(f"{R}/scripts/{f}_reference.py").read()); n=list(ast.walk(T))[i]; a=ast.unparse(n)
    if isinstance(n,ast.Compare): n.ops[0]=SW[type(n.ops[0])]()
    elif isinstance(n,ast.BinOp): n.op=SW[type(n.op)]()
    elif isinstance(n.value,bool): n.value=not n.value
    else: n.value=n.value+1
    return ast.unparse(T),n.lineno,a[:44],ast.unparse(n)[:44]
def light(txt,f,runner):
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(R+"/scripts",d+"/scripts"); shutil.copytree(R+"/results",d+"/results"); shutil.copy(runner,d+"/scripts/run_all_notes.py")
        if txt: open(f"{d}/scripts/{f}_reference.py","w").write(txt)
        try: return subprocess.run([sys.executable,"scripts/run_all_notes.py"],cwd=d,capture_output=True,timeout=120).returncode
        except subprocess.TimeoutExpired: return "slow"
old,new=R+"/old_run.py",R+"/scripts/run_all_notes.py"
print("no fault: before",light(None,None,old),"after",light(None,None,new)," places to break:",len(sites)); random.seed(20261229); b=a=0
for s in sorted(random.sample(sites,int(sys.argv[1]) if len(sys.argv)>1 else 12)):
    t,l,x,y=broken(s[0],s[1]); o,n=light(t,s[0],old),light(t,s[0],new); b+=o!=0; a+=n!=0; print("%s line %3d %-10s %-44s -> %-44s before %s after %s"%(s[0],l,s[2],x,y,"red" if o else "green","red" if n else "green"))
print("noticed: before %d, after %d"%(b,a))
