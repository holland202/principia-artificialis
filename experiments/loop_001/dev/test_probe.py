"""Only fake data. Run with python3 dev/test_probe.py PATH_TO_PINNED_SOURCE.
Written by ChatGPT (OpenAI GPT-6) for Chad Holland. Human review pending.
"""
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
tool = here.parent / 'LOOP-001-Termux.sh'
src = Path(sys.argv[1]).resolve()
code = tool.read_text()
def check(v, message):
    if not v:
        raise SystemExit("FAIL " + str(message))

def run(*args, env=None):
    return subprocess.run(args, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)

subprocess.run(["bash","-n",str(tool)], check=True)
check(run("bash",str(tool),"check").returncode==0, "inventory")
check(run("bash",str(tool),"study").returncode!=0, "unexpected command accepted")
print("DEV ONLY | Bash syntax, read-only inventory and invalid action passed")
with tempfile.TemporaryDirectory() as tmp:
    probe = Path(tmp) / "probe.cpp"
    exe = Path(tmp) / "loop_probe"
    probe.write_text(code.split("<<'CPP_EOF'\n")[1].split("\nCPP_EOF")[0] + "\n")
    inc = [src/"include",src/"ggml"/"include"] if (src/"include"/"llama.h").exists() else [src]
    flags = ["-I"+str(p) for p in inc]
    subprocess.run([os.environ.get('CXX','g++'),'-std=c++17','-Wall','-Wextra','-Werror',
                    *flags, str(probe),str(here/'dummy_backend.cpp'),'-o',str(exe)],check=True)
    print("Extracted C++ compiled against supplied headers with a dummy backend")
    def fake(which,k=2):
        return run(str(exe),"SYNTHETIC",str(k),env=dict(os.environ,LOOP_FIXTURE=which))
    for k in (1,2,3,4):
        for mode in ("ok","lowmass","tie"):
            out = fake(mode,k)
            check(out.returncode==0, out.stdout)
            rows=[s.split() for s in out.stdout.splitlines() if s.startswith('trial=')]
            check(len(rows)==3, "number of trials")
            options = [-2,k if mode=='tie' else 0,k,-1]
            denom=sum(map(math.exp,options))
            mass=denom/(denom+math.e+1+math.exp(20 if mode=="lowmass" else 0))
            for row in rows:
                check(list(map(float,row[2:6]))==options,"option logits")
                got=list(map(float,row[7:11]))
                check(all(math.isclose(v,math.exp(a)/denom,rel_tol=1e-8) for v,a in zip(got,options)),"softmax")
                check(math.isclose(float(row[11].split("=")[1]),mass,rel_tol=1e-8),"mass")
                check(row[12]==("max=B" if mode=="tie" else "max=C"),"argmax")
                check(row[13]==f"tie={int(mode=='tie')}", "tie")
    print("12 synthetic cases passed (4 depths x ordinary, low mass, exact tie), 3 repeats each")
    cases={"arch":"architecture", "empty":"recurrent block", "multiple":"extra token",
           "tail":"extra token", "duplicate":"duplicate", "context":"context mismatch",
           "decode":"decode failed","null":"no logits","nonfinite":"nonfinite","noise":"vectors differ"}
    for mode,msg in cases.items():
        p=fake(mode)
        check(p.returncode!=0 and msg in p.stdout,mode+" "+p.stdout)
    check(fake('ok',0).returncode==2 and fake('ok',5).returncode==2,"depth bounds")
    print(f"{len(cases)} injected C++ faults and 2 invalid depths rejected")
    # Test the actual log parsing and four-setting loop only. No phone, downloads or real model.
    body="for k in 2 1 3 4; do"+code.split("for k in 2 1 3 4; do")[1]
    harness=Path(tmp)/"log_test.sh"
    harness.write_text('set -euo pipefail\nstop() { echo "STOP $*"; exit 1; }\nmodel=SYNTHETIC\nout="$1"\n'+
                       body.replace('"$root/build/loop_probe"', '"$2"'))
    for mode,why in {"ok":"four loop settings completed","bad_depth":"layer count",
                     "missing_loop":"loop override","missing_kv":"cache override",
                     "flat":"identical logits"}.items():
        out=Path(tmp)/mode
        out.mkdir()
        p=run("bash",str(harness),str(out),str(exe),env=dict(os.environ,LOOP_FIXTURE=mode))
        check((p.returncode==0)==(mode=="ok") and why in p.stdout,(mode,p.stdout))
    print("Shell log checks passed for the normal fixture and rejected 4 injected faults")
    print("No real tokenizer, CPU kernels, Android build, model weights or benchmark items tested.")
