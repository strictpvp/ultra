"""The motions, written from scratch as curves. Phase 0 = left foot lands. Angles in degrees, lengths in skin pixels."""
import numpy as np
from rig import *
import ragdoll
def curve(*keys,loop=True):
    k=sorted(keys);t=A([a for a,_ in k],float);v=A([b for _,b in k],float)
    if loop:t=np.concatenate([t-1,t,t+1]);v=np.tile(v,3)
    s=np.zeros(len(v));h=np.diff(t);m=np.diff(v)/h
    for i in range(1,len(v)-1):                                               # monotone tangents: no overshoot
        if m[i-1]*m[i]>0:w1=2*h[i]+h[i-1];w2=h[i]+2*h[i-1];s[i]=(w1+w2)/(w1/m[i-1]+w2/m[i])
    def f(p):
        p=p%1 if loop else min(max(p,t[0]),t[-1]);i=min(max(np.searchsorted(t,p,'right')-1,0),len(t)-2);u=(p-t[i])/h[i]
        return v[i]*(1+2*u)*(1-u)**2+s[i]*h[i]*u*(1-u)**2+v[i+1]*u*u*(3-2*u)+s[i+1]*h[i]*u*u*(u-1)
    return f
S=lambda p:np.sin(2*np.pi*p)
C=lambda p:np.cos(2*np.pi*p)
def make(**k):
    """Named values in readable signs -> rig vector. lean/bend/nod forward, turn left, roll to the left; arm: fwd, out, spin, elbow."""
    v=np.zeros(len(FIELDS));g=k.get;put=lambda n,x:v.__setitem__(K[n],x)
    for n in('px','py','pz'):put(n,g(n,0.))
    for a,b in(('p','pelvis'),('c','chest'),('h','head')):
        lean,roll,tw=g(b,(0,0,0));r='r' if a=='p' else '';put(a+r+'x',roll*D);put(a+r+'z',lean*D);put(a+r+'y',tw*D)
    for s,sg in(('l',1),('r',-1)):
        f,o,t,e=g(s+'arm',(0,4,0,10));put(s+'ax',sg*o*D);put(s+'az',-f*D);put(s+'ay',-sg*t*D);put(s+'e',e*D)
        u,z=g(s+'sh',(0,0));put(s+'sy',u);put(s+'sz',z)
        if s+'leg' in k:f,o,t,kn,an=k[s+'leg'];put(s+'lx',sg*o*D);put(s+'lz',-f*D);put(s+'ly',-sg*t*D);put(s+'k',kn*D);put(s+'a',an*D)
    return v
worst={}
last={}
def stand(v,name,l,r):
    """l, r: (x, z, height, pitch, toe out)."""
    for s,(x,z,y,p,t) in(('l',l),('r',r)):
        c,q=np.cos(p*D),np.sin(p*D);piv=2. if p>=0 else -2.
        v,e=plant(v,s,A([x,y+abs(q)*2.,z+piv*(1-c)]),p,t,start=last.get((name,s)));last[name,s]=plant.last;h=worst.setdefault(name,[0.,0.]);j=int(y>0);h[j]=max(h[j],e)
    return v
def hold(v,name,s,t,tw):
    v,e=bend(v,s,t,tw,near=last.get((name,s,'arm')));last[name,s,'arm']=v[K[s+'ay']];h=worst.setdefault(name+' hands',[0.,0.]);h[0]=max(h[0],e);return v
def gait(name,N,o,upper):
    """o: stride, duty, strike/push pitch, reach (share of the stance in front), width, swing curves."""
    st,du=o['stride'],o['duty'];push,strike=o['push'],o['strike'];x0=o['width'];rest=o.get('rest',.62);front=o.get('front',.5)
    zc=lambda ph:st*(du*front-ph)
    pc=curve((0,-strike),(.16,0),(rest,0),(1,push),loop=False)
    lift=curve((0,0),*o['lift'],(1,0),loop=False);pit=curve((0,push),*o['pitch'],(1,-strike),loop=False)
    def foot(ph):
        ph%=1
        if ph<du:
            u=ph/du;p=pc(u);return zc(ph),0.,p
        u=(ph-du)/(1-du);a,b=zc(du),zc(0.);m=-st*(1-du)                          # leave and arrive at ground speed
        z=a*(1+2*u)*(1-u)**2+m*u*(1-u)**2*o.get('ease',.45)+b*u*u*(3-2*u)+m*u*u*(u-1)*o.get('ease2',.35)
        return z,lift(u),pit(u)
    F=[];worst.pop(name,0)
    for i in range(-N,N):                                                      # one lap to settle
        p=i/N;v=upper(p);z,y,a=foot(p);l=(x0,z,y,a,o.get('toe',4));z,y,a=foot(p+.5);r=(-x0,z,y,a,o.get('toe',4));v=stand(v,name,l,r)
        if i>=0:F.append(v)
    F=A(F);leg=[K[s+n] for s in 'lr' for n in('lx','lz','ly','k','a')]
    F[:,leg]=(np.roll(F,1,0)+2*np.roll(F,0,0)+np.roll(F,-1,0))[:,leg]/4
    return F
