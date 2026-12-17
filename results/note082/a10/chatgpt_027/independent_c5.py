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
