"""Parts of the town: walls, windows, shelves, goods, lamps, trees, cars. Buildings are written in a local frame:
facade in the plane z=0 looking to +z, x to the right, the house behind it."""
from contextlib import contextmanager
from shapes import *
S=Mesh();BOX=[];PLACE=[];SEAT=[];CLERK=[];GUEST=[];POI=[];ROOF=[]                                         # solids, loose things, map symbols, outlines for the map
R=np.random.default_rng(11);KERB=.12;FLOOR=3.2;TOP=3.05
STONE,WOOD_,GRASS,SOFT,METAL_=range(5)                                         # what a step sounds like
STEEL=(.62,.63,.65);DARK=(.12,.13,.14);INK=(.06,.06,.07);WHITE=(.92,.91,.89);FR=(.16,.17,.18);CHROME=(.78,.79,.81)
pick=lambda l:l[int(R.integers(0,len(l)))]
@contextmanager
def small():
    """Small things take their light from the probes, not from the light map."""
    o=S.probe;S.probe=1
    try:yield
    finally:S.probe=o
@contextmanager
def behind(on=True):
    """What stands here can be seen from behind as well: things for sale get a back."""
    o=S.back;S.back=on
    try:yield
    finally:S.back=o
def solid(x0,z0,x1,z1,lo,hi,mat=STONE,cam=None):
    """Collision box given in the current local frame (right angles only); lo and hi count from the frame's height."""
    Q,o=S.M[-1];a,b=Q@A(x0,0,z0)+o,Q@A(x1,0,z1)+o;x0,x1=sorted((a[0],b[0]));z0,z1=sorted((a[2],b[2]));lo+=o[1];hi+=o[1]
    BOX.append((round(x0,3),round(z0,3),round(x1,3),round(z1,3),round(lo,3),round(hi,3),mat,int((hi>1.25 and min(x1-x0,z1-z0)>.11 and max(x1-x0,z1-z0)>.45) if cam is None else cam)))
def put(name,x,z,turn=0,y=None):
    Q,o=S.M[-1];p=Q@A(x,0,z)+o;a=np.degrees(np.arctan2(Q[0,2],Q[2,2]));PLACE.append((name,round(p[0],3),round((KERB if y is None else y)+o[1],3),round(p[2],3),round((turn+a)%360,1)))
def mark(l,x,z,h=KERB,turn=0):
    """A place for a person."""
    Q,o=S.M[-1];p=Q@A(x,h,z)+o;l.append((round(p[0],3),round(p[1],3),round(p[2],3),round((turn+np.degrees(np.arctan2(Q[0,2],Q[2,2])))%360,1),S.grp))
def seat(x,z,h,turn=0):
    """A place to sit that cannot be knocked over."""
    Q,o=S.M[-1];p=Q@A(x,h,z)+o;SEAT.append((round(p[0],3),round(p[1],3),round(p[2],3),round((turn+np.degrees(np.arctan2(Q[0,2],Q[2,2])))%360,1)))
def poi(k,x,z):Q,o=S.M[-1];p=Q@A(x,0,z)+o;POI.append((k,round(p[0],2),round(p[2],2)))
def outline(x0,z0,x1,z1,col):Q,o=S.M[-1];a,b=Q@A(x0,0,z0)+o,Q@A(x1,0,z1)+o;ROOF.append((min(a[0],b[0]),min(a[2],b[2]),max(a[0],b[0]),max(a[2],b[2]),*col))
def flat(x0,z0,x1,z1,y,mat,tint=(1,1,1),down=False):
    P=[(x0,y,z0),(x0,y,z1),(x1,y,z1),(x1,y,z0)];S.quad(P[::-1] if down else P,mat,tint)
def wall(x0,y0,x1,y1,z,mat,tint=(1,1,1)):S.quad([(x0,y1,z),(x0,y0,z),(x1,y0,z),(x1,y1,z)],mat,tint)
def side(x,z0,z1,y0,y1,mat,tint=(1,1,1),right=True):
    """Wall across x; right: looks to +x."""
    P=[(x,y1,z1),(x,y0,z1),(x,y0,z0),(x,y1,z0)];S.quad(P if right else [P[3],P[2],P[1],P[0]],mat,tint)