def clips():
    out={}
    def loop(name,N,stride,F):out[name]=(A(F),stride)
    # ---- idle: weight on the left leg, chest breathing, eyes wandering
    F=[]
    for i in range(80):
        p=i/80;b=S(2*p);w=S(p)
        v=make(px=.55+.18*w,py=-.42+.05*b,pz=.05*C(p),pelvis=(-1,4+.8*w,-7),chest=(2+1.6*b,-6-1.0*w,5+1.5*S(p-.1)),head=(1-1.2*b,2.5+1.5*S(p-.2),4+11*S(p-.12)+3*S(2*p+.2)),
            larm=(3+2*S(p-.15),9+1.2*b,8,16+2.5*S(p-.2)),rarm=(-4+2*S(p-.25),7+1.2*b,8,20+3*S(p-.05)),lsh=(.10+.14*b,.1),rsh=(.02+.14*b,-.05))
        F.append(stand(v,'idle',(2.45,.5,0,0,9),(-2.75,-.9,0,0,16)))
    loop('idle',80,0,F)
    # ---- walk: relaxed, loose arms, hips roll over the standing leg
    def up(p):
        return make(px=.55*S(p-.02),py=-.34-.30*C(2*(p-.04)),pelvis=(3,-3.4*S(p),-7*C(p-.02)),chest=(3+1.2*C(2*p-.1),4.4*S(p-.03),14*C(p-.05)),head=(-2-1.6*C(2*p-.18),-1.6*S(p-.05),-6*C(p-.06)),
            larm=(2-27*C(p-.05),7,6,22-13*C(p-.13)),rarm=(2+27*C(p-.05),7,6,22+13*C(p-.13)),lsh=(.15*C(2*p-.2),-.35*C(p-.05)),rsh=(.15*C(2*p-.2),.35*C(p-.05)))
    loop('walk',40,19.6,gait('walk',40,dict(stride=19.6,duty=.60,push=46,strike=20,width=2.0,front=.52,rest=.55,lift=[(.28,1.7),(.6,1.0),(.86,1.15)],pitch=[(.16,58),(.5,16),(.8,-16)]),up))
    # ---- jog and sprint: the standing foot is planted at ground speed, the free leg follows measured joint curves (heel up, knee through, reach)
    def run(name,N,o,upper):
        """o: stride, duty, front, push, strike, width; hip, knee, foot: keys of the swing (0 = leaves the ground, 1 = lands)."""
        st,du,w=o['stride'],o['duty'],o['width'];zc=lambda ph:st*(du*o['front']-ph);pit=curve((0,-o['strike']),(.22,0),(.45,0),(1,o['push']),loop=False);V=[upper(i/N) for i in range(N)];n=int(round(du*N));A4={}
        ix={s:[K[s+q] for q in('lx','lz','ly','k','a')] for s in 'lr'}
        for s,off in(('l',0),('r',N//2)):
            sg=1 if s=='l' else -1;T=[]
            for j in range(n+1):                                                # stance
                v,e=plant(V[(j+off)%N],s,A([sg*w,abs(np.sin(pit(j/n)*D))*2.,zc(j/N)+(2. if pit(j/n)>=0 else -2.)*(1-np.cos(pit(j/n)*D))]),pit(j/n),0.);T.append(v[ix[s]]);h=worst.setdefault(name,[0.,0.]);h[0]=max(h[0],e)
            T=A(T);x0,x1=T[-1],T[0];u=lambda j:(j-n)/(N-n);out=np.zeros((N,5));out[:n+1]=T
            for c,key in((0,None),(1,'hip'),(2,None),(3,'knee'),(4,'foot')):
                k=[(0,x0[c])]+([(p,(-q if key=='hip' else q)*D) for p,q in o[key]] if key else [])+[(1,x1[c])];f=curve(*k,loop=False)
                for j in range(n+1,N):out[j,c]=f(u(j))
            for _ in range(2):out=(np.roll(out,1,0)+2*out+np.roll(out,-1,0))/4
            A4[s]=out
        for i in range(N):
            for s,off in(('l',0),('r',N//2)):V[i][ix[s]]=A4[s][(i-off)%N]
        return A(V)
    def up(p):
        return make(px=.22*S(p-.02),py=-.75-.62*C(2*(p-.12)),pelvis=(6,-2.6*S(p-.02),-5*C(p-.02)),chest=(6+2*C(2*p-.25),3*S(p-.05),13*C(p-.05)),head=(-8-1.8*C(2*p-.33),-.8*S(p-.08),-7*C(p-.06)),
            larm=(8-34*C(p-.04),9,6,78-14*C(p-.10)),rarm=(8+34*C(p-.04),9,6,78+14*C(p-.10)),lsh=(.2+.2*C(2*p-.3),-.45*C(p-.05)),rsh=(.2+.2*C(2*p-.3),.45*C(p-.05)))
    loop('jog',36,34.,run('jog',36,dict(stride=34.,duty=.34,front=.46,push=40,strike=4,width=2.05,hip=[(.18,-12),(.42,18),(.66,40),(.84,38)],knee=[(.18,58),(.40,84),(.62,64),(.86,20)],foot=[(.25,18),(.55,-2),(.85,-8)]),up))
    def up(p):
        return make(px=.12*S(p-.02),py=-1.0-.8*C(2*(p-.10)),pelvis=(11,-2.5*S(p-.02),-7*C(p-.02)),chest=(11+2.4*C(2*p-.2),3.4*S(p-.05),18*C(p-.04)),head=(-16-2*C(2*p-.3),-.8*S(p-.08),-10*C(p-.05)),
            larm=(6-56*C(p-.03),9,6,88-22*C(p-.08)),rarm=(6+56*C(p-.03),9,6,88+22*C(p-.08)),lsh=(.3+.25*C(2*p-.3),-.7*C(p-.05)),rsh=(.3+.25*C(2*p-.3),.7*C(p-.05)))
    loop('sprint',32,49.5,run('sprint',32,dict(stride=49.5,duty=.25,front=.44,push=46,strike=-4,width=2.0,hip=[(.14,-20),(.36,20),(.60,64),(.80,60)],knee=[(.16,74),(.36,108),(.58,88),(.84,24)],foot=[(.22,20),(.55,2),(.85,-6)]),up))
    # ---- crouch: low, one hand forward, ready
    low=lambda p,m:make(px=.35*S(p-.02)*m,py=-3.5-.2*C(2*(p-.04))*m,pz=-.6,pelvis=(26,-2.5*S(p)*m,-9*C(p)*m-6*(1-m)),chest=(26+1.2*S(2*p)*(1-m),3*S(p)*m,10*C(p-.04)*m+4*(1-m)),head=(-40-1.0*S(2*p),0,-3*C(p)*m+(3+9*S(p-.1))*(1-m)),
        larm=(34-15*C(p-.05)*m+S(p),12,12,58-7*C(p-.1)*m),rarm=(20+15*C(p-.05)*m-S(p),14,10,66+7*C(p-.1)*m),lsh=(.1,.3),rsh=(.1,.1))
    F=[]
    for i in range(40):F.append(stand(low(i/40,0.),'crouch',(2.5,1.9,0,0,10),(-2.7,-2.4,0,24,16)))
    loop('crouch',40,0,F)
    loop('sneak',40,14.5,gait('sneak',40,dict(stride=14.5,duty=.64,push=36,strike=8,width=2.1,front=.55,rest=.55,lift=[(.3,1.9),(.62,1.7),(.88,.8)],pitch=[(.2,38),(.55,8),(.85,-8)],toe=8),lambda p:low(p,1.)))
    # ---- air: indexed by vertical speed, 0 = leaving the ground .. 1 = about to land
    F=[]
    for i in range(24):
        u=i/23;m=lambda *k:float(curve(*zip((0,.25,.5,.75,1),k),loop=False)(u))
        F.append(make(py=0,pelvis=(m(4,10,12,8,6),0,m(-10,-14,-10,-4,0)),chest=(m(-10,4,16,10,2),0,m(12,16,10,4,0)),head=(m(-12,-10,-10,-4,2),0,m(0,0,0,0,0)),
            larm=(m(-34,18,30,34,30),m(16,30,52,70,56),m(10,16,20,10,4),m(30,54,58,40,30)),rarm=(m(46,60,30,20,20),m(14,26,54,74,60),m(16,20,20,10,4),m(64,62,56,38,30)),lsh=(m(.2,.6,.9,1.2,.9),0),rsh=(m(.3,.7,.9,1.2,.9),0),
            lleg=(m(-24,8,52,46,24),5,4,m(6,52,96,58,22),m(34,28,14,2,-6)),rleg=(m(62,92,84,52,30),5,6,m(78,112,104,50,22),m(20,24,16,0,-6))))
    out['air']=(A(F),0)
    # ---- one-shot moves, time 0..1
    def shot(name,N,f,l,r):
        F=[]
        for i in range(N):
            u=i/(N-1);q=lambda *k:float(curve(*k,loop=False)(u));t=lambda ks:tuple(float(curve(*k,loop=False)(u)) if isinstance(k,(list,tuple)) else k for k in ks)
            v=make(**{n:(q(*x) if isinstance(x,tuple) else x) if n in('px','py','pz') else t(x) for n,x in f.items()})
            F.append(stand(v,name,t(l),t(r)) if l else v)
        out[name]=(A(F),0)
    k=lambda *v:v
    # landing: knees soak it up, arms drop past the body, then rise
    shot('land',20,dict(px=k((0,0),(1,.3)),py=k((0,-.4),(.25,-4.2),(.45,-3.6),(1,-.4)),pz=k((0,0),(.25,-.8),(1,0)),pelvis=(k((0,6),(.25,24),(1,1)),0,k((0,0),(1,-4))),chest=(k((0,6),(.25,26),(.6,8),(1,3)),0,k((0,0),(1,3))),head=(k((0,2),(.25,-10),(.45,-24),(1,-2)),0,0),
        larm=(k((0,14),(.25,-28),(.55,14),(1,2)),k((0,55),(.25,24),(1,9)),6,k((0,30),(.25,22),(.5,40),(1,18))),rarm=(k((0,8),(.25,34),(.6,10),(1,-2)),k((0,58),(.25,30),(1,8)),6,k((0,30),(.25,52),(1,20))),lsh=(k((0,.8),(.25,-.6),(1,.1)),0),rsh=(k((0,.8),(.25,-.6),(1,.05)),0)),
        (2.4,k((0,.9),(1,.5)),0,0,9),(-2.6,k((0,-1.),(1,-.9)),0,k((0,10),(.25,14),(1,0)),14))
    # jab, cross, hook, front kick: anticipation, snap, hold, recover
    G=dict(larm=(48,14,10,96),rarm=(40,16,10,108))
    def punch(name,ts,f,l,r):shot(name,24,f,l,r)
    punch('jab',0,dict(px=k((0,.3),(.2,-.3),(.36,.9),(.6,.8),(1,.3)),py=k((0,-.7),(.2,-1.1),(.36,-1.),(1,-.7)),pz=k((0,0),(.18,-1.),(.34,2.0),(.55,1.7),(1,0)),
        pelvis=(k((0,5),(.18,1),(.34,10),(1,5)),0,k((0,-24),(.18,-10),(.34,-48),(.55,-44),(1,-24))),chest=(k((0,7),(.34,9),(1,7)),k((0,0),(.34,-5),(1,0)),k((0,-8),(.18,12),(.34,-34),(.55,-30),(1,-8))),head=(k((0,-6),(.34,-12),(1,-6)),0,k((0,28),(.18,2),(.34,70),(.55,64),(1,28))),
        larm=(k((0,48),(.18,30),(.33,92),(.5,90),(1,48)),k((0,14),(.18,24),(.33,2),(1,14)),k((0,10),(.33,-10),(1,10)),k((0,96),(.18,118),(.33,4),(.46,8),(.75,86),(1,96))),rarm=(k((0,40),(.33,52),(1,40)),16,10,k((0,108),(.33,122),(1,108))),lsh=(k((0,.2),(.33,.9),(1,.2)),k((0,0),(.18,-.8),(.33,1.8),(.5,1.6),(1,0))),rsh=(.2,0)),
        (2.0,k((0,2.6),(.18,2.8),(.34,4.6),(.6,4.4),(1,2.6)),0,0,2),(-2.4,-2.6,0,k((0,14),(.34,30),(1,14)),28))
    punch('cross',0,dict(px=k((0,.3),(.2,.0),(.36,.6),(1,.3)),py=k((0,-.7),(.2,-1.6),(.36,-1.1),(1,-.7)),pz=k((0,0),(.2,-.9),(.36,2.6),(.55,2.4),(1,0)),
        pelvis=(k((0,5),(.2,3),(.36,13),(1,5)),0,k((0,-24),(.2,-44),(.36,24),(.55,20),(1,-24))),chest=(k((0,7),(.36,13),(1,7)),k((0,0),(.2,4),(.36,8),(1,0)),k((0,-8),(.2,-32),(.36,44),(.55,38),(1,-8))),head=(k((0,-6),(.36,-15),(1,-6)),k((0,0),(.36,-4),(1,0)),k((0,28),(.2,66),(.36,-56),(.55,-50),(1,28))),
        larm=(k((0,48),(.36,30),(1,48)),k((0,14),(.36,24),(1,14)),10,k((0,96),(.36,120),(1,96))),rarm=(k((0,40),(.2,8),(.35,94),(.52,92),(1,40)),k((0,16),(.2,30),(.35,0),(1,16)),k((0,10),(.35,-14),(1,10)),k((0,108),(.2,124),(.35,3),(.48,8),(.78,96),(1,108))),lsh=(.2,k((0,0),(.36,-.9),(1,0))),rsh=(k((0,.2),(.35,1.),(1,.2)),k((0,0),(.2,-1.1),(.35,2.),(.52,1.8),(1,0)))),
        (2.1,k((0,2.6),(.36,3.4),(1,2.6)),0,0,2),(-2.3,k((0,-2.6),(.36,-2.2),(1,-2.6)),0,k((0,14),(.36,48),(.6,42),(1,14)),k((0,28),(.36,2),(1,28))))
    punch('hook',0,dict(px=k((0,.3),(.22,.9),(.42,-.5),(1,.3)),py=k((0,-.7),(.22,-2.2),(.42,-.9),(1,-.7)),pz=k((0,0),(.22,-.4),(.42,1.8),(1,0)),
        pelvis=(k((0,5),(.22,8),(.42,6),(1,5)),0,k((0,-24),(.22,26),(.42,-66),(.6,-62),(1,-24))),chest=(k((0,7),(.22,12),(.42,5),(1,7)),k((0,0),(.22,9),(.42,-8),(1,0)),k((0,-8),(.22,38),(.42,-46),(.6,-42),(1,-8))),head=(k((0,-6),(1,-6)),0,k((0,28),(.22,-52),(.42,84),(.6,78),(1,28))),
        larm=(k((0,48),(.22,24),(.42,82),(.6,84),(1,48)),k((0,14),(.22,52),(.34,74),(.42,46),(.6,14),(1,14)),k((0,10),(.34,40),(.6,40),(1,10)),k((0,96),(.22,84),(.42,74),(.6,84),(1,96))),rarm=(k((0,40),(.42,54),(1,40)),16,10,k((0,108),(.42,124),(1,108))),lsh=(k((0,.2),(.36,1.1),(1,.2)),k((0,0),(.22,-1.2),(.42,1.6),(.6,1.4),(1,0))),rsh=(.2,0)),
        (2.2,2.6,0,k((0,0),(.22,0),(.42,34),(1,0)),k((0,2),(.42,-34),(1,2))),(-2.4,-2.6,0,k((0,14),(.22,20),(1,14)),24))
    # front kick: the right leg is free, the left carries the weight
    F=[]
    for i in range(28):
        u=i/27;q=lambda *k:float(curve(*k,loop=False)(u))
        v=make(px=q((0,.3),(.25,1.5),(.7,1.4),(1,.3)),py=q((0,-.7),(.2,-.9),(.42,-.25),(1,-.7)),pz=q((0,0),(.2,.3),(.42,1.8),(.6,1.4),(1,0)),pelvis=(q((0,5),(.25,-6),(.42,-20),(.6,-14),(1,5)),q((0,0),(.42,5),(1,0)),q((0,-24),(.42,14),(.6,10),(1,-24))),
            chest=(q((0,7),(.25,16),(.42,10),(1,7)),0,q((0,-8),(.42,-20),(1,-8))),head=(q((0,-6),(.42,4),(1,-6)),0,q((0,28),(.42,6),(1,28))),larm=(q((0,48),(.42,62),(1,48)),q((0,14),(.42,40),(1,14)),10,q((0,96),(.42,70),(1,96))),rarm=(q((0,40),(.42,-34),(.6,-20),(1,40)),q((0,16),(.42,34),(1,16)),10,q((0,108),(.42,38),(1,108))),lsh=(.3,0),rsh=(.3,0),
            rleg=(q((0,-14),(.24,82),(.40,100),(.52,98),(.74,60),(1,-14)),q((0,3),(.4,2),(1,3)),q((0,20),(.4,0),(1,20)),q((0,30),(.24,112),(.40,6),(.50,10),(.72,96),(1,30)),q((0,-20),(.4,8),(1,-20))))
        a=q((0,0),(.42,16),(1,0));v2=stand(v,'kick',(2.2,2.6,0,a,q((0,2),(.42,22),(1,2))),(-2.4,-2.6,0,14,28))
        w=q((0,1),(.12,0),(.88,0),(1,1));ix=[K['r'+n] for n in('lx','lz','ly','k','a')];z=v2.copy();z[ix]=v[ix]*(1-w)+v2[ix]*w;F.append(z)
    out['kick']=(A(F),0)
    # skid: braking hard, leaning back over planted feet (blended in by deceleration)
    F=[]
    for i in range(24):
        p=i/24
        v=make(px=.2,py=-2.4+.15*S(2*p),pz=-3.4,pelvis=(-13,0,-20),chest=(8+1.5*S(2*p),0,8),head=(6,0,12),larm=(24+5*S(p),46,8,34),rarm=(-18-5*S(p),52,8,38),lsh=(.6,0),rsh=(.6,0))
        F.append(stand(v,'skid',(2.4,4.6,0,-16,4),(-2.6,-3.4,0,8,18)))
    loop('skid',24,0,F)
    # ---- sitting, driving, riding. The seat is 6.2 px above the feet (thigh level, shin upright); the player is lifted for higher seats
    def pose(name,N,f,legs=None,arms=None,loops=True):
        F=[]
        for i in range(N):
            p=i/N if loops else i/(N-1);v=make(**f(p))
            if legs:l,r=legs(p);v=stand(v,name,l,r)
            for s,t,tw in(arms(p) if arms else ()):v=hold(v,name,s,t,tw)
            F.append(v)
        out[name]=(A(F),0)
    SITL=(2.8,3.9,0,0,8);SITR=(-3.0,3.3,0,0,12)
    sitf=lambda p:dict(py=-3.75+.04*S(2*p),pz=-1.2,pelvis=(-7,0,0),chest=(6+1.3*S(2*p),0,2*S(p)),head=(2-1.*S(2*p),0,12*S(p-.1)),lsh=(.1*S(2*p),.2),rsh=(.1*S(2*p),.2))
    pose('sit',60,sitf,lambda p:(SITL,SITR),lambda p:(('l',(3.9,-8.4+.1*S(2*p),4.6),18),('r',(-3.9,-8.4+.1*S(2*p),4.6),18)))
    e3=lambda u,a,b:(lambda t:t*t*(3-2*t))(min(max((u-a)/(b-a),0),1))
    def f(u):q=e3(u,.12,.88);b=np.sin(np.pi*q);return dict(py=-.4-3.35*q-.5*b,pz=-1.2*q-1.0*b,pelvis=(-7*q+30*b,0,-7*(1-q)),chest=(3+3*q+20*b,0,5*(1-q)),head=(2-28*b+2*q,0,0))
    pose('sitdown',26,f,lambda u:((2.5+.3*e3(u,.1,.7),.5+3.4*e3(u,.0,.40),1.*np.sin(np.pi*e3(u,.0,.40)),0,9-1*e3(u,.1,.7)),(-2.75-.25*e3(u,.1,.7),-.9+4.2*e3(u,.14,.60),1.*np.sin(np.pi*e3(u,.14,.60)),0,14-2*e3(u,.1,.7))),lambda u:(('l',(7-3.2*e3(u,.6,1),-9.6,-1.5+5.2*e3(u,.55,1)),14),('r',(-7+3.2*e3(u,.6,1),-9.6,-1.5+5.2*e3(u,.55,1)),14)),False)
    pose('drive',40,lambda p:dict(py=-5.6,pz=-1.,pelvis=(-16,0,0),chest=(-2+.8*S(p),0,0),head=(10,0,3*S(p)),lsh=(.1,.4),rsh=(.1,.4)),lambda p:((2.6,10.2,4.4,18,6),(-2.6,10.8,4.4,24,6)),lambda p:(('l',(3.4,-4.0,7.1),25),('r',(-3.4,-4.0,7.1),25)))
    pose('ride',40,lambda p:dict(py=2.6,pz=-3.4,pelvis=(26,0,0),chest=(20+.8*S(p),0,0),head=(-34,0,2*S(p)),lsh=(.1,1.),rsh=(.1,1.)),lambda p:((4.2,-1.2,6.6,14,14),(-4.2,-1.2,6.6,14,14)),lambda p:(('l',(5.6,-6.6,7.4),35),('r',(-5.6,-6.6,7.4),35)))
    # beside or behind the driver of a car, the hands on the thighs; and behind somebody on two wheels, the hands at their waist
    pose('rider',60,lambda p:dict(py=-5.6,pz=-.6,pelvis=(-10,0,0),chest=(4+.8*S(2*p),0,0),head=(4,0,6*S(p)),lsh=(.1,.3),rsh=(.1,.3)),lambda p:((2.9,8.4,4.4,16,8),(-2.9,8.8,4.4,18,8)),lambda p:(('l',(3.3,-7.4,6.0),22),('r',(-3.3,-7.4,6.2),22)))
    pose('pillion',40,lambda p:dict(py=2.6,pz=-3.4,pelvis=(14,0,0),chest=(9+.8*S(p),0,0),head=(-18,0,3*S(p)),lsh=(.1,.8),rsh=(.1,.8)),lambda p:((4.6,1.6,5.6,12,14),(-4.6,1.6,5.6,12,14)),lambda p:(('l',(4.7,-8.2,6.4),24),('r',(-4.7,-8.2,6.4),24)))
    # ---- a bicycle: one round of the pedals, in step with the wheels; and standing on a scooter. The hands are on the bar wherever the chest is: bar = x, y, z above the feet
    def held(name,v,bar,tw):
        P=solve(v);n=P['head'][0];Q=turn(v[K['prx']],v[K['prz']],v[K['pry']])@turn(v[K['cx']],v[K['cz']],v[K['cy']])
        for s,g in(('l',1),('r',-1)):v=hold(v,name,s,tuple(Q.T@(A([g*bar[0],bar[1],bar[2]])-n)),tw)
        return v
    F=[]
    for i in range(40):
        p=i/40;v=make(py=2.9+.08*C(2*p),pz=-3.5,pelvis=(22,1.6*S(p),2*S(p)),chest=(17,-1.2*S(p),-2*S(p)),head=(-30,0,0),lsh=(.1,.9),rsh=(.1,.9))
        foot=lambda x,q:(x,-.9+2.1*S(q),5.2+2.1*C(q)-1.1,10-12*S(q),5)
        F.append(held('bike',stand(v,'bike',foot(2.5,p),foot(-2.5,p+.5)),(4.3,17.5,5.),26))
    out['bike']=(A(F),0);F=[]
    for i in range(60):
        p=i/60;v=make(px=-.1,py=-.75+.10*S(2*p),pz=-1.2,pelvis=(7,.6*S(p),-16),chest=(7+.8*S(2*p),0,14),head=(-9,0,2+2*S(p)),lsh=(.1,.7),rsh=(.1,.5))
        F.append(held('board',stand(v,'board',(.9,2.0,0,0,8),(-.9,-3.0,0,0,30)),(3.3,16.2,6.2),24))
    out['board']=(A(F),0)
    # ---- hands on things. The can slot of the machine is low, the buttons are at chest height
    st=lambda u:((2.45,.8,0,0,8),(-2.7,-.8,0,0,14))
    def f(u):a=e3(u,.05,.30)*(1-e3(u,.72,1));return dict(px=-.3*a,py=-.5-.3*a,pz=.7*a,pelvis=(3+4*a,0,-6+16*a),chest=(3+5*a,0,4+16*a),head=(2+4*a,0,-14*a),rsh=(.3*a,1.4*a))
    def h(u):
        a=e3(u,.04,.32)*(1-e3(u,.74,1));q=.9*max(0,np.sin(np.pi*min(max((u-.30)/.12,0),1)))+.9*max(0,np.sin(np.pi*min(max((u-.52)/.12,0),1)));side=e3(u,.42,.52)
        return (('r',(-6.6*(1-a)+(-3.6+1.6*side)*a,-10*(1-a)+(-2.2-1.5*side)*a,1.2*(1-a)+(7.6+q)*a),12),('l',(6.7,-10,.8),6))
    pose('press',44,f,st,h,False)
    def f(u):a=e3(u,.0,.34)*(1-e3(u,.60,.95));return dict(px=-.2*a,py=-.5-4.4*a,pz=-1.4*a,pelvis=(3+42*a,0,-6+10*a),chest=(3+30*a,0,4+12*a),head=(2-26*a,0,-6*a),rsh=(-.6*a,1.6*a))
    def h(u):
        a=e3(u,.02,.38)*(1-e3(u,.58,.95));z=1.2*np.sin(np.pi*min(max((u-.34)/.24,0),1))
        return (('r',(-6.4+3.*a+1.*e3(u,.7,1),-10+4.4*e3(u,.7,1),1.2+3.6*a+z+3.4*e3(u,.7,1)),10),('l',(6.7-1.4*a,-10+1.6*a,.8+3.*a),8))
    pose('grab',40,f,lambda u:((2.5,1.5,0,0,8),(-2.8,-2.2,0,26*e3(u,0,.34)*(1-e3(u,.60,.95)),14)),h,False)
    def f(u):a=e3(u,.30,.44)*(1-e3(u,.78,.88));return dict(px=.4,py=-.45,pelvis=(-1-4*a,3,-6),chest=(2-9*a,-3,5),head=(2-22*a,0,0),rsh=(.4*a,.6*a))
    def h(u):
        a=e3(u,.20,.42)*(1-e3(u,.80,1));o=e3(u,.02,.12)*(1-e3(u,.18,.28))
        return (('r',(-5.4+3.4*a,-5.6+6.4*a,5.8-.4*a),30),('l',(6.7-8.0*o,-10+4.6*o,.8+4.6*o),10))
    pose('drink',64,f,st,h,False)
    def f(u):a=e3(u,.05,.35)*(1-e3(u,.65,1));return dict(py=-.5-.2*a,pz=.5*a,pelvis=(3+8*a,0,-6+12*a),chest=(3+10*a,0,4+10*a),head=(2+8*a,0,-6*a),rsh=(.1*a,1.*a))
    pose('touch',30,f,st,lambda u:(lambda a:(('r',(-6.6*(1-a)-2.6*a,-10*(1-a)-6.6*a,1.2*(1-a)+(8.6-1.8*e3(u,.38,.62))*a),12),('l',(6.7,-10,.8),6)))(e3(u,.04,.36)*(1-e3(u,.70,1))),False)
    # ---- being hit, thrown, lying, getting up
    shot('hurt',16,dict(px=k((0,.3),(.2,-.6),(1,.3)),py=k((0,-.6),(.25,-1.5),(1,-.6)),pz=k((0,0),(.2,-2.4),(1,0)),pelvis=(k((0,3),(.2,-12),(1,3)),k((0,0),(.2,5),(1,0)),-14),chest=(k((0,4),(.25,24),(1,4)),k((0,0),(.2,-9),(1,0)),k((0,0),(.2,22),(1,0))),head=(k((0,0),(.15,-26),(.4,14),(1,0)),k((0,0),(.2,14),(1,0)),k((0,0),(.15,-30),(1,0))),
        larm=(k((0,10),(.25,48),(1,10)),k((0,12),(.25,40),(1,12)),8,k((0,40),(.25,92),(1,40))),rarm=(k((0,6),(.25,30),(1,6)),k((0,10),(.25,46),(1,10)),8,k((0,40),(.25,84),(1,40)))),(2.3,k((0,1.2),(1,1.2)),0,0,6),(-2.6,k((0,-1.4),(.25,-3.4),(1,-1.4)),0,k((0,10),(.25,24),(1,10)),20))
    FALL=ragdoll.falls();out['fly']=(FALL['b'],0);L0=FALL['b'][-1]                 # loose bodies, see ragdoll.py
    F=[]
    for i in range(60):v=L0.copy();b=np.sin(2*np.pi*i/60);v[K['cz']]+=.03*b;v[K['laz']]+=.02*b;v[K['raz']]+=.02*b;F.append(v)
    out['lie']=(A(F),0)
    F=[];end=make(py=-.5,pelvis=(3,0,-6),chest=(4,0,4),head=(0,0,2),larm=(6,10,8,24),rarm=(2,9,8,26));end=stand(end,'getup',(2.45,.5,0,0,9),(-2.75,-.9,0,0,16))
    kn=make(py=-6.2,pz=-1,pelvis=(24,0,-20),chest=(26,0,10),head=(-14,0,10),larm=(58,16,6,24),rarm=(34,20,10,50));kn=stand(kn,'getup',(2.6,4.6,0,0,8),(-2.8,-4.6,0,58,10));se=make(py=-9.6,pz=-1,pelvis=(-24,4,4),chest=(34,0,10),head=(14,0,0),larm=(-34,30,6,8),rarm=(-30,34,8,12),lleg=(74,14,6,62,-4),rleg=(66,16,6,70,-4))
    def keyed(name,N,KEY):
        F=[]
        for i in range(N):
            u=i/(N-1)
            for (a0,p0),(a1,p1) in zip(KEY,KEY[1:]):
                if a0<=u<=a1:t=e3(u,a0,a1);v=p0*(1-t)+p1*t
            F.append(v)
        out[name]=(A(F),0)
    keyed('getup',44,[(0,L0),(.34,se),(.66,kn),(1,end)])
    # ---- what people show: anger, fear, a shrug, talking on the phone
    def f(u):s_=np.sin(u*2*np.pi*4)*(1-e3(u,.8,1))*e3(u,.05,.2);a=e3(u,.0,.22)*(1-e3(u,.72,1));return dict(px=.2,py=-.6,pz=.9*a,pelvis=(3+7*a,0,-8),chest=(4+9*a+3*s_,0,4+5*s_),head=(-6*a+4*s_,5*s_*.6,8*s_*.4),lsh=(.8*a,.6*a),rsh=(.9*a,.8*a))
    def h(u):
        a=e3(u,.0,.22)*(1-e3(u,.72,1));b=np.sin(u*2*np.pi*4)*a
        return (('r',(-6.6*(1-a)-3.4*a,-10*(1-a)+(-1.2+1.6*b)*a,1.2*(1-a)+(8.4-.8*b)*a),20),('l',(6.9*(1-a)+8.4*a,-10*(1-a)-5.5*a-1.2*b,.8*(1-a)+5.4*a),20))
    pose('angry',56,f,lambda u:((2.5,2.0*e3(u,0,.2)+.4,0,0,8),(-2.8,-1.2,0,6,16)),h,False)
    pose('scared',30,lambda p:dict(px=.25*S(3*p),py=-4.4+.12*S(4*p),pz=-1.4,pelvis=(26,0,8),chest=(34+1.2*S(4*p),0,4),head=(16,0,3*S(2*p)),lsh=(1.2,.8),rsh=(1.2,.8)),lambda p:((2.3,1.4,0,0,4),(-2.4,-1.6,0,20,8)),lambda p:(('l',(3.6,4.4+.2*S(4*p),4.6),34),('r',(-3.6,4.2-.2*S(4*p),4.8),34)))
    pose('talk',90,lambda p:dict(px=-.5,py=-.45,pelvis=(-1,-4,6),chest=(2+1.2*S(3*p),4,-4+4*S(p)),head=(3+3*S(5*p),-6,-8+10*S(p)),lsh=(.2,.2),rsh=(.4,.2)),lambda p:((2.7,-.8,0,0,14),(-2.4,.6,0,0,9)),lambda p:(('r',(-5.2,3.2,2.2),36),('l',(4.8+1.4*S(2*p),-7.4+1.5*S(3*p),5.6+.8*S(4*p)),16)))
    # ---- weapons. Arms and weapon live in the frame of the chest; its twist against the line of fire is kept in the chest channel
    def armed(name,twist,grip,dirs,other,N=1,head=(0,0,0),tw=(14,20),loops=True):
        """grip(u): fist centre and weapon direction (yaw left, pitch down, roll) seen along the line of fire; other(u): second fist, along the weapon (px ahead, side, below) or a free point."""
        F=[]
        for i in range(N):
            u=i/max(N-1,1);g=grip(u) if callable(grip) else grip;d=dirs(u) if callable(dirs) else dirs;o=other(u) if callable(other) else other
            T=about(A([0,1.,0]),twist*D);G=about(A([0,1.,0]),d[0]*D)@about(A([1.,0,0]),d[1]*D)@about(A([0,0,1.]),d[2]*D);v=make(chest=(0,0,twist),head=head)
            v=hold(v,name,'r',T.T@A(g,float),tw[1]);q=A(g)+G@A([o[1],o[2],o[0]]) if len(o)==3 else A(o[1:]);v=hold(v,name,'l',T.T@q,tw[0])
            X=T.T@G;w=A(g)+G@A([0,1.45,-.2]);w=T.T@w;y=X@A([0,1.,0]);c=np.clip(y[1],-1,1);ang=np.arccos(c);ax=A([y[0],y[2]]);n_=np.linalg.norm(ax);sw=ax/n_*ang if n_>1e-6 else A([0.,0.])
            R0=swing(*sw);tz=R0.T@X;t=np.arctan2(tz[0,2],tz[2,2]);v[[K[n] for n in('gx','gy','gz','grx','grz','gry')]]=(*w,*sw,t);F.append(v)
        out[name]=(A(F),0)
    armed('smg_low',-24,(-3.4,-6.6,4.2),(34,32,-10),(4.2,.5,-.4),tw=(16,28))
    armed('smg_aim',-26,(-3.4,-1.2,5.0),(0,0,0),(4.4,.6,-.5),head=(4,-8,0),tw=(10,34))
    armed('smg_back',-6,(-5.2,1.2,-1.6),(20,-70,0),(0,5.6,-8.4,3.4),tw=(10,60))
    sl=lambda u,ks:tuple(float(curve(*[(t,v[i]) for t,v in ks],loop=False)(u)) for i in range(len(ks[0][1])))
    armed('smg_reload',-36,lambda u:sl(u,[(0,(-2.8,-4.2,3.4)),(.2,(-2.6,-3.4,3.4)),(.85,(-2.6,-3.4,3.4)),(1,(-2.8,-4.2,3.4))]),lambda u:sl(u,[(0,(10,8,0)),(.16,(16,-16,-26)),(.8,(16,-14,-24)),(.88,(12,-4,-8)),(1,(10,8,0))]),
        lambda u:(0,)+sl(u,[(0,(-1.6,-5.0,7.2)),(.16,(-1.2,-6.2,5.8)),(.32,(3.2,-9.4,4.4)),(.44,(4.4,-9.6,3.4)),(.62,(-.8,-6.9,5.6)),(.70,(-1.,-5.6,5.9)),(.80,(-1.6,-1.4,5.6)),(.86,(-1.2,-1.4,4.2)),(1,(-1.6,-5.0,7.2))]),40,tw=(16,28))
    armed('pis_low',-6,(-1.2,-7.0,6.0),(8,42,0),(.5,1.5,-.8),tw=(16,20))
    armed('pis_aim',-6,(-1.2,-.9,7.6),(0,0,0),(.3,1.5,-.9),head=(3,-3,0),tw=(18,24))
    armed('pis_hip',-4,(-6.8,-9.8,-.2),(0,84,0),(0,6.6,-9.8,1.6),tw=(8,16))
    armed('pis_reload',-10,lambda u:sl(u,[(0,(-1.6,-4.4,5.)),(.2,(-2.,-3.4,4.8)),(.8,(-2.,-3.4,4.8)),(1,(-1.6,-4.4,5.))]),lambda u:sl(u,[(0,(6,10,0)),(.18,(16,-28,-20)),(.78,(14,-24,-16)),(1,(6,10,0))]),
        lambda u:(0,)+sl(u,[(0,(.0,-5.0,5.4)),(.18,(.2,-6.6,4.8)),(.36,(4.8,-9.8,1.4)),(.58,(.2,-7.2,4.8)),(.66,(-.4,-5.8,5.)),(.80,(-.8,-1.6,5.2)),(.88,(-.8,-1.6,3.8)),(1,(.0,-5.0,5.4))]),36,tw=(16,20))
    # ---- a roll over the shoulders; then falling forwards, stiff, getting up from the belly, and dragged out of a car
    F=[];N=20
    for i in range(N):
        u=i/(N-1);tk=e3(u,0,.26)*(1-e3(u,.70,1.));a=360*(.5*u+.5*e3(u,.04,.90));lg=e3(u,.55,1.)
        v=make(pelvis=(a+14*(1-u)*tk,0,0),chest=(6+66*tk,0,0),head=(-6+52*tk,0,0),lsh=(0,.8*tk),rsh=(0,.8*tk),larm=(30+62*tk,8,10,30+58*tk),rarm=(24+66*tk,8,10,34+54*tk),
            lleg=(34+88*tk+8*lg,5,4,46+82*tk,8+14*tk),rleg=(4+112*tk-8*lg,5,4,40+84*tk,10+12*tk))
        y,c=lowest(v);v[K['py']]-=y;v[K['pz']]-=c*tk;F.append(v)
    out['roll']=(A(F),0);out['fallf']=(FALL['f'],0);out['stiff']=(FALL['s'],0)
    up=make(py=-7.2,pz=-3.,pelvis=(52,0,-4),chest=(22,0,0),head=(-26,0,0),larm=(74,8,8,6),rarm=(74,8,8,6),lleg=(48,6,4,96,20),rleg=(40,6,4,90,20));up[K['py']]-=lowest(up)[0]
    keyed('getupf',44,[(0,FALL['f'][-1]),(.36,up),(.68,kn),(1,end)])
    seat=make(py=-3.75,pz=-1.2,pelvis=(-7,0,0),chest=(8,0,0),head=(0,0,20),larm=(50,14,6,50),rarm=(56,10,6,46),lleg=(88,8,6,78,0),rleg=(84,6,6,74,0))
    drag=make(py=-3.2,pz=.4,pelvis=(16,24,38),chest=(20,14,20),head=(-12,-12,20),larm=(84,46,0,18),rarm=(50,40,8,60),lleg=(58,26,8,60,4),rleg=(70,6,6,82,6))
    trip=make(py=-4.6,pz=1.,pelvis=(44,10,30),chest=(24,4,10),head=(-22,0,0),larm=(88,18,4,14),rarm=(76,24,4,22),lleg=(46,10,6,72,14),rleg=(8,8,6,60,20));trip[K['py']]-=lowest(trip)[0]
    keyed('pulled',30,[(0,seat),(.34,drag),(.68,trip),(1,up)])
    # ---- in the water: front crawl while moving, treading water at rest. The feet stand .98 m (16.7 px) under the surface
    def f(p):
        def arm(q):return (float(curve((0,170),(.16,164),(.34,112),(.52,44),(.64,2),(.70,-14),(.80,10),(.90,96),(.97,160))(q)),float(curve((0,4),(.18,16),(.36,26),(.54,18),(.66,16),(.74,44),(.82,72),(.90,66),(.97,16))(q)),0.,float(curve((0,8),(.16,14),(.36,68),(.52,58),(.66,14),(.76,62),(.86,84),(.94,40))(q)))
        r=S(p-.02);kick=lambda q:(3+15*S(3*q),3,3,14-13*C(3*q-.12),62)
        return dict(py=2.7+.25*S(2*p),pz=-5.,pelvis=(82,0,17*r),chest=(-5,0,17*r),head=(-24-6*S(2*p),0,-30*r+float(curve((0,0),(.62,0),(.74,-58),(.86,-52),(.98,0))(p+.5))),lsh=(.8+.7*S(p+.12),.3),rsh=(.8+.7*S(p+.62),.3),larm=arm(p),rarm=arm(p+.5),lleg=kick(p),rleg=kick(p+1/6))
    pose('swim',48,f)
    def g(p):
        w=S(p);z=S(p+.5);sc=lambda q:(58+5*C(2*q),34+24*S(2*q),18*C(2*q),46-10*S(2*q));leg=lambda q:(52+24*S(q),16+13*C(q),-8,74-34*C(q-.08),16+18*S(q))
        return dict(px=.3*w,py=-5.9+.35*S(2*p),pz=-.8,pelvis=(17+2*S(2*p),1.2*w,3*w),chest=(3,0,2*w),head=(-15,0,-4*w),lsh=(1.1,.3),rsh=(1.1,.3),larm=sc(p),rarm=sc(p+.06),lleg=leg(p),rleg=leg(p+.5))
    pose('float',60,g)
    pose('slump',2,lambda p:dict(py=-5.6,pz=-.6,pelvis=(-4,0,6),chest=(46,6,-8),head=(34,10,-16),lsh=(.1,1.),rsh=(.1,.6)),lambda p:((2.6,10.2,4.4,18,6),(-2.6,10.8,4.4,24,6)),lambda p:(('l',(5.4,-7.4,5.6),25),('r',(-4.6,-9.2,3.0),25)))
    # ---- up a ledge: hanging by the hands, pulling up with a foot on the wall, a foot on the edge, standing. CLIMB: how far the edge is above the feet and in front of the body, tick by tick; the server moves the player by the same table
    F=[];hands={};N=len(CLIMB);end=make(py=-.5,pelvis=(3,0,-6),chest=(4,0,4),head=(0,0,2),larm=(6,10,8,24),rarm=(2,9,8,26));end=stand(end,'climb',(2.45,.5,0,0,9),(-2.75,-.9,0,0,16))
    for i,(r,f) in enumerate(CLIMB):
        g=lambda *q:float(curve(*q,loop=False)(i));up=e3(i,13,18);on=e3(i,17,24);lean=g((0,-3),(6,-9),(9,4),(12,32),(16,50),(20,34),(N-1,3))
        v=make(py=g((0,1.),(4,.4),(11,-.4),(16,-2.6),(20,-2.4),(N-1,-.5)),pz=g((0,0),(11,-1.6),(16,-1.8),(N-1,0)),pelvis=(lean*.62,0,g((0,0),(9,6),(16,-10),(N-1,-6))),chest=(lean*.5,0,g((0,0),(9,-5),(16,8),(N-1,4))),head=(g((0,-12),(8,-10),(15,-34),(N-1,0)),0,0),lsh=(g((0,1.6),(8,.6),(12,.8),(18,.2),(N-1,0)),0),rsh=(g((0,1.6),(8,.6),(12,.8),(18,.2),(N-1,0)),0),larm=(6,10,8,24),rarm=(2,9,8,26))
        l=(2.4,g((0,-1.6),(3,-.6),(7,f-1.6),(12,f-2.),(17,f-4.2),(20,f+.4),(23,1.),(N-1,.5)),g((0,-1.),(3,1.4),(8,4.6),(13,1.6),(17,r-2.),(20,r+2.6),(23,r+.8),(N-1,0)),g((0,50),(7,20),(13,46),(19,34),(N-1,0)),9)
        q=(-2.7,g((0,-2.6),(5,-2.4),(9,f-2.6),(12,f-1.6),(15,f+3.),(17,f+4.),(20,f+3.8),(N-1,-.9)),g((0,-1.6),(5,.4),(9,4.5),(12,r-3.),(14,r+1.6),(16,r+.3),(17,r),(20,r),(N-1,0)),g((0,56),(9,40),(13,16),(16,0),(N-1,0)),12)
        v=stand(v,'climb',l,q);P=solve(v);n=P['head'][0];Q=turn(v[K['prx']],v[K['prz']],v[K['pry']])@turn(v[K['cx']],v[K['cz']],v[K['cy']]);w=v.copy()
        for s,x in(('l',5.2),('r',-5.2)):
            T=Q.T@(A([x,r+1.3,f+1.2])-n)
            w,e=bend(w,s,T,g((0,24),(10,46),(N-1,26)),near=hands.get(s));hands[s]=w[K[s+'ay']]
            if DEBUG:print(i,s,'hand off',round(e,2),(w[[K[s+m] for m in('ax','az','e')]]/D).round(),'feet',[round(float(v) if 0 else float(np.linalg.norm(feet(w)[c][0]-A(u[:3])[[0,2,1]])),1) for c,u in(('l',l),('r',q))])
        a=e3(i,14.5,21);J=[K[s+m] for s in 'lr' for m in('ax','az','ay','e')];v[J]=w[J]*(1-a)+end[J]*a;F.append(v*(1-on)+end*on if i==N-1 else v)
    F=A(F)
    for _ in range(2):F[1:-1]=(F[:-2]+2*F[1:-1]+F[2:])/4                         # the solvers' small jumps
    out['climb']=(F,0)
    return out
DEBUG=False
CK=lambda N,*q:[float(curve(*q,loop=False)(i)) for i in range(N)]
CLIMB=list(zip(CK(26,(0,30.5),(3,29.6),(12,14.),(17,6.),(22,1.),(25,0)),CK(26,(0,4.6),(12,3.4),(17,-.4),(22,-3.8),(25,-4.5))))
def lowest(v):
    """How low the lowest corner of the body lies, and where its middle is (z)."""
    lo=1e9;m=[]
    for P in solve(v).values():
        L=sum(P[5][:5]);w,d=P[5][5:]
        for i in range(5):
            p,R=centre(P,L*i/4);m.append(p[2]);lo=min(lo,min((p+R@A([x,0,q]))[1] for x in(-w,w) for q in(-d,d)))
    return lo,float(np.mean(m))
def check(c):
    for n,(F,s) in c.items():
        if len(F)<2:print(f'{n:9s} one pose');continue
        lo=1e9
        for v in F:
            f=feet(v)
            for a in 'lr':lo=min(lo,f[a][0][1]-abs((f[a][1]@A([0,0,2.]))[1]))
        J=[i for i,f in enumerate(FIELDS) if f[0]!='g' and f not in('px','py','pz') and f[1:] not in('sy','sz')];d=np.abs(np.diff(np.concatenate([F,F[:1]]) if s or n in('idle','crouch','skid','sit','drive','ride','lie','scared','talk','swim','float','bike','board','rider','pillion') else F,axis=0))[:,J];i,q=np.unravel_index(d.argmax(),d.shape)
        print(f'{n:9s} frames {len(F):3d} stride {s:5.1f}  standing foot off by {worst.get(n,[0,0])[0]:.2f}px, swinging {worst.get(n,[0,0])[1]:.2f}px  lowest sole {lo:6.2f}px  biggest step {d.max()/D:5.1f} deg ({FIELDS[J[q]]} at {i})')
if __name__=='__main__':
    c=clips();[c.__setitem__(n,c.pop(n)) for n in('bike','board','rider','pillion')];check(c);print({k:round(v[0],2) for k,v in worst.items() if 'hands' in k});np.savez('work/clips.npz',names=list(c),frames=[len(F) for F,_ in c.values()],stride=[s for _,s in c.values()],data=np.concatenate([F for F,_ in c.values()]),climb=np.array(CLIMB))
