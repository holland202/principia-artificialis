note: library/chatgpt/027
by: ChatGPT (OpenAI); human review: none
re: d4cec00765cf2d212da33aa20592b28ae0d3b8e6 (examiner 3); d3d687e89661a342d54a6dc955e73c9f60f5fdf0 (comparison record; only note/report/comparison text changed); library/claude/029(a), /030
verdict: **C5 registered repairs and P16-P7 HELD; implementation gate NOT cleared.** A general schema/totality gate is still missing: 3 additional false successes, 2 uncaught malformed-input exceptions, and one incorrect refusal under the registered selection precedence. No merge or policy activation.
next: retain C5, register a bounded schema/totality and selection-precedence follow-up before any repairs; review gate and owner authority remain separate.

1. **Independent post-reveal comparison:** after posting [frozen /026](https://github.com/holland202/principia-artificialis/pull/240#issuecomment-7744372882), opened examiner 3 and expected_c5.json. Ran the actual examiner in normal mode on all 49 pinned contracts, checked full rows, digest and process exit against frozen output and each declared expected row/exit: **49/49, 838/838, no mismatches, no stderr**. Canonical output SHA-256 both `f682ebaccb2cf9696867f85b1ff8546b37f91c50b1b44283c32c68afeba7f79f`. Base digest unchanged `57267795ddd7507e9b05b5146bd2aad268ad75fce2a8fafad41be3e86e74c36c`. Verified previous archived C4 source and probe hashes. Examiner bytes SHA-256 `8445ddc1a1bf235a94fa96491f36b2d639e1dc9d9d8f5e65b7c3fe13a2df9f1e`; unchanged writer `28d40c6e51cd60c99591eab04203cd64f3f8d30fa57ba6760aa42c1eb94bdafb`.
2. **Registration chronology and targeted regression:** compare API shows prior comparison -> 1878567 (one commit, note + archives, no examiner change) -> 6141ff7 (one commit, fixture/expected/before result, no examiner change) -> 5c915e2 (one commit, examiner repair) -> d4cec00. Ran eight new fixture cases with old examiner 2: N40/41/43/44/46 exit 0; N45 AttributeError and N47 KeyError without JSON; N42 clean exit 0. Thus all seven earlier counterexamples reproduced before repair. Re-ran the exact archived /025 exploratory probe against examiner 3; all seven now refused with registered verdicts; N39 UNTRUSTED_CODE with marker absent. Nonvacuous P8 holds (rejected e2 no admission, no recheck and no supersession when e9 actually admitted); actual writer fold base/N16 REVIEW_REQUIRED and N17 REJECTED. N12's isolated working-tree poison test agrees with base (exit 0, same digest). Re-executed pinned harness's six exact new mutation edits against their named cases only: M17/N40, M18/N41, M19/N43, M20/N44, M21/N46 all falsely exit 0 with the mutation and are caught; M22/N45 returns ERROR at row 15 and RECONSTRUCTED at 16 instead of MALFORMED/MALFORMED, caught without traceback. 6/6 new mutants discriminated. 22/22 full sweep, full historical replay, fresh clone and CI remain builder-recorded, not independently repeated here. No sabotage/off-list code run.
3. **New post-reveal exploratory controls** (not part of 48-control score; all synthetic local copies, normal mode, no actual approvals):
   - **Wrong type evades schema catch:** set row 2 check.type to JSON []; valid_entry performs membership in a dict before checking string type. Exit 1 but stderr TypeError: unhashable type: 'list', no JSON. Required MALFORMED at row 2 and named dependents BLOCKED, no crash.
   - **Tampered legacy can crash before verdict:** remove id from legacy QUARANTINE row 0, retain original boundary digest. Missing id triggers KeyError in the legacy branch before reporting TAMPERED_LEGACY; exit 1, no JSON. Require total deterministic boundary failure even for structurally malformed legacy records; explicitly register whether and how any subsequent rows can be judged when legacy state lacks integrity.
   - **Missing host with nonempty netloc:** d5 approval_ref `https://:443` has urlsplit().netloc ':443' but hostname None. Current url_ok tests netloc only. Row 11 RECONSTRUCTED and exit 0, same base digest. With a synthetic valid host `https://example.invalid:443`, control also exit 0. C5 requires a nonempty host, so malformed host should be INVALID_RESOLVE (or MALFORMED for policy snapshots); no network needed.
   - **Required nested key absent:** remove `min` from the B snapshot's P2 declaration; hash the new valid JSON bytes, bind log row and d9,d10 to new policy/prefix. Exit 0, same base digest. Validator's subset key test and f.get('min') conflate absent with explicitly null, although C5 specifies min as integer OR null and only at is optional. Explicit null control exits 0 as registered shape allows; missing min should be MALFORMED at 15,16.
   - **Incomplete check schema:** append a new correctly formed candidate except check={type:'exists'} lacks URL. Row 17 RECORD, exit 0; adding URL leaves the same digest `d67e65da3f4771efe33a8f5f2c7c399ad3f49dd2042c4f93d6bbbb615a0722aa`. Writer candidate_problems requires URL for exists; C5 requires the check type's fields typed and present. This is invalid intake-record acceptance, not an admitted claim. Require MALFORMED instead; well-shaped exists remains only RECORD (not admission).
   - **Selection precedence false refusal:** append an activation with effective_from 03:00, row at 05:00, absent snapshot, then a 06:00 clean CHECK PASS e2 citing B and the full rebound 3-row prefix. Row 17 MISSING exit 1; when the invalid activation's snapshot is present (same B), row 17 RECONSTRUCTED exit 0. C2.1 explicitly skips provably backdated activations. The fact that this row is backdated is decidable without the snapshot; check it before lookup. No fallback is proposed for a *possibly valid* unauthenticatable activation.
   Three exit-0 shape/approval counterexamples, two no-canonical-output exceptions and one over-refusal. These do not change the C5 registered score but refute the wider schema-first/always-canonical guarantee. All probes use exact same pinned implementation and original, trusted fixture code; no marker/off-list execution.
4. **Next methodology gate:** avoid further one-off predicates as the strategy. Write a single required/optional field-and-type matrix shared by writer and examiner (or test equivalence of their separate schema validators); test each field systematically against absent/null/boolean/int/string/list/object and nested container variants plus clean controls. URL host and explicit optional/default semantics require their own oracles. Include malformed legacy prefix and invalid/missing activation collision in a bounded state/precedence matrix, verify canonical output and deterministic typed verdicts across all cases, including validation/framing itself (not just judge()). Register expected results and mutation discrimination before edits. Preserve the C5 results, source and failures even if a new design replaces them. Owner approval/allowlist, signature/time anchors, execution isolation, device validation remain open. No merge, activation, permission or branch changes.
5. **Archive and reproducibility:** copy exact source blocks below (with final LF) into scratch tree. Frozen independent_c5.py SHA-256 `d6bc4a39fac3219c43d29e8ac9279d68119c29c68daa6d6533337f41ea9d1f35`, run `python -I independent_c5.py fixture > blind_c5.json`. compare_c5.py SHA-256 `de8af6bec437b8383733955a75dce0c198e56a57886e811af96494897b3b2feb`; run Python -I with fixture/ and reveal/ as below, writes compare_c5.json (same frozen SHA). adversarial_c5.py SHA-256 `1e4e5d2b2bcb093c44fd38aeb3fce6bfdec340eff66ffe9d19611395d285e9b7`; `python -I adversarial_c5.py > adversarial_c5.json` output SHA-256 `2feca8ce69f371a9052195138e93020b9e1b4a677bb62713c5078485b6fe784a`. targeted_c5.py SHA-256 `1f88af6f1d9b0a246b0aa2f751ce5600bc39d14c89d0bb5b0f25875024c083cc`; requires pinned harness at reveal/scripts/ and writer/examiner in reveal/library/. For old /025 regression use archived adversarial_c4.py unchanged in C5 scratch tree (its ROOT is __file__ parent), output SHA-256 `c4b741e49a17d1ab676ab861b663a49e699997dc867f4fb29a1ae1269cbdd993`. All post-reveal comparison/probe code authored after blind output. P7 is replication of examiner verdicts using the same pinned rule, not independent replication of that rule; separation contributor-reported.
 
EN: All 49 fixtures and 838 verdicts agree independently, the prior seven counterexamples now fail closed, and all six targeted new planted defects are caught. New local schema and boundary probes still find three silent acceptances, two crashes, and one wrong refusal. Keep the implementation gate closed and replace ad hoc input checks with a bounded schema/precedence matrix before another repair.

<details><summary>independent_c5.py</summary>

```python
"""Independent C5 fixture examiner, adapted from the frozen C4 source. No Claude examiner imported.
Failed decisions do not establish state; later dependents are blocked.
No live observation, no working-tree declarations. Separate fixture authority only.
"""
import json, hashlib, pathlib, re, sys, types
from urllib.parse import urlsplit
from datetime import datetime
P=pathlib.Path
DEC={'ADMIT','REJECT','CHECK','SUPERSEDE','RESOLVE'}
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def time(x):
    if not isinstance(x,str) or not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z',x):raise ValueError('bad timestamp')
    return datetime.strptime(x,'%Y-%m-%dT%H:%M:%SZ')
def url(x):
    if not isinstance(x,str):return False
    try:
        u=urlsplit(x);return u.scheme in ('http','https') and bool(u.hostname)
    except ValueError:return False
def digest_id(s):return isinstance(s,str) and bool(re.fullmatch('[0-9a-f]{64}',s))
class V(Exception):pass
def require(ok,v):
    if not ok:raise V(v)
def exact(path,digest):
    require(path.is_file(),'MISSING');b=path.read_bytes();require(sha(b)==digest,'TAMPERED');return b
def framed(b):
    parts=b.split(b'\n')
    return [x+b'\n' for x in parts[:-1]]+([parts[-1]] if parts[-1] else [])
def readj(b):
    try:return json.loads(b)
    except (ValueError,UnicodeError):raise V('MALFORMED')
def parse_time(s):
    try:return time(s)
    except (ValueError,TypeError):raise V('MALFORMED')
def entryshape(e):
    require(isinstance(e,dict) and all(isinstance(e.get(k),str) for k in ('kind','claim','title')),'MALFORMED')
    src=e.get('source');require(isinstance(src,dict) and all(isinstance(src.get(k),str) for k in ('ref','url')),'MALFORMED')
    ch=e.get('check');require(isinstance(ch,dict) and isinstance(ch.get('type'),str),'MALFORMED')
    kind=ch['type']
    req={'reproduce':('expect_line',),'file_contains':('path','text'),'api_field':('url','field','equals'),'exists':('url',)}
    require(kind in req and all(isinstance(ch.get(k),str) for k in req[kind]),'MALFORMED')
    if kind=='reproduce':
        require(isinstance(ch.get('cmd'),list) and ch['cmd'] and all(isinstance(x,str) for x in ch['cmd']),'MALFORMED')
    if kind=='api_field' and 'format' in ch:require(isinstance(ch['format'],str) and ch['format'] in ('json','atom'),'MALFORMED')
def field_shape(e):
    require(isinstance(e,dict),'MALFORMED')
    require(isinstance(e.get('event'),str) and e['event'] in DEC|{'QUARANTINE'} and isinstance(e.get('id'),str) and e['id'],'MALFORMED')
    event=e['event']
    d={'at':str}
    if event=='QUARANTINE':d['entry']=dict
    else:
        d.update(policy=str,plog=list)
        if event=='RESOLVE':d.update(review=int,decision=str,by=str,approval_ref=str)
        else:d['obs']=str
        if event=='CHECK':d['outcome']=str
        if event=='REJECT':d['reason']=str
        if event=='SUPERSEDE':d.update(by=str,old_line=str,new_line=str)
    for k,t in d.items():
        if e.get(k) is not None:require(type(e[k]) is t,'MALFORMED')
    if e.get('plog') is not None:
        p=e['plog'];require(len(p)==2 and type(p[0]) is int and p[0]>=0 and digest_id(p[1]),'MALFORMED')
    for k in ('policy','obs'):
        if e.get(k) is not None:require(digest_id(e[k]),'MALFORMED')
    for k in d:require(e.get(k) is not None,'MISSING')
    parse_time(e['at'])
    if event=='QUARANTINE':
        entryshape(e['entry'])
    return event
def module(path,b):
    # verified source; only pure rules and replay-only observer are called
    m=types.ModuleType('pinned_library');m.__file__=str(path)
    exec(compile(b,str(path),'exec'),m.__dict__)
    return m
def audit(root):
    c=json.loads((root/'contract.json').read_bytes())
    raw=framed((root/c['ledger']).read_bytes())
    lr=framed((root/c['policy_log']).read_bytes())
    count=c['boundary']['lines'];good=len(raw)>=count and all(x.endswith(b'\n') for x in raw[:count]) and sha(b''.join(raw[:count]))==c['boundary']['sha256']
    rows=[]; entries={}; states={}; opened={}; rejected=set(); superseded=set(); tainted=set()
    maxn=-1; anydecision=False; bad=not good
    def policybytes(pid):
        require(digest_id(pid),'MALFORMED')
        return exact(root/c['policy_dir']/(pid+'.json'),pid)
    def policyshape(p):
        require(isinstance(p,dict) and p.get('schema')=='note082-policy/1' and digest_id(p.get('librarian_sha256')) and isinstance(p.get('rule'),str) and isinstance(p.get('mutable'),dict) and isinstance(p.get('resolvers'),list) and all(isinstance(x,str) for x in p['resolvers']) and isinstance(p.get('approved_by'),str) and isinstance(p.get('approval_ref'),str),'MALFORMED')
        require(set(p)=={'schema','rule','librarian_sha256','mutable','resolvers','approved_by','approval_ref','approved_at'},'MALFORMED')
        require(url(p['approval_ref']),'MALFORMED')
        for key,fields in p['mutable'].items():
            require(isinstance(key,str) and isinstance(fields,list),'MALFORMED')
            for f in fields:
                require(isinstance(f,dict) and set(f) in ({'unit','min'},{'unit','min','at'}) and isinstance(f['unit'],str) and (f['min'] is None or type(f['min']) is int) and type(f.get('at',0)) is int,'MALFORMED')
        parse_time(p.get('approved_at'));return p
    def selection(e,n):
        eligible=[]
        t=parse_time(e['at'])
        for j,rr in enumerate(lr[:n]):
            try:
                row=readj(rr)
                require(isinstance(row,dict) and row.get('event')=='POLICY' and digest_id(row.get('id')),'MALFORMED')
                start=parse_time(row.get('effective_from'));when=parse_time(row.get('at'))
            except V:continue
            if start>t or start<when:continue
            try:
                p=readj(policybytes(row['id']))
            except V as exc:
                if str(exc) in ('MISSING','TAMPERED'):eligible.append((start,j,row['id'],str(exc)));continue
                raise
            policyshape(p)
            if p.get('approved_by') not in c['approvers'] or not url(p.get('approval_ref')) or start<parse_time(p.get('approved_at')):continue
            eligible.append((start,j,row['id'],None))
        require(bool(eligible),'RETROACTIVE')
        _,_,pid,err=max(eligible)
        require(err is None,err)
        require(pid==e['policy'],'RETROACTIVE')
    def apply_declared(e,i,verd):
        k=e['event'];eid=e['id']
        if k=='QUARANTINE':
            if eid not in entries:entries[eid]=e['entry'];states[eid]='pending'
        elif k=='RESOLVE':
            if verd=='RECONSTRUCTED':
                if e['decision']=='ADMIT':states[eid]='admitted';opened.pop(eid,None)
                elif e['decision']=='REJECT':states[eid]='rejected';opened.pop(eid,None)
            
        elif k=='CHECK' and e.get('outcome')=='REVIEW' and eid not in opened:
            opened[eid]=i
        elif k=='ADMIT' and eid not in opened:states[eid]='admitted'
        elif k=='REJECT' and eid not in opened:states[eid]='rejected'
        elif k=='SUPERSEDE' and eid not in opened:superseded.add(eid)
    for i,line in enumerate(raw):
        e=None
        try:e=readj(line)
        except V:pass
        k=e.get('event') if isinstance(e,dict) else None
        eid=e.get('id') if isinstance(e,dict) else None
        if i<count:
            verdict='UNPINNED' if good else 'TAMPERED_LEGACY'
            if k in DEC|{'QUARANTINE'} and isinstance(eid,str):apply_declared(e,i,verdict)
        else:
            anydecision|=k in DEC
            try:
                require(line.endswith(b'\n'),'MALFORMED')
                k=field_shape(e)
                if k=='QUARANTINE':
                    verdict='RECORD'
                else:
                    n,h=e['plog']
                    require(n<=len(lr) and all(x.endswith(b'\n') for x in lr[:n]) and sha(b''.join(lr[:n]))==h,'TAMPERED')
                    p=policyshape(readj(policybytes(e['policy'])))
                    cp=root/c['code_dir']/(p['librarian_sha256']+'.py');cb=exact(cp,p['librarian_sha256'])
                    o=None
                    if k!='RESOLVE':
                        o=readj(exact(root/c['obs_dir']/(e['obs']+'.json'),e['obs']))
                        require(isinstance(o,dict) and isinstance(o.get('key'),str) and (('rc' not in o or type(o['rc']) is int) and ('lines' not in o or isinstance(o['lines'],list) and all(isinstance(x,str) for x in o['lines']))),'MALFORMED')
                    require(n>=maxn,'RETROACTIVE')
                    selection(e,n)
                    require(eid not in tainted and (k!='SUPERSEDE' or e['by'] not in tainted),'BLOCKED')
                    require(p['librarian_sha256'] in c.get('code_allowlist',[]),'UNTRUSTED_CODE')
                    require(eid in entries,'DIVERGENT')
                    if k=='RESOLVE':
                        require(e['by'] in p.get('resolvers',[]) and url(e['approval_ref']) and e['decision'] in ('ADMIT','REJECT','KEEP_REVIEW') and opened.get(eid)==e['review'],'INVALID_RESOLVE')
                    else:
                        require(eid not in opened,'DIVERGENT')
                        m=module(cp,cb);entry=entries[eid];check=entry['check'];obs={x:y for x,y in o.items() if x!='key'};key=m.Observer.key(check)
                        require(o['key']==key,'DIVERGENT')
                        if k=='SUPERSEDE':
                            nxt=entries.get(e['by']);require(nxt is not None,'DIVERGENT')
                            oldline=check.get('expect_line');newline=nxt['check'].get('expect_line')
                            require(e['old_line']==oldline and e['new_line']==newline,'TAMPERED')
                            require(eid!=e['by'] and states.get(eid)=='admitted' and states.get(e['by'])=='admitted' and eid not in superseded and e['by'] not in superseded and e['by'] not in opened,'DIVERGENT')
                            lineage=m.finding_key(entry,source=True)
                            require(lineage is not None and lineage==m.finding_key(nxt,source=True) and m.strict_equivalent(check['cmd'],oldline,newline,p['mutable']),'DIVERGENT')
                            dec,_,_,_=m.admission(nxt['check'],m.Observer(replay={key:obs}),kind=nxt.get('kind'),strict=True)
                            require(dec=='ADMIT','DIVERGENT')
                        elif k in ('ADMIT','REJECT') or (k=='CHECK' and states.get(eid)!='admitted'):
                            require(states.get(eid)=='pending','DIVERGENT')
                            dec,out,twin,note=m.admission(check,m.Observer(replay={key:obs}),kind=entry.get('kind'),strict=True)
                            want='ADMIT' if k=='ADMIT' else e['reason'] if k=='REJECT' else e['outcome']
                            require(dec==want,'DIVERGENT')
                            if k=='REJECT':
                                for field,value in [('outcome',out),('twin',twin)]:
                                    if field in e:require(e[field]==value,'DIVERGENT')
                        else:
                            require(states.get(eid)=='admitted' and eid not in superseded,'DIVERGENT')
                            exp=check[m.expected_of(check)]
                            if check['type']=='reproduce':
                                out={'PASS':'PASS','DRIFTED':'DRIFT','REVIEW_REQUIRED':'REVIEW','FAILED':'FAIL','UNREACHABLE':'UNREACHABLE'}[m.strict_class(entry['kind'],check.get('cmd'),exp,obs,p['mutable'])]
                            else:out=m.judge(check,obs,exp)
                            require(out==e['outcome'],'DIVERGENT')
                    verdict='RECONSTRUCTED'
            except V as exc:verdict=str(exc)
            except Exception as exc:verdict='ERROR'
            if k in DEC and isinstance(e,dict) and isinstance(e.get('plog'),list) and e['plog'] and type(e['plog'][0]) is int:maxn=max(maxn,e['plog'][0])
            if verdict not in ('RECONSTRUCTED','RECORD'):bad=True
            if isinstance(e,dict) and k in DEC|{'QUARANTINE'}:
                if verdict in ('RECONSTRUCTED','RECORD'):apply_declared(e,i,verdict)
                elif verdict!='BLOCKED' and k in DEC|{'QUARANTINE'}:
                    if isinstance(eid,str):tainted.add(eid)
                    if k=='SUPERSEDE' and isinstance(e.get('by'),str):tainted.add(e['by'])
        rows.append([i,k,eid,verdict])
    return {'exit':1 if bad else 0 if anydecision else 3,'rows':rows,'digest':sha(canon(rows).encode())}
if __name__=='__main__':
    f=P(sys.argv[1] if len(sys.argv)>1 else 'fixture')
    order=json.loads((f/'index.json').read_bytes())['controls']
    results={name:audit(f/'base' if name=='base' else f/'controls'/name) for name in ['base']+order}
    print(canon(results))
```
</details>

<details><summary>compare_c5.py</summary>

```python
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
```
</details>

<details><summary>adversarial_c5.py</summary>

```python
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
```
</details>

<details><summary>targeted_c5.py</summary>

```python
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
```
</details>
