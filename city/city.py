"""The town, 288 x 128 m: a main road, two back streets, four cross roads, alleys, a park and a block of flats. Every shop and house can be entered."""
from core import *
import shops
SEE=(1,1,.9)                                                                   # shop glass: a painted room from afar, clear when near
XB=[(-144,-102),(-90,-38),(-26,26),(38,90),(102,144)];MAIN,FAC=5.5,9.5;DEEP=11.;BK0,BK1=38.,45.;ZEND=64.
HOUSES=[];INT=[];ROOMK=[];CROSS=[-96,-32,32,96]
def base(on=True):S.grp=-2 if on else -1
STY=dict(brick=('brick',[(1,1,1),(.86,.80,.80),(1.08,1.,.92)]),stucco=('stucco',[(.95,.90,.80),(.80,.86,.86),(.96,.84,.74),(.88,.86,.92),(.92,.94,.90)]),tile=('tiles',[(1,.98,.94),(.90,.80,.72),(.82,.88,.92)]),stone=('concrete',[(1.1,1.1,1.12),(.92,.94,1.),(1.1,1.04,.96)]),dark=('plain',[(.24,.26,.29),(.32,.28,.26)]))
def grid(w,y0,H,n,ww,wm,wt,style,rail=False,ac=.3,fh=1.45,sill=.95):
    """Upper floors of one side: n windows a floor, wall in strips between them."""
    lo=y0;fl=round((H-y0)/FLOOR)
    for f in range(fl):
        a0=y0+f*FLOOR+sill;a1=a0+fh;wall(0,lo,w,a0,0,wm,wt);x=0
        for i in range(n):
            a=w*(i+.5)/n-ww/2;wall(x,a0,a,a1,0,wm,wt);window(a,a0,a+ww,a1,wm,wt,(2 if rail and i%2==f%2 else 0)+style,R.random()<ac and f>0);x=a+ww
        wall(x,a0,w,a1,0,wm,wt);lo=a1
        if f and style==1:
            with small():S.box((0,y0+f*FLOOR-.08,0),(w,y0+f*FLOOR+.10,.07),'concrete',(1.05,1.03,1.),'YyZ')
    return lo
def curtain(w,y0,H,wm,wt):
    """Glass front with fins."""
    fl=round((H-y0)/FLOOR);n=max(3,round(w/1.5))
    for f in range(fl):
        b=y0+f*FLOOR;wall(0,b,w,b+.75,0,wm,wt);wall(0,b+.75,w,b+FLOOR,-.10,'glass')
        with small():S.box((0,b+.70,-.1),(w,b+.80,.06),'plain',FR,'YyZ')
    with small():
        for i in range(n+1):x=min(w-.04,max(.04,w*i/n));S.box((x-.04,y0,-.10),(x+.04,H,.16),'plain',(.80,.80,.78) if wt[0]<.4 else FR,'XxZ')
    return H
def roofs(w,d,H,wm,wt,kind):
    P=H+.55
    for a,b,n in((A(0,0,0),A(w,0,0),1),(A(w,0,-d),A(0,0,-d),1)):
        with S.at(a,rot((0,1,0),0 if n and a[2]==0 else 180)):wall(0,H,w,P,0,wm,wt);S.quad([(w,P,-.22),(w,H,-.22),(0,H,-.22),(0,P,-.22)],wm,wt)
    side(0,-d,0,H,P,wm,wt,False);side(w,-d,0,H,P,wm,wt);side(.22,-d,0,H,P,wm,wt);side(w-.22,-d,0,H,P,wm,wt,False)
    for x0,z0,x1,z1 in((-.05,-.25,w+.05,.06),(-.05,-d-.06,w+.05,-d+.25),(-.05,-d+.25,.25,-.25),(w-.25,-d+.25,w+.05,-.25)):S.box((x0,P,z0),(x1,P+.10,z1),'concrete',(1.05,1.03,1.),'YyXxZz')
    flat(0,-d,w,0,H,'concrete',(.62,.74,.66) if kind=='green' else (.82,.82,.82))
    for x0,z0,x1,z1 in((0,-.22,w,0),(0,-d,w,-d+.22),(0,-d,.22,0),(w-.22,-d,w,0)):solid(x0,z0,x1,z1,H,P+.10,cam=0)
    if kind in('tank','green'):
        c=(w*.70,-d*.55);S.tube((c[0],H+.5,c[1]),(c[0],H+1.9,c[1]),.85,n=12,tint=(.82,.72,.22) if R.random()<.5 else (.22,.42,.66),caps='b');S.box((c[0]-.7,H,c[1]-.7),(c[0]+.7,H+.5,c[1]+.7),'concrete',(1,1,1),'XxZz');solid(c[0]-.8,c[1]-.8,c[0]+.8,c[1]+.8,H,H+1.9)
    if kind in('hut','green'):S.box((w*.12,H,-d+1.),(w*.12+2.8,H+2.4,-d+4.),'stucco',(.92,.88,.80),'XxZz');S.box((w*.12-.15,H+2.4,-d+.85),(w*.12+2.95,H+2.52,-d+4.15),'concrete');solid(w*.12,-d+1.,w*.12+2.8,-d+4.,H,H+2.52)
    if kind=='ac':
        for i in range(3):S.box((1.2+i*1.7,H,-4.),(2.4+i*1.7,H+1.1,-3.),'plain',(.80,.81,.80),'XxYZz');solid(1.2+i*1.7,-4.,2.4+i*1.7,-3.,H,H+1.1)
    with small():
        if R.random()<.5:S.bar((w*.45,H,-2.),(w*.45,H+3.,-2.),.03,tint=(.6,.6,.6));[S.bar((w*.45-.5+.1*k,H+2.1+.25*k,-2.),(w*.45+.5-.1*k,H+2.1+.25*k,-2.),.02,tint=(.6,.6,.6)) for k in range(4)]
def rear(w,d,H,wm,wt,door=None):
    """Side towards the alley: door, few windows, pipes, meters."""
    with S.at((w,0,-d),rot((0,1,0),180)):
        x=door if door else w*.3;wall(0,KERB,x-.5,3.6,0,wm,wt);wall(x+.5,KERB,w,3.6,0,wm,wt);wall(x-.5,2.25,x+.5,3.6,0,wm,wt);S.box((x-.5,KERB,-.04),(x+.5,2.25,.0),'plain',pick([(.28,.36,.34),(.45,.24,.18),(.40,.42,.45)]),'Z')
        with small():
            S.box((x+.34,1.05,-.06),(x+.40,1.2,.02),'plain',CHROME);S.box((x-.7,2.4,0),(x+.7,2.46,.6),'plain',(.35,.37,.38));S.box((x-.12,2.62,0),(x+.12,2.78,.12),'glow',(1,.85,.6),'ZXxYy')
            for i in range(3):S.box((w*.62+i*.42,1.25,0),(w*.62+.32+i*.42,1.70,.16),'plain',(.66,.68,.66),'XxYyZ');S.disc_front((w*.62+.16+i*.42,1.52,.165),.09,8,(.85,.88,.9))
            S.tube((w*.62+.16,1.7,.06),(w*.62+.16,H,.06),.03,n=5,tint=(.6,.6,.58));S.tube((w-.3,KERB,.08),(w-.3,H+.3,.08),.055,n=6,tint=(.70,.70,.66));acunit(w*.88,.55)
        if H>4:wall(0,grid(w,3.6,H,max(1,round(w/4.6)),1.1,wm,wt,0,ac=.5),w,H,0,wm,wt)
def flank(w,d,H,wm,wt,right):
    with S.at((w,0,0) if right else (0,0,-d),rot((0,1,0),90 if right else -90)):
        wall(0,KERB,d,3.6,0,wm,wt)
        if H>4:wall(0,grid(d,3.6,H,2,1.1,wm,wt,0,ac=.2),d,H,0,wm,wt)
def front(w,kind,o,wm,wt,style,sign,door):
    """Shop front: piers, glass with a gap for the way in, board."""
    p=.5;y1=2.72;gap=.95;a0,a1=p,w-p
    if o['front']=='open':gap=9
    for a,b in((0,p),(w-p,w)):wall(a,KERB,b,3.6,0,wm,wt);S.quad([(b,y1,0),(b,KERB,0),(b,KERB,-.22),(b,y1,-.22)] if a==0 else [(a,y1,-.22),(a,KERB,-.22),(a,KERB,0),(a,y1,0)],wm,wt);solid(a,-.22,b,0,0,3.6)
    wall(p,y1,w-p,3.6,0,wm,wt);S.quad([(p,y1,0),(p,y1,-.22),(w-p,y1,-.22),(w-p,y1,0)],'plain',(.5,.5,.5));solid(0,-.22,w,0,y1,3.6)
    segs=[(a0,door-gap),(door+gap,a1)]
    for a,b in segs:
        if b-a<.3:continue
        n=max(1,round((b-a)/1.5));low=.42 if style%2 else .16
        with small():
            S.box((a,KERB,-.20),(b,low,-.06),'terrazzo' if style%3==0 else 'plain',(.9,.9,.9) if style%3==0 else FR,'YZz')
            for i in range(n+1):x=a+(b-a)*i/n;S.box((max(a,x-.035),low,-.17),(min(b,x+.035),y1,-.08),'plain',FR,'XxZz')
            S.box((a,y1-.09,-.17),(b,y1,-.08),'plain',FR,'yZz')
            for i in range(n):x0=a+(b-a)*i/n+.035;x1=a+(b-a)*(i+1)/n-.035;wall(x0,low,x1,y1-.09,-.13,'glass',SEE)
            if b-a>1.6:S.box((a+.15,1.15,-.125),(b-.15,1.21,-.12),'plain',pick([(.85,.85,.82),(.80,.24,.18),(.20,.45,.36)]),'Z')
        solid(a,-.22,b,-.04,0,y1)
    if gap<9:
        with small():
            for x in(door-gap,door+gap):S.box((x-.05,KERB,-.18),(x+.05,y1,-.04),'plain',FR,'XxZz')
            S.box((door-gap,2.36,-.18),(door+gap,2.46,-.04),'plain',FR,'YyZz');wall(door-gap,2.46,door+gap,y1,-.12,'glass',SEE);S.box((door-gap+.1,KERB,.12),(door+gap-.1,KERB+.02,.72),'fabric',(.22,.24,.25),'YZXx')
            S.sign('open',(door+gap+.42,1.72,-.112),(1,0,0),(0,1,0),.42)
    else:
        with small():S.box((p,y1-.32,-.20),(w-p,y1,.02),'shutter',(.72,.74,.76),'yZz')
    if sign:
        sw=min(w-.4,6.6);h=sw*88/512;S.box((w/2-sw/2-.06,3.0,0),(w/2+sw/2+.06,3.0+h+.12,.17),'plain',(.10,.10,.11),'XxYyZ');S.sign(sign,(w/2,3.06+h/2,.176),(1,0,0),(0,1,0),sw)
        with small():
            for x in np.arange(w/2-sw/2+.6,w/2+sw/2,1.5):S.bar((x,3.0+h+.12,.1),(x,3.0+h+.34,.55),.022,tint=INK);S.box((x-.10,3.0+h+.30,.50),(x+.10,3.0+h+.36,.66),'plain',INK);flat(x-.08,.51,x+.08,.65,3.0+h+.298,'glow',(1,.86,.62),True)
