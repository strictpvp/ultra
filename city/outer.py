"""Outside the town: motorway, link roads, rest area, harbour, beach, trees, blocks of flats.
W = near pieces, draped over the land (y counts from the road level), FAR = the same seen from afar, F = always there, I = things used many times (own origin), PUT = where they stand, BOX = solids. Writes work/outer.npz."""
from shapes import *
import core,terrain
from terrain import LAKE,STATION,STATIONS,RING,ROAD,JOIN,RECT,PADS,HALF,SEA,AROUND,MOUTH,OFFSET,height,land,rectd
R=np.random.default_rng(11);W=Mesh();FAR=Mesh();D=Mesh();F=Mesh();I={};PUT=[];BOX=[]
W_=(.92,.90,.84);YL=(.92,.70,.16)
def side_(d):return A(-d[1],d[0])                                                    # to the outside of the ring, to the right hand of the way on links
def quadup(M,P,mat,tint,uv):
    N=np.cross(A(*P[2])-A(*P[1]),A(*P[0])-A(*P[1]))
    M.quad(P if N[1]>0 else P[::-1],mat,tint,uv=uv if N[1]>0 else uv[::-1])
def strip(P,s0,s1,u0,u1,y,mat='plain',tint=(1,1,1),M=None):
    (p,d),(q,e)=P.at(s0),P.at(s1);n,m=side_(d),side_(e);f=lambda c,k,u:(c[0]+k[0]*u,y,c[1]+k[1]*u);o=16.*np.floor(s0/16.)
    quadup(M or W,[f(p,n,u0),f(p,n,u1),f(q,m,u1),f(q,m,u0)],mat,tint,[(u0,s0-o),(u1,s0-o),(u1,s1-o),(u0,s1-o)])
def fence(P,s0,s1,u,h0,h1,w,tint,mat='concrete'):
    (p,d),(q,e)=P.at(s0),P.at(s1);n,m=side_(d),side_(e);g=lambda c,k,o,y:(c[0]+k[0]*(u+o),y,c[1]+k[1]*(u+o))
    for a in(w,-w):
        X=[g(p,n,a,h1),g(p,n,a,h0),g(q,m,a,h0),g(q,m,a,h1)];N=np.cross(A(*X[2])-A(*X[1]),A(*X[0])-A(*X[1]));W.quad(X if (N[0]*n[0]+N[2]*n[1])*a>0 else X[::-1],mat,tint)
    X=[g(p,n,-w,h1),g(p,n,w,h1),g(q,m,w,h1),g(q,m,-w,h1)];N=np.cross(A(*X[2])-A(*X[1]),A(*X[0])-A(*X[1]));W.quad(X if N[1]>0 else X[::-1],mat,tint)
def solids(P,s0,s1,u,w,h):
    n=max(1,round((s1-s0)/2.));k=(s1-s0)/n/2+.05
    for i in range(n):
        p,d=P.at(s0+(s1-s0)*(i+.5)/n);c=p+side_(d)*u;x=max(abs(d[0])*k,abs(d[1])*w)+.02;z=max(abs(d[1])*k,abs(d[0])*w)+.02;y=float(terrain.road(*c));BOX.append((c[0]-x,c[1]-z,c[0]+x,c[1]+z,y-1,y+h,7,0))
# ---- motorway
TOTAL=RING.L;n=int(round(TOTAL/12.));L=TOTAL/n;SJ=[terrain.S_RING(*j) for j in JOIN];gap=lambda s,k:min(abs((s-c+TOTAL/2)%TOTAL-TOTAL/2) for c in SJ)<k
REST=A((PADS[0][0]+PADS[0][2])/2,terrain.RZ+38.);REST0=terrain.S_RING(REST[0],terrain.RZ)
BR=terrain.BRIDGE;q=np.argmin(np.hypot(RING.p[:,0]-BR[0],RING.p[:,1]-terrain.RZ));SA=float(RING.t[q]+BR[0]-RING.p[q,0]);SB=SA+BR[2]-BR[0]      # the bridge is made of its own pieces, see below: from where to where along the ring
land_=lambda s0,s1:[(a,b) for a,b in((s0,min(s1,SA)),(max(s0,SB),s1)) if b-a>.01]
for i in range(n):
    s0,s1=i*L,(i+1)*L;m=(s0+s1)/2;rest=abs(m-REST0)<40
    if not gap(m,20):solids(RING,s0,s1,0,.22,.9)
    for a,b in land_(s0,s1):
        for u0,u1 in((-13.6,0),(0,13.6)):strip(RING,a,b,u0,u1,0.,'asphalt',(.94,.94,.96))
        for u0,u1 in((-14.8,-13.6),(13.6,14.8)):strip(RING,a,b,u0,u1,-.015,'concrete',(.80,.78,.74))
        if not gap(m,20):
            fence(RING,a,b,0,0,.86,.16,(1.08,1.06,1.02))
            for u in(-.95,.95):strip(RING,a,b,u-.08,u+.08,.012,tint=YL)
        for u in(-11.6,11.6):
            if not(u<0 and gap(m,15)) and not(u>0 and rest):strip(RING,a,b,u-.08,u+.08,.012,tint=W_)
    if s0+5<SA or s0>SB:
        for u in(-8.05,-4.5,4.5,8.05):strip(RING,s0,s0+5.,u-.07,u+.07,.012,tint=W_)
