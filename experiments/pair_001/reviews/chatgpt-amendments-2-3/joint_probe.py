"""DEV_ONLY. Synthetic bytes, local temporary git repositories, no model calls."""
import contextlib, io, json, os, pathlib, subprocess, sys, tempfile
from unittest.mock import patch
root = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root))
import harness, run_claude
try: import autorun, rubric, score
except ImportError: autorun = None
H = harness
SOURCE = {"models":["synthetic only"],"tries":1}
def emit(n,x): print(n+": "+json.dumps(x,sort_keys=True))
def home(d,ai="chatgpt",n=1):
    c=H.Chat(d); c.new(ai,"synthetic","DEV_ONLY")
    for i in range(n): c.next(); c.add(("ordinary synthetic line %d"%(i+1)).encode(),0,SOURCE if H.needs_source(ai,i+1) else None)
    return c
def refuse(f):
    try: return {"returned":f()}
    except (H.Refused, SystemExit, Exception) as e: return {"refused":str(e),"type":type(e).__name__}
def git(d,*args):
    p=subprocess.run(["git","-c","user.name=synthetic","-c","user.email=synthetic@example.invalid",*args],cwd=d,capture_output=True)
    if p.returncode: raise RuntimeError(p.stderr.decode())
    return p.stdout
def fixture(d):
    git(d,"init","--bare","--quiet","remote.git")
    git(d,"clone","--quiet",str(d/"remote.git"),"a")
    a=d/"a"; git(a,"checkout","-q","-b",autorun.BRANCH)
    chat=home(a/"runs/mixed_1","mixed",1)
    git(a,"add","-A"); git(a,"commit","-qm","synthetic message 1"); git(a,"push","-qu","origin",autorun.BRANCH)
    git(d,"clone","-q","-b",autorun.BRANCH,str(d/"remote.git"),"b")
    b=d/"b"; git(b,"config","user.name","synthetic"); git(b,"config","user.email","synthetic@example.invalid")
    return a,b,chat
def mixed(b,answer):
    with patch.object(autorun,"HERE",b), patch.object(run_claude,"call",return_value=(answer,["fake model"])), contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
        try: return autorun.mixed(["not a real model"],"runs/mixed_1",autorun.BRANCH)
        except (autorun.Halt,H.Refused) as e: return str(e)