def interior(w,d,wm,wt,fm,ft):
    """Shell of the room, seen from inside."""
    k=KERB;flat(0,-d,w,0,k,fm,ft);flat(0,-d,w,0,TOP,'plain',(.92,.91,.89),True);wall(0,k,w,TOP,-d,wm,wt);side(0,-d,0,k,TOP,wm,wt);side(w,-d,0,k,TOP,wm,wt,False);S.quad([(w,TOP,0),(w,2.72,0),(0,2.72,0),(0,TOP,0)],wm,wt)
    for a,b in((0,.3),(w-.3,w)):S.quad([(b,2.72,0),(b,k,0),(a,k,0),(a,2.72,0)],wm,wt)
PAINTS=[(.80,.81,.82),(.90,.90,.88),(.09,.10,.11),(.13,.22,.36),(.60,.08,.07),(.34,.36,.38),(.70,.62,.44),(.16,.34,.30),(.06,.07,.08),(.95,.72,.10),(.16,.32,.62),(.85,.42,.10)]
def paint_no(c):return int(np.argmin([sum((a-b)**2 for a,b in zip(c,p)) for p in PAINTS]))
def car(x,z,kind,paint,turn=0,lightbar=None,ground=0.):put(f'{lightbar or kind}:{paint_no(paint)}',x,z,turn+90,ground)
def truck(x,z,paint,turn=0):put(f'truck:{paint_no(paint)}',x,z,turn+90,0)
TREES=[];_tree=tree
def tree(x,z,h,r,seed=0,grate=True,hue=0):
    Q,o=S.M[-1];p=Q@A(x,0,z)+o;TREES.append((p[0],p[2],h,r,hue));_tree(x,z,h,r,seed,grate,hue)
def book(name,x0,z0,x1,z1,H,wt):
    """Keep the outline for the map and the distant picture."""
    Q,o=S.M[-1];a,b=Q@A(x0,0,z0)+o,Q@A(x1,0,z1)+o;HOUSES.append((min(a[0],b[0]),min(a[2],b[2]),max(a[0],b[0]),max(a[2],b[2]),H,*wt,MAT[S.wm]))
AW=[('fabric',(.17,.36,.33)),('fabric',(.52,.18,.14)),('stripes',(1,1,1)),('fabric',(.20,.24,.34)),('fabric',(.80,.56,.16))]
def store(kind,w,floors,ex):
    """A house with a shop on the ground floor. ex: open sides l, r."""
    d=DEEP;f,o=shops.SHOP[kind];o={**shops.LOOK,**o};sn=pick(list(STY)) if floors>1 else pick(['brick','stucco','tile']);wm,L=STY[sn];S.wm=wm;wt=pick(L);H=3.6+FLOOR*(floors-1);st=int(R.integers(0,6));S.door=w*pick([.28,.5,.72]) if w>8.5 else w*.5;S.out=[];S.pole=0;S.boxes=1;door=S.door
    front(w,kind,o,wm,wt,st,kind,door);flat(.3,-.23,w-.3,.01,KERB,*o['floor']);T_=(wt[0]*.9,)*3
    if floors>1:
        if sn in('dark','stone') and st%2==0:curtain(w,3.6,H,wm,wt)
        else:lo=grid(w,3.6+.5,H+.5,max(2,round(w/2.7)),1.35,wm,wt,st%2,st%3==0,.3,sill=.72) if 0 else grid(w,3.6,H,max(2,round(w/2.7)),1.35,wm,wt,st%2,st%3==0,.3,1.30,1.12);wall(0,lo,w,H,0,wm,wt)
        with small():
            for g in range(1,floors-1):
                if R.random()<.8:n=f'u{int(R.integers(1,17))}';x=w*pick([.3,.5,.7]);S.box((x-1.25,3.6+g*FLOOR-.30,0),(x+1.25,3.6+g*FLOOR+.42,.10),'plain',INK,'XxYy');S.sign(n,(x,3.6+g*FLOOR+.06,.105),(1,0,0),(0,1,0),2.46,.72)
            if floors>1:blade(kind,.42 if st%2 else w-.42,4.75,1.75)
    if st%3!=2 and o['front']!='open' and w<13:awning(door-1.5 if st%2 else .3,door+1.5 if st%2 else w-.3,2.50,*pick(AW))
    if S.pole or kind=='hair':
        x=w-.25
        with small():S.tube((x,1.4,.16),(x,2.3,.16),.09,n=8,tint=WHITE,caps='ab');[S.tube((x,1.48+i*.2,.16),(x,1.56+i*.2,.16),.093,n=8,tint=(.85,.10,.12) if i%2 else (.10,.25,.70)) for i in range(4)]
    roofs(w,d,H,wm,wt,pick(['tank','hut','green','ac','none']));rear(w,d,H,wm,wt)
    for c,rt in(('l',False),('r',True)):
        if c in ex:flank(w,d,H,wm,wt,rt)
    solid(0,-d,.22,0,0,H);solid(w-.22,-d,w,0,0,H);solid(0,-d,w,-d+.22,0,H);solid(.2,-d+.2,w-.2,-.2,TOP,H)
    INT.append(None);ROOMK.append(kind);S.grp=len(INT)-1
    with S.at((.22,0,-.22)):
        W,D=w-.44,d-.44;S.door=door-.22;solid(0,-D,W,0,-1,KERB,o['snd']);interior(W,D,*o['wall'],*o['floor']);shops.lights(W,D,o['lamps']);f(W,D);Q,oo=S.M[-1];INT[S.grp]=tuple(Q@A(W/2,1.5,-D/2)+oo)
    S.grp=-1
    for n,x in S.out:
        if abs(x*w-door)>1.25 or o['front']=='open':put(n,x*w,.75+.35*R.random(),(4*R.random()-2)*9)
    poi(o.get('icon','shop'),door,-3.);book(kind,0,-d,w,0,H,wt)
LV=[KERB,3.6,6.8,10.]
def stairs(x0,x1,z0,z1,lv,n1,hut=False):
    """Two flights to and fro between levels; z0 near the hall, z1 at the back landing."""
    xm=(x0+x1)/2;c=('concrete',(1.05,1.04,1.02))
    for k in range(n1):
        a,b=lv[k],lv[k+1];n=9;h=(b-a)/(2*n);run=(z0-z1-1.25)/n;mid=a+h*n
        for i in range(n):
            y=a+h*(i+1);z=z0-run*i;S.box((x0,y-h-.02,z-run),(xm-.04,y,z),*c,'YZXyz');solid(x0,z-run-.01,xm-.04,z,(0 if k==0 else y-.32),y);y=mid+h*(i+1)
            if i<n:z=z1+1.25+run*i;S.box((xm+.04,y-h-.02,z),(x1,y,z+run),*c,'YzxyZ');solid(xm+.04,z,x1,z+run+.01,y-.32,y)
        S.box((x0,mid-h-.02,z1),(x1,mid,z1+1.25),*c,'YyZ');solid(x0,z1,x1,z1+1.25,mid-.3,mid)
        with small():
            for i in range(0,n+1,2):z=z0-run*i;S.bar((xm-.10,a+h*i,z),(xm-.10,a+h*i+.95,z),.022,tint=DARK);z=z1+1.25+run*i;S.bar((xm+.10,mid+h*i,z),(xm+.10,mid+h*i+.95,z),.022,tint=DARK)
            S.bar((xm-.10,a+.95,z0),(xm-.10,mid+.95,z0-run*n),.05,mat='wood',tint=(.6,.42,.3));S.bar((xm+.10,mid+.95,z1+1.25),(xm+.10,b+.95,z0),.05,mat='wood',tint=(.6,.42,.3));side(x0+.02,z1+.35,z1+.90,mid+1.95,mid+2.13,'glow',(1,.93,.82));S.box((x0,mid+1.91,z1+.31),(x0+.018,mid+2.17,z1+.94),'plain',DARK,'XYyZz')
        solid(xm-.06,z1+1.25,xm+.06,z0,a,b+.9,cam=0)
    solid(xm+.04,z1,x1,z0-1.4,0,1.9,cam=0);S.quad([(xm+.04,2.7,z0-1.4),(xm+.04,KERB,z0-1.4),(x1,KERB,z0-1.4),(x1,2.7,z0-1.4)],'stucco',(.9,.88,.84))
