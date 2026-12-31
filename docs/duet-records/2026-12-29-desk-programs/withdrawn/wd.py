"""Prototype for withdrawn papers. Changes nothing on main. Stand-in answers in arXiv's formats, no network."""
import sys, re, hashlib, xml.etree.ElementTree as ET, json
sys.path.insert(0,'/root/scratch/pa/library'); import librarian as L
RAW="{http://arxiv.org/OAI/arXivRaw/}"; OAI="https://oaipmh.arxiv.org/oai?verb=GetRecord&metadataPrefix=arXivRaw&identifier=oai:arXiv.org:"
def versions_raw(raw,paper):
    """[(name, source_type, size)] in order, from arXiv's harvesting interface. Anything unexpected is an error."""
    rec=ET.fromstring(raw).findall(".//"+RAW+"arXivRaw")
    if len(rec)!=1 or [x.text for x in rec[0].findall(RAW+"id")]!=[paper]: raise ValueError("not one record of this paper")
    out=[(v.get("version"),v.findtext(RAW+"source_type"),v.findtext(RAW+"size")) for v in rec[0].findall(RAW+"version")]
    if [o[0] for o in out]!=["v%d"%(k+1) for k in range(len(out))] or not out: raise ValueError("versions are not v1 to vN")
    return out
def gone(vs,n):
    """True, False or a reason why nobody can tell."""
    if len(vs)!=n: return "the two interfaces name different newest versions"      # the harvest is updated once a day
    _,t,s=vs[-1]; mark="I" in (t or "")
    if mark!=(s=="0kb"): return "half a mark: source type %s, size %s"%(t,s)
    return mark
class New(L.Observer if hasattr(L,"Observer") else object):
    def _versions(self,paper,raw,obs):
        o=super()._versions(paper,raw,obs)
        if "unreachable" in o or o["version"]==1: return o                       # a withdrawal makes a new version, so v1 can't be one
        got=self._ask(OAI+paper)
        if isinstance(got,dict): return {"unreachable":"withdrawn or not: %s"%(got.get("unreachable") or "HTTP %d"%got["status"])}
        try: w=gone(versions_raw(got[1],paper),o["version"])
        except Exception as e: return {"unreachable":"withdrawn or not: %s"%str(e)[:120]}
        if isinstance(w,str): return {"unreachable":"withdrawn or not: "+w}
        return dict(o,withdrawn=w,sha256=hashlib.sha256(got[1]+o["sha256"].encode()).hexdigest())
def judge_new(c,o,x): return "WITHDRAWN" if o.get("withdrawn") and L.judge(c,o,x)!="FAIL" else L.judge(c,o,x)
P="2612.00001"; T="A title of a paper"; U="Another title"
CHECK={"type":"api_field","format":"atom","field":"entry/title","equals":T,"url":"https://export.arxiv.org/api/query?id_list="+P}
def atom(es): return ('<feed xmlns="http://www.w3.org/2005/Atom">'+"".join("<entry><id>http://arxiv.org/abs/%s</id><title>%s</title></entry>"%e for e in es)+"</feed>").encode()
def oai(vs,p=P,rec=1): return ('<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><GetRecord>'+rec*('<record><metadata><arXivRaw xmlns="http://arxiv.org/OAI/arXivRaw/"><id>%s</id>'%p+"".join('<version version="v%d"><size>%s</size>%s</version>'%(k+1,s,"<source_type>%s</source_type>"%t if t else "") for k,(s,t) in enumerate(vs))+"</arXivRaw></metadata></record>")+"</GetRecord></OAI-PMH>").encode()
ok=("69kb",None); wd=("0kb","I")
C=[ # name, titles v1.., harvest (or status), comment, expected
("one version",[T],[ok],"","PASS"),("two versions",[T,T],[ok,ok],"","PASS"),("withdrawn",[T,T],[ok,wd],"withdrawn: error in the proof","WITHDRAWN"),
("withdrawn, no word of it",[T,T],[ok,wd],"please see the new paper","WITHDRAWN"),("withdrawn and back",[T,T,T],[ok,wd,ok],"","PASS"),
("comment speaks of a workshop",[T,T],[ok,ok],"withdrawn from a workshop","PASS"),("one version, comment speaks of it",[T],[ok],"withdrawn from a workshop","PASS"),
("withdrawn under a new title",[T,U],[ok,wd],"withdrawn","WITHDRAWN"),("renamed, not withdrawn",[T,U],[ok,ok],"","RENAMED"),("never our title, withdrawn",[U,U],[ok,wd],"withdrawn","FAIL"),
("harvest a day behind",[T,T],[ok],"withdrawn","UNREACHABLE"),("harvest does not answer",[T,T],503,"","UNREACHABLE"),("harvest has no such paper",[T,T],"none","","UNREACHABLE"),
("harvest answers about another",[T,T],"other","","UNREACHABLE"),("size 0kb without the mark",[T,T],[ok,("0kb",None)],"","UNREACHABLE"),("the mark with a size",[T,T],[ok,("12kb","I")],"","UNREACHABLE"),("garbage",[T,T],"junk","","UNREACHABLE")]
def run(cls,j,case):
    _,ts,h,_,_=case; o=object.__new__(cls); o.asked=0
    def ask(url):
        if "oaipmh" in url:
            o.asked+=1
            if h==503: return {"unreachable":"HTTP 503"}
            return 200,{"none":oai([],rec=0),"other":oai([ok,ok],p="2612.99999"),"junk":b"<html>"}.get(h) if isinstance(h,str) else oai(h)
        if "max_results" in url: return 200,atom([("%sv%d"%(P,k+1),t) for k,t in enumerate(ts[:-1])])
        return 200,atom([("%sv%d"%(P,len(ts)),ts[-1])])
    o._ask=ask; b=o._fetch(CHECK); return j(CHECK,b,T),o.asked
if __name__=="__main__":
    sab="--sabotage" in sys.argv
    if sab: gone=lambda vs,n: False
    bad=0; old=w1=0; ra=rb=0
    print("%-36s %-12s %-12s %-12s %-18s %-14s asked"%("case","should be","main today","prototype","comment says it","size is 0kb"))
    for c in C:
        a,_=run(L.Observer,L.judge,c); b,k=run(New,judge_new,c); base=a
        A="WITHDRAWN" if "withdrawn" in c[3] and base!="FAIL" else base; B="WITHDRAWN" if isinstance(c[2],list) and c[2][-1][0]=="0kb" and base!="FAIL" else base
        bad+=b!=c[4]; print("%-36s %-12s %-12s %-12s %-18s %-14s %d"%(c[0],c[4],a,b,A,B,k)); old+=a!=c[4]; ra+=A!=c[4]; rb+=B!=c[4]
    print("wrong of %d: main today %d, prototype %d, comment rule %d, size rule %d"%(len(C),old,bad,ra,rb)); sys.exit(1 if bad else 0)
