"""Quads and small solids. x right, y up, z towards the south, metres. Corners run top-left, bottom-left, bottom-right, top-right seen from the front."""
import numpy as np,math
from pathlib import Path
Z=np.load(Path(__file__).parent/'work/tex.npz');NAMES=Z['names'].tolist();SIZE=Z['size'];SPOS=dict(zip(Z['sname'].tolist(),Z['spos'].tolist()))
MAT={n:i for i,n in enumerate(NAMES)};MAT.update(sign=16,glass=17,glow=18,rim=20)
A=lambda *v:np.array(v,float)
def cross(p,q):
    """np.cross for single vectors: the same numbers in a tenth of the time. norm likewise."""
    a,b,c=p.tolist();x,y,z=q.tolist();return np.array((b*z-c*y,c*x-a*z,a*y-b*x))
norm=lambda v:math.sqrt(v.dot(v))
def unit(v):
    v=np.asarray(v,float);l=norm(v);return v/l if l else v/np.float64(0)
def rot(axis,deg):
    x,y,z=unit(axis);a=np.radians(deg);c,s=np.cos(a),np.sin(a);K=A((0,-z,y),(z,0,-x),(-y,x,0));return np.eye(3)*c+s*K+(1-c)*np.outer((x,y,z),(x,y,z))
def turned(P):
    """The order of corners for the other side of a face, along the same diagonal, so that a bent one is not pierced by its twin."""
    P=np.asarray(P,float);n=cross(P[2]-P[0],P[3]-P[1]);return [3,2,1,0] if abs((P[1]-P[0])@n)<1e-3*max(norm(n),1e-9) else [0,3,2,1]