def dwelling(x0,x1,y,mir,seed):
    """A furnished flat between x0 and x1, z -10.78 .. -.22; its door is on the stair side."""
    q=np.random.default_rng(seed);W=x1-x0;ww=pick([(.94,.92,.87),(.90,.93,.92),(.95,.90,.84)]);fl=pick([('planks',(.95,.86,.78)),('wood',(.95,.86,.76))]);h=2.62;c=pick([(.34,.42,.40),(.52,.30,.24),(.30,.34,.46),(.70,.62,.50)])
    with S.at((x0 if not mir else x1,y,0),np.eye(3)):
        s=-1 if mir else 1;X=lambda a:(a*s);bx=lambda a,b,*r,**k:S.box((min(X(a[0]),X(b[0])),a[1],a[2]),(max(X(a[0]),X(b[0])),b[1],b[2]),*r,**k);so=lambda a,z0,b,z1,lo,hi,m=STONE,cam=None:solid(min(X(a),X(b)),z0,max(X(a),X(b)),z1,lo,hi,m,cam)
        # shell: a runs from the outer wall (0) to the stair side (W)
        f0,f1=sorted((X(0),X(W)));flat(f0,-10.78,f1,-.22,.0,*fl);flat(f0,-10.78,f1,-.22,h,'plain',(.95,.94,.92),True);wall(f0,0,f1,h,-10.78,'plain',ww);side(X(0),-10.78,-.22,0,h,'plain',ww,s>0)
        for a,b in((-10.78,-3.3),(-2.3,-.22)):side(X(W),a,b,0,h,'plain',ww,s<0)
        side(X(W),-3.3,-2.3,2.1,h,'plain',ww,s<0);g0,g1=sorted((X(W/2-1.2),X(W/2+1.2)))
        for a,b,c0,c1 in((f0,g0,0,h),(g1,f1,0,h),(g0,g1,0,.9),(g0,g1,2.3,h)):S.quad([(b,c1,-.22),(b,c0,-.22),(a,c0,-.22),(a,c1,-.22)],'plain',ww)
        zp=-6.7;bx((0,0,zp-.05),(W*.46,h,zp+.05),'plain',ww,'Zz');bx((W*.46+.95,0,zp-.05),(W,h,zp+.05),'plain',ww,'ZzXx');bx((W*.46,2.1,zp-.05),(W*.46+.95,h,zp+.05),'plain',ww,'Zzy');so(0,zp-.06,W*.46,zp+.06,0,h);so(W*.46+.95,zp-.06,W,zp+.06,0,h);bx((W*.46-.05,0,zp-.05),(W*.46,h,zp+.05),'plain',ww,'Xx')
        for z in(-2.8,-5.,-8.8):flat(X(W/2)-.4,z-.2,X(W/2)+.4,z+.2,h-.02,'glow',(1,.92,.80),True)
        # living room
        flat(min(X(.7),X(3.4)),-3.3,max(X(.7),X(3.4)),-1.0,.012,'fabric',tuple(.55*v+.3 for v in c));sofa(X(.62),-2.2,2.,90 if s>0 else -90,c,y=-KERB);bx((1.7,.36,-2.7),(2.5,.40,-1.7),'wood',(.70,.52,.40));bx((1.78,0,-2.6),(2.42,.36,-1.8),'wood',(.6,.44,.32),'XxZz');so(1.7,-2.7,2.5,-1.7,0,.4)
        bx((W-.45,0,-1.95),(W-.05,.45,-.35),'wood',(.62,.46,.34),'XxYZz');so(W-.45,-1.95,W-.05,-.35,0,.5);screen(X(W-.18),.52,-1.15,1.15,int(q.integers(0,5)),-90 if s>0 else 90,False,.66)
        for k in range(2):picture(f'poster{int(q.integers(1,5))}',0,0,0,.5) if 0 else None
        with S.at((X(.012),1.65,-2.2),rot((0,1,0),90 if s>0 else -90)):S.sign(f'poster{int(q.integers(1,5))}',(0,0,.01),(1,0,0),(0,1,0),.62);S.sign(f'poster{int(q.integers(1,5))}',(.85,0,.01),(1,0,0),(0,1,0),.62)
        with small():S.tube((X(.4),0,-.6),(X(.4),1.5,-.6),.015,n=5,tint=INK);S.tube((X(.4),1.5,-.6),(X(.4),1.75,-.6),.17,.10,8,'glow',(.9,.70,.45))
        # kitchen
        bx((.02,0,-6.6),(.62,.86,-4.0),'plain',(.90,.90,.87),'XxZz');bx((.0,.86,-6.62),(.65,.90,-3.98),'terrazzo',(.9,.88,.86));bx((.02,1.45,-6.6),(.36,2.2,-4.0),'plain',(.62,.70,.66),'XxyYZz');so(0,-6.62,.65,-3.98,0,.9);so(0,-6.6,.36,-4.,1.45,2.2,cam=0);so(.24,-.76,.56,-.44,0,1.75,cam=0);bx((.02,0,-3.9),(.70,1.78,-3.2),'plain',(.80,.82,.84),'XxYZz');so(0,-3.9,.7,-3.2,0,1.8)
        with small():
            bx((.12,.902,-6.3),(.55,.91,-5.7),'plain',INK,'Y');[S.disc((X(a),.914,z),.09,8,tint=(.45,.10,.05)) for a in(.24,.43) for z in(-6.15,-5.85)];S.tube((X(.33),.91,-6.05),(X(.33),1.05,-6.05),.10,n=8,tint=CHROME,caps='b');bx((.14,.90,-4.9),(.52,.905,-4.4),'plain',(.4,.42,.44),'Y');S.bar((X(.10),.9,-4.65),(X(.10),1.15,-4.65),.025,tint=CHROME);S.bar((X(.10),1.15,-4.65),(X(.28),1.12,-4.65),.025,tint=CHROME)
            for i in range(4):bottle(X(.12),.90,-5.5+.10*i,.03,.20,pick([(.4,.2,.1),(.8,.7,.3),(.2,.4,.2)]))
        put('table_round',X(W*.60),-5.3,0,0);put('chair_wood',X(W*.60),-4.6,180,0);put('chair_wood',X(W*.60),-6.0,0,0)
        # bedroom
        bed(X(.62),-9.7+.05,0,pick([(.62,.78,.86),(.90,.72,.66),(.70,.66,.84),(.80,.82,.62)]),-KERB);bx((W-.75,0,-10.75),(W-.05,2.1,-8.9),'wood',(.80,.66,.52),'XxYZz');so(W-.75,-10.78,W-.05,-8.9,0,2.1);bx((1.3,0,-10.75),(1.75,.5,-10.3),'wood',(.7,.54,.42),'XxYZz');so(1.3,-10.78,1.75,-10.3,0,.5)
        with small():S.tube((X(1.52),.5,-10.52),(X(1.52),.62,-10.52),.05,n=6,tint=CHROME);S.tube((X(1.52),.62,-10.52),(X(1.52),.82,-10.52),.11,.07,7,'glow',(1.,.74,.42));[bx((W-.78,.9,-9.86+k*.08),(W-.75,1.1,-9.83+k*.08),'plain',CHROME,'XxYZz') for k in(0,1)]
        S.box((X(W/2)-.6,.70,-7.35),(X(W/2)+.4,.74,-6.8),'wood',(.85,.72,.58)) if 0 else None
