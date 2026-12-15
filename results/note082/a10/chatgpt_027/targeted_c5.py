"""Rerun six new planted mutants, N12 isolation of working tree, P8 fold. No M16/sabotage."""
import pathlib,sys,json,os
P=pathlib.Path;root=P(__file__).resolve().parent
sys.path.insert(0,str(root/'reveal/scripts'))
import note082_a10 as h
h.FIX=str(root/'fixture')
X=h.load_module(h.EXAMINER,'normal')
e=json.loads((root/'reveal/results/note082/a10/expected_c5.json').read_bytes())['controls']
rows,code,sd=h.examine(X,str(root/'fixture/base/contract.json'))
print('N12',h.n12(X,sd)[1:])
for mut,case in zip(h.MUTANTS[-6:],['N40','N41','N43','N44','N46','N45']):
    name,which,old,new=mut
    assert which=='examiner'
    M=h.load_module(h.EXAMINER,'mut',old if isinstance(old,list) else [(old,new)])
    r,c,d=h.examine(M,str(root/'fixture/controls'/case/'contract.json'))
    print(name,case,'misses',h.misses(e[case],r,c),'exit',c)
L=h.L
for name in ['base','N16','N17']:
    d=root/'fixture'/('base' if name=='base' else 'controls/'+name)
    ev=L.read_ledger(str(d/'ledger.jsonl'))
    cat=L.fold(ev,L.parse_iso('2026-12-16T08:00:00Z'))
    row=next(x for x in cat['entries'] if x['id']=='5a7e9326ccfd')
    print(name,row['state'])