def window(x0,y0,x1,y1,wm,wt,style=0,ac=False,lit=None):
    d=.16;w=x1-x0;S.quad([(x0,y1,0),(x0,y0,0),(x0,y0,-d),(x0,y1,-d)],wm,wt);S.quad([(x1,y1,-d),(x1,y0,-d),(x1,y0,0),(x1,y1,0)],wm,wt);S.quad([(x0,y1,0),(x0,y1,-d),(x1,y1,-d),(x1,y1,0)],wm,wt)
    wall(x0,y0,x1,y1,-d,'glass');c=(.90,.90,.88) if style%2 else FR
    with small():
        f=.05
        for a,b in((x0,x0+f),(x1-f,x1)):wall(a,y0,b,y1,-d+.045,'plain',c)
        for a,b in((y0,y0+f),(y1-f,y1)):wall(x0,a,x1,b,-d+.046,'plain',c)
        m=(x0+x1)/2;S.box((m-.03,y0,-d),(m+.03,y1,-d+.06),'plain',c,'XxZ')
        S.box((x0-.07,y0-.07,-d),(x1+.07,y0,.09),'concrete',(1.05,1.03,1.),'XxYyZ')
        if style in(2,3):                                                       # a small rail with a plant
            for y in(y0+.10,y0+.55):S.box((x0,y,.10),(x1,y+.03,.13),'plain',(.2,.2,.21),'YyZz')
            for i in range(6):x=x0+(x1-x0)*i/5;S.box((x-.012,y0,.105),(x+.012,y0+.56,.125),'plain',(.2,.2,.21),'XxZ')
        if ac:acunit((x0+x1)/2,y0-.90)
def acunit(x,y,z=.06):
    S.box((x-.42,y,z),(x+.42,y+.60,z+.34),'plain',(.86,.86,.84),'XxYyZz')
    S.disc_front((x+.12,y+.30,z+.342),.23,10,(.16,.17,.18));S.disc_front((x+.12,y+.30,z+.346),.08,8,(.45,.46,.47))
    for k in range(3):a=k*np.pi/3;c,q=np.cos(a),np.sin(a);S.quad([(x+.12-c*.22-q*.012,y+.30-q*.22+c*.012,z+.35),(x+.12-c*.22+q*.012,y+.30-q*.22-c*.012,z+.35),(x+.12+c*.22+q*.012,y+.30+q*.22-c*.012,z+.35),(x+.12+c*.22-q*.012,y+.30+q*.22+c*.012,z+.35)],'plain',(.7,.7,.7))
    for q in(x-.34,x+.34):S.box((q-.02,y-.05,0),(q+.02,y,z+.34),'plain',(.3,.3,.3),'XxyZ')
    S.tube((x-.38,y+.1,z+.05),(x-.38,y-.7,.05),.022,n=5,tint=(.8,.8,.78))