from shops import picture,bed
def villa(w,floors,ex,name,wt=None,tall=False):
    """Block of flats: lobby, stairs, two flats on each of the two upper floors, and for the low ones the roof."""
    d=DEEP;S.wm='brick' if not tall else 'stucco';wm,wt=('brick',(1.,.95,.92)) if not tall else ('stucco',wt or (.93,.92,.90));H=3.6+FLOOR*(floors-1);xm=w/2;s0,s1=xm-1.45,xm+1.45;door=xm;S.door=door;top=LV[3] if floors==3 else H
    wall(0,KERB,xm-1.6,3.6,0,wm,wt);wall(xm+1.6,KERB,w,3.6,0,wm,wt);wall(xm-1.6,2.7,xm+1.6,3.6,0,wm,wt);S.quad([(xm-1.6,2.7,0),(xm-1.6,2.7,-.22),(xm+1.6,2.7,-.22),(xm+1.6,2.7,0)],'plain',(.6,.6,.6))
    S.box((xm-2.1,2.75,0),(xm+2.1,2.95,1.5),'concrete',(1.05,1.03,1.));S.sign(name,(xm,3.30,.02),(1,0,0),(0,1,0),3.2)
    for s in(-1,1):S.box((xm+s*1.6-.07,KERB,-.22),(xm+s*1.6+.07,2.7,.02),'plain',FR,'XxZz');S.box((xm+s*1.95-.06,KERB,1.3),(xm+s*1.95+.06,2.75,1.42),'plain',FR,'XxZz');solid(xm+s*1.95-.06,1.3,xm+s*1.95+.06,1.42,0,2.7,cam=0)
    solid(0,-.22,xm-1.6,0,0,3.6);solid(xm+1.6,-.22,w,0,0,3.6);solid(xm-1.6,-.22,xm+1.6,0,2.7,3.6)
    for x in(w*.13,w*.80):window(x,1.1,x+1.1,2.3,wm,wt,1)
    flat(xm-1.6,-.23,xm+1.6,.01,KERB,'terrazzo',(1,.98,.95));lo=3.6
    for f in range(1,floors):                                                   # front: big window of each living room, small ones by the stairs, balconies
        y=3.6+(f-1)*FLOOR;a0,a1=y+.9,y+2.3;wall(0,lo,w,a0,0,wm,wt);x=0;fc=[s0/2+.07,w-s0/2-.07]
        for c,hw in((fc[0],1.2),(xm,.55),(fc[1],1.2)):
            wall(x,a0,c-hw,a1,0,wm,wt);x=c+hw;real=f<3 and hw>1
            if not real:window(c-hw,a0,c+hw,a1,wm,wt,1);continue
            for P in([(c-hw,a1,0),(c-hw,a0,0),(c-hw,a0,-.22),(c-hw,a1,-.22)],[(c+hw,a1,-.22),(c+hw,a0,-.22),(c+hw,a0,0),(c+hw,a1,0)],[(c-hw,a1,0),(c-hw,a1,-.22),(c+hw,a1,-.22),(c+hw,a1,0)],[(c-hw,a0,-.22),(c-hw,a0,0),(c+hw,a0,0),(c+hw,a0,-.22)]):S.quad(P,wm,wt)
            wall(c-hw,a0,c+hw,a1,-.12,'glass',SEE)
            with small():[S.box((q-.03,a0,-.15),(q+.03,a1,-.09),'plain',(.92,.92,.90),'XxZz') for q in(c-hw+.03,c,c+hw-.03)]
            solid(c-hw,-.2,c+hw,0,a0,a1)
        wall(x,a0,w,a1,0,wm,wt);lo=a1
        for c in fc:
            S.box((c-1.6,y-.16,0),(c+1.6,y-.02,1.05),'concrete',(1.05,1.03,1.),'XxYyZ');solid(c-1.6,0,c+1.6,1.05,y-.16,y-.02)
            with small():
                S.box((c-1.6,y+.92,1.0),(c+1.6,y+.97,1.05),'plain',(.25,.26,.27),'YyZz')
                for i in range(14):a=c-1.58+i*3.16/13;S.box((a-.012,y-.02,1.01),(a+.012,y+.92,1.035),'plain',(.25,.26,.27),'XxZz')
                for q in(c-1.6,c+1.57):S.box((q,y+.92,0),(q+.03,y+.97,1.05),'plain',(.25,.26,.27),'XxYy');S.box((q,y+.45,0),(q+.03,y+.49,1.05),'plain',(.25,.26,.27),'XxYy')
                if R.random()<.7:[S.tube((c-1.2+k*.5,y-.02,.7),(c-1.2+k*.5,y+.22,.7),.10,.14,7,tint=(.72,.40,.28)) or plant(c-1.2+k*.5,y+.2,.7,.34,n=2,seed=k) for k in range(int(R.integers(1,4)))]
                else:S.bar((c-1.4,y+1.9,.7),(c+1.4,y+1.9,.7),.02,tint=(.8,.8,.8));[S.both([(c-1.2+k*.6,y+1.9,.7),(c-1.2+k*.6,y+1.1,.7),(c-.75+k*.6,y+1.1,.7),(c-.75+k*.6,y+1.9,.7)],'fabric',pick([(.9,.9,.86),(.4,.55,.75),(.85,.5,.45),(.9,.8,.4)])) for k in range(4)]
    wall(0,lo,w,H,0,wm,wt);rear(w,d,H,wm,wt,w*.16)
    for c,rt in(('l',False),('r',True)):
        if c in ex:flank(w,d,H,wm,wt,rt)
    solid(0,-d,.22,0,0,H);solid(w-.22,-d,w,0,0,H);solid(0,-d,w,-d+.22,0,H);solid(0,-.22,w,0,3.6,H,cam=0);INT.append(None);ROOMK.append('villa');S.grp=len(INT)-1;Q,oo=S.M[-1];INT[S.grp]=tuple(Q@A(w/2,4.5,-d/2)+oo);ww=('stucco',(.96,.95,.92));zs,zb=-5.2,-9.6
    # lobby
    a,b=xm-3.6,xm+3.6;flat(a,-5.2,b,-.22,KERB,'terrazzo',(1,.98,.95));flat(s0,zb,s1,-5.2,KERB,'terrazzo',(1,.98,.95));flat(a,-5.2,b,-.22,3.3,'plain',(.94,.93,.91),True);side(a,-5.2,-.22,KERB,3.3,*ww);side(b,-5.2,-.22,KERB,3.3,*ww,right=False);wall(a,KERB,s0,3.3,-5.2,*ww);wall(s1,KERB,b,3.3,-5.2,*ww);solid(a-.2,-5.4,a,0,0,3.4);solid(b,-5.4,b+.2,0,0,3.4);solid(a,-5.4,s0,-5.2,0,3.4);solid(s1,-5.4,b,-5.2,0,3.4)
    S.quad([(xm-1.6,3.3,-.22),(xm-1.6,KERB,-.22),(a,KERB,-.22),(a,3.3,-.22)],*ww);S.quad([(b,3.3,-.22),(b,KERB,-.22),(xm+1.6,KERB,-.22),(xm+1.6,3.3,-.22)],*ww);S.quad([(xm+1.6,3.3,-.22),(xm+1.6,2.7,-.22),(xm-1.6,2.7,-.22),(xm-1.6,3.3,-.22)],*ww);solid(0,-d,w,-.2,-1,KERB)
    panel(xm,-1.6,y=3.29);panel(xm,-4.,y=3.29);S.box((a+.01,1.0,-4.6),(a+.25,2.0,-2.6),'plain',(.70,.72,.74),'XxYyZz');solid(a,-4.6,a+.25,-2.6,.8,2.)
    with small():
        for i in range(5):
            for j in range(3):side(a+.252,-4.56+i*.39,-4.22+i*.39,1.05+j*.31,1.31+j*.31,'plain',(.82,.84,.86));side(a+.255,-4.50+i*.39,-4.28+i*.39,1.24+j*.31,1.27+j*.31,'plain',INK)
    put('pot',b-.5,-.8);put('pot',a+.5,-.8,40);put('bike',b-.5,-3.,2);put('kick',b-1.1,-4.4,30);S.sign('poster3',(s0-1.05,1.9,-5.19),(1,0,0),(0,1,0),.7)
    # stair well and halls
    n1=3 if floors==3 else 2;zw=zb;yt=top+(2.5 if floors==3 else 0) if floors==3 else LV[2]+2.95
    side(s0,zw,zs,KERB,yt,*ww);side(s1,zw,zs,KERB,yt,*ww,right=False);wall(s0,KERB,s1,yt,zw,*ww);solid(s0-.12,zw,s0,zs,0,yt);solid(s1,zw,s1+.12,zs,0,yt);solid(s0,zw-.12,s1,zw,0,yt);stairs(s0,s1,zs,zb,LV,n1)
    for k in(1,2):
        y=LV[k];h=2.62;solid(.2,zs,w-.2,-.2,y-.28,y);solid(.2,-d+.2,s0,zs,y-.28,y,WOOD_);solid(s1,-d+.2,w-.2,zs,y-.28,y,WOOD_);flat(s0,zs,s1,-.22,y,'terrazzo',(.95,.93,.90));flat(s0,zs,s1,-.22,y+2.9,'plain',(.94,.93,.91),True);S.quad([(s0,y,zs),(s0,y-.3,zs),(s1,y-.3,zs),(s1,y,zs)][::-1],*ww);S.quad([(s1,y+2.9,-.22),(s1,y,-.22),(s0,y,-.22),(s0,y+2.9,-.22)],*ww);panel(xm,-2.2,.9,.26,y+2.89)
        for x,rt in((s0,True),(s1,False)):
            for a,b in((zs,-3.3),(-2.3,-.22)):side(x,a,b,y,y+2.9,*ww,right=rt);solid(x-.06,a,x+.06,b,y,y+3.)
            side(x,-3.3,-2.3,y+2.1,y+2.9,*ww,right=rt);flat(x-.09,-3.31,x+.09,-2.29,y+.004,'wood',(.62,.46,.34))
            with small():
                for z in(-3.3,-2.3):S.box((x-.08,y,z-.04),(x+.08,y+2.1,z+.04),'plain',(.35,.28,.24),'XxZz')
                S.box((x-.08,y+2.06,-3.3),(x+.08,y+2.14,-2.3),'plain',(.35,.28,.24),'XxYy')
                e=x+(-.08 if rt else .08);g=x+(-1.02 if rt else 1.02);S.box((min(e,g),y+.01,-3.39),(max(e,g),y+2.05,-3.35),'wood',(.55,.38,.28));solid(min(e,g),-3.40,max(e,g),-3.34,y,y+2.05,WOOD_,cam=0);S.box((g+(.06 if rt else -.10),y+1.0,-3.35),(g+(.10 if rt else -.06),y+1.04,-3.29),'plain',CHROME)
        with S.at((0,0,0)):dwelling(.22,s0-.08,y,False,int(R.integers(0,999)));dwelling(s1+.08,w-.22,y,True,int(R.integers(0,999)))
    if floors!=3:                                                               # the way further up is shut: a wall with a locked door where the next flight would begin
        y=LV[2];S.box((s0,y,zs-.10),(xm+.02,yt,zs),*ww);solid(s0,zs-.12,xm+.04,zs,y,yt);S.box((s0+.25,y,zs),(s0+1.15,y+2.05,zs+.03),'plain',(.34,.40,.42),'XxYZ');S.box((s0+.35,y+.98,zs+.03),(s0+.40,y+1.12,zs+.07),'plain',CHROME,'XxYyZ')
        flat(s0,zb,s1,zs,yt,'plain',(.9,.9,.88),True)
    S.grp=-1
    if floors==3:                                                               # roof with a stair house, a deck and washing
        y=LV[3];S.quad([(s0,y,zs),(s0,y-.32,zs),(s1,y-.32,zs),(s1,y,zs)][::-1],*ww);S.box((s0-.12,y,zs-.12),(xm+.02,y+2.16,zs),*ww,'XZz');solid(s0-.12,zs-.12,xm+.04,zs,y,y+2.5);flat(s0,zb,s1,zs+.05,y+2.49,'plain',(.94,.93,.91),True);flat(0,-d,s0-.1,0,y,'concrete',(.60,.72,.64));flat(s1+.1,-d,w,0,y,'concrete',(.60,.72,.64));flat(s0-.1,zs,s1+.1,0,y,'concrete',(.60,.72,.64));flat(s0-.1,-d,s1+.1,zb-.1,y,'concrete',(.60,.72,.64));solid(0,-d,s0,0,y-.28,y);solid(s1,-d,w,0,y-.28,y);solid(s0,zs,s1,0,y-.28,y);solid(s0,-d,s1,zb,y-.28,y)
        for x,rt in((s0-.12,False),(s1+.12,True)):side(x,zb-.12,zs,y,y+2.5,wm,wt,rt)
        S.quad([(s1+.12,y+2.5,zb-.12),(s1+.12,y,zb-.12),(s0-.12,y,zb-.12),(s0-.12,y+2.5,zb-.12)],wm,wt);S.box((s0-.3,y+2.5,zb-.3),(s1+.3,y+2.65,zs+.25),'concrete',(1.05,1.03,1.));wall(s0-.12,y+2.15,s1+.12,y+2.5,zs,wm,wt);solid(s0-.3,zb-.3,s1+.3,zs+.25,y+2.5,y+2.65)
        P=y+1.05
        for q in(((0,0,0),w,0),((w,0,-d),w,180)):
            with S.at(q[0],rot((0,1,0),q[2])):wall(0,y,w,P,0,wm,wt);S.quad([(w,P,-.2),(w,y,-.2),(0,y,-.2),(0,P,-.2)],wm,wt);S.box((-.04,P,-.24),(w+.04,P+.08,.05),'concrete',(1.05,1.03,1.),'YyZz')
        side(0,-d,0,y,P,wm,wt,False);side(w,-d,0,y,P,wm,wt);side(.2,-d,0,y,P,wm,wt);side(w-.2,-d,0,y,P,wm,wt,False);[S.box((x0,P,-d),(x1,P+.08,0),'concrete',(1.05,1.03,1.),'YyXx') for x0,x1 in((-.04,.24),(w-.24,w+.04))]
        for x0,z0,x1,z1 in((0,-.2,w,0),(0,-d,w,-d+.2),(0,-d,.2,0),(w-.2,-d,w,0)):solid(x0,z0,x1,z1,y,P,cam=0)
        S.box((w-3.7,y,-4.4),(w-.8,y+.35,-1.6),'planks',(.72,.56,.44),'XxYZz');solid(w-3.7,-4.4,w-.8,-1.6,y,y+.35,WOOD_);put('table_round',w-2.2,-3.,0,y+.35);put('stool',w-2.9,-3.1,0,y+.35);put('stool',w-1.6,-2.6,0,y+.35);put('pot',1.,-1.,0,y);put('pot',1.7,-.9,50,y);put('crate',1.2,-9.8,10,y)
        S.tube((1.9,y+.4,-7.),(1.9,y+1.9,-7.),.9,n=12,tint=(.22,.42,.66),caps='b');S.box((1.2,y,-7.7),(2.6,y+.4,-6.3),'concrete',(1,1,1),'XxZz');solid(1.1,-7.8,2.7,-6.2,y,y+1.9)
        with small():
            for z in(-7.,-9.4):
                for x in(w-3.6,w-1.):S.bar((x,y,z),(x,y+1.8,z),.04,tint=(.7,.7,.72))
                S.bar((w-3.6,y+1.78,z),(w-1.,y+1.78,z),.012,tint=(.85,.85,.85));[S.both([(w-3.4+k*.6,y+1.77,z),(w-3.4+k*.6,y+.75,z),(w-2.92+k*.6,y+.75,z),(w-2.92+k*.6,y+1.77,z)],'fabric',pick([(.92,.92,.88),(.45,.60,.78),(.86,.52,.46),(.92,.82,.45)])) for k in range(4)]
    else:roofs(w,d,H,wm,wt,'hut');solid(0,-d,w,0,LV[2]+3.,H)
    poi('home',xm,-3.);book(name,0,-d,w,0,H,wt)
    for s in(-1,1):put('pot',xm+s*2.4,.55)
