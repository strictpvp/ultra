"""The player's car against the police and the walls: runs the generated commands themselves (veh/tick, car/roll, car/meet) of a built datapack with a little arithmetic in place of the entities. Cars must not stand in each other, and nobody may be pushed through a wall."""
import sys,math
from pathlib import Path
import numpy as np
D=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'dist/ULTRA/datapacks');D=dict(ultra=D/'ultra/data/ultra/function',map=D/'ultra_map/data/map/function')      # python3 tools/cartest.py [folder with both packs]
from one import plain
class Files(dict):
    def __missing__(s,n):k,f=n.split(':');p=D[k]/'s0'/(f+'.mcfunction');s[n]=[plain(c) for c in(p if p.exists() else D[k]/(f+'.mcfunction')).read_text().splitlines()];return s[n]
F=Files()
IDLE=('data','tp','$','playsound','stopsound','tag','title','item','summon','ride','kill','particle','tellraw','rotate','effect','advancement','schedule','fill')
class Sim:
    def __init__(s,boxes):s.v={(k[3],k[4]):int(k[5]) for k in(l.split() for l in F['ultra:load']) if k[:3]==['scoreboard','players','set'] and k[3][:2]=='#c'};s.boxes=boxes;s.tags=set();s.own={'ultra:facing':s.facing,'map:walls':s.walls,**{'ultra:'+k:lambda:None for k in('spark','game/hurt','veh/hum','car/put','door/open','veh/out','veh/turn','own/find')}}
    def g(s,n):return s.v.get(('#'+n,'v'),0)
    def set(s,**k):
        for n,a in k.items():s.v['#'+n,'v']=int(a)
    def facing(s):h=math.radians(s.g('head')/100);s.set(hx=-math.sin(h)*1e4,hz=math.cos(h)*1e4)
    def walls(s):
        s.set(by=s.g('gy'),hits=0,who=0,gh=0,gl=0,bx=s.g('gx'),bz=s.g('gz'),ox=0,oy=0,oz=0)
        for b in s.boxes:
            s.set(**{f'k{j}':round(v*1e4) for j,v in enumerate((b[0],b[2],b[1],b[3],b[4],b[5]))});s.run('map:push')
        s.set(gx=s.g('bx'),gz=s.g('bz'))
    def key(s,a,b):return (a,b)
    def cond(s,t):
        i=0
        while i<len(t) and t[i]!='run':
            if t[i] in('as','at','positioned','rotated','on'):i+=2+(t[i]=='positioned')*2+(t[i]=='rotated');continue
            w=t[i]=='if'
            if t[i+1]=='entity':ok=any(f'tag={k}' in t[i+2] for k in s.tags);i+=3
            elif t[i+1]=='score':
                a=s.v.get((t[i+2],t[i+3]),0)
                if t[i+4]=='matches':
                    r=t[i+5];lo,hi=r.split('..') if '..' in r else (r,r);ok=(lo=='' or a>=int(lo)) and (hi=='' or a<=int(hi));i+=6
                else:b=s.v.get((t[i+5],t[i+6]),0);ok={'<':a<b,'<=':a<=b,'>':a>b,'>=':a>=b,'=':a==b}[t[i+4]];i+=7
            else:return None
            if ok!=w:return None
        return t[i+1:]
    def run(s,n):
        if n in s.own:s.own[n]();return
        for l in F[n]:
            if s.do(l.split(' '))=='ret':return
    def do(s,t):
        if t[0].startswith(IDLE):return
        if t[0]=='execute':
            if t[1]=='store':return
            t=s.cond(t[1:]);return s.do(t) if t else None
        if t[0]=='return':
            if t[1]=='run':s.do(t[2:])
            return 'ret'
        if t[0]=='function':return s.run(t[1]) if 'with' not in t else None
        assert t[0]=='scoreboard' and t[1]=='players',t
        k=(t[3],t[4]);a=s.v.get(k,0)
        if t[2]=='set':a=int(t[5])
        elif t[2]=='add':a+=int(t[5])
        elif t[2]=='remove':a-=int(t[5])
        elif t[2]=='operation':
            b=s.v.get((t[6],t[7]),0);o=t[5]
            if o=='><':s.v[t[6],t[7]]=a;a=b
            else:a={'=':lambda:b,'+=':lambda:a+b,'-=':lambda:a-b,'*=':lambda:a*b,'/=':lambda:a//b if b else a,'%=':lambda:a%b if b else a,'<':lambda:min(a,b),'>':lambda:max(a,b)}[o]()
        else:raise ValueError(t)
        s.v[k]=(a+2**31)%2**32-2**31
def corners(x,z,h,l,w):
    f=np.array((-math.sin(h),math.cos(h)));r=np.array((f[1],-f[0]));return np.array([(x,z)+f*l*a+r*w*b for a,b in((1,1),(1,-1),(-1,-1),(-1,1))]),(f,r)
def deep(a,b):
    """How far two rectangles stand in each other."""
    (p,m),(q,n)=a,b;d=1e9
    for ax in(*m,*n):u,v=p@ax,q@ax;d=min(d,min(u.max()-v.min(),v.max()-u.min()))
    return max(d,0)
HL,HW=2.36,.97
def play(name,walls,me,cop,ticks=160,tag='u.pol',gas=0):
    """me: x, z, heading, speed; cop: the same. Returns the deepest overlap and whether the car stayed on its side."""
    s=Sim(walls);s.tags={tag};x,z,h,v=me;s.set(mx=x*1e4,mz=z*1e4,x=x*1e4,z=z*1e4,head=h*100,vv=v,hl=HL*1e4,hw=HW*1e4,vk=0,st=1,vmax=17600,acc=190,kf=gas,mgr=1,ks=0,mvx=0,mvz=0,bx_=x*1e4,bz_=z*1e4)
    c=dict(nx=cop[0]*1e4,nz=cop[1]*1e4,nh=cop[2]*100,cv=cop[3],hl=HL*1e4,hw=HW*1e4,cs=0,nt=0,ny=0,bl=0,cf=20000)
    for k,a in c.items():s.v['@s','u.'+k]=int(a)
    worst=0;n=0;path=[]
    for t in range(ticks):
        s.set(now=t);s.run('ultra:veh/tick');h0=s.g('head')
        e=lambda k:s.v['@s','u.'+k];s.set(head=e('nh'));s.facing();s.set(ux_=s.g('hx'),uz_=s.g('hz'),head=h0);s.facing()
        dx,dz=s.g('mx')-e('nx'),s.g('mz')-e('nz');a=math.degrees(math.atan2(-dx,dz))*100;s.set(ang_=(a-e('nh')+18000)%36000-18000,goal=15500,apx=0,apz=0,brq_=330);s.run('ultra:car/roll');s.set(ax=s.g('x')-e('nx'),az=s.g('z')-e('nz'));s.run('ultra:car/meet')
        q=[corners(u/1e4,w/1e4,math.radians(b/100),HL,HW) for u,w,b in((s.g('mx'),s.g('mz'),s.g('head')),(e('nx'),e('nz'),e('nh')))];d=deep(*q);worst=max(worst,d);n+=d>.25;path.append((s.g('mx')/1e4,s.g('mz')/1e4,e('nx')/1e4,e('nz')/1e4,d))
    P=np.array(path);print(f'{name:46s} deepest {worst:.2f} m, {n} ticks over 25 cm, car x {P[:,0].min():.1f}..{P[:,0].max():.1f} z {P[:,1].min():.1f}..{P[:,1].max():.1f}');return P
if __name__=='__main__':
    wall=lambda x,t=.2:(x,-60,x+t,60,0,4);bad=0
    # the wall lies at x = 3 (20 cm thick); whoever gets beyond it went through
    for nm,w,me,cop,k in(('rammed from the side against a wall',[wall(1.6)],(0,0,0,0),(-30,0,-90,15500),{}),('rammed from behind into a wall',[wall(3.)],(0,0,-90,0),(-30,0,-90,15500),{}),('rammed at an angle',[wall(1.6)],(0,0,0,0),(-25,-14,-60,15500),{}),
        ('driving along the wall, rammed',[wall(1.6)],(0,-20,0,9000),(-16,0,-90,15500),dict(gas=1)),('head on',[],(0,0,0,12000),(0,45,180,15500),dict(gas=1)),('full speed into a thin wall',[wall(20.)],(0,0,-90,17000),(-90,0,-90,15500),dict(gas=1)),('a car in its lane, hit from the side',[],(0,0,-90,12000),(12,0,180,6000),dict(tag='x',gas=1))):
        P=play(nm,w,me,cop,**k)
        if w and (P[:,0].max()>w[0][0] or P[:,2].max()>w[0][2]):bad+=1;print('   THROUGH THE WALL')
    sys.exit(bad)
