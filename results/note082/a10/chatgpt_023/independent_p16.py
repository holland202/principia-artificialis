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