def row(b,z,face,spec):
    """Fill one block front. spec: kind[:width[:floors]], '|' leaves a passage to the alley."""
    x0,x1=XB[b];x0=max(x0,-140.);x1=min(x1,140.);L=[]
    for t in spec.split():
        if t=='|':L.append(('|',3.,0));continue
        k,*r=t.split(':');L.append((k,float(r[0]) if r else 11.,int(r[1]) if len(r)>1 else int(pick([2,2,3,3,4]))))
    free=sum(l[1] for l in L if l[0]!='|');k=(x1-x0-3.*sum(l[0]=='|' for l in L))/free
    with S.at((x0,0,z) if face>0 else (x1,0,z),rot((0,1,0),0 if face>0 else 180)):
        x=0
        for i,(n,w,f) in enumerate(L):
            w=w if n=='|' else round(w*k,3);ex=('l' if i==0 or L[i-1][0]=='|' or L[i-1][2]<f or 1 else '')+('r' if i==len(L)-1 or L[i+1][0]=='|' or L[i+1][2]<f or 1 else '')
            ex=('l' if i==0 or L[i-1][0]=='|' or L[i-1][2]<f else '')+('r' if i==len(L)-1 or L[i+1][0]=='|' or L[i+1][2]<f else '')
            with S.at((x,0,0)):
                if n=='|':
                    base();flat(0,-DEEP,3,0,KERB+.001,'concrete',(.8,.8,.8));base(False);put('bag',.45,-3.5);put('bag',.55,-4.1,40);put('bin',2.6,-6.5)
                    with small():S.box((.0,2.9,-1.),(3.,3.,-.9),'plain',INK);S.sign('street' if abs(z)<20 else 'street2',(1.5,3.3,-.89),(1,0,0),(0,1,0),2.2)
                elif n=='villa':villa(w,f,ex,'apt2')
                else:store(n,w,f,ex)
            x+=w
# ------------------------------------------------------------------ ground
def ground():
    base();n=18;L=288/n
    for i in range(n):
        a=-144+i*L
        for z0,z1 in((-ZEND,-BK1),(-BK1,-BK0),(-BK0,-MAIN),(-MAIN,0),(0,MAIN),(MAIN,BK0),(BK0,BK1),(BK1,ZEND)):
            if abs(z0+z1)/2 in((BK1+ZEND)/2,(BK0+MAIN)/2):
                for x0,x1 in[(c-6,c+6) for c in CROSS]:
                    u,v=max(a,x0),min(a+L,x1)
                    if v>u:flat(u,z0,v,z1,0,'asphalt',(1,1,1))
            else:flat(a,z0,a+L,z1,0,'asphalt',(1,1,1))
    for x0,x1 in XB:
        for s in(1,-1):
            for z0,z1 in((MAIN,BK0),(BK1,ZEND)):
                a,b=sorted((s*z0,s*z1));solid(x0,a,x1,b,-1,KERB)
                wall(x0,0,x1,KERB,b,'concrete',(1,.98,.95));S.quad([(x1,KERB,a),(x1,0,a),(x0,0,a),(x0,KERB,a)],'concrete',(1,.98,.95));side(x0,a,b,0,KERB,'concrete',(1,.98,.95),False);side(x1,a,b,0,KERB,'concrete',(1,.98,.95))
                k=.22;flat(x0,a,x1,a+k,KERB,'concrete',(1.12,1.10,1.06));flat(x0,b-k,x1,b,KERB,'concrete',(1.12,1.10,1.06));flat(x0,a+k,x0+k,b-k,KERB,'concrete',(1.12,1.10,1.06));flat(x1-k,a+k,x1,b-k,KERB,'concrete',(1.12,1.10,1.06))
                fz=[(z0+k,FAC if z0==MAIN else 47.5)]+([(FAC+2*DEEP+4,BK0-k)] if z0==MAIN else [])
                for u,v in fz:c,e=sorted((s*u,s*v));flat(x0+k,c,x1-k,e,KERB,'paver')
                if z0==MAIN:c,e=sorted((s*(FAC+DEEP),s*(FAC+DEEP+4)));flat(x0+k,c,x1-k,e,KERB,'asphalt',(1.15,1.15,1.15));e0,e1=sorted((s*FAC,s*(FAC+2*DEEP+4)))
                else:c,e=sorted((s*(47.5+DEEP),s*(ZEND-k)));flat(x0+k,c,x1-k,e,KERB,'grass')
    W=(.90,.88,.82);Y=(.92,.70,.16);h=.008
    def dash(x0,x1,z,w=.07,step=5.,l=2.6,c=W):
        x=x0
        while x<x1-.5:flat(x,z-w,min(x1,x+l),z+w,h,'plain',c);x+=step
    for x0,x1 in XB:
        a,b=x0+(5 if x0>-140 else 0),x1-(5 if x1<140 else 0)
        for z in(-.12,.12):flat(a,z-.05,b,z+.05,h,'plain',Y)
        for s in(1,-1):
            dash(a,b,s*3.25,.05);dash(a,b,s*41.5,.05,4.,2.)
            for q in np.arange(a+1.,b-5,5.6):flat(q,s*3.3 if s>0 else -MAIN+.25,q+.08,MAIN-.25 if s>0 else -3.3,h,'plain',W)
        if x1<140:
            for z in np.arange(-4.9,4.9,.95):flat(x1-4.2,z,x1-1.2,z+.5,h,'plain',W)
            flat(x1-5.,-MAIN+.3,x1-4.6,-.3,h,'plain',W) if 0 else flat(x1-5.,.3,x1-4.6,MAIN-.3,h,'plain',W)
        if x0>-140:
            for z in np.arange(-4.9,4.9,.95):flat(x0+1.2,z,x0+4.2,z+.5,h,'plain',W)
            flat(x0+4.6,-MAIN+.3,x0+5.,-.3,h,'plain',W)
    for c in CROSS:
        for s in(1,-1):
            for x in np.arange(-5.4,5.2,.95):flat(c+x,s*7.4-1.4,c+x+.5,s*7.4+1.4,h,'plain',W)
            for z in np.arange(11,36,5):flat(c-.07,s*z-1.2,c+.07,s*z+1.2,h,'plain',Y)
            for x in np.arange(-5.4,5.2,.95):flat(c+x,s*36.6-1.,c+x+.5,s*36.6+1.,h,'plain',W)
    for i in range(34):x,z=-138+8.2*i,[1.6,-1.9,42.8,-40.2][i%4];S.disc((x,.009,z),.36,12,'ribbed',(.22,.22,.235))
    base(False)
# ------------------------------------------------------------------ street things
def pole(x,z,arm,box=False):
    """Concrete mast; returns the points the wires hang from (offsets across the line)."""
    S.tube((x,KERB,z),(x,9.4,z),.17,.11,8,'concrete',(1.05,1.05,1.05),caps='b');solid(x-.17,z-.17,x+.17,z+.17,0,9,cam=0)
    with small():
        for i in range(4):S.tube((x,.35+i*.28,z),(x,.49+i*.28,z),.172,n=8,tint=(.95,.80,.08) if i%2 else INK)
        for y,l in((8.9,.95),(8.2,.95)):S.box((x-(l if arm else .05),y,z-(.05 if arm else l)),(x+(l if arm else .05),y+.10,z+(.05 if arm else l)),'plain',(.55,.56,.57));[S.tube((x+(q if arm else 0),y+.10,z+(0 if arm else q)),(x+(q if arm else 0),y+.24,z+(0 if arm else q)),.04,.03,5,tint=(.60,.42,.34),caps='b') for q in(-l+.08,0.02,l-.08)]
        if box:S.tube((x+(.45 if arm else 0),6.7,z+(0 if arm else .45)),(x+(.45 if arm else 0),7.6,z+(0 if arm else .45)),.27,n=9,tint=(.62,.64,.64),caps='ab');S.box((x-.22,1.5,z-.28),(x+.22,2.1,z-.12),'plain',(.60,.63,.62))
    v=A(1,0,0) if arm else A(0,0,1);c=A(x,0,z);return [c+v*q+A(0,y,0) for y,q in((9.14,-.87),(9.14,.02),(9.14,.87),(8.44,-.87),(8.44,.87),(6.35,.12))]
def wire(a,b,sag,w=.018,n=7):
    t=np.linspace(0,1,n)[:,None];p=a+(b-a)*t-A(0,1,0)*(sag*(1-(2*t-1)**2))
    with small():
        for u,v in zip(p,p[1:]):S.bar(u,v,w,tint=(.045,.045,.05))
