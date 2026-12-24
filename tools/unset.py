# values that are only ever written when they already have a value (conditions of the callers count too)
import re,glob,collections
W=collections.defaultdict(list);C=collections.defaultdict(list)
for f in glob.glob('dist/ULTRA/datapacks/ultra/data/*/function/**/*.mcfunction',recursive=True):
    me='ultra:'+f.split('function/')[-1][:-11] if '/data/ultra/' in f else f.split('/data/')[1].split('/')[0]+':'+f.split('function/')[-1][:-11]
    if me.startswith('ultra:slot/'):continue
    fl={}
    for l in open(f):
        l=l.strip()
        m=re.match(r'execute store success score (#if\d+) v (.*)',l)
        if m:fl[m[1]]=m[2]
        l=re.sub(r'if score (#if\d+) v matches 1',lambda m:fl.get(m[1],m[0]),l)
        m=re.search(r'(?:^| run (?:return run )?)function ([\w:/.]+)',l)
        if m:C[m[1]].append((me,l))
        m=re.search(r'(?:players (?:set|add|remove|operation) |store (?:result|success) score )(#[\w.]+) (\w+)',l)
        if m:W[m[1],m[2]].append((me,l))
def known(n,o,me,l,d=0):
    if re.search(r'if score '+re.escape(n)+' '+o+r' matches',l):return True
    c=C.get(me,[])
    return d<6 and 0<len(c)<30 and all(known(n,o,a,b,d+1) for a,b in c)
for (n,o),L in sorted(W.items()):
    if len(L)<60 and all(known(n,o,f,l) for f,l in L):print(n,o,len(L),L[0][0],L[0][1][:150])
