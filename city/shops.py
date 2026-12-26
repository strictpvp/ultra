"""The inside of every shop. f(w,d): the room is x 0..w, z -d..0, floor at KERB, ceiling at TOP; the way in is at x=S.door."""
from core import *
import cars
SHOP={}
def shop(*names,**o):
    def f(g):
        for n in names:SHOP[n]=(g,o)
        return g
    return f
LOOK=dict(wall=('plain',(.92,.91,.88)),floor=('terrazzo',(1,1,1)),lamps='panel',front='glass',snd=STONE)
def lights(w,d,kind,n=None):
    xs=[w*(i+.5)/max(2,round(w/3.4)) for i in range(max(2,round(w/3.4)))]
    for x in xs:
        for z in(-1.9,-4.9,-7.6):
            if z<-d+.8:continue
            if kind=='panel':panel(x,z)
            elif kind=='warm':pendant(x,z,2.25)
            elif kind=='neon':S.box((x-.6,TOP-.05,z-.03),(x+.6,TOP-.02,z+.03),'glow',pick([(.30,.75,1.),(.95,.30,.85),(.45,.40,1.)]),'yXxZz')
            elif kind=='spot':
                S.box((x-.5,TOP-.06,z-.02),(x+.5,TOP-.03,z+.02),'plain',INK,'XxZzy')
                for a in(-.35,.35):S.tube((x+a,TOP-.20,z),(x+a,TOP-.05,z),.05,n=6,tint=INK);S.disc((x+a,TOP-.198,z),.045,6,'glow',(1,.88,.7),down=True)
def books(x0,x1,y,z,h=.27):
    x=x0
    while x<x1-.03:
        t=.044+.050*R.random();g=h*(.72+.28*R.random());c=pick([(.55,.12,.10),(.12,.26,.42),(.75,.62,.36),(.16,.34,.22),(.85,.82,.74),(.28,.16,.30),(.70,.36,.14),(.10,.10,.12)])
        if R.random()<.93:S.box((x,y,z-.09),(x+t,y+g,z+.07),'plain',c,'ZY' if y<1.4 else 'Z')
        x+=t+.002
def picture(n,x,y,z,w):S.box((x-w/2-.03,y-w*.75-.03,z),(x+w/2+.03,y+w*.75+.03,z+.02),'wood',(.4,.3,.22),'XxYyZ');S.sign(n,(x,y,z+.024),(1,0,0),(0,1,0),w)
def plants(*l):[put('pot',a,b,30*i) for i,(a,b) in enumerate(l)]
def back(d):return S.at((0,0,-d))
def left():return S.at((0,0,0),rot((0,1,0),90))                                # local +z looks to +x: x' = -z
def right(w):return S.at((w,0,0),rot((0,1,0),-90))                             # local +z looks to -x: x' = z
def lcase(z,l,ys,dep,k,**o):
    with left(),S.at((-z,0,0)):shelf(l,ys,dep,k,**o);solid(-l/2,0,l/2,dep,0,ys[-1]+.4)
def rcase(w,z,l,ys,dep,k,**o):
    with right(w),S.at((z,0,0)):shelf(l,ys,dep,k,**o);solid(-l/2,0,l/2,dep,0,ys[-1]+.4)
def bcase(d,x,l,ys,dep,k,**o):
    with S.at((x,0,-d)):shelf(l,ys,dep,k,**o);solid(-l/2,0,l/2,dep,0,ys[-1]+.4)