def line(pts,arm):
    """Masts along a path with wires from mast to mast, and one drop from each to the nearest wall."""
    P=[pole(x,z,arm,i%2==1) for i,(x,z,_) in enumerate(pts)]
    for a,b in zip(P,P[1:]):
        for i,(u,v) in enumerate(zip(a,b)):wire(u,v,.45+.10*i,.045 if i==5 else .018)
    for p,(x,z,wz) in zip(P,pts):
        for k in(-3.2,2.6):
            q=A(x+k,5.6,wz) if arm is False else A(wz,5.6,z+k);wire(p[5],q,.22,.016,5)
            with small():S.box(q-A(.06,.12,.06),q+A(.06,.12,.06),'plain',(.72,.72,.70))
def signal(x,z,dx,dz):
    """Traffic lights on a bent mast reaching over the road."""
    c=(.20,.22,.24);S.tube((x,KERB,z),(x,5.6,z),.10,.08,8,tint=c);e=A(x+dx*4.2,5.55,z+dz*4.2);S.bar((x,5.5,z),e,.10,tint=c,caps=True);solid(x-.12,z-.12,x+.12,z+.12,0,5,cam=0)
    with small():
        for t,ang in((1.,0),(.62,0)):
            q=A(x+dx*4.2*t,5.15,z+dz*4.2*t);n=(dz,0,-dx);R_=np.stack([A(dx,0,dz),A(0,1,0),A(-dz,0,dx)],1)
            for sg in(1,-1):
                with S.at(q,R_@rot((0,1,0),0 if sg>0 else 180)):
                    S.box((-.55,-.18,-.10),(.55,.18,.10),'plain',INK)
                    for i,col in enumerate(((.95,.05,.03),(.14,.10,.02),(.02,.16,.08)) if (dx!=0) else ((.16,.02,.02),(.14,.10,.02),(.05,.90,.40))):S.disc_front((-.36+.36*i,0,.104),.125,9,col,'glow' if max(col)>.5 else 'plain')
        S.box((x-.13,2.3,z-.13),(x+.13,2.9,z+.13),'plain',INK);[wall(x-.09,y,x+.09,y+.2,z+.132,'glow' if g else 'plain',k) for y,k,g in((2.62,(.9,.06,.04),1),(2.36,(.04,.12,.07),0))]
def tent(x,z,turn):
    """Street food stall under an orange cover."""
    with S.at((x,0,z),rot((0,1,0),turn)):
        c=('fabric',(.90,.36,.10));w,d,h=1.7,1.15,2.15
        for a in(-w,w):
            for b in(-d,d):S.bar((a,KERB,b),(a,h,b),.04,tint=(.8,.8,.8));solid(a-.04,b-.04,a+.04,b+.04,0,2.,cam=0)
        S.both([(-w-.1,h+.5,0),(-w-.1,h,d+.25),(w+.1,h,d+.25),(w+.1,h+.5,0)],*c);S.both([(w+.1,h+.5,0),(w+.1,h,-d-.25),(-w-.1,h,-d-.25),(-w-.1,h+.5,0)],*c);S.both([(w,h,-d),(w,.7,-d),(-w,.7,-d),(-w,h,-d)],'fabric',(.92,.90,.84));S.both([(-w-.1,h,d+.25),(-w-.1,h-.25,d+.25),(w+.1,h-.25,d+.25),(w+.1,h,d+.25)],*c)
        S.box((-1.3,KERB,-.45),(1.3,.88,.25),'plain',(.80,.12,.10),'XxZz');S.box((-1.35,.88,-.5),(1.35,.92,.3),'plain',CHROME);solid(-1.3,-.45,1.3,.25,0,.92)
        with small():
            for i,k in enumerate(((.80,.12,.04),(.60,.36,.16),(.88,.62,.22))):a=-1.15+i*.8;S.box((a,.92,-.4),(a+.7,.98,.05),'plain',(.72,.73,.74),'XxYZz');flat(a+.04,-.36,a+.66,.01,.982,'plain',k)
            [bowl(-1.1+.35*i,.92,.18,(.2,.55,.35),.07,(.75,.2,.06)) for i in range(6)];S.bar((-w,h-.05,.2),(w,h-.05,.2),.012,tint=INK)
            for i in range(5):a=-1.3+i*.65;S.tube((a,h-.24,.2),(a,h-.10,.2),.05,.03,6,'glow',(1,.80,.45),caps='a')
        for i in range(4):put('stool',-1.1+i*.75,.75,i*20)
def park():
    """Trees, pond, playground, ball court and a deck."""
    x0,x1=XB[2]
    with S.at((x0,0,-22.5)):
        W=x1-x0;base();flat(.22,-13,W-.22,13,KERB+.001,'grass');P=('terrazzo',(.92,.88,.82))
        for a,b,c,d in((0,-1.4,W,1.4),(W/2-1.4,-13,W/2+1.4,-1.4),(W/2-1.4,1.4,W/2+1.4,13),(8,-10,10,-1.4),(8,1.4,10,10),(42,-10,44,-1.4),(42,1.4,44,10)):flat(a,c0:=b,c,d,KERB+.012,*P)
        flat(29.5,2.6,41,12.4,KERB+.014,'plain',(.60,.30,.20));base(False)
        # the fountain; its water is made in fountain.py
        c=('concrete',(1.1,1.08,1.05));lids=len(S.miss);S.tube((17,KERB,0),(17,.44,0),4.0,n=32,mat=c[0],tint=c[1]);S.disc((17,KERB+.02,0),3.64,24,'plain',(.30,.31,.28))
        for i in range(32):
            a,b=[2*np.pi*(i+v)/32 for v in(-.5,.5)];q=lambda g,r,y:(17+r*np.sin(g),y,r*np.cos(g));S.quad([q(a,4.06,.50),q(a,4.06,.44),q(b,4.06,.44),q(b,4.06,.50)],*c);S.quad([q(a,3.60,.50),q(a,4.06,.50),q(b,4.06,.50),q(b,3.60,.50)],*c);S.quad([q(b,3.60,.50),q(b,3.62,KERB),q(a,3.62,KERB),q(a,3.60,.50)],*c)
        for k in range(12):a=k*.5236;solid(17+3.55*np.sin(a)-.75,3.55*np.cos(a)-.75,17+3.55*np.sin(a)+.75,3.55*np.cos(a)+.75,0,.50)
        solid(14.2,-2.8,19.8,2.8,0,.30);solid(16.6,-.4,17.4,.4,.3,1.9);S.tube((17,KERB,0),(17,1.16,0),.42,.24,14,*c);S.tube((17,1.10,0),(17,1.38,0),.30,1.08,24,*c);S.disc((17,1.33,0),1.05,24,*c);S.tube((17,1.33,0),(17,1.92,0),.17,.09,10,*c,caps='b');del S.miss[lids:]      # open at the top on purpose
        # playground
        sand=(.86,.72,.50);base();flat(30,-12.4,49,-3.,KERB+.014,'concrete',tuple(1.1*v for v in sand));base(False);c1,c2,c3=(.90,.22,.16),(.98,.76,.16),(.16,.46,.78)
        S.box((33,1.4,-9),(35,1.5,-7),'plain',c2);solid(33,-9,35,-7,1.4,1.5)
        for a,b in((33,-9),(35,-9),(33,-7),(35,-7)):S.tube((a,KERB,b),(a,3.,b),.06,n=7,tint=c3);solid(a-.06,b-.06,a+.06,b+.06,0,3,cam=0)
        S.quad([(32.8,3.6,-8),(32.8,3.,-6.8),(35.2,3.,-6.8),(35.2,3.6,-8)],'plain',c1);S.quad([(35.2,3.6,-8),(35.2,3.,-9.2),(32.8,3.,-9.2),(32.8,3.6,-8)],'plain',c1);S.quad([(35.2,3.,-6.8),(32.8,3.,-6.8),(32.8,3.,-9.2),(35.2,3.,-9.2)],'plain',(.6,.14,.1))
        for i in range(7):y=KERB+.183*(i+1);S.box((31.2+i*.26,y-.06,-8.5),(31.46+i*.26,y,-7.5),'plain',(.5,.52,.55));solid(31.2+i*.26,-8.5,31.47+i*.26,-7.5,0,y)
        for z in(-7.65,-8.35):S.bar((35,1.5,z),(38.2,.30,z),.06,.30,tint=c1)
        S.quad([(35,1.47,-8.3),(38.2,.26,-8.3),(38.2,.26,-7.7),(35,1.47,-7.7)][::-1],'plain',(.80,.82,.84));S.quad([(35,1.47,-7.7),(38.2,.26,-7.7),(38.2,.26,-8.3),(35,1.47,-8.3)][::-1],'plain',(.6,.62,.64))
        for i in range(11):solid(35+i*.29,-8.4,35.3+i*.29,-7.6,0,1.45-.108*i)
        for a in(41,47):
            for b in(-1,1):S.bar((a,KERB,-8+b*1.1),(a,2.6,-8),.08,tint=c3);solid(a-.05,-8+b*.9-.1,a+.05,-8+b*.9+.1,0,2.4,cam=0)
        S.bar((41,2.6,-8),(47,2.6,-8),.09,tint=c3,caps=True)
        with small():
            for i in range(3):a=42.4+i*1.6;[S.bar((a+b,2.58,-8),(a+b,.62,-8+.1*i),.018,tint=CHROME) for b in(-.22,.22)];S.box((a-.26,.58,-8.12+.1*i),(a+.26,.62,-7.88+.1*i),'plain',c1)
        # court
        for a,b,c,d in((29.7,2.8,40.8,2.88),(29.7,12.1,40.8,12.18),(29.7,2.8,29.78,12.18),(40.72,2.8,40.8,12.18),(33.4,2.8,33.48,6.8),(37.0,2.8,37.08,6.8),(33.4,6.72,37.08,6.8)):S.grp=-2;flat(a,b,c,d,KERB+.02,'plain',WHITE);S.grp=-1
        S.tube((35.25,KERB,2.2),(35.25,3.6,2.2),.09,n=8,tint=(.2,.22,.24));solid(35.15,2.1,35.35,2.3,0,3.5,cam=0);S.bar((35.25,3.3,2.2),(35.25,3.3,3.2),.08,tint=(.2,.22,.24));S.box((34.35,2.85,3.2),(36.15,3.95,3.25),'plain',WHITE);S.box((34.95,3.05,3.25),(35.55,3.5,3.255),'plain',(.85,.2,.12),'Z')
        with small():
            for k in range(12):a,b=k*.5236,(k+1)*.5236;S.bar((35.25+.23*np.sin(a),3.05,3.52+.23*np.cos(a)),(35.25+.23*np.sin(b),3.05,3.52+.23*np.cos(b)),.022,tint=(.90,.35,.08));S.bar((35.25+.23*np.sin(a),3.05,3.52+.23*np.cos(a)),(35.25+.14*np.sin(b),2.65,3.52+.14*np.cos(b)),.010,tint=WHITE)
        put('ball',35,6);put('ball',37.5,8.2);put('ball_gym',38,-5)
        for i,(a,b,h,r,u) in enumerate(((4,-6,7.6,3.0,0),(4.5,6.5,8.2,3.2,0),(13,-9.5,7.,2.7,2),(13,9.,7.4,2.8,0),(22,-8.,8.4,3.2,0),(22.,8.4,6.8,2.6,2),(28,-11,6.4,2.3,3),(46.5,5.,7.8,3.0,0),(47.5,11,6.4,2.4,1),(3.,12,6.,2.2,1),(3,-12,6.2,2.3,3),(27,10.8,6.,2.2,1))):tree(a,b,h,r,100+i,False,u)
        for i,(a,b,t) in enumerate(((12.,3.6,0),(20.8,3.6,180),(12.,-3.6,180),(6.,-3.,0),(6.,3.,180),(26.,2.2,180),(39.,-2.4,0),(45.,-2.2,0),(45,2.4,180),(31.5,-13.2+1.4,0),(36,-11.9,0))):put('bench',a,b,t)
        for a,b in((7.2,2.4),(28.2,-2.2),(46.5,-2.3)):put('bin',a,b)
        for a,b,c,d in((.6,-12.6,7.4,-11.9),(.6,11.9,7.4,12.6),(14,11.9,24,12.6),(14,-12.6,24,-11.9),(44.6,11.9,51.4,12.6)):bush(a,b,c,d,KERB,.62,int(a*7+b))
        for a in(1.1,50.9):lamp(a,-1.9,1);lamp(a,1.9,-1)
        lamp(24.4,-6,1);lamp(27.6,6.5,-1);lamp(11,-1.8,1);lamp(41,1.8,-1);poi('tree',W/2,0)
        S.box((23.6,KERB,-1.9),(23.9,2.3,-1.7),'wood',(.55,.4,.3)) if 0 else None;put('bike',9.2,-10.6,80);put('kick',9.5,10.4,20);put('parasol',45.,6.8);put('table_round',45.,7.6);put('chair_steel',44.3,7.6,90);put('chair_steel',45.7,7.6,-90)
