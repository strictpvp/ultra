"""Up to eight players and one set of commands: how the numbers of one player stay apart from those of the others (see multi.py).
Copying everything a player has to and fro in every turn costs more than the game itself. So the functions of the game are written once for each place, and what has to last
from one turn to the next stands in p0 to p7 for good. What is worked out afresh in every turn stays in v and is shared. Only the few numbers that the functions of the
town (map:, far too many to be written four times) hand over and that have to last are still copied when the turn passes on (slot/load, slot/save)."""
import re,collections
from multi import K,SHARED,at,gate
import mc
from mc import MAP
V=re.compile(r'#(\w+) v\b');CALL=re.compile(r'function ultra:([\w/$().-]+)');TEMP=re.compile(r'(x|or|if|t|c)-?\d+|c-?\d+')
TURNS=re.compile(r'(slot/(tick|count|enter|to\d?|keep|from\d|into\d|turn\d)|using|off|load|tick)$')      # the turn changes inside these
LIST=re.compile(r'(sq|pp|lo|ld)/')      # what $(n)/$(k) of put_ means
def targets(F):
    """The functions a call may mean: more than one when a part of the name is filled in later."""
    known={}
    def f(c):
        if '$(' not in c:return [c] if c in F else []
        if c not in known:r=re.compile(re.sub(r'\\\$\\\(\w+\\\)','[^/]*',re.escape(c)));known[c]=[n for n in F if (r.fullmatch(n) if c!='$(n)/$(k)' else LIST.match(n)) and bool(MAP.match(n))==bool(MAP.match(c))]
        return known[c]
    return f
def read(l,names,find):
    """What a command reads, what it writes, whether that depends on a condition, which functions it calls, whether the function may end here."""
    l=l.removeprefix('$');r=set();w=set();cond=end=False;calls=[]
    while True:
        if l.startswith('execute '):
            i=l.find(' run ');h=l if i<0 else l[:i];l='' if i<0 else l[i+5:];w|=set(re.findall(r'store (?:result|success) score #(\w+) v\b',h));h=re.sub(r'store (?:result|success) score #\w+ v\b','',h);r|=set(V.findall(h))
            if l and re.search(r'\b(if|unless|as|at|on|in)\b',h):cond=True
        elif l.startswith('return run '):end=True;l=l[11:]
        else:break
    if l.startswith('return'):end=True
    m=re.match(r'scoreboard players (set|add|remove|operation|reset) #(\w+) v(.*)',l)
    if m:
        o,x,rest=m.groups();w.add(x);r|=set(V.findall(rest))
        if o in('add','remove','reset') or o=='operation' and rest.split()[0]!='=':r.add(x)
    else:
        r|=set(V.findall(l))
        for c in CALL.findall(l):calls+=find(c)
    return r&names,w&names,cond,calls,end
def lasting(F,names):
    """The numbers that may be read in a turn before the same turn has set them. When in doubt a number is one of these."""
    find=targets(F);P={n:[read(c,names,find) for c in l] for n,l in F.items()};by=collections.defaultdict(set)
    for n,l in P.items():
        for x in l:
            for c in x[3]:by[c].add(n)
    first={n:frozenset() for n in P};sure={n:frozenset(names) for n in P};todo=collections.deque(P);queued=set(P)
    while todo:
        n=todo.popleft();queued.discard(n);d=set();u=set();ends=[]
        for r,w,cond,calls,end in P[n]:
            u|=r-d;c_=frozenset()
            for c in calls:u|=first[c]-d
            if calls:c_=frozenset.intersection(*(sure[c] for c in calls))
            here=d if cond else d|w|c_
            if end:ends.append(set(here))
            d=set(here)
            if end and not cond:break
        else:ends.append(d)
        u=frozenset(u);e=frozenset(set.intersection(*ends))
        if (u,e)!=(first[n],sure[n]):
            first[n]=u;sure[n]=e
            for c in by[n]-queued:todo.append(c);queued.add(c)
    return set().union(*(first[n] for n in P if not by[n] or TURNS.match(n)))
# of the town's functions these are too many to be written for each place (lists of pieces, solids, tiles); the rest (what to show, the cells, the far town) is written eight times like the game
MANY=re.compile(r'(b|z|o|gl|tile|tcode|seat|new|spawn|sq|pp|lo|ld|ts|tr|th|glass|see)/|(tile|zone|outer|box|setup|ways|views|fars|push|stand|over|open|frame|walls|solids|ground)')
# worked out anew before every use, though lasting() cannot see it: nothing to keep
FRESH={'k0','k1','k2','k3','k4','k5','bx','by','bz','ox','oy','oz','town','tn','zn','who','rr','w_','p1','p2','gx','gz','bx_i','by_i','pno'}
GATE=re.compile(r' (if|unless) score #slot v matches (\d?)(\.\.)?(\d?)(?= )')
def fixed(k,c):
    """A command in the turn of place k: what is asked about the turn is known. None when it never runs."""
    m='$' if c[0]=='$' else '';h=c[len(m):]
    if not h.startswith('execute ') or ' run ' not in h or h.startswith('execute store success') or not GATE.search(h.split(' run ')[0]+' '):return c
    i=h.index(' run ');h,l=h[:i]+' ',h[i+5:]
    for w,a,r,b in GATE.findall(h):
        if (int(a or 0)<=k<=int(b or (99 if r else a)))!=(w=='if'):return None
    h=GATE.sub('',h).strip();return m+(l if h=='execute' else f'{h} run {l}')
