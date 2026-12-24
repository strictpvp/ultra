"""The weapons as they look: every part is a side view in cm with a thickness, the way it is milled, pressed or moulded. Out come two reliefs of each weapon (one per side) with colour, normals and how rough it is: city/work/guns.npz.
z forward, y up, the origin is where the grip meets the hand. K: skin pixels per cm."""
import sys,time
from multiprocessing import Pool
from pathlib import Path
import numpy as np
A=np.array;RES=48;SS=2                          # texels per skin pixel in the finished pictures, drawn twice as fine
# colour, how rough, how much it mirrors
MAT=dict(steel=((.030,.032,.036),.36,.13),park=((.036,.0375,.040),.52,.075),poly=((.0165,.0172,.0185),.58,.045),rubber=((.012,.012,.013),.78,.02),wood=((.150,.052,.0165),.34,.055),nickel=((.30,.305,.315),.22,.50),raw=((.20,.20,.205),.27,.36),sand=((.215,.160,.092),.60,.035),olive=((.043,.050,.026),.62,.03),
    red=((.36,.016,.010),.40,.05),brass=((.55,.36,.10),.26,.45),white=((.75,.75,.72),.6,.03),glass=((.018,.030,.065),.05,.95),black=((.006,.006,.007),.7,.02),orange=((.75,.20,.02),.5,.04))
NM=list(MAT)
def blur(a,s):
    if s<=0:return a
    n,m=a.shape;p=int(s*3)+1;b=np.pad(a,p,mode='edge');y=np.fft.fftfreq(b.shape[0])[:,None];x=np.fft.rfftfreq(b.shape[1])[None];return np.fft.irfft2(np.fft.rfft2(b)*np.exp(-2*(np.pi*s)**2*(x*x+y*y)),b.shape)[p:p+n,p:p+m]
def noise(shape,s,seed,sx=None):
    """Smooth noise, about -1..1, stretched along the weapon by sx."""
    r=np.random.default_rng(seed).normal(size=shape);y=np.fft.fftfreq(shape[0])[:,None];x=np.fft.rfftfreq(shape[1])[None];a=np.fft.irfft2(np.fft.rfft2(r)*np.exp(-2*np.pi**2*((s*y)**2+((sx or s)*x)**2)),shape);return a/a.std()*.5
def soft(P,r):
    """A polygon with round corners: points (z, y) or (z, y, its own radius)."""
    o=[];n=len(P)
    for i in range(n):
        p,q,w=[A(P[(i+k)%n][:2],float) for k in(-1,0,1)];R=P[i][2] if len(P[i])>2 else r;u,v=p-q,w-q;a,b=np.hypot(*u),np.hypot(*v)
        if R<=0 or a<1e-6 or b<1e-6:o.append(q);continue
        c=np.clip(u@v/a/b,-1,1);h=np.arccos(c)/2;t=min(R/max(np.tan(h),1e-3),a*.49,b*.49);s,e=q+u/a*t,q+v/b*t;m=max(2,min(9,int((np.pi-2*h)*4)+2))
        for k in np.linspace(0,1,m):o.append((1-k)**2*s+2*k*(1-k)*q+k*k*e)
    return A(o)
