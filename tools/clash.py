# player-wide values set once a tick in play and written again by some other function
import re,sys,pathlib,collections
F=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else pathlib.Path(__file__).resolve().parent/'mc/saves/U/datapacks');F=[p for p in F.rglob('*.mcfunction') if '/data/minecraft/' not in str(p)]          # the folder of the built data packs, or that of the test world
if not F:sys.exit('no functions there')
W=collections.defaultdict(set)
for p in F:
    n=str(p).split('/function/')[1][:-11]
    if re.match(r's[1-7]/',n):continue
    n=n.removeprefix('s0/');n=re.sub(r'\d+','#',n)
    for m in re.finditer(r'(?:scoreboard players (?:set|add|remove|operation)|store (?:result|success) score) #(\w+) (?:v|p0)\b',p.read_text()):W[m[1]].add(n)
for k in 'fx fz hx hz lx_ ly_ lz_ x y z cx cy cz speed head vv mx mz st wpn aim dead sf cf crx crz pitch yaw cd rt d now gmx gmz gmh mvx mvz own_ mcar dst xt_ heat alarm cops swim oc_ msg msgt first drop hurt'.split():
    if k in W:print(k,len(W[k]),sorted(W[k])[:9])
