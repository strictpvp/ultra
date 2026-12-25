"""Which functions run how often, from the counters of crowd.py N count (the world must have been saved: Escape). Lines per tick are an upper limit: many functions end early."""
import collections,gzip,pathlib,re,struct,io
T=pathlib.Path(__file__).parent;f=io.BytesIO(gzip.decompress(next((T/'saves/U').rglob('scoreboard*.dat')).read_bytes()));u=lambda s:struct.unpack('>'+s,f.read(struct.calcsize(s)))[0];name=lambda:f.read(u('H')).decode('utf8','replace')
def tag(k):
    if k in(1,2,3,4,5,6):return u(' bhiqfd'[k])
    if k==8:return name()
    if k==9:e,n=u('b'),u('i');return [tag(e) for _ in range(n)]
    if k==10:
        o={}
        while e:=u('b'):n=name();o[n]=tag(e)
        return o
    n=u('i');return [u({7:'b',11:'i',12:'q'}[k]) for _ in range(n)]
u('b');name();d=tag(10);C={}
def walk(o):
    if isinstance(o,dict):
        if o.get('Objective')=='cnt' and 'Name' in o:C[o['Name'][1:]]=o.get('Score',0)
        for v in o.values():walk(v)
    elif isinstance(o,list):
        for v in o:walk(v)
walk(d);D={n:T/f'saves/U/datapacks/{p}/data/{n}/function' for n,p in(('ultra','ultra'),('map','ultra_map'))};ticks=C.get('ultra:tick') or 1;A=collections.Counter();N=collections.Counter()
for n,c in C.items():
    if ':' not in n:continue
    ns,r=n.split(':');L=len((D[ns]/(r+'.mcfunction')).read_text().splitlines())-1;r=re.sub(r'^s\d/','',r);k=ns+':'+(re.sub(r'^(b|z|o|new|seat|f|sq|pp|ld|lo|gl)/.*',r'\1/#',r) if ns=='map' else r);A[k]+=c*L;N[k]+=c
print('ticks',ticks,'lines per tick',round(sum(A.values())/ticks))
for k,v in A.most_common(60):print(f'{v/ticks:8.0f} lines {N[k]/ticks:7.1f} calls  {k}')
