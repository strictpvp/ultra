"""No holes: a face is only drawn from its front, so wherever somebody can look at the back of one, a lining is put there.
Rays start at every place a head can be: around the thing, on its seats, and for cars also with the driver's door open. Glass lets them through."""
import ctypes,subprocess,keep
from shapes import *
HERE=Path(__file__).parent;LIB=HERE/'work/rays.so'
if not LIB.exists() or LIB.stat().st_mtime<(HERE/'rays.c').stat().st_mtime:subprocess.run(['gcc','-O3','-march=native','-fopenmp','-shared','-fPIC','-o',LIB,HERE/'rays.c','-lm'],check=True)
RAYS=ctypes.CDLL(str(LIB));arr=lambda a:np.ascontiguousarray(a,float);ptr=lambda a:a.ctypes.data_as(ctypes.c_void_p)
GLASS=MAT['glass']
LAST=[None]*4
def tris(P):return np.concatenate([P[:,[0,1,2]],P[:,[0,2,3]]])
def first(o,d,P,skip):
    """Which quad each ray meets first (-1 none), how far, and whether from behind."""
    if LAST[0] is not P or LAST[1] is not skip:                                # the tree of boxes stays as long as the faces are the same
        t=arr(tris(P));sk=np.ascontiguousarray(np.r_[skip,skip],np.uint8);RAYS.tree(len(t),ptr(t),ptr(sk));LAST[:]=[P,skip,t,np.cross(t[:,2]-t[:,1],t[:,0]-t[:,1])]
    t,g=LAST[2:];o,d=arr(o),arr(d);who=np.zeros(len(o),np.int32);far=np.zeros(len(o));RAYS.first(len(o),ptr(o),ptr(d),ptr(t),ptr(who),ptr(far))
    back=(g[who]*d).sum(1)>0;q=np.where(who<0,-1,who%len(P));return q,far,back&(who>=0)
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

