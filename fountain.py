"""The water of the fountain in the park: faces that shaders/item_v.glsl moves and shaders/fountain.glsl paints. The basin itself is built in city/city.py (park)."""
import numpy as np
AT=(-9.,-22.5);LEVEL=.36;BOWL=1.37;JETS=12                                       # source place, height of the water below and in the bowl
SURFACE,CURTAIN,JET,DROP=range(4)
def mesh():
    """P, N, light uv (part/8, number), tile uv for quads(): material 22."""
    P=[];N=[];L=[];T=[]
    def put(part,p,n,t,num):P.append(p);N.append(n);T.append(t);L.append([(part/8+.0625,num)]*4)
    up=[(0.,1.,0.)]*4;rng=np.random.default_rng(7)
    # still water: rings, so that the edge is round
    for r,y,n,num in((3.62,LEVEL,48,.25),(1.04,BOWL,24,.75)):
        for i in range(n):a,b=2*np.pi*i/n,2*np.pi*(i+1)/n;q=lambda g,s:(s*np.sin(g),y,s*np.cos(g));put(SURFACE,[q(a,0.),q(a,r),q(b,r),q(b,0.)],up,[(v[0],v[2]) for v in(q(a,0.),q(a,r),q(b,r),q(b,0.))],num)
    # what runs over the edge of the bowl: thrown out a little, then falling
    n,k=36,6;tm=np.sqrt(2*(BOWL-LEVEL)/9.81);R=lambda t:1.10+.46*t;Y=lambda t:BOWL+.012-4.905*t*t
    for i in range(n):
        for j in range(k):
            a,b,s,e=2*np.pi*i/n,2*np.pi*(i+1)/n,tm*j/k,tm*(j+1)/k;q=lambda g,t:(R(t)*np.sin(g),Y(t),R(t)*np.cos(g));m=lambda g,t:np.array((np.sin(g)*9.81*t,.46,np.cos(g)*9.81*t))/np.hypot(9.81*t,.46)
            put(CURTAIN,[q(a,s),q(a,e),q(b,e),q(b,s)],[m(a,s),m(a,e),m(b,e),m(b,s)],[(a,s/tm),(a,e/tm),(b,e/tm),(b,s/tm)],.5)
    # jets: ribbons along the path that the shader turns towards the eye; normal = the way of the water, uv = side, share of the time in the air
    def jet(o,v,end,num,k=10):
        o,v=np.array(o),np.array(v);t1=(v[1]+np.sqrt(v[1]**2+19.62*(o[1]-end)))/9.81;p=lambda t:o+v*t-np.array((0,4.905*t*t,0));d=lambda t:(lambda w:w/np.linalg.norm(w))(v-np.array((0,9.81*t,0)))
        for j in range(k):s,e=t1*j/k,t1*(j+1)/k;put(JET,[p(e),p(s),p(s),p(e)],[d(e),d(s),d(s),d(e)],[(-1,(j+1)/k),(-1,j/k),(1,j/k),(1,(j+1)/k)],num)
    ring=[];mid=[]
    for i in range(JETS):a=2*np.pi*i/JETS;c=np.array((np.sin(a),0,np.cos(a)));ring.append((c*3.30+(0,LEVEL,0),c*-1.42+(0,4.6,0)))
    for i in range(7):a=2*np.pi*i/6;s=0. if i==6 else 1.;mid.append((np.array((np.sin(a)*.05*s,1.92,np.cos(a)*.05*s)),np.array((np.sin(a)*.42*s,5.0+.55*(1-s),np.cos(a)*.42*s))))
    for i,(o,v) in enumerate(ring):jet(o,v,LEVEL,(i+.5)/32)
    for i,(o,v) in enumerate(mid):jet(o,v,BOWL,(i+16.5)/32,9)
    # drops: normal = the way they fly off, uv = speed, share of the round; number .. .5 falls to the basin, .5 .. to the bowl
    def drop(p,v,low):w=np.linalg.norm(v);put(DROP,[p]*4,[v/w]*4,[(w,rng.random()*8)]*4,rng.random()*.48+(.0 if low else .5))
    for o,v in ring:
        t=2*v[1]/9.81
        for _ in range(26):s=t*rng.uniform(.35,.95);drop(o+v*s-(0,4.905*s*s,0),v-(0,9.81*s,0)+rng.normal(0,.22,3),True)
        for _ in range(16):a=rng.uniform(0,6.283);h=rng.uniform(.25,.75);drop(o+v*t+(0,.004,0),np.array((np.sin(a)*h,rng.uniform(.9,2.1),np.cos(a)*h)),True)
    for o,v in mid:
        t=(v[1]+np.sqrt(v[1]**2+19.62*.5))/9.81
        for _ in range(30):s=t*rng.uniform(.3,.95);drop(o+v*s-(0,4.905*s*s,0),v-(0,9.81*s,0)+rng.normal(0,.3,3),False)
    for _ in range(150):a=rng.uniform(0,6.283);r=R(tm);h=rng.uniform(.1,.6);drop(np.array((np.sin(a)*r,LEVEL+.004,np.cos(a)*r)),np.array((np.sin(a)*h,rng.uniform(.6,1.5),np.cos(a)*h)),True)
    f=lambda a:np.array(a,float);return f(P),f(N),f(L),f(T)
