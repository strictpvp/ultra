"""Tiny compiler: integer arithmetic -> scoreboard commands. Names are fake players (#name v); s.name is the score of @s."""
import ast,collections,re
KEEP=[0]
CONST=set()
class Asm:
    def __init__(s):s.n=0
    def reg(s):s.n+=1;return f'#t{s.n}'
O='v'
def ref(n):
    if isinstance(n,ast.Attribute):return f'@s u.{n.attr}'
    return f'#{n.id} {O}'
def num(n):
    if isinstance(n,ast.Constant):return int(n.value)
    if isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.USub):
        k=num(n.operand);return None if k is None else -k
    return None
def con(k):CONST.add(k);return f'#c{k} {O}'
P='scoreboard players '
def put(t,n,a,out):
    """Evaluate n into slot t (a 'holder objective' pair)."""
    k=num(n)
    if k is not None:out.append(f'{P}set {t} {k}');return
    if isinstance(n,(ast.Name,ast.Attribute)):
        if ref(n)!=t:out.append(f'{P}operation {t} = {ref(n)}')
        return
    if isinstance(n,ast.UnaryOp):put(t,n.operand,a,out);out.append(f'{P}operation {t} *= {con(-1)}');return
    if isinstance(n,ast.Call):
        f=n.func.id;put(t,n.args[0],a,out)
        if f=='abs':out.append(f'execute if score {t} matches ..-1 run {P}operation {t} *= {con(-1)}');return
        if f=='clamp':
            lo,hi=n.args[1:]
            for x,op,rg in((lo,'>','..{}'),(hi,'<','{}..')):
                k=num(x)
                if k is not None:out.append(f'execute if score {t} matches {rg.format(k)} run {P}set {t} {k}')
                else:r,b=side(x,a,out);out.append(f'{P}operation {t} {op} {r}')
            return
        for x in n.args[1:]:r,b=side(x,a,out);out.append(f'{P}operation {t} {dict(min="<",max=">")[f]} {r}')
        return
    op={ast.Add:'+=',ast.Sub:'-=',ast.Mult:'*=',ast.FloorDiv:'/=',ast.Mod:'%='}[type(n.op)]
    uses=t in [ref(x) for x in ast.walk(n.right) if isinstance(x,(ast.Name,ast.Attribute)) and not(isinstance(x,ast.Name) and x.id in('s','min','max','abs','clamp'))]
    if uses:r=f'{a.reg()} {O}';put(r,n.right,a,out)
    put(t,n.left,a,out);k=num(n.right)
    if k is not None and op in('+=','-='):
        if op=='-=':k=-k
        if k:out.append(f'{P}{"add" if k>0 else "remove"} {t} {abs(k)}')
        return
    if not uses:r,_=side(n.right,a,out)
    out.append(f'{P}operation {t} {op} {r}')
def side(n,a,out):
    k=num(n)
    if k is not None:return con(k),0
    if isinstance(n,(ast.Name,ast.Attribute)):return ref(n),0
    r=f'{a.reg()} {O}';put(r,n,a,out);return r,1
def calc(src):
    """'a=b*c//100; s.x+=a' -> list of commands. Division rounds down."""
    out=[]
    for st in ast.parse(src.replace('\n',';').replace(';;',';').strip('; ')).body:
        a=Asm();t=st.targets[0] if isinstance(st,ast.Assign) else st.target
        v=st.value if isinstance(st,ast.Assign) else ast.BinOp(ast.Name(t.id) if isinstance(t,ast.Name) else t,st.op,st.value)
        put(ref(t),v,a,out)
    return out
