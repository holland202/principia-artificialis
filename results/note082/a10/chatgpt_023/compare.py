import json,pathlib,subprocess,sys
root=pathlib.Path('fixture');blind=json.load(open('blind_rows.json'));expected=json.load(open('reveal/results/note082/a10/expected.json'))['controls']
result={};diff=[];ediff=[]
for name,v in blind.items():
    folder=root/'base' if name=='base' else root/'controls'/name
    s=subprocess.run([sys.executable,'reveal/library/examiner.py',str(folder/'contract.json'),'--json'],capture_output=True,text=True)
    got=json.loads(s.stdout);assert s.returncode==got['exit']
    result[name]=got
    if got!=v:diff.append((name,got['exit'],v['exit'],got['digest']==v['digest'],[(a,b) for a,b in zip(got['rows'],v['rows']) if a!=b]))
    e=expected[name]
    req={str(r[0]):e['rows'].get(str(r[0]),'UNPINNED' if r[0]<2 else 'RECORD' if r[1]=='QUARANTINE' else 'RECONSTRUCTED') for r in v['rows']}
    actual={str(r[0]):r[3] for r in v['rows']}
    if e['exit']!=v['exit'] or req!=actual:ediff.append(name)
print('compared',len(result),'case rows',sum(len(x['rows']) for x in result.values()),'expected mismatches',ediff,'examiner mismatches',diff)
print('base:',result['base']['digest'],'fresh record:',[l for l in open('reveal/results/note082/a10/run_c3_fresh.txt') if 'base summary digest' in l])
open('comparison_reveal.json','w').write(json.dumps(result,sort_keys=True,separators=(',',':'))+'\n')