class Gun:
    def __init__(g,K,box):
        g.K=K;g.z0,g.z1,g.y0,g.y1=box;g.d=1/(K*RES*SS);n=[int(np.ceil((b-a)/g.d/SS/8))*SS*8 for a,b in((g.y0,g.y1),(g.z0,g.z1))];g.Z=g.z0+(np.arange(n[1])+.5)*g.d;g.Y=g.y1-(np.arange(n[0])+.5)*g.d;g.F=[g.empty()];g.at(0)
    def empty(g):n=(len(g.Y),len(g.Z));return dict(h=np.zeros((2,*n)),m=np.zeros((2,*n),np.int8),t=np.ones((2,*n)),i=np.zeros(n),g=np.zeros((2,*n)))
    def at(g,k):
        """Which layer the next parts belong to: 0 stands still, 1 slides back at each shot."""
        while len(g.F)<=k:g.F.append(g.empty())
        g.f=g.F[k]
    def win(g,a,b,c,e):
        i=[int(np.clip((v-g.z0)/g.d,0,len(g.Z))) for v in(a-.1,b+.1+g.d)];j=[int(np.clip((g.y1-v)/g.d,0,len(g.Y))) for v in(e+.1,c-.1-g.d)];return np.s_[j[0]:j[1],i[0]:i[1]],g.Z[i[0]:i[1]][None],g.Y[j[0]:j[1]][:,None]
    def dist(g,P,r=.3,m=0):
        """Depth inside a shape (positive) in cm, with the window it is in."""
        q=soft(P,r);w,Z,Y=g.win(q[:,0].min()-m,q[:,0].max()+m,q[:,1].min()-m,q[:,1].max()+m);b=np.full(np.broadcast(Z,Y).shape,1e9);ins=np.zeros(b.shape,bool)
        for a,c in zip(q,np.roll(q,-1,0)):
            e=c-a;l=e@e
            if l<1e-12:continue
            t=np.clip(((Z-a[0])*e[0]+(Y-a[1])*e[1])/l,0,1);b=np.minimum(b,(Z-a[0]-t*e[0])**2+(Y-a[1]-t*e[1])**2)
            if a[1]!=c[1]:ins^=((a[1]>Y)!=(c[1]>Y))&(Z<(Y-a[1])*e[0]/e[1]+a[0])
        return w,Z,Y,np.sqrt(b)*np.where(ins,1,-1)
    def put(g,w,h,m,side,tint=1.,run=None):
        for s in((0,1) if side=='b' else (0,) if side=='l' else (1,)):
            o=g.f['h'][s][w];k=h>o+1e-6;o[k]=h[k];g.f['m'][s][w][k]=NM.index(m);g.f['t'][s][w][k]=tint
            if run is not None:g.f['g'][s][w][k]=run[k]
    def plate(g,P,w,m='park',b=.12,r=.3,oval=None,side='b',base=0,tint=1.):
        """A part with a bevel b round it. oval: (z, y, z, y, half height, power): round about that line, like a stock or a grip."""
        q,Z,Y,d=g.dist(P,r);k=np.clip(d,0,b);h=np.where(d>0,base+w-b+np.sqrt(np.maximum(b*b-(b-k)**2,0)),0)
        if oval:
            a0,b0,a1,b1,H,p=oval;l=np.hypot(a1-a0,b1-b0);v=abs((Z-a0)*(b1-b0)-(Y-b0)*(a1-a0))/l/H;h*=np.maximum(1-np.minimum(v,1)**p,0)**(1/p)
        g.put(q,h,m,side,tint,(((Z-a0)*(b1-b0)-(Y-b0)*(a1-a0))/l) if oval else np.broadcast_to(Y,h.shape))
    def tube(g,a,b,y,r,m='steel',r1=None,e=.08,side='b',tint=1.):
        """A round part along the barrel, r1 its radius in front."""
        r1=r if r1 is None else r1;q,Z,Y=g.win(a,b,y-max(r,r1),y+max(r,r1));R=r+(r1-r)*np.clip((Z-a)/(b-a),0,1);x=np.minimum(Z-a,b-Z);R=np.where(x>0,R-e+np.sqrt(np.maximum(e*e-(e-np.clip(x,0,e))**2,0)),0);g.put(q,np.sqrt(np.maximum(R*R-(Y-y)**2,0))*(x>0),m,side,tint)
    def bore(g,a,b,y,r):q,Z,Y=g.win(a,b,y-r,y+r);i=g.f['i'][q];np.maximum(i,np.sqrt(np.maximum(r*r-(Y-y)**2,0))*((Z>a)&(Z<b)),out=i)
    def slot(g,P,w,r=.1):
        """Air between two walls: a part stands left and right of it only."""
        q,_,_,d=g.dist(P,r);i=g.f['i'][q];i[d>0]=np.maximum(i[d>0],w)
    def cut(g,P,deep,m=None,side='b',r=.12,e=.05,tint=None):
        q,_,_,d=g.dist(P,r);k=np.clip(d/e,0,1)
        for s in((0,1) if side=='b' else (0,) if side=='l' else (1,)):
            h=g.f['h'][s][q];on=(h>0)&(d>0);h[on]=np.maximum(h[on]-deep*k[on],.02)
            if m:g.f['m'][s][q][on]=NM.index(m)
            if tint is not None:g.f['t'][s][q][on]=tint
    def line(g,p,q,w=.1,deep=.06,side='b'):
        p,q=A(p,float),A(q,float);u=(q-p)/np.hypot(*(q-p));n=A([-u[1],u[0]])*w/2;g.cut([tuple(p+n),tuple(q+n),tuple(q-n),tuple(p-n)],deep,side=side,r=0,e=w*.4)
    def hole(g,P,r=.4):
        q,_,_,d=g.dist(P,r)
        for s in(0,1):g.f['h'][s][q][d>0]=0
    def pin(g,z,y,r=.28,up=.05,m='steel',screw=False,side='b'):
        q,Z,Y=g.win(z-r-.08,z+r+.08,y-r-.08,y+r+.08);d=np.hypot(Z-z,Y-y)
        for s in((0,1) if side=='b' else (0,) if side=='l' else (1,)):
            h=g.f['h'][s][q];c=float(np.median(h[d<r])) if (d<r).any() else 0;ring=(d>=r)&(d<r+.07)&(h>0);h[ring]=np.maximum(h[ring]-.05,.02);on=d<r;h[on]=c+up*np.sqrt(np.clip((r-d[on])/(r*.5),0,1));g.f['m'][s][q][on]=NM.index(m);g.f['t'][s][q][on]=1.
            if screw:k=on&(abs((Z-z)*.8+(Y-y)*.6)<r*.17);h[k]-=.09
    def ribs(g,P,n,axis,deep=.06,duty=.5,side='b',r=.1,shift=0.,shape='u'):
        """n grooves per cm across a direction (z, y), inside a shape."""
        q,Z,Y,d=g.dist(P,r);a=(Z*axis[0]+Y*axis[1])*n+shift;f=abs(a-np.floor(a)-.5)*2;k=np.clip(((f-(1-duty))/.25 if shape=='u' else f),0,1)*np.clip(d/.05,0,1)
        for s in((0,1) if side=='b' else (0,) if side=='l' else (1,)):h=g.f['h'][s][q];on=(h>0)&(d>0);h[on]=np.maximum(h[on]-deep*k[on],.02)
    def grain(g,P,size=.17,deep=.035,r=.3,side='b',kind='dots'):
        """Rough places for the hand: cut diamonds or moulded pimples."""
        q,Z,Y,d=g.dist(P,r)
        if kind=='cross':u,v=(Z*.86+Y*.5)/size,(Z*.86-Y*.5)/size;k=np.maximum(abs(u-np.round(u)),abs(v-np.round(v)))*2
        else:u=Z/size;v=Y/size+.5*(np.floor(u)%2);k=np.minimum(np.hypot(u-np.floor(u)-.5,v-np.floor(v)-.5)*2.2,1)
        k=k*np.clip(d/.08,0,1)
        for s in((0,1) if side=='b' else (0,) if side=='l' else (1,)):h=g.f['h'][s][q];on=(h>0)&(d>0);h[on]=np.maximum(h[on]-deep*k[on],.02);t=g.f['t'][s][q];t[on]*=1-.18*k[on]
    def rail(g,a,b,y,w=1.05,m='park',step=1.0):
        """A mounting rail with its teeth on top of something at height y."""
        g.plate([(a,y-.1),(a,y+.42),(b,y+.42),(b,y-.1)],w*.78,m,b=.06,r=.05);z=a+.12
        while z+.54<=b:g.plate([(z,y+.30),(z,y+.88),(z+.54,y+.88),(z+.54,y+.30)],w,m,b=.12,r=.06);z+=step
    def guard(g,z0,z1,y0,y1,w=.45,t=.32,m='steel'):
        """The bow under the trigger and the trigger in it."""
        P=[(z0,y1),(z0+.2,y0,1.),(z1-.5,y0,1.1),(z1,y1)];g.plate([(z0-t,y1),(z0-t+.1,y0-t,1.2),(z1-.3,y0-t,1.3),(z1+t,y1)],w,m,b=.1);g.hole([(p[0],p[1]+(.02 if i in(0,3) else 0),*p[2:]) for i,p in enumerate(P)],.8)
    def trigger(g,z,y,l=2.1,m='steel'):g.plate([(z-.45,y),(z-.35,y-.7*l),(z-.05,y-l),(z+.42,y-l-.02),(z+.12,y-.6*l),(z+.35,y)],.32,m,b=.12,r=.35)
    def done(g,seed):
        """Colours, worn edges, dirt in the corners, normals; made smaller."""
        L=[]
        for f in g.F:
            S_=[]
            for s in(0,1):
                h=f['h'][s];n=h.shape;on=h>0;M=f['m'][s];cm=1/g.d;hs=blur(h,.6)
                a=blur(h,.10*cm);b=blur(h,.45*cm);edge=np.clip((h-a)*9-.10,0,1);hol=np.clip((b-h)*1.5,0,1)*(.4+.6*np.clip((a-h)*14,0,1))
                fine=noise(n,1.2,seed+s);mid=noise(n,.25*cm,seed+2+s);big=noise(n,1.6*cm,seed+4+s);scr=noise(n,.7,seed+6+s,.5*cm)
                C=A([MAT[k][0] for k in NM])[M]*f['t'][s][...,None];R=A([MAT[k][1] for k in NM])[M].copy();T=A([MAT[k][2] for k in NM])[M].copy();is_=lambda *k:np.isin(M,[NM.index(x) for x in k])
                dirt=1+.10*big+.07*mid+.05*fine;C=C*dirt[...,None];R=R+.05*mid+.03*fine
                w=is_('steel','park');e=np.clip(edge*(1.1+.9*mid+.5*fine)-.12,0,1)*w;C=C*(1-e[...,None]*.8)+A((.23,.23,.235))*e[...,None]*.8;R=R-.12*e;T=T+.28*e
                x=np.clip(scr*1.6-1.45,0,1)*w*.5;C=C*(1-x[...,None])+A((.14,.14,.145))*x[...,None]
                p=is_('poly','sand','olive','rubber');e=np.clip(edge*(.8+.6*mid),0,1)*p*.35;C=C*(1+e[...,None]*1.6)
                o=is_('wood');Zc,Yc=np.meshgrid(g.Z,g.Y);warp=noise(n,.8*cm,seed+8,2.2*cm);v=f['g'][s]*1.5+warp*1.1;ring=.5+.5*np.sin(v*2*np.pi*.8+1.3*np.sin(v*1.7));fib=noise(n,.05*cm,seed+10,.05*cm);pore=np.clip(np.sin(v*41+fib*1.2)*.5+noise(n,.09*cm,seed+9,.12*cm)*1.1-.55,0,1);k=(.78+.34*ring)*(1-.38*pore)*(1+.14*big+.05*mid);C=np.where(o[...,None],C*np.stack([k,k**1.15,k**1.3],-1),C);R=np.where(o,R+.14*pore,R);C=np.where(o[...,None],C*(1+edge*.5)[...,None],C)
                ao=1-.72*hol;hb=hs-(o*pore*.010)-(w*.0016+p*.0030)*fine
                gy,gz=np.gradient(hb,g.d);gy=-gy;N=np.stack([-gz,-gy,np.ones(n)],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True)
                S_.append((h,C,R,T,N,ao,on))
            L.append((S_,f['i']))
        down=lambda a,w=None:(lambda q:q.reshape(q.shape[0]//SS,SS,q.shape[1]//SS,SS,*q.shape[2:]).mean((1,3)))(a) if w is None else down(a*(w if a.ndim==2 else w[...,None]))/np.maximum(down(w),1e-6)[(...,)+(() if a.ndim==2 else (None,))]
        out=[]
        for S_,i in L:
            o=[];Q=[]
            for h,C,R,T,N,ao,on in S_:
                w=on.astype(float);half=down(w)>.5;hh=np.where(half,down(h,w),0)*g.K;c,r,t,nn,a=[down(x,w) for x in(C,R,T,N,ao)];nn/=np.maximum(np.linalg.norm(nn,axis=-1,keepdims=True),1e-6)
                for _ in range(3):                                          # what lies beside the edge gets the colours of the edge
                    m=down(w)>.02 if _==0 else m2;m2=m.copy()
                    for sh in((0,1),(0,-1),(1,0),(-1,0)):
                        q=np.roll(m,sh,(0,1))&~m2
                        for x in(c,r,t,nn,a):x[q]=np.roll(x,sh,(0,1))[q]
                        m2|=q
                o.append(hh);Q.append((c,r,t,nn,a))
            out.append((o,down(i)*g.K,Q))
        return dict(K=g.K,z0=g.z0*g.K,y1=g.y1*g.K,layers=out)
# ================================================================ the weapons
def mag(g,z0,z1,y0,y1,bend,w=1.15,m='steel',n=5,rib=True):
    """A curved magazine from (z0..z1, y0) down to y1, its foot bend cm further forward."""
    t=np.linspace(0,1,9);c=lambda z,u:z+bend*u*u;y=lambda u,z:y0+(y1-y0)*u+(z-z0)*.42*u*(bend/8)
    P=[(c(z0,u),y(u,z0),0 if 0<u<1 else .3) for u in t]+[(c(z1,u),y(u,z1),0 if 0<u<1 else .3) for u in t[::-1]];g.plate(P,w,m,b=.28);f=lambda a,u:(c(z0+(z1-z0)*a,u),y(u,z0+(z1-z0)*a))
    if rib:
        for a in(.24,.40,.56,.72):
            for p,q in zip(t[1:-1],t[2:]):g.line(f(a,p),f(a,q),.34,.07)
    g.plate([f(-.06,.955),f(1.06,.955),f(1.06,1.02),f(-.06,1.02)],w+.12,m,b=.12,r=.15);return f
def smg():
    g=Gun(.19,(-35,50,-16.5,21))
    g.tube(36,46.,8.5,.95,'steel');g.tube(41.2,41.9,8.5,1.2);g.tube(42.6,48.4,8.5,1.32,'steel',e=.18);g.bore(46,50,8.5,.5)
    for z in(43.7,45.2,46.7):g.cut([(z,8.0),(z,9.0),(z+.8,9.0),(z+.8,8.0)],.5,'black',r=.35)
    # barrel shroud with the cocking tube on it
    g.tube(17,39.3,11.3,1.15,'park');g.tube(39.2,40.,11.3,.9,'steel');g.cut([(24.5,10.95),(24.5,11.65),(34.5,11.65),(34.5,10.95)],.5,'black','l',r=.33);g.plate([(33.2,10.9),(33.,11.9),(34.6,12.9),(35.6,12.6),(35.,10.9)],2.7,'steel',b=.5,side='l',r=.4)
    g.plate([(19.5,5.0),(19.,8.2),(19.6,10.6),(37.4,10.6),(38.,8.4),(37.4,6.2),(33.5,5.2),(29,4.9),(24,5.2)],2.35,'poly',b=.5,r=.8,oval=(0,8.,40,8.,3.9,2.7))
    for i in range(9):g.cut([(21.6+i*1.72,5.9),(21.6+i*1.72,8.6),(22.4+i*1.72,8.6),(22.4+i*1.72,5.9)],.22,r=.38)
    g.line((20.2,9.5),(37.2,9.5),.16,.12);g.pin(36.7,8.1,.3)
    # receiver: a pressed tube with its flutes, the housing of the trigger under it
    g.plate([(-8.4,6.2),(-8.4,10.6),(-7.4,11.8),(19.6,11.8),(19.6,5.6),(8,5.3)],2.0,'park',b=.6,r=.5,oval=(0,8.4,20,8.4,3.7,3.4))
    g.cut([(-6.8,9.9),(-6.8,10.6),(17.5,10.6),(17.5,9.9)],.14,r=.3);g.cut([(-6.8,6.6),(-6.8,7.3),(5.,7.3),(5.,6.6)],.14,r=.3)
    g.cut([(3.2,7.7),(3.2,9.5),(10.4,9.5),(10.4,7.7)],.42,'raw','r',r=.3);g.cut([(3.2,7.7),(3.2,7.95),(10.4,7.95),(10.4,7.7)],.2,'black','r',r=.05);g.line((7.9,7.9),(7.9,9.4),.12,.1,'r');g.cut([(8.4,8.2),(8.4,9.2),(9.6,9.2),(9.6,8.2)],.12,None,'r')
    g.line((-6.,8.2),(2.4,8.2),.08,.05);g.pin(-7.,7.9,.42,.07);g.pin(17.6,7.4,.4,.07);g.pin(14.8,6.6,.22);g.plate([(-9.6,6.),(-9.6,11.3),(-8.2,11.7),(-8.2,5.8)],2.15,'poly',b=.35)
    g.plate([(-9.2,6.2),(-8.6,3.),(-5.2,2.),(6.6,2.),(9.4,3.4),(9.8,5.9)],1.75,'poly',b=.3,r=.6);g.plate([(9.9,1.6),(9.9,6.),(17.,6.),(17.,1.6)],1.65,'park',b=.25,r=.35);g.line((10.4,2.2),(16.5,2.2),.2,.1);g.plate([(8.6,.9),(8.5,3.2),(9.9,3.4),(9.9,.9)],.7,'steel',b=.2)
    g.pin(-1.6,4.7,.55,.18,'steel');g.plate([(-1.9,4.4),(-1.9,5.0),(1.3,4.7),(1.3,4.3)],1.98,'steel',b=.12,r=.2);[g.pin(z,3.7,.10,.02,c) for z,c in((1.9,'white'),(2.7,'red'),(3.5,'red'))];g.pin(5.8,3.4,.32)
    f=mag(g,10.7,16.3,2.2,-13.5,3.4,1.2,'steel')
    g.guard(1.3,8.6,-1.5,2.1,.55,.34,'poly');g.trigger(4.0,2.4,2.4)
    g.plate([(-6.4,2.6),(-5.7,.5,1.5),(-6.9,-8.2),(-6.3,-9.2),(-2.3,-9.8),(-1.6,-9.),(-.1,-2.2),(.9,-.2,1.),(1.2,2.6)],1.72,'poly',b=.55,r=.7,oval=(-2.6,1.,-4.6,-10,3.6,2.8));g.grain([(-5.2,-.6),(-6.1,-8.),(-2.8,-8.6),(-1.2,-1.9)],.26,.05,.5);[g.line((-1.35-i*.32,-2.7-i*1.7),(-.2-i*.36,-2.9-i*1.7),.24,.12) for i in range(4)]
    # stock
    g.plate([(-9.4,6.4),(-9.4,10.6),(-14,10.2),(-31.6,9.4),(-31.6,-2.6),(-29.6,-2.5),(-19,3.4),(-13,5.9)],1.55,'poly',b=.7,r=1.1,oval=(0,6.,-30,3.4,8.,3.6));g.cut([(-14.,7.2),(-14.,8.9),(-28.8,8.3),(-28.8,1.6),(-20.4,5.4)],.35,r=.8,e=.25);g.plate([(-31.4,9.8),(-33.3,9.6),(-33.6,3.),(-33.1,-3.),(-31.4,-2.9)],1.7,'rubber',b=.4,r=.5);g.ribs([(-33.6,9.2),(-32.2,9.2),(-32.2,-2.6),(-33.6,-2.6)],1.4,(0,1),.12)
    # front sight in its ring
    g.plate([(39.,9.6),(38.6,12.4),(39.2,14.6),(40.6,14.6),(41.2,12.4),(41,9.4)],.85,'steel',b=.15);g.tube(38.8,41.,15.4,1.5,'steel',e=.12);g.bore(38.5,41.3,15.4,1.18);g.plate([(39.8,13.6),(39.8,15.4),(40.1,15.4),(40.1,13.6)],.14,'steel',b=.04,r=.02);g.f['i'][g.win(39.7,40.2,13.6,15.4)[0]]*=(g.win(39.7,40.2,13.6,15.4)[1]<39.75)
    # rail and the red dot sight: one looks through its tube
    g.rail(-5.,17.,11.7);g.plate([(1.,12.3),(1.4,14.8),(10.2,14.8),(10.6,12.3)],1.35,'park',b=.25);g.pin(3.4,13.2,.45,.35,'steel',True,'r');g.pin(8.2,13.2,.45,.35,'steel',True,'r');g.plate([(4.7,12.4),(4.7,13.8),(6.9,13.8),(6.9,12.4)],1.2,'steel',b=.2)
    g.tube(.6,11.,16.95,3.,'park',e=.2);g.tube(.4,1.9,16.95,3.12,'rubber',e=.2);g.tube(9.7,11.2,16.95,3.12,'rubber',e=.2);g.tube(4.6,6.6,16.95,3.1,'park',e=.1);g.ribs([(4.5,20.2),(6.7,20.2),(6.7,13.7),(4.5,13.7)],2.4,(0,1),.10);g.bore(0,12,16.95,2.55);g.pin(3.1,16.4,.75,.5,'poly',True,'r');g.plate([(3.8,19.2),(3.8,20.3),(7.4,20.3),(7.4,19.2)],.9,'park',b=.2)
    return g
def rifle():
    g=Gun(.19,(-35.5,64,-19,15));y=7.6
    g.tube(17,60,y,.88);g.tube(59.,63.2,y,1.18,e=.15);g.cut([(60.8,y+.2),(63.4,y+1.4),(63.4,y+.1)],.9,'black',r=.05);g.bore(60.5,64,y,.55);g.tube(34,58.6,5.6,.28,'steel');g.pin(59.4,y,.16)
    # gas system
    g.tube(17.5,41.5,10.3,1.05,'park');g.tube(40.6,43.2,10.3,1.25,'steel',.95);g.plate([(38.6,6.4),(38.9,8.8),(40.,11.3),(43.,11.3),(43.4,9.6),(42.2,8.8),(42.2,6.4)],1.2,'steel',b=.3);g.pin(41.2,10.3,.2);[g.pin(z,10.9,.17,-.12,'black') for z in(35.4,36.5,37.6)]
    # wooden fore-end, two halves with iron at both ends
    P=[(19.2,4.6),(19.,8.7),(33.6,8.7),(34.4,8.),(34.4,5.6),(32.4,4.6),(29.,4.0),(24.,4.0)];g.plate(P,2.15,'wood',b=.7,r=.8,oval=(0,6.6,40,6.6,2.9,2.6));g.plate([(20.,8.9),(20.,11.4),(33.6,11.4),(33.6,8.9)],1.7,'wood',b=.6,r=.7,oval=(0,10.1,40,10.1,1.75,2.2));g.cut([(21.5,7.0),(21.5,7.7),(31.6,7.7),(31.6,7.0)],.35,r=.35,e=.2)
    g.line((19.3,8.8),(34,8.8),.16,.3);g.plate([(33.9,4.7),(33.9,9.),(35.6,9.),(35.6,4.9)],1.75,'steel',b=.25,r=.3);g.plate([(18.2,4.2),(18.2,9.),(19.6,9.),(19.6,4.2)],2.,'steel',b=.2)
    # receiver of pressed steel, its cover with the ribs, the bolt in the opening
    g.plate([(-8.2,3.2),(-8.2,8.4),(-7.4,9.),(18.6,9.),(18.6,3.),(13.5,2.6),(-3,2.6)],1.75,'park',b=.22,r=.5);g.plate([(-8.8,8.3),(-8.6,10.),(-7.4,11.1),(12.6,11.1),(12.6,8.3)],1.62,'park',b=.5,r=.9,oval=(0,8.6,10,8.6,2.65,2.2))
    for z in(-5.2,-2.2,.8):g.plate([(z,8.9),(z,10.9),(z+.9,10.9),(z+.9,8.9)],1.72,'park',b=.3,r=.4,oval=(0,8.6,10,8.6,2.75,2.2))
    g.line((-8.,8.35),(18,8.35),.14,.14);g.cut([(3.4,8.55),(3.4,10.2),(12.4,10.2),(12.4,8.55)],.55,'raw','r',r=.3)
    g.at(1);g.plate([(9.6,8.7),(9.4,9.7),(10.8,9.8),(11.,8.7)],3.5,'steel',b=.45,side='r',r=.45);g.plate([(3.6,8.7),(3.6,10.),(12.2,10.),(12.2,8.7)],1.36,'raw',b=.3,side='r');g.line((8.,8.8),(8.,9.9),.1,.1,'r');g.at(0)
    g.plate([(12.4,8.5),(12.4,11.2),(13.2,12.2),(18.,12.2),(18.8,10.8),(18.8,8.5)],1.5,'steel',b=.25);g.plate([(12.8,12.),(13.,12.9),(17.8,13.1),(18.,12.1)],.7,'steel',b=.12);g.plate([(12.6,12.2),(12.5,13.5),(13.2,13.5),(13.4,12.2)],1.,'steel',b=.1);g.slot([(12.3,13.),(12.3,13.7),(13.5,13.7),(13.5,13.)],.17);g.pin(15.4,12.5,.4,.1)
    g.cut([(8.4,4.6),(8.4,6.6),(12.6,6.6),(12.6,4.6)],.13,r=.45,e=.15);[g.pin(*p,.33,.09) for p in((15.4,4.),(17.2,7.),(17.2,4.2),(-5.6,7.),(-6.4,4.4))];[g.pin(*p,.24,.05) for p in((3.6,5.2),(.6,5.2),(6.8,4.4))]
    g.plate([(-3.4,6.7),(-3.4,8.1),(-1.2,8.2),(9.2,7.2),(10.2,6.4),(9.,6.1),(-1.,6.7)],2.0,'steel',b=.12,side='r',r=.4);g.pin(-2.2,7.4,.5,.12,side='r')
    f=mag(g,6.2,13.2,3.,-16.8,9.,1.3,'park');g.plate([(4.4,.6),(4.,2.9),(5.8,2.9),(5.9,1.4),(5.2,.4)],.6,'steel',b=.15)
    g.guard(-2.6,4.6,-1.6,2.6,.6,.38);g.trigger(.4,2.8,2.7)
    g.plate([(-6.6,3.),(-6.3,1.),(-8.,-6.6),(-7.7,-8.3),(-3.9,-8.7),(-3.2,-7.8),(-2.4,-2.6),(-2.7,.6),(-2.3,3.)],1.55,'wood',b=.6,r=.9,oval=(-4.4,2,-5.9,-9,2.9,2.4));g.grain([(-6.1,-.6),(-7.3,-6.4),(-4.1,-6.8),(-3.1,-1.4)],.30,.06,.6,kind='cross')
    # stock
    g.plate([(-7.6,3.6),(-7.6,8.),(-10.,7.9),(-32.,5.8),(-33.2,-5.6),(-31.5,-6.),(-14.,1.6),(-10.,3.)],1.75,'wood',b=.8,r=1.,oval=(-7,5.8,-33,0.,6.6,3.));g.plate([(-32.,6.1),(-33.4,6.),(-34.5,-5.9),(-33.1,-6.)],1.8,'steel',b=.3,r=.4);g.pin(-9.6,6.2,.3,.05,'steel',True);g.pin(-31.,2.6,.28,.05,'steel',True);g.plate([(-26.,-2.6),(-26.4,-4.9),(-23.4,-3.8),(-23.4,-1.8)],.35,'steel',b=.1);g.hole([(-25.5,-3.9),(-25.8,-4.5),(-24.,-3.85),(-24.,-3.3)],.2)
    # front sight: a post between two ears
    g.plate([(52.2,6.4),(52.4,8.8),(53.4,11.),(56.,11.),(56.8,8.8),(56.8,6.4)],1.1,'steel',b=.25);g.hole([(54.,9.2),(54.2,10.2),(55.2,10.2),(55.6,9.2)],.3);g.plate([(53.4,10.8),(53.2,14.),(54.2,14.4),(55.2,14.),(56.,10.8)],1.05,'steel',b=.15,r=.5);g.slot([(53.,11.6),(53.,15),(56.2,15),(56.2,11.6)],.78,0);g.tube(54.4,54.7,11.6,.0) if 0 else None;g.f['i'][g.win(54.5,54.7,11.6,13.7)[0]]=.0;q=g.win(54.5,54.7,11.6,13.7)[0];g.f['h'][0][q]=g.f['h'][1][q]=.14
    return g
def shotgun():
    g=Gun(.19,(-34.5,61,-13,14.5));y=9.9;t=6.3
    g.tube(13,59.5,y,1.32,'steel');g.bore(56,61,y,1.02);g.tube(13,55.,t,1.42,'steel');g.tube(54.6,57.6,t,1.6,'steel',1.35,e=.3);g.ribs([(54.8,8.),(57.2,8.),(57.2,4.),(54.8,4.)],2.2,(0,1),.10);g.pin(56.2,t,.35,.05,'raw')
    g.plate([(47.8,5.),(47.8,11.),(50.4,11.),(50.4,5.)],1.62,'steel',b=.2);g.cut([(48.4,8.),(48.4,8.4),(49.8,8.4),(49.8,8.)],.4,'black');g.pin(49.1,8.2,.3,.12,'steel',True)
    # rib along the barrel, bead
    g.plate([(14,11.3),(14,11.75),(58.8,11.75),(58.8,11.3)],.42,'park',b=.06,r=.05);[g.hole([(z,11.22),(z,11.5),(z+3.,11.5),(z+3.,11.22)],.12) for z in range(16,56,4)];g.ribs([(14,12),(58,12),(58,11.6),(14,11.6)],3.,(1,0),.08);g.tube(57.4,58.2,12.05,.32,'brass',e=.2)
    # receiver
    g.plate([(-6.4,3.6),(-6.8,8.4),(-4.4,11.6),(-2.6,12.),(12.4,12.),(13.8,11.4),(13.8,4.4),(12.8,3.6)],2.05,'park',b=.55,r=.8);g.cut([(1.6,8.2),(1.6,10.8),(10.4,10.8),(10.4,8.2)],.5,'raw','r',r=.4);g.line((8.6,8.5),(8.6,10.6),.12,.12,'r');g.cut([(1.8,8.2),(1.8,8.5),(10.2,8.5),(10.2,8.2)],.3,'black','r',r=.05);g.cut([(2.,3.4),(2.,4.6),(12.,4.6),(12.,3.4)],.6,'black',r=.3)
    [g.pin(*p,.32,.05) for p in((-3.6,4.9),(8.6,4.9))];g.pin(-3.6,8.6,.24);g.line((-6.2,7.2),(13.2,7.2),.07,.05);g.plate([(-4.6,11.8),(-4.4,12.5),(-2.4,12.5),(-2.2,11.8)],.6,'steel',b=.15);g.pin(-3.4,12.1,.13,.02,'red')
    g.plate([(-6.,1.9),(-6.,4.4),(9.4,4.4),(9.2,2.8),(5.2,2.4)],1.2,'poly',b=.25,r=.5);g.guard(-2.,5.2,-1.9,2.4,.65,.42,'poly');g.trigger(.8,2.7,2.5);g.pin(5.9,3.3,.42,.12)
    # the fore-end that is pumped
    g.at(1);g.plate([(23.6,4.3),(23.2,6.6),(23.8,8.5),(40.4,8.5),(41.2,6.8),(40.6,4.3),(38,3.5),(26,3.5)],2.45,'poly',b=.7,r=.9,oval=(0,6.3,40,6.3,3.,2.5));g.ribs([(24.8,8.2),(39.4,8.2),(39.4,3.),(24.8,3.)],.95,(1,0),.28,.55,r=.4);g.tube(14.5,24,7.6,.0) if 0 else g.plate([(12.8,6.),(12.8,7.),(24.,7.),(24.,6.)],1.7,'steel',b=.1);g.at(0)
    # shells on the side, in their carrier
    g.plate([(-4.4,5.4),(-4.4,8.),(9.6,8.),(9.6,5.4)],2.3,'poly',b=.15,side='l',r=.3)
    for i in range(5):
        z=-2.6+i*2.7;x=lambda a,b,r,m,e=.12:(lambda q:g.put(q[0],np.where((q[2]>a)&(q[2]<b),2.5+np.sqrt(np.maximum(r*r-(q[1]-z)**2,0))*(abs(q[1]-z)<r),0)*(abs(q[1]-z)<r),m,'l'))(g.win(z-r,z+r,a,b));x(3.6,9.2,1.05,'red');x(3.0,4.6,1.10,'brass');x(2.8,3.15,1.2,'brass')
    # grip and stock
    g.plate([(-6.,4.4),(-6.6,1.),(-8.6,-7.4),(-8.,-8.8),(-4.2,-9.1),(-3.4,-8.2),(-2.2,-2.6),(-2.4,.8),(-1.2,3.)],1.7,'poly',b=.6,r=1.,oval=(-4.2,2,-6.3,-9,3.1,2.6));g.grain([(-6.4,-.8),(-7.8,-7.2),(-4.4,-7.7),(-3.1,-1.7)],.26,.06,.6)
    g.plate([(-6.,4.),(-6.4,9.4),(-10.,9.),(-31.4,7.8),(-32.,-4.4),(-30.,-4.6),(-16.,1.6),(-10.,2.8)],1.75,'poly',b=.8,r=1.1,oval=(-6,6.6,-32,1.8,6.9,3.));g.cut([(-15.,4.),(-14.6,6.4),(-28.,6.),(-28.,-1.6),(-20.,1.8)],.18,r=.9,e=.4);g.plate([(-31.2,8.1),(-33.2,7.9),(-33.8,2.),(-33.4,-4.9),(-31.6,-4.8)],1.85,'rubber',b=.5,r=.6);[g.cut([(-32.8,a),(-32.8,a+.7),(-31.9,a+.7),(-31.9,a)],.4,'black',r=.3) for a in np.arange(-3.6,7.,1.6)]
    return g
def sniper():
    g=Gun(.19,(-37,77.5,-12.5,20));y=8.4;s=16.05
    g.tube(12,33,y,1.55,'steel',1.35);g.tube(33,71,y,1.35,'steel',1.12)
    for u in(-.55,.55):g.cut([(20,y+u-.13),(20,y+u+.13),(66,y+u+.11),(66,y+u-.11)],.22,r=.12,e=.1)
    g.tube(69.6,76.4,y,1.95,'steel',e=.25);g.bore(72,78,y,.62);[g.cut([(z,y-.95),(z-.5,y+.95),(z+.8,y+.95),(z+1.3,y-.95)],.95,'black',r=.25) for z in(71.,73.4)];g.tube(68.6,69.7,y,1.55,'steel')
    # action, bolt
    g.plate([(-9.,6.6),(-9.,9.6),(-8.,10.4),(13.6,10.4),(13.6,6.4)],1.75,'steel',b=.5,r=.5,oval=(0,8.4,10,8.4,2.1,2.6));g.cut([(1.6,8.1),(1.6,10.),(9.6,10.),(9.6,8.1)],.5,'raw','r',r=.35);g.line((-7.6,8.4),(1.,8.4),.10,.08)
    g.at(1);g.tube(-12.6,1.,8.5,.95,'raw',e=.3);g.tube(-14.4,-11.6,8.5,1.25,'steel',1.1,e=.3);g.plate([(1.4,8.),(1.4,9.6),(9.4,9.6),(9.4,8.)],1.32,'raw',b=.3,side='r')
    q,Z,Y=g.win(-6.6,-2.2,2.,9.4);a=np.clip((8.6-Y)/5.4,0,1);c=-4.2-a*1.2;g.put(q,np.where((Y<8.9)&(Y>3.6),1.0+a*3.0+np.sqrt(np.maximum(.5**2-(Z-c)**2,0)),0)*(abs(Z-c)<.5),'raw','r');d=np.hypot(Z+5.5,Y-3.4);g.put(q,np.where(d<1.05,3.6+np.sqrt(np.maximum(1.05**2-d*d,0)),0),'poly','r');g.at(0)
    # stock with a hole for the thumb
    g.plate([(-4.,2.9),(-9.6,4.),(-12.6,8.),(-13.,8.6),(-33.8,8.6),(-34.2,-6.6),(-30.,-7.),(-21.,-3.6),(-17.,-1.6),(-11.4,-.4),(-9.4,-1.),(-10.4,-7.8),(-9.6,-9.2),(-5.4,-9.6),(-4.4,-8.6),(-2.8,-2.),(-2.6,1.6),(8,2.2),(15.5,2.6),(38.,4.6),(39.,6.),(38.4,7.8),(-8.8,7.9)],2.05,'olive',b=.7,r=1.,oval=None)
    g.hole([(-9.4,2.),(-11.4,5.6),(-15.6,5.8),(-19.4,3.8),(-20.,1.6),(-12.,1.2)],1.3);g.cut([(-11.,9.),(-6.,9.),(-3.4,-1.6),(-5.6,-8.8),(-9.6,-8.4),(-8.,-1.)],.22,r=1.6,e=.9);g.grain([(-7.6,-1.4),(-9.4,-7.8),(-5.6,-8.3),(-3.9,-2.)],.28,.05,.6);g.cut([(17.,4.9),(17.,6.6),(36.,6.9),(36.,5.8)],.3,r=.7,e=.35);[g.cut([(18.6+i*3.4,5.2),(18.6+i*3.4,6.3),(20.6+i*3.4,6.4),(20.6+i*3.4,5.3)],.35,'black',r=.5) for i in range(5)]
    g.plate([(-15.,8.3),(-15.4,10.9),(-29.,10.9),(-29.4,8.3)],1.7,'poly',b=.7,r=.9);g.pin(-18.,7.2,.5,.12,'steel',True);g.pin(-26.6,7.2,.5,.12,'steel',True);g.plate([(-33.9,8.9),(-35.7,8.7),(-36.2,1.),(-35.8,-6.9),(-34.,-6.9)],2.1,'rubber',b=.5,r=.7);g.ribs([(-36.2,8.),(-34.6,8.),(-34.6,-6.),(-36.2,-6.)],1.2,(0,1),.16);[g.pin(*p,.36,.05,'steel',True) for p in((14.2,4.8),(-4.6,4.6),(4.2,4.))]
    g.line((-28.,-3.),(-28.,7.4),.12,.10);g.line((-31.2,-4.6),(-31.2,7.6),.12,.10)
    g.plate([(6.2,-3.),(6.4,2.8),(14.6,2.8),(14.6,-2.4),(13.8,-3.2)],1.25,'park',b=.3);g.ribs([(7.2,1.8),(13.6,1.8),(13.6,-2.2),(7.2,-2.2)],.7,(1,0),.10,.4,r=.3);g.plate([(6.,-3.5),(6.,-2.8),(14.9,-2.4),(14.9,-3.2)],1.35,'poly',b=.2);g.guard(-2.4,5.,-1.7,2.4,.6,.36,'park');g.trigger(1.2,2.6,2.4)
    # rail, rings and the telescope
    g.rail(-8.,17.,10.3);R=lambda z:(g.plate([(z,11.),(z,13.),(z+.3,s+2.),(z+2.,s+2.),(z+2.3,13.),(z+2.3,11.)],1.95,'park',b=.3),g.pin(z+1.15,12.,.5,.2,'steel',True,'r'),[g.pin(z+1.15,s+u,.24,.04,'black') for u in(-1.2,1.2)])
    g.tube(-9.,24.,s,1.62,'park');R(-4.2);R(10.8);g.tube(-16.6,-8.4,s,2.05,'park',2.05,e=.3);g.tube(-9.,-6.8,s,2.02,'park',1.62);g.tube(-17.4,-14.6,s,2.3,'rubber',e=.35);g.tube(-12.8,-10.4,s,2.2,'park',e=.2);g.ribs([(-12.7,s+2.4),(-10.5,s+2.4),(-10.5,s-2.4),(-12.7,s-2.4)],1.9,(0,1),.12)
    g.tube(19.6,24.,s,1.62,'park',2.75);g.tube(23.9,34.,s,2.75,'park',e=.25);g.tube(31.6,34.2,s,2.9,'park',e=.2);g.bore(32.8,34.6,s,2.45);g.bore(-18,-16.4,s,1.9);g.plate([(32.3,s-2.45),(32.3,s+2.45),(32.8,s+2.45),(32.8,s-2.45)],2.45,'glass',b=.05,oval=(0,s,40,s,2.46,2)) if 0 else None
    for a,b,r in((32.3,32.8,2.46),(-16.4,-16.0,1.9)):q,Z,Y=g.win(a+.1,b-.1,s-r,s+r);[g.f['m'][k][q].__setitem__(np.broadcast_to(abs(Y-s)<r,g.f['m'][k][q].shape),NM.index('glass')) for k in(0,1)]
    g.plate([(2.2,s+1.),(2.2,s+3.9),(5.8,s+3.9),(5.8,s+1.)],1.45,'park',b=.3,r=.35);g.ribs([(2.4,s+3.7),(5.6,s+3.7),(5.6,s+2.2),(2.4,s+2.2)],2.6,(1,0),.12);g.pin(4.,s,1.45,1.7,'park',side='r');g.pin(4.,s,1.2,.4,'park',side='l')
    # bipod, folded forwards
    g.plate([(34.4,2.6),(34.4,5.),(38.6,5.),(38.6,2.6)],1.2,'park',b=.2);g.tube(36.,56.,3.,.62,'park');g.slot([(38.7,2.2),(38.7,3.8),(58.4,3.8),(58.4,2.2)],.9,0)
    q,Z,Y=g.win(38.7,58.,2.2,3.8)
    for k in(0,1):h=g.f['h'][k][q];h[:]=np.where(h>0,h+1.5,0)
    g.plate([(55.2,2.1),(55.2,3.9),(58.4,3.7),(58.4,2.3)],2.4,'rubber',b=.3);return g
def pistol():
    g=Gun(.205,(-7.2,15.6,-13.2,9.6));y=6.05
    # frame of plastic
    g.plate([(-5.2,3.),(-5.9,4.2),(-3.4,4.75),(12.8,4.75),(13.2,3.9),(12.9,2.9),(6.8,2.9),(6.,2.5),(-1.4,2.6),(-3.6,2.4)],1.36,'poly',b=.3,r=.4);[g.cut([(8.+i*1.5,2.7),(8.+i*1.5,3.35),(8.7+i*1.5,3.35),(8.7+i*1.5,2.7)],1.0,r=.06) for i in range(3)]
    g.plate([(-3.9,3.6),(-3.5,1.9,1.4),(-5.2,-2.6),(-6.2,-9.6),(-5.7,-10.6),(-.9,-10.9),(-.3,-10.),(.7,-4.2),(1.2,-1.4),(1.6,1.6),(1.5,3.6)],1.5,'poly',b=.5,r=.7,oval=(-1.4,3,-3.2,-11,3.5,3.));g.grain([(-3.,.6),(-4.9,-4.),(-5.7,-9.6),(-1.,-9.9),(.3,-2.4),(.9,.6)],.24,.05,.6);[g.line((-.95+i*.0-i*.32,-3.2-i*2.),(.75-i*.36,-3.4-i*2.),.3,.14) for i in range(3)]
    g.plate([(-6.4,-11.2),(-6.3,-10.4),(-.3,-10.8),(.3,-11.7),(-.2,-12.2)],1.62,'poly',b=.3,r=.4);g.guard(1.7,7.8,-1.9,2.75,.62,.42,'poly');g.trigger(3.8,3.,2.6,'poly');g.plate([(.3,3.),(.3,3.8),(2.2,3.9),(2.6,3.2)],1.52,'steel',b=.1);g.pin(5.2,3.7,.24);g.pin(1.6,2.9,.2);g.pin(-2.2,1.9,.2);g.plate([(1.,.9),(1.,1.9),(2.1,1.9),(2.1,.9)],1.6,'poly',b=.15,side='l');g.plate([(4.3,3.7),(4.3,4.5),(5.9,4.5),(5.9,3.7)],1.45,'steel',b=.1)
    g.tube(9.,14.9,y,.72,'raw');g.bore(12.5,16,y,.47);g.tube(9.,14.4,4.9,.35,'steel')
    # the slide
    g.at(1);g.plate([(-5.5,4.7),(-5.7,6.9),(-5.2,7.6),(13.6,7.6),(14.3,7.),(14.4,4.7)],1.3,'steel',b=.34,r=.3);[g.line((-4.7+i*.55,4.9),(-4.3+i*.55,7.2),.27,.12) for i in range(7)];[g.line((10.2+i*.55,4.9),(10.6+i*.55,7.2),.27,.10) for i in range(4)];g.cut([(1.6,5.7),(1.6,7.7),(6.6,7.7),(6.6,5.7)],.24,'raw','r',r=.15);g.cut([(1.6,5.7),(1.6,5.85),(6.6,5.85),(6.6,5.7)],.12,'black','r',r=0);g.plate([(1.8,7.4),(1.8,7.66),(6.4,7.66),(6.4,7.4)],.9,'raw',b=.1)
    g.cut([(-.4,6.2),(-.4,6.6),(1.4,6.6),(1.4,6.2)],.10,'black','r');g.line((7.4,5.2),(13.9,5.2),.12,.07);g.plate([(-5.,7.5),(-5.,8.5),(-3.4,8.4),(-3.2,7.5)],1.1,'steel',b=.1,r=.12);g.slot([(-5.2,7.95),(-5.2,8.7),(-3.,8.7),(-3.,7.95)],.2,0);g.plate([(12.6,7.5),(12.7,8.5),(13.3,8.5),(13.6,7.5)],.2,'white',b=.05,r=.08);g.bore(13.2,16,y,.78);g.at(0);return g
def revolver():
    g=Gun(.205,(-8.6,26.4,-12.8,12.8));y=8.0
    # barrel with its rib and the rod housing under it
    g.tube(8.,25.6,y,1.2,'nickel',e=.2);g.bore(24,27,y,.62);g.plate([(8.,8.6),(8.,10.3),(25.3,10.1),(25.5,8.4)],.62,'nickel',b=.12,r=.2);[g.hole([(z,9.35),(z,9.85),(z+2.6,9.85),(z+2.6,9.35)],.25) for z in(10.2,14.,17.8)];g.ribs([(8.4,10.6),(23.8,10.6),(23.8,10.),(8.4,10.)],3.2,(1,0),.05);g.plate([(8.,5.1),(8.,7.4),(25.,7.4),(25.,6.2),(24.,5.2)],.95,'nickel',b=.4,r=.6);g.tube(9.6,20.4,5.9,.42,'raw') if 0 else g.cut([(9.4,5.5),(9.4,6.3),(20.6,6.3),(20.6,5.5)],.35,'raw',r=.35)
    # frame with the window of the drum
    g.plate([(-3.8,2.6),(-4.2,7.4),(-2.6,10.),(-1.,10.4),(8.4,10.4),(8.6,5.),(8.2,2.9),(5.4,2.2),(-1.4,2.2)],1.12,'nickel',b=.35,r=.7);g.hole([(.2,3.7),(.2,9.3),(7.,9.3),(7.,3.7)],.3)
    g.tube(.4,6.8,6.5,2.72,'nickel',e=.3)
    for a in range(6):
        t=np.radians(a*60+12);u=np.sin(t)*2.72;c=np.cos(t)
        if c>.12:g.cut([(2.8,6.5+u-.62*c-.1),(2.8,6.5+u+.62*c+.1),(7.2,6.5+u+.62*c+.1),(7.2,6.5+u-.62*c-.1)],.55*c,r=.6*c,e=.5);g.cut([(1.1,6.5+u-.22),(1.1,6.5+u+.22),(1.9,6.5+u+.22),(1.9,6.5+u-.22)],.14,'black',r=.12)
    g.line((.4,4.2),(.4,8.8),.12,.3);[g.pin(*p,.26,.03,'nickel',True) for p in((-2.4,3.6),(7.7,4.),(-2.6,7.4))];g.plate([(-3.2,5.4),(-3.2,6.6),(-.8,6.6),(-.6,5.4)],1.42,'steel',b=.2,side='l');g.ribs([(-3.2,6.6),(-1.2,6.6),(-1.2,5.4),(-3.2,5.4)],3.,(1,0),.08,side='l')
    g.line((-3.4,4.8),(-.2,2.8),.07,.05,'r')
    g.guard(-1.2,6.2,-2.,2.4,.62,.36,'nickel');g.trigger(2.4,2.8,2.7,'steel')
    g.plate([(-3.7,7.4),(-5.,8.2),(-7.2,9.9),(-7.6,10.9),(-6.8,11.1),(-5.2,10.2),(-3.4,10.1),(-2.4,8.8)],.42,'steel',b=.12,r=.4);g.ribs([(-7.8,11.4),(-5.6,11.4),(-5.6,10.),(-7.4,10.)],3.,(1,.4),.08)
    g.plate([(-2.8,10.),(-2.8,11.2),(-.8,11.3),(1.4,10.3)],.8,'steel',b=.1,r=.15);g.slot([(-3.,10.7),(-3.,11.6),(-.6,11.6),(-.6,10.7)],.2,0);g.plate([(22.,10.),(22.6,11.8),(23.9,12.),(24.6,10.)],.24,'steel',b=.06,r=.15);g.plate([(22.3,10.9),(22.6,11.8),(23.,11.9),(23.,10.9)],.26,'red',b=.04,r=.05)
    # wooden grip
    g.plate([(-3.9,7.),(-4.4,4.6,1.4),(-3.3,2.,1.5),(-5.,-3.),(-7.6,-9.4),(-7.,-11.),(-2.2,-11.8),(-1.3,-10.6),(-1.,-5.),(.2,-1.2,1.),(-.6,2.2),(-1.6,3.4)],1.65,'wood',b=.7,r=.9,oval=(-1.6,3,-4.6,-12,4.,2.4));g.grain([(-3.2,-.8),(-5.,-4.8),(-5.6,-7.6),(-2.4,-8.),(-1.8,-4.4),(-1.2,-1.4)],.28,.07,.6,kind='cross');g.pin(-3.8,-2.6,.42,.05,'brass',True);g.plate([(-3.4,6.4),(-3.9,4.7,1.2),(-2.7,1.8,1.3),(-1.2,2.4),(-1.,6.)],1.1,'nickel',b=.2,r=.4);return g
def machine():
    g=Gun(.205,(-24.5,21,-19.5,12.6));y=6.1
    g.tube(13.5,19.6,y,1.05,'steel');g.bore(17,21,y,.55);g.tube(13.6,16.,y,1.9,'steel',e=.25);g.ribs([(13.6,8.2),(16,8.2),(16,4),(13.6,4)],2.4,(0,1),.10);[g.line((17.2+i*.6,5.),(17.2+i*.6,7.2),.16,.08) for i in range(3)]
    # the box of the receiver, bent from sheet
    g.plate([(-8.4,2.8),(-8.6,8.9),(-8.,9.5),(13.4,9.5),(13.9,9.),(13.9,2.8)],2.0,'park',b=.42,r=.35);[g.cut([(a,3.7),(a,4.4),(b,4.4),(b,3.7)],-.14,r=.3,e=.2) for a,b in((-6.6,-3.6),(3.6,12.2))];g.cut([(-6.8,7.9),(-6.8,8.5),(12.4,8.5),(12.4,7.9)],.12,r=.28,e=.12)
    g.cut([(1.4,5.),(1.4,7.4),(7.8,7.4),(7.8,5.)],.45,'raw','r',r=.3);g.cut([(1.4,5.),(1.4,5.3),(7.8,5.3),(7.8,5.)],.25,'black','r',r=0);g.line((5.4,5.4),(5.4,7.2),.1,.1,'r');g.pin(12.4,5.8,.34,.07);g.pin(-7.2,4.1,.3,.05);g.pin(-7.2,7.,.3,.05)
    # sights, the knob that is pulled back
    for a,b in((-7.8,-5.8),(10.4,12.4)):g.plate([(a,9.3),(a+.2,11.3),(b-.2,11.3),(b,9.3)],1.15,'park',b=.15);g.slot([(a-.1,10.),(a-.1,11.6),(b+.1,11.6),(b+.1,10.)],.85,0)
    for a,h,w,m in((-7.,10.75,.55,'steel'),(11.2,11.,.14,'white')):
        q=g.win(a,a+.4,10.,h)[0]
        for k in(0,1):g.f['h'][k][q]=w;g.f['m'][k][q]=NM.index(m)
        g.f['i'][q]=.18 if a<0 else 0.
    g.plate([(-4.6,9.4),(-4.6,9.75),(9.4,9.75),(9.4,9.4)],.7,'steel',b=.05,r=.05)
    g.at(1);g.plate([(4.6,9.4),(4.7,11.),(5.2,11.5),(6.8,11.5),(7.3,11.),(7.4,9.4)],.95,'steel',b=.3,r=.4);g.ribs([(4.6,11.6),(7.4,11.6),(7.4,10.2),(4.6,10.2)],2.2,(1,0),.12);g.at(0)
    # the grip in the middle holds the magazine
    g.plate([(-3.9,3.),(-3.6,-8.6),(-3.2,-9.4),(3.2,-9.4),(3.5,-8.4),(3.4,3.)],1.62,'poly',b=.45,r=.6);g.grain([(-3.,1.6),(-2.9,-8.2),(2.7,-8.2),(2.7,.6)],.30,.06,.5);g.plate([(-4.6,2.),(-4.6,-5.6),(-3.6,-6.),(-3.6,2.8)],1.0,'poly',b=.3);g.ribs([(-4.8,1.4),(-3.8,1.4),(-3.8,-5.4),(-4.8,-5.4)],1.8,(0,1),.12);[g.line((-3.4,a),(3.2,a),.14,.12) for a in(2.,-8.7)]
    g.plate([(-2.5,-9.),(-2.4,-17.8),(2.5,-17.8),(2.6,-9.)],1.12,'steel',b=.3,r=.2);[g.line((a,-9.8),(a,-17.),.4,.06) for a in(-.9,.9)];[g.pin(0,-10.8-i*1.5,.2,-.15,'brass') for i in range(4)];g.plate([(-2.9,-17.6),(-2.9,-18.7),(2.9,-18.7),(3.,-17.6)],1.3,'steel',b=.2);g.pin(-1.4,2.3,.3,.15,'steel',side='l')
    g.plate([(-4.4,2.4),(-4.4,3.5),(9.4,3.5),(9.4,2.4)],1.5,'poly',b=.2);g.guard(3.7,9.2,-1.7,2.6,.6,.38,'poly');g.trigger(5.6,2.8,2.4);g.plate([(-3.6,3.6),(-3.6,4.4),(-1.,4.4),(-1.,3.6)],2.2,'steel',b=.15,side='l')
    # wire stock, folded out
    for a in(4.6,7.6):g.tube(-22.6,-8.,a,.42,'steel')
    g.slot([(-22.9,3.9),(-22.9,8.3),(-8.7,8.3),(-8.7,3.9)],.9,0);q=g.win(-22.4,-8.7,4.,8.2)[0]
    for k in(0,1):h=g.f['h'][k][q];h[:]=np.where(h>0,h+1.1,0)
    g.plate([(-22.4,1.2),(-22.2,9.4),(-23.6,9.6),(-23.9,1.)],1.55,'steel',b=.3,r=.5);g.ribs([(-23.9,9.),(-22.9,9.),(-22.9,1.6),(-23.9,1.6)],1.6,(0,1),.12);return g
LIST=[smg,rifle,shotgun,sniper,pistol,revolver,machine]
def one(i):t=time.time();g=LIST[i]().done(100+i*20);print(f'  {LIST[i].__name__} {time.time()-t:.0f}s',flush=True);return g
def small(a,k):a=a[:a.shape[0]//k*k,:a.shape[1]//k*k];return a.reshape(a.shape[0]//k,k,a.shape[1]//k,k,*a.shape[2:]).mean((1,3))
def far(h,r):
    """How far it is to the nearest place of the relief, in texels (where nothing is), and the greatest thickness within r texels (where something is)."""
    n,m=h.shape;on=h>0;d=np.where(on,0,1e6)
    f=np.full((n,m),1e6)                                                      # columns first, then the lowest parabola along each row
    c=np.full(m,1e6)
    for y in range(n):c=np.where(on[y],0,c+1);f[y]=c
    c=np.full(m,1e6)
    for y in range(n-1,-1,-1):c=np.where(on[y],0,c+1);f[y]=np.minimum(f[y],c)
    x=np.arange(m);d=np.stack([np.sqrt((f[:,np.maximum(0,k-160):k+161]**2+(x[np.maximum(0,k-160):k+161]-k)**2).min(1)) for k in range(m)],1);M=h.copy()
    for ax in(0,1):M=np.max([np.roll(M,s,ax) for s in range(-r,r+1)],0)
    return d,M
W=1152                                          # width of the sheet of reliefs
def pack(G):
    """Everything into three sheets: relief (left, right, hollow, the free way), colour + roughness and normal + mirror; those of the right sides stand W further right. The far copies are four times smaller."""
    R=[];at=[]
    for g in G:
        for k,(h,i,Q) in enumerate(g['layers']):
            on=(np.maximum(*h)>0);ys,xs=np.nonzero(on);a,b,c,e=max(ys.min()-4,0)//4*4,min(ys.max()+5,on.shape[0]),max(xs.min()-4,0)//4*4,min(xs.max()+5,on.shape[1]);b,e=a+-(-(b-a)//4)*4,c+-(-(e-c)//4)*4;b,e=min(b,on.shape[0]),min(e,on.shape[1]);w=np.s_[a:b,c:e];R.append((h[0][w],h[1][w],i[w],[[x[w] for x in q] for q in Q]));at.append((g,k,g['z0']+c/RES,g['y1']-a/RES))
    size=[(r[0].shape,j,lv) for j,r in enumerate(R) for lv in(0,1)];size=sorted([((s[0]//(4 if lv else 1),s[1]//(4 if lv else 1)),j,lv) for s,j,lv in size],key=lambda s:-s[0][0]);spot={};shelf=[];H=0
    for (h,w),j,lv in size:
        for s in shelf:
            if s[1]+w+2<=W and h<=s[2]:spot[j,lv]=(s[1],s[0]);s[1]+=w+2;break
        else:shelf.append([H,w+2,h]);spot[j,lv]=(0,H);H+=h+2
    H=-(-H//8)*8;top=max(max(r[0].max(),r[1].max()) for r in R);u8=lambda a:np.clip(np.round(a*255),0,255).astype(np.uint8);g_=lambda c:np.clip(c,0,1)**(1/2.2);X=np.zeros((H,W,4),np.uint8);C=np.zeros((H,2*W,4),np.uint8);N=np.zeros((H,2*W,4),np.uint8);C[...,3]=N[...,3]=255;LIM=2.
    for j,(l,r,i,Q) in enumerate(R):
        for lv in(0,1):
            k=4 if lv else 1;x,y=spot[j,lv];sm=(lambda a:small(a,k)) if lv else (lambda a:a);hl,hr,ii=sm(l),sm(r),sm(i);d,M=far(np.maximum(hl,hr),20//k);w=np.s_[y:y+hl.shape[0],x:x+hl.shape[1]]
            free=np.where(d>0,np.clip(d*k/RES/4.,0,1)*.49,.5+.5*M/LIM);X[w]=np.stack([u8(hl/LIM)|((hl>0)&(hl/LIM<1/255)).astype(np.uint8),u8(hr/LIM)|((hr>0)&(hr/LIM<1/255)).astype(np.uint8),u8(ii/LIM),u8(free)],-1)
            for s in(0,1):
                c,ro,t,n,ao=[sm(q) for q in Q[s]];v=np.s_[y:y+hl.shape[0],x+s*W:x+s*W+hl.shape[1]];C[v]=np.concatenate([u8(g_(c)),u8(np.clip(ro,.02,1))[...,None]],-1);N[v]=np.stack([u8(n[...,0]*.5+.5),u8(n[...,1]*.5+.5),u8(ao),np.maximum(u8(t),1)],-1)
    assert top<LIM;return X,C,N,[(G.index(g),k,z,y,R[j][0].shape,spot[j,0],spot[j,1]) for j,(g,k,z,y) in enumerate(at)]
if __name__=='__main__':
    import json
    with Pool(4) as p:G=p.map(one,range(len(LIST)),1)
    X,C,N,at=pack(G);np.savez_compressed(Path(__file__).parent/'city/work/guns.npz',relief=X,colour=C,normal=N,at=json.dumps([[a[0],a[1],float(a[2]),float(a[3]),[int(v) for v in a[4]],[int(v) for v in a[5]],[int(v) for v in a[6]]] for a in at]),res=RES,width=W);print('sheet',X.shape,'layers',len(at))
