"""Works out which pieces of the town can be seen from every square of 16 m, so that the game only ever draws those. Kept in city/work/sight.npz."""
import ctypes as c,numpy as np,subprocess,shutil,sys,os,hashlib,tempfile,time,inspect
from multiprocessing import get_context
import town
T=town.T;G=10;NEAR=[(i,j) for i in range(-7,8) for j in range(-7,8) if i*i+j*j<=45];INNER=[(i,j) for i in range(-3,4) for j in range(-3,4) if i*i+j*j<=9]
N=town.C['s_N'][:,0].astype(np.float32) if town.C['s_N'].ndim==3 else town.C['s_N'].astype(np.float32)
# trees belong together: their leaves carry normals of the whole crown and say nothing about which side is seen
TREE=(town.C['s_mat']==14)|(town.C['s_mat']==5)&(np.abs(town.C['s_tint']-town.BARK).max(1)<.02)
def first():
    """The faces of one part that look the same way (+z, -z, +x, -x, the rest; few go with the rest), and which of them are goods on the shelves, other little things or narrow edges: those are shown only from close by."""
    g=np.full(len(N),4);g[N[:,2]>.6]=0;g[N[:,2]<-.6]=1;g[N[:,0]>.6]=2;g[N[:,0]<-.6]=3;g[TREE]=4;p=town.PART*G+g;n=np.bincount(p,minlength=len(town.CEN)*G);p=np.where(n[p]<48,town.PART*G+4,p)
    P=town.P0;e=(P.max(1)-P.min(1)).max(1);wide=np.linalg.norm(np.cross(P[:,2]-P[:,0],P[:,3]-P[:,1]),axis=1)/2/np.maximum(e,1e-6);thin=(wide<.065)&(e<3.2);f=np.where(ROOM[town.PART],e<.4,(e<.25)|thin&~TREE);q=np.where(f,p+5,p);n=np.bincount(q,minlength=len(town.CEN)*G);return np.where(f&(n[q]<48),p,q)
ROOM=(np.arange(len(town.CEN))>=145)&(np.arange(len(town.CEN))<len(town.C['cen']))
limit=lambda room,small:np.where(small,np.where(room,34.,99.),np.where(room,48.,town.FAR+14.)).astype(np.float32)              # from how far something is worth showing: shop windows let nothing through beyond 44 m
class Tw(c.Structure):_fields_=[('nx',c.c_int),('nz',c.c_int),('x0',c.c_float),('z0',c.c_float),('strip',c.c_void_p),('shift',c.c_void_p),('owner',c.c_void_p),('piece',c.c_void_p),('N',c.c_void_p),('clear',c.c_void_p),('inst',c.c_void_p),('npiece',c.c_int),('lim',c.c_void_p),('tm',c.c_void_p),('nf',c.c_int)]
v_=lambda a:a.ctypes.data_as(c.c_void_p)
def rays(piece,lim,inst,nf):
    """The town for sight.c, with these pieces."""
    here=os.path.dirname(os.path.abspath(__file__));so=os.path.join(tempfile.gettempdir(),f'sight_{os.getpid()}.so');subprocess.run(['gcc','-O3','-march=native','-ffast-math','-shared','-fPIC','-o',so,here+'/sight.c','-lm'],check=True);l=c.CDLL(so);os.unlink(so)
    P=town.P0.astype(np.float32).copy(order='C');l.init(len(P),v_(P));strip=np.full(1200,-1,np.int32);shift=np.zeros((1200,3),np.float32)
    for (i,j),(k,s,lv,_) in T.TILES.items():strip[i*30+j]=town.code(k,s);shift[i*30+j]=town.shift((i,j))
    m,t=town.C['s_mat'],town.C['s_tint'];clear=((town.SHOP)*2+(m==14)).astype(np.uint8);pc=piece.astype(np.int32);nn=N.copy(order='C');nn[TREE]=0
    keep=[P,strip,shift,OWNER[town.PART],pc,nn,clear,inst,lim];return l,Tw(40,30,T.X0,T.Z0,*[a.ctypes.data for a in keep[1:8]],inst.shape[1],lim.ctypes.data,None,nf),keep
