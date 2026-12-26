"""The land, an island: districts on level ground with a road round each, roads with gentle grades, mountains in the north, the sea on all sides.
H is the height of the road surface level everywhere (8 m grid, bilinear, the same numbers in the shader and in the data pack); DROP is how far the grass lies below it under roads."""
import numpy as np
G=8.;X0,Z0,X1,Z1=-1280,-960,1280,960;NX,NZ=int((X1-X0)/G)+1,int((Z1-Z0)/G)+1;SEA=-9.
#           first tile x, z (metres), level, rows of columns from north to south (each pair = one band of 128 m)
DIST=[(-320,-192,0.,['LACBACBCAR','LBCABACABR','LCBACABCBR','LABCBACBAR','LBACABCACR','LCABCBABCR']),(384,384,-4.,['LBCABR','LACBAR']),(-896,-512,17.,['LCABCR','LABACR'])]
SRC=dict(L=-160,A=-96,B=-32,C=32,R=96);CODE={k:i for i,k in enumerate('LABCR')}
TILES={}                                                                             # (tile x, tile z) -> (source column, strip 0 north 1 south, level, shade)
r=np.random.default_rng(3)
for x,z,lv,rows in DIST:
    for j,row in enumerate(rows):
        for i,k in enumerate(row):TILES[(x-X0)//64+i,(z-Z0)//64+j]=(k,j%2,lv,int(r.integers(1,8)))
RECT=[(x+16,z,x+64*len(rows[0])-16,z+64*len(rows),lv) for x,z,lv,rows in DIST]
# ---- roads as chains of points
class Path:
    def __init__(s,pts,closed=False,step=4.):
        p=np.array(pts,float)
        if closed:p=np.vstack([p,p[:1]])
        l=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(p,axis=0).T))]);s.L=l[-1];s.n=int(round(s.L/step));s.closed=closed;t=np.linspace(0,s.L,s.n+1);s.p=np.stack([np.interp(t,l,p[:,k]) for k in(0,1)],1);s.t=t
    def at(s,q):
        if s.closed:q=q%s.L
        p=np.array([np.interp(q,s.t,s.p[:,k]) for k in(0,1)]);e=s.L/s.n
        a,b=[np.array([np.interp((q+o)%s.L if s.closed else np.clip(q+o,0,s.L),s.t,s.p[:,k]) for k in(0,1)]) for o in(-e,e)];d=b-a;return p,d/np.hypot(*d)
def curve(P,n=24):
    """Smooth line through points (centripetal spline)."""
    P=[np.array(p,float) for p in P];P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]];o=[]
    for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
        t=[0];[t.append(t[-1]+max(np.hypot(*(v-u))**.5,1e-6)) for u,v in((a,b),(b,c),(c,d))]
        for i in range(n):
            q=t[1]+(t[2]-t[1])*i/n;A1=(t[1]-q)/(t[1]-t[0])*a+(q-t[0])/(t[1]-t[0])*b;A2=(t[2]-q)/(t[2]-t[1])*b+(q-t[1])/(t[2]-t[1])*c;A3=(t[3]-q)/(t[3]-t[2])*c+(q-t[2])/(t[3]-t[2])*d
            B1=(t[2]-q)/(t[2]-t[0])*A1+(q-t[0])/(t[2]-t[0])*A2;B2=(t[3]-q)/(t[3]-t[1])*A2+(q-t[1])/(t[3]-t[1])*A3;o.append((t[2]-q)/(t[2]-t[1])*B1+(q-t[1])/(t[2]-t[1])*B2)
    return o+[P[-2]]
RX,RZ,RC=1000.,640.,220.;HALF=13.6
def ringpts():
    o=[];x,z=RX-RC,RZ-RC
    for cx,cz,a in((x,-z,0),(-x,-z,90),(-x,z,180),(x,z,270)):o+=[(cx+RC*np.cos(np.radians(a+t)),cz-RC*np.sin(np.radians(a+t))) for t in np.linspace(0,90,46)]
    return o
RING=Path(ringpts(),True)                                                            # first the north-east bend, then west, south, east: anticlockwise on the map
LINK=[('east',[(304,0),(420,0),(570,58),(720,58),(870,0),(986.4,0)]),('west',[(-304,0),(-420,0),(-580,-70),(-750,-60),(-880,0),(-986.4,0)]),('harbour east',[(752,448),(820,448),(890,420),(935,380),(986.4,380)]),('harbour west',[(400,448),(330,448),(240,415),(192,330),(192,250),(192,192)]),
      ('hill east',[(-528,-448),(-450,-448),(-310,-420),(-192,-320),(-192,-250),(-192,-192)]),('hill west',[(-880,-448),(-920,-446),(-950,-400),(-986.4,-380)])]
