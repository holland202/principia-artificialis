"""Post-reveal synthetic probes, never live observations or policy activation."""
import copy, hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile
P=pathlib.Path
ROOT=P(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
def rows(p):return [json.loads(x) for x in p.read_bytes().splitlines()]
def write(p,r):p.write_bytes(b''.join(canon(x)+b'\n' for x in r))
def store(d,x):
    b=canon(x); h=sha(b); (d/(h+'.json')).write_bytes(b);return h
def check(d,r=None):
    if r is not None:write(d/'ledger.jsonl',r)
    env=dict(os.environ,P16_MARKER=str(d/'marker'))
    p=subprocess.run([sys.executable,'-I',str(ROOT/'reveal/library/examiner.py'),str(d/'contract.json'),'--json'],capture_output=True,text=True,env=env)
    try:
        j=json.loads(p.stdout);return [p.returncode,j['digest'],[x for x in j['rows'] if x[3] not in ('RECONSTRUCTED','RECORD','UNPINNED')],j['rows'][-3:],(d/'marker').exists()]
    except ValueError:return [p.returncode,p.stderr.splitlines()[-1],(d/'marker').exists()]
def repin(d,r,fn):
    p=d/'policy_log.jsonl'; log=rows(p); old=log[1]['id']
    v=json.loads((d/'policy'/(old+'.json')).read_bytes());fn(v)
    log[1]['id']=store(d/'policy',v);write(p,log)
    for x in r:
        if x.get('policy')==old:
            x['policy']=log[1]['id'];x['plog']=[2,sha(p.read_bytes())]
with tempfile.TemporaryDirectory() as td:
    t=P(td)
    def base(tag,fixture='base'):
        d=t/tag;shutil.copytree(ROOT/'fixture'/fixture,d)
        return d,rows(d/'ledger.jsonl')
    out={}
    d,r=base('self');q=r[3];e=q['id'];line=q['entry']['check']['expect_line']
    pin={k:r[-1][k] for k in ('policy','plog')}
    obs={'key':'reproduce:'+json.dumps(q['entry']['check']['cmd']),'rc':0,'lines':[line]}
    clean=store(d/'observations',obs)
    s=dict(pin,event='SUPERSEDE',id=e,by=e,at='2026-12-16T03:00:00Z',obs=clean,old_line=line,new_line=line)
    out['self_supersede']=check(d,r+[s])
    d,r=base('ambiguous')
    cand=copy.deepcopy(q);cand['entry']['claim']+=' (alternative wording)'
    c=cand['entry'];cand['id']=sha(json.dumps([c['kind'],c['source']['ref'],c['claim']]).encode())[:12]
    cand['at']='2026-12-16T03:00:00Z'
    clean=store(d/'observations',obs)
    bad=store(d/'observations',dict(obs,lines=[line,line]))
    a=dict(pin,event='ADMIT',id=cand['id'],at='2026-12-16T04:00:00Z',obs=clean)
    s=dict(s,by=cand['id'],at='2026-12-16T05:00:00Z',obs=bad)
    out['ambiguous_successor_obs']=check(d,r+[cand,a,s])
    d,r=base('ref');r[11]['approval_ref']='https://'
    out['resolve_empty_host']=check(d,r)
    d,r=base('schema');repin(d,r,lambda v:[v.pop(k) for k in ('schema','rule')])
    out['missing_schema_rule']=check(d,r)
    d,r=base('nested');repin(d,r,lambda v:v['mutable'].update({'scripts/k.py P2':[None]}))
    out['malformed_nested_policy']=check(d,r)
    d,r=base('timestamp');r[15]['at']+='\n'
    out['timestamp_trailing_lf']=check(d,r)
    d,r=base('q');r[2]['entry']['check']={}
    out['malformed_check']=check(d,r)
    d,r=base('marker','controls/N39')
    out['N39_marker']=check(d)
    # Actual writer, replay-only, fresh candidate after rejection.
    sys.path.insert(0,str(ROOT/'reveal/library'))
    import librarian as L
    r=rows(ROOT/'fixture/controls/N38/ledger.jsonl')[:20]
    at='2026-12-16T06:30:00Z'
    replay=L.Observer(replay={obs['key']:{'rc':0,'lines':[line]}})
    fresh=L.admit_pending(r,replay,at,mutable={})
    recheck=L.recheck_admitted(r,replay,at,mutable={})
    rejected=next(x for x in L.fold(r,L.parse_iso(at))['entries'] if x['id']==e)
    out['writer_P8']={'rejected_id':e,'admitted_at_present':'admitted_at' in rejected,'decision':rejected['decision'],'new_events':fresh,'recheck_ids':[x['id'] for x in recheck]}
    out['strict_duplicate_class']=L.strict_class(q['entry']['kind'],q['entry']['check']['cmd'],line,dict(obs,lines=[line,line]),{})
    print(json.dumps(out,sort_keys=True,indent=2))
