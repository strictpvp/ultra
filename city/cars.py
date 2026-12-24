"""Cars and the lorry. The front looks along +x, the driver sits at z < 0. The body is one skin round the car (rows from the sill to the belt line, wheel arches cut into the lower edge), closed by bonnet, boot and cabin.
Wheels are marked by S.grp (1.. front, 11.. rear), so that the shader can roll and steer them; the driver's door is DOOR, its mirror DOOR+1, and turns about HINGE."""
from shapes import *
import lining
INK=(.030,.031,.034);DARK=(.085,.088,.095);CHROME=(.74,.75,.78);TYRE=(.045,.045,.048);LINE=(.10,.098,.10);ROOF=(.50,.48,.45);SEAT_=(.20,.185,.175);DOOR=21;HINGE={}                # HINGE: (ahead, to the driver's side) in metres
#          half length, half width, roof; wheel radius, axles; cowl and rear edge of the cabin at the belt; roof from .. to; belt line: (x, y) from the nose to the tail; floor; pelvis of the driver
T=dict(
 sedan=dict(L=2.36,W=.97,H=1.62,r=.345,ax=(1.45,-1.42),cab=(.98,-1.72),top=(.20,-1.02),belt=[(2.36,.74),(2.0,.86),(1.45,.95),(.98,1.02),(-.3,1.04),(-1.2,1.07),(-1.72,1.09),(-2.2,1.06),(-2.36,1.0)],floor=.24,x=-.14),
 hatch=dict(L=2.04,W=.95,H=1.64,r=.335,ax=(1.28,-1.26),cab=(.94,-1.92),top=(.18,-1.44),belt=[(2.04,.78),(1.7,.90),(1.28,.98),(.94,1.05),(-.3,1.08),(-1.2,1.12),(-1.92,1.14),(-2.04,1.05)],floor=.25,x=-.14),
 suv=dict(L=2.32,W=1.0,H=1.86,r=.395,ax=(1.42,-1.38),cab=(1.0,-2.14),top=(.34,-1.84),belt=[(2.32,.96),(2.0,1.08),(1.42,1.15),(1.0,1.19),(-.3,1.21),(-1.4,1.24),(-2.14,1.26),(-2.32,1.18)],floor=.38,x=-.06),
 van=dict(L=2.46,W=1.0,H=2.04,r=.36,ax=(1.52,-1.42),cab=(1.86,-2.38),top=(1.14,-2.24),belt=[(2.46,.86),(2.3,.98),(1.86,1.14),(1.0,1.20),(-.3,1.20),(-1.4,1.20),(-2.38,1.20),(-2.46,1.12)],floor=.42,x=.72))
