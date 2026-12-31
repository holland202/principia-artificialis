"""Give every open --sabotage step an empty-stderr test. FER-001 is left to #312/#330; SEEDS-009 to 011 get it too, harmless."""
import re,sys
root='/root/scratch/fixw/.github/workflows/'
T=dict([('cst-mech-qualification.yml',2),('doc-evidence-check.yml',1),('kxreal-001.yml',1),('mem-decay-003-historical-review.yml',1),('note081-receipt.yml',2),('note082-library.yml',13),('note083-cpt.yml',1),('note084-tiny-engine.yml',1),('note085-layernorm.yml',1),('seeds-001.yml',7),('seeds-004.yml',2),('verify-notes.yml',5)])
SKIP={('verify-notes.yml','score.py --sabotage >'),('verify-notes.yml','--sabotage sab_manifest'),('verify-notes.yml','note086'),('note082-library.yml','library_gaps'),('seeds-001.yml','/tmp/sabotage.txt')}
CHK='test ! -s "$RUNNER_TEMP/err.txt" || { cat "$RUNNER_TEMP/err.txt"; exit 1; }  # a crash also ends with exit 1'
for f,want in T.items():
    L=open(root+f).read().split('\n'); out=[]; n=0; wait=None
    for l in L:
        hit='--sabotage' in l and re.search(r'\b(python|node)\b',l) and not l.strip().startswith(('#','- name')) and not any(f==a and b in l for a,b in SKIP)
        if hit:
            n+=1; ind=re.match(r'\s*',l).group(0)
            l=re.sub(r'((?:python|node|NODE_PATH=\S+ node) [^;|]*?--sabotage(?: > /dev/null)?)(\s*(?:;|\|\||$))',lambda m:m.group(1)+' 2> "$RUNNER_TEMP/err.txt"'+m.group(2),l,count=1); assert 'err.txt' in l,(f,l)
            out.append(l)
            if re.search(r'test "\$\?" -eq 1 \|\| exit 1',l): out.append(ind+CHK)
            else: wait=ind
            continue
        if wait and re.match(r'\s*test "\$\w+" -eq 1\s*$|\s*test "\$\?" -eq 1\s*$',l):
            if '$?' in l or 'rc' in l: l=l.rstrip()+' || exit 1'
            out.append(l); out.append(wait+CHK); wait=None; continue
        out.append(l)
    print(f,n,want,'waiting' if wait else ''); open(root+f,'w').write('\n'.join(out))