def close(S,rooms,solids,kinds,floor=.15):
    """The town: sides of boxes that were left out are put in where somebody walking about can see that they are missing; then the backs of everything else.
    From every such face the places a head can be are tried, twelve ways round, near and further off, at the height of the eyes and of the camera."""
    B=np.array([b[:6] for b in solids],float);way=np.arange(12)*np.pi/6;OFF=np.array([(d*np.cos(w),h,d*np.sin(w)) for d in(.9,1.9,3.6) for h in(1.62,2.1) for w in way])
    cell={}
    for i,b in enumerate(B):
        for x in range(int(np.floor((b[0]-.12)/2)),int(np.floor((b[2]+.12)/2))+1):
            for z in range(int(np.floor((b[1]-.12)/2)),int(np.floor((b[3]+.12)/2))+1):cell.setdefault((x,z),[]).append(i)
    at=np.array(list(cell));lo=at.min(0);nx,nz=at.max(0)-lo+1;count=np.zeros(nx*nz+1,np.int32);order=sorted(cell)
    for x,z in order:count[(x-lo[0])*nz+z-lo[1]+1]=len(cell[x,z])
    count=np.cumsum(count).astype(np.int32);LIST=np.concatenate([cell[k] for k in order]).astype(np.int32);B=arr(B)
    def free(f):
        """Not inside something solid."""
        f=arr(f);o=np.zeros(len(f),np.uint8);RAYS.inside(len(f),ptr(f),ptr(B),ptr(count),ptr(LIST),int(lo[0]),int(lo[1]),int(nx),int(nz),ptr(o));return o==0
    def seen(C,front,P,skip,ground,own):
        """For every face in C: does an eye see that side of it? own: which faces of P they are, or False."""
        c=C.mean(1);n=np.cross(C[:,2]-C[:,0],C[:,3]-C[:,1]);n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);small=np.linalg.norm(np.cross(C[:,2]-C[:,0],C[:,3]-C[:,1]),axis=1)<.004;n*=front;ok=small.copy()          # smaller than 20 square centimetres: nobody notices
        for o in np.split(OFF,6):                                                  # all of them at once, those already found drop out
            w=np.flatnonzero(~ok);e=c[w][:,None]+o[None];e[...,1]=ground[w][:,None]+o[None,:,1];d=c[w][:,None]-e;l=np.linalg.norm(d,axis=-1);i,j=np.nonzero((d*n[w][:,None]).sum(-1)<-.04*l);f=e[i,j];g=free(f);i,j,f=i[g],j[g],f[g]
            if not len(i):break
            who,far,_=first(f,d[i,j]/l[i,j][:,None],P,skip);ok[w[i[far>l[i,j]-.004 if own is False else who==own[w[i]]]]]=True
        return ok&~small
    def judge(C,front,P,skip,g,own):
        # on the stairs of a block of flats the eyes are at every height, elsewhere at that of the floor
        ok=seen(C,front,P,skip,ground(g),own);stair=np.array([v>=0 and kinds[v]=='villa' for v in g])
        for h in(.15,.8,1.5,2.2,2.9,3.6,4.3,5.,5.7,6.3,6.8,7.6,8.4,9.2,10.):
            w=np.flatnonzero(stair&~ok)
            if len(w):ok[w]=seen(C[w],front,P,skip,np.full(len(w),h),False if own is False else own[w])
        return ok
    code_=keep.rule(close,HERE/'rays.c');BOX_=keep.names(np.c_[B,B][:,:12],np.arange(len(B))*0)
    def all_(C,front,P,skip,g,own):
        # only faces that are new or have something new within reach of the farthest eye: the rest is remembered
        R=keep.Round(4.2);R.faces(keep.names(P,skip),P);R.add(BOX_,B[:,0],B[:,1],B[:,2],B[:,3]);c=C.mean(1);stair=np.array([v>=0 and kinds[v]=='villa' for v in g]);k=keep.mix(keep.names(C),R.at(c[:,0],c[:,2]),np.round(ground(g)*1e4),stair,np.full(len(C),code_))
        return keep.recall('sides' if own is False else 'backs',k,lambda w:judge(C[w],front,P,skip,g[w],False if own is False else own[w]))
    ground=lambda g:np.array([floor if v<0 else rooms[v][1]-1.5 for v in g]);LEAF=(GLASS,MAT['leaf'],18,20);a=S.arrays();P=a['P'];skip=a['mat']==GLASS;n0=len(S.q)
    M=[m for m in S.miss if m['grp']!=-2 and m['mat'] not in LEAF];C=np.array([m['P'] for m in M]);g=np.array([m['grp'] for m in M]);ok=all_(C,1,P,skip,g,False);S.q+=[M[i] for i in np.flatnonzero(ok)];n1=len(S.q)
    a=S.arrays();P=a['P'];skip=a['mat']==GLASS;key=lambda p,s:tuple(np.r_[p.mean(0)*400,s_unit(p)*s*4].round().astype(int));s_unit=lambda p:(lambda n:n/max(np.linalg.norm(n),1e-9))(np.cross(p[2]-p[0],p[3]-p[1]));have={key(p,1) for p in P}
    q=np.array([i for i in range(len(P)) if a['grp'][i]!=-2 and a['mat'][i] not in LEAF and key(P[i],-1) not in have]);ok=all_(P[q],-1,P,skip,a['grp'][q],q)
    for i in q[ok]:v=S.q[i];k=turned(v['P']);p=np.asarray(v['P'])[k];S.q.append(dict(v,P=p+s_unit(p)*.001,N=-np.asarray(v['N'])[k],T=np.asarray(v['T'])[k]))
    print('sides put in',n1-n0,'backs',len(S.q)-n1,'of',n0)