def smooth(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def line(k):
    a=np.array(sorted(k),float);x,y=a[:,0],a[:,1];h=np.diff(x);d=np.diff(y)/h;m=np.r_[d[0],[0 if p*q<=0 else 2*p*q/(p+q) for p,q in zip(d,d[1:])],d[-1]]
    def f(q):
        q=np.clip(q,x[0],x[-1]);i=min(max(int(np.searchsorted(x,q,'right'))-1,0),len(h)-1);u=(q-x[i])/h[i];return y[i]*(1+2*u)*(1-u)**2+m[i]*h[i]*u*(1-u)**2+y[i+1]*u*u*(3-2*u)+m[i+1]*h[i]*u*u*(u-1)
    return f
def grid(S,V,look,away,both=None,part=None):
    """A smooth skin over the points V (n,m,3). look(i,j) -> (material, colour) or None; away: a point inside."""
    V=np.asarray(V,float);n,m=V.shape[:2];N=np.cross(np.gradient(V,axis=0),np.gradient(V,axis=1));l=np.linalg.norm(N,axis=-1,keepdims=True);N=np.where(l>1e-9,N/np.maximum(l,1e-9),0)
    N*=np.where((N*(V-A(*away))).sum(-1,keepdims=True)<0,-1,1);bad=np.linalg.norm(N,axis=-1)<.5;N[bad]=(0,1,0)
    for i in range(n-1):
        for j in range(m-1):
            c=look(i,j)
            if c is None:continue
            q=[(i,j+1),(i,j),(i+1,j),(i+1,j+1)];P=np.array([V[k] for k in q]);nn=np.array([N[k] for k in q]);g=np.cross(P[2]-P[0],P[3]-P[1])
            if np.linalg.norm(g)<2e-6:continue
            if g@nn.sum(0)<0:P,nn=P[::-1],nn[::-1]
            if min(np.linalg.norm(P[(k+1)%4]-P[k]) for k in range(4))<1e-5:            # a corner is missing
                k=[k for k in range(4) if np.linalg.norm(P[(k+1)%4]-P[k])<1e-5][0];P=np.roll(P,-k,0);nn=np.roll(nn,-k,0);P=P[[0,2,3,0]] if 0 else P
            g_=S.grp;S.grp=DOOR if part and part(i,j) else g_
            S.quad(P,c[0],c[1],N=nn)
            if both and both(i,j):o=turned(P);S.quad(P[o],c[0],LINE if c[0]!='glass' else c[1],N=-nn[o])
            S.grp=g_
def wheel(S,x,z,r,w,no,seg=12):
    """Tyre with a round shoulder; the rim is one square, the shader draws it and rolls it. Outside at z*sign."""
    s=np.sign(z);g=S.grp;S.grp=no;c=lambda a,q,d:(x+q*np.sin(a),r+q*np.cos(a),z+s*d);G=[2*np.pi*(i+.5)/seg+np.pi/seg for i in range(seg+1)]
    def ring(q0,d0,q1,d1,n0,n1):
        for a,b in zip(G,G[1:]):
            P=[c(a,q0,d0),c(a,q1,d1),c(b,q1,d1),c(b,q0,d0)];nn=[(np.sin(k)*n[0],np.cos(k)*n[0],s*n[1]) for k,n in((a,n0),(a,n1),(b,n1),(b,n0))];k_=np.dot(np.cross(np.subtract(P[2],P[0]),np.subtract(P[3],P[1])),np.add(nn[0],nn[1]))>0
            S.quad(P if k_ else P[::-1],'plain',TYRE,N=nn if k_ else nn[::-1])
    ring(r,-w,r,-.020,(1,0),(1,.15));ring(r,-.020,r*.92,.0,(1,.3),(.3,1));ring(r*.92,.0,r*.70,-.006,(.15,1),(-.15,1))
    R=r*.715;q=[(-1,1),(-1,-1),(1,-1),(1,1)] if s>0 else [(1,1),(1,-1),(-1,-1),(-1,1)];S.quad([(x+u*R,r+v*R,z-s*.007) for u,v in q],'rim',(1,1,1),uv=q);S.grp=g
seat=lambda c:min(c['floor']-.12,c['H']-.115-1.54)      # how high the driver's origin is; the pelvis is .06 behind it
def inside(S,sf,floor,W,x0,x1,dash,rear,H,zl):
    """Seats, dashboard, steering wheel, lining. sf: pelvis of the driver, H: height of the origin."""
    f=[x0,0,x1+.45,x1+.2,x1]
    for a,b in zip(f,f[1:]):S.quad([(b,floor,-zl(b)),(b,floor,zl(b)),(a,floor,zl(a)),(a,floor,-zl(a))],'fabric',LINE)
    k=(.075,.075,.08)
    S.box((sf+.50,floor+.42,-W+.09),(x0-.02,dash,W-.09),'plain',k,'xY');S.box((sf+.492,dash-.20,-.13),(sf+.50,dash-.03,.17),'glow',(.05,.16,.24),'x');S.box((sf+.489,dash-.13,-.52),(sf+.50,dash-.02,-.22),'glow',(.10,.13,.16),'x')
    for z in(-.36,.36):
        S.box((sf-.24,floor,z-.24),(sf+.24,max(floor+.03,H+.25),z+.24),'fabric',SEAT_,'XYzZ')
        with S.at((sf-.17,floor+.04,z),rot((0,0,1),13)):S.box((-.12,0,-.23),(.0,.60,.23),'fabric',SEAT_,'xXYzZ');S.box((-.09,.63,-.12),(-.01,.80,.12),'fabric',SEAT_,'xXYzZ')
    if rear:q=x1+.54;S.box((q-.1,floor,-W+.12),(q+.46,max(floor+.03,H+.25),W-.12),'fabric',SEAT_,'XY');S.box((q-.16,floor+.18,-W+.12),(q-.02,floor+.78,W-.12),'fabric',SEAT_,'XYzZ')
    o=A(sf+.375,H+.965,-.36);n=10;v=rot((0,0,1),24)
    for i in range(n):a,b=2*np.pi*i/n,2*np.pi*(i+1)/n;p=lambda g:o+v@A(0,.175*np.cos(g),.175*np.sin(g));S.bar(p(a),p(b),.026,tint=INK)
    S.bar(o+v@A(.16,0,0),o,.045,tint=INK);S.bar(o+v@A(0,0,-.16),o+v@A(0,0,.16),.030,.016,tint=DARK)
def trims(S,floor,W,sf,x1,dash):
    """What one touches in there."""
    k=(.075,.075,.08);soft=(.150,.146,.146)
    # console with lever, brake and a cup, pedals, vents, glove box, hood over the dials, mirror and visors
    S.box((sf-.30,floor,-.105),(sf+.50,floor+.20,.105),'plain',k,'xYzZ');S.box((sf-.30,floor+.20,-.09),(sf-.02,floor+.27,.09),'fabric',SEAT_,'xXYzZ');S.box((sf+.02,floor+.2005,-.07),(sf+.40,floor+.204,.07),'plain',(.14,.142,.15),'Y')
    S.bar((sf+.26,floor+.20,0),(sf+.22,floor+.34,0),.018,tint=CHROME);S.box((sf+.195,floor+.33,-.022),(sf+.245,floor+.385,.022),'plain',INK);S.bar((sf-.02,floor+.23,.075),(sf+.16,floor+.27,.075),.026,tint=INK,caps=True)
    S.tube((sf+.09,floor+.20,-.03),(sf+.09,floor+.30,-.03),.030,.036,7,tint=(.86,.83,.78));S.disc((sf+.09,floor+.301,-.03),.036,7,tint=(.36,.20,.12))
    for z in(-.44,-.30):S.box((sf+.49,floor+.10,z-.035),(sf+.505,floor+.19,z+.035),'plain',(.30,.31,.33),'xXYyzZ');S.bar((sf+.505,floor+.17,z),(sf+.56,floor+.36,z),.018,tint=k)
    top=dash;x=sf+.50
    for z in(-W+.20,-.20,.24,W-.20):S.box((x-.010,top-.085,z-.055),(x,top-.025,z+.055),'plain',INK,'xYyzZ');[S.box((x-.016,top-.075+i*.018,z-.05),(x-.008,top-.069+i*.018,z+.05),'plain',(.26,.27,.29),'xY') for i in range(3)]
    S.box((x-.006,top-.33,.20),(x,top-.12,W-.16),'plain',soft,'xYyzZ');S.box((x-.016,top-.155,.42),(x-.006,top-.14,.56),'plain',CHROME,'xYy');S.box((x-.07,top-.01,-.56),(x+.14,top+.035,-.18),'plain',k,'xXYyzZ')
def car(S,kind,paint,light=None):
    c=T[kind];L,W,H,r=c['L'],c['W'],c['H'],c['r'];D=line(c['belt']);xc,xr=c['cab'];xw,xe=c['top'];sill=.215 if kind!='suv' else .30;van=kind=='van'
    dark=tuple(v*.55 for v in paint) if paint[0]<1.9 else (1.99,.55,0.);k=A(xc,0,0)
    # ---- the outline from above, front middle to rear middle; columns stand closer at the wheels and the corners
    p,q=9.,2.7;zx=lambda x:W*(1-min(abs(x)/L,1)**p)**(1/q);xz=lambda f:L*(1-f**q)**(1/p);ra=r+.055
    X=[L]+[xz(f) for f in(.36,.60,.80,.94)];arch=[]
    for a in c['ax']:
        arch+=[a+ra+.0015]+[a+ra*np.cos(t) for t in np.linspace(0,np.pi,6)]+[a-ra-.0015]
    mid=[xc-.12,(xc-.12+(xc+xr)/2-.05)/2,(xc+xr)/2-.05] if not van else [1.0,.45,-.10];HINGE[kind]=(mid[0],W-.06);seam=[mid[0],mid[2],max(xr+.30,c['ax'][1]+ra*.72)];X=sorted({*X,*[-v for v in X],*arch,*[v for v in mid if c['ax'][1]+ra+.05<v<c['ax'][0]-ra-.05],seam[2]},reverse=True);X=[x for i,x in enumerate(X) if i==0 or x in seam or X[i-1]-x>.0012]
    def low(x):
        for a in c['ax']:
            if abs(x-a)<=ra+1e-4:return max(sill,r+np.sqrt(max(ra*ra-(x-a)**2,0)))
        return sill+.05*smooth(.86,1.,abs(x)/L)
    R=[0,.17,.40,.62,.82,1.];inset=line([(0,.060),(.10,.022),(.42,.0),(.66,.004),(.80,.012),(.90,.030),(1.,.075)]);off=line([(0,.07),(.16,.012),(.36,.0),(.60,.022),(.85,.055),(1.,.12)])
    def point(x,v,s):
        y0=low(x);y1=D(x);y=y0+(y1-y0)*v;h=(y-sill)/(y1-sill);z=zx(x);e=smooth(.80,1.,abs(x)/L);flare=.016*sum(np.exp(-((abs(x-a)-ra*.8)/.13)**2) for a in c['ax'])*smooth(1.,.55,h)
        return (x-np.sign(x)*off(np.clip(h,0,1))*e*(1. if x>0 or not van else .5),y,s*max(z-inset(np.clip(h,0,1))*min(1,z/(.3*W))+flare*(1-e),0.))
    n=len(X);ring=[(x,1) for x in X]+[(x,-1) for x in X[::-1]];V=np.array([[point(x,v,s) for v in R] for x,s in ring]);half=2*n
    def skin(i,j):
        a,b=ring[i],ring[min(i+1,half-1)];x=(a[0]+b[0])/2;z=(zx(a[0])+zx(b[0]))/2/W
        if i==n-1:return None
        if j==0:return 'plain',DARK
        if x>L*.86 and j==1 and z<.80:return 'plain',INK
        if x>L*.80 and j==3 and z>.42:return 'plain',(.16,.17,.19)
        if x>L*.86 and j in(2,3) and z<=.40:return 'plain',INK
        if x<-L*(.80 if not van else .86) and j==3 and z>.45:return 'plain',(.16,.012,.012)
        return 'plain',paint
    door=lambda i,j:i>n-1 and j>0 and mid[2]-1e-4<(ring[i][0]+ring[min(i+1,half-1)][0])/2<mid[0]+1e-4
    grid(S,V,skin,(0,.5,0),door,door)
    # ---- bonnet and boot: from one upper edge to the other, a little crowned; the middle of nose and tail closes them
    cols=[-1,-.82,-.42,0,.42,.82,1]
    for xs in([x for x in X if x>xc-.01]+[xc],[xr]+[x for x in X if x<xr+.01]):
        if len(xs)<2:continue
        G=[]
        for x in xs:e=A(*point(x,1.,1));G.append([(e[0],e[1]+(.055 if x>0 else .035)*(1-s*s)*min(1,e[2]/(.5*W)),s*e[2]) for s in cols])
        grid(S,G,lambda i,j:('plain',paint),(np.mean(xs),0,0))
    # ---- the cabin: glass set between posts, roof with round edges
    wb=lambda x:point(x,1.,1)[2]-.012;wr=W-(.27 if not van and kind!='suv' else .20);ry=lambda x:H-.055-.05*smooth(.35,1.,abs((x-(xw+xe)/2)/((xw-xe)/2+1e-6))) ;U=[0,.05,.47,.515,.80 if kind!='sedan' else .84,.90 if kind!='sedan' else .92,1.];Q=[0,.055,.5,.935,1.]
    if kind=='suv':U=[0,.05,.40,.44,.70,.74,.95,1.]
    if van:k_=lambda x:(x-xc)/(xr-xc);U=[0,.05,k_(mid[0])-.008,k_(mid[0])+.008,k_(mid[2])-.012,k_(mid[2])+.012,.90,1.]
    for s in(1,-1):
        G=[]
        for u in U:
            b=A(xc+(xr-xc)*u,D(xc+(xr-xc)*u)-.004,wb(xc+(xr-xc)*u));t=A(xw+(xe-xw)*u,ry(xw+(xe-xw)*u),wr);G.append([(b+(t-b)*w+A(0,0,.030*4*w*(1-w)))*A(1,1,s) for w in Q])
        post=(0,len(U)-2);pil=(2,4) if len(U)==8 else (2,);own=3 if van else 1          # own: the window in the driver's door
        def side(i,j):
            if i in post or (kind!='suv' and i==len(U)-3 and 0):return 'plain',paint
            if i in pil or j in(0,3):return 'plain',INK
            if van and light!='win' and i>=5:return 'plain',paint
            return 'glass',(.4,.4,.4)
        grid(S,G,side,(0,1,0),lambda i,j:side(i,j)[0]!='glass' or s<0 and i==own,lambda i,j:s<0 and i==own)
    E=[-1,-.955,-.5,0,.5,.955,1]
    for x0,x1,bow,sg in((xc,xw,.17,1),(xr,xe,.10 if not van else .04,-1)):
        G=[]
        for e in E:
            b=A(x0+sg*bow*(1-e*e),D(x0)+.004+.03*(1-e*e),e*wb(x0));t=A(x1+sg*bow*.42*(1-e*e),ry(x1)+.030*(1-e*e),e*wr);G.append([b+(t-b)*w+A(sg*.022*4*w*(1-w),0,0) for w in(0,.07,.5,.94,1.)])
        def pane(i,j):
            if i in(0,5):return 'plain',paint
            if j in(0,3):return 'plain',INK
            if van and sg<0 and light!='win' and i in(2,3) and 0:return 'plain',paint
            return 'glass',(.4,.4,.4)
        grid(S,G,pane,(0,1,0),lambda i,j:pane(i,j)[0]!='glass')
        for s,g in((-1,G[0]),(1,G[-1])):
            f=lambda w:A(xc if sg>0 else xr,D(xc if sg>0 else xr)-.004,wb(xc if sg>0 else xr))*(1-w)+A(xw if sg>0 else xe,ry(xw if sg>0 else xe),wr)*w+A(0,0,.030*4*w*(1-w));e=[f(w)*A(1,1,s) for w in(0,.07,.5,.94,1.)]
            for i in range(4):Pq=[g[i+1],g[i],e[i],e[i+1]];S.both(Pq,'plain',paint)
    G=[]
    for f in(0,.12,.5,.88,1.):
        x=xw+(xe-xw)*f;G.append([(x+(.17*.42*(1-e*e) if f==0 else -.042*(1-e*e) if f==1 and not van else 0),ry(x)+(.030*(1-e*e) if f in(0,1) else [0,.032,.050,.056,.050,.032,0][m]),e*wr) for m,e in enumerate((-1,-.90,-.5,0,.5,.90,1))])
    grid(S,G,lambda i,j:('plain',paint),(0,.5,0));S.quad([(xe,H-.115,wr-.05),(xe,H-.115,-wr+.05),(xw,H-.115,-wr+.05),(xw,H-.115,wr-.05)],'fabric',ROOF)
    f=[xw+(xe-xw)*v for v in(0,.2,.5,.8,1.)]                                        # the lining of the roof comes down to the windows
    for s in(1,-1):
        for a,b in zip(f,f[1:]):Pq=[(a,H-.115,s*(wr-.05)),(a,ry(a)-.012,s*(wr+.012)),(b,ry(b)-.012,s*(wr+.012)),(b,H-.115,s*(wr-.05))];S.quad(Pq if s<0 else Pq[::-1],'fabric',ROOF)
    e=[-1,-.5,0,.5,1]
    for x0,bow,sg in((xw,.17,1),(xe,.10 if not van else .04,-1)):
        for a,b in zip(e,e[1:]):g=lambda e:A(x0+sg*(bow*.42*(1-e*e)+.010),ry(x0)+.030*(1-e*e)-.014,e*wr);h=lambda e:A(x0,H-.115,e*(wr-.05));Pq=[h(a),g(a),g(b),h(b)];S.quad(Pq if sg>0 else Pq[::-1],'fabric',ROOF)
    for s in(-1,1):S.box((xw+.02,H-.130,min(s*.10,s*(wr-.12))),(xw+.20,H-.116,max(s*.10,s*(wr-.12))),'fabric',(.42,.40,.38),'xXyzZ')
    S.bar((xw+.06,H-.115,0),(xw+.09,H-.20,0),.014,tint=INK);S.box((xw+.085,H-.245,-.12),(xw+.105,H-.185,.12),'plain',INK);S.quad([(xw+.0845,H-.19,-.112),(xw+.0845,H-.24,-.112),(xw+.0845,H-.24,.112),(xw+.0845,H-.19,.112)],'plain',(.50,.56,.62))
    # ---- under the skin: floor, wheel housings, lining
    fl=c['floor'];b=[L-.10,L*.93,L*.80,0,-L*.80,-L*.93,-L+.10]
    for p0,p1 in zip(b,b[1:]):u,v=max(zx(p0)-.11,.05),max(zx(p1)-.11,.05);S.both([(p1,sill+.004,-v),(p1,sill+.004,v),(p0,sill+.004,u),(p0,sill+.004,-u)],'plain',(.02,.02,.02))
    for i,a in enumerate(c['ax']):
        for s in(1,-1):
            t=np.linspace(-.1,np.pi+.1,6);e=[(a+ra*1.02*np.cos(v),r+ra*1.02*np.sin(v)) for v in t];z0,z1=s*(W-.03),s*(W-.31)
            for (x0,y0),(x1,y1) in zip(e,e[1:]):P=[(x0,y0,z0),(x0,y0,z1),(x1,y1,z1),(x1,y1,z0)];S.quad(P if s<0 else P[::-1],'plain',(.018,.018,.02))
            for f in((0,1,4,5),(1,2,3,4)):P=[(*e[v],z1) for v in f];S.quad(P if s<0 else P[::-1],'plain',(.018,.018,.02)) if s<0 else S.quad(P[::-1],'plain',(.018,.018,.02))
            wheel(S,a,s*(W-.022),r,.20,(1 if i==0 else 11)+(s<0))
    x0,x1=xc-.02,max(xr+.04,-L+.30)
    zl=lambda x:min(W-.105,wb(x)-.03,zx(x)-.10);b=sorted({x1,max(x1+.12,-L*.90),max(x1+.3,-L*.74),mid[2],mid[0],x0})
    for p0,p1 in zip(b,b[1:]):
        if p1-p0<.01:continue
        for s in(1,-1):S.grp=DOOR if s<0 and p0>=mid[2]-1e-4 and p1<=mid[0]+1e-4 else -1;e=[(p0,D(p0)-.012,s*zl(p0)),(p0,sill,s*zl(p0)),(p1,sill,s*zl(p1)),(p1,D(p1)-.012,s*zl(p1))];S.quad(e[::-1] if s>0 else e,'fabric',LINE);S.grp=-1
    # the driver's door: its edges, a rest for the arm, and the frame it leaves open
    for x,sg in((mid[0],1),(mid[2],-1)):
        for g_,k in((DOOR,sg),(-1,-sg)):
            S.grp=g_;o=.004*k
            for v0,v1 in zip(R[1:],R[2:]):a,b_=A(*point(x,v0,-1)),A(*point(x,v1,-1));e=[(x-o,b_[1],b_[2]+.004),(x-o,a[1],a[2]+.004),(x-o,a[1],-zl(x)+.002),(x-o,b_[1],-zl(x)+.002)];S.quad(e if k>0 else e[::-1],'plain',dark if g_>0 else DARK)
    S.grp=DOOR;a,b_=A(*point(mid[0],R[1],-1)),A(*point(mid[2],R[1],-1));S.quad([(mid[0],a[1],a[2]),(mid[0],a[1],-zl(mid[0])),(mid[2],b_[1],-zl(mid[2])),(mid[2],b_[1],b_[2])],'plain',DARK)
    S.grp=-1;b=sorted({xr,x1,mid[2],mid[0],(mid[0]+mid[2])/2,(mid[2]+xr)/2,x0,xc})
    for p0,p1 in zip(b,b[1:]):
        for s in(1,-1):
            S.grp=DOOR if s<0 and p0>=mid[2]-1e-4 and p1<=mid[0]+1e-4 else -1;q0,q1=min(max(p0,x1),x0),min(max(p1,x1),x0);e=[(p0,D(p0)+.012,s*(wb(p0)+.010)),(q0,D(p0)-.014,s*(zl(q0)-.012)),(q1,D(p1)-.014,s*(zl(q1)-.012)),(p1,D(p1)+.012,s*(wb(p1)+.010))];S.both(e,'plain',(.075,.075,.08));S.grp=-1
    e=[-1,-.5,0,.5,1]                                                              # under the windscreen and the rear window
    for xq,xo,bow,sg in((x0,xc,.17,1),(x1,xr,.10 if not van else .04,-1)):
        for u_,v_ in zip(e,e[1:]):g=lambda e:A(xo+sg*(bow*(1-e*e)+.014),D(xo)+.016+.03*(1-e*e),e*wb(xo));h=lambda e:A(xq,D(xo)-.032,e*zl(xq));S.both([g(u_),h(u_),h(v_),g(v_)],'plain',(.075,.075,.08))
    back=max(xr+.34,c['ax'][1]+ra+.02)
    for xa,xe_,s in((mid[0],mid[2],1),(mid[2],back,1),(mid[2],back,-1)):
        if van and xe_==back:continue
        z=lambda x:zl(x);x=xe_+.16;y=D(x);l=xa-xe_
        if l<.45:continue
        S.box((x,y-.30,min(s*z(x),s*(z(x)-.055))),(xa-.12,y-.24,max(s*z(x),s*(z(x)-.055))),'plain',(.075,.075,.08),'xXYyzZ');S.box((x+.08,y-.15,min(s*z(x),s*(z(x)-.018))),(x+.22,y-.12,max(s*z(x),s*(z(x)-.018))),'plain',CHROME,'xXYyzZ')
        S.quad([(x-.06,y-.36,s*(z(x)-.004)),(x-.06,fl+.08,s*(z(x)-.004)),(xa-.08,fl+.08,s*(z(x)-.004)),(xa-.08,y-.36,s*(z(x)-.004))][::-s],'fabric',(.17,.165,.165))
    S.grp=DOOR;x=mid[2]+.18;S.quad([(x-.06,D(x)-.36,-zl(x)+.004),(x-.06,fl+.08,-zl(x)+.004),(mid[0]-.10,fl+.08,-zl(x)+.004),(mid[0]-.10,D(x)-.36,-zl(x)+.004)],'fabric',(.17,.165,.165))
    x=mid[2]+.18;S.box((x,D(x)-.30,-zl(x)-.004),(mid[0]-.22,D(x)-.24,-zl(x)+.055),'plain',(.075,.075,.08),'xXYyZ');S.box((x+.10,D(x)-.15,-zl(x)),(x+.24,D(x)-.12,-zl(x)+.018),'plain',CHROME,'xXYyZ')
    S.grp=-1;e=[(mid[0],a[1]-.006,a[2]),(mid[0],a[1]-.006,-zl(mid[0])+.05),(mid[2],b_[1]-.006,-zl(mid[2])+.05),(mid[2],b_[1]-.006,b_[2])];S.quad(e[::-1],'plain',DARK)
    for x,s in((x1,1),(x0,-1)):z=zl(x);b=D(x)-.012;S.quad([(x,b,s*z),(x,sill,s*z),(x,sill,-s*z),(x,b,-s*z)],'fabric',LINE)
    inside(S,c['x'],fl,W,x0,x1,D(xc)-.03,not van,seat(c),zl);trims(S,fl,W,c['x'],x1,D(xc)-.03)
    if not van:S.box((x1,fl+.76,-zl(x1)),(x1+.30,fl+.80,zl(x1)),'fabric',LINE,'XYy')                        # shelf behind the back seat
    if kind in('van',):                                                             # wall behind the seats, with a window
        x=mid[2]-.02;S.box((x-.02,fl,-W+.11),(x,H-.62,W-.11),'fabric',LINE);S.box((x-.02,H-.22,-W+.16),(x,H-.10,W-.16),'fabric',LINE);[S.box((x-.02,H-.62,min(s*.42,s*(W-.13))),(x,H-.22,max(s*.42,s*(W-.13))),'fabric',LINE) for s in(1,-1)]
    # ---- small things: seams, handles, mirrors, grille, lamps' rims, plates, exhaust
    for s in(1,-1):
        F=A(1,1,s)
        for x in seam:
            for a,b in zip(R[1:],R[2:]):
                f=lambda v:A(*point(x,v,1))+A(0,0,.0035);a_,b_=f(a),f(b);h=A(.0055,0,0);P=[(b_-h)*F,(a_-h)*F,(a_+h)*F,(b_+h)*F];S.quad(P if s>0 else P[::-1],'plain',(.012,.012,.013))
        for x in((mid[2]+.13),seam[2]+.20):
            if x<xr+.2:continue
            S.grp=DOOR if s<0 and x==mid[2]+.13 else -1;a=A(*point(x,.80,1));S.box((x,a[1]-.013,min(s*(a[2]-.01),s*(a[2]+.030))),(x+.19,a[1]+.013,max(s*(a[2]-.01),s*(a[2]+.030))),'plain',CHROME if kind=='sedan' else paint)
        x=min(xc-.24,mid[0]-.12);y=D(x);z=wb(x);S.grp=DOOR+1 if s<0 else -1;S.bar(A(x,y+.02,s*(z-.02)),A(x+.02,y+.07,s*(z+.10)),.05,.03,tint=INK,up=(1,0,0))
        with S.at((x+.03,y+.115,s*(z+.165)),rot((0,1,0),-s*8)):S.box((-.045,-.065,-.095),(.035,.062,.095),'plain',paint,'XxYyZz');S.box((.035,-.050,-.075),(.060,.048,.075),'plain',paint,'XYyZz');S.quad([(-.0455,.052,-.085),(-.0455,-.055,-.085),(-.0455,-.055,.085),(-.0455,.052,.085)],'plain',(.50,.56,.62))
        S.grp=-1
    for s in(1,-1):
        F=A(1,1,s);u=lambda x,v:A(*point(x,v,1))+A(.003 if x>0 else -.003,0,.002)
        for (xa,_),(xb,_) in zip(ring[:n],ring[1:n]):
            back=(xa+xb)/2<0
            if not(L*(.80 if not back or not van else .86)<abs(xa+xb)/2 and (zx(xa)+zx(xb))/2>(.45 if back else .42)*W):continue
            for v0,v1,k in((.765,.800,(.85,.02,.015)),(.650,.690,(.55,.015,.012))) if back else((.775,.805,(1.,1.,.97)),(.645,.700,(.72,.76,.80))):e=[u(xb,v1)*F,u(xb,v0)*F,u(xa,v0)*F,u(xa,v1)*F];S.quad(e if s>0 else e[::-1],'glow',k)
    nose=lambda y:A(*point(L*.9995,(y-low(L))/(D(L)-low(L)),1))[0];tail=lambda y:-A(*point(-L*.9995,(y-low(L))/(D(-L)-low(L)),1))[0]
    ys=[low(L)+(D(L)-low(L))*v for v in(.44,.53,.62,.71,.80)];gw=W*.33
    for y in ys:S.box((nose(y)-.05,y-.006,-gw),(nose(y)+.006,y+.006,gw),'plain',CHROME if kind!='suv' else (.20,.20,.21),'XYyzZ')
    y=(ys[1]+ys[3])/2;S.box((nose(y)-.01,y-.045,-.045),(nose(y)+.016,y+.045,.045),'plain',CHROME,'XYyzZ')
    y=low(L)+.29*(D(L)-low(L));S.sign('plate',(nose(y)+.012,y,0),(0,0,-1),(0,1,0),.46,.115);y=low(L)+.50*(D(-L)-low(L));S.sign('plate',(-tail(y)-.010,y,0),(0,0,1),(0,1,0),.46,.115)
    S.box((-L-.004,low(L)+.10,-W*.55),(-L+.06,low(L)+.13,W*.55),'plain',CHROME if kind=='sedan' else DARK,'xYyzZ');S.tube((-L+.10,sill+.045,W*.55),(-L-.02,sill+.045,W*.55),.032,.032,7,tint=CHROME,caps='b')
    if kind=='suv' and not light:
        for s in(1,-1):S.bar((xw-.35,H+.015,s*(wr-.10)),(xe+.35,H+.015,s*(wr-.10)),.030,.05,tint=(.45,.46,.48),caps=True)
    if light=='taxi':
        S.box((-.42,H-.01,-.28),(-.20,H+.15,.28),'plain',(.95,.75,.1));S.sign('taxi',(-.196,H+.07,0),(0,0,-1),(0,1,0),.50,.14);S.sign('taxi',(-.424,H+.07,0),(0,0,1),(0,1,0),.50,.14)
    if light=='police':
        S.box((-.44,H,-.62),(-.18,H+.03,.62),'plain',INK)
        for a,b,t in((-.60,-.10,(.94,.04,.05)),(-.10,.10,(.85,.86,.88)),(.10,.60,(.05,.15,.95))):S.box((-.42,H+.03,a),(-.20,H+.13,b),'glow' if abs(a+b)>.1 else 'plain',t)
def truck(S,paint,load=True):
    """Small lorry: cab over the engine, open bed."""
    L,W,H=2.50,.98,2.14;r=.36;ax=(1.66,-1.50);xb=.78;sill=.36
    P=[(2.47,.34),(2.50,.46),(2.50,.92),(2.46,1.12),(2.38,1.24),(1.98,2.02),(1.86,2.11),(1.55,2.14),(.95,2.13),(.84,2.08)];cs=[-1,-.90,-.5,0,.5,.90,1]
    bow=lambda e,y:.09*(1-e*e)*smooth(2.1,1.2,y);wid=lambda y:W-.012-.13*smooth(1.15,2.14,y)
    G=[[(x+bow(e,y)*(x>1.9)-.03*(abs(e)==1)*(x>1.9),y-.03*(abs(e)==1)*(y>2.05),e*wid(y)) for e in cs] for x,y in P]
    def front(i,j):
        if i==0:return 'plain',DARK
        if i==4:return ('glass',(.4,.4,.4)) if j in(1,2,3,4) else ('plain',paint)
        if i==1 and j in(0,1,4,5):return 'plain',paint
        if i==2 and j in(1,2,3,4):return 'plain',INK
        return 'plain',paint
    grid(S,G,front,(1.4,1.1,0),lambda i,j:i==4 and j in(0,5))
    for s in(1,-1):
        F=A(1,1,s);f=lambda q,m,t,o=0.,b=False:(S.both if b else S.quad)([A(x,y,wid(y)+o)*F for x,y in(q if s>0 else q[::-1])],m,t);xf=lambda y:float(np.interp(y,[v[1] for v in P[:7]],[v[0] for v in P[:7]]))-.028
        fx=lambda y:float(np.interp(y,[v[1] for v in P[:7]],[v[0] for v in P[:7]]))-.03
        ra=r+.06;a0=ax[0];t=np.linspace(np.pi,0,7);arc_=[(a0+ra*np.cos(v),r+ra*np.sin(v)) for v in t]
        HINGE['truck']=(a0+ra,W-.03);own=lambda:setattr(S,'grp',DOOR if s<0 else -1);own();f([(xb+.14,1.16),(xb+.14,sill),(a0-ra,sill),(a0-ra,1.16)],'plain',paint,b=s<0);S.grp=-1;f([(xb,1.16),(xb,sill),(xb+.14,sill),(xb+.14,1.16)],'plain',paint);[f([(a0+ra,y1),(a0+ra,y0),(fx(y0),y0),(fx(y1),y1)],'plain',paint) for y0,y1 in((sill,.43),(.43,.92),(.92,1.12),(1.12,1.16))]
        for (x0,y0),(x1,y1) in zip(arc_,arc_[1:]):own();f([(x0,1.16),(x0,max(y0,sill)),(x1,max(y1,sill)),(x1,1.16)],'plain',paint,b=s<0);S.grp=-1;Q=[A(x0,y0,W-.02)*F,A(x0,y0,W-.32)*F,A(x1,y1,W-.32)*F,A(x1,y1,W-.02)*F];S.quad(Q[::-1] if s<0 else Q,'plain',(.018,.018,.02))
        f([(xb,2.09),(xb,1.16),(xb+.16,1.16),(xb+.16,2.09)],'plain',paint,b=True);f([(xb+.16,2.02),(xb+.16,1.98),(fx(1.98),1.98),(fx(2.02),2.02)],'plain',paint,b=True);f([(xb+.16,2.09),(xb+.16,2.02),(fx(2.02),2.02),(1.86,2.09)],'plain',paint,b=True);[f([(2.30-.30*(y1-1.16)/.82,y1),(2.30-.30*(y0-1.16)/.82,y0),(fx(y0),y0),(fx(y1),y1)],'plain',paint,b=True) for y0,y1 in((1.16,1.24),(1.24,1.6),(1.6,1.98))];own();f([(xb+.16,1.98),(xb+.16,1.16),(2.02,1.16),(2.0,1.98)],'glass',(.4,.4,.4),-.006,b=s<0);S.grp=-1;f([(2.0,1.98),(2.02,1.16),(2.30,1.16)][:3]+[(2.0,1.98)],'glass',(.4,.4,.4),-.006)
        own();f([(xb+.14,1.99),(xb+.14,1.15),(xb+.18,1.15),(xb+.18,1.99)],'plain',INK,.002);f([(xb+.14,1.18),(xb+.14,1.145),(2.03,1.145),(2.03,1.18)],'plain',INK,.002);S.grp=-1;f([(2.03,1.18),(2.03,1.145),(2.31,1.145),(2.30,1.18)],'plain',INK,.002);f([(xb+.13,1.14),(xb+.13,.46),(xb+.142,.46),(xb+.142,1.14)],'plain',INK,.002)
        own();S.box((xb+.22,1.02,min(s*(W-.02),s*(W+.022))),(xb+.40,1.05,max(s*(W-.02),s*(W+.022))),'plain',DARK);S.grp=-1
        S.box((2.475,.72,min(s*.52,s*.86)),(2.512+.0,.90,max(s*.52,s*.86)),'glow',(.92,.92,.88),'XYyZz');S.box((2.47,.62,min(s*.74,s*.90)),(2.50,.69,max(s*.74,s*.90)),'glow',(.95,.45,.06),'XYyZz')
        S.bar((2.25,1.75,s*(W-.10)),(2.34,1.72,s*(W+.10)),.025,tint=INK,up=(1,0,0));S.box((2.30,1.40,min(s*(W+.02),s*(W+.20))),(2.36,1.78,max(s*(W+.02),s*(W+.20))),'plain',INK);S.quad([(2.299,1.76,s*(W+.11)-.075),(2.299,1.42,s*(W+.11)-.075),(2.299,1.42,s*(W+.11)+.075),(2.299,1.76,s*(W+.11)+.075)],'plain',(.50,.56,.62))
        for i,a in enumerate(ax):wheel(S,a,s*(W-.03),r,.22,(1 if i==0 else 11)+(s<0))
        S.box((-2.42,.86,min(s*W,s*(W-.045))),(.70,1.24,max(s*W,s*(W-.045))),'ribbed',paint);S.box((-2.44,.84,min(s*(W+.004),s*(W-.05))),(-2.36,1.27,max(s*(W+.004),s*(W-.05))),'plain',DARK);S.box((-1.12,.86,min(s*(W+.004),s*(W-.05))),(-1.06,1.27,max(s*(W+.004),s*(W-.05))),'plain',DARK)
        S.box((-2.475,.60,min(s*.64,s*.92)),(-2.44,.74,max(s*.64,s*.92)),'glow',(.62,.025,.02),'xYyZz');S.box((-1.95,.40,min(s*(W-.03),s*(W-.05))),(-1.88,.74,max(s*(W-.03),s*(W-.05))),'plain',INK) if 0 else None
        S.box((-.95,.44,min(s*(W-.06),s*(W-.10))),(.62,.50,max(s*(W-.06),s*(W-.10))),'plain',(.55,.56,.58));S.box((-.95,.60,min(s*(W-.06),s*(W-.10))),(.62,.66,max(s*(W-.06),s*(W-.10))),'plain',(.55,.56,.58))
    S.box((xb,sill,-W+.02),(xb+.01,2.08,W-.02),'plain',paint,'x');S.box((xb+.01,sill,-W+.04),(xb+.02,2.05,W-.04),'fabric',LINE,'X');S.quad([(1.86,2.02,-W+.14),(xb,2.02,-W+.14),(xb,2.02,W-.14),(1.86,2.02,W-.14)][::-1],'fabric',(.50,.48,.45))
    fl=.70;S.box((xb,fl-.04,-W+.03),(2.40,fl,W-.03),'fabric',LINE,'Yy');[(setattr(S,'grp',DOOR if s<0 and q<2 else -1),S.quad([A(q,1.15,s*(W-.05)),A(q,fl,s*(W-.05)),A(v,fl,s*(W-.05)),A(v-.02,1.15,s*(W-.05))][::1 if s<0 else -1],'fabric',LINE)) for s in(1,-1) for q,v in((xb+.14,2.03),(2.03,2.36))];S.grp=-1
    S.box((2.08,fl,-W+.06),(2.42,1.16,W-.06),'plain',(.075,.075,.08),'xY');sf=1.50
    for z in(-.38,.38):
        S.box((sf-.24,fl,z-.24),(sf+.24,fl+.075,z+.24),'fabric',SEAT_,'XYzZ')
        with S.at((sf-.17,fl+.04,z),rot((0,0,1),8)):S.box((-.12,0,-.23),(0,.60,.23),'fabric',SEAT_,'xXYzZ')
    trims(S,fl,W,sf+.22,xb,1.16);S.box((1.62,2.0,-W+.24),(1.80,2.012,-.12),'fabric',(.42,.40,.38));S.box((1.62,2.0,.12),(1.80,2.012,W-.24),'fabric',(.42,.40,.38));S.bar((1.80,2.02,0),(1.83,1.93,0),.014,tint=INK);S.box((1.82,1.86,-.13),(1.84,1.93,.13),'plain',INK);S.quad([(1.8195,1.925,-.12),(1.8195,1.865,-.12),(1.8195,1.865,.12),(1.8195,1.925,.12)],'plain',(.50,.56,.62))
    for s in(1,-1):
        S.grp=DOOR if s<0 else -1;z=W-.05;S.box((1.10,.93,min(s*z,s*(z-.055))),(1.90,.985,max(s*z,s*(z-.055))),'plain',(.075,.075,.08),'xXYyzZ');S.box((1.25,1.05,min(s*z,s*(z-.018))),(1.40,1.08,max(s*z,s*(z-.018))),'plain',CHROME,'xXYyzZ');S.quad([(1.0,.90,s*(z-.004)),(1.0,.74,s*(z-.004)),(1.92,.74,s*(z-.004)),(1.92,.90,s*(z-.004))][::-s],'fabric',(.17,.165,.165));S.grp=-1
    o=A(sf+.375,.48+.965,-.36);v=rot((0,0,1),34)
    for i in range(10):a,b=2*np.pi*i/10,2*np.pi*(i+1)/10;p=lambda g:o+v@A(0,.19*np.cos(g),.19*np.sin(g));S.bar(p(a),p(b),.026,tint=INK)
    S.bar(o+v@A(.2,0,0),o,.045,tint=INK);S.box((-2.42,.76,-W),(xb-.06,.86,W),'wood',(.6,.5,.42));S.box((-2.46,.86,-W),(-2.42,1.24,W),'ribbed',paint);S.box((-2.35,.44,-.42),(xb+.2,.76,-.30),'plain',DARK);S.box((-2.35,.44,.30),(xb+.2,.76,.42),'plain',DARK);S.box((xb-.06,.86,-W),(xb-.02,1.95,W),'plain',(.30,.31,.32));S.tube((ax[1],r,-W+.2),(ax[1],r,W-.2),.07,.07,6,tint=DARK)
    S.box((-2.48,.42,-W*.9),(-2.44,.54,W*.9),'plain',DARK);S.sign('plate',(2.606,.56,0),(0,0,-1),(0,1,0),.46,.115);S.sign('plate',(-2.482,.66,0),(0,0,1),(0,1,0),.46,.115)
    if load:
        q=np.random.default_rng(6)
        for i in range(7):a=-2.05+.66*(i%4)+.05*q.random();b=-.44+.88*(i//4);h=.32+.2*q.random();S.box((a-.28,.86,b-.33),(a+.28,.86+h,b+.33),'plain',(.72,.52,.33),'xXYzZ');S.box((a-.28,.8605+h,b-.03),(a+.28,.861+h,b+.03),'plain',(.86,.74,.52),'Y')
#          half length, half width, half height (for the things' own collisions)
HULL_={k:(v['W'],v['H']/2,v['L']) for k,v in T.items()};HULL_['truck']=(.98,1.07,2.50)
def heli(S):
    """The helicopter of the police, nose along +x; the rotor is a thing of its own."""
    A_,B_=(.90,.91,.93),(.045,.075,.20);Q=np.linspace(0,2*np.pi,13);full=[(2.30,.92,.10,.10),(2.12,.90,.46,.36),(1.70,.98,.72,.62),(1.05,1.12,.86,.82),(.20,1.18,.90,.86),(-.70,1.20,.84,.80),(-1.35,1.32,.58,.58),(-1.95,1.46,.28,.32),(-3.10,1.58,.17,.19),(-4.40,1.72,.11,.13)]
    V=np.array([[(x+(.18*max(np.cos(a),0) if .5<x<2.2 else 0)*-1,y+h*np.cos(a)*(1.08 if np.cos(a)>0 else .92),w*np.sign(np.sin(a))*abs(np.sin(a))**.8) for a in Q] for x,y,w,h in full])
    def look(i,j):
        up=np.cos((Q[j]+Q[j+1])/2);side=abs(np.sin((Q[j]+Q[j+1])/2))
        if i in(0,1,2) and -.30<up<.93:return 'glass',(.4,.4,.4)
        if i in(3,4) and .20<up<.75:return 'glass',(.4,.4,.4)
        return 'plain',B_ if up<.18 and i<7 else A_
    grid(S,V,look,(.2,1.1,0),lambda i,j:look(i,j)[0]!='glass' and i<6)
    fl=.52;S.quad([(-1.0,fl,-.62),(-1.0,fl,.62),(1.75,fl,.52),(1.75,fl,-.52)],'fabric',LINE);S.quad([(-.95,1.95,-.62),(-.95,fl,-.62),(-.95,fl,.62),(-.95,1.95,.62)][::-1],'fabric',LINE)
    for x,z in((.85,-.36),(.85,.36),(-.35,-.36),(-.35,.36)):
        S.box((x-.24,fl,z-.24),(x+.24,fl+.32,z+.24),'fabric',SEAT_,'XxYzZ');S.box((x-.30,fl+.30,z-.23),(x-.18,fl+1.0,z+.23),'fabric',SEAT_,'xXYzZ')
    S.box((1.36,fl,-.44),(1.62,fl+.55,.44),'plain',DARK,'xXYzZ');S.box((1.352,fl+.30,-.36),(1.36,fl+.50,.36),'glow',(.05,.16,.24),'x')
    for z in(-.36,.36):                                                             # the crew
        S.box((.80,fl+.32,z-.19),(1.02,fl+.88,z+.19),'fabric',B_,'xXYzZ');S.box((.80,fl+.90,z-.13),(1.04,fl+1.17,z+.13),'plain',INK,'xXYyzZ');S.box((1.04,fl+.92,z-.10),(1.05,fl+1.0,z+.10),'plain',(.72,.52,.42),'X');S.bar((1.0,fl+.70,z-.20),(1.34,fl+.52,z-.12),.09,tint=B_);S.bar((1.0,fl+.70,z+.20),(1.34,fl+.52,z+.12),.09,tint=B_)
    for s in(1,-1):                                                                 # skids, doors, stripe
        S.bar((-1.25,.05,s*.95),(1.55,.05,s*.95),.07,tint=DARK,caps=True);S.bar((1.55,.05,s*.95),(1.85,.22,s*.95),.06,tint=DARK,caps=True)
        for x in(-.75,.95):S.bar((x,.06,s*.95),(x,.62,s*.45),.06,tint=DARK,up=(1,0,0))
    S.box((-1.05,1.96,-.34),(.55,2.24,.34),'plain',A_,'xXYzZ');S.tube((-.10,2.20,0),(-.10,2.62,0),.07,.07,7,tint=DARK);S.box((-1.06,2.02,-.22),(-1.05,2.18,.22),'plain',INK,'x');S.tube((-.95,2.10,.36),(-1.35,2.16,.46),.08,.09,7,tint=(.3,.3,.32),caps='b')
    P=[(-3.95,1.66),(-4.55,2.62),(-4.85,2.62),(-4.62,1.62)]                          # fin, tail planes, tail rotor
    for z,o in((.035,1),(-.035,-1)):e=[(x,y,z) for x,y in P];S.quad(e if o<0 else e[::-1],'plain',B_)
    for a,b in zip(P,P[1:]+P[:1]):S.quad([(a[0],a[1],-.035),(a[0],a[1],.035),(b[0],b[1],.035),(b[0],b[1],-.035)],'plain',B_)
    S.box((-3.75,1.62,-.80),(-3.35,1.66,.80),'plain',B_);S.tube((-4.45,2.02,.03),(-4.45,2.02,.16),.05,.05,6,tint=DARK,caps='b');S.box((-4.50,1.42,.15),(-4.40,2.62,.17),'plain',DARK)
    S.box((1.02,.24,-.12),(1.26,.40,.12),'plain',INK);S.box((1.26,.27,-.09),(1.27,.38,.09),'glow',(1.,.98,.9),'X')        # searchlight
    for z,t in((-.94,(.94,.04,.05)),(.86,(.05,.15,.95))):S.box((.30,.50,z),(.42,.58,z+.08),'glow',t)
    S.box((-.55,2.24,-.06),(-.43,2.32,.06),'glow',(.94,.04,.05));lining.line_(S,[(.95,fl+1.05,-.36),(.9,fl+1.05,.36)],lambda p,q:('plain',LINE))
def rotor(S):
    S.tube((0,-.08,0),(0,.08,0),.13,.13,8,tint=DARK,caps='ab')
    for i in range(4):
        with S.at((0,0,0),rot((0,1,0),90*i)):S.box((.10,-.018,-.10),(4.3,.018,.10),'plain',(.09,.09,.10),'YyzZX');S.box((4.0,-.0185,-.101),(4.301,.0185,.101),'plain',(.85,.75,.12),'YyzZX')
def lined(S,kind):
    """Closes every hole somebody could look through: from the seats, from outside, with the door open."""
    if kind=='truck':x,y,W,H,fl,lo=1.36,.48+1.36,.98,2.14,.70,.78;back=();belt=1.24
    else:c=T[kind];x,y,W,H,fl,lo=c['x'],seat(c)+1.36,c['W'],c['H'],c['floor'],c['cab'][1];back=((x-.75,y-.02,-.36),(x-.75,y-.02,.36)) if kind!='van' else ();belt=max(v[1] for v in c['belt'])+.06
    eyes=[(x+dx,y+dy,-.36+dz) for dx,dy,dz in((.02,0,0),(.10,.05,.05),(-.03,.04,-.12),(.0,-.05,.12))]+[(x,y,.36),(x+.05,y-.30,0),(x+.05,fl+.45,-.36),(x+.05,fl+.45,.36),*back]
    dark=(.018,.018,.02)
    def colour(p,q):
        top=p[1]>belt and abs(p[2])<W and p[0]>lo-.1;cab=p[0]>lo-.12 and p[1]>fl-.05
        if q['mat']==MAT['fabric']:return 'fabric',q['tint']
        return ('fabric',ROOF) if top else ('plain',LINE if max(q['tint'])>1.9 or max(q['tint'])>.2 else q['tint']) if cab else ('plain',dark)
    return lining.line_(S,eyes,colour,HINGE[kind],DOOR)
