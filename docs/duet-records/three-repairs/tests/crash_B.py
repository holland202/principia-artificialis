"""Every CI step on main that runs a program with a switch that must make it fail: does the step still pass when that program simply crashes?
The stand-in for python ends with a traceback and exit 1 whenever the call holds --sabotage, --demo-fail...; every other call says nothing and exits 0."""
import glob, os, re, subprocess, sys, tempfile
root=sys.argv[1]
MODE=[a for a in sys.argv[2:] if a in ('good','zero')] or ['crash']
STAND='''#!/bin/bash
for a in "$@"; do if [ "$a" = "--sabotage" ]; then echo "CRASHED $*" >> "$LOGF"; echo "Traceback (most recent call last):" >&2; echo "ModuleNotFoundError: No module named 'numpy'" >&2; exit 1; fi; done
exit 0
'''
res=[]
for f in sorted(glob.glob(root+'/.github/workflows/*.yml')):
    L=open(f).read().split('\n'); i=0; shell='shell: bash' in open(f).read()
    while i<len(L):
        m=re.match(r'^(\s*)(- )?run:\s*(.*)$',L[i])
        if not m: i+=1; continue
        ind=len(m.group(1))+(2 if m.group(2) else 0); st=i+1
        if m.group(3).strip()[:1] in '|>' and m.group(3).strip():
            j=i+1; body=[]
            while j<len(L) and (not L[j].strip() or len(L[j])-len(L[j].lstrip())>ind): body.append(L[j]); j+=1
            i=j
        else: body=[m.group(3)]; i+=1
        if not any('--sabotage' in b for b in body): continue
        # start at the first sabotage call: what stands before it needs real programs
        k=next(n for n,b in enumerate(body) if '--sabotage' in b)
        while k>0 and (body[k-1].rstrip().endswith('\\') or re.search(r'^\s*(set \+e|rc=0|code=0|for |then|do\b|if )',body[k-1])): k-=1
        text='\n'.join(body[k:])
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(['cp','-r',root+'/results',d+'/results']); os.makedirs(d+'/bin'); os.makedirs(d+'/t')
            for n in ('python','python3','node'): open(d+'/bin/'+n,'w').write(STAND if MODE==['crash'] else STAND.replace('echo "Traceback (most recent call last):" >&2; echo "ModuleNotFoundError: No module named \'numpy\'" >&2; exit 1','exit '+('1' if MODE==['good'] else '0'))); os.chmod(d+'/bin/'+n,0o755)
            open(d+'/s.sh','w').write(text)
            r=subprocess.run(['bash','-e']+(['-o','pipefail'] if shell else [])+['s.sh'],cwd=d,capture_output=True,text=True,env={**os.environ,'PATH':d+'/bin:'+os.environ['PATH'],'RUNNER_TEMP':d+'/t','LOGF':d+'/log'})
            n=len(open(d+'/log').read().split('\n'))-1 if os.path.exists(d+'/log') else 0
        res.append((os.path.basename(f),st,n,r.returncode)); 
        if '-v' in sys.argv: print(('ACCEPTS A CRASH ' if r.returncode==0 and n else 'refuses         ' if n else 'NOT REACHED     '),os.path.basename(f),st,'crashes',n,'exit',r.returncode, (r.stdout+r.stderr).strip().split('\n')[-1][:90])
a=[x for x in res if x[3]==0 and x[2]]; 
print(len(res),'steps with --sabotage;',len(a),'accept, with',sum(x[2] for x in a),'calls;',sum(1 for x in res if x[3] and x[2]),'refuse;',sum(1 for x in res if not x[2]),'not reached')
