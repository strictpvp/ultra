"""Tiny compiler: integer arithmetic -> scoreboard commands. Names are fake players (#name v); s.name is the score of @s."""
import ast,re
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