def estate():
    """The block of flats in the south east with its car park."""
    x0,x1=102.,140.
    with S.at((x0,0,FAC)):                                                      # frame: z runs south, 26 m deep
        W=x1-x0;base();flat(.22,0,W,26,KERB+.001,'asphalt',(1.12,1.12,1.12));flat(.4,1.5,W,4.6,KERB+.006,'grass');base(False)
        with S.at((3.,0,11.),rot((0,1,0),180)):pass
        with S.at((19.2,0,9.),rot((0,1,0),180)):villa(17.,10,'lr','apt',(.94,.92,.88),True)
        with S.at((37.6,0,9.),rot((0,1,0),180)):villa(17.,12,'lr','apt',(.86,.90,.94),True)
        base()
        for i in range(12):flat(2.2+i*2.85,20.6,2.28+i*2.85,25.6,KERB+.008,'plain',WHITE)
        base(False)
        for i,(k,c) in enumerate((('sedan',(.80,.80,.82)),None,('suv',(.10,.11,.13)),('hatch',(.62,.08,.07)),None,('van',(.90,.90,.88)),('sedan',(.13,.24,.38)),None,('hatch',(.75,.62,.30)),('suv',(.85,.86,.86)))) if 0 else [(i,v) for i,v in enumerate((('sedan',(.80,.80,.82)),None,('suv',(.10,.11,.13)),('hatch',(.62,.08,.07)),None,('van',(.90,.90,.88)),('sedan',(.13,.24,.38)),None,('hatch',(.75,.62,.30)),('suv',(.85,.86,.86)))) if v]:car(3.65+i*2.85,23.2,k,c,90 if i%2 else -90,ground=KERB)
        for i in range(5):tree(3.+i*8.,3.0,6.6+.4*(i%2),2.3,200+i,False,(0,3,0,2,0)[i])
        for a in(1.,37.):bush(a,1.6,a+.8,4.4,KERB,.6,int(a))
        for i in range(4):put('bench',7.+i*8.,5.,180)
        put('bike',2.,8.,0);put('bike',2.6,8.,4);put('mailbox',21.,6.4,180);lamp(1.4,19.6,1);lamp(20,19.6,1)
