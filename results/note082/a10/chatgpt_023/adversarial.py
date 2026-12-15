import pathlib, tempfile, sys, shutil, subprocess, json, hashlib, importlib.util
P=pathlib.Path; base=P('fixture/base'); ex=P('reveal/library/examiner.py').resolve(); H=lambda b:hashlib.sha256(b).hexdigest()
C=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
def events(p):return [json.loads(x) for x in (p/'ledger.jsonl').read_bytes().splitlines()]
def write(p,e): (p/'ledger.jsonl').write_bytes(b''.join(C(x)+b'\n' for x in e))
def run(label,mut):
    with tempfile.TemporaryDirectory() as tmp:
        d=P(tmp)/'case';shutil.copytree(base,d);row=mut(d)
        b=subprocess.run([sys.executable,str(ex),str(d/'contract.json'),'--json'],capture_output=True,text=True)
        try:
            a=json.loads(b.stdout); print(label,'exit',b.returncode,'verdict',a['rows'][row] if isinstance(row,int) else [x for x in a['rows'] if x[-1]!='RECONSTRUCTED' and x[-1]!='RECORD' and x[-1]!='UNPINNED'])
        except Exception:print(label,'exit',b.returncode,'stderr last',b.stderr.strip().splitlines()[-1])
def no_lf_log(p):
    f=p/'policy_log.jsonl';b=f.read_bytes();assert b.endswith(b'\n');f.write_bytes(b[:-1]);print('log SHA changed',H(b)!=H(b[:-1]));return 15
def no_lf_legacy(p):
    f=p/'ledger.jsonl';b=b''.join(f.read_bytes().splitlines(keepends=True)[:2]);f.write_bytes(b[:-1]);print('legacy SHA changed',H(b)!=H(b[:-1]));return 1
def booln(p):
    e=events(p);e[7]['plog'][0]=True;write(p,e);return 7
def other_bad_time(p):
    e=events(p);e[15]['at']='not-a-date';write(p,e);return 15
def wrong_outcome_type(p):
    e=events(p);e[8]['outcome']=42;write(p,e);return 8
def successor_taint(p):
    e=events(p); e[11]['by']='unlisted'
    # create a second admitted predecessor for the same source/line; its distinct claim yields distinct entry id.
    q=json.loads(json.dumps(e[3])); q['entry']['claim']+=' alternate phrasing';q['id']=H(json.dumps([q['entry']['kind'],q['entry']['source']['ref'],q['entry']['claim']]).encode())[:12]; q['at']='2026-12-16T03:00:00Z'
    ck=q['entry']['check'];o={'key':'reproduce:'+json.dumps(ck['cmd']),'rc':0,'lines':[ck['expect_line']]};oid=H(C(o));(p/'observations'/f'{oid}.json').write_bytes(C(o))
    e.append(q);a={**e[7],'id':q['id'],'at':'2026-12-16T04:00:00Z','obs':oid,'policy':e[15]['policy'],'plog':e[15]['plog']};e.append(a)
    s={**a,'event':'SUPERSEDE','at':'2026-12-16T05:00:00Z','by':e[11]['id'],'old_line':ck['expect_line'],'new_line':ck['expect_line']};e.append(s);write(p,e);return len(e)-1
def invalid_resolve_integrity(p):
    e=events(p);del e[11]['policy']
    ck=e[3]['entry']['check'];o={'key':'reproduce:'+json.dumps(ck['cmd']),'rc':0,'lines':[ck['expect_line']]};oid=H(C(o));(p/'observations'/f'{oid}.json').write_bytes(C(o))
    e.append({**e[15],'id':e[11]['id'],'at':'2026-12-16T03:00:00Z','obs':oid,'outcome':'PASS'});write(p,e);return len(e)-1
def rejected_successor(p):
    # e2 admitted by valid RESOLVE; second legal CHECK REVIEW then RESOLVE REJECT.
    # Then use a separate pending entry for same lineage and attempt supersession by rejected e2.
    e=events(p);q=json.loads(json.dumps(e[3]));q['entry']['claim']+=' alternate phrasing';q['id']=H(json.dumps([q['entry']['kind'],q['entry']['source']['ref'],q['entry']['claim']]).encode())[:12]
    ck=q['entry']['check'];o={'key':'reproduce:'+json.dumps(ck['cmd']),'rc':0,'lines':[ck['expect_line']]};oid=H(C(o));(p/'observations'/f'{oid}.json').write_bytes(C(o))
    e.append({**e[15],'id':e[11]['id'],'at':'2026-12-16T03:00:00Z','obs':e[10]['obs'],'outcome':'REVIEW'})
    e.append({**e[11],'decision':'REJECT','review':17,'at':'2026-12-16T04:00:00Z','policy':e[15]['policy'],'plog':e[15]['plog']})
    q['at']='2026-12-16T05:00:00Z';e.append(q)
    a={**e[7],'id':q['id'],'at':'2026-12-16T06:00:00Z','obs':oid,'policy':e[15]['policy'],'plog':e[15]['plog']};e.append(a)
    e.append({**a,'event':'SUPERSEDE','at':'2026-12-16T07:00:00Z','by':e[11]['id'],'old_line':ck['expect_line'],'new_line':ck['expect_line']});write(p,e);return len(e)-1
for f in (no_lf_log,no_lf_legacy,booln,other_bad_time,wrong_outcome_type,successor_taint,invalid_resolve_integrity,rejected_successor):run(f.__name__,f)
# Actual librarian fold view of base and KEEP_REVIEW control.
spec=importlib.util.spec_from_file_location('lib',P('reveal/library/librarian.py'));m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
for n in ('base','N16','N17'):
 p=base if n=='base' else P('fixture/controls')/n
 e=events(p);cat=m.fold(e,m.parse_iso('2026-12-16T05:00:00Z'));eid=e[14]['id'];v=next(x for x in cat['entries'] if x['id']==eid);print('fold',n,'e4',v['state'],'held',v.get('held'),'open_review',v.get('open_review'))