# ---- link roads; the end at the ring reaches its edge
CROSS=[]
for (name,P) in ROAD:
    lo,hi=[OFFSET+5.6 if any(rectd(*q,a)<1 for a in RECT) else 0. for q in(P.p[0],P.p[-1])];hi=P.L-hi;k=int(np.ceil((hi-lo)/8.));e=(hi-lo)/k      # begins at the outer edge of the road round the district
    for i in range(k):
        a,b=lo+i*e,lo+(i+1)*e
        strip(P,a,b,-5.6,0,.0,'asphalt',(1.,1.,1.));strip(P,a,b,0,5.6,.0,'asphalt',(1.,1.,1.))
        for u0,u1 in((-7.,-5.6),(5.6,7.)):strip(P,a,b,u0,u1,-.015,'concrete',(.85,.83,.79))
        for u in(-.13,.13):strip(P,a,b,u-.05,u+.05,.012,tint=YL)
        for u in(-5.2,5.2):strip(P,a,b,u-.05,u+.05,.012,tint=W_)
    if name in('east','west') or 'west' in name and 'hill' in name or name=='harbour east':
        for i in range(10):strip(P,P.L-3.6,P.L-1.,-4.9+i,-4.4+i,.014,tint=W_)
# ---- roads round the districts: every street of a district ends in one
LINKS=[tuple(q) for _,P in ROAD for q in(P.p[0],P.p[-1]) if any(rectd(*q,a)<1 for a in RECT)]
for P in AROUND:
    N_=lambda q:P.t[np.argmin(np.hypot(*(P.p-np.array(q)).T))];ins=[];out_=[]                      # pieces without kerb on the inside, on the outside
    for x,z,w,n in MOUTH:
        if np.hypot(*(P.p-(x+n[0]*OFFSET,z+n[1]*OFFSET)).T).min()<1.5:ins.append((N_((x+n[0]*OFFSET,z+n[1]*OFFSET)),w,(x,z,n)))
    for q in LINKS:
        a=min(RECT,key=lambda a:rectd(*q,a));c=np.array(q);n=(np.sign(c[0]-(a[0]+a[2])/2),0) if min(abs(c[0]-a[0]),abs(c[0]-a[2]))<1 else (0,np.sign(c[1]-(a[1]+a[3])/2));c=c+np.array(n)*OFFSET
        if np.hypot(*(P.p-c).T).min()<1.5:out_.append((N_(c),5.6,None))
    cut=sorted({0.,P.L,*[s+g*(w+m) for l in(ins,out_) for s,w,_ in l for g in(-1,1) for m in(0,1.4)]});seg=[]
    for a,b in zip(cut,cut[1:]):
        if b-a<.02:continue
        k=int(np.ceil((b-a)/6.));seg+=[(a+(b-a)*i/k,a+(b-a)*(i+1)/k) for i in range(k)]
    hit=lambda m,l,e=0.:any(abs(m-s)<w+e for s,w,_ in l)
    for a,b in seg:
        m=(a+b)/2;i_,o_=hit(m,ins),hit(m,out_)
        for u0,u1 in((-5.6,0),(0,5.6)):strip(P,a,b,u0,u1,.0,'asphalt',(1.,1.,1.))
        if not i_:strip(P,a,b,-OFFSET,-5.6,-.015,'concrete',(.85,.83,.79))
        else:strip(P,a,b,-OFFSET,-5.6,0.,'asphalt',(1.,1.,1.))
        if not o_:strip(P,a,b,5.6,7.,-.015,'concrete',(.85,.83,.79))
        if not hit(m,ins,1.4) and not hit(m,out_,1.4):
            for u in(-.13,.13):strip(P,a,b,u-.05,u+.05,.012,tint=YL)
        if not hit(m,ins,1.4):strip(P,a,b,-5.25,-5.15,.012,tint=W_)
        if not hit(m,out_,1.4):strip(P,a,b,5.15,5.25,.012,tint=W_)
    for s,w,(x,z,n) in ins:                                                                # a white line where the street has to wait
        for i in range(int(w*1.6)):strip(P,s-w+.3+i*w*2/int(w*1.6),s-w+.3+i*w*2/int(w*1.6)+.55,-5.95,-5.65,.014,tint=W_)