class Mesh:
    def __init__(s):s.q=[];s.M=[(np.eye(3),np.zeros(3))];s.probe=0;s.grp=-1;s.full=False;s.back=False;s.miss=[]          # miss: sides left out, for lining.py; back: see behind() in core.py
    # local frames
    def at(s,o=(0,0,0),R=None):s.M.append((s.M[-1][0]@(np.eye(3) if R is None else R),s.M[-1][1]+s.M[-1][0]@A(*o)));return s
    def __enter__(s):return s
    def __exit__(s,*a):s.M.pop()
    def both(s,P,mat='plain',tint=(1,1,1),N=None,**k):
        """A face seen from both sides."""
        s.quad(P,mat,tint,N=N,**k);o=turned(P);return s.quad([P[i] for i in o],mat,tint,N=None if N is None else [N[i] for i in o],**k)
    def quad(s,P,mat='plain',tint=(1,1,1),N=None,uv=None,curve=0,scale=1.):
        R,o=s.M[-1];P=np.asarray(P,float);n=cross(P[2]-P[1],P[0]-P[1]);
        if norm(n)<1e-9:n=cross(P[3]-P[0],P[0]-P[1])
        n=unit(n);m=MAT[mat]
        if uv is None:
            u=P[2]-P[1] if norm(P[2]-P[1])>1e-6 else P[3]-P[0];u=unit(u if norm(u)>1e-9 else cross(P[1]-P[0],n));v=cross(n,u);W=P@R.T+o
            uv=np.stack([W@(R@u),W@(R@v)],1)*scale
            if mat=='wood' and norm(P[2]-P[1])>norm(P[0]-P[1]):uv=uv[:,::-1]*A(1,-1)      # grain along the board
            if m<16:k=float(SIZE[m]);uv-=np.floor(uv.mean(0)/k)*k
        s.q.append(dict(P=P@R.T+o,N=(np.repeat(n[None],4,0) if N is None else np.asarray(N,float))@R.T,T=np.asarray(uv,float),mat=m,tint=tuple(tint),curve=curve,probe=s.probe,grp=s.grp));return s
    def rect(s,c,u,v,w,h,mat='plain',tint=(1,1,1),**k):
        c,u,v=A(*c),unit(u)*w/2,unit(v)*h/2;return s.quad([c-u+v,c-u-v,c+u-v,c+u+v],mat,tint,**k)
    def sign(s,name,c,u,v,w,h=None):
        x,y,a,b=SPOS[name];h=h or w*b/a;e=.5
        uv=A((x+e,y+e),(x+e,y+b-e),(x+a-e,y+b-e),(x+a-e,y+e))/128.;return s.rect(c,u,v,w,h,'sign',uv=uv)
    def box(s,a,b,mat='plain',tint=(1,1,1),faces='xXyYzZ',**k):
        """Corners a < b. Faces by direction: X = +x, x = -x ..."""
        (x0,y0,z0),(x1,y1,z1)=a,b
        F=dict(Z=[(x0,y1,z1),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1)],z=[(x1,y1,z0),(x1,y0,z0),(x0,y0,z0),(x0,y1,z0)],X=[(x1,y1,z1),(x1,y0,z1),(x1,y0,z0),(x1,y1,z0)],x=[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)],
               Y=[(x0,y1,z0),(x0,y1,z1),(x1,y1,z1),(x1,y1,z0)],y=[(x0,y0,z1),(x0,y0,z0),(x1,y0,z0),(x1,y0,z1)])
        if s.full and len(faces)>3:faces='xXyYzZ'                               # a loose thing can lie on any side
        if s.back and 'Z' in faces:faces+='z'
        for f in 'xXyYzZ':
            s.quad(F[f],mat,tint,**k)
            if f not in faces:s.miss.append(s.q.pop())
        return s
    def bar(s,p,q,w,d=None,mat='plain',tint=(1,1,1),up=(0,1,0),caps=False,**k):
        """A square bar from p to q."""
        p,q=A(*p),A(*q);t=unit(q-p);x=cross(t,A(*up))
        if norm(x)<1e-3:x=cross(t,A(0,0,1))
        x=unit(x);z=cross(x,t);L=norm(q-p);R=np.stack([x,t,z],1)
        with s.at(p,R):s.box((-w/2,0,-(d or w)/2),(w/2,L,(d or w)/2),mat,tint,'xXzZ'+('yY' if caps else ''),**k)
        return s
    def tube(s,p,q,r0,r1=None,n=8,mat='plain',tint=(1,1,1),caps='',**k):
        """Round bar or cone from p to q; caps: 'a' at p, 'b' at q."""
        r1=r0 if r1 is None else r1;p,q=A(*p),A(*q);t=unit(q-p);x=cross(t,A(0,0,1))
        if norm(x)<1e-3:x=A(1,0,0)
        x=unit(x);z=cross(x,t);L=norm(q-p);R=np.stack([x,t,z],1);sl=(r0-r1)/L
        with s.at(p,R):
            for i in range(n):
                a,b=2*np.pi*(i-.5)/n,2*np.pi*(i+.5)/n;P=[];f=lambda g,r,y:(r*np.sin(g),y,r*np.cos(g));nn=lambda g:unit((np.sin(g),sl,np.cos(g)))
                ar=(r0+r1)/2;u0,u1=a*ar,b*ar
                s.quad([f(a,r1,L),f(a,r0,0),f(b,r0,0),f(b,r1,L)],mat,tint,N=[nn(a),nn(a),nn(b),nn(b)],uv=[(u0,L),(u0,0),(u1,0),(u1,L)] if mat not in('glow',) else None,curve=np.pi/n,**k)
            if s.full and n>4 and max(r0,r1)>.03:caps='ab'
            for c in 'ab':
                if (r1 if c=='b' else r0)<.006:continue
                l=len(s.q);s.disc((0,L if c=='b' else 0,0),r1 if c=='b' else r0,n,mat,tint,c=='a',half=np.pi/n)
                if c not in caps:s.miss+=s.q[l:];del s.q[l:]
        return s
    def disc(s,c,r,n=8,mat='plain',tint=(1,1,1),down=False,half=None):
        """Regular polygon facing up (or down), as strips."""
        c=A(*c);h=np.pi/n if half is None else half;pt=[c+A(r*np.sin(2*np.pi*i/n+h),0,-r*np.cos(2*np.pi*i/n+h)) for i in range(n)]
        # strips between mirrored corners: i and n-1-i
        for i in range((n-1)//2+(n%2)):
            a,b,cc,d=pt[(n-1-i)%n],pt[(n-2-i)%n],pt[(i+1)%n],pt[i%n]
            if norm(b-cc)<1e-6 and norm(a-d)<1e-6:continue
            s.quad([a,b,cc,d] if not down else [d,cc,b,a],mat,tint,N=np.repeat(A((0,-1 if down else 1,0)).reshape(1,3),4,0))
        return s
    def arrays(s):
        g=lambda k:np.array([q[k] for q in s.q],float);return dict(P=g('P'),N=g('N'),T=g('T'),mat=g('mat').astype(int),tint=g('tint'),curve=g('curve'),probe=g('probe').astype(int),grp=g('grp').astype(int))