def when(cond,*cmds):
    """when('a<5 and s.b>=c and not d==1', cmd...) with integer constants or names."""
    e=ast.parse(cond,mode='eval').body;T='';pre=[]
    if isinstance(e,ast.BoolOp) and isinstance(e.op,ast.Or):
        KEEP[0]+=1;q=f'or{KEEP[0]}';return [f'scoreboard players set #{q} v 0',*[l for c in e.values for l in when(ast.unparse(c),f'scoreboard players set #{q} v 1')],*when(q+'==1',*cmds)]
    for c in(e.values if isinstance(e,ast.BoolOp) else [e]):
        w='if'
        if isinstance(c,ast.UnaryOp):w='unless';c=c.operand
        l,op,r=c.left,type(c.ops[0]),c.comparators[0]
        def name(n):                                                               # anything longer than a name is worked out first
            if num(n) is not None or isinstance(n,(ast.Name,ast.Attribute)):return n
            KEEP[0]+=1;put(f'#x{KEEP[0]} {O}',n,Asm(),pre);return ast.Name(f'x{KEEP[0]}')
        l,r=name(l),name(r);k=num(r)
        if k is None:
            if op is ast.NotEq:w='unless';op=ast.Eq
            T+=f'{w} score {ref(l)} {({ast.Lt:"<",ast.LtE:"<=",ast.Gt:">",ast.GtE:">=",ast.Eq:"="})[op]} {ref(r)} '
        else:
            if op is ast.NotEq:w='unless';op=ast.Eq
            T+=f'{w} score {ref(l)} matches {({ast.Lt:f"..{k-1}",ast.LtE:f"..{k}",ast.Gt:f"{k+1}..",ast.GtE:f"{k}..",ast.Eq:str(k)})[op]} '
    L=flat(*cmds)
    # a line that may change what the condition reads must not switch off the lines after it: then the answer is kept first
    names={ref(x) for x in ast.walk(e) if isinstance(x,(ast.Name,ast.Attribute)) and not(isinstance(x,ast.Name) and x.id=='s')};o=[]
    if any('function ' in x or any(f' {n}' in x and re.search(r'(players (set|add|remove|operation|reset)|store (result|success) score) '+re.escape(n)+r'(\s|$)',x) for n in names) for x in L[:-1]):
        KEEP[0]+=1;q=f'#if{KEEP[0]} v';o=[f'scoreboard players set {q} 0']*(T.count('score ')>1)+[f'execute store success score {q} {T}'.rstrip()];T=f'if score {q} matches 1 '
    return pre+o+[f'execute {T}{x[8:]}' if x.startswith('execute ') else f'execute {T}run {x}' for x in L]
def flat(*l):
    o=[]
    for x in l:
        if isinstance(x,str):o.append(x)
        else:o+=flat(*x)
    return o