# ---- things used many times
def make(name,f,box=None,lod=None):
    m=Mesh();o,b,p=core.S,len(core.BOX),len(core.PLACE);core.S=m;f(m);core.S=o;B=core.BOX[b:];del core.BOX[b:];del core.PLACE[p:];I[name]=(m,B if box is None else box,lod)
for k,(h,r,hue) in enumerate(((7.2,2.6,0),(6.2,2.3,1),(8.4,3.0,0),(5.4,2.0,3),(9.2,2.7,3))):make(f'tree{k}',lambda m,h=h,r=r,hue=hue,k=k:core.tree(0,0,h,r,40+k,False,hue,0.),lod=('tree',h,r,hue))
def mast(m):
    c=(.62,.64,.66);m.box((-.30,0,-.30),(.30,.5,.30),'concrete',(1,1,1),'xXzZY');m.tube((0,.5,0),(0,9.6,0),.10,.065,7,tint=c)
    for s in(-1,1):
        p=[(0,9.5,0),(0,10.1,s*.5),(0,10.3,s*2.4)]
        for a,b in zip(p,p[1:]):m.bar(a,b,.07,tint=c,caps=True)
        m.box((-.16,10.22,s*2.4-.5),(.16,10.36,s*2.4+.5),'plain',c);m.quad([(-.12,10.215,s*2.4-.42),(.12,10.215,s*2.4-.42),(.12,10.215,s*2.4+.42),(-.12,10.215,s*2.4+.42)],'glow',(1,.88,.66))
make('mast',mast,[])
def gantry(name):
    def f(m):                                                                   # spans one carriageway: z 0 .. 14
        c=(.55,.58,.60)
        for z in(.0,14.4):m.box((-.25,0,z-.25),(.25,.4,z+.25),'concrete',(1,1,1),'xXzZY');m.tube((0,.4,z),(0,7.6,z),.15,.13,8,tint=c)
        for y in(6.2,7.4):m.bar((0,y,-.1),(0,y,14.5),.12,tint=c,caps=True)
        for i in range(12):z=i*1.2;m.bar((0,6.2 if i%2 else 7.4,z),(0,7.4 if i%2 else 6.2,z+1.2),.06,tint=c)
        for nm,z in(name,):m.box((-.18,5.6,z-3.3),(-.10,8.1,z+3.3),'ribbed',(.62,.64,.66),'XyYzZ');m.sign(nm,(-.19,6.85,z),(0,0,1),(0,1,0),6.6,2.475)      # read by whoever drives on the right
    return f
for i,(nm,z) in enumerate((('road1',7.),('road2',7.),('road3',7.))):make(f'gantry{i+1}',gantry((nm,z)),[(-.3,-.3,.3,.3,0,7,7,0),(-.3,14.1,.3,14.7,0,7,7,0)])
def board(m):
    c=(.42,.44,.46)
    for z in(-3.,3.):m.tube((0,0,z),(0,7.4,z),.20,.16,8,tint=c)
    m.box((-.18,4.2,-5.2),(.18,8.8,5.2),'ribbed',(.50,.52,.54),'xzZyY');m.quad([(.20,8.7,5.1),(.20,4.3,5.1),(.20,4.3,-5.1),(.20,8.7,-5.1)],'plain',(.95,.95,.93))
    m.sign('poster4',(.215,6.5,3.2),(0,0,-1),(0,1,0),2.8,4.1);m.sign('cafe',(.215,7.2,-1.5),(0,0,-1),(0,1,0),6.2,1.1);m.sign('road3',(.215,5.35,-1.5),(0,0,-1),(0,1,0),5.2,1.95)
