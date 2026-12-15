import json,hashlib,pathlib,subprocess,sys,os
P=pathlib.Path; root=P(__file__).resolve().parent
def canon(o):return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=True)
blind=json.loads((root/'blind_c5.json').read_bytes())
exp=json.loads((root/'reveal/results/note082/a10/expected_c5.json').read_bytes())['controls']
actual={}; mismatches=[]; expected=[]; traceback=[]; wrong_exit=[]
for name, b in blind.items():
    path=root/'fixture'/('base' if name=='base' else 'controls/'+name)/'contract.json'
    p=subprocess.run([sys.executable,'-I',str(root/'reveal/library/examiner.py'),str(path),'--json'],capture_output=True,text=True)
    if p.stderr:traceback.append((name,p.stderr))
    j=json.loads(p.stdout);actual[name]=j
    if p.returncode!=j['exit']:wrong_exit.append(name)
    if j!=b:mismatches.append(name)
    e=exp.get(name, {'exit':0,'rows':{}})
    x={str(r[0]):r[3] for r in j['rows'] if str(r[0]) in e['rows']}
    other_bad=[r for r in j['rows'] if str(r[0]) not in e['rows'] and r[3] != ('UNPINNED' if r[0]<2 else 'RECORD' if r[1]=='QUARANTINE' else 'RECONSTRUCTED')]
    if e['exit']!=j['exit'] or x!=e['rows'] or other_bad or ('same_digest_as' in e and j['digest']!=blind[e['same_digest_as']]['digest']):expected.append(name)
out=canon(actual)+'\n';(root/'compare_c5.json').write_text(out)
print('cases',len(actual),'rows',sum(len(j['rows']) for j in actual.values()),'mismatches',mismatches,'expected mismatches',expected,'tracebacks',traceback,'process exit mismatches',wrong_exit,'sha256',hashlib.sha256(out.encode()).hexdigest())