ROAD=[(n,Path(curve(p))) for n,p in LINK]
# a road round every district: all its streets end there. OFFSET = from the edge of the district to its middle; MOUTH = where the streets come in: (x, z, half width, which way out)
OFFSET=10.;MOUTH=[];AROUND=[]
for i,(a,(x_,z_,_,rows)) in enumerate(zip(RECT,DIST)):
    AROUND.append(Path([(cx+OFFSET*np.cos(np.radians(g+t)),cz-OFFSET*np.sin(np.radians(g+t))) for cx,cz,g in((a[2],a[1],0),(a[0],a[1],90),(a[0],a[3],180),(a[2],a[3],270)) for t in np.linspace(0,90,10)],True,2.))
    for k in range(1,len(rows[0])):MOUTH+=[(x_+64*k,a[1],6.,(0,-1)),(x_+64*k,a[3],6.,(0,1))]
    for j in range(len(rows)//2):
        for o,w in((0,5.5),(-41.5,3.5),(41.5,3.5)):MOUTH+=[(a[0],z_+128*j+64+o,w,(-1,0)),(a[2],z_+128*j+64+o,w,(1,0))]
JOIN=[(986.4,0),(-986.4,0),(986.4,380),(-986.4,-380)]                                  # where links meet the ring
PADS=[(110,654,250,724,'rest')]                                                       # level places outside the ring
def noise(x,z,f,seed,oct=4):
    v=0;a=1.;t=0
    for o in range(oct):
        g=np.random.default_rng(seed+o).random((64,64));u,w=x*f,z*f;i,j=np.floor(u).astype(int),np.floor(w).astype(int);p,q=u-i,w-j;p=p*p*(3-2*p);q=q*q*(3-2*q);h=lambda a_,b_:g[a_&63,b_&63]
        v=v+a*((h(i,j)*(1-p)+h(i+1,j)*p)*(1-q)+(h(i,j+1)*(1-p)+h(i+1,j+1)*p)*q);t+=a;a*=.5;f*=2.03
    return v/t*2-1
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def coast(x):return 742+34*np.sin(x/260.+1.)+16*np.sin(x/97.)
def nature(x,z):
    h=9+19*noise(x,z,1/290.,1)+3.5*noise(x,z,1/85.,7,2)
    dx=np.abs(x)-(1196+20*np.sin(z/140.+np.sign(x))+8*np.sin(z/47.));dn=-z-(902+13*np.sin(x/170.)+6*np.sin(x/61.));ds=z-coast(x);r=170.;dz=np.maximum(dn,ds)      # how far beyond the shore; the corners are round
    out=np.hypot(np.maximum(dx+r,0),np.maximum(dz+r,0))+np.minimum(np.maximum(dx,dz)+r,0)-r
    ridge=1-np.abs(noise(x,z,1/330.,20,5));h=h+ss(-560,-900,z)*(28+120*ridge**2.2)+ss(980,1250,np.abs(x))*(18+70*ridge**2)*ss(620,300,z)+ss(-250,-700,z)*14
    k=ss(300,560,z)*ss(1240,1000,np.abs(x));d=out*(2.2-1.2*k);h=h*ss(40,-190,d)-4.5*ss(-190,-20,d);return np.where(d>-20,np.minimum(h,-4.5-d*.0)-ss(-20,75,d)*5.2-ss(60,230,d)*13,h)
gx,gz=np.meshgrid(X0+G*np.arange(NX),Z0+G*np.arange(NZ))                               # [z][x]
def rectd(x,z,a):return np.hypot(np.maximum(np.maximum(a[0]-x,x-a[2]),0),np.maximum(np.maximum(a[1]-z,z-a[3]),0))
N=nature(gx,gz)
LAKE=[(-640,285,110,74,12),(652,-286,104,70,-20),(424,-404,56,46,0),(-430,396,66,50,30)]                       # x, z, half axes, turn: basins below the level of the sea, so they fill by themselves
for i,(x,z,a,b,t) in enumerate(LAKE):
    c,s=np.cos(np.radians(t)),np.sin(np.radians(t));u,v=(gx-x)*c+(gz-z)*s,(gz-z)*c-(gx-x)*s;e=np.hypot(u/a,v/b)*(1+.13*np.sin(3*np.arctan2(v,u)+i)+.07*np.sin(5*np.arctan2(v,u)+2*i));w=ss(.62,1.12,e);w2=ss(1.12,2.5,e);N=(-14.5+7.2*w)*(1-w2)+N*w2
for a in RECT:N=a[4]+(N-a[4])*ss(14,130,rectd(gx,gz,a))
def bil(F,x,z):
    u=np.clip((np.asarray(x,float)-X0)/G,0,NX-1.001);v=np.clip((np.asarray(z,float)-Z0)/G,0,NZ-1.001);i,j=u.astype(int),v.astype(int);p,q=u-i,v-j;return (F[j,i]*(1-p)+F[j,i+1]*p)*(1-q)+(F[j+1,i]*(1-p)+F[j+1,i+1]*p)*q
def profile(P,pin,grade):
    """Heights along a road: the land smoothed, pinned places exact, never steeper than the grade."""
    h=bil(N,P.p[:,0],P.p[:,1]);e=P.L/P.n;m=len(h)-1 if P.closed else len(h);h=h[:m];t=P.t[:m];k=np.zeros(m,bool);v_=np.zeros(m);g=grade*.86
    dist=lambda q:np.minimum(np.abs(t-q),P.L-np.abs(t-q)) if P.closed else np.abs(t-q)
    def smooth(h,n):
        for _ in range(n):
            l=np.roll(h,1);r_=np.roll(h,-1)
            if not P.closed:l[0]=h[0];r_[-1]=h[-1]
            h=(l+2*h+r_)/4;h[k]=v_[k]
        return h
    h=smooth(h,260)
    for q,v in pin:k|=dist(q)<14;v_[dist(q)<14]=v
    for q,v in pin:d=np.maximum(dist(q)-14,0);h=np.clip(h,v-g*d,v+g*d)
    for _ in range(3*m if P.closed else m):                                             # spread what is too steep
        l=np.minimum(np.roll(h,1),np.roll(h,-1)) if P.closed else np.minimum(np.r_[h[0],h[:-1]],np.r_[h[1:],h[-1]]);n=np.minimum(h,l+g*e);n[k]=v_[k]
        if np.abs(n-h).max()<1e-4:break
        h=n
    h=smooth(h,60);return np.r_[h,h[0]] if P.closed else h
def near(P,x,z,far=120.):
    """Distance to a road and the place along it, on the grid of the land; beyond far nobody needs it (1e9)."""
    b=np.full(x.shape,1e9);s=np.zeros(x.shape);k=int(far/G)+2
    for i,(u,v) in enumerate(P.p):
        a,c=int((u-X0)/G),int((v-Z0)/G);w=np.s_[max(c-k,0):max(c+k,0),max(a-k,0):max(a+k,0)];d=np.hypot(x[w]-u,z[w]-v);m=d<b[w];b[w][m]=d[m];s[w][m]=i
    return b,s.astype(int)
H=N.copy();DROP=np.zeros_like(H);S_RING=lambda x,z:float(RING.t[np.argmin(np.hypot(RING.p[:,0]-x,RING.p[:,1]-z))]);hr=profile(RING,[],.055)
for a in PADS:q=S_RING((a[0]+a[2])/2,RZ);v=float(np.interp(q,RING.t,hr));hr=profile(RING,[(q+o,v) for o in range(-90,91,30)],.055)
# the river from the southern end of the big lake to the sea, and the bridge of the motorway over it: x, z, x, z, height of the road. The road is level there
RIVER=Path(curve([(-642,300),(-640,365),(-655,440),(-628,530),(-607,605),(-607,675),(-592,740),(-600,815)]));BRIDGE=(-643.,RZ-14.8,-571.,RZ+14.8,-2.5)
for q,w in[(RING.t,1-ss(44,96,np.abs(RING.p[:,0]+607)))]:w=np.where(RING.p[:,1]>RZ-1,w,0);hr=hr*(1-w)+BRIDGE[4]*w
def lay(P,h,half,wide):
    """Shapes the land along a road."""
    b,s=near(P,gx,gz);t=h[s];w=ss(half+12.5,half+12.5+wide,b);H[:]=t*(1-w)+H*w;DROP[:]=np.maximum(DROP,.45*ss(half+10.5,half+2.5,b))
lay(RING,hr,HALF,60)
for a in PADS:v=float(bil(H,(a[0]+a[2])/2,RZ+10));w=ss(4,46,rectd(gx,gz,a));H[:]=v*(1-w)+H*w;DROP[:]=np.maximum(DROP,.45*(rectd(gx,gz,a)<1))
LEVEL=[]
for n,P in ROAD:
    f=lambda p:next((a[4] for a in RECT if rectd(*p,a)<18),None)
    e=[f(P.p[0]),f(P.p[-1])];flat_=[v is not None for v in e];e=[float(bil(H,*(RING.p[np.argmin(np.hypot(*(RING.p-q).T))]))) if v is None else v for v,q in zip(e,(P.p[0],P.p[-1]))]
    h=profile(P,[(abs(q-o),v) for q,v,k in zip((0,P.L),e,flat_) for o in((0,14,28) if k else (0,))],.075);b,s=near(P,gx,gz);t=h[s];rb=near(RING,gx,gz)[0];w=1-(1-ss(5.5+11,5.5+11+42,b))*ss(HALF+8,HALF+34,rb);H[:]=t*(1-w)+H*w;DROP[:]=np.maximum(DROP,.45*ss(5.5+10,5.5+2.5,b));LEVEL.append(h)
for a in RECT:q=rectd(gx,gz,a);w=ss(26,60,q);H[:]=np.where(q<26,a[4],H);DROP[:]=np.where(q<=0,.3,np.maximum(DROP,.45*ss(OFFSET+15,OFFSET+8,q)))
# filling stations beside the roads round the districts: x, z, turn (the front looks to the road), level; and the paved place of each
STATION=[(x,a[3]+OFFSET+18. if s>0 else a[1]-OFFSET-18.,0 if s>0 else 180,a[4]) for i,x,s in((0,-72,1),(0,88,-1),(1,592,1),(2,-700,1)) for a in[RECT[i]]]
STATIONS=[(x-17.,z-11.,x+17.,z+23.) if t==0 else (x-17.,z-23.,x+17.,z+11.) for x,z,t,_ in STATION]
for a,(*_,v) in zip(STATIONS,STATION):q=rectd(gx,gz,a);w=ss(9,46,q);H[:]=v*(1-w)+H*w;DROP[:]=np.maximum(DROP,.45*ss(16,8.5,q))
H=np.clip(H,-30,220);ROADS=H.copy()                                                     # before the river: the bridge goes on at the height of the road
def flow(x,z):
    """How far from the middle of the river."""
    p=RIVER.p;d=np.full(np.shape(x),1e9)
    for a,b in zip(p,p[1:]):e=b-a;t=np.clip(((x-a[0])*e[0]+(z-a[1])*e[1])/(e@e),0,1);d=np.minimum(d,np.hypot(x-a[0]-t*e[0],z-a[1]-t*e[1]))
    return d
q=flow(gx,gz);w=np.minimum(H,np.interp(q,[0,9,17,60,61],[-11.8,-11.5,SEA,SEA+43*.55,300]));DROP[w<H-.02]=0;H=w
road=lambda x,z:bil(ROADS,x,z);height=lambda x,z:bil(H,x,z);land=lambda x,z:bil(H-DROP,x,z)
if __name__=='__main__':
    import cairo;print('ring %.0f m, links %s'%(RING.L,[round(P.L) for _,P in ROAD]),'heights %.1f .. %.1f'%(H.min(),H.max()));h=height(*RING.p.T);print('ring heights %.1f .. %.1f, steepest %.3f'%(h.min(),h.max(),np.abs(np.diff(h)/(RING.L/RING.n)).max()))
    for (n,P) in ROAD:h=height(*P.p.T);print(n,'%.1f -> %.1f steepest %.3f'%(h[0],h[-1],np.abs(np.diff(h)/(P.L/P.n)).max()))
    for a in RECT:q=rectd(gx,gz,a);k=(q>=26)&(q<60);print('step beside a district %.2f'%max(np.abs(np.diff(np.where(q<70,H,np.nan),axis=i)[np.isfinite(np.diff(np.where(q<70,H,np.nan),axis=i))]).max() for i in(0,1)))
    off=[abs(height(*(p+np.array((-d[1],d[0]))*u))-height(*p)) for q in np.arange(0,RING.L,9) for p,d in[RING.at(q)] for u in(-13,13)];print('worst tilt across the ring %.2f m'%max(off))
    g=np.gradient(H,G);l=np.clip(.62+(-g[1]*.8+g[0]*.5)*.9,.15,1.2);c=np.zeros((NZ,NX,3));k=H-SEA;c[:]=(96,124,72);c[k>75]=(120,116,104);c[k<3.2]=(214,196,150);c=c*l[...,None];c[k<0]=np.array((52,112,140))*np.clip(1+k[k<0][:,None]/30,.4,1)
    c=np.clip(np.repeat(np.repeat(c,4,0),4,1),0,255).astype(np.uint8);s=cairo.ImageSurface(cairo.FORMAT_RGB24,NX*4,NZ*4);b=np.ndarray((NZ*4,s.get_stride()//4,4),np.uint8,s.get_data());b[:,:NX*4,:3]=c[...,::-1];s.mark_dirty();x=cairo.Context(s);x.scale(4/G,4/G);x.translate(-X0,-Z0)
    for P,w in[(RING,27)]+[(P,12) for _,P in ROAD]+[(P,12) for P in AROUND]:x.set_source_rgb(.2,.2,.22);x.set_line_width(w);[x.line_to(*p) for p in P.p];x.stroke()
    for a in RECT:x.set_source_rgb(.62,.62,.66);x.rectangle(a[0],a[1],a[2]-a[0],a[3]-a[1]);x.fill()
    s.write_to_png('work/land.png')
