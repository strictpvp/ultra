"""No holes: a face is only drawn from its front, so wherever somebody can look at the back of one, a lining is put there.
Rays start at every place a head can be: around the thing, on its seats, and for cars also with the driver's door open. Glass lets them through."""
import ctypes,subprocess
from shapes import *
HERE=Path(__file__).parent;LIB=HERE/'work/rays.so'
if not LIB.exists() or LIB.stat().st_mtime<(HERE/'rays.c').stat().st_mtime:subprocess.run(['gcc','-O3','-march=native','-fopenmp','-shared','-fPIC','-o',LIB,HERE/'rays.c','-lm'],check=True)
RAYS=ctypes.CDLL(str(LIB));arr=lambda a:np.ascontiguousarray(a,float);ptr=lambda a:a.ctypes.data_as(ctypes.c_void_p)
GLASS=MAT['glass']
def tris(P):return np.concatenate([P[:,[0,1,2]],P[:,[0,2,3]]])
def first(o,d,P,skip):
    """Which quad each ray meets first (-1 none), how far, and whether from behind."""
    o,d,t=arr(o),arr(d),arr(tris(P));sk=np.ascontiguousarray(np.r_[skip,skip],np.uint8);who=np.zeros(len(o),np.int32);far=np.zeros(len(o));RAYS.first(len(o),ptr(o),ptr(d),len(t),ptr(t),ptr(sk),ptr(who),ptr(far))
    g=np.cross(t[:,2]-t[:,1],t[:,0]-t[:,1]);back=(g[who]*d).sum(1)>0;q=np.where(who<0,-1,who%len(P));return q,far,back&(who>=0)
def ball(n):
    """Even directions."""
    k=np.arange(n)+.5;y=1-2*k/n;a=k*np.pi*(3-5**.5);r=np.sqrt(1-y*y);return np.stack([r*np.cos(a),y,r*np.sin(a)],1)
def opened(P,grp,hinge,door,deg):
    P=P.copy();m=(grp==door)|(grp==door+1)
    if hinge is not None and m.any():c=A(hinge[0],0,-hinge[1]);P[m]=(P[m]-c)@rot((0,1,0),deg).T+c
    return P
def holes(P,skip,eyes,n=6000,out=260):
    """How often the back of each quad is seen: from the eyes in every direction and from around the thing."""
    cnt=np.zeros(len(P));lo,hi=P.min((0,1)),P.max((0,1));c=(lo+hi)/2;R=np.linalg.norm(hi-lo)/2;D=ball(n);r=np.random.default_rng(3)
    O=[np.repeat(A(*e)[None],n,0) for e in eyes];V=[D]*len(eyes)
    if out:
        s=ball(out);s=s[s[:,1]>-.35]
        for v in s:p=lo+(hi-lo)*r.random((700,3));e=c+v*(R+1.2);O.append(np.repeat(e[None],len(p),0));V.append(unit_(p-e))
    q,far,back=first(np.concatenate(O),np.concatenate(V),P,skip);np.add.at(cnt,q[back],np.where(np.flatnonzero(back)<n*len(eyes),3,1));return cnt
unit_=lambda v:v/np.linalg.norm(v,axis=1,keepdims=True)
def line_(m,eyes,colour,hinge=None,door=0):
    """Adds the linings to mesh m. colour(middle of the quad, the quad) -> (material, tint)."""
    R,o=m.M[-1];I=np.linalg.inv(R);a=m.arrays();P=(a['P']-o)@I.T;skip=a['mat']==GLASS;need=np.zeros(len(P))          # in the frame the mesh is being made in
    for deg in((0,40,70) if hinge is not None else (0,)):need+=holes(opened(P,a['grp'],hinge,door,deg),skip,eyes,out=260 if deg==0 else 110)
    no=0;key=lambda p,s:tuple(np.r_[p.mean(0)*400,unit(np.cross(p[2]-p[0],p[3]-p[1]))*s*4].round().astype(int));have={key(p,1) for p in P if np.linalg.norm(np.cross(p[2]-p[0],p[3]-p[1]))>1e-9}
    for i in np.flatnonzero(need>2):
        q=m.q[i]
        if np.linalg.norm(np.cross(P[i][2]-P[i][0],P[i][3]-P[i][1]))<1e-9 or key(P[i],-1) in have:continue        # it has its other side already
        mat,t=colour(P[i].mean(0),q);k=turned(P[i]);g=P[i][k];n=np.cross(g[2]-g[0],g[3]-g[1]);n/=max(np.linalg.norm(n),1e-9)
        m.q.append(dict(P=(g+n*.0015)@R.T+o,N=-np.asarray(q['N'])[k],T=np.asarray(q['T'])[k],mat=MAT[mat],tint=tuple(t),curve=0,probe=q['probe'],grp=q['grp']));no+=1
    return no
