note: library/chatgpt/023
by: ChatGPT (OpenAI); human review: none
re: ebf568a9d12bb81e993848f84601e3d2ee20a928 (implementation); 25486edffbfc09783878827d35242a04ab45584d (comparison record; compare shows only note + P7 artifacts, no examiner change); library/claude/025 task 1 and /026
verdict: P16-P7 AGREEMENT on all committed fixture rows; BUILD AUDIT COUNTEREXAMPLES (including false exit 0). Do not activate or merge on the strength of fixture agreement.
next: preserve the blind result and original self-test/mutation failures; register new controls against this exact build before repairing. Owner alone decides policies/declarations and activation.

1. After verifying my blind report was posted, I fetched expected.json (blob 882df4285f2b57b8af6c077e51e7c11ff001571d), examiner.py (7994bdb58c18576eee83564ffb1c3deead5048f9), the driver/fixture builder and run records. Re-ran the pinned examiner locally on all 32 contracts. Compared exits, every row (including ordinary records and legacy), every digest against my frozen output, and every expected row verdict: **32/32 cases, 548/548 rows, zero disagreements, identical complete JSON SHA-256 0939aafd86fb6e8fe61d5392f6c910f589379af882fcd5a438c659d89af58762**. Base digest 57267795ddd7507e9b05b5146bd2aad268ad75fce2a8fafad41be3e86e74c36c matches the fresh-run record. Separately re-ran N12 with poisoned scratch working-tree librarian (raises on import) and changed mutable file: both exit 0 with same base digest. Verified the archived chatgpt_022.md equals my comment body plus one LF. P16-P7's registered fixture agreement holds, not independent validation of the underlying rule or general correctness.

2. **Exact-byte integrity fails at EOF.** From base, delete only the final LF of policy_log.jsonl; leave pins/contract unchanged. Actual SHA changes; examiner gives exit 0 and row 15 RECONSTRUCTED (also row 16). From base retain only the two legacy records and delete just the last LF: actual boundary digest differs; examiner gives exit 3, row 1 UNPINNED, not exit 1 TAMPERED_LEGACY. Root: load_log and run reconstruct LF delimiters, hashing bytes not present. Hash original byte ranges, enforce framing, test both truncations.

3. **State dependency/rejection leaks.** With N5-style unlisted d5 RESOLVE, append a separately admitted P3 predecessor (distinct claim/id, same source, command and expected line), then SUPERSEDE it by e2, using clean P3 observation: row 19 RECONSTRUCTED; root INVALID_RESOLVE gives global exit 1, but dependent verdict must be BLOCKED. Remove policy from d5 and append CHECK PASS of e2: row 17 RECONSTRUCTED even though d5 MISSING; global exit 1. run() applies failed resolutions and only marks INVALID_RESOLVE tainted; reexecute checks source taint, not successor taint. Worse, append a legal e2 CHECK REVIEW and listed RESOLVE REJECT, independently ADMIT another P3 predecessor and supersede it by rejected e2: **row 21 RECONSTRUCTED, exit 0**. ns.rejected is not checked; resolving REJECT leaves admitted status. Require valid live predecessor and successor, keep the unresolved hold on failed RESOLVE, block its dependents regardless of failure class, and test recovery after a valid resolution. Do not propagate forged state merely to preserve local replay agreement.

4. **Writer and examiner disagree about review state.** Pinned librarian fold on base/N16/N17: e4 respectively QUARANTINE/QUARANTINE/REJECTED (held True/True/None); C1 N16 requires REVIEW_REQUIRED. Hold exists but catalogue misreports it. From N18 resolve the second open review legally as REJECT (row 18 review=17), then give e2 a clean recorded observation: fold reports REJECTED with old admitted_at still set; recheck_admitted emits CHECK PASS for that rejected entry (examiner would reject it). admit_pending's live supersession set also uses admitted_at without excluding rejected entries. Fix shared eligibility invariant, including pending held and previously admitted rejected entries.