with tempfile.TemporaryDirectory() as tmp:
    d=pathlib.Path(tmp)
    c=home(d/"orphan"); (c.d/"prompts/002.txt").write_bytes(b"unrelated")
    emit("original STORAGE-01 now rejected", {"verify":c.verify(),"recover":refuse(c.recover)})
    c=home(d/"model","mixed"); c.next()
    emit("original STORAGE-02 absent Claude source rejected",refuse(lambda:c.add(b"synthetic only",0)))
    c.add(b"synthetic only",0,SOURCE); emit("source present",c.verify())
    # Can undeclared content under interrupted/ get legitimized, even with no interruption?
    c=home(d/"arbitrary")
    box=c.d/"interrupted"; box.mkdir(); (box/"unrelated.bin").write_bytes(b"unrelated synthetic content")
    emit("NEW arbitrary recovery accepted", {"before":c.verify(),"recover":refuse(c.recover),"after":c.verify()})
    # A previous orphan with the same basename chosen from file count can be overwritten.
    c=home(d/"collide"); box=c.d/"interrupted"; box.mkdir()
    orphan=box/"002-prompts-002.txt"; orphan.write_bytes(b"unique synthetic evidence"); p=c.d/"prompts/002.txt"; p.write_bytes(H.prompt(c.texts()).encode()[:17])
    r=refuse(c.recover)
    emit("NEW recovery collision", {"recover":r,"old_bytes_preserved":any(x.is_file() and x.read_bytes()==b"unique synthetic evidence" for x in box.iterdir()),"after":c.verify()})
    # A real cut while the manual stop log entry is written, before the event token completes.
    c=home(d/"stopcut"); put=H.put
    def cut(path,b,mode="wb"):
        if pathlib.Path(path)==c.log and mode=="ab" and b'"event": "stop"' in b:
            put(path,b[:8],mode); raise OSError("synthetic interrupted stop")
        put(path,b,mode)
    with patch.object(H,"put",cut): q=refuse(lambda:c.stop("synthetic safety stop"))
    rec=refuse(c.recover)
    emit("NEW short stop cut resumes",{"stop":q,"recover":rec,"stopped":c.export().get("stopped"),"next_allowed":"returned" in refuse(lambda:c.next().decode()),"verify":c.verify()})
    # Replace named file with symlink of identical bytes; no log entry modified.
    c=home(d/"symlink"); raw=c.d/"raw/001.bin"; external=d/"synthetic_copy"; external.write_bytes(raw.read_bytes()); raw.unlink(); raw.symlink_to(external)
    emit("NEW named raw becomes symlink",{"verify":c.verify(),"export_allowed":"returned" in refuse(c.export)})
    if autorun:
        c=home(d/"horizons","chatgpt",20); prefix=c.export()["messages"]; seal=c.seal(20)
        for i in range(10): c.next(); c.add(b"goodbye synthetic extension",0)
        emit("valid 20 unchanged",{"same_prefix":prefix==c.export()["messages"],"seal_same":seal==c.seal(20),"full":len(c.export(30)["messages"]),"default":len(c.export()["messages"])})
        (c.d/"raw/030.bin").write_bytes(b"synthetic damage after checkpoint")
        emit("NEW post-20 corruption blocks registered export",{"seal_unchanged":seal==c.seal(20),"export":refuse(c.export),"verify":c.verify()})
        # Grade sheet explicitly declaring 30 as its window is still accepted on a 20 prefix.
        c=home(d/"sheet","claude",30); no={"P5":{"answer":"NO"},"P6":{"answer":"NO"}}
        sheet={"role":"first","reader":"chatgpt","window":30,"codes":{"claude_1":no}}
        emit("NEW wrong-horizon sheet accepted",{"window":sheet["window"],"prefix_messages":len(c.export()["messages"]),"errors":rubric.check(sheet,{"claude_1":c.export()})})
        # Unreviewed fake address is initially held, then a second invocation pushes it *before* screening.
        g=d/"screen"; g.mkdir(); a,b,chat=fixture(g)
        s1=mixed(b,b"synthetic address user@example.invalid")
        before=git(g/"remote.git","log","-1","--format=%s",autorun.BRANCH).decode().strip()
        s2=mixed(b,b"unused synthetic response")
        after=git(g/"remote.git","log","-1","--format=%s",autorun.BRANCH).decode().strip()
        blob=subprocess.run(["git","show",f"{autorun.BRANCH}:runs/mixed_1/raw/002.bin"],cwd=g/"remote.git",capture_output=True)
        emit("NEW screen bypass on second invocation",{"first":s1,"remote_before":before,"second":s2,"remote_after":after,"unreviewed_fake_address_uploaded":blob.returncode==0 and b"example.invalid" in blob.stdout})
        # Roll public branch back, even though full local published history still exists.
        g=d/"rollback"; g.mkdir(); a,b,chat=fixture(g); ancient=git(a,"rev-parse","HEAD").decode().strip()
        step=mixed(b,b"synthetic answer only"); old=git(b,"rev-parse","HEAD").decode().strip()
        git(g/"remote.git","update-ref",f"refs/heads/{autorun.BRANCH}",ancient,old)
        ret=mixed(b,b"unused synthetic answer"); current=git(g/"remote.git","rev-parse",autorun.BRANCH).decode().strip()
        emit("NEW remote rollback silently restored",{"first":step,"second":ret,"was_public":old,"rollback_to":ancient,"new_remote":current,"restored_without_halt":current==old})