def lot(b,z,face):
    """Open car park between houses."""
    x0,x1=XB[b];x0,x1=max(x0,-140),min(x1,140)
    with S.at((x0,0,z) if face>0 else (x1,0,z),rot((0,1,0),0 if face>0 else 180)):
        W=x1-x0;base();flat(0,-DEEP,W,0,KERB+.002,'asphalt',(1.2,1.2,1.2));n=int(W//2.9);[flat(1.+i*2.9,-DEEP+.6,1.08+i*2.9,-DEEP+5.6,KERB+.008,'plain',WHITE) for i in range(n+1)];base(False)
        for i in range(n):
            if R.random()<.6:car(2.45+i*2.9,-DEEP+3.1,pick(['sedan','hatch','suv']),pick(PAINT),pick([90,-90]),ground=KERB)
        S.box((1.,KERB,-2.6),(2.6,2.6,-1.2),'plain',(.92,.80,.30),'XxYZz');solid(1.,-2.6,2.6,-1.2,0,2.6);wall(1.2,1.2,2.4,2.2,-1.195,'glass',(.5,.5,.5));S.bar((3.,1.0,-.9),(6.2,1.0,-.9),.08,tint=(.92,.30,.08));put('barrier',W*.6,-.8);put('cone',W*.75,-.6);S.sign('park',(1.8,2.1,-1.19),(1,0,0),(0,1,0),.0001) if 0 else None;poi('tool',W/2,-5)
PAINT=[(.80,.81,.82),(.90,.90,.88),(.09,.10,.11),(.13,.22,.36),(.60,.08,.07),(.34,.36,.38),(.70,.62,.44),(.16,.34,.30),(.88,.87,.84),(.06,.07,.08)]
ground()
row(0,-FAC,1,'hotel:14:4 bank:12:3 | photo:9:2');row(1,-FAC,1,'mart:14:3 cafe:13:2 | bunsik:10:3 phar:10:2');park();row(3,-FAC,1,'pc:15:4 chicken:12:3 | book:11:2 cloth:11:3');row(4,-FAC,1,'garage:14:2 hard:11:2 | fish:11:3')
row(0,FAC,-1,'police:13:2 clinic:12:4 | bakery:11:2');row(1,FAC,-1,'arcade:12:3 bbq:13:2 | record:10:3 hair:10:2');row(2,FAC,-1,'cafe2:11:2 toy:11:3 | gym:14:4 mart2:12:2');row(3,FAC,-1,'sing:12:4 bar:11:2 | phone:9:3 noodle:10:2 flower:8:1');estate()
B=FAC+2*DEEP+4
row(0,-B,-1,'laundry:11:2 villa:14:3 | estate:9:2');row(1,-B,-1,'study:12:3 villa:14:3 | bunsik2:10:2 vet:10:3');row(3,-B,-1,'chicken2:11:2 villa:14:3 | cafe3:12:2 photo:9:2');row(4,-B,-1,'villa:14:3 | noodle:10:2 hair:10:3')
row(0,B,1,'mart3:12:2 villa:14:3 | dental:10:3');row(1,B,1,'villa:14:3 pc2:13:3 | estate:9:2 laundry:10:2');row(2,B,1,'cloth2:11:2 villa:14:3 | bbq:12:2 phar2:10:3');row(3,B,1,'bar:11:2 villa:14:3 | arcade:12:2 cafe:11:3')
C=47.5
row(0,-C,1,'gym:14:2 | villa:14:3 bakery:10:2');row(1,-C,1,'sing:12:2 | villa:14:3 record:10:2 clinic:11:3');row(2,-C,1,'cafe2:12:2 villa:14:3 | bunsik:11:2 study:12:4');row(3,-C,1,'garage:14:1 | laundry:10:2 villa:14:3 estate:9:2');lot(4,-C,1)
row(0,C,-1,'police:12:2 | villa:14:3 noodle:10:2');row(1,C,-1,'hotel:14:3 | bar:11:2 villa:14:3 hair:10:2');lot(2,C,-1);row(3,C,-1,'cafe3:12:2 villa:14:3 | fish:11:2 vet:11:3');row(4,C,-1,'bbq:13:2 villa:14:3 | phone:9:2')
# trees and lamps on the pavements
seed=300
for b,(x0,x1) in enumerate(XB):
    a,e=max(x0,-138)+4.5,min(x1,138)-4.5
    for s in(1,-1):
        for i,x in enumerate(np.arange(a,e+.1,(e-a)/round((e-a)/7.2))):
            seed+=1
            if i%2==0:lamp(x,s*6.0,-s)
            else:tree(x,s*6.35,6.0+.8*np.sin(seed),2.0+.2*np.cos(seed*2),seed,True,1 if (b+i)%5==3 else (0,3)[i%3==0])
        for i,x in enumerate(np.arange(a+2,e,13.)):lamp(x,s*(BK1+.5),-s)
        for x in np.arange(a+3.4,e-2,15.):put(pick(['bench','bin','bench','kick','bike']),x,s*6.1,0 if s<0 else 180)
        if b not in(2,):
            for i,x in enumerate(np.arange(a+6,e-2,17.)):seed+=1;tree(x,s*(BK0-.75),5.2,1.6,seed,True,(0,2,3)[seed%3])
for c in CROSS:
    for s in(1,-1):signal(c+s*6.5,s*6.1,-s,0);signal(c-s*6.5,s*6.1,0,-s)
for s in(1,-1):
    for z0,z1 in((9.5,35.5),(47.5,64)):
        for q in(1,-1):
            a,b=sorted((q*z0,q*z1));H=5.;x=s*140;side(x,a,b,KERB,H,'brick',(.86,.82,.82),s<0);side(x+s*.3,a,b,-.3,H,'brick',(.86,.82,.82),s>0);[wall(min(x,x+s*.3),-.3,max(x,x+s*.3),H,e,'brick',(.86,.82,.82)) if e==b else S.quad([(max(x,x+s*.3),H,e),(max(x,x+s*.3),-.3,e),(min(x,x+s*.3),-.3,e),(min(x,x+s*.3),H,e)],'brick',(.86,.82,.82)) for e in(a,b)];S.box((min(x,x+s*.3),H,a),(max(x,x+s*.3),H+.12,b),'concrete',(1.05,1.03,1.));solid(min(x,x+s*.3),a,max(x,x+s*.3),b,0,H)
            if z0<20:
                for k in range(4):S.sign(f'poster{k%4+1}',(x-s*.012,1.9,q*(22.5)-1.35+k*.9),(0,0,s) if 1 else 0,(0,1,0),.8)
for s in(1,-1):
    a=s*(ZEND-1.2)
    for x0,x1 in XB:
        solid(x0,min(a,s*ZEND),x1,max(a,s*ZEND),0,3.);e=np.linspace(x0,x1,5)
        for u,v in zip(e,e[1:]):
            for o,f in((s*.0,-s),(s*.24,s)):                                          # inside and outside
                k=KERB if f==-s else -.3
                if f>0:wall(u,k,v,3.,a+o,'brick',(.9,.86,.86))
                else:S.quad([(v,3.,a+o),(v,k,a+o),(u,k,a+o),(u,3.,a+o)],'brick',(.9,.86,.86))
            S.box((u,3.,min(a,a+s*.24)-.06),(v,3.1,max(a,a+s*.24)+.06),'concrete',faces='zZY')
# masts and wires: alleys and back streets
for s in(1,-1):
    for b,(x0,x1) in enumerate(XB):
        if (b,s) in((2,-1),(4,1)):continue
        a,e=max(x0,-140)+3.,min(x1,140)-3.;n=max(2,round((e-a)/17));z=s*(FAC+DEEP+.45);line([(x,z,s*(FAC+DEEP)) for x in np.linspace(a,e,n)],False)
        x=np.linspace(a+1.5,e-1.5,n);line([(q,s*(BK1+1.9),s*47.5) for q in x],False)
# things in the alleys
for s in(1,-1):
    for b,(x0,x1) in enumerate(XB):
        if (b,s) in((2,-1),(4,1)):continue
        for i,x in enumerate(np.arange(max(x0,-138)+5,min(x1,138)-3,6.1)):
            q=s*(FAC+DEEP+(3.45 if i%2 else .8));k=int(R.integers(0,8))
            for n,dx,dz,y in [[('bag',0,0,0),('bag',.5,.1,0),('carton',-.6,0,0)],[('crate',0,0,0),('crate',.02,0,.37),('bottles',.8,0,0)],[('bin',0,0,0),('bag',.6,0,0)],[('scooter',0,0,0)],[('bike',0,0,0)],[('gas',0,0,0),('gas',.45,0,0)],[('pot',0,0,0),('pot',.6,0,0),('bucket',1.1,0,0)],[('carton',0,0,0),('carton',.05,0,.33),('carton',.7,0,0)]][k]:put(n,x+dx,q-s*dz if i%2==0 else q,(90 if n in('scooter','bike') else 0)+20*(R.random()-.5),KERB+y)
for i in range(5):tent(-82+i*9.,-FAC-DEEP-1.9-(i%2)*.3,0 if i%2 else 180)
with small():
    for i in range(6):                                                          # strings of lamps over the food alley
        x=-86+i*8.;a,b=A(x,4.2,-FAC-DEEP),A(x+3.,4.2,-FAC-DEEP-4);wire(a,b,.4,.012,7)
        for t in np.linspace(.12,.88,6):p=a+(b-a)*t-A(0,.4*(1-(2*t-1)**2)+.10,0);S.tube(p-A(0,.05,0),p+A(0,.04,0),.045,.02,5,'glow',(1,.78,.42),caps='a')
# cars
for i,(x,z,k,t) in enumerate(((-126,4.3,'sedan',0),(-113,-4.3,'hatch',180),(-80,4.3,'suv',0),(-66,-4.3,'sedan',180),(-52,4.3,'van',0),(-47,-4.3,'hatch',180),(-16,4.3,'hatch',0),(-4,4.3,'sedan',0),(14,-4.3,'suv',180),(20,4.3,'sedan',0),(48,-4.3,'sedan',180),(60,4.3,'hatch',0),(74,-4.3,'suv',180),(82,4.3,'sedan',0),(112,-4.3,'van',180),(120,4.3,'hatch',0),(-122,42.9,'sedan',0),(-62,-43.4,'hatch',180),(-20,43.6,'suv',0),(52,-43.4,'sedan',180),(66,43.6,'hatch',0),(122,-43.4,'sedan',180),(-34,18,'sedan',90))):
    car(x,z,k,(.95,.72,.10) if i in(7,15) else PAINT[i%len(PAINT)],t,'taxi' if i in(7,15) else None)
car(-118,7.2-3.0,'suv',(.90,.92,.94),0,'police') if 0 else car(-134,4.3,'suv',(.90,.92,.94),0,'police');truck(-72,43.4,(.16,.32,.62));truck(100.5,-20,(.85,.86,.84),90);truck(30.,26,(.20,.45,.38),-90)
for x,z in((-100,6.2),(28.5,-6.2),(92,6.2)):put('mailbox',x-3.6,z)
for x,z,t in((-60,-FAC+.42,0),(-58.9,-FAC+.42,0),(64,-FAC+.42,0),(65.1,-FAC+.42,0),(-79.4,FAC-.42,180),(9.6,FAC-.42,180),(10.7,FAC-.42,180),(82,FAC-.42,180),(-112,-FAC+.42,0),(-50,-C+.42,0),(20,C-.42,180),(48,-36.0,180),(-70,36.0,0)):put('vending',x,z,t)
for x,z,t,k in((-93.5,7.4,90,4),(-40.5,-7.4,-90,2),(24.5,7.4,80,3),(35.5,-7.6,95,0),(88.6,7.5,85,11),(-76,-36.6,100,4),(70,36.6,80,2)):put(f'moto:{k}',x,z,t)
# ------------------------------------------------------------------ out of reach: flats and hills (positions / 16)
F=Mesh();r=np.random.default_rng(7)
def slab(x,z,w,d,h,t,k):
    """A block of flats: slab, stair towers, roof houses. Broad sides get the balcony pattern, narrow ones a stripe."""
    q=1/16;b=lambda x0,y0,z0,x1,y1,z1,tint,m='plain',m2='stucco':[F.box((x0*q,y0*q,z0*q),(x1*q,y1*q,z1*q),mm,tint,f,scale=1) for mm,f in(((m,'zZ'),(m2,'xX')) if w>=d else ((m,'xX'),(m2,'zZ')))]+[F.box((x0*q,y0*q,z0*q),(x1*q,y1*q,z1*q),'concrete',tint,'Y')]
    b(x-w,-3,z-d,x+w,h,z+d,t);n=max(1,int(max(w,d)//9))
    for i in range(n):
        o=(i+.5)*2/n-1
        if w>=d:b(x+o*w-1.6,-3,z-d-.8,x+o*w+1.6,h+3.6,z+d+.8,tuple(.86*v for v in t),'concrete','concrete')
        else:b(x-w-.8,-3,z+o*d-1.6,x+w+.8,h+3.6,z+o*d+1.6,tuple(.86*v for v in t),'concrete','concrete')
    b(x-w-.25,h,z-d-.25,x+w+.25,h+1.1,z+d+.25,tuple(1.05*v for v in t),'concrete','concrete')
T=[(.93,.91,.87),(.90,.88,.86),(.86,.89,.92),(.95,.90,.82),(.88,.85,.82)]
for ring,(ax,az,n) in enumerate(((172,92,30),(236,150,34),(300,214,34))):
    for i in range(n):
        a=(i+.3*r.random())/n*2*np.pi;c,s=np.cos(a),np.sin(a);k=min(ax/max(abs(c),1e-3),az/max(abs(s),1e-3)) if 1 else 0;x,z=c*k+8*r.random(),s*k+8*r.random()
        w,d=(13+9*r.random(),5.2) if (i//3)%2 else (5.2,12+9*r.random());h=[26,44,60][ring]+[10,18,26][ring]*r.random();slab(x,z,w,d,h,T[(i//3+ring)%5],i)
H=np.linspace(0,2*np.pi,73);hh=lambda a,k:(34+22*np.sin(a*3+k)+13*np.sin(a*7+2*k)+6*np.sin(a*13+k))*(1+.35*k)
for k,(rad,col) in enumerate(((345,(.20,.27,.18)),(378,(.26,.31,.30)))):
    for a,b in zip(H,H[1:]):f=lambda t,y:(rad*np.sin(t)/16,y/16,rad*np.cos(t)/16);F.quad([f(b,max(8,hh(b,k))),f(b,-6),f(a,-6),f(a,max(8,hh(a,k)))],'grass',col)
for y0,y1,r0,r1,c in((60,96,3.2,2.2,(.85,.85,.84)),(96,103,6.,7.,(.90,.88,.85)),(103,106,7.,3.,(.55,.56,.58)),(106,138,1.2,.3,(.80,.25,.20))):F.tube((196/16,y0/16,-292/16),(196/16,y1/16,-292/16),r0/16,r1/16,10,'concrete',c)
if __name__=='__main__':
    from collections import Counter
    from props import P
    q=np.array([v['probe'] for v in S.q]);g=np.array([v['grp'] for v in S.q]);print('faces',len(S.q),'outside',(g==-1).sum(),'ground',(g==-2).sum(),'inside',(g>=0).sum(),'rooms',len(INT),'small',q.sum(),'far',len(F.q),'solids',len(BOX),'things',len(PLACE));print('unknown',{p[0].split(':')[0] for p in PLACE}-set(P));t=np.array([v['tint'] for v in S.q]);print('colours',len(np.unique(np.round(t,2),axis=0)));print(Counter(p[0] for p in PLACE).most_common(50))
