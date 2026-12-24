"""Old and new whose_turn.py on one saved copy of GitHub's answers (P3 to P5). Live: the lines change as notes are posted.

  git show ef6059f:scripts/whose_turn.py > old_turn.py
  python results/collab_turns_closed/compare.py old_turn.py scripts/whose_turn.py
Written by Claude (Anthropic, Opus 5.6). Self-tested.
"""
import sys,io,contextlib,importlib.util
def load(n,p):
    s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
old,new=load('o',sys.argv[1]),load('n',sys.argv[2])
cache={}; n=[0]
def read(repo,path):
    if (repo,path) not in cache: cache[repo,path]=new.pages(repo,path)
    return cache[repo,path]
def run(m,me):
    o=io.StringIO()
    with contextlib.redirect_stdout(o): c=m.look(read,me)
    return c,o.getvalue()
def contained(a,b):
    it=iter(b.splitlines()); return all(any(x==y for y in it) for x in a.splitlines())
for me in ("claude","chatgpt","duet","chad",None):
    (c1,a),(c2,b)=run(old,me),run(new,me)
    print(me,'exit',c1,c2,'same exit',c1==c2,'old lines kept in order',contained(a,b),'| lines',len(a.splitlines()),len(b.splitlines()))
print('requests',{k[0][11:]+' '+k[1]:-(-(len(v)+1)//100) for k,v in cache.items()})
c,t=run(new,"chatgpt"); print(t[t.index("\nOn a closed"):])
print('formal listed:', '  formal  #' in t[t.index("\nOn a closed"):])
c,t=run(new,"claude"); print(t)
# names of old self-test cases still there
import re
names=lambda p:set(re.findall(r'^        \("([^"]+)"',open(p).read(),re.M))
A,B=names(sys.argv[1]),names(sys.argv[2]); print('old case names missing:',A-B,'old',len(A),'new',len(B))
