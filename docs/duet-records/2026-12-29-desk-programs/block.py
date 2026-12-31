"""Run the sabotage step of fer-001.yml, taken from the workflow file itself, with a stand-in python. Exit code of the step under bash -e."""
import itertools, os, re, subprocess, sys, tempfile, shutil
def block(root):
    L=open(root+'/.github/workflows/fer-001.yml').read().split('\n')
    i=next(k for k,l in enumerate(L) if 'must break' in l)+2
    return '\n'.join(l[10:] for l in L[i:] if l.strip())
BODY='''#!/usr/bin/env python3
import os,sys
out=open(os.environ['STORED']).read()
k=os.environ['K_OUT']
if k=='changed': out=out.replace('0','1',1)
if k=='empty': out=''
if k=='cut': out=out[:-30]
sys.stdout.write(out); sys.stdout.flush()
if os.environ['K_ERR']=='1': sys.stderr.write('Traceback\\n'); sys.stderr.flush()
c=int(os.environ['K_CODE'])
if c<0: os.kill(os.getpid(),-c)
os._exit(c)
'''
rows={}
for name in ('pr312','pr330'):
    root='/root/scratch/'+name; b=block(root)
    if name=='pr330': print(b,'\n')
    for code,err,out in itertools.product((1,0,2,3,137,-9,-11),('0','1'),('same','changed','empty','cut')):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(d+'/results/fer_001'); shutil.copy(root+'/results/fer_001/sabotage.txt',d+'/results/fer_001/'); os.makedirs(d+'/bin')
            open(d+'/bin/python','w').write(BODY); os.chmod(d+'/bin/python',0o755); open(d+'/s.sh','w').write(b)
            r=subprocess.run(['bash','-e','s.sh'],cwd=d,capture_output=True,env={**os.environ,'PATH':d+'/bin:'+os.environ['PATH'],'STORED':root+'/results/fer_001/sabotage.txt','K_CODE':str(code),'K_ERR':err,'K_OUT':out})
            rows.setdefault((code,err,out),{})[name]=r.returncode
bad={n:[k for k,v in rows.items() if (v[n]==0)!=(k==(1,'0','same'))] for n in ('pr312','pr330')}
print(len(rows),'cases; only (1, no stderr, same output) may pass')
for n in bad: print(n,'wrongly judged:',len(bad[n]),bad[n])