Y5=(.24,.62,.98,1.34,1.70)
@shop('mart','mart2','mart3',wall=('plain',(.93,.94,.93)),icon='shop',boxes=1)
def mart(w,d):
    n=int((w-4.2)//2.05)
    for i in range(n):gondola(1.75+i*2.05,-d/2-.35,d-4.6,[pick(['snack','noodle','box']),pick(['noodle','home','snack']),pick(['box','rice','home']),pick(['snack','home'])]);mark(GUEST,1.75+i*2.05-1.0,-d/2-.4+.9*(i%3-1),KERB,90)
    m=int((w-2.6)//.95);cooler(.3,-d,m,['drink','milk','soda','drink'],pick([(.12,.45,.34),(.40,.22,.62),(.85,.40,.10)]))
    x=w-1.75;counter(x,-4.6,x+.65,-1.7,'plain',(.90,.90,.90));register(x+.3,-2.6,-90);register(x+.3,-3.7,-90);rcase(w,-3.1,3.,(.95,1.35,1.75),.3,['soda','med','soda'])
    with small(),S.at((x-.02,0,-2.1),rot((0,1,0),-90)):
        for y in(.35,.62):S.box((-.35,y-.02,0),(.35,y,.18),'plain',(.8,.8,.8));goods(-.33,.33,y,.12,'snack',.2)
    S.box((w-1.6,KERB,-6.7),(w-.3,.95,-6.),'plain',(.85,.86,.87),'XxZzY');solid(w-1.6,-6.7,w-.3,-6.,0,1.4)
    with small():
        S.box((w-1.5,.95,-6.6),(w-.95,1.38,-6.1),'plain',(.16,.16,.17));wall(w-1.45,1.0,w-1.1,1.33,-6.095,'glass')
        for i in range(4):can(w-.80+.1*i,.95,-6.3,(.95,.94,.9),.045,.13)
    if S.boxes:put('crate',w*.25,.9,8,KERB);put('crate',w*.25+.7,.95,-6);put('bottles',w*.55,.8,12);put('bottles',w*.55,.82,5,KERB+.33)
    put('basket',1.0,-1.1,10);put('basket',1.02,-1.08,30,KERB+.27);put('sign_sale',w*.42,1.2,-14);put('carton',w-2.6,-d+1.3,20)
@shop('cafe','cafe2','cafe3',wall=('stucco',(.93,.88,.80)),floor=('planks',(1,.96,.92)),lamps='warm',icon='cup',snd=WOOD_)
def cafe(w,d):
    x0=w*.52;counter(x0,-d+2.0,w-.7,-d+2.65,'planks',(.55,.42,.36));wall(x0,1.5,w-.3,2.7,-d+.02,'plain',(.12,.13,.12));k=int((w-.4-x0)//.85)
    for i in range(k):S.sign('menu',(x0+.5+i*.85,2.1,-d+.035),(1,0,0),(0,1,0),.72)
    S.box((x0+.2,KERB,-d+.02),(w-.3,.95,-d+.55),'planks',(.6,.5,.42),'XxYZ');solid(x0+.2,-d,w-.3,-d+.55,0,1.4);register(x0+.45,-d+2.3,0)
    with small():
        x=x0+.7;S.box((x,.95,-d+.1),(x+.75,1.38,-d+.48),'plain',(.80,.81,.83));S.box((x+.08,1.02,-d+.48),(x+.67,1.06,-d+.62),'plain',DARK);[S.tube((x+.2+a,1.17,-d+.50),(x+.2+a,1.12,-d+.62),.03,n=5,tint=INK) for a in(0,.35)];[cup(x+.1+.11*i,1.38,-d+.3,r=.04) for i in range(6)]
        for i in range(4):S.tube((x+1.05+.2*i,.95,-d+.3),(x+1.05+.2*i,1.25,-d+.3),.06,n=6,tint=(.55,.40,.26));S.tube((x+1.05+.2*i,1.25,-d+.3),(x+1.05+.2*i,1.29,-d+.3),.065,n=6,tint=INK,caps='b')
        a,b=x0+1.4,w-.9;S.box((a,1.03,-d+2.05),(b,1.06,-d+2.6),'wood');S.box((a,1.40,-d+2.05),(b,1.43,-d+2.6),'wood')
        for q in(a,b):S.box((q-.015,1.03,-d+2.05),(q+.015,1.42,-d+2.6),'plain',(.2,.18,.16),'XxZz')
        for i in range(int((b-a)/.2)-1):q=a+.18+i*.2;S.tube((q,1.06,-d+2.35),(q,1.06+.05+.03*(i%3),-d+2.35),.07,.045,6,tint=pick([(.70,.42,.16),(.55,.28,.10),(.86,.66,.36),(.30,.16,.10)]),caps='b')
    S.box((.0,KERB,-d+.05),(x0-.6,.5,-d+.6),'planks',(.72,.60,.5),'XYZ');S.box((0,.5,-d+.02),(x0-.6,1.1,-d+.15),'fabric',(.24,.42,.38),'XYZ');solid(0,-d,x0-.6,-d+.6,0,.5,SOFT)
    for a in np.arange(.9,x0-1.,1.7):put('table_round',a,-d+1.35);put('chair_wood',a,-d+2.15,175)
    for i,a in enumerate(np.arange(1.4,w-1.2,2.5)):
        if abs(a-S.door)<1.3:continue
        put('table_round',a,-2.1-.5*(i%2));put('chair_wood',a-.72,-2.05-.5*(i%2),95);put('chair_wood',a+.72,-2.15-.5*(i%2),-88)
    for i,a in enumerate(np.arange(1.9,w-1.2,2.7)):put('table_sq',a,-4.15);put('chair_wood',a-.75,-4.1,92);put('chair_wood',a+.75,-4.2,-90)
    picture('poster3',1.2,1.9,-d+.02,.7);picture('poster1',2.4,1.9,-d+.02,.7);plants((w-.5,-1.1));S.out=[('table_round',.25),('parasol',.25),('chair_steel',.25),('sign_menu',.75)]
@shop('bunsik','bunsik2',wall=('tiles',(1,.98,.92)),floor=('terrazzo',(.92,.90,.88)),icon='food')
def bunsik(w,d):
    x=.5 if S.door>w/2 else w-4.1;counter(x,-1.45,x+3.6,-.65,'plain',(.80,.20,.14),h=.90)
    with small():
        for i,c in enumerate(((.78,.12,.04),(.86,.56,.20),(.30,.14,.10))):
            a=x+.15+i*1.15;S.box((a,.95,-1.38),(a+1.0,1.03,-.72),'plain',CHROME,'XxYyZz');flat(a+.05,-1.33,a+.95,-.77,1.032,'plain',c)
            for k in range(14):
                u,v=a+.12+.76*R.random(),-1.26+.42*R.random()
                if i==0:S.tube((u,1.045,v),(u+.10*np.sin(k),1.05,v+.10*np.cos(k)),.018,n=4,tint=(.90,.26,.10),caps='ab')
                elif i==1:S.box((u-.05,1.03,v-.03),(u+.05,1.07,v+.03),'plain',(.88,.62,.22),'XxYZz')
                else:S.tube((u-.03,1.05,v),(u+.03,1.05,v),.024,n=5,tint=(.20,.09,.06),caps='ab')
    a0,a1=(.4,w*.55) if x>w/2 else (w*.45,w-.4);S.box((a0,KERB,-d+.02),(a1,.92,-d+.65),'plain',(.75,.76,.77),'XxYZ');solid(a0,-d,a1,-d+.65,0,1.3);S.box((a0,1.9,-d+.02),(a1,2.3,-d+.60),'plain',CHROME,'XxZy')
    with small():
        for i in range(int((a1-a0)//.62)):a=a0+.35+i*.62;S.tube((a,.94,-d+.32),(a,1.20,-d+.32),.17,n=8,tint=CHROME);S.disc((a,1.17,-d+.32),.16,8,tint=pick([(.55,.30,.12),(.75,.18,.06),(.80,.72,.5)]));S.bar((a-.25,1.12,-d+.32),(a+.25,1.12,-d+.32),.02,tint=DARK)
    S.sign('menu2',((a1+.9) if a1<w*.7 else (a0-.9),2.,-d+.02),(1,0,0),(0,1,0),.9);picture('poster1',a0-.9 if a1>w*.7 else a1+1.9,2.,-d+.02,.6) if w>9 else None
    for i,(a,b) in enumerate(((w*.30,-3.3),(w*.70,-3.4),(w*.30,-5.6),(w*.70,-5.7))):
        if b>-d+1.6:put('table_sq',a,b);put('stool',a-.3,b+.72);put('stool',a+.3,b-.70);put('stool',a+.78,b+.1)
    S.out=[('banner',.85),('stool',.6),('stool',.7)]
@shop('noodle',wall=('stucco',(.95,.88,.74)),floor=('planks',(.9,.8,.72)),lamps='warm',icon='food',snd=WOOD_)
def noodle(w,d):
    counter(.5,-d+1.7,w*.62,-d+2.3,'planks',(.62,.46,.34));S.box((.3,KERB,-d+.02),(w*.62,.92,-d+.62),'plain',CHROME,'XYZ');solid(.3,-d,w*.62,-d+.62,0,1.3);S.box((.3,1.95,-d+.02),(w*.62,2.4,-d+.8),'plain',(.70,.71,.73),'XyZ')
    with small():
        for i in range(4):
            a=.9+i*.9
            if a>w*.6:break
            S.tube((a,.93,-d+.33),(a,1.28,-d+.33),.21,n=9,tint=CHROME);S.disc((a,1.24,-d+.33),.2,9,tint=(.88,.80,.62))
        for i in range(7):a=.8+i*.62;a<w*.6 and bowl(a,1.03,-d+2.,(.18,.20,.22),.11,(.82,.62,.32))
    for i,a in enumerate(np.arange(1.5,w-1.,2.3)):
        for b in(-2.0,-4.3):
            if b>-d+3.3 and not(abs(a-S.door)<1. and b>-2.5):put('table_sq',a,b,0);put('chair_wood',a-.3,b+.72,180);put('chair_wood',a+.3,b-.72,0)
    S.sign('menu2',(w*.80,2.,-d+.02),(1,0,0),(0,1,0),.9);plants((w-.6,-d+.7));S.out=[('sign_menu',.8),('pot',.12)]
@shop('bbq',wall=('brick',(.72,.62,.58)),floor=('concrete',(.8,.78,.76)),lamps='warm',icon='food')
def bbq(w,d):
    for i,a in enumerate(np.arange(1.7,w-1.,2.6)):
        for b in(-2.3,-5.2):
            if b<-d+1.9:continue
            S.tube((a,KERB,b),(a,.72,b),.30,.34,10,'plain',(.42,.43,.45));S.tube((a,.72,b),(a,.77,b),.58,.58,14,'plain',CHROME,caps='ab');solid(a-.42,b-.42,a+.42,b+.42,0,.77)
            with small():
                S.tube((a,.77,b),(a,.80,b),.20,n=10,tint=INK);S.disc((a,.79,b),.19,10,'glow',(.75,.16,.03))
                for k in range(-3,4):S.bar((a+k*.05,.803,b-.18),(a+k*.05,.803,b+.18),.010,tint=(.45,.45,.46))
                for k in range(5):u=k*1.3;S.box((a+.10*np.sin(u)-.04,.806,b+.10*np.cos(u)-.025),(a+.10*np.sin(u)+.04,.825,b+.10*np.cos(u)+.025),'plain',(.48,.18,.10),'XxYZz')
                for k in range(4):u=k*1.57+.6;bowl(a+.42*np.sin(u),.77,b+.42*np.cos(u),r=.06,fill=pick([(.75,.12,.05),(.4,.6,.2),(.9,.88,.8)]))
                bottle(a+.33,.77,b-.05,.032,.22,(.10,.36,.16),(.2,.5,.3))
            S.tube((a,1.75,b),(a,TOP,b),.07,n=8,tint=(.74,.75,.77));S.tube((a,1.62,b),(a,1.78,b),.19,.07,8,tint=(.74,.75,.77))
            for k in range(4):u=k*1.57+.78;put('stool',a+.95*np.sin(u),b+.95*np.cos(u))
    counter(w-3.2,-d+.9,w-.4,-d+1.5,'brick',(.8,.7,.66));register(w-2.6,-d+1.2);S.sign('menu3',(w-1.6,2.,-d+.02),(1,0,0),(0,1,0),1.);bcase(d,2.2,3.2,(.5,.95,1.4),.4,['drink','drink','soda']);S.out=[('gas',.1),('gas',.14),('stool',.8),('bottles',.3)]
@shop('chicken','chicken2',wall=('tiles',(1,.96,.86)),floor=('terrazzo',(.96,.90,.82)),icon='food')
def chicken(w,d):
    z=-d+2.5;counter(.4,z,w*.62,z+.65,'plain',(.85,.55,.12),top=(.92,.92,.9));register(w*.62-.6,z+.3);n=max(3,int((w*.62-.6)//.85));S.box((.3,1.95,-d+.02),(.3+n*.85,2.45,-d+.95),'plain',CHROME,'XxyZ');solid(.3,-d,.3+n*.85,-d+.85,0,1.2)
    for i in range(n):                                                          # fryers: vat with oil, two baskets, dials
        a=.32+i*.85;S.box((a,KERB,-d+.02),(a+.81,.95,-d+.80),'plain',(.80,.81,.83),'XxZ');S.box((a,.95,-d+.02),(a+.81,1.25,-d+.12),'plain',CHROME,'XxYZ')
        with small():
            for x0,z0,x1,z1 in((a,-d+.12,a+.06,-d+.80),(a+.75,-d+.12,a+.81,-d+.80),(a+.06,-d+.12,a+.75,-d+.18),(a+.06,-d+.72,a+.75,-d+.80),(a+.385,-d+.18,a+.425,-d+.72)):S.box((x0,.80,z0),(x1,.952,z1),'plain',CHROME,'XxYZz')
            flat(a+.06,-d+.18,a+.75,-d+.72,.90,'plain',(.80,.46,.06))
            for k in(0,1):
                b=a+.07+k*.37;up=.0 if (i+k)%2 else .16;y=.86+up
                for s0,s1 in(((b,-d+.24),(b+.30,-d+.24)),((b,-d+.62),(b+.30,-d+.62)),((b,-d+.24),(b,-d+.62)),((b+.30,-d+.24),(b+.30,-d+.62))):S.bar((s0[0],y+.12,s0[1]),(s1[0],y+.12,s1[1]),.012,tint=(.5,.5,.52))
                for q in range(5):S.bar((b+.06*q+.03,y+.10,-d+.24),(b+.06*q+.03,y+.02,-d+.62),.005,tint=(.55,.55,.57))
                S.bar((b+.15,y+.12,-d+.62),(b+.15,y+.17,-d+.92),.026,tint=INK)
                for q in range(6):u,v=b+.05+.2*R.random(),-d+.30+.24*R.random();S.tube((u,y+.07,v),(u+.05,y+.10,v+.03),.034,.022,5,tint=pick([(.78,.44,.12),(.66,.32,.08),(.85,.55,.20)]),caps='ab')
                S.tube((a+.22+k*.36,.55,-d+.80),(a+.22+k*.36,.55,-d+.83),.035,n=6,tint=INK,caps='b')
            wall(a+.30,.68,a+.52,.76,-d+.803,'glow',(.9,.12,.05))
    with small():
        for i in range(4):
            a=.7+i*.75
            if a<w*.62-1.2:
                S.box((a-.2,1.03,z+.15),(a+.2,1.10,z+.45),'plain',(.92,.90,.84) if i%2 else (.86,.20,.12),'XxYZz')
                for q in range(6):u,v=a-.14+.28*R.random(),z+.20+.2*R.random();S.tube((u,1.12,v),(u+.07,1.15,v+.02),.036,.024,5,tint=pick([(.78,.44,.12),(.66,.30,.08),(.70,.16,.05)]),caps='ab')
    a=w-1.3;S.box((a,KERB,-d+.1),(a+1.,2.1,-d+.8),'plain',(.16,.17,.18),'XxYZ');solid(a,-d,a+1.,-d+.8,0,2.1)
    with small():wall(a+.08,.4,a+.92,1.95,-d+.803,'plain',(.75,.82,.86));[goods(a+.1,a+.9,y,-d+.86,'drink',.3) for y in(.45,.85,1.25,1.6)]
    S.sign('menu3',(w*.74,2.,-d+.02),(1,0,0),(0,1,0),.9)
    for i,x in enumerate(np.arange(1.4,w-.9,2.3)):
        if abs(x-S.door)>1.1:put('table_sq',x,-2.0,4);put('stool',x-.35,-1.3);put('stool',x+.35,-2.7);put('stool',x+.8,-1.9)
    S.out=[('table_sq',.22),('stool',.12),('stool',.32),('banner',.85),('scooter',.65)]
@shop('bakery',wall=('stucco',(1,.95,.86)),floor=('wood',(.92,.86,.80)),lamps='warm',icon='cup',snd=WOOD_)
def bakery(w,d):
    def loaf(x0,x1,y,z):
        k=int(R.integers(0,4));q=x0+.1
        while q<x1-.05:
            c=pick([(.70,.42,.16),(.82,.58,.28),(.56,.30,.12)])
            if k==0:S.tube((q,y+.05,z-.12),(q,y+.05,z+.12),.05,.045,6,tint=c,caps='ab');q+=.13
            elif k==1:S.tube((q,y,z),(q,y+.07,z),.075,.045,7,tint=c,caps='b');q+=.18
            elif k==2:S.box((q-.07,y,z-.12),(q+.07,y+.09,z+.10),'plain',c,'XxYZ');S.tube((q-.07,y+.09,z),(q+.07,y+.09,z),.05,n=6,tint=c,caps='ab');q+=.19
            else:S.tube((q,y,z),(q,y+.05,z),.07,.06,8,tint=(.86,.66,.36));S.disc((q,y+.052,z),.055,8,tint=pick([(.90,.30,.36),(.32,.16,.08),(.98,.95,.86)]));q+=.17
    for i,x in enumerate((w*.30,w*.62)):
        S.box((x-.9,KERB,-4.4),(x+.9,.62,-3.),'planks',(.86,.70,.54),'XxYZz');solid(x-.9,-4.4,x+.9,-3.,0,1.0);S.box((x-.7,.62,-4.05),(x+.7,.92,-3.35),'planks',(.9,.74,.58),'XxYZz')
        with small():loaf(x-.8,x+.8,.62,-3.17);loaf(x-.8,x+.8,.62,-4.22);loaf(x-.62,x+.62,.92,-3.55);loaf(x-.62,x+.62,.92,-3.85)
    lcase(-4.2,3.6,(.5,.85,1.2,1.55),.42,[loaf],frame=(.60,.42,.28),back=(.86,.70,.52),price=False);x=w-2.;counter(x,-d+1.9,w-.4,-d+2.5,'planks',(.80,.64,.50));register(x+.4,-d+2.2)
    a,b=w*.25,w-2.4;S.box((a,KERB,-d+1.9),(b,.80,-d+2.5),'plain',(.95,.93,.88),'XxZz');solid(a,-d+1.9,b,-d+2.5,0,1.2);S.box((a,1.25,-d+1.9),(b,1.29,-d+2.45),'plain',(.8,.78,.74));S.box((a,.80,-d+1.9),(a+.03,1.25,-d+2.45),'plain',(.7,.7,.7));S.box((b-.03,.80,-d+1.9),(b,1.25,-d+2.45),'plain',(.7,.7,.7));flat(a,-d+1.9,b,-d+2.5,.80,'plain',(.98,.97,.94))
    with small():
        for i in range(int((b-a)//.34)):                                         # cakes
            q=a+.22+i*.34;c=pick([(.98,.95,.90),(.36,.18,.10),(.96,.62,.68),(.60,.78,.42)]);S.tube((q,.80,-d+2.2),(q,.92,-d+2.2),.125,n=10,tint=c,caps='b')
            for k in range(5):t=k*1.257;S.tube((q+.08*np.sin(t),.92,-d+2.2+.08*np.cos(t)),(q+.08*np.sin(t),.955,-d+2.2+.08*np.cos(t)),.02,.008,4,tint=(.85,.08,.10))
    S.box((.5,KERB,-d+.02),(2.3,2.0,-d+.8),'plain',(.70,.71,.73),'XxYZ');solid(.5,-d,2.3,-d+.8,0,2.);[wall(.7,.4+i*.52,2.1,.78+i*.52,-d+.804,'glow',(.60,.28,.08)) for i in range(3)];S.out=[('sign_menu',.75),('pot',.12),('pot',.9)]
@shop('bar',wall=('planks',(.52,.40,.34)),floor=('planks',(.7,.58,.5)),lamps='warm',icon='cup',snd=WOOD_)
def bar(w,d):
    counter(.8,-d+1.9,w-1.6,-d+2.5,'planks',(.40,.28,.22),top=(.42,.30,.24),h=1.02,tm='wood');bcase(d,w/2-.4,w-2.6,(.95,1.35,1.75,2.15),.34,['drink'],frame=(.34,.22,.16),back=(.30,.20,.15),price=False);S.box((.9,KERB,-d+.02),(w-1.7,.9,-d+.5),'planks',(.40,.28,.22),'XxYZ')
    with small():
        for i in range(4):a=1.8+i*.28;S.tube((a,1.07,-d+2.1),(a,1.42,-d+2.1),.025,n=6,tint=CHROME);S.bar((a,1.36,-d+2.1),(a,1.32,-d+2.24),.025,tint=CHROME);S.tube((a,1.42,-d+2.1),(a,1.56,-d+2.1),.02,.03,5,tint=pick([(.8,.2,.1),(.9,.7,.2),(.1,.3,.2)]),caps='b')
        for i in range(int((w-4)//.7)):cup(3.1+i*.7,1.07,-d+2.25,(.90,.62,.16),.042,.15,(.98,.95,.85))
    for a in np.arange(1.2,w-1.7,.75):put('stool_bar',a,-d+3.0)
    for i,a in enumerate(np.arange(1.5,w-1.,2.7)):
        if abs(a-S.door)>1.1:put('table_round',a,-2.);put('chair_wood',a-.7,-2.,95);put('chair_wood',a+.7,-2.05,-90)
    screen(w-.35,1.9,-4.,1.2,4,-90,False);picture('poster2',w*.2,1.0,-.0-d+.02,.01) if 0 else None;S.tube((w-.9,KERB,-d+.9),(w-.9,.95,-d+.9),.30,.30,10,'planks',(.62,.44,.30),caps='b');solid(w-1.2,-d+.6,w-.6,-d+1.2,0,.95);S.out=[('sign_menu',.8),('bottles',.2),('stool_bar',.3)]
@shop('fish',wall=('tiles',(.86,.95,1.)),floor=('concrete',(.9,.94,.98)),icon='food')
def fish(w,d):
    def tank(a,z,l,hh=1.3):
        S.box((a,KERB,z-.35),(a+l,.60,z+.35),'plain',(.70,.72,.75),'XxZz');S.box((a+.03,.6,z-.31),(a+l-.03,.62,z+.31),'plain',(.10,.30,.42),'Y');wall(a,.6,a+l,hh,z-.30,'plain',(.10,.42,.58))
        for x0,x1,z0,z1 in((a,a+.03,z-.35,z-.32),(a+l-.03,a+l,z-.35,z-.32),(a,a+.03,z+.32,z+.35),(a+l-.03,a+l,z+.32,z+.35)):S.box((x0,.6,z0),(x1,hh+.02,z1),'plain',CHROME,'XxZz')
        S.box((a,hh,z-.35),(a+l,hh+.04,z-.30),'plain',CHROME);S.box((a,hh,z+.30),(a+l,hh+.04,z+.35),'plain',CHROME);solid(a,z-.35,a+l,z+.35,0,hh)
        with small():
            for k in range(int(l*5)):
                x,y,q=a+.2+(l-.4)*R.random(),.72+(hh-.9)*R.random(),z-.2+.4*R.random();t=R.random()*360;c=pick([(.55,.58,.60),(.70,.42,.34),(.32,.36,.34)])
                with S.at((x,y,q),rot((0,1,0),t)):S.tube((-.12,0,0),(.0,0,0),.012,.045,5,tint=c);S.tube((0,0,0),(.13,0,0),.045,.012,5,tint=c);S.both([(-.12,.05,0),(-.12,-.05,0),(-.19,-.06,0),(-.19,.06,0)],'plain',c)
    x=.4 if S.door>w/2 else w-4.2;tank(x,-.9,1.8);tank(x+1.95,-.9,1.8);tank(w*.3,-d+.4,2.2,1.5)
    counter(w*.6,-d+1.6,w-.4,-d+2.2,'tiles',(.7,.85,.95));register(w-.9,-d+1.9);S.sign('menu3',(w*.76,2.,-d+.02),(1,0,0),(0,1,0),.9);[put('table_sq',a,b) or put('stool',a-.35,b+.7) or put('stool',a+.35,b-.7) or put('stool',a+.8,b) for a in(w*.28,w*.68) for b in(-2.9,-5.1) if b>-d+2.9];S.out=[('crate_ice',.55),('crate_ice',.63),('bucket',.9)]
def desk_pc(x,z,turn,k,chair=True):
    """One seat of a PC bang: desk, monitor, keyboard, mouse, headset, tower."""
    with S.at((x,0,z),rot((0,1,0),turn)):
        S.box((-.55,.70,-.36),(.55,.74,.36),'plain',(.10,.10,.12),'XxYyZz');S.box((-.55,KERB,-.36),(-.52,1.18,.30),'plain',(.14,.14,.17),'XxYZz');S.box((-.52,KERB,-.36),(.55,1.18,-.33),'plain',(.14,.14,.17),'Zz')
        screen(0,.90,-.20,.68,k,0)
        with small():
            flat(-.42,.0,.36,.32,.743,'plain',(.05,.05,.07));S.box((-.36,.745,.06),(.10,.77,.22),'plain',(.06,.06,.08),'XxZ');S.quad([(-.36,.771,.06),(-.36,.771,.22),(.10,.771,.22),(.10,.771,.06)],'sign',uv=signuv('key'));S.box((.20,.745,.08),(.265,.775,.19),'plain',(.75,.15,.35) if k%2 else (.1,.5,.7))
            S.box((.30,KERB,-.30),(.50,.60,.22),'plain',(.07,.07,.08),'XxYZ');wall(.33,.2,.47,.52,.222,'glow',pick([(.1,.5,.9),(.7,.1,.7),(.1,.7,.4)]))
            S.bar((.42,1.02,-.26),(.42,1.02,-.16),.02,tint=INK);S.box((.36,.84,-.22),(.48,1.02,-.15),'plain',(.10,.10,.11),'XxYZ')
            if R.random()<.5:cup(-.44,.74,-.05,LC[int(R.integers(0,16))],.036,.13)
        solid(-.55,-.36,.55,.36,0,1.18)
        if chair:put('chair_game',0,.72,180+20*(R.random()-.5))
def signuv(n):x,y,a,b=SPOS[n];e=.5;return A((x+e,y+e),(x+e,y+b-e),(x+a-e,y+b-e),(x+a-e,y+e))/128.
@shop('pc','pc2',wall=('plain',(.16,.15,.22)),floor=('plain',(.13,.13,.16)),lamps='neon',icon='game')
def pc(w,d):
    k=0;zz=[z for z in np.arange(-2.6,-d+.9,-2.35)]
    for z in zz:                                                                # rows back to back, a walk along the left wall
        for x in np.arange(1.95,w-.7,1.12):
            if not(z>-3 and abs(x-S.door)<1.0) and not(x>w-3.3 and z<-d+3.4):desk_pc(x,z+.37,0,k%5) if z>-d+2. or 1 else 0;k+=1
            if z-1.1>-d+1.0 and not(x>w-3.3 and z<-d+4.):desk_pc(x,z-.37,180,(k*3+1)%5);k+=1
    x=w-2.6;counter(x,-d+1.5,w-.4,-d+2.1,'plain',(.20,.16,.34),top=(.14,.14,.17),tm='plain');register(x+.5,-d+1.8);bcase(d,w-1.4,2.2,(.9,1.25,1.6),.32,['noodle','snack','soda'],frame=(.2,.2,.24),back=(.12,.12,.16));S.sign('price',(w-3.2,2.,-d+.02),(1,0,0),(0,1,0),.7)
    for y,c in((2.55,(.2,.7,1.)),(2.72,(.9,.25,.8))):S.box((.02,y,-d+.02),(w-.02,y+.03,-d+.05),'glow',c,'Zy');side(.03,-d,0,y,y+.03,'glow',c)
    S.out=[('sign_sale',.8),('scooter',.3)]
@shop('arcade',wall=('plain',(.30,.16,.42)),floor=('plain',(.20,.16,.28)),lamps='neon',icon='game')
def arcade(w,d):
    def cab(x,z,t,k,c):
        with S.at((x,0,z),rot((0,1,0),t)):
            P=[(-.36,KERB),(.36,KERB),(.36,.86),(.12,1.02),(.02,1.52),(.20,1.60),(.20,1.88),(-.36,1.88)]
            for (a,b),(e,f) in zip(P,P[1:]):S.quad([(-.34,f,e),(-.34,b,a),(.34,b,a),(.34,f,e)],'plain',INK if a==.12 else c)
            for s in(-1,1):
                for q in([(-.36,KERB),(.36,KERB),(.36,.86),(-.36,.86)],[(-.36,.86),(.36,.86),(.12,1.02),(-.36,1.02)],[(-.36,1.02),(.12,1.02),(.02,1.52),(-.36,1.52)],[(-.36,1.52),(.02,1.52),(.20,1.60),(-.36,1.60)],[(-.36,1.60),(.20,1.60),(.20,1.88),(-.36,1.88)]):
                    p=[(s*.34,y,v) for v,y in(q if s<0 else q[::-1])];S.quad([p[3],p[0],p[1],p[2]],'plain',tuple(.8*v for v in c))
            with small():
                u=unit((0,.50,-.10));S.sign(f'scr{k}',(0,1.27,.078),(1,0,0),u,.58,.42);S.quad([(-.30,1.85,.203),(-.30,1.63,.203),(.30,1.63,.203),(.30,1.85,.203)],'sign',uv=signuv(f'scr{(k+1)%5}'))
                S.tube((-.16,.95,.24),(-.16,1.06,.26),.010,n=4,tint=CHROME);S.tube((-.16,1.05,.26),(-.16,1.09,.265),.026,n=6,tint=(.85,.08,.08),caps='b')
                for i in range(3):S.tube((.04+i*.10,.945-.0*i,.235),(.04+i*.10,.965,.24),.03,n=6,tint=[(.95,.8,.1),(.1,.5,.9),(.1,.8,.3)][i],caps='b')
            solid(-.36,-.38,.36,.40,0,1.88)
    n=int((d-2.6)//.85)
    for i in range(n):cab(.42,-1.9-i*.85,90,i%5,[(.80,.14,.16),(.12,.30,.70),(.92,.62,.10),(.14,.55,.36)][i%4]);put('stool',1.35,-1.9-i*.85)
    for i in range(n-1):cab(w-.42,-2.4-i*.85,-90,(i+2)%5,[(.45,.16,.66),(.92,.40,.10),(.10,.45,.62)][i%3])
    for i in range(int((w-3.)//1.3)):                                           # claw machines with toys
        x=1.7+i*1.3;z=-d+.7;c=pick([(.95,.45,.66),(.40,.75,.92),(.98,.82,.30)]);S.box((x-.5,KERB,z-.5),(x+.5,.80,z+.5),'plain',c,'XxYZz');S.box((x-.5,1.95,z-.5),(x+.5,2.2,z+.5),'plain',c,'XxYyZ');wall(x-.5,.8,x+.5,1.95,z-.49,'plain',(.98,.90,.94));solid(x-.5,z-.5,x+.5,z+.5,0,2.2);flat(x-.4,z-.4,x+.4,z+.4,1.945,'glow',(1.,.9,.95),True)
        for a,b in((-.48,.48),(.48,.48),(-.48,-.48),(.48,-.48)):S.box((x+a-.025,.8,z+b-.025),(x+a+.025,1.95,z+b+.025),'plain',CHROME,'XxZz')
        with small():
            S.tube((x+.1,1.5,z),(x+.1,1.95,z),.012,n=4,tint=CHROME);[S.bar((x+.1,1.5,z),(x+.1+.1*np.sin(k*2.09),1.36,z+.1*np.cos(k*2.09)),.016,tint=CHROME) for k in range(3)]
            for k in range(12):
                a,b,y=x-.36+.72*R.random(),z-.36+.72*R.random(),.80+.12*(k//6);c2=pick([(.96,.80,.20),(.95,.50,.62),(.45,.72,.92),(.92,.90,.86),(.55,.40,.28)]);S.box((a-.07,y,b-.06),(a+.07,y+.13,b+.06),'plain',c2,'XxYZ');S.box((a-.055,y+.12,b-.05),(a+.055,y+.22,b+.05),'plain',c2,'XxYZ');S.box((a-.03,y+.17,b+.05),(a-.015,y+.185,b+.052),'plain',INK,'Z');S.box((a+.015,y+.17,b+.05),(a+.03,y+.185,b+.052),'plain',INK,'Z')
    S.box((w/2-1.2,KERB,-3.9),(w/2+1.2,.86,-2.7),'plain',(.12,.30,.55),'XxZz');flat(w/2-1.2,-3.9,w/2+1.2,-2.7,.86,'plain',(.75,.90,.98));solid(w/2-1.2,-3.9,w/2+1.2,-2.7,0,.9)
    with small():[S.tube((w/2+a,.86,-3.3+b),(w/2+a,.89,-3.3+b),.07,n=8,tint=(.9,.1,.1),caps='b') for a,b in((-.9,.1),(.8,-.2),(.2,.3))]
@shop('sing',wall=('plain',(.24,.14,.34)),floor=('fabric',(.34,.14,.20)),lamps='neon',icon='note',snd=SOFT)
def sing(w,d):
    counter(.5,-2.35,3.,-1.75,'plain',(.42,.18,.52));register(1.2,-2.);bcase(2.95,1.7,2.4,(.9,1.3,1.7),.28,['snack','soda','drink'],frame=(.2,.2,.24)) if 0 else None;S.sign('price',(1.7,2.,-2.98),(1,0,0),(0,1,0),.7)
    h=TOP;n=2;c=w/2
    for x0,x1 in((0,c-.75),(c+.75,w)):                                          # two rooms at each side of a passage
        zs=np.linspace(-3.,-d,3 if d>8 else 2)
        for z1,z0 in zip(zs,zs[1:]):
            lf=x0==0;xi=x1 if lf else x0;S.box((x0,KERB,z1-.05),(x1,h,z1+.05),'plain',(.36,.20,.46),'Zz');solid(x0,z1-.06,x1,z1+.06,0,3);zd=(z0+z1)/2
            for a,b in((z0,zd-.5),(zd+.5,z1)):S.box((xi-.05,KERB,a),(xi+.05,h,b),'plain',(.36,.20,.46),'XxZz');solid(xi-.06,a,xi+.06,b,0,3)
            S.box((xi-.05,2.2,zd-.5),(xi+.05,h,zd+.5),'plain',(.36,.20,.46),'Xxy');xs=x0+.08 if lf else x1-.08;screen(xs,1.25,zd,1.3,5,90 if lf else -90,False);col=pick([(.95,.25,.70),(.25,.60,1.),(.60,.30,1.)]);S.box((x0+.3,TOP-.05,zd-.02),(x1-.3,TOP-.02,zd+.02),'glow',col,'y')
            if abs(z0-z1)>2.6:sofa((x0+x1)/2,z0+.55,abs(x1-x0)-.9,0,(.52,.12,.20))
            S.box(((x0+x1)/2-.5,.42,zd-.25),((x0+x1)/2+.5,.46,zd+.25),'plain',(.1,.1,.12));S.box(((x0+x1)/2-.42,KERB,zd-.18),((x0+x1)/2+.42,.42,zd+.18),'plain',(.2,.2,.24),'XxZz');solid((x0+x1)/2-.5,zd-.25,(x0+x1)/2+.5,zd+.25,0,.46)
            with small():
                for k in(-.2,.15):S.tube(((x0+x1)/2+k,.48,zd-.08),((x0+x1)/2+k+.02,.48,zd+.08),.016,n=5,tint=INK);S.tube(((x0+x1)/2+k+.02,.48,zd+.08),((x0+x1)/2+k+.03,.48,zd+.15),.03,n=6,tint=CHROME,caps='ab')
    S.out=[('sign_sale',.8)]
@shop('gym',wall=('plain',(.30,.31,.34)),floor=('plain',(.16,.16,.18)),lamps='panel',icon='gym',snd=SOFT)
def gym(w,d):
    wall(.1,.4,w-.1,2.6,-d+.02,'glass',(.8,.8,.8))
    for i in range(max(2,int((w-2.6)//1.35))):                                  # treadmills look out of the window
        x=.9+i*1.35
        if abs(x-S.door)<1.2:continue
        S.box((x-.40,KERB,-2.9),(x+.40,KERB+.16,-1.1),'plain',(.10,.10,.11),'XxZz');flat(x-.40,-2.9,x+.40,-1.1,KERB+.16,'plain',(.30,.31,.33));flat(x-.28,-2.85,x+.28,-1.15,KERB+.165,'plain',(.04,.04,.045));solid(x-.4,-2.9,x+.4,-1.1,0,.3)
        with small():
            for s in(-.36,.36):S.bar((x+s,KERB+.1,-1.25),(x+s,1.25,-1.10),.05,tint=(.75,.76,.78));S.bar((x+s,1.0,-1.12),(x+s,.98,-1.75),.04,tint=INK)
            with S.at((x,1.32,-1.12),rot((0,1,0),180)@rot((1,0,0),-24)):S.box((-.40,-.16,-.03),(.40,.16,.03),'plain',INK);S.sign('scr3',(0,.02,.032),(1,0,0),(0,1,0),.40,.22)
        solid(x-.4,-1.25,x+.4,-1.05,0,1.4,cam=0)
    for i in range(2):                                                          # benches with barbells
        x=w*.30+i*w*.36;z=-4.9;S.box((x-.15,.48,z-.6),(x+.15,.56,z+.6),'fabric',(.70,.10,.10));S.box((x-.05,KERB,z-.5),(x+.05,.48,z+.5),'plain',DARK,'XxZz');solid(x-.7,z-.6,x+.7,z+.6,0,.56)
        for s in(-.55,.55):S.box((x+s-.03,KERB,z-.55),(x+s+.03,1.12,z-.48),'plain',DARK)
        S.bar((x-1.0,1.12,z-.50),(x+1.0,1.12,z-.50),.028,tint=CHROME)
        for s in(-1,1):
            for k,r in((.72,.22),(.78,.22),(.84,.17)):S.tube((x+s*k,1.12,z-.5),(x+s*(k+.045),1.12,z-.5),r,n=12,tint=[(.75,.10,.10),(.12,.20,.60),(.10,.10,.11)][int(k*50)%3],caps='ab')
    with S.at((0,0,-d+.02)):                                                    # dumbbells
        for y,q in((.45,.05),(.85,.02)):
            S.box((w*.2,y-.03,q),(w*.8,y,q+.34),'plain',DARK,'XxYyZ')
            with small():
                for k in range(int(w*.6//.3)):a=w*.2+.18+k*.3;r=.05+.004*k;S.tube((a,y+.06,q+.06),(a,y+.06,q+.30),.014,n=4,tint=CHROME);[S.tube((a,y+.06,q+u),(a,y+.06,q+u+.07),r,n=6,tint=(.09,.09,.10),caps='ab') for u in(.05,.24)]
        solid(w*.2,0,w*.8,.4,0,.95)
    put('ball',w-1.1,-d+1.4);put('ball_gym',w-1.6,-d+2.3);put('ball',.9,-d+1.);S.sign('poster4',(.012,1.7,-5.5),(0,0,-1),(0,1,0),.9);counter(w-2.4,-3.4,w-.4,-2.9,'plain',(.15,.16,.18),top=(.84,1,.24),tm='plain') if abs(w-1.4-S.door)>1.5 else None;S.out=[('banner',.85)]
@shop('book',wall=('stucco',(.90,.84,.72)),floor=('planks',(.86,.72,.62)),lamps='warm',icon='book',snd=WOOD_)
def bookshop(w,d):
    k=[lambda a,b,y,z:books(a,b,y,z+.02)];o=dict(frame=(.50,.34,.24),back=(.36,.25,.18),price=False);ys=(.22,.56,.90,1.24,1.58,1.92);lcase(-d/2-.6,d-1.9,ys,.28,k,**o);rcase(w,-d/2-.6,d-1.9,ys,.28,k,**o);bcase(d,w/2,w-1.4,ys,.28,k,**o)
    for x in np.arange(2.3,w-1.8,2.1):
        z=-d/2-.7;l=d-4.6;S.box((x-.30,KERB,z-l/2),(x+.30,KERB+.1,z+l/2),'wood',(.5,.36,.26),'XxZz')
        for s in(1,-1):
            with S.at((x,0,z),rot((0,1,0),90*s)):shelf(l,(.24,.58,.92,1.26),.28,k,1.56,**o)
        solid(x-.3,z-l/2,x+.3,z+l/2,0,1.6)
    counter(w-2.3,-1.9,w-.6,-1.3,'wood',(.55,.40,.30),top=(.62,.46,.34),tm='wood') if S.door<w/2 else counter(.6,-1.9,2.3,-1.3,'wood',(.55,.40,.30),top=(.62,.46,.34),tm='wood');put('books',w/2,-1.5,20);put('books',w/2+.5,-1.7,60);S.out=[('rack',.2),('rack',.36),('sign_menu',.85),('books',.6)]
@shop('record',wall=('plain',(.22,.23,.32)),floor=('wood',(.7,.6,.52)),lamps='spot',icon='note',snd=WOOD_)
def record(w,d):
    pal=[(.85,.25,.2),(.95,.75,.2),(.2,.45,.6),(.9,.88,.8),(.12,.12,.16),(.4,.62,.4),(.8,.5,.6),(.95,.5,.2)]
    def bin_(x,z,t):
        with S.at((x,0,z),rot((0,1,0),t)):
            S.box((-.62,.40,-.36),(.62,.74,.36),'wood',(.60,.44,.32),'XxyZz');S.box((-.55,KERB,-.28),(.55,.40,.28),'plain',(.10,.10,.11),'XxZz');solid(-.62,-.36,.62,.36,0,.95)
            with small():
                for c in range(4):
                    for i in range(7):a=-.60+c*.305;b=-.32+i*.085;S.quad([(a+.01,.92+.02*R.random(),b),(a+.01,.55,b+.05),(a+.285,.55,b+.05),(a+.285,.92,b)],'plain',pick(pal))
    for x in np.arange(1.5,w-.9,1.55):
        for z in(-3.3,-5.4):z>-d+1.6 and (bin_(x,z,0),bin_(x,z-.73,180))
    def cov(a,b,y,z):
        q=a+.05
        while q<b-.28:S.quad([(q,y+.29,z-.04),(q,y,z+.06),(q+.30,y,z+.06),(q+.30,y+.29,z-.04)],'plain',pick(pal));S.quad([(q+.05,y+.24,z-.018),(q+.05,y+.12,z+.024),(q+.25,y+.12,z+.024),(q+.25,y+.24,z-.018)],'plain',pick(pal));q+=.36
    for f in(lcase,):f(-d/2,d-2.,(1.,1.45,1.9),.18,[cov],frame=(.3,.22,.16),back=(.26,.26,.34),price=False)
    bcase(d,w/2,w-1.2,(1.,1.45,1.9),.18,[cov],frame=(.3,.22,.16),back=(.26,.26,.34),price=False);x=w-1.7;counter(x,-2.6,w-.3,-2.,'wood',(.4,.28,.2),top=(.5,.36,.26),tm='wood')
    with small():S.box((x+.2,1.03,-2.55),(x+.65,1.13,-2.1),'plain',(.75,.72,.66));S.disc((x+.40,1.135,-2.33),.16,12,tint=INK);S.disc((x+.40,1.137,-2.33),.05,8,tint=(.85,.2,.2));S.bar((x+.60,1.17,-2.48),(x+.48,1.15,-2.28),.012,tint=CHROME)
    for s in(.5,w-.5):S.box((s-.2,1.9,-d+.25),(s+.2,2.5,-d+.55),'wood',(.3,.2,.14));S.out=[('rack',.25),('rack',.42),('sign_menu',.8)]
@shop('toy',wall=('plain',(1,.93,.72)),floor=('tiles',(1,1,1)),icon='shop')
def toy(w,d):
    pal=[(.92,.22,.20),(.98,.78,.18),(.20,.55,.88),(.24,.72,.40),(.95,.50,.70),(.62,.36,.80)]
    def toys(a,b,y,z):
        q=a+.1;k=int(R.integers(0,4))
        while q<b-.08:
            c=pick(pal);e=pick(pal)
            if k==0:S.box((q-.09,y+.03,z-.05),(q+.09,y+.09,z+.05),'plain',c,'XxYZ');S.box((q-.05,y+.09,z-.045),(q+.04,y+.14,z+.045),'plain',(.75,.88,.95),'XxYZ');[S.tube((q+u,y+.03,z+.03),(q+u,y+.03,z+.055),.03,n=6,tint=INK,caps='b') for u in(-.05,.05)]
            elif k==1:S.box((q-.055,y,z-.04),(q+.055,y+.12,z+.04),'plain',c,'XxYZ');S.box((q-.04,y+.12,z-.035),(q+.04,y+.20,z+.035),'plain',e,'XxYZ');[S.box((q+u-.012,y+.15,z+.035),(q+u+.012,y+.17,z+.037),'plain',INK,'Z') for u in(-.02,.02)]
            elif k==2:
                for j in range(3):S.box((q-.05+.0*j,y+.07*j,z-.05),(q+.05,y+.07*j+.068,z+.05),'plain',pick(pal),'XxYZ')
            else:pack(q,y,z,.16,.22,.08,pick([22,2,3,16]))
            q+=.36
    pens=lambda a,b,y,z:[S.box((q,y,z-.05),(q+.07,y+.10,z+.05),'plain',(.8,.8,.82),'XxZ') or [S.bar((q+.015+.02*i,y+.05,z),(q+.012+.022*i,y+.17,z+.01),.009,tint=pick(pal)) for i in range(3)] for q in np.arange(a+.05,b-.08,.32)]
    note=lambda a,b,y,z:books(a,b,y,z,.24);n=int((w-3.6)//2.1)
    for i in range(n):gondola(1.9+i*2.1,-d/2-.3,d-4.4,[None]*4);mark(GUEST,1.9+i*2.1-1.,-d/2+.6*(i%2),KERB,90);
    for i in range(n):
        for s in(1,-1):
            with S.at((1.9+i*2.1,0,-d/2-.3),rot((0,1,0),90*s)),small():
                for j,y in enumerate((KERB+.16,.62,.96,1.28)):
                    with behind(j==3):[toys,pens,note,toys][(j+i)%4](-(d-4.4)/2+.04,(d-4.4)/2-.04,y,.2)
    o=dict(frame=(.95,.95,.92),back=(.75,.88,.95));lcase(-d/2-.5,d-2.4,Y5,.32,[toys,note,toys,pens,toys],**o);bcase(d,w/2,w-1.4,Y5,.32,[toys,toys,note,toys,toys],**o);x=w-1.6;counter(x,-3.4,x+.6,-1.8,'plain',(.98,.78,.18));register(x+.3,-2.3,-90);put('ball',w*.4,-1.3);put('ball',w*.4+.5,-1.5);S.out=[('gacha',.75),('gacha',.82),('ball',.3)]
@shop('cloth','cloth2',wall=('plain',(.94,.92,.88)),floor=('wood',(.95,.88,.82)),lamps='spot',icon='wear',snd=WOOD_)
def cloth(w,d):
    pal=[(.12,.13,.16),(.88,.86,.80),(.42,.20,.16),(.20,.28,.40),(.52,.50,.40),(.70,.62,.50),(.32,.38,.30),(.78,.42,.34),(.60,.68,.74)]
    def shirt(x,y,z,c,lng=.62,turn=0):                                          # a garment on its hanger, seen from the side of the rail
        with S.at((x,y,z),rot((0,1,0),turn)):
            t=.018;S.bar((0,.06,0),(0,.0,0),.008,tint=CHROME)
            S.box((-t,-lng,-.20),(t,-.03,.20),'fabric',c,'XxZzy');S.quad([(-t,0,-.06),(-t,-.05,-.21),(t,-.05,-.21),(t,0,-.06)][::-1],'fabric',c);S.quad([(-t,0,.06),(-t,-.05,.21),(t,-.05,.21),(t,0,.06)],'fabric',c);S.box((-t*.8,-lng*.55,.20),(t*.8,-.05,.27),'fabric',tuple(.9*v for v in c),'XxZ')
    def rail(x0,x1,z,y=1.5):
        S.bar((x0,y+.06,z),(x1,y+.06,z),.025,tint=INK)
        for a in(x0,x1):S.bar((a,KERB,z),(a,y+.06,z),.025,tint=INK);S.box((a-.02,KERB,z-.25),(a+.02,KERB+.03,z+.25),'plain',INK,'XxYZz')
        with small():
            q=x0+.08
            while q<x1-.05:shirt(q,y,z,pick(pal),.55+.3*R.random());q+=.055+.05*R.random()
        solid(x0,z-.22,x1,z+.22,0,1.55,cam=0)
    for z in(-3.2,-5.2):
        if z>-d+1.8:rail(1.6,w*.45,z);rail(w*.55,w-1.4,z)
    with left():rail(3.,d-1.,.40)
    fold=lambda a,b,y,z:[S.box((q,y+.035*j,z-.13),(q+.26,y+.035*j+.032,z+.13),'fabric',pick(pal),'XxYZ') for q in np.arange(a+.03,b-.27,.32) for j in range(int(R.integers(2,6)))]
    bcase(d,w/2,w-1.6,(.45,.85,1.25,1.65),.34,[fold],frame=(.7,.56,.42),back=(.90,.87,.82),price=False)
    def doll(x,z,c1,c2,t=0):
        with S.at((x,0,z),rot((0,1,0),t)):
            s=(.90,.86,.80);S.tube((0,KERB,0),(0,KERB+.03,0),.2,n=10,tint=CHROME,caps='b')
            for q in(-.085,.085):S.tube((q,KERB+.05,0),(q*.95,.86,0),.055,.085,7,'fabric',c2)
            S.tube((0,.82,0),(0,1.05,0),.150,.125,8,'fabric',c1);S.tube((0,1.05,0),(0,1.38,0),.125,.185,8,'fabric',c1);S.tube((0,1.38,0),(0,1.48,0),.185,.06,8,'fabric',c1);S.tube((0,1.46,0),(0,1.56,0),.045,n=6,tint=s);S.tube((0,1.54,0),(0,1.66,.01),.06,.092,8,tint=s);S.tube((0,1.66,.01),(0,1.78,0),.092,.04,8,tint=s,caps='b')
            for q in(-1,1):S.tube((q*.19,1.40,0),(q*.25,1.12,.03),.055,.045,6,'fabric',c1);S.tube((q*.25,1.12,.03),(q*.23,.88,.09),.04,.03,6,tint=s,caps='b')
        solid(x-.2,z-.2,x+.2,z+.2,0,1.78,cam=0)
    for i,x in enumerate((w*.16,w*.30,w*.72,w*.86)):
        if abs(x-S.door)>1.1:doll(x,-.75,pick(pal),pick(pal),20*(i%2)-10)
    counter(w-2.2,-d+1.5,w-.5,-d+2.1,'wood',(.9,.82,.74));register(w-1.2,-d+1.8);S.out=[('sign_sale',.8),('pot',.1)]
@shop('phone',wall=('plain',(.97,.97,.97)),floor=('tiles',(1,1,1)),icon='shop')
def phone(w,d):
    for x in(w*.3,w*.7):
        for z in(-3.,-5.2):
            if z<-d+1.8:continue
            S.box((x-.9,.72,z-.4),(x+.9,.80,z+.4),'wood',(1,.95,.88));S.box((x-.8,KERB,z-.3),(x+.8,.72,z+.3),'plain',WHITE,'XxZz');solid(x-.9,z-.4,x+.9,z+.4,0,.85)
            with small():
                for i in range(5):
                    for s in(-1,1):
                        with S.at((x-.68+i*.34,.80,z+s*.18),rot((0,1,0),0 if s>0 else 180)@rot((1,0,0),-55)):S.box((-.04,0,-.005),(.04,.165,.005),'plain',pick([INK,(.8,.8,.82),(.3,.35,.5),(.75,.6,.5)]));S.sign(f'scr{i%5}',(0,.083,.006),(1,0,0),(0,1,0),.072,.15);S.box((-.02,0,-.06),(.02,.05,-.005),'plain',CHROME)
    for i in range(3):screen(w*.25*(i+1),1.4,-d+.06,1.3,i,0,False)
    cs=lambda a,b,y,z:[S.box((q,y,z-.02),(q+.085,y+.17,z),'plain',pick([(.9,.3,.3),(.3,.6,.9),(.95,.8,.3),(.2,.2,.24),(.6,.85,.7)]),'XxYZ') for q in np.arange(a+.02,b-.1,.12)];lcase(-d/2,d-2.6,Y5[1:],.22,[cs]);counter(w-2.4,-d+1.3,w-.4,-d+1.9,'plain',(.88,.12,.22));register(w-1.,-d+1.6);put('chair_steel',w-1.8,-d+2.5,180);S.out=[('banner3',.15),('banner3',.85)]
@shop('flower',wall=('stucco',(.90,.92,.84)),floor=('concrete',(1,1,1)),lamps='warm',icon='tree')
def flower(w,d):
    pal=[(.95,.35,.45),(.98,.82,.25),(.96,.92,.88),(.72,.40,.80),(.98,.60,.30),(.55,.45,.90)]
    def pots(a,b,y,z):
        for q in np.arange(a+.16,b-.1,.36):S.tube((q,y,z),(q,y+.12,z),.05,.075,6,tint=pick([(.80,.46,.32),(.9,.9,.86),(.45,.5,.5)]));plant(q,y+.10,z,.17,(.9,1.,.85),2,q)
    def vase(a,b,y,z):
        for q in np.arange(a+.14,b-.1,.32):
            S.tube((q,y,z),(q,y+.16,z),.05,.06,6,tint=(.60,.66,.70));c=pick(pal)
            S.tube((q,y+.15,z),(q,y+.27,z),.03,.085,6,tint=(.20,.36,.12))
            for i in range(6):t=i*2.4;r=.018*i;u,v=q+r*np.sin(t),z+r*np.cos(t);S.box((u-.027,y+.255,v-.027),(u+.027,y+.31,v+.027),'plain',c,'ZYX')
    lcase(-d/2-.4,d-2.,(.45,.90,1.40,1.9),.40,[pots,vase],frame=(.35,.28,.2),back=None,price=False);bcase(d,w/2,w-1.4,(.45,.95,1.45,1.95),.40,[vase,pots],frame=(.35,.28,.2),back=None,price=False);S.box((w/2-1.,KERB,-4.4),(w/2+1.,.85,-3.5),'planks',(.72,.60,.48),'XxYZz');solid(w/2-1.,-4.4,w/2+1.,-3.5,0,.9)
    with small():vase(w/2-.9,w/2+.4,.85,-4.1);S.tube((w/2+.3,.89,-3.7),(w/2+.9,.89,-3.7),.04,n=6,tint=(.85,.72,.55),caps='ab')
    [put('flowers',w-.6-.4*(i%2),-2.-i*.42,i*40) for i in range(8)];plants((w*.7,-1.1),(w-.7,-d+.9));S.out=[('flowers',.10),('flowers',.16),('flowers',.22),('flowers',.28),('pot',.72),('pot',.80),('crate',.9)]
@shop('phar','phar2',wall=('plain',(.97,.98,.97)),floor=('tiles',(1,1,1)),icon='med')
def pharmacy(w,d):
    counter(1.2,-d+2.2,w-1.4,-d+2.8,'plain',(.90,.95,.93),top=(.95,.97,.96));register(w-2.2,-d+2.5);o=dict(back=(.86,.90,.90));bcase(d,w/2,w-.8,(.4,.72,1.04,1.36,1.68,2.0),.34,['med'],**o);lcase(-3.4,3.4,Y5,.32,['med','box','med','med','drink'],**o);rcase(w,-3.4,3.4,Y5,.32,['med','home','med','drink','med'],**o)
    S.box((w/2-.35,2.45,-d+.36),(w/2+.35,2.65,-d+.42),'glow',(.05,.75,.30),'Z');S.box((w/2-.10,2.20,-d+.36),(w/2+.10,2.90,-d+.42),'glow',(.05,.75,.30),'Z')
    with small(),behind():[goods(1.4+i*.9,2.1+i*.9,1.03,-d+2.6,'med',.2) for i in range(max(1,int((w-4.4)//.9)))]
    for i in range(3):put('chair_steel',w*.35+i*.55,-1.5-.0*i,0 if 0 else 180);S.out=[('sign_sale',.85)]
def bed(x,z,turn=0,c=(.62,.78,.86),y=0):
    with S.at((x,y,z),rot((0,1,0),turn)):
        S.box((-.45,.40,-.98),(.45,.56,.98),'fabric',WHITE);S.box((-.46,.56,-.45),(.46,.60,.99),'fabric',c,'XxYZz');S.box((-.30,.56,-.90),(.30,.66,-.56),'fabric',(.98,.98,.97),'XxYZz')
        for a,b in((-.42,-.92),(.42,-.92),(-.42,.92),(.42,.92)):S.box((a-.025,KERB,b-.025),(a+.025,.40,b+.025),'plain',CHROME,'XxZz')
        S.box((-.45,.40,-1.02),(.45,.95,-.98),'plain',CHROME);solid(-.45,-1.,.45,1.,0,.58,SOFT)
@shop('clinic','dental','vet',wall=('plain',(.93,.97,.97)),floor=('tiles',(.96,1,1)),icon='med')
def clinic(w,d):
    counter(.6,-3.6,3.2,-3.,'plain',(.60,.82,.86));register(1.4,-3.3);n=int((w-4.2)//.6);[put('chair_steel',4.+i*.6,-1.2,180) for i in range(n) if abs(4.+i*.6-S.door)>.9]
    S.box((0,KERB,-4.75),(w*.42,TOP,-4.65),'plain',(.93,.97,.97),'ZzX');solid(0,-4.77,w*.42,-4.63,0,3);S.box((w*.62,KERB,-4.75),(w,TOP,-4.65),'plain',(.93,.97,.97),'Zzx');solid(w*.62,-4.77,w,-4.63,0,3);S.box((w*.42,2.3,-4.75),(w*.62,TOP,-4.65),'plain',(.93,.97,.97),'Zzy')
    for i in range(int((w-1.6)//2.2)):
        x=1.2+i*2.2;bed(x,-d+1.15);S.bar((x+1.0,2.3,-d+.05),(x+1.0,2.3,-d+2.3),.02,tint=CHROME)
        for k in range(7):a=-d+.1+k*.30;S.quad([(x+1.0+.04*(-1)**k,2.28,a+.30),(x+1.0+.04*(-1)**k,.45,a+.30),(x+1.0-.04*(-1)**k,.45,a),(x+1.0-.04*(-1)**k,2.28,a)],'fabric',(.70,.86,.84));S.quad([(x+1.0-.04*(-1)**k,2.28,a),(x+1.0-.04*(-1)**k,.45,a),(x+1.0+.04*(-1)**k,.45,a+.30),(x+1.0+.04*(-1)**k,2.28,a+.30)],'fabric',(.70,.86,.84))
        with small():S.tube((x-.75,KERB,-d+.4),(x-.75,1.9,-d+.4),.015,n=5,tint=CHROME);S.box((x-.83,1.55,-d+.36),(x-.67,1.85,-d+.44),'plain',(.85,.92,.95))
    rcase(w,-3.1,2.2,Y5,.32,['med','home','med','box','med']);S.sign('price',(2.,2.,-4.63),(1,0,0),(0,1,0),.6);plants((w-.6,-.9),(.5,-.8));S.out=[('pot',.1),('pot',.9)]
@shop('hair',wall=('plain',(.94,.92,.89)),floor=('tiles',(.9,.9,.9)),lamps='spot',icon='cut')
def hair(w,d):
    n=int((d-2.6)//1.55)
    for q,f in((0,left),(w,lambda:right(w))):
        with f():
            for i in range(n):
                x=(2.4+i*1.55) if q==0 else -(2.4+i*1.55)
                S.box((x-.42,.95,.01),(x+.42,2.25,.05),'plain',INK,'XxYyZ');wall(x-.38,.99,x+.38,2.21,.053,'glass',(.8,.8,.8));S.box((x-.5,.78,.01),(x+.5,.82,.32),'wood',(.8,.6,.45),'XxYyZ');solid(x-.5,0,x+.5,.32,0,.82)
                for s in(-.40,.40):S.box((x+s-.015,1.0,.055),(x+s+.015,2.2,.07),'glow',(1,.92,.8),'ZXx')
                with small():
                    for k in range(5):c=pick([(.9,.9,.86),(.2,.2,.22),(.75,.55,.35),(.5,.7,.75)]);S.tube((x-.40+.09*k,.82,.12),(x-.40+.09*k,.96+.05*(k%3),.12),.028,n=5,tint=c);S.tube((x-.40+.09*k,.96+.05*(k%3),.12),(x-.40+.09*k,1.0+.05*(k%3),.12),.012,n=4,tint=INK,caps='b')
                put('chair_hair',x,1.05,180)
    x=w/2;S.box((x-1.2,KERB,-d+.02),(x+1.2,.80,-d+.7),'plain',(.2,.2,.22),'XxYZ');solid(x-1.2,-d,x+1.2,-d+.7,0,1.)
    for s in(-.6,.6):S.tube((x+s,.80,-d+.4),(x+s,.95,-d+.4),.22,.27,10,tint=WHITE);S.disc((x+s,.84,-d+.4),.23,10,tint=(.80,.84,.86));S.bar((x+s,.95,-d+.12),(x+s,1.1,-d+.28),.03,tint=CHROME)
    S.sign('price',(x,2.,-d+.02),(1,0,0),(0,1,0),.8);sofa(x+(1.6 if S.door<x else -1.6),-.75,1.6,180,(.30,.30,.33)) if w>8 else None;S.out=[('pot',.1),('bench',.55)];S.pole=1
@shop('laundry',wall=('tiles',(1,1,1)),floor=('tiles',(.86,.92,.96)),icon='shop')
def laundry(w,d):
    def drum(x,y,c,on):
        S.box((x-.36,y,0),(x+.36,y+.92,.70),'plain',WHITE,'XxYZ')
        with small():
            S.box((x-.34,y+.76,.70),(x+.34,y+.90,.715),'plain',c,'Z');wall(x+.06,y+.79,x+.28,y+.87,.717,'glow',(.1,.8,.5) if on else (.7,.2,.1));S.disc_front((x,y+.40,.705),.27,14,CHROME);S.disc_front((x,y+.40,.710),.215,14,(.10,.12,.14))
            if on:
                for k in range(5):t=k*1.257;S.box((x+.10*np.sin(t)-.05,y+.32+.08*np.cos(t),.712),(x+.10*np.sin(t)+.05,y+.42+.08*np.cos(t),.714),'fabric',pick([(.9,.3,.3),(.3,.5,.9),(.95,.9,.8),(.3,.7,.5)]),'Z')
    n=int((d-2.2)//.76)
    for f,k in((left,1),(lambda:right(w),-1)):
        with f():
            for i in range(n):x=k*(1.7+i*.76);drum(x,KERB,(.20,.46,.78),i%3!=1);drum(x,KERB+.94,(.90,.56,.12),i%2==0)
            a,b=sorted((k*1.34,k*(1.7+n*.76-.38)));solid(a,0,b,.70,0,2.)
    x=w/2;S.box((x-.45,.84,-d+1.4),(x+.45,.90,-2.6),'wood',(.95,.90,.84));S.box((x-.38,KERB,-d+1.5),(x+.38,.84,-2.7),'plain',(.8,.82,.84),'XxZz');solid(x-.45,-d+1.4,x+.45,-2.6,0,.9)
    with small():[S.box((x-.2,.90+.05*j,-3.2-i*.6),(x+.12,.945+.05*j,-2.95-i*.6),'fabric',pick([(.9,.9,.88),(.5,.65,.8),(.85,.6,.55)]),'XxYZz') for i in range(int((d-4.4)//.6)) for j in range(4)]
    put('basket_l',x,-1.6,15);put('basket_l',x+.8,-d+1.,40);S.sign('price',(x,2.,-d+.02),(1,0,0),(0,1,0),.9);[put('chair_steel',x-.6+i*.6,-d+.45,0) for i in range(2)];S.box((x+1.2,KERB,-d+.02),(x+1.7,1.7,-d+.4),'plain',(.98,.82,.20),'XxYZ');solid(x+1.2,-d,x+1.7,-d+.4,0,1.7);S.out=[('scooter',.3),('chair_steel',.7)]
@shop('bank',wall=('plain',(.92,.94,.97)),floor=('terrazzo',(.95,.97,1)),icon='bank')
def bank(w,d):
    z=-d+2.5;counter(.4,z,w-.4,z+.6,'plain',(.10,.24,.52),top=(.90,.92,.95));n=int((w-1.)//1.7)
    for i in range(n):
        x=1.1+i*1.7;register(x,z+.3);S.box((x+.80,1.03,z+.05),(x+.83,1.7,z+.55),'plain',(.75,.82,.88),'XxZY');put('chair_office',x,z-.6,0);put('chair_steel',x,z+1.2,180);S.box((x-.3,2.5,z+.2),(x+.3,2.75,z+.25),'glow',(.10,.30,.85),'Zz')
    for i in range(3):                                                          # cash machines
        x=(w-.8-i*.95) if S.door<w/2 else (.8+i*.95);S.box((x-.42,KERB,-2.9),(x+.42,1.75,-2.2),'plain',(.88,.90,.93),'XxYZz');solid(x-.42,-2.9,x+.42,-2.2,0,1.75)
        with small():S.box((x-.42,1.45,-2.2),(x+.42,1.72,-2.16),'plain',(.10,.24,.52),'XxYyZ');wall(x-.22,1.05,x+.22,1.38,-2.195,'glow',(.15,.45,.85));S.box((x-.35,.82,-2.2),(x+.35,.88,-1.98),'plain',(.55,.57,.60));[S.box((x-.10+.07*a,.885,-2.14+.05*b),(x-.05+.07*a,.895,-2.10+.05*b),'plain',(.2,.2,.22),'Y') for a in range(3) for b in range(3)]
    for i in range(3):put('post',w*.35+i*1.1,-3.9)
    plants((.6,-.9),(w-.6,-.9));wall(w*.2,2.2,w*.8,2.9,-d+.02,'plain',(.10,.24,.52));S.sign('bank',(w/2,2.55,-d+.03),(1,0,0),(0,1,0),3.2);S.out=[('pot',.08),('pot',.92)]
@shop('police',wall=('plain',(.86,.90,.96)),floor=('tiles',(.8,.86,.94)),icon='star')
def police(w,d):
    counter(1.,-3.6,w*.55,-3.,'plain',(.12,.22,.46));register(2.,-3.3);[(S.box((x-.7,.70,-5.8),(x+.7,.74,-5.1),'wood',(.8,.7,.6)),S.box((x-.65,KERB,-5.75),(x+.65,.70,-5.15),'plain',(.7,.72,.74),'XxZz'),solid(x-.7,-5.8,x+.7,-5.1,0,.8),screen(x-.2,.90,-5.6,.55,3),put('chair_office',x,-4.6,180)) for x in(1.8,3.7) if x<w-4.2]
    x=w-3.2;S.box((x,KERB,-d+2.6),(w,KERB+.06,-d+2.7),'plain',(.3,.32,.36));solid(x,-d+2.6,w,-d+2.7,0,3,cam=0);solid(x-.05,-d,x+.05,-d+2.7,0,3)
    for i in range(int(3.2/.13)):S.bar((x+i*.13,KERB,-d+2.65),(x+i*.13,TOP,-d+2.65),.026,tint=(.36,.38,.42))
    S.box((x-.05,KERB,-d),(x+.05,TOP,-d+2.7),'concrete',(1,1,1),'XxZ');S.box((x+.4,.42,-d+.1),(w-.2,.5,-d+.7),'wood',(.6,.5,.42));solid(x+.4,-d,w-.2,-d+.7,0,.5);rcase(w,-3.,2.,Y5,.34,[lambda a,b,y,z:books(a,b,y,z,.28)]);S.sign('police',(w*.36,2.4,-d+.02),(1,0,0),(0,1,0),3.);[put('chair_steel',w*.60+i*.6,-1.,180) for i in range(3)];S.out=[('cone',.1),('cone',.9),('barrier',.7)]
def lifted(x,z,kind,paint,ground):
    """A car that belongs to the room: up on the lift."""
    n=len(S.q);g=S.grp
    with S.at((x,ground,z),rot((0,1,0),90)):cars.car(S,kind,paint);L,W=cars.HULL_[kind][2],cars.HULL_[kind][0];solid(-L,-W,L,W,0,1.4)
    for q in S.q[n:]:q['grp']=g
    S.grp=g
@shop('garage',wall=('concrete',(1,1,1)),floor=('concrete',(.8,.8,.8)),front='open',icon='tool')
def garage(w,d):
    x=w*.42;z=-d/2-.2;lifted(x,z,pick(['sedan','hatch']),pick([(.62,.08,.07),(.13,.24,.38),(.85,.84,.80)]),1.15)
    for s in(-1,1):S.box((x+s*1.25-.10,KERB,z-.12),(x+s*1.25+.10,2.8,z+.12),'plain',(.90,.62,.08));S.box((min(x+s*1.25,x+s*.5),1.12,z-.9),(max(x+s*1.25,x+s*.5),1.2,z-.75),'plain',(.90,.62,.08));S.box((min(x+s*1.25,x+s*.5),1.12,z+.75),(max(x+s*1.25,x+s*.5),1.2,z+.9),'plain',(.90,.62,.08));solid(x+s*1.25-.1,z-.12,x+s*1.25+.1,z+.12,0,2.8)
    def tools(a,b,y,z):
        for q in np.arange(a+.06,b-.05,.13):S.box((q-.012,y,z-.06),(q+.012,y+.20+.08*R.random(),z-.04),'plain',pick([CHROME,(.8,.1,.1),(.1,.1,.1)]),'XxYZ')
    paint=lambda a,b,y,z:[can(q,y,z,pick([(.8,.1,.1),(.1,.3,.7),(.9,.7,.1),(.2,.5,.3),(.85,.85,.85)]),.075,.17) for q in np.arange(a+.1,b-.08,.19)]
    rcase(w,-d/2,d-2.4,(.95,1.4,1.85),.36,[paint,tools,paint],frame=(.7,.12,.1),price=False);S.box((w-1.,KERB,-d+.9),(w-.1,.92,-1.5),'plain',(.65,.10,.08),'xYZ');[S.box((w-1.02,.3+.2*i,-d+1.1),(w-1.,.32+.2*i,-1.7),'plain',CHROME,'xYy') for i in range(3)]
    for i in range(3):
        for j in range(4):S.tube((.75+i*.72,KERB+j*.21,-d+.5),(.75+i*.72,KERB+.20+j*.21,-d+.5),.32,n=12,tint=(.05,.05,.055),caps='b')
    solid(.4,-d,2.6,-d+.85,0,1.);S.out=[('tire',.12),('tire',.2),('cone',.8),('drum',.92)];put('drum',w-1.6,-d+.6);put('tire',1.,-1.6);put('toolbox',x+1.7,-2.,20)
@shop('hard',wall=('plain',(.86,.86,.82)),floor=('concrete',(1,1,1)),front='open',icon='tool')
def hardware(w,d):
    paint=lambda a,b,y,z:[can(q,y,z,pick([(.8,.1,.1),(.1,.3,.7),(.9,.7,.1),(.2,.5,.3),(.85,.85,.85)]),.075,.17) for q in np.arange(a+.1,b-.08,.36)]
    bits=lambda a,b,y,z:[S.box((q,y,z-.10),(q+.13,y+.10,z+.08),'plain',pick([(.15,.35,.70),(.85,.20,.12),(.9,.7,.1)]),'XxYZ') for q in np.arange(a+.03,b-.13,.25)]
    pipes=lambda a,b,y,z:[S.tube((q,y+.03,z-.12),(q,y+.03,z+.12),.028,n=6,tint=pick([CHROME,(.85,.85,.82),(.75,.42,.22)]),caps='b') for q in np.arange(a+.05,b-.04,.18)]
    tools=lambda a,b,y,z:[(S.bar((q,y,z),(q,y+.24,z),.022,tint=pick([(.7,.45,.2),(.8,.1,.1),(.9,.7,.1)])),S.box((q-.05,y+.22,z-.02),(q+.05,y+.27,z+.02),'plain',CHROME)) for q in np.arange(a+.08,b-.06,.24)]
    K=[paint,bits,tools,pipes,bits];lcase(-d/2,d-1.6,Y5,.36,K,price=False);rcase(w,-d/2-.4,d-2.4,Y5,.36,K[::-1],price=False);bcase(d,w/2,w-1.4,Y5,.36,K,price=False)
    for i in range(int((w-3.4)//2.1)):
        a=2.+i*2.1;gondola(a,-d/2-.4,d-4.8,[None]*4);mark(GUEST,a-1.,-d/2+.5*(i%2),KERB,90)
        for s in(1,-1):
            with S.at((a,0,-d/2-.4),rot((0,1,0),90*s)),small():
                for j,y in enumerate((KERB+.16,.62,.96,1.28)):
                    with behind(j==3):K[(j+i)%5](-(d-4.8)/2+.04,(d-4.8)/2-.04,y,.2)
    S.out=[('bucket',.15),('bucket',.22),('toolbox',.4),('ladder',.7),('drum',.9)]
@shop('study',wall=('plain',(.95,.95,.90)),floor=('wood',(.95,.9,.84)),icon='book',snd=WOOD_)
def study(w,d):
    S.box((1.,1.0,-d+.02),(w-1.,2.4,-d+.06),'plain',(.10,.26,.18),'XxYyZ');S.box((.95,.95,-d+.02),(w-.95,1.0,-d+.12),'wood',(.7,.5,.36));S.box((w/2-.5,KERB,-d+.8),(w/2+.5,1.05,-d+1.2),'wood',(.7,.5,.36));solid(w/2-.5,-d+.8,w/2+.5,-d+1.2,0,1.05)
    with small():
        for i,(a,b,l) in enumerate(((1.4,2.1,.9),(1.4,1.85,.6),(1.4,1.6,1.2),(w-3.,2.1,.7),(w-3.,1.8,1.1))):S.box((a,b,-d+.061),(a+l,b+.015,-d+.063),'plain',(.92,.92,.88),'Z')
        for k in range(12):t=k*.5236;c=A(w/2,1.75,-d+.064);S.bar(c+A(.3*np.cos(t),.3*np.sin(t),0),c+A(.3*np.cos(t+.5236),.3*np.sin(t+.5236),0),.012,tint=(.95,.85,.4))
    for x in np.arange(1.5,w-.8,1.9):
        for z in np.arange(-1.9,-d+2.,-1.75):
            if not(z>-2.2 and abs(x-S.door)<1.):put('desk',x,z,0);put('chair_wood',x,z+.62,180)
    rcase(w,-d/2,2.4,Y5,.28,[lambda a,b,y,z:books(a,b,y,z)],frame=(.8,.7,.6),price=False);S.out=[('sign_sale',.8),('kick',.2)]
@shop('hotel',wall=('planks',(.62,.48,.40)),floor=('terrazzo',(1,.96,.90)),lamps='warm',icon='bed')
def hotel(w,d):
    counter(1.,-d+1.3,w*.52,-d+2.,'planks',(.50,.36,.28),top=(.18,.17,.16));register(2.,-d+1.6);S.box((1.,1.3,-d+.02),(w*.52,2.7,-d+.12),'planks',(.42,.30,.24),'XxYyZ');S.sign('hotel',(w*.26+.5,2.2,-d+.13),(1,0,0),(0,1,0),min(3.4,w*.4))
    with small():[S.box((1.3+i*.3,1.45+j*.2,-d+.12),(1.5+i*.3,1.58+j*.2,-d+.2),'plain',(.85,.68,.32),'XxYyZ') for i in range(8) for j in range(2) if 1.5+i*.3<w*.5]
    for i in(0,1):
        x=w*.66+i*1.5;S.box((x-.65,KERB,-d+.02),(x+.65,2.45,-d+.10),'plain',(.75,.62,.36),'XxYZ');[wall(x+a-.27,KERB,x+a+.27,2.25,-d+.105,'plain',(.80,.81,.83)) for a in(-.285,.285)];wall(x-.12,2.3,x+.12,2.4,-d+.106,'glow',(.9,.5,.1))
    S.box((w/2-2.,KERB,-4.6),(w/2+2.,KERB+.012,-2.),'fabric',(.52,.12,.14),'Y');sofa(w/2-1.4,-3.3,1.9,90,(.34,.26,.22));sofa(w/2+1.4,-3.3,1.9,-90,(.34,.26,.22));put('table_round',w/2,-3.3)
    with small():
        for k in range(10):t=k*.628;S.bar((w/2,2.75,-3.3),(w/2+.5*np.sin(t),2.55,-3.3+.5*np.cos(t)),.014,tint=(.8,.65,.3));S.tube((w/2+.5*np.sin(t),2.45,-3.3+.5*np.cos(t)),(w/2+.5*np.sin(t),2.57,-3.3+.5*np.cos(t)),.045,.02,6,'glow',(1,.80,.5))
    S.bar((w/2,TOP,-3.3),(w/2,2.7,-3.3),.03,tint=(.8,.65,.3));plants((.7,-.9),(w-.7,-.9),(w-.6,-4.));put('suitcase',w*.52+.5,-d+2.4,20);put('suitcase',w*.52+.9,-d+2.6,60);S.out=[('pot',.1),('pot',.9),('suitcase',.62)]
@shop('photo',wall=('plain',(1,.86,.88)),floor=('tiles',(1,.96,.96)),icon='star')
def photo(w,d):
    for i in range(max(2,int((w-1.)//2.2))):
        x=1.4+i*2.2;z=-d+.9;S.box((x-.9,2.15,z-.85),(x+.9,2.5,z+.85),'plain',pick([(.95,.55,.66),(.45,.70,.90),(.98,.82,.36)]),'XxYyZ');[S.box((a-.03,KERB,z-.85),(a+.03,2.15,z+.85),'plain',WHITE,'XxZ') for a in(x-.87,x+.87)];[solid(a-.05,z-.85,a+.05,z+.85,0,2.5) for a in(x-.87,x+.87)]
        for k in range(8):a=x-.84+k*.105;S.quad([(a,2.15,z+.80+.03*(k%2)),(a,.9,z+.80+.03*(k%2)),(a+.105,.9,z+.80+.03*((k+1)%2)),(a+.105,2.15,z+.80+.03*((k+1)%2))],'fabric',(.62,.20,.32))
        S.box((x-.4,.9,z-.8),(x+.4,1.7,z-.7),'plain',INK);wall(x-.32,1.0,x+.32,1.6,z-.695,'glow',(.9,.9,1.))
    def hats(a,b,y,z):
        for q in np.arange(a+.15,b-.1,.3):c=pick([(.9,.3,.4),(.3,.5,.9),(.95,.8,.3),(.2,.2,.24)]);S.tube((q,y,z),(q,y+.015,z),.13,n=10,tint=c,caps='b');S.tube((q,y+.01,z),(q,y+.11,z),.08,.07,8,tint=c,caps='b')
    lcase(-3.,2.6,(.8,1.2,1.6,2.),.32,[hats],price=False);S.box((w-.06,.9,-4.2),(w-.02,2.2,-1.8),'plain',INK,'xYyZz');side(w-.065,-4.1,-1.9,1.,2.1,'glass',(.95,.95,.95),False);[S.sign(f'poster{i%4+1}',(w*.25+i*.7,1.9,-d+.02),(1,0,0),(0,1,0),.01) for i in range(0)];S.out=[('sign_sale',.85),('chair_steel',.1)]
@shop('estate',wall=('plain',(.95,.93,.86)),floor=('wood',(.9,.84,.78)),icon='home',snd=WOOD_)
def estate(w,d):
    S.box((w/2-.9,.70,-d+1.6),(w/2+.9,.75,-d+2.4),'wood',(.62,.44,.32));S.box((w/2-.85,KERB,-d+1.65),(w/2+.85,.70,-d+2.35),'wood',(.55,.38,.28),'XxZz');solid(w/2-.9,-d+1.6,w/2+.9,-d+2.4,0,.8);screen(w/2-.4,.90,-d+1.85,.55,3,180);put('chair_office',w/2,-d+1.,0);sofa(1.,-3.4,2.,90,(.22,.24,.28));S.box((2.,.42,-4.),(2.6,.46,-2.8),'wood',(.6,.44,.32));S.box((2.1,KERB,-3.9),(2.5,.42,-2.9),'wood',(.5,.36,.26),'XxZz');solid(2.,-4.,2.6,-2.8,0,.46)
    S.box((.8,1.1,-d+.02),(w-.8,2.5,-d+.05),'plain',(.92,.94,.90),'Z')
    with small():[S.box((1.+R.random()*(w-2.4),1.2+R.random()*1.1,-d+.052),(1.+0,1.2,-d+.054),'plain',WHITE,'') for _ in range(1)];[wall(a,b,a+u,b+v,-d+.055,'plain',pick([(.80,.86,.72),(.92,.84,.62),(.70,.80,.90),(.90,.74,.70)])) for a in np.arange(1.,w-1.8,.72) for b,u,v in((1.2,.6,.5),(1.8,.6,.55))]
    rcase(w,-3.6,2.2,Y5,.30,[lambda a,b,y,z:books(a,b,y,z,.28)]);plants((w-.6,-1.),(.6,-d+.7));S.out=[('pot',.1),('sign_menu',.85)]
KINDS=[n for n in SHOP]
