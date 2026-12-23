"""A Minecraft body with curved joints. Units: skin pixels (32 = whole body). x left, y up, z forward.
Every joint is a swing-twist vector (tx, tz, tw): the bone bends towards (tx, tz) by its length and spins by tw, so poses blend linearly.
Limbs run along +y of a frame turned upside down. The same formulas are in shaders/body.glsl."""
import math
import numpy as np
A=np.array;D=np.pi/180;PX=.9375/16
FIELDS='px py pz prx prz pry cx cz cy hx hz hy lsy lsz lax laz lay le rsy rsz rax raz ray re llx llz lly lk la rlx rlz rly rk ra gx gy gz grx grz gry'.split()
K={n:i for i,n in enumerate(FIELDS)}
#        line, arc, line, arc, line     half width, half depth
TORSO=(2.,8.,2.,0.,0.,4.,2.);ARM=(4.,4.4,3.6,0.,0.,2.,2.)
LEGU=(1.,3.4,.4,0.,0.,2.,2.);LEGL=(0.,4.4,1.1,2.,.7,2.,2.)          # 4.8 (1 of it inside the torso) + 8.2 = 13 down from y=13
FLIP=np.diag([1.,-1.,-1.])
def about(ax,a):
    x,y,z=ax;c,s=np.cos(a),np.sin(a);M=A([[0,-z,y],[z,0,-x],[-y,x,0]]);return np.eye(3)*c+s*M+(1-c)*np.outer(ax,ax)
def swing(tx,tz):
    t=np.hypot(tx,tz)
    return np.eye(3) if t<1e-6 else about(A([tz/t,0,-tx/t]),t)
def turn(tx,tz,tw):return swing(tx,tz)@about(A([0,1.,0]),tw)
def arc(l,a,tx,tz):
    """End of a straight piece l and an arc a that bends towards (tx,tz)."""
    t=np.hypot(tx,tz)
    if t<1e-5:return A([0,l+a,0.])
    r=a/t;e=A([tx/t,0,tz/t]);return e*r*(1-np.cos(t))+A([0,l+r*np.sin(t),0])
def leg(Qp,hip,s,v):
    """Thigh and shin frames, sole centre and sole rotation."""
    x=[v[K[s+n]] for n in('lx','lz','ly','k','a')]
    F=Qp@FLIP;o=hip+Qp@A([0,1.,0]);R=turn(*x[:3]);e=arc(LEGU[0],LEGU[1],x[0],x[1])+R@A([0,LEGU[2],0])
    G=F@R;k=o+F@e
    p=arc(LEGL[0],LEGL[1],0,x[3]);B=swing(0,x[3]);p=p+B@(A([0,LEGL[2],0])+arc(0,LEGL[3],0,x[4])+swing(0,x[4])@A([0,LEGL[4],0]))
    return F,o,G,k,k+G@p,G@swing(0,x[3]+x[4])
def solve(v):
    """Frames of the eight pieces: name -> (origin, rotation, t1 vector, t2, twist, shape)."""
    v=np.asarray(v,float);g=lambda *n:[v[K[i]] for i in n];P={}
    Qp=turn(*g('prx','prz','pry'));p=A(g('px','py','pz'))+A([0,12.,0])
    c=g('cx','cz','cy');P['torso']=(p,Qp,(c[0],c[1]),0,c[2],TORSO)
    Qc=Qp@turn(*c);n=p+Qp@(arc(TORSO[0],TORSO[1],c[0],c[1])+swing(c[0],c[1])@A([0,TORSO[2],0]))
    Qh=Qc@turn(*g('hx','hz','hy'));P['head']=(n,Qh,(0,0),0,0,(8.,0,0,0,0,4.,4.))
    for s,sg in(('l',1),('r',-1)):
        R=Qc@FLIP@turn(*g(s+'ax',s+'az',s+'ay'));sh=n+Qc@A([sg*6.,-2+v[K[s+'sy']],v[K[s+'sz']]])
        P[s+'arm']=(sh-R@A([0,2.,0]),R,(0,-v[K[s+'e']]),0,0,ARM)
        F,o,G,k,_,_=leg(Qp,p+Qp@A([sg*2.,0,0]),s,v)
        P[s+'thigh']=(o,F,(v[K[s+'lx']],v[K[s+'lz']]),0,v[K[s+'ly']],LEGU);P[s+'shin']=(k,G,(0,v[K[s+'k']]),v[K[s+'a']],0,LEGL)
    return P
def hand(v,s,at=10.3):
    """Centre of the fist, from the neck, in the frame of the chest."""
    g=lambda *n:[v[K[i]] for i in n];sg=1 if s=='l' else -1;R=FLIP@turn(*g(s+'ax',s+'az',s+'ay'));o=A([sg*6.,-2+v[K[s+'sy']],v[K[s+'sz']]])-R@A([0,2.,0]);p,_=centre((o,R,(0,-v[K[s+'e']]),0,0,ARM),at);return p