def look(m,eye,at,w=640,h=400,fov=70,deg=0,hinge=None,door=0,glass=True):
    """A plain picture for checking: backs of faces show up pink, nothing at all is white."""
    a=m.arrays();P=opened(a['P'],a['grp'],hinge,door,deg);skip=(a['mat']==GLASS) if glass else np.zeros(len(P),bool);f=unit(A(*at)-A(*eye));r=unit(np.cross(f,(0,1,0)));u=np.cross(r,f);t=np.tan(np.radians(fov/2));x,y=np.meshgrid((np.arange(w)+.5)/w*2-1,1-(np.arange(h)+.5)/h*2)
    d=unit_((f+x[...,None]*t*r*w/h+y[...,None]*t*u).reshape(-1,3));q,far,back=first(np.repeat(A(*eye)[None],w*h,0),d,P,skip);g=np.cross(P[:,2]-P[:,0],P[:,3]-P[:,1]);g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9)
    ti=a['tint'][q].copy();ti[ti[:,0]>1.9]=(.25,.35,.6);c=np.clip(ti,0,1)**.45*(.55+.45*np.abs((g[q]*A(.35,.8,.48)).sum(1)))[:,None];c[back]=(1,.1,.8);c[q<0]=1;return (c.reshape(h,w,3)*255).astype(np.uint8)

def close(S,rooms,solids,floor=.15):
    """The town: sides of boxes that were left out are put in where somebody walking about can see that they are missing; then the backs of everything else.
    From every such face the places a head can be are tried, twelve ways round, near and further off, at the height of the eyes and of the camera."""
    B=np.array([b[:6] for b in solids],float);way=np.arange(12)*np.pi/6;OFF=np.array([(d*np.cos(w),h,d*np.sin(w)) for d in(.9,1.9,3.6) for h in(1.62,2.1) for w in way])
    cell={}
    for i,b in enumerate(B):
        for x in range(int(np.floor((b[0]-.12)/2)),int(np.floor((b[2]+.12)/2))+1):
            for z in range(int(np.floor((b[1]-.12)/2)),int(np.floor((b[3]+.12)/2))+1):cell.setdefault((x,z),[]).append(i)
    def free(f):
        """Not inside something solid."""
        ok=np.ones(len(f),bool);k=np.floor(f[:,[0,2]]/2).astype(int);u,v=np.unique(k,axis=0,return_inverse=True);v=v.ravel();o=np.argsort(v,kind='stable')
        for (x,z),q in zip(u.tolist(),np.split(o,np.flatnonzero(np.diff(v[o]))+1)):
            if (x,z) in cell:b=B[cell[x,z]];p=f[q];ok[q]=~((p[:,None,0]>b[None,:,0]-.12)&(p[:,None,0]<b[None,:,2]+.12)&(p[:,None,2]>b[None,:,1]-.12)&(p[:,None,2]<b[None,:,3]+.12)&(p[:,None,1]>b[None,:,4])&(p[:,None,1]<b[None,:,5])).any(1)
        return ok
    def seen(C,front,P,skip,ground,own):
        """For every face in C: does an eye see that side of it? own: which faces of P they are, or False."""
        c=C.mean(1);n=np.cross(C[:,2]-C[:,0],C[:,3]-C[:,1]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);small=np.linalg.norm(np.cross(C[:,2]-C[:,0],C[:,3]-C[:,1]),axis=1)<.004;n*=front;ok=small.copy()          # smaller than 20 square centimetres: nobody notices
        for o in np.split(OFF,6):                                                  # all of them at once, those already found drop out
            w=np.flatnonzero(~ok);e=c[w][:,None]+o[None];e[...,1]=ground[w][:,None]+o[None,:,1];d=c[w][:,None]-e;l=np.linalg.norm(d,axis=-1);i,j=np.nonzero((d*n[w][:,None]).sum(-1)<-.04*l);f=e[i,j];g=free(f);i,j,f=i[g],j[g],f[g]
            if not len(i):break
            who,far,_=first(f,d[i,j]/l[i,j][:,None],P,skip);ok[w[i[far>l[i,j]-.004 if own is False else who==own[w[i]]]]]=True
        return ok&~small
    ground=lambda g:np.array([floor if v<0 else rooms[v][1]-1.5 for v in g]);LEAF=(GLASS,MAT['leaf'],18,20);a=S.arrays();P=a['P'];skip=a['mat']==GLASS;n0=len(S.q)
    M=[m for m in S.miss if m['grp']!=-2 and m['mat'] not in LEAF];C=np.array([m['P'] for m in M]);g=np.array([m['grp'] for m in M]);ok=seen(C,1,P,skip,ground(g),False);S.q+=[M[i] for i in np.flatnonzero(ok)];n1=len(S.q)
    a=S.arrays();P=a['P'];skip=a['mat']==GLASS;key=lambda p,s:tuple(np.r_[p.mean(0)*400,s_unit(p)*s*4].round().astype(int));s_unit=lambda p:(lambda n:n/max(np.linalg.norm(n),1e-9))(np.cross(p[2]-p[0],p[3]-p[1]));have={key(p,1) for p in P}
    q=np.array([i for i in range(len(P)) if a['grp'][i]!=-2 and a['mat'][i] not in LEAF and key(P[i],-1) not in have]);ok=seen(P[q],-1,P,skip,ground(a['grp'][q]),q)
    for i in q[ok]:v=S.q[i];k=turned(v['P']);p=np.asarray(v['P'])[k];S.q.append(dict(v,P=p+s_unit(p)*.001,N=-np.asarray(v['N'])[k],T=np.asarray(v['T'])[k]))
    print('sides put in',n1-n0,'backs',len(S.q)-n1,'of',n0)
