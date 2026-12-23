"""Synthetic post-reveal controls. Replay local fixtures, only normal mode."""
import copy, hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile
P=pathlib.Path; ROOT=P(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(o):return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
def rows(p):return [json.loads(x) for x in p.read_bytes().splitlines()]
def write(p,r):p.write_bytes(b''.join(canon(x)+b'\n' for x in r))
def store(d,x):
    b=canon(x);h=sha(b);(d/(h+'.json')).write_bytes(b);return h
def run(d,r):
    write(d/'ledger.jsonl',r)
    proc=subprocess.run([sys.executable,'-I',str(ROOT/'reveal/library/examiner.py'),str(d/'contract.json'),'--json'],capture_output=True,text=True)
    try:
        j=json.loads(proc.stdout)
        return {'exit':proc.returncode,'digest':j['digest'],'bad':[x for x in j['rows'] if x[3] not in ('UNPINNED','RECONSTRUCTED','RECORD')],'last':j['rows'][-1],'stderr':proc.stderr}
    except ValueError:return {'exit':proc.returncode,'json':False,'stderr_tail':proc.stderr.splitlines()[-1:]}
def rebind_b(d,r,fn):
    p=d/'policy_log.jsonl'; log=rows(p);old=log[1]['id']
    v=json.loads((d/'policy'/(old+'.json')).read_bytes());fn(v)
    log[1]['id']=store(d/'policy',v);write(p,log)
    for x in r:
        if x.get('policy')==old:x['policy']=log[1]['id'];x['plog']=[2,sha(p.read_bytes())]
with tempfile.TemporaryDirectory() as td:
    t=P(td)
    def base(name):
        d=t/name;shutil.copytree(ROOT/'fixture/base',d);return d,rows(d/'ledger.jsonl')
    out={}
    d,r=base('type_list');r[2]['entry']['check']['type']=[]
    out['unhashable_check_type']=run(d,r)
    d,r=base('legacy');r[0].pop('id')
    out['tampered_legacy_missing_id']=run(d,r)
    d,r=base('host');r[11]['approval_ref']='https://:443'
    out['empty_host_with_port']=run(d,r)
    d,r=base('host_control');r[11]['approval_ref']='https://example.invalid:443'
    out['host_control']=run(d,r)
    d,r=base('min');rebind_b(d,r,lambda v:v['mutable']['scripts/k.py P2'][0].pop('min'))
    out['missing_required_min']=run(d,r)
    d,r=base('min_control');rebind_b(d,r,lambda v:v['mutable']['scripts/k.py P2'][0].update(min=None))
    out['explicit_null_min_control']=run(d,r)
    d,r=base('exists');q=copy.deepcopy(r[3])
    e=q['entry'];e.update(claim='candidate for existence gate',title='candidate for existence gate',check={'type':'exists'})
    q.update(at='2026-12-16T03:00:00Z',id=sha(json.dumps([e['kind'],e['source']['ref'],e['claim']]).encode())[:12])
    out['exists_missing_url']=run(d,r+[q])
    d,r=base('exists_control');q['entry']['check']['url']='https://example.invalid'
    out['exists_url_control']=run(d,r+[q])
    d,r=base('backdated_missing');p=d/'policy_log.jsonl';log=rows(p)
    log.append({'event':'POLICY','id':'0'*64,'effective_from':'2026-12-16T03:00:00Z','at':'2026-12-16T05:00:00Z'})
    write(p,log)
    e=r[3]['entry'];line=e['check']['expect_line']
    obs=store(d/'observations',{'key':'reproduce:'+json.dumps(e['check']['cmd']),'rc':0,'lines':[line]})
    a={'event':'CHECK','id':r[3]['id'],'at':'2026-12-16T06:00:00Z','outcome':'PASS','obs':obs,'policy':r[-1]['policy'],'plog':[3,sha(p.read_bytes())]}
    out['provably_backdated_missing_activation']=run(d,r+[a])
    d,r=base('backdated_control');p=d/'policy_log.jsonl';log[-1]['id']=log[1]['id'];write(p,log);a['plog']=[3,sha(p.read_bytes())]
    a['obs']=store(d/'observations',{'key':'reproduce:'+json.dumps(e['check']['cmd']),'rc':0,'lines':[line]})
    out['provably_backdated_present_activation']=run(d,r+[a])
    print(json.dumps(out,sort_keys=True,indent=2))