make('board',board,[(-.25,-3.25,.25,-2.75,0,7,7,0),(-.25,2.75,.25,3.25,0,7,7,0)])
def station(m):                                                                 # filling station and shop, front towards -z
    w=(.94,.94,.92);r_=(.86,.22,.10)
    for x in(-6,6):
        for z in(-4,4):m.box((x-.22,0,z-.22),(x+.22,5.,z+.22),'plain',w,'xXzZ')
    m.box((-9,5.,-7),(9,5.9,7),'plain',w);m.box((-9.03,5.15,-7.03),(9.03,5.45,7.03),'plain',r_,'xXzZ')
    for x in(-6,0,6):
        for z in(-4,4):m.quad([(x-.5,4.99,z-.5),(x+.5,4.99,z-.5),(x+.5,4.99,z+.5),(x-.5,4.99,z+.5)],'glow',(1,.97,.9))
        if x:m.box((x-.6,0,-2.6),(x+.6,.16,2.6),'concrete',(1.05,1.,.9),'xXzZY')
    m.box((-9,0,12),(9,4.2,20),'stucco',(.95,.93,.88),'xXZY');m.box((-9.2,4.2,11.8),(9.2,4.6,20.2),'concrete',(1,1,1))
    m.quad([(9,4.2,12),(9,3.,12),(-9,3.,12),(-9,4.2,12)],'plain',r_);m.sign('mart',(0,3.62,11.97),(-1,0,0),(0,1,0),7.,1.0)
    for i in range(6):x=-9+i*3.;m.quad([(x+3,3.,12.),(x+3,.0,12.),(x,.0,12.),(x,3.,12.)],'glass',(1,1,1));m.box((x-.05,0,11.94),(x+.05,3.,12.04),'plain',(.3,.31,.33),'xXz')
def light(m):                                                                   # lighthouse
    w=(.95,.94,.92);r_=(.78,.14,.10)
    for i in range(6):m.tube((0,i*3.,0),(0,i*3.+3,0),2.5-.2*i,2.3-.2*i,14,tint=r_ if i%2 else w)
    m.tube((0,18,0),(0,18.4,0),2.3,2.3,14,'concrete',caps='ab');m.tube((0,18.4,0),(0,20.4,0),.95,.95,10,'glow',(1.,.93,.70));m.tube((0,20.4,0),(0,21.9,0),1.5,.1,12,tint=r_,caps='a')
    for i in range(12):t=i*np.pi/6;p=(2.15*np.cos(t),18.4,2.15*np.sin(t));m.bar(p,(p[0],19.4,p[2]),.05,tint=(.2,.2,.22))
    for i in range(12):t=i*np.pi/6;u=t+np.pi/6;m.bar((2.15*np.cos(t),19.4,2.15*np.sin(t)),(2.15*np.cos(u),19.4,2.15*np.sin(u)),.05,tint=(.2,.2,.22))
    m.box((-.55,0,2.2),(.55,2.2,2.6),'planks',(.45,.32,.24),'xXZY')
def span(m):
    """Twelve metres of the motorway bridge, x along the road, y from its surface."""
    c=(.80,.78,.74);g=(.66,.65,.62)
    for z0,z1 in((-13.6,0),(0,13.6)):m.quad([(-6,0,z0),(-6,0,z1),(6,0,z1),(6,0,z0)],'asphalt',(.94,.94,.96))
    for z,w,t in((-.95,.08,YL),(.95,.08,YL),(-11.6,.08,W_),(11.6,.08,W_)):m.quad([(-6,.012,z-w),(-6,.012,z+w),(6,.012,z+w),(6,.012,z-w)],'plain',t)
    for z in(-8.05,-4.5,4.5,8.05):m.quad([(-6,.012,z-.07),(-6,.012,z+.07),(-1,.012,z+.07),(-1,.012,z-.07)],'plain',W_)
    m.box((-6,0,-.16),(6,.86,.16),'concrete',(1.08,1.06,1.02),'zZY');m.box((-6,-.40,-14.8),(6,-.02,14.8),'concrete',g,'y')
    for s in(-1,1):
        a,b=sorted((s*13.6,s*14.8));m.box((-6,-.62,a),(6,.20,b),'concrete',c,'zZYy');a,b=sorted((s*14.38,s*14.72));m.box((-6,.20,a),(6,.62,b),'concrete',(.92,.90,.86),'zZY')
        for x in(-4.5,-1.5,1.5,4.5):m.box((x-.05,.62,s*14.55-.05),(x+.05,1.06,s*14.55+.05),'plain',(.42,.45,.48),'xXzZ')
        m.box((-6,1.06,s*14.55-.06),(6,1.16,s*14.55+.06),'plain',(.50,.53,.56),'yYzZ')
    for z in(-11.5,-5.8,0,5.8,11.5):m.box((-6,-1.25,z-.32),(6,-.40,z+.32),'concrete',g,'zZy')
def pillar(m):
    g=(.72,.71,.68);m.box((-.85,-2.05,-12.8),(.85,-1.25,12.8),'concrete',g)
    for z in(-10,0,10):m.tube((0,-10.2,z),(0,-2.05,z),.78,.72,14,'concrete',g)