def walk(house,B,Q=.25):
    """The places in a house that can be reached on foot from its front: (x, floor, z)."""
    x0,z0,x1,z1=house[:4];ins=2.;X=np.arange(x0-ins,x1+ins,Q)+.11;Z=np.arange(z0-ins,z1+ins,Q)+.11;b=B[(B[:,0]<x1+ins+1)&(B[:,2]>x0-ins-1)&(B[:,1]<z1+ins+1)&(B[:,3]>z0-ins-1)]
    lev={};r=.24
    for i,x in enumerate(X):
        a=b[(b[:,0]<x+r)&(b[:,2]>x-r)]
        for j,z in enumerate(Z):
            q=a[(a[:,1]<z+r)&(a[:,3]>z-r)]
            f=[t for t in np.unique(np.r_[0.,q[:,5]]) if not((q[:,4]<t+1.75)&(q[:,5]>t+.02)).any()];lev[i,j]=[float(t) for t in f if t<14]
    seeds=[(i,j,t) for (i,j),l in lev.items() for t in l if t<.4 and not(x0-.4<X[i]<x1+.4 and z0-.4<Z[j]<z1+.4)];seen=set(seeds);todo=list(seeds)
    while todo:
        i,j,t=todo.pop()
        for a,e in((1,0),(-1,0),(0,1),(0,-1)):
            for u in lev.get((i+a,j+e),()):
                if u<=t+.62 and u>=t-3 and (i+a,j+e,u) not in seen:seen.add((i+a,j+e,u));todo.append((i+a,j+e,u))
    return np.array([(X[i],t,Z[j]) for i,j,t in seen if x0+.2<X[i]<x1-.2 and z0+.2<Z[j]<z1-.2]).reshape(-1,3)