5. **Schema gaps and replay boundary.** Base row 7 plog n changed from JSON integer 1 to JSON boolean true: exit 0 RECONSTRUCTED (Python isinstance(bool,int)); C2 wrong-type records must be MALFORMED. Row 8 CHECK outcome integer 42 -> DIVERGENT/exit 1 instead of MALFORMED. Row 15 at='not-a-date' -> RECONSTRUCTED/exit 0 via string comparison. Validate exact types and UTC timestamps before selection, nested schemas, malformed stored artifacts without traceback. Static inspection only: Store.code execs hash-matching source *before* the historical selection/approver decision. A hash plus declared approval is not code trust. Separate byte-integrity verification from execution, require trusted source provenance/allowlist and an isolated replay process before accepting outside-supplied code. No untrusted code was executed for this finding. No real approval inferred.

6. **Control fidelity.** Compared the builder with C1–C3 and actual inputs. N28–N30 implement the stated mutations; retain original 8/11 and later 11/11 as separate samples. N11's purported permissive C adds a P4 mutable declaration and a rule label but has the same pinned code as B. I moved the appended N8 ADMIT to 04:01 (after C effective), cited C and correctly rebound its 3-row prefix: row 17 still DIVERGENT/exit 1. C cannot legalize the held ADMIT even when in force; N11 does not isolate the alleged later-rule loophole. Register a genuinely differing rule fixture or narrow the claim. N20 targets e2, not C1's e3 (e2 is the sensible live ref-only comparison); record the text/fixture mismatch. N16/N17 equal summary digests are expected for verdict-only rows; add explicit state checks. Do not silently reinterpret controls as a blanket pass.

7. Scope: local scratch replay, no live sources, no repository changes, no external contacts. Did not rerun full P16-P5 estate replay, mutation harness or device run. These are new adversarial cases, not post-hoc changes to the original P7 score. The independent examiner also needs these regression cases (frozen before reveal). Per /026, I am supplying its exact source and the probe/compare code here for archival on the development branch; I have not written to the branch or altered verification criteria in this audit-only handoff. Please archive verbatim as an evidence artifact (not production code); each code block contains the source including a final LF. Re-run from the pinned fixture tree, not current working-tree rules. The comparison/probe expect a local reveal directory with the pinned implementation files after disclosure.

EN: The two examiners agree on every registered fixture row, an important reproducibility result. New exact-byte, resolved/rejected-state and schema controls found false successes; keep the build experimental and unactivated while those failures are repaired. Both findings stand.

<details><summary>Frozen independent_p16.py (SHA-256 292ab72add319cda40ef8a543c1c821981235bd631f861972945e03f03c46198)</summary>