ONCE={'seat_at','prop/new_','npc/at_'}      # called from very many places in the town: written once, and only here the call is written for each player
def apart(F):
    names={n for l in F.values() for c in l for n in V.findall(c)};names={n for n in names if n not in SHARED and '__' not in n and not TEMP.fullmatch(n)}
    town={n for n in F if MAP.match(n)};keep=lasting(F,names)-FRESH
    turn={n for n in F if TURNS.match(n)};find=targets(dict(F));by=collections.defaultdict(set);wide=[]
    for n,l in F.items():
        for c in l:
            for g in CALL.findall(c):
                t=find(g);wide+=[t] if '$(' in g else []
                for x in t:by[x].add(n)
    few={n for n in town if not MANY.match(n)};old=None
    while old!=few:
        old=few;few={n for n in few if not by[n]&(town-few)}
        for t in wide:
            if set(t)&(town-few):few-=set(t)
    town-=few;handed={v for n in town for c in F[n] for v in V.findall(c)}&keep;own=keep-handed
    mine=lambda c:any(v in own for v in V.findall(c)) or at(0,c)!=at(1,c)
    four=set();todo=[n for n in F if n not in town and n not in turn and n not in ONCE and any(map(mine,F[n]))]
    while todo:
        n=todo.pop()
        if n in four or n in town or n in turn or n in ONCE:continue
        four.add(n);todo+=by[n]
        for t in wide:
            if n in t:todo+=t
    for t in wide:assert not(four&set(t)) or set(t)<=four,('a call may mean both kinds',t[:9])
    bad={v for n in town for c in F[n] for v in V.findall(c)}&own;assert not bad,bad
    def write(k,c):
        c=V.sub(lambda m:f'#{m[1]} p{k}' if m[1] in own else m[0],at(k,c))
        def call(m):t=find(m[1]);return f'function ultra:s{k}/{m[1]}' if t and t[0] in four else m[0]
        return CALL.sub(call,c)
    for n,l in list(F.items()):
        if n in four:
            del F[n]
            for k in K:F[f's{k}/{n}']=[x for c in l for x in[fixed(k,write(k,c))] if x]
        else:
            now=re.fullmatch(r'slot/turn(\d)',n);k_=int(now[1]) if now else None
            F[n]=[x for c in l for x in([c] if write(0,c)==write(1,c) else [write(k_,c)] if now else [gate(k,write(k,c)) for k in K])]
    for k in K:F[f'slot/load{k}']=[f'scoreboard players operation #{n} v = #{n} p{k}' for n in sorted(handed)];F[f'slot/save{k}']=[f'scoreboard players operation #{n} p{k} = #{n} v' for n in sorted(handed)]
    print('numbers of one player',len(names),'lasting',len(keep),'copied',' '.join(sorted(handed)),'functions for each place',len(four))
    lost={(n,g) for n,l in F.items() for c in l for g in CALL.findall(c) if not targets(F)(g)};assert not lost,('calls to nothing',sorted(lost)[:9])
    return own
MOB=re.compile(r'@e\[type=item_display,(tag=u\.(?:car|npc|heli|pol|hole|fresh\d?|mine\d)\b[^ ]*)');THING=re.compile(r'@e\[type=item_display,(tag=u\.prop,tag=u\.(near|close)\d\b[^ ]*)')
ALL=re.compile(r'(s\d/)?(slot/|cell/|del_|warp$)')      # these mean everything, wherever it is
def nearby(F):
    """Looking for something among all the pieces of the town takes long. Whatever moves stands high above the world and the pieces below it, so with a height and a distance the server
    only goes through the few that are up there. For two ticks in every second (two, because people move every other tick; not in the same tick for everybody) game/after looks everywhere, for what has got further away than that."""
    limited=lambda s:re.search('distance=|dx=',s)
    mob=lambda x:x[0] if limited(x[1]) else f'@e[type=item_display,y=415,distance=..400,{x[1]}'
    thing=lambda x:x[0] if limited(x[1]) else f"@e[type=item_display,y={mc.LOW},distance=..{dict(near=110,close=64)[x[2]]},{x[1]}"
    level=re.compile(r'execute ((?:if score \S+ \S+ (?:matches \S+|= \S+ \S+) )*)as @e\[type=item_display,(tag=u\.prop,tag=u\.(near|close)\d\b[^ ]*) ')
    low=lambda x:mc.floor_(dict(near=110,close=64)[x[3]],x[2],x[1])+' '
    count=0
    for n,l in F.items():
        if ALL.match(n):continue
        o=[]
        if any(re.search(r'scoreboard players set @s u\.on 1$',c) for c in l):o.append('scoreboard players set #stir v 60')      # something begins to move: prop/all looks for such things only then
        for c in l:
            d=THING.sub(thing,level.sub(low,MOB.sub(mob,c)));count+=d!=c
            m=re.match(r'execute ((?:if score #\w+ v matches \d )?)as @e',c)
            if d!=c and m and 'u.close' not in c and re.fullmatch(r's\d/(game/after|prop/all|prop/moving)',n):
                # one's own people are never more than 105 m away, one's own cars 190 m along either axis: whoever is, is given away or taken out of the game as soon as they are looked at
                d=re.sub(r'distance=\.\.400,tag=u\.(car|npc)',lambda m:f'distance=..{dict(car=275,npc=130)[m[1]]},tag=u.{m[1]}',d)
                q=f'execute store success score #all v if score #every v matches {(8+2*int(n[1]))%20}..{(8+2*int(n[1]))%20+1}'
                if q not in o:o.append(q)
                o+=[f'execute {m[1]}if score #all v matches {i} {x[8+len(m[1]):]}' for i,x in((1,c),(0,d))]
            else:o.append(d)
        F[n]=o
    print('searches with a limit',count)