OWNER=np.array([-1 if i>=len(town.C['cen']) else town.code(*town.intile(x,z)) for i,(x,_,z) in enumerate(town.CEN)],np.int32)
# --- pieces: faces of one part that are seen from the same places. All that can be seen of a piece from a square is drawn, seen or not: the better they fit together, the less there is to draw.
ENTITY=25;MOSTF=8                                                               # what one more piece costs, in faces; and how many faces there are at most in the grains they are put together from (more in big parts)
def look(a):
    """The faces that can be seen from one cell, as numbers tile*faces+face."""
    k,band=a;i,j=divmod(k,120);cx,cz=T.X0+16*i+8,T.Z0+16*j+8;l,w,keep=K['rays'];nf=len(N);tm=np.full(1200,-1,np.int32);F=[];TI=[];n=0;lv=level(cx,cz);lv=float(T.height(cx,cz)) if lv is None else lv
    for t in range(1200):
        a_,b_=T.X0+t//30*64,T.Z0+t%30*64
        if keep[1][t]<0 or np.hypot(max(a_-cx,0,cx-a_-64),max(b_-cz,0,cz-b_-64))>town.FAR+22:continue
        f=K['strip'][keep[1][t]];m=K['mid'][f]+keep[2][t,[0,2]];f=f[np.hypot(m[:,0]-cx,m[:,1]-cz)<K['lim'][f]+8];tm[t]=n;n+=1;F.append(f);TI.append(np.full(len(f),t,np.int32))
    if not sum(map(len,F)):return np.zeros(0,int)
    F,TI=np.concatenate(F),np.concatenate(TI);w.tm=tm.ctypes.data;seen=np.zeros(n*nf,np.uint8);y0,y1=BANDS[band];_,g=np.unique(TI.astype(int)*len(keep[8])+keep[4][F],return_inverse=True);g=g.ravel().astype(np.int32)
    l.faces(c.byref(w),c.c_float(cx),c.c_float(cz),c.c_float(13.),c.c_float(lv+y0),c.c_float(lv+y1),150,len(F),v_(TI),v_(F),v_(g),int(g.max())+1,4,14,c.c_float(town.FAR+14.),v_(seen),k*4+band+1);s=seen[tm[TI].astype(int)*nf+F]>0;return TI[s].astype(int)*nf+F[s]