def rest(S,houses,solids):
    """What close() misses, because it looks at the middle of a face only: rays in all directions from everywhere somebody can walk; the back of every face they meet is put in.
    House by house, and square by square in the open: what the rays from there meet is remembered as long as nothing changes round it."""
    B=np.array([b[:6] for b in solids],float);r=np.random.default_rng(4);x=np.c_[r.uniform(-143,143,9000),np.zeros(9000),r.uniform(-63,63,9000)];D=ball(700);new=0;LEAF=(GLASS,MAT['leaf'],20);H=[h[:5] for h in houses];sq=(x[:,0]//24*100+x[:,2]//24).astype(int);A_=[(a,x[sq==a]) for a in np.unique(sq)]
    def eyes(i):
        if i<len(H):h=H[i];w=walk(h,B);w=w[w[:,1]<h[4]-1.];w=w[np.random.default_rng(i).permutation(len(w))[:220]];return np.concatenate([w+(0,e,0) for e in(1.62,.9)])
        q=A_[i-len(H)][1]
        for b in B:q=q[~((q[:,0]>b[0]-.2)&(q[:,0]<b[2]+.2)&(q[:,2]>b[1]-.2)&(q[:,2]<b[3]+.2)&(b[5]>.4)&(b[4]<2.2))]
        return q+(0,1.75,0)
    E={};box=keep.names(np.c_[B,B][:,:12]);n=len(H)+len(A_);where=np.array([((h[0]+h[2])/2,(h[1]+h[3])/2) for h in H]+[tuple(q[:,[0,2]].mean(0)) for _,q in A_]);me=keep.mix(np.arange(n),*np.round(np.array([tuple(h) for h in H]+[(a,0,0,0,0) for a,_ in A_])*1e3).T,np.full(n,keep.rule(rest,walk,first,HERE/'rays.c')))
    for turn in range(2):
        a=S.arrays();P=a['P'];skip=np.isin(a['mat'],LEAF);cnt=np.zeros(len(P),int);name=keep.names(P,skip);o=np.argsort(name);R=keep.Round(28.,4.).faces(name,P).add(box,B[:,0],B[:,1],B[:,2],B[:,3]);MOST_=6000
        def meet(w):
            T=np.zeros((len(w),MOST_,2),np.uint64)
            for t,i in enumerate(w):
                if i not in E:E[i]=eyes(i)
                e=E[i]
                if not len(e):continue
                M=np.linalg.qr(np.random.default_rng(i*2+turn).normal(size=(3,3)))[0];q,far,back=first(np.repeat(e,len(D),0),np.tile(D@M,(len(e),1)),P,skip);u,c=np.unique(q[back&(far>.12)],return_counts=True);assert len(u)<=MOST_,len(u);T[t,:len(u),0]=name[u];T[t,:len(u),1]=c
            return T
        T=keep.recall(f'rest{turn}',keep.mix(me,R.at(*where.T)),meet).reshape(-1,2);T=T[T[:,1]>0];k=np.minimum(np.searchsorted(name[o],T[:,0]),len(P)-1);hit=name[o][k]==T[:,0];np.add.at(cnt,o[k[hit]],T[hit,1].astype(int))
        area=np.linalg.norm(np.cross(P[:,2]-P[:,0],P[:,3]-P[:,1]),axis=1)/2
        for i in np.flatnonzero((cnt>1)&(area>.0016)&(a['grp']!=-2)):v=S.q[i];k=turned(v['P']);p=np.asarray(v['P'])[k];n_=np.cross(p[2]-p[0],p[3]-p[1]);S.q.append(dict(v,P=p+n_/np.linalg.norm(n_)*.001,N=-np.asarray(v['N'])[k],T=np.asarray(v['T'])[k]));new+=1
    print('backs found by walking about',new)
def twins(S,n0):
    """Faces in one plane that look the same way and cover each other: the game cannot tell which is in front, and it changes with the order they are drawn in. n0: how many there were before the linings.
    One wins: what glows and signs, then what was there before the linings, then the larger lining, or the smaller thing on a larger one. What the winner hides entirely goes, the rest moves back a little. Of faces a millimetre apart the hidden ones go as well."""
    a=S.arrays();P=a['P'];mat=a['mat'];N=np.cross(P[:,2]-P[:,0],P[:,3]-P[:,1]);l=np.linalg.norm(N,axis=1);ar=l/2;N=N/np.maximum(l,1e-12)[:,None];mid=P.mean(1);d=(mid*N).sum(1);see=(GLASS,MAT['leaf'],MAT['rim']);first_=(MAT['glow'],MAT['sign'])
    flat_=np.abs(((P-mid[:,None])*N[:,None]).sum(-1)).max(1)<2e-4;ok=np.flatnonzero((ar>4e-4)&flat_&~np.isin(mat,see)&(a['grp']!=-2));gone=np.zeros(len(P),bool);back=np.zeros(len(P),bool);same=0
    for half in(0,.5):
        k=np.round(np.c_[N[ok]*50,d[ok]*200+half]).astype(int);o=ok[np.lexsort(k.T)];k=k[np.lexsort(k.T)];cut=np.r_[0,np.flatnonzero((k[1:]!=k[:-1]).any(1))+1,len(k)]
        for s,e in zip(cut[:-1],cut[1:]):
            if e-s<2:continue
            q=o[s:e];n=N[q[0]];u=unit(np.cross(n,(0,1,0) if abs(n[1])<.9 else (1,0,0)));v=np.cross(n,u);X=np.stack([P[q]@u,P[q]@v],-1);lo,hi=X.min(1),X.max(1);r=np.argsort(lo[:,0],kind='stable');q,lo,hi=q[r],lo[r],hi[r];w=(hi-lo).prod(1);rect=ar[q]>w*.995;end=np.searchsorted(lo[:,0],hi[:,0]-2e-3)
            for i in range(len(q)):
                j=np.arange(i+1,end[i])
                if not len(j):continue
                x=np.minimum(hi[i],hi[j])-np.maximum(lo[i],lo[j]);j=j[(x.min(1)>2e-3)&(rect[i]|rect[j])]
                for j in j:
                    f,g=q[i],q[j];z=(mid[f]-mid[g])@n
                    if abs(z)>1.6e-3 or N[f]@N[g]<.9999:continue
                    if abs(z)>2e-4:win=z>0
                    else:
                        A_=(mat[f] in first_,f<n0);B=(mat[g] in first_,g<n0);win=A_>B if A_!=B else ((ar[f],-f)>(ar[g],-g))==(f>=n0);same+=1
                    a_,b=(i,j) if win else (j,i)
                    if rect[a_] and (lo[a_]<lo[b]+1e-3).all() and (hi[a_]>hi[b]-1e-3).all():gone[q[b]]=True
                    elif abs(z)<=2e-4:back[q[b]]=True
    for i in np.flatnonzero(back&~gone):S.q[i]['P']=np.asarray(S.q[i]['P'])-N[i]*.0008
    S.q[:]=[f for f,g in zip(S.q,gone) if not g];print('in the same place',same,'taken away',gone.sum(),'of them linings',gone[n0:].sum(),'moved back',(back&~gone).sum())