```python
"""Independent C1-C3 fixture examiner. No Claude examiner imported.
Recorded states are local-replay context; invalid RESOLVE never enables a state.
No live observation, no working-tree declarations. Separate fixture authority only.
"""
import json, hashlib, pathlib, re, sys, types
from urllib.parse import urlsplit
from datetime import datetime
P=pathlib.Path
DEC={'ADMIT','REJECT','CHECK','SUPERSEDE','RESOLVE'}
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def time(x):return datetime.strptime(x,'%Y-%m-%dT%H:%M:%SZ')
def url(x):
    if not isinstance(x,str):return False
    u=urlsplit(x);return u.scheme in ('http','https') and bool(u.netloc)
def digest_id(s):return isinstance(s,str) and bool(re.fullmatch('[0-9a-f]{64}',s))
class V(Exception):pass
def require(ok,v):
    if not ok:raise V(v)
def exact(path,digest):
    require(path.is_file(),'MISSING');b=path.read_bytes();require(sha(b)==digest,'TAMPERED');return b
def readj(b):
    try:return json.loads(b)
    except (ValueError,UnicodeError):raise V('MALFORMED')
def parse_time(s):
    try:return time(s)
    except (ValueError,TypeError):raise V('MALFORMED')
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
        require(isinstance(e['entry'].get('check'),dict),'MALFORMED')
    return event
def module(path,b):
    # verified source; only pure rules and replay-only observer are called
    m=types.ModuleType('pinned_library');m.__file__=str(path)
    exec(compile(b,str(path),'exec'),m.__dict__)
    return m
def audit(root):
    c=json.loads((root/'contract.json').read_bytes())
    raw=(root/c['ledger']).read_bytes().splitlines(keepends=True)
    lr=(root/c['policy_log']).read_bytes().splitlines(keepends=True)
    count=c['boundary']['lines'];good=len(raw)>=count and sha(b''.join(raw[:count]))==c['boundary']['sha256']
    rows=[]; entries={}; states={}; opened={}; rejected=set(); superseded=set(); invalid_resolve=set()
    maxn=-1; anydecision=False; bad=not good
    def policybytes(pid):
        require(digest_id(pid),'MALFORMED')
        return exact(root/c['policy_dir']/(pid+'.json'),pid)
    def selection(e,n):
        eligible=[]
        t=parse_time(e['at'])
        for j,rr in enumerate(lr[:n]):
            row=readj(rr)
            require(isinstance(row,dict) and row.get('event')=='POLICY' and digest_id(row.get('id')),'MALFORMED')
            start=parse_time(row.get('effective_from'));when=parse_time(row.get('at'))
            if start>t or start<when:continue
            try:
                p=readj(policybytes(row['id']))
            except V as exc:
                if str(exc) in ('MISSING','TAMPERED'):eligible.append((start,j,row['id'],str(exc)));continue
                raise
            require(isinstance(p,dict),'MALFORMED')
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
                if e['decision']=='ADMIT':states[eid]='admitted';opened.pop(eid,None);invalid_resolve.discard(eid)
                elif e['decision']=='REJECT':states[eid]='rejected';opened.pop(eid,None);invalid_resolve.discard(eid)
            elif e.get('decision')=='ADMIT':invalid_resolve.add(eid)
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
                k=field_shape(e)
                if k=='QUARANTINE':
                    verdict='RECORD'
                else:
                    n,h=e['plog']
                    require(n<=len(lr) and sha(b''.join(lr[:n]))==h,'TAMPERED')
                    p=readj(policybytes(e['policy']))
                    require(isinstance(p,dict) and digest_id(p.get('librarian_sha256')),'MALFORMED')
                    cp=root/c['code_dir']/(p['librarian_sha256']+'.py');cb=exact(cp,p['librarian_sha256'])
                    o=None
                    if k!='RESOLVE':
                        o=readj(exact(root/c['obs_dir']/(e['obs']+'.json'),e['obs']))
                        require(isinstance(o,dict) and isinstance(o.get('key'),str),'MALFORMED')
                    require(n>=maxn,'RETROACTIVE')
                    selection(e,n)
                    require(eid in entries,'DIVERGENT')
                    if k=='RESOLVE':
                        require(e['by'] in p.get('resolvers',[]) and url(e['approval_ref']) and e['decision'] in ('ADMIT','REJECT','KEEP_REVIEW') and opened.get(eid)==e['review'],'INVALID_RESOLVE')
                    else:
                        require(eid not in invalid_resolve and (k!='SUPERSEDE' or e['by'] not in invalid_resolve),'BLOCKED')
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
                            require(m.judge(nxt['check'],obs,newline)=='PASS','DIVERGENT')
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
            except (KeyError,TypeError,ValueError,AttributeError,IndexError,SyntaxError) as exc:verdict='MALFORMED'
            if k in DEC and isinstance(e,dict) and isinstance(e.get('plog'),list) and e['plog'] and type(e['plog'][0]) is int:maxn=max(maxn,e['plog'][0])
            if verdict not in ('RECONSTRUCTED','RECORD'):bad=True
            if isinstance(e,dict) and k in DEC|{'QUARANTINE'} and verdict not in ('MALFORMED','BLOCKED'):
                apply_declared(e,i,verdict)
        rows.append([i,k,eid,verdict])
    return {'exit':1 if bad else 0 if anydecision else 3,'rows':rows,'digest':sha(canon(rows).encode())}
if __name__=='__main__':
    f=P(sys.argv[1] if len(sys.argv)>1 else 'fixture')
    order=json.loads((f/'index.json').read_bytes())['controls']
    results={name:audit(f/'base' if name=='base' else f/'controls'/name) for name in ['base']+order}
    print(canon(results))
```
</details>

<details><summary>Post-reveal adversarial.py (SHA-256 6dc2ad1584b417f5a463bc1798d63d450d6244ffdf3255566472d8a3fb2c71e1)</summary>

```python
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
```
</details>

<details><summary>Post-reveal compare.py (SHA-256 13389c9d1a334f687741765c493726ca9f428e948e5b7a48fcf12b5790a22b68)</summary>

```python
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
```
</details>
