"""stale.py [folder with datapacks]: answers that can stay old. `execute store success score X if A if B` stores nothing when A fails, so X has to be set just before."""
import glob,os,re,sys
COND=re.compile(r'(?:if|unless) (?:score|entity|blocks?|data|predicate|function|items|loaded|biome|dimension) ')
def look(root):
    n=0;bad=[]
    for p in glob.glob(root+'/**/*.mcfunction',recursive=True):
        L=open(p).read().split('\n')
        for i,l in enumerate(L):
            m=re.match(r'execute (.*?)store (?:success|result) score (\S+ \S+) (.*)',l)
            if not m:continue
            own=m[3].split(' run ')[0];k=len(COND.findall(own))
            if k+(' run ' in m[3])<2:continue                  # a single question always stores its answer
            n+=1
            v=re.escape(m[2]);near=L[max(0,i-4):i]
            for b in L[max(0,i-1):i]:                          # the fresh start may be the end of the function called just before
                g=re.search(r'function ultra:(\S+)$',b);q=p.split('function/')[0]+'function/'+g[1]+'.mcfunction' if g else ''
                if q and os.path.exists(q):near=near+open(q).read().split('\n')
            if not any(re.search(rf'if score {v} matches',b) for b in L[i+1:]):continue      # nobody reads it
            if not any(re.match(rf'scoreboard players (?:set|operation) {v} ',b) for b in near):bad.append((p.split('function/')[-1],i+1,l[:220]))
    return n,bad
if __name__=='__main__':
    n,bad=look(sys.argv[1] if len(sys.argv)>1 else 'dist/ULTRA/datapacks')
    seen={}
    for p,i,l in bad:seen.setdefault(re.sub(r'\bs\d/','sN/',p),(i,re.sub(r'\bp\d\b','pN',l)))
    for p,(i,l) in seen.items():print(f'{p}:{i} {l}')
    print(n,'questions with several conditions,',len(bad),'without a fresh start')