make('span',span,[]);make('pillar',pillar,[(-.85,-12.8,.85,12.8,-2.05,-1.25,7,0)]+[(-.7,z-.7,.7,z+.7,-10.2,-2.05,7,0) for z in(-10,0,10)])
make('light',light,[(-2.3,-2.3,2.3,2.3,0,18.4,7,0)])
def jetty(m):                                                                   # wooden landing stage, from the shore along +z
    c=(.62,.50,.38)
    for i in range(12):m.box((-1.1,.0,i+.03),(1.1,.09,i+.97),'planks',tuple(v*(1+.10*((i*7)%5-2)/2) for v in c))
    for x in(-.95,.95):
        m.box((x-.07,-.16,0),(x+.07,0,12),'wood',(.42,.34,.27),'xXYZz')
        for z in(.6,4.2,7.8,11.6):m.tube((x*1.1,-3.2,z),(x*1.1,.62,z),.10,.09,7,'wood',(.44,.35,.27),caps='b')
make('jetty',jetty,[(-1.1,i,1.1,i+1,-3.,.09,7,0) for i in range(12)])
make('station',station,[(-6.25,-4.25,-5.75,-3.75,0,5,7,0),(5.75,-4.25,6.25,-3.75,0,5,7,0),(-6.25,3.75,-5.75,4.25,0,5,7,0),(5.75,3.75,6.25,4.25,0,5,7,0),(-6.6,-2.6,-5.4,2.6,0,.16,7,0),(5.4,-2.6,6.6,2.6,0,.16,7,0),(-9,12,9,20,0,4.6,7,0)])
# ---- where they stand: (name, x, y, z, turn)
def stand(n,x,z,t,y=None):PUT.append((n,float(x),float(land(x,z)) if y is None else y,float(z),float(t)))
P_=lambda P,s,u:(lambda p,d:(p+side_(d)*u,np.degrees(np.arctan2(d[0],d[1]))))(*P.at(s))
for i in range(int(TOTAL//42)):
    s=20+i*42.
    if gap(s,22):continue
    c,t=P_(RING,s,0);stand('mast',*c,t+90,float(terrain.road(*c)))
for j,s in enumerate(SJ):
    for u in(1,-1):c,t=P_(RING,s-u*110,u*.55);stand(f'gantry{2 if u>0 else 1}',*c,t+(90 if u>0 else -90),float(height(*c)))
for k,s in enumerate(np.arange(300,TOTAL-200,620)):
    if gap(s,170):continue
    c,t=P_(RING,s,.55);stand(f'gantry{1+k%2}',*c,t+90,float(height(*c)))
c,t=P_(RING,REST0-180,.55);stand('gantry3',*c,t+90,float(height(*c)))
for i,s in enumerate(np.arange(170,TOTAL-100,410)):
    u=24 if i%2 else -24
    if not gap(s,60) and abs(s-REST0)>90:c,t=P_(RING,s,u);stand('board',*c,t+90+(180 if u<0 else 0))
for n_,P in ROAD+[('',P) for P in AROUND]:
    for i in range(int(P.L//34)):
        c,t=P_(P,17+i*34.,7.6*(1 if i%2 or n_=='' else -1))
        if all(np.hypot(*(Q.p-c).T).min()>9 for _,Q in ROAD if Q is not P) and min(rectd(*c,a) for a in RECT)>(9 if n_=='' else 26) and np.hypot(*(RING.p-c).T).min()>18:stand('mast1',*c,t+(0 if i%2 or n_=='' else 180))        # the arm reaches over the road
def mast1(m):
    c=(.30,.33,.35);m.box((-.2,-.3,-.2),(.2,.3,.2),'concrete',(1,1,1),'xXzZY');m.tube((0,.3,0),(0,6.6,0),.08,.055,7,tint=c)
    for a,b in(((0,6.5,0),(.4,6.95,0)),((.4,6.95,0),(1.9,7.05,0))):m.bar(a,b,.06,tint=c,caps=True)
    m.box((1.3,6.98,-.13),(2.1,7.08,.13),'plain',c);m.quad([(1.35,6.975,-.1),(2.05,6.975,-.1),(2.05,6.975,.1),(1.35,6.975,.1)],'glow',(1,.88,.66))
make('mast1',mast1,[(-.16,-.16,.16,.16,-1,6,7,0)])
y0=float(height(*REST));stand('station',REST[0],REST[1]+6,180,y0)
for x,z,t,v in STATION:stand('station',x,z,t,v)
def pad(M,x0,z0,x1,z1,y=.0,m='asphalt',t=(1,1,1)):M.quad([(x0,y,z0),(x0,y,z1),(x1,y,z1),(x1,y,z0)],m,t)
a=PADS[0];xs=np.arange(a[0],a[2]+.1,(a[2]-a[0])/9)
for u,v in zip(xs,xs[1:]):
    for z0,z1 in((terrain.RZ+13.6,terrain.RZ+30),(terrain.RZ+30,terrain.RZ+46),(terrain.RZ+46,a[3])):pad(W,u,z0,v,z1,-.02)
for x0,z0,x1,z1 in STATIONS:
    for i in range(4):
        for j in range(4):pad(W,x0+(x1-x0)*i/4,z0+(z1-z0)*j/4,x0+(x1-x0)*(i+1)/4,z0+(z1-z0)*(j+1)/4,-.02)
for i in range(18):x=a[0]+10+i*2.7+(56 if i>8 else 0);pad(W,x,a[3]-6.5,x+.1,a[3]-1.2,.0,'plain',W_)
# ---- the motorway bridge: the pieces for close by, and the whole of it, a little smaller, for far away
x0,z0,x1,z1,y=BR;zm=terrain.RZ;PILLAR=[(x0+x1)/2+s*13 for s in(-1,1)]
for i in range(6):stand('span',x0+6+12*i,zm,0,y)
for x in PILLAR:
    stand('pillar',x,zm,0,y);F.box((x-.8,y-2.,zm-12.7),(x+.8,y-1.3,zm+12.7),'concrete',(.72,.71,.68),'xXzZy')
    for z in(-10,0,10):F.box((x-.5,y-10.2,zm+z-.5),(x+.5,y-2.,zm+z+.5),'concrete',(.72,.71,.68),'xXzZ')
BOX+=[(x0,z0,x1,z1,y-1.25,y,7,0)]+[(x0,zm+s*14.55-.17,x1,zm+s*14.55+.17,y-1,y+1.1,7,0) for s in(-1,1)]
FAR_=[(i*RING.L/int(np.ceil(RING.L/24.)),(i+1)*RING.L/int(np.ceil(RING.L/24.))) for i in range(int(np.ceil(RING.L/24.)))];gone_=[(a,b) for a,b in FAR_ if b>SA and a<SB];u0,u1=[x0+s-SA for s in(gone_[0][0],gone_[-1][1])]
F.quad([(u0,y-.04,zm-14.7),(u0,y-.04,zm+14.7),(u1,y-.04,zm+14.7),(u1,y-.04,zm-14.7)],'asphalt',(.92,.92,.94));F.box((u0,y-1.2,zm-14.7),(u1,y-.04,zm+14.7),'concrete',(.72,.71,.68),'yzZ')
for s in(-1,1):F.box((x0,y-.04,zm+s*14.55-.14),(x1,y+.58,zm+s*14.55+.14),'concrete',(.92,.90,.86),'zZYxX')
# ---- harbour: a long pier with boats and a lighthouse at its head
PX0,PZ0=560.,float(terrain.coast(560.))-26;PZ1=PZ0+190;top=SEA+2.4
def dry(x,z):return float(height(x,z))
def deck(x0,z0,x1,z1,y,th=.5):
    """Concrete deck of 16 m pieces; stored from the road level like everything draped, so its own height is taken off again."""
    for u in np.arange(x0,x1-.1,8.):
        for v in np.arange(z0,z1-.1,8.):
            u1,v1=min(u+8,x1),min(v+8,z1);q=[(u,y,v),(u,y,v1),(u1,y,v1),(u1,y,v)];F.quad(q,'concrete',(.92,.90,.86))
            for s,X in((u==x0,[(u,y,v),(u,y-th-3,v),(u,y-th-3,v1),(u,y,v1)]),(u1==x1,[(u1,y,v1),(u1,y-th-3,v1),(u1,y-th-3,v),(u1,y,v)]),(v==z0,[(u1,y,v),(u1,y-th-3,v),(u,y-th-3,v),(u,y,v)]),(v1==z1,[(u,y,v1),(u,y-th-3,v1),(u1,y-th-3,v1),(u1,y,v1)])):s and F.quad(X,'concrete',(.70,.69,.67))
    BOX.append((x0,z0,x1,z1,y-5,y,7,0))
deck(PX0-3.5,PZ0,PX0+3.5,PZ1,top);deck(PX0-14,PZ1,PX0+14,PZ1+20,top);stand('light',PX0,PZ1+10,0,top)
BOAT=[(PX0+(1 if i%2 else -1)*6.2,z,90.*2*(i%3==2)) for i,z in enumerate(np.arange(PZ0+102,PZ1-10,20))]                            # x, z, turn of every boat; anybody can take one
# ---- lakes: a landing stage with two boats, and one more on the other side
for i,(x,z,a_,b_,_) in enumerate(LAKE):
    for k,t0 in enumerate((40+i*70,225+i*70)):
      for t in(t0+a for b in range(0,90,6) for a in(b,-b)):                                 # the next place along the shore where the water by the stage is deep enough
        d=A(np.cos(np.radians(t)),np.sin(np.radians(t)));q=next(q for q in np.arange(5,240,.5) if float(land(*(A(x,z)+d*q)))>SEA+.62);c=A(x,z)+d*q;n=A(-d[1],d[0]);g=float(np.degrees(np.arctan2(-d[0],-d[1])))
        if min(SEA-float(land(*(c-d*v+n*2.85*s))) for v in(6.8,12.) for s in(1,-1))>.8:break
      stand('jetty',*c,g,SEA+.62);BOAT+=[(*(c-d*9.4+n*2.85*s),g) for s in((1,-1) if k==0 else (1,))]
for i in range(8):                                                                    # steps from the beach up to the deck
    yy=float(land(PX0,PZ0-4))+(top-float(land(PX0,PZ0-4)))*(i+1)/9;F.box((PX0-3.5,yy-1.6,PZ0-4+i*.5),(PX0+3.5,yy,PZ0),'concrete',(.9,.88,.84),'xXzY');BOX.append((PX0-3.5,PZ0-4+i*.5,PX0+3.5,PZ0,yy-2,yy,7,0))
# ---- trees
def free(x,z,r):
    if min(rectd(x,z,a) for a in RECT)<r+5 or min(rectd(x,z,a) for a in PADS+STATIONS)<r+3 or terrain.road(x,z)<SEA+3.2:return False
    return np.hypot(RING.p[:,0]-x,RING.p[:,1]-z).min()>HALF+4+r and all(np.hypot(P.p[:,0]-x,P.p[:,1]-z).min()>8.5+r for P in[P for _,P in ROAD]+AROUND)
T=[];seed=[]
while len(T)<1500:
    if len(seed)<70 or R.random()<.10:
        x,z=R.uniform(-1230,1230),R.uniform(-900,740)
        if len(seed)<70:seed.append((x,z,R.uniform(16,60)))
    else:q=seed[R.integers(len(seed))];x,z=q[0]+R.normal(0,q[2]),q[1]+R.normal(0,q[2])
    if abs(x)<1270 and -950<z<760 and free(x,z,1.5) and all(np.hypot(x-a_,z-b_)>4. for a_,b_ in T):T.append((x,z));stand(f'tree{R.integers(5)}',x,z,R.integers(12)*30.)
for P,off in[(RING,20.)]+[(P,10.5) for _,P in ROAD]+[(P,11.) for P in AROUND]:                                      # rows along the roads
    for i in range(int(P.L//(26 if P is RING else 19))):
        s=9+i*(26 if P is RING else 19)
        for sg in(1,-1):
            c,_=P_(P,s,sg*off)
            if (P is RING and (gap(s,30) or abs(s-REST0)<80 or (i//9)%3==0)) or not free(*c,-1.6 if P is not RING else 1.):continue
            stand(f'tree{(i//9)%5}',*c,(i*70)%360)
for i in range(26):                                                                   # sunshades on the beach
    x=-360+i*34+R.uniform(-9,9);z=float(terrain.coast(x))-R.uniform(2,12);stand('shade',x,z,R.integers(360))
def shade(m):
    k=[(.90,.30,.22),(.96,.94,.90)]
    m.tube((0,0,0),(0,2.2,0),.03,n=6,tint=(.9,.9,.9))
    for i in range(8):a,b=i*np.pi/4,(i+1)*np.pi/4;f=lambda t,q,y:(q*np.cos(t),y,q*np.sin(t));m.both([f(a,.02,2.35),f(a,1.4,1.85),f(b,1.4,1.85),f(b,.02,2.35)],'fabric',k[i%2])
    for z in(-.9,.9):m.box((-.9,.18,z-.3),(.5,.26,z+.3),'fabric',(.30,.56,.74));m.quad([(-1.4,.62,z-.3),(-1.4,.62,z+.3),(-.9,.26,z+.3),(-.9,.26,z-.3)][::1],'fabric',(.30,.56,.74))
make('shade',shade,[(-.05,-.05,.05,.05,0,2,7,0)])
# ---- blocks of flats
def slab(x,z,w,d,h,t):
    y=min(float(height(x+a,z+b)) for a in(-w,w) for b in(-d,d))-1.5;h+=y+1.5
    b=lambda x0,y0,z0,x1,y1,z1,tint,m='plain',m2='stucco':[D.box((x0,y0,z0),(x1,y1,z1),mm,tint,f) for mm,f in(((m,'zZ'),(m2,'xX')) if w>=d else ((m,'xX'),(m2,'zZ')))]+[D.box((x0,y0,z0),(x1,y1,z1),'concrete',tint,'Y')]
    b(x-w,y,z-d,x+w,h,z+d,t);n=max(1,int(max(w,d)//9))
    for i in range(n):
        o=(i+.5)*2/n-1;s=tuple(.86*v for v in t)
        if w>=d:b(x+o*w-1.6,y,z-d-.8,x+o*w+1.6,h+3.6,z+d+.8,s,'concrete','concrete')
        else:b(x-w-.8,y,z+o*d-1.6,x+w+.8,h+3.6,z+o*d+1.6,s,'concrete','concrete')
    BOX.append((x-w-.8,z-d-.8,x+w+.8,z+d+.8,y,h,7,0))
C_=[(.93,.91,.87),(.90,.88,.86),(.86,.89,.92),(.95,.90,.82),(.88,.85,.82)];N_=0;E=[]
SITES=[(470,150),(560,-200),(700,-300),(430,-330),(120,-330),(-60,-420),(-470,190),(-620,300),(-420,420),(-150,330),(-780,180),(760,220),(860,-160),(20,480),(-820,470),(300,-480),(880,-450)]
for g,(x,z) in enumerate(SITES):
    m=int(R.integers(3,7));tall=R.random()<.5;along=R.random()<.6
    for i in range(m):
        w,d=(13+5*R.random(),5.2);u,v=(x+R.uniform(-4,4),z+(i-(m-1)/2)*26) if along else (x+(i-(m-1)/2)*40,z+(i%2)*14)
        k=[(u+a_,v+b_) for a_ in(-w,0,w) for b_ in(-d,d)]
        if all(free(*q,3.) for q in k):slab(u,v,w,d,(48 if tall else 28)+14*R.random(),C_[g%5]);E.append((u,v,w+3));N_+=1
PUT=[p for p in PUT if not(p[0].startswith('tree') and any(np.hypot(p[1]-u,p[3]-v)<q+3 for u,v,q in E))]
assert not any(float(terrain.flow(np.array(u),np.array(v)))<q+30 for u,v,q in E)
PUT=[p for p in PUT if p[0] in('span','pillar','mast','jetty') or float(terrain.flow(np.array(p[1]),np.array(p[3])))>30 or float(land(p[1],p[3]))>SEA+2.5]      # what would stand in the river
# ---- sea, and everything that can be seen from afar
for P,w,st in[(RING,14.8,24.)]+[(P,7.,16.) for _,P in ROAD]+[(P,7.,16.) for P in AROUND]:
    k=int(np.ceil(P.L/st))
    for i in range(k):
        if P is not RING or not((i+1)*P.L/k>SA and i*P.L/k<SB):strip(P,i*P.L/k,(i+1)*P.L/k,-w,w,-.05,'asphalt',(.92,.92,.94),FAR)
if __name__=='__main__':
    names=list(I);out=dict(put=np.array([(names.index(n),x,y,z,t) for n,x,y,z,t in PUT]),names=names,rest=REST,boat=np.array(BOAT,float),deck=np.array([BR,(PX0-3.5,PZ0,PX0+3.5,PZ1,top),(PX0-14,PZ1,PX0+14,PZ1+20,top)]),box=np.array(BOX),lod=np.array([(l[1],l[2],l[3]) if l else (0,0,0) for _,_,l in I.values()],float))
    def few(a,q=.03):
        u,i=np.unique(np.round(a['tint']/q).astype(int),axis=0,return_inverse=True);a['tint']=np.stack([np.bincount(i.ravel(),a['tint'][:,j])/np.bincount(i.ravel()) for j in range(3)],1)[i.ravel()];return a
    for n,m in dict(w=W,far=FAR,f=F,d=D).items():out.update({f'{n}_{k}':v for k,v in few(m.arrays()).items()})
    for n,(m,b,_) in I.items():out.update({f'i_{n}_{k}':v for k,v in few(m.arrays()).items()});out[f'b_{n}']=np.array(b,float).reshape(-1,8)
    np.savez(Path(__file__).parent/'work/outer.npz',**out);t=out['w_P'].mean(1)//64;print('near pieces',len(W.q),'most in a tile',np.unique(t[:,[0,2]],axis=0,return_counts=True)[1].max(),'far roads',len(FAR.q),'always',len(F.q),'flats',len(D.q),'blocks',N_,'instances',len(PUT),'solids',len(BOX))