def disc_front(s,c,r,n,tint,mat='plain'):
    """Regular polygon looking to +z, as strips."""
    p=[(c[0]+r*np.sin(2*np.pi*(i+.5)/n),c[1]+r*np.cos(2*np.pi*(i+.5)/n),c[2]) for i in range(n)]
    for i in range((n-1)//2):s.quad([p[(n-1-i)%n],p[(n-2-i)%n],p[i+1],p[i]] if 0 else [p[n-1-i],p[n-2-i],p[i+1],p[i]],mat,tint,N=np.repeat(A((0,0,1)).reshape(1,3),4,0))
    return s
Mesh.disc_front=disc_front
def awning(x0,x1,y,mat,tint,out=1.15):
    S.quad([(x0,y+.42,.03),(x0,y,out),(x1,y,out),(x1,y+.42,.03)],mat,tint);S.quad([(x1,y+.41,.03),(x1,y-.01,out),(x0,y-.01,out),(x0,y+.41,.03)],mat,tuple(.6*c for c in tint));S.box((x0,y-.20,out-.01),(x1,y,out),mat,tint,'Zz')
    for x,q in((x0,1),(x1,0)):
        P=[(x,y+.42,.03),(x,y-.2,.03),(x,y-.2,out),(x,y,out)];S.quad(P if q else P[::-1],mat,tint)
    for x in(x0+.04,x1-.04):S.bar((x,y+.02,.0),(x,y,out-.02),.025,tint=(.6,.6,.6))
def blade(name,x,y,h=1.9):
    """A lit board at right angles to the wall."""
    a,b=SPOS['b_'+name][2:];w=h*a/b;S.box((x-.07,y,.12),(x+.07,y+h,.18+w),'plain',(.10,.10,.11),'YyZz');z=.15+w/2
    S.sign('b_'+name,(x+.072,y+h/2,z),(0,0,-1),(0,1,0),w+.06,h);S.sign('b_'+name,(x-.072,y+h/2,z),(0,0,1),(0,1,0),w+.06,h)
    for q in(y+.2,y+h-.2):S.bar((x,q,0),(x,q,.14),.05,tint=(.3,.3,.3))
def panel(x,z,w=1.2,d=.30,y=TOP-.01,col=(1.,.93,.82)):
    S.box((x-w/2,y-.05,z-d/2),(x+w/2,y,z+d/2),'plain',(.8,.8,.8),'XxZz');flat(x-w/2,z-d/2,x+w/2,z+d/2,y-.05,'glow',col,True)
def pendant(x,z,y,col=(1,.80,.50),shade=(.14,.13,.12),r=.17):
    with small():
        S.bar((x,TOP,z),(x,y+.18,z),.012,tint=INK);S.tube((x,y,z),(x,y+.18,z),r,r*.3,8,tint=shade);S.disc((x,y+.012,z),r*.86,6,'glow',col,down=True)
# ---- goods. All stand on y with their front to +z
LC=[(244,190,26),(226,40,34),(94,44,24),(120,184,54),(206,20,24),(24,70,150),(40,30,28),(16,140,96),(250,252,255),(252,170,188),(236,218,180),(252,152,24),(188,14,24),(18,150,80),(74,46,30),(196,226,240),(250,206,40),(206,146,76),(226,240,250),(24,96,206),(255,255,255),(242,248,250),(240,90,160),(246,240,220)]
LC=[tuple((np.array(c)/255)**1.6) for c in LC]
def pack(x,y,z,w,h,d,l,puffy=False):
    c=LC[l];S.sign(f'l{l}',(x,y+h/2,z+d/2),(1,0,0),(0,1,0),w,h);k=tuple(.72*v for v in c);t=.35 if puffy else 1
    S.quad([(x+w/2,y+h,z+d/2),(x+w/2,y,z+d/2),(x+w/2,y,z-d/2),(x+w/2,y+h,z+d/2-d*t)],'plain',k);S.quad([(x-w/2,y+h,z+d/2-d*t),(x-w/2,y,z-d/2),(x-w/2,y,z+d/2),(x-w/2,y+h,z+d/2)],'plain',k)
    flat(x-w/2,z+d/2-d*t,x+w/2,z+d/2,y+h,'plain',c)
    if S.back:S.quad([(x+w/2,y+h,z+d/2-d*t),(x+w/2,y,z-d/2),(x-w/2,y,z-d/2),(x-w/2,y+h,z+d/2-d*t)],'plain',k)
def bottle(x,y,z,r,h,c,cap=(.9,.9,.9),n=5,lab=None):
    S.tube((x,y,z),(x,y+h*.66,z),r,n=n,tint=c);S.tube((x,y+h*.66,z),(x,y+h*.88,z),r,r*.36,n,tint=c);S.tube((x,y+h*.86,z),(x,y+h,z),r*.42,n=4,tint=cap,caps='b')
    if lab:S.tube((x,y+h*.20,z),(x,y+h*.50,z),r*1.03,n=n,tint=lab)
def flask(x,y,z,r,h,c,cap):
    """A bottle on a shelf: only the three front faces."""
    p=lambda i,q,t:(x+q*np.sin((i-1.5)*.9),t,z+q*np.cos((i-1.5)*.9));n=lambda i:(np.sin((i-1.5)*.9),.15,np.cos((i-1.5)*.9));y1,y2=y+h*.66,y+h*.88
    for i in range(3):N=[n(i),n(i),n(i+1),n(i+1)];S.quad([p(i,r,y1),p(i,r,y),p(i+1,r,y),p(i+1,r,y1)],'plain',c,N=N);S.quad([p(i,r*.38,y2),p(i,r,y1),p(i+1,r,y1),p(i+1,r*.38,y2)],'plain',c,N=N)
    S.box((x-r*.4,y2,z-r*.4),(x+r*.4,y+h,z+r*.4),'plain',cap,'ZY');S.quad([p(1,r*1.02,y+h*.48),p(1,r*1.02,y+h*.2),p(2,r*1.02,y+h*.2),p(2,r*1.02,y+h*.48)],'plain',(.95,.95,.92))
def can(x,y,z,c,r=.033,h=.12):S.tube((x,y,z),(x,y+h,z),r,n=6,tint=c);S.disc((x,y+h,z),r*.94,6,tint=(.75,.76,.78))
def cup(x,y,z,c=(.95,.94,.9),r=.035,h=.09,fill=(.20,.10,.05)):S.tube((x,y,z),(x,y+h,z),r*.8,r,6,tint=c);S.disc((x,y+h*.86,z),r*.9,6,tint=fill)
def bowl(x,y,z,c=(.9,.9,.88),r=.09,fill=(.7,.2,.05)):S.tube((x,y,z),(x,y+.06,z),r*.55,r,8,tint=c);S.disc((x,y+.045,z),r*.88,8,tint=fill)
def plant(x,y,z,s=.35,c=(.9,1.,.85),n=4,seed=0):
    for k in range(n):
        with S.at((x,y+s*.55,z),rot((0,1,0),k*180/n+seed*37)):S.both([(-s*.6,s*.6,.0),(-s*.6,-s*.6,0),(s*.6,-s*.6,0),(s*.6,s*.6,0)],'leaf',c)
G=dict(snack=([0,1,2,3,22],(.15,.21),(.18,.26),.08,1),noodle=([4,5,6,7],(.13,.16),(.13,.17),.13,0),milk=([8,9,10,11],(.07,.09),(.17,.24),.07,0),soda=([12,13,14,15],(.07,.075),(.12,.12),.07,2),box=([16,17,2,22],(.15,.20),(.20,.27),.07,0),home=([18,19],(.16,.24),(.20,.28),.12,0),med=([20,21,8,18],(.07,.12),(.08,.14),.06,0),rice=([23],(.24,.26),(.28,.32),.12,0),drink=([11,12,13,15,10],(.07,.08),(.24,.27),.07,3))
def goods(x0,x1,y,z,kind,hmax=.30,gap=.012,runs=(2,5)):
    """A shelf board full of things of one family, in runs of the same product."""
    ls,ws,hs,d,sh=G[kind];x=x0
    while x<x1-.05:
        l=pick(ls);w=ws[0]+(ws[1]-ws[0])*R.random();h=min(hs[0]+(hs[1]-hs[0])*R.random(),hmax);k=int(R.integers(*runs))
        for _ in range(k):
            if x+w>x1:break
            if R.random()>.05:
                c=x+w/2;q=z-.02*R.random()
                if sh==2:can(c,y,q,LC[l])
                elif sh==3:flask(c,y,q,w*.47,h,LC[l],[(.9,.9,.9),(.8,.1,.1),(.1,.3,.7)][l%3])
                else:pack(c,y,q,w,h,d,l,sh==1)
            x+=w+gap
        x+=.03
def shelf(l,ys,dep,kinds,h=None,frame=(.82,.82,.82),back=(.72,.73,.74),price=True,top=False):
    """Shelves against z=0, boards reach to z=dep, centred on x=0. top: one can look over it, at the backs of what stands on the highest board."""
    h=h or ys[-1]+.42
    if back:wall(-l/2,ys[0]-.08,l/2,h,.012,'plain',back)
    for x in(-l/2,l/2):S.box((x-.015,KERB,0),(x+.015,h,dep*.9),'plain',frame,'XxZY')
    with small():
        for i,y in enumerate(ys):
            S.box((-l/2,y-.025,.01),(l/2,y,dep),'plain',frame,'YyZ')
            if price:wall(-l/2+.02,y-.045,l/2-.02,y+.002,dep+.004,'plain',(.96,.94,.55) if i%2 else (.95,.95,.95))
            k=kinds[i%len(kinds)]
            if callable(k):k(-l/2+.03,l/2-.03,y,dep*.52)
            elif k:
                with behind(top and i==len(ys)-1):goods(-l/2+.03,l/2-.03,y,dep-.09,k,(ys[i+1]-y-.05) if i+1<len(ys) else .30)
def gondola(x,z,l,kinds,h=1.42):
    """Double sided shelf along z."""
    S.box((x-.40,KERB,z-l/2),(x+.40,KERB+.12,z+l/2),'plain',(.30,.31,.33),'XxZzY');ys=(KERB+.16,.62,.96,1.28)
    for s in(1,-1):
        with S.at((x,0,z),rot((0,1,0),90*s)):shelf(l,ys,.36,kinds[::s],h,price=True,top=True)
    solid(x-.40,z-l/2,x+.40,z+l/2,0,h+.1)
def cooler(x,z,n,kinds,face=(.12,.45,.34),face2='drink'):
    """Upright coolers with things standing inside, open lit fronts."""
    w=n*.95;S.box((x,2.12,z),(x+w,2.44,z+.72),'plain',face,'XxYyZ');S.box((x,KERB,z),(x+w,.40,z+.72),'plain',(.14,.15,.16),'XxYZ');wall(x,.40,x+w,2.12,z+.03,'plain',(.92,.95,.97))
    for i in range(n+1):S.box((x+i*.95-.025,.40,z),(x+i*.95+.025,2.12,z+.72),'plain',(.16,.17,.18),'XxZ')
    flat(x+.04,z+.50,x+w-.04,z+.62,2.115,'glow',(.8,.95,1.),True)
    with small():
        for i in range(n):
            for j,y in enumerate((.42,.80,1.16,1.50,1.82)):
                S.box((x+i*.95+.03,y-.02,z+.03),(x+(i+1)*.95-.03,y,z+.62),'plain',(.75,.78,.80),'YZ');goods(x+i*.95+.05,x+(i+1)*.95-.05,y,z+.50,kinds[(i+j//2)%len(kinds)],.27)
            S.box((x+(i+1)*.95-.09,.95,z+.73),(x+(i+1)*.95-.06,1.5,z+.77),'plain',CHROME,'XxZ')
    solid(x,z,x+w,z+.72,0,2.4)
def counter(x0,z0,x1,z1,mat,tint,top=(.93,.90,.84),h=.98,tm='terrazzo'):
    S.box((x0,KERB,z0),(x1,h,z1),mat,tint,'XxZz');S.box((x0-.04,h,z0-.04),(x1+.04,h+.05,z1+.04),tm,top,'XxYyZz');solid(x0,z0,x1,z1,0,h+.05)
def register(x,z,turn=0,y=1.03):
    with small(),S.at((x,y,z),rot((0,1,0),turn)):
        put('drawer',0,-.012,180,.045);mark(CLERK,0,-.62,-y+KERB);S.box((-.17,0,-.16),(.17,.012,.18),'plain',INK);S.box((-.17,.08,-.16),(.17,.092,.18),'plain',INK);S.box((-.17,.012,.17),(.17,.08,.18),'plain',INK);S.box((-.17,.012,-.16),(-.158,.08,.17),'plain',INK);S.box((.158,.012,-.16),(.17,.08,.17),'plain',INK);S.bar((0,.09,-.02),(0,.22,-.06),.06,tint=DARK);b=rot((1,0,0),-18)
        with S.at((0,.30,-.03),b):S.box((-.18,-.12,-.012),(.18,.12,.012),'plain',INK);S.sign('pos',(0,0,.014),(1,0,0),(0,1,0),.33,.215)
        S.box((.24,0,-.05),(.34,.07,.12),'plain',(.2,.2,.22));S.box((.26,.07,-.03),(.32,.071,.02),'plain',(.9,.9,.9),'Y')
def screen(x,y,z,w,k,turn=0,stand=True,h=None):
    h=h or w*.6
    with small(),S.at((x,y,z),rot((0,1,0),turn)):
        S.box((-w/2,0,-.02),(w/2,h,.02),'plain',INK);S.sign(f'scr{k}',(0,h/2,.0215),(1,0,0),(0,1,0),w*.955,h*.92)
        if stand:S.box((-.03,-.14,-.05),(.03,.05,-.02),'plain',DARK,'XxZz');S.box((-.12,-.15,-.12),(.12,-.14,.06),'plain',DARK,'XxYZz')
def sofa(x,z,l,turn=0,c=(.34,.42,.40),y=None):
    with S.at((x,y or 0,z),rot((0,1,0),turn)):
        S.box((-l/2,KERB+.06,-.40),(l/2,.44,.40),'fabric',c);S.box((-l/2,.44,-.42),(l/2,.88,-.20),'fabric',tuple(.92*v for v in c))
        for q in(-l/2,l/2-.16):S.box((q,.44,-.40),(q+.16,.62,.40),'fabric',tuple(.95*v for v in c))
        n=max(1,round(l/.7));[seat(-l/2+.17+(i+.5)*(l-.34)/n,.10,.53) for i in range(n)]
        for i in range(n):a=-l/2+.17+i*(l-.34)/n;S.box((a+.01,.44,-.20),(a+(l-.34)/n-.01,.53,.39),'fabric',tuple(1.06*v for v in c),'XxYZ')
        solid(-l/2,-.42,l/2,.40,0,.5,SOFT)
def lamp(x,z,side_,y=KERB):
    c=(.13,.16,.17);S.box((x-.16,y,z-.16),(x+.16,y+.28,z+.16),'concrete',(1,1,1),'XxYZz');S.tube((x,y+.28,z),(x,4.9,z),.065,.045,7,tint=c);p=[A(x,4.9,z),A(x,5.15,z+side_*.25),A(x,5.24,z+side_*.7),A(x,5.24,z+side_*1.25)]
    for a,b in zip(p,p[1:]):S.bar(a,b,.06,tint=c,caps=True)
    e=z+side_*1.25;S.box((x-.13,5.16,e-.34),(x+.13,5.27,e+.28),'plain',c);flat(x-.10,e-.28,x+.10,e+.22,5.155,'glow',(1,.85,.6),True)
    with small():S.box((x-.2,2.9,z-.012),(x+.2,3.7,z+.012),'fabric',pick([(.75,.20,.16),(.14,.36,.36),(.80,.56,.14)]),'ZzXx')
    solid(x-.16,z-.16,x+.16,z+.16,0,4.6,cam=0)
BARK=(.27,.32,.40)                                                              # as in town.py, which finds the trunks by it
def tree(x,z,h=6.,r=2.2,seed=0,grate=True,hue=0,y=KERB):
    """Trunk, limbs and a crown of round lumps: each has a dark closed heart, so that no sky shows through, and sprays of leaves that lie on it like tiles."""
    q=np.random.default_rng(seed);T=[(1.,1.,1.),(1.12,1.10,.80),(1.55,1.22,.30),(.78,.92,.95)][hue];wood=lambda a,b,r0,r1,n:S.tube(a,b,r0,r1,n,'planks',BARK)
    if grate:S.box((x-.62,y,z-.62),(x+.62,y+.02,z+.62),'plain',(.10,.075,.055),'Y');[S.box((x+a,y,z+b),(x+c,y+.05,z+d),'concrete',(.95,.93,.9),'XxYZz') for a,b,c,d in((-.68,-.68,.68,-.60),(-.68,.60,.68,.68),(-.68,-.6,-.6,.6),(.6,-.6,.68,.6))]
    p=A(x,y,z);d=unit((.10*(q.random()-.5),1,.10*(q.random()-.5)));b=h-r*1.45;rad=.055+.017*h
    wood(p,p+d*.30,rad*1.7,rad*1.12,8);p=p+d*.30
    for i in range(3):e=p+d*(b-.30)/3;wood(p,e,rad*(1.12-.12*i),rad*(1.-.12*i),8);p=e;d=unit(d+A(.14*(q.random()-.5),0,.14*(q.random()-.5)))
    C=A(x,y+h-r*.78,z)+A(p[0]-x,0,p[2]-z)*.6;turn=q.random()*6.28;m=5 if r<1.9 else 6;L=[(C-A(0,.06*r,0),r*.60)]      # the lumps: heart, a ring, one or two on top
    for i in range(m):a=turn+i*2*np.pi/m+.35*(q.random()-.5);k=q.uniform(.40,.50);L.append((C+A(np.sin(a)*(.985-k)*r,r*(q.uniform(-.30,-.10) if i%2 else q.uniform(-.06,.16)),np.cos(a)*(.985-k)*r),k*r))
    for i in range(2 if r>2.1 else 1):a=turn+1.+i*3.1;L.append((C+A(np.sin(a)*.20*r,r*(.40-.10*i),np.cos(a)*.20*r),r*(.46-.05*i)))
    for c,l in L[1:m+1]:s=p-A(0,(.05+.45*q.random())*b*.25,0);e=s+(c-s)*.55+A(0,.06*r,0);wood(s,e,rad*.52,rad*.32,5);wood(e,c,rad*.32,rad*.14,4)
    wood(p,C,rad*.76,rad*.35,6);lo=min(c[1]-l for c,l in L);hi=max(c[1]+l for c,l in L)
    hid=lambda g,k,f:any(np.linalg.norm(g-c)<l*f for j,(c,l) in enumerate(L) if j!=k)
    tone=lambda g:(.42+.58*np.clip((g[1]-lo)/(hi-lo),0,1)**.8)*(.62+.38*np.clip(np.linalg.norm((g-C)*A(1,1.2,1))/r,0,1)**2)
    for k,(c,l) in enumerate(L):
        R_=l*.80;P=lambda i,j:c+R_*A(np.sin(i*np.pi/3+k)*np.cos(j),np.sin(j)*.92,np.cos(i*np.pi/3+k)*np.cos(j))
        for u,v in((-1.5,-.62),(-.62,.30),(.30,1.5)):                              # the heart: a coarse ball
            for i in range(6):
                g=[P(i,v),P(i,u),P(i+1,u),P(i+1,v)];w=sum(g)/4
                if all(hid(o,k,.84) for o in g):continue
                t=tone(w)*.80;S.quad(g,'plain',(t*T[0]*.155,t*T[1]*.235,t*T[2]*.055),N=[unit(o-c) for o in g])
        n=max(14,round(24*(l/(.5*r))**2*(1.25 if r>2.6 else 1.)))
        for i in range(n):
            y_=1-2*(i+.5)/n;a=i*2.39996+k;v=A(np.sqrt(1-y_*y_)*np.cos(a),y_,np.sqrt(1-y_*y_)*np.sin(a));o_=c+v*l*q.uniform(.90,1.)*A(1,.94,1)
            if hid(o_,k,.80):continue
            nn=unit(v+.55*(q.random(3)-.5)+A(0,.10,0));u=unit(np.cross((0,1,0),nn)+1e-3);w=np.cross(nn,u);t=q.random()*6.28;u,w=u*np.cos(t)+w*np.sin(t),w*np.cos(t)-u*np.sin(t);s=l*q.uniform(.54,.66)+.05
            g=[o_-u*s+w*s,o_-u*s-w*s,o_+u*s-w*s,o_+u*s+w*s];N=[unit(.45*unit(e-C+A(0,.25*r,0))+.55*unit(e-c)) for e in g];e=tone(o_)*q.uniform(.88,1.10);j=(q.random()-.5)*.14
            S.quad(g,'leaf',(e*T[0]*(1+j),e*T[1],e*T[2]*(1-j)),N=N,uv=[(0,1),(0,0),(1,0),(1,1)])
    solid(x-.18,z-.18,x+.18,z+.18,0,b,WOOD_,cam=0)
def bush(x0,z0,x1,z1,y,h=.55,seed=0,c=(.9,1.,.85)):
    q=np.random.default_rng(abs(int(seed)));n=max(2,round((x1-x0)/.42));m=max(1,round((z1-z0)/.45))
    for i in range(n):
        for j in range(m):
            p=A(x0+(i+.5)*(x1-x0)/n,y+h*.5,z0+(j+.5)*(z1-z0)/m)+A(.12,.08,.12)*(q.random(3)-.5)
            for k in range(2):
                a=q.random()*3.14+k*1.57;u=A(np.cos(a),0,np.sin(a));t=h*.72;g=.8+.35*q.random();S.both([p-u*t+A(0,t,0),p-u*t-A(0,t,0),p+u*t-A(0,t,0),p+u*t+A(0,t,0)],'leaf',tuple(g*v for v in c),N=[unit((0,1,.25))]*4,uv=[(0,1),(0,0),(1,0),(1,1)])