def fit(q,row,view,views):
    """Puts faces q together; row and view: which of them are seen from where. Two groups become one when that costs less than drawing both where only one is seen. Returns a number for each."""
    S=np.zeros((len(q),views),bool);S[row,view]=True;x=np.c_[town.P0[q].mean(1),N[q]*2.];st=[np.arange(len(q))];o=[]
    while st:
        a=st.pop();w=np.ptp(x[a],0);i=int(np.argmax(w))
        if len(a)<=max(MOSTF,len(q)//300) and w[3:].max()<1.2:o.append(a);continue
        r=np.argsort(x[a,i],kind='stable');st+=[a[r[:len(a)//2]],a[r[len(a)//2:]]]
    n=np.array([len(a) for a in o],np.float32);B=np.stack([S[a].any(0) for a in o]).astype(np.float32);I=B@B.T;u=I.diagonal().copy();m=len(o);to=np.arange(m)
    cost=lambda i:(n[i]+n+ENTITY)*(u[i]+u-I[i])-(n[i]+ENTITY)*u[i]-(n+ENTITY)*u
    D=np.stack([cost(i) for i in range(m)]);D[np.arange(m),np.arange(m)]=np.inf
    while True:
        i,j=divmod(int(D.argmin()),m)
        if not D[i,j]<=0:break
        n[i]+=n[j];B[i]=np.maximum(B[i],B[j]);to[to==j]=i;I[i]=B@B[i];I[:,i]=I[i];u[i]=I[i,i];dead=~np.isfinite(D[i]);dead[i]=False;d=cost(i);d[dead]=np.inf;d[[i,j]]=np.inf;D[i]=d;D[:,i]=d;D[j]=np.inf;D[:,j]=np.inf
    p=np.empty(len(q),int)
    for a,k in zip(o,to):p[a]=k
    return np.unique(p,return_inverse=True)[1].ravel()
def share(f,jobs,n=7):
    """[f(*j) for j in jobs], worked out by n processes; every one of them takes the next job and leaves its results in a file."""
    m=get_context('fork');at=m.Value('i',0);d=tempfile.mkdtemp()
    def work(w):
        o={}
        while True:
            with at.get_lock():i=at.value;at.value+=1
            if i>=len(jobs):break
            o[str(i)]=f(*jobs[i])
        np.savez(f'{d}/{w}.npz',**o)
    P=[m.Process(target=work,args=(w,)) for w in range(n)];[p.start() for p in P];[p.join() for p in P];assert not any(p.exitcode for p in P),'a helper has failed'
    o={}
    for w in range(n):o.update(np.load(f'{d}/{w}.npz'))
    shutil.rmtree(d);return [o[str(i)] for i in range(len(jobs))]
def groups():
    """Piece of every face, part of every piece and whether it is small things. Kept in work/parts.npz: only parts in which a face has changed are put together again."""
    b=first();small=b%G>4;f=town.W/'parts.npz';here=os.path.dirname(os.path.abspath(__file__));k=town.PART*2+small;Q=[q for q in np.split(np.argsort(k,kind='stable'),np.cumsum(np.bincount(k))[:-1]) if len(q)]
    rule=hashlib.sha1(repr((ENTITY,MOSTF,town.FAR)).encode()+open(os.path.join(here,'sight.c'),'rb').read().split(b'// one cell')[0]+''.join(map(inspect.getsource,(look,fit,first))).encode()).digest();raw=[np.ascontiguousarray(a) for a in(town.P0,N,b)];keys=[hashlib.sha1(rule+b''.join(a[q].tobytes() for a in raw)+repr(int(k[q[0]])).encode()).hexdigest() for q in Q]
    z=np.load(f) if f.exists() else {};old={h:g for h,g in zip(z['keys'].tolist(),np.split(z['group'],np.cumsum(z['many'])[:-1]))} if 'keys' in z else {}
    def whole(G_):
        piece=np.zeros(len(N),int);own=[];sm=[]
        for q,g in zip(Q,G_):piece[q]=len(own)+g;n=int(g.max())+1;own+=[int(k[q[0]])//2]*n;sm+=[bool(k[q[0]]%2)]*n
        return piece,np.array(own),np.array(sm)
    new=[i for i,h in enumerate(keys) if h not in old]
    if not new:return whole([old[h] for h in keys])
    if __name__!='__main__':subprocess.run([sys.executable,'-W','ignore',__file__,'pieces'],check=True,env={**os.environ,'OMP_NUM_THREADS':'1'});return groups()      # helpers cannot be started in the middle of an import
    t0=time.time();lim=limit(np.repeat(ROOM,G),np.arange(len(town.CEN)*G)%G>4);K['rays']=rays(b,lim,np.zeros((1200,1),np.int32),len(N));o=OWNER[town.PART];K.update(strip=[np.nonzero(o==k)[0].astype(np.int32) for k in range(10)],mid=town.P0.mean(1)[:,[0,2]],lim=lim[b])
    r=np.random.default_rng(3);C=cells();inside=[(i*4+a)*120+j*4+b_ for i,j in T.TILES for a in range(4) for b_ in range(4)];out=sorted(set(C)-set(inside));V=[(int(k),b_) for l,b_,n in((inside,0,420),(out,0,20),(inside,1,90),(inside,2,40),(C,3,15)) for k in r.choice(l,min(n,len(l)),False)]
    if len(new)<len(Q):                                                          # from round the changed parts only
        parts={int(k[Q[i][0]])//2 for i in new};at=[np.array(town.CEN[p])+town.shift(t) for p in parts for t,(a,s_,_,_) in T.TILES.items() if OWNER[p]==town.code(a,s_)]
        if at and all(OWNER[p]>=0 for p in parts):at=np.array(at)[:,[0,2]];V=[(q,b_) for q,b_ in V if np.hypot(T.X0+16*(q//120)+8-at[:,0],T.Z0+16*(q%120)+8-at[:,1]).min()<90]
    print(f'  pieces: {len(new)} of {len(Q)} parts have changed, looking from {len(V)} places',flush=True)
    S=share(look,[(v,) for v in V])
    nf=len(N);col=np.concatenate([np.full(len(s),i) for i,s in enumerate(S)])*1200+np.concatenate(S)//nf;fa=np.concatenate(S)%nf;o=np.argsort(fa,kind='stable');fa,col=fa[o],col[o];J=[]
    for i in new:q=Q[i];a,e=np.searchsorted(fa,q),np.searchsorted(fa,q,'right');u,c_=np.unique(np.concatenate([col[x:y] for x,y in zip(a,e)]),return_inverse=True);J.append((i,(q,np.repeat(np.arange(len(q)),e-a),c_.ravel(),max(len(u),1))))
    J.sort(key=lambda q:-len(q[1][0]))
    for (i,_),g in zip(J,share(fit,[q for _,q in J])):old[keys[i]]=g
    G_=[old[h] for h in keys];K.clear();o=whole(G_);print(f'  pieces: {len(o[1])} in {time.time()-t0:.0f} s',flush=True);np.savez_compressed(f,keys=keys,many=[len(g) for g in G_],group=np.concatenate(G_));return o
BANDS=((.25,4.6),(3.6,11.5),(10.,29.),(27.,97.));MOST=420;BUDGET=32000;FEW=30;POINTS,RAYS=200,300
def level(cx,cz):
    t=T.TILES.get((int((cx-T.X0)//64),int((cz-T.Z0)//64)));return None if t is None else t[2]
def cells():
    s=set()
    for i,j in T.TILES:
        for a in range(-7,11):
            for b in range(-7,11):
                x,z=i*4+a,j*4+b
                if 0<=x<160 and 0<=z<120:s.add(x*120+z)
    return sorted(s)
K={}
PIECE,OWN,SMALL=groups();LIM=limit(ROOM[OWN],SMALL)
def world():
    """Every piece in every place: (tile or -1, piece, x y z added)."""
    inst=np.full((40*30,len(OWN)),-1,np.int32);L=[]
    for (i,j),(k,s,lv,sh) in T.TILES.items():
        for p in np.nonzero((OWNER[OWN]==town.code(k,s))&(OWN!=144))[0].tolist():inst[i*30+j,p]=len(L);L.append((i*30+j,p,*town.shift((i,j))))
    return inst,L
def setup():
    inst,L=world();l,w,keep=rays(PIECE,LIM,inst,len(L));pc=keep[4];order=np.argsort(pc,kind='stable').astype(np.int32);first=np.searchsorted(pc[order],np.arange(len(OWN))).astype(np.int32);cnt=np.bincount(pc,minlength=len(OWN)).astype(np.int32)
    A=np.array([(town.CEN[OWN[p]][0]+dx,town.CEN[OWN[p]][2]+dz,p,dx,dy,dz,ROOM[OWN[p]]) for t,p,dx,dy,dz in L],float)
    K.update(H=loose(),l=l,w=w,keep=keep,order=order,first=first,cnt=cnt,A=A,sq=((A[:,0]-T.X0)//16).astype(int)*120+((A[:,1]-T.Z0)//16).astype(int),L=L)
Q=np.load(town.W/'props.npz');NF=np.array([len(Q[t[1]+'_c'])+10 for t in town.THINGS])
PLAIN=[n for n in town.PN if n in {*town.CARS,*(t[1] for t in town.THINGS)} and len(Q[n+'_c'])-len(Q[n+'__c'])>=48]                    # things with a simpler model (p_ and _ behind the name) for 40 m and more
def loose():
    """Loose things that stand in the town: number, box, how far they are shown."""
    o=[];n=len(town.C['cen']);LO=np.full((len(town.CEN),3),1e9);HI=-LO;np.minimum.at(LO,town.PART,town.P0.min(1));np.maximum.at(HI,town.PART,town.P0.max(1));LO,HI=LO[145:n],HI[145:n]
    for h,((i,j),n,p,x,y,z,t) in enumerate(town.THINGS):
        if (i,j) not in T.TILES:continue
        a,b,c_=town.HULL[n][:3];r=np.hypot(a,c_)*.8;q=np.array([x,y+b,z])-town.shift((i,j));indoor=((q>LO-.3)&(q<HI+.3)).all(1).any();big=n in town.CARS+('moto','scooter','boat');o.append((h,x-r,y+.05,z-r,x+r,y+2*b,z+r,town.FAR+3. if big else 46. if indoor else 90. if max(a,b,c_)>.45 else 52.))
    return np.array(o)
def one(a):
    k,band=a;i,j=divmod(k,120);cx,cz=T.X0+16*i+8,T.Z0+16*j+8;A=K['A'];q,r=K['sq']//120-i,K['sq']%120-j;d2=q*q+r*r;C=np.nonzero(np.where(A[:,6]>0,d2<=14,d2<=((town.FAR+8)/16+.8)**2))[0].astype(np.int32)
    if not len(C):return k,band,C,C
    lv=level(cx,cz)
    if lv is None:lv=float(T.height(cx,cz))
    y0,y1=BANDS[band];p=A[C,2].astype(int);seen=np.zeros(len(A)+8,np.uint8);f0,fn,sh=K['first'][p],K['cnt'][p],A[C,3:6].astype(np.float32).copy(order='C');v=v_
    H=K['H'];d=np.hypot((H[:,1]+H[:,4])/2-cx,(H[:,3]+H[:,6])/2-cz);h=np.nonzero(d<H[:,7]+10)[0];B=H[h,1:8].astype(np.float32).copy(order='C');sb=np.zeros(len(h)+1,np.uint8)
    g=np.unique(OWN[p]*1200+np.array([K['L'][c][0] for c in C]),return_inverse=True)[1].ravel().astype(np.int32)      # pieces of the same part in the same place
    n=K['l'].cell(c.byref(K['w']),c.c_float(cx),c.c_float(cz),c.c_float(13.),c.c_float(lv+y0),c.c_float(lv+y1),POINTS,RAYS,len(C),v(C),v(f0),v(fn),v(sh),v(K["order"]),600,c.c_float(town.FAR+14.),v(seen),k*4+band+1,len(h),v(B),v(sb),v(g),int(g.max())+1,FEW)
    big=H[h,7]>60;h=h[(sb[:len(h)]>0)|big&(d[h]<40)];h=h[np.argsort(d[h]*np.where(H[h,7]>60,.2,1.))][:MOST];h=h[np.cumsum(NF[H[h,0].astype(int)])<BUDGET];C=C[seen[C]>0] if n else C;C=C[np.argsort(np.hypot(A[C,0]-cx,A[C,1]-cz),kind='stable')];return k,band,C,H[h,0].astype(np.int32)   # near ones first: they hide the others
def apart(k,s,h):
    """What one sees from a square, in two lists: what the light picture (/trigger lite) shows as well, and the rest. There the far town begins at town.NEARBY, and small things are shown only from close by."""
    global NEARS
    i,j=divmod(k,120);cx,cz=T.X0+16*i+8,T.Z0+16*j+8
    if NEARS is None:_,L=world();NEARS=np.array([(town.CEN[OWN[p]][0]+dx,town.CEN[OWN[p]][2]+dz,SMALL[p]) for t,p,dx,dy,dz in L]),{int(q[0]):((q[1]+q[4])/2,(q[3]+q[6])/2,q[7]>60 and q[7]<town.FAR+4 and town.THINGS[int(q[0])][1] in town.CARS) for q in loose()}
    A,H=NEARS;d=np.hypot(A[s,0]-cx,A[s,1]-cz);a=d<=np.where(A[s,2]>0,24.,town.NEARBY+15.);e=np.array([np.hypot(H[q][0]-cx,H[q][1]-cz) for q in h.tolist()]);b=e<=np.array([town.NEARBY if H[q][2] else 30. for q in h.tolist()]);h=h+np.where(e>AFAR+11.4,200000,100000);return [*s[a],*h[b]],[*s[~a],*h[~b]]
NEARS=None;AFAR=40.                                                         # from here on things have their simpler model (PLAIN); 11.4: from the middle of a square to its corner
R1,R2=[np.random.default_rng(k).integers(1,2**63,40,dtype=np.uint64)|np.uint64(1) for k in(1,2)]
def mix(*v):
    """One 64-bit number for every row of whole numbers."""
    h=np.uint64(0)
    for a,k in zip(v,R1):h=h+np.asarray(a).astype(np.int64).astype(np.uint64)*k
    h=h^(h>>np.uint64(31));h=h*R2[0];return h^(h>>np.uint64(29))
def names(h):
    """The same thing twice in the same place still gets two numbers."""
    o=np.argsort(h,kind='stable');q=h[o];new=np.r_[True,q[1:]!=q[:-1]];n=np.arange(len(h));rank=np.empty(len(h),int);rank[o]=n-np.maximum.accumulate(np.where(new,n,0));return h+rank.astype(np.uint64)*R2[1]
REACH=11                                                                        # squares: the longest ray, the size of a square and one to spare
def state(J):
    """Numbers that stay the same as long as nothing changes: of every piece in its place, of every loose thing and of everything that matters to each view."""
    bits=lambda a:np.ascontiguousarray(a,np.float32).reshape(len(a),-1).view(np.int32)
    P=town.P0;m,t=town.C['s_mat'],town.C['s_tint'];clear=(town.SHOP)*2+(m==14);f=mix(*bits(P).T,*bits(np.where(TREE[:,None],0,N)).T,clear);n=len(OWN);w=np.zeros(n,np.uint64);np.add.at(w,PIECE,f)
    lo=np.full((n,3),1e9);hi=-lo;np.minimum.at(lo,PIECE,P.min(1));np.maximum.at(hi,PIECE,P.max(1));_,L=world();A=np.array(L,float);p=A[:,1].astype(int);sh=np.round(A[:,2:]*1000)
    a=names(mix(w[p].view(np.int64),A[:,0],*sh.T,LIM[p]*100,np.round(town.CEN[OWN[p]]*1000)[:,0],np.round(town.CEN[OWN[p]]*1000)[:,2]));H=loose();kind=np.array([x[1] for x in town.THINGS]);_,kn=np.unique(kind,return_inverse=True);kn=np.array([int(hashlib.sha1(x.encode()).hexdigest()[:12],16) for x in np.unique(kind)])[kn.ravel()]
    b=np.zeros(len(town.THINGS),np.uint64);q=H[:,0].astype(int);b[q]=mix(kn[q],NF[q],*np.round(H[:,1:]*1000).T);b[q]=names(b[q]);sq=np.zeros((160,120),np.uint64)
    def spread(h,x0,z0,x1,z1):
        c=[np.clip(np.floor((v-o)/16).astype(int),0,k) for v,o,k in((x0,T.X0,159),(z0,T.Z0,119),(x1,T.X0,159),(z1,T.Z0,119))]
        for k,i0,j0,i1,j1 in zip(h,*c):sq[i0:i1+1,j0:j1+1]+=k
    spread(a,lo[p,0]+A[:,2],lo[p,2]+A[:,4],hi[p,0]+A[:,2],hi[p,2]+A[:,4]);x,z=(H[:,1]+H[:,4])/2,(H[:,3]+H[:,6])/2;spread(b[q],x,z,x,z)
    big=np.zeros((160+2*REACH,120+2*REACH),np.uint64);big[REACH:-REACH,REACH:-REACH]=sq;c=np.zeros((160,120),np.uint64)
    for i in range(-REACH,REACH+1):
        for j in range(-REACH,REACH+1):
            if i*i+j*j<=REACH*REACH:c+=big[REACH+i:REACH+i+160,REACH+j:REACH+j+120]
    k=np.array([k for k,_ in J]);x,z=T.X0+16*(k//120)+8,T.Z0+16*(k%120)+8;lv=np.array([float(T.height(u,v)) if level(u,v) is None else level(u,v) for u,v in zip(x.tolist(),z.tolist())])
    here=os.path.dirname(os.path.abspath(__file__));rule=int(hashlib.sha1(open(os.path.join(here,'sight.c'),'rb').read().split(b'// what has changed')[0]+''.join(map(inspect.getsource,(one,setup,rays,loose))).encode()+repr((BANDS,MOST,BUDGET,FEW,POINTS,RAYS,town.FAR,T.X0,T.Z0)).encode()).hexdigest()[:12],16)
    return a,b,mix(c[k//120,k%120].view(np.int64),k,[b_ for _,b_ in J],np.round(lv*1000),np.full(len(k),rule)),mix(k,[b_ for _,b_ in J],np.round(lv*1000),np.full(len(k),rule))
def marks():
    """A number for every face: where it is, which way it looks, whether one sees through it."""
    bits=lambda a:np.ascontiguousarray(a,np.float32).reshape(len(a),-1).view(np.int32)
    return mix(*bits(town.P0).T,*bits(np.where(TREE[:,None],0,N)).T,town.SHOP*2+(town.C['s_mat']==14))
def places(P,own):
    """Where faces of the source town stand: rows (face, tile). What belongs to no part (own<0) stands where it lies in the tile."""
    o=[];m=P.mean(1)
    for t in T.TILES:
        k,s_,_,_=T.TILES[t];sh=town.shift(t);x0,z0=town.tx(t[0]),town.tz(t[1]);q=(own==town.code(k,s_))|(own<0)&(np.abs(m[:,0]+sh[0]-x0-32)<33)&(np.abs(m[:,2]+sh[2]-z0-32)<33);f=np.flatnonzero(q);o.append(np.c_[f,np.full(len(f),t[0]*30+t[1])])
    return np.concatenate(o)
def fresh(a):
    """What has changed, seen from a square: whether a face that is gone could be seen from there, and which new pieces are to be seen now. The town is looked at without the new faces, so nothing is missed."""
    k,band=a;i,j=divmod(k,120);cx,cz=T.X0+16*i+8,T.Z0+16*j+8;q,far_,gone,to=K['fresh'];n=np.flatnonzero(np.hypot(np.clip(cx,q[...,0].min(1),q[...,0].max(1))-cx,np.clip(cz,q[...,2].min(1),q[...,2].max(1))-cz)<far_+12.)
    if not len(n):return a,False,to[:0]
    lv=level(cx,cz)
    if lv is None:lv=float(T.height(cx,cz))
    y0,y1=BANDS[band];n=n[np.argsort(~gone[n],kind='stable')];g=int(gone[n].sum());p=q[n].copy(order='C');f=far_[n].copy(order='C')
    for b,e in((0,g),(g,len(n))):
        if e==b:continue
        out=np.zeros(e-b,np.uint8);r=p[b:e].copy(order='C');d=f[b:e].copy(order='C');w=K['l'].open_(c.byref(K['w']),c.c_float(cx),c.c_float(cz),c.c_float(13.),c.c_float(lv+y0),c.c_float(lv+y1),POINTS,c.c_float(town.FAR+14.),e-b,v_(r),v_(d),max(60,min(600,4000//(e-b))),v_(out),k*4+band+1)
        if not w:return a,True,to[:0]
        if e==g and out.any():return a,True,to[:0]
    return a,False,np.unique(to[n[g:]][out>0]) if g<len(n) else to[:0]
def changes(z,a):
    """Faces that are gone or new since sight.npz was written, and what has become of each piece in its place; None if that is not known."""
    f=town.W/'keep/sight.npz'
    if not f.exists():return None
    o=np.load(f);tiles=repr(sorted(T.TILES.items()))
    if o['a'].shape!=z['a'].shape or (o['a']!=z['a']).any() or str(o['tiles'])!=tiles:return None
    o={n:o[n] for n in o.files};f=marks();own=OWNER[town.PART];gone=np.flatnonzero(~np.isin(o['f'],f));new=np.flatnonzero(~np.isin(f,o['f']));inst,L=world()
    if len(gone)+len(new)>6000:return None
    A,B=places(o['P'][gone],o['own'][gone]),places(town.P0[new],own[new]);sh=np.zeros((1200,3))
    for t in T.TILES:sh[t[0]*30+t[1]]=town.shift(t)
    to=inst[B[:,1],PIECE[new[B[:,0]]]] if len(B) else np.zeros(0,int);q=np.concatenate([o['P'][gone[A[:,0]]]+sh[A[:,1]][:,None],town.P0[new[B[:,0]]]+sh[B[:,1]][:,None]]).astype(np.float32);reach=np.r_[np.full(len(A),town.FAR+14.),LIM[PIECE[new[B[:,0]]]]].astype(np.float32)
    order=np.argsort(f);at=order[np.minimum(np.searchsorted(f[order],o['f']),len(f)-1)];still=np.where(f[at]==o['f'],at,-1);have=dict(zip(a.tolist(),range(len(a))));turn={}
    def now(i):                                                                # what an old piece in its place is today: itself, or the pieces that hold its faces
        if i not in turn:
            n=have.get(int(o['a'][i]))
            if n is None:t,p=o['at'][i];h=still[o['piece']==p];u=inst[t,np.unique(PIECE[h[h>=0]])] if (h>=0).any() else np.zeros(0,int);turn[i]=u[u>=0]
            else:turn[i]=np.array([n])
        return turn[i]
    clear=np.isin(np.arange(len(N)),new);print(f'  views: {len(gone)} faces are gone, {len(new)} are new',flush=True);return (q,reach,np.r_[np.ones(len(A),bool),np.zeros(len(B),bool)],np.r_[np.full(len(A),-1),to]),now,clear
def lists():
    """{(square, band): (pieces, loose things)}. Kept in work/sight.npz; only views with something new round them are worked out again (all of them: about four minutes)."""
    f=town.W/'sight.npz';inside={(i*4+a)*120+j*4+b for i,j in T.TILES for a in range(4) for b in range(4)};J=[(k,b) for k in cells() for b in range(4) if b!=1 or k in inside];a,b,now,same=state(J);keep={};may={};new=None
    if f.exists():
        z=np.load(f)
        if 'now' in z.files:
            at=lambda new,old:(lambda o,i:np.where(new[o[i]]==old,o[i],-1))(*(lambda o:(o,np.minimum(np.searchsorted(new[o],old),len(new)-1)))(np.argsort(new)))
            k,s,h=z['k'],at(a,z['a'])[z['s']].astype(np.int32),at(b,z['b'])[z['h']].astype(np.int32);u,v=np.r_[0,np.cumsum(k[:,2])],np.r_[0,np.cumsum(k[:,3])];keep={(int(q[0]),int(q[1]),n):(s[u[i]:u[i+1]],h[v[i]:v[i+1]]) for i,(q,n) in enumerate(zip(k,z['now'].tolist()))}
            keep={q:v for q,v in keep.items() if not((v[0]<0).any() or (v[1]<0).any())}
            # Something has changed near a view: new faces only hide others, so they are added where they can be seen. All has to be looked at again only where a face that is gone could be seen.
            if 'same' in z.files and np.array_equal(np.sort(z['b']),np.sort(b)) and (new:=changes(z,a)):
                w=dict(zip(J,same.tolist()));was=z['s'];may={(int(q[0]),int(q[1])):(was[u[i]:u[i+1]],h[v[i]:v[i+1]]) for i,(q,n) in enumerate(zip(k,z['same'].tolist())) if w.get((int(q[0]),int(q[1])))==n}
    todo=[q for q,n in zip(J,now.tolist()) if (*q,n) not in keep];o={};o_=len(todo)
    if todo:
        setup();print(f'  views: {len(todo)} of {len(J)} have something new round them',flush=True);K_=[q for q in todo if q in may]
        if K_:
            K['fresh'],turn,hide=new;was=K['w'].clear;soft=np.where(hide,1,K['keep'][6]).astype(np.uint8);K['w'].clear=soft.ctypes.data;A=K['A']
            with get_context('fork').Pool(7) as p:
                for q,again,more in p.imap_unordered(fresh,K_,chunksize=16):
                    if again:continue
                    s=np.unique(np.concatenate([more[more>=0],*[turn(int(i)) for i in may[q][0]]]).astype(np.int32));x,z_=T.X0+16*(q[0]//120)+8,T.Z0+16*(q[0]%120)+8;o[q]=s[np.argsort(np.hypot(A[s,0]-x,A[s,1]-z_),kind='stable')],may[q][1]
            K['w'].clear=was;todo=[q for q in todo if q not in o];print(f'  views: {len(todo)} to work out',flush=True)
        t0=t1=time.time()
        with get_context('fork').Pool(7) as p:
            for i,(k,band,s,h) in enumerate(p.imap_unordered(one,todo,chunksize=4),1):
                o[k,band]=s,h
                if time.time()-t1>5:t1=time.time();print(f'  views: {i}/{len(todo)}, about {(t1-t0)/i*(len(todo)-i):.0f} s left',flush=True)
    o={q:o[q] if q in o else keep[(*q,n)] for q,n in zip(J,now.tolist())}
    if o_ or len(keep)!=len(J) or 'same' not in z.files:np.savez_compressed(f,now=now,same=same,a=a,b=b,k=np.array([(*q,len(s),len(h)) for q,(s,h) in o.items()]),s=np.concatenate([s for s,_ in o.values()]),h=np.concatenate([h for _,h in o.values()]))
    g=town.W/'keep/sight.npz'
    if o_ or not g.exists():_,L=world();g.parent.mkdir(exist_ok=True);np.savez(g,a=a,f=marks(),P=town.P0.astype(np.float32),own=OWNER[town.PART],piece=PIECE,at=np.array([t[:2] for t in L]),tiles=repr(sorted(T.TILES.items())))
    return o
if __name__=='__main__' and 'pieces' not in sys.argv:
    if 'try' in sys.argv:
        setup();A=K['A'];cnt=K['cnt'][A[:,2].astype(int)]
        for x,z in((-60,-7),(16,6),(27,-15),(0,41),(-60,41)):
            k=int((x-T.X0)//16)*120+int((z-T.Z0)//16);t=time.time();_,_,s,l=one((k,0));_,_,h,_=one((k,1));print((x,z),'seen',len(s),cnt[s].sum(),'rooms',cnt[s][A[s,6]>0].sum(),'things',len(l),'upstairs',len(h),cnt[h].sum(),round(time.time()-t,2),'s')
    else:t=time.time();l=lists();print(len(l),'lists',sum(len(a)+len(b) for a,b in l.values()),'numbers',round(time.time()-t),'s')
