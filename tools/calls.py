"""Finds short-lived numbers that a called function overwrites: worked out before the call, used after it. python3 tools/calls.py [names]"""
import sys,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import logic
from one import one
F=one(logic.functions());names=set(sys.argv[1:] or 't q l f k p d s u v w a b e m n i j r'.split())
SKIP=('b/','z/','o/','sq/','pp/','lo/','ld/','new/','tile','tcode','slot/load','slot/save','seat/')
F={n:l for n,l in F.items() if not n.startswith(SKIP)}
VAR=re.compile(r'#([\w]+) v\b');CALL=re.compile(r'function ultra:([\w/]+)')
def split(c):
    """What one command writes and reads."""
    w=set();r=set(VAR.findall(c));m=re.search(r'scoreboard players (set|add|remove|operation) #(\w+) v(?: (\S+))?',c)
    if m:
        if m[1]=='set' or m[1]=='operation' and m[3]=='=':
            w.add(m[2])
            if len(re.findall(rf'#{m[2]} v\b',c))==1:r.discard(m[2])
    m=re.search(r'store (?:result|success) score #(\w+) v',c)
    if m:w.add(m[1]);r.discard(m[1])
    return w,r
writes={}
def deep(n,seen=()):
    if n in writes:return writes[n]
    if n in seen or n not in F:return set()
    s=set()
    for c in F[n]:
        s|=split(c)[0]
        for g in CALL.findall(c):s|=deep(g,(*seen,n))
    if not seen:writes[n]=s
    return s
for n in F:deep(n)
out={}
for n,l in F.items():
    own={};bad={}
    for c in l:
        w,r=split(c)
        for v in r&names:
            if v in bad:out.setdefault((n,v),set()).add(bad[v])
        for g in CALL.findall(c):
            for v in deep(g)&names:
                if v in own:bad[v]=g
        for v in w:
            own[v]=1
            if not c.startswith('execute if') and not c.startswith('execute unless'):bad.pop(v,None)
for (n,v),g in sorted(out.items()):print(n,v,'<-',' '.join(sorted(g)))