E3,E4=np.eye(3),np.eye(4)
def reach(v,s,target,twist=0.,at=10.3,start=None,only=False):
    """Bend one arm until its fist is on target (chest frame, from the neck). twist turns the elbow outwards (degrees). start: the angles of the frame before, only: nowhere else than close to them."""
    v=np.array(v,float);sg=1 if s=='l' else -1;ix=[K[s+n] for n in('ax','az','e')];ay=v[K[s+'ay']]=-sg*twist*D;T=A(target,float)-A([sg*6.,-2+v[K[s+'sy']],v[K[s+'sz']]]);far=float(np.linalg.norm(T));T=T*(1. if far<7.2 else (7.2+.9*np.tanh((far-7.2)/.9*1.))/far);T=(float(T[0]),-float(T[1]),-float(T[2]));cw,sw=math.cos(ay),math.sin(ay);l=at-ARM[0]-ARM[1]
    def err(x):                                                                  # hand() written out: fist (0,y,z) of the bent arm, spun by ay, swung by (ax,az)
        t=max(abs(x[2]),1e-5);r=ARM[1]/t;y=ARM[0]-2.+r*math.sin(t)+l*math.cos(t);z=-(r*(1-math.cos(t))+l*math.sin(t));px,pz=z*sw,z*cw
        w=max(math.hypot(x[0],x[1]),1e-9);kx,kz=x[1]/w,-x[0]/w;c,q=math.cos(w),math.sin(w);d=(kx*px+kz*pz)*(1-c)
        return A([px*c-kz*y*q+kx*d-T[0],y*c+(kz*px-kx*pz)*q-T[1],pz*c+kx*y*q+kz*d-T[2],.02*(x[2]-1.2)])
    best=None
    for q in([start] if start is not None else [])+([] if only else [(sg*.1,-1.2,1.),(-sg*.5,-1.3,1.5),(sg*.5,-.6,1.8),(-sg*.3,-2.,.8)]):
        x=A(q,float);e=err(x);lam=.05
        for _ in range(60):
            J=A([(err(x+dx)-e)/1e-5 for dx in E3*1e-5]).T;y=x+np.clip(np.linalg.solve(J.T@J+E3*lam,-J.T@e),-.4,.4);y[2]=min(max(y[2],.03),2.5);y[0]=min(max(y[0],-1.6),1.9);w=err(y);g=e@e-w@w
            if g>0:x,e=y,w;lam=max(lam*.4,1e-6)
            else:lam*=5
            if lam>1e6 or 0<=g<1e-9:break
        if best is None or e@e<best[0]-1e-4:best=(e@e,x)
        if start is not None and best[0]<.02:break
    v[ix]=best[1];return v,float(np.linalg.norm(hand(v,s,at)-target))
def feet(v):
    Qp=turn(*[v[K[i]] for i in('prx','prz','pry')]);p=A([v[K['px']],v[K['py']]+12,v[K['pz']]]);out={}
    for s,sg in(('l',1),('r',-1)):
        r=leg(Qp,p+Qp@A([sg*2.,0,0]),s,v);out[s]=(r[4],r[5])
    return out
def plant(v,s,target,pitch,toe=0.,out=0.,start=None):
    """Bend one leg until its sole centre is on target; pitch > 0 lifts the heel, toe turns the foot out (degrees)."""
    v=np.array(v,float);sg=1 if s=='l' else -1;ix=[K[s+n] for n in('lx','lz','k','a')]
    Qp=turn(*[v[K[i]] for i in('prx','prz','pry')]);p=A([v[K['px']],v[K['py']]+12,v[K['pz']]]);hip=p+Qp@A([sg*2.,0,0])
    v[K[s+'ly']]=-sg*toe*D+v[K['pry']]*1.
    d=target-hip;L=np.linalg.norm(d);k=2*np.arccos(np.clip(L/12.,.3,.9995));f=np.arctan2(d[2],-d[1]);ln=v[K['prz']]
    def err(x):
        w=v.copy();w[ix]=x;_,_,_,_,e,R=leg(Qp,hip,s,w)
        n=R@A([0,1.,0]);pit=np.arctan2(-n[2],-n[1])                          # sole looks down (0,-1,0) when flat
        return np.concatenate([e-target,[(((pit-pitch*D)+np.pi)%(2*np.pi)-np.pi)*4]])
    lo=A([-1.,-2.6,.02,-1.6]);hi=A([1.,1.2,2.5,1.9]);best=None
    for q0 in((start,) if start is not None else())+(k,k*1.35+.2,.8,1.7,2.2):    # damped least squares inside the joint limits
        x=np.clip(A([sg*out*D+d[0]/12.,-(f+q0*.55+ln),q0,f-q0*.45+pitch*D]) if np.ndim(q0)==0 else q0,lo,hi);e=err(x);lam=.05
        for _ in range(40):
            if abs(e).max()<1e-4:break
            J=A([(err(x+dx)-e)/1e-4 for dx in E4*1e-4]).T
            y=np.clip(x+np.clip(np.linalg.solve(J.T@J+E4*lam,-J.T@e),-.4,.4),lo,hi);q=err(y)
            if q@q<e@e:x,e=y,q;lam=max(lam*.4,1e-6)
            else:
                lam*=5
                if lam>1e6:break
        if best is None or e@e<best[0]:best=(e@e,x)
        if best[0]<1e-6 or np.ndim(q0):break
    x=best[1]
    v[ix]=x;plant.last=x;v_err=abs(err(x)[:3]).max()
    return v,v_err
def centre(P,s):
    """Point and frame on the centre line of a piece at length s (for previews and checks)."""
    o,R,(tx,tz),t2,tw,(a,b,c,d,e,*_)=P;Lt=a+b+c+d+e;R0=about(A([0,1.,0]),tw*s/Lt)
    if s<=a:q=A([0,s,0]);M=np.eye(3)
    elif s<=a+b:
        u=(s-a)/b;q=arc(a,b*u,tx*u,tz*u);M=swing(tx*u,tz*u)
    else:
        M=swing(tx,tz);q=arc(a,b,tx,tz)
        if s<=a+b+c:q=q+M@A([0,s-a-b,0])
        else:
            u=1. if d==0 else min(1,(s-a-b-c)/d);t=np.hypot(tx,tz);ez=np.sign(tz) if t>1e-6 else 1.
            q=q+M@(A([0,c,0])+arc(0,d*u,0,t2*u)+swing(0,t2*u)@A([0,max(0,s-a-b-c-d),0]));M=M@swing(0,t2*u)
    return o+R@q,R@M@R0