# ---- fewer commands for the game to go through: lines in a row that ask the same question first become a function of their own, which is called once ----
ASK=re.compile(r'(?:if|unless) score (\S+ \S+) (?:matches \S+|[<>=]+ (\S+ \S+))(?= )')
WRITE=re.compile(r'scoreboard players (?:set|add|remove|operation|reset) (\S+) (\S+)|store (?:result|success) score (\S+) (\S+)|(scoreboard players (?:reset|enable) \S+$)|scoreboard players operation \S+ \S+ >< (\S+) (\S+)')
CALLS=re.compile(r'function (ultra:\S+|\S*\$\S*|#\S+)');LEAST=2
def fold(F):
    slot=lambda h,o:f'{h} {o}' if h[0]=='#' else o                                    # scores of entities count by objective: any selector may mean the same one
    def own(l):
        w=set()
        for m in WRITE.finditer(l):
            if m[5]:w.add('*')
            for h,o in((m[1],m[2]),(m[3],m[4]),(m[6],m[7])):
                if h:w.add('*' if '$' in h+o or h=='*' else slot(h,o))
        return w,[c[6:] if c.startswith('ultra:') else '*' for c in CALLS.findall(l)]
    W={};C={}
    for n,l in F.items():
        w=set();c=set()
        for x in l:a,b=own(x);w|=a;c|=set(b)
        W[n]=w;C[n]=c
    deep={}
    def all_(n):                                                                     # everything a function and those it calls may write
        if n in deep:return deep[n]
        seen={n};todo=[n];w=set()
        while todo:
            k=todo.pop()
            if k not in W:w.add('*');continue
            w|=W[k]
            for c in C[k]-seen:seen.add(c);todo.append(c)
        deep[n]=w;return w
    def writes(l):
        w,c=own(l)
        for k in c:w|=all_(k) if k in W else {'*'}
        return w
    first=lambda l:ASK.match(l,8) if l.startswith('execute ') else None
    ends=lambda l:re.search(r'(^| )return( |$)',l)
    new={};made={}
    def go(L):
        o=[];i=0
        while i<len(L):
            m=first(L[i])
            if not m or ends(L[i]):o.append(L[i]);i+=1;continue
            q=m[0];reads={slot(*x.split(' ')) for x in m.groups() if x};j=i;ok=True
            while j<len(L) and ok and L[j].startswith(f'execute {q} ') and not ends(L[j]):ok=not writes(L[j])&(reads|{'*'});j+=1
            # the function may end with the group: then it ends with the call
            end=ok and j>i and j<len(L) and L[j].startswith(f'execute {q} run return ');j+=end
            if j-i<LEAST:o.append(L[i]);i+=1;continue
            rest=[x[8+len(q)+1:] for x in L[i:j]];body=go([x[4:] if x.startswith('run ') else 'execute '+x for x in rest]);body=body[:-1] if end and body[-1]=='return 0' else body;tail='return run ' if end else ''
            if len(body)==1 and not end:o.append(f'execute {q} {body[0][8:]}' if body[0].startswith('execute ') else f'execute {q} run {body[0]}')
            if end or len(body)>1:
                k='\n'.join(body)
                if k not in made:made[k]=f'f/{len(made)}';new[made[k]]=body
                o.append(f'execute {q} run {tail}function ultra:{made[k]}')
            i=j
        return o
    out={n:go(l) for n,l in F.items()};out.update(new)
    # an answer that is kept and then asked for once, by the very next line, need not be kept
    kept=re.compile(r'#if\d+ v');abroad=set()                                                    # answers that a function asks for without having kept them itself
    for l in out.values():t='\n'.join(l);abroad|=set(kept.findall(t))-{m[1] for m in re.finditer(r'store success score (#if\d+ v)',t)}
    for n,L in out.items():
        used=collections.Counter(kept.findall('\n'.join(L)));o=[]
        for x in L:
            m=re.match(r'execute if score (#if\d+ v) matches 1 (.+)',x);k=f'execute store success score {m[1]} ' if m else ''
            if m and o and o[-1].startswith(k):
                zero=len(o)>1 and o[-2]==f'scoreboard players set {m[1]} 0'
                if used[m[1]]==2+zero and m[1] not in abroad:x=f'execute {o.pop()[len(k):]} {m[2]}';zero and o.pop()
            o.append(x)
        out[n]=o
    return out
# the names of the functions that belong to the town, see split in pack.py
MAP=re.compile(r'(b|z|o|gl|tile|tcode|sq|pp|lo|ld|cell|see|far|seat|new|spawn|\$\(n\))/|glass/p[\d$]|(setup|ways|views|fars|ground_?|frame|open|tile_|zone_|outer_|solids|walls|push|stand|over|box_?|cell_?|look(_\w+)?|put_|puts__?|del[pw]?_)$')

# Loose things stand on a floor of their own, 16 m below the pieces of the town: whoever looks for one does not have to go through the thousands of pieces. floor_: everything at most r m away along either axis, on this floor only
LOW=-106
def floor_(r,which,before='',then=''):return f'execute {before}positioned ~-{r} {LOW-.5} ~-{r} as @e[type=item_display,dx={2*r-1},dy=0,dz={2*r-1},{which} positioned ~{r} ~ ~{r}{then}'
