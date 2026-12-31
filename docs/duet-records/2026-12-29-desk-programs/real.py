import glob,os,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
root='/root/scratch/fixw'; jobs=[]
for f in sorted(glob.glob(root+'/.github/workflows/*.yml')):
    L=open(f).read().split('\n'); i=0; sh='shell: bash' in open(f).read()
    while i<len(L):
        m=re.match(r'^(\s*)(- )?run:\s*\|\s*$',L[i])
        if not m: i+=1; continue
        ind=len(m.group(1))+(2 if m.group(2) else 0); st=i+1; j=i+1; body=[]
        while j<len(L) and (not L[j].strip() or len(L[j])-len(L[j].lstrip())>ind): body.append(L[j]); j+=1
        i=j
        if not any('err.txt' in b for b in body) or any('page_check' in b for b in body): continue
        k=next(n for n,b in enumerate(body) if '--sabotage' in b)
        while k>0 and re.search(r'^\s*(set \+e|rc=0|code=0)',body[k-1]): k-=1
        jobs.append((os.path.basename(f),st,'\n'.join(body[k:]),sh))
def go(j):
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(d+'/b'); os.symlink(sys.executable,d+'/b/python'); open(d+'/s.sh','w').write(j[2])
        try: r=subprocess.run(['bash','-e']+(['-o','pipefail'] if j[3] else [])+[d+'/s.sh'],cwd=root,capture_output=True,text=True,timeout=280,env={**os.environ,'PATH':d+'/b:'+os.environ['PATH'],'RUNNER_TEMP':d,'PYTHONPATH':'/root/scratch/stub','OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}); c=r.returncode; t=(r.stdout+r.stderr).strip().split('\n')[-1][:80]
        except subprocess.TimeoutExpired: c,t='timeout',''
    return j[0],j[1],c,t
with ThreadPoolExecutor(4) as ex: R=list(ex.map(go,jobs))
print(len(R),'patched steps run with the real programs; pass:',sum(r[2]==0 for r in R)); [print(r) for r in R if r[2]!=0]
