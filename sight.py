"""Works out which pieces of the town can be seen from every square of 16 m, so that the game only ever draws those. Kept in city/work/sight.npz."""
import ctypes as c,numpy as np,subprocess,os,hashlib,tempfile,time,inspect
from multiprocessing import get_context
import town
T=town.T;G=10;NEAR=[(i,j) for i in range(-7,8) for j in range(-7,8) if i*i+j*j<=45];INNER=[(i,j) for i in range(-3,4) for j in range(-3,4) if i*i+j*j<=9]
N=town.C['s_N'][:,0].astype(np.float32) if town.C['s_N'].ndim==3 else town.C['s_N'].astype(np.float32)
# trees belong together: their leaves carry normals of the whole crown and say nothing about which side is seen
TREE=(town.C['s_mat']==14)|(town.C['s_mat']==5)&(np.abs(town.C['s_tint']-town.BARK).max(1)<.02)
# a piece: the faces of one part that look the same way (+z, -z, +x, -x, the rest); small ones go with the rest
def groups():
    g=np.full(len(N),4);g[N[:,2]>.6]=0;g[N[:,2]<-.6]=1;g[N[:,0]>.6]=2;g[N[:,0]<-.6]=3;g[TREE]=4;p=town.PART*G+g;n=np.bincount(p,minlength=len(town.CEN)*G)
    small=n<48;p=np.where(small[p],town.PART*G+4,p)
    # goods on the shelves, other little things and narrow edges are pieces of their own, shown only from close by
    P=town.P0;e=(P.max(1)-P.min(1)).max(1);wide=np.linalg.norm(np.cross(P[:,2]-P[:,0],P[:,3]-P[:,1]),axis=1)/2/np.maximum(e,1e-6);thin=(wide<.065)&(e<3.2);room=(town.PART>=145)&(town.PART<len(town.C['cen']));f=np.where(room,e<.4,(e<.25)|thin&~TREE);q=np.where(f,p+5,p);n=np.bincount(q,minlength=len(town.CEN)*G);return np.where(f&(n[q]<48),p,q)
_n=np.arange(len(town.CEN)*G);_room=(_n//G>=145)&(_n//G<len(town.C['cen']))
LIM=np.where(_n%G<5,np.where(_room,48.,town.FAR+14.),np.where(_room,34.,99.)).astype(np.float32)              # from how far a piece is worth showing: shop windows let nothing through beyond 44 m
PIECE=groups()
def world():
    """Every piece in every place: (tile or -1, part, group, x y z added)."""
    n=np.bincount(PIECE,minlength=len(town.CEN)*G);inst=np.full((40*30,len(n)),-1,np.int32);L=[]
    for (i,j),(k,s,lv,sh) in T.TILES.items():
        for p in np.nonzero(n)[0]:
            part=p//G;x,_,z=town.CEN[part]
            if part>=len(town.C['cen']) or part==144 or town.intile(x,z)!=(k,s):continue
            inst[i*30+j,p]=len(L);L.append((i*30+j,part,p%G,*town.shift((i,j))))
    return inst,L
class Tw(c.Structure):_fields_=[('nx',c.c_int),('nz',c.c_int),('x0',c.c_float),('z0',c.c_float),('strip',c.c_void_p),('shift',c.c_void_p),('owner',c.c_void_p),('piece',c.c_void_p),('N',c.c_void_p),('clear',c.c_void_p),('inst',c.c_void_p),('npiece',c.c_int),('lim',c.c_void_p)]
K={}
def setup():
    here=os.path.dirname(os.path.abspath(__file__));so=os.path.join(tempfile.gettempdir(),f'sight_{os.getuid()}.so');subprocess.run(['gcc','-O3','-march=native','-ffast-math','-shared','-fPIC','-o',so,here+'/sight.c','-lm'],check=True);l=c.CDLL(so)
    P=town.P0.astype(np.float32).copy(order='C');l.init(len(P),P.ctypes.data_as(c.c_void_p));inst,L=world();code=lambda k,s:town.code(k,s)
    strip=np.full(1200,-1,np.int32);shift=np.zeros((1200,3),np.float32)
    for (i,j),(k,s,lv,_) in T.TILES.items():strip[i*30+j]=code(k,s);shift[i*30+j]=town.shift((i,j))
    own=np.array([-1 if i>=len(town.C['cen']) else code(*town.intile(x,z)) for i,(x,_,z) in enumerate(town.CEN)],np.int32)[town.PART]
    m,t=town.C['s_mat'],town.C['s_tint'];clear=(((m==17)&(np.abs(t-[1,1,.9]).max(1)<.02))*2+(m==14)).astype(np.uint8);pc=PIECE.astype(np.int32);nn=N.copy(order='C');nn[TREE]=0
    keep=[P,strip,shift,own,pc,nn,clear,inst];w=Tw(40,30,T.X0,T.Z0,*[a.ctypes.data for a in(strip,shift,own,pc,nn,clear,inst)],inst.shape[1],LIM.ctypes.data)
    order=np.argsort(pc,kind='stable').astype(np.int32);first=np.searchsorted(pc[order],np.arange(inst.shape[1])).astype(np.int32);cnt=np.bincount(pc,minlength=inst.shape[1]).astype(np.int32)
    A=np.array([(town.CEN[p][0]+dx,town.CEN[p][2]+dz,p*G+g,dx,dy,dz,145<=p<len(town.C['cen'])) for t,p,g,dx,dy,dz in L],float)
    K.update(H=loose(),l=l,w=w,keep=keep,order=order,first=first,cnt=cnt,A=A,sq=((A[:,0]-T.X0)//16).astype(int)*120+((A[:,1]-T.Z0)//16).astype(int),L=L)
BANDS=((.25,4.6),(3.6,11.5),(10.,29.),(27.,97.));MOST=420;BUDGET=32000
Q=np.load(town.W/'props.npz');NF=np.array([len(Q[t[1]+'_c'])+10 for t in town.THINGS])
def level(cx,cz):
    t=T.TILES.get((int((cx-T.X0)//64),int((cz-T.Z0)//64)));return None if t is None else t[2]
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
    y0,y1=BANDS[band];p=A[C,2].astype(int);seen=np.zeros(len(A)+8,np.uint8);f0,fn,sh=K['first'][p],K['cnt'][p],A[C,3:6].astype(np.float32).copy(order='C');v=lambda x:x.ctypes.data_as(c.c_void_p)
    H=K['H'];d=np.hypot((H[:,1]+H[:,4])/2-cx,(H[:,3]+H[:,6])/2-cz);h=np.nonzero(d<H[:,7]+10)[0];B=H[h,1:8].astype(np.float32).copy(order='C');sb=np.zeros(len(h)+1,np.uint8)
    n=K['l'].cell(c.byref(K['w']),c.c_float(cx),c.c_float(cz),c.c_float(13.),c.c_float(lv+y0),c.c_float(lv+y1),200,300,len(C),v(C),v(f0),v(fn),v(sh),v(p.astype(np.int32)),v(K["order"]),600,c.c_float(town.FAR+14.),v(seen),k*4+band+1,len(h),v(B),v(sb))
    big=H[h,7]>60;h=h[(sb[:len(h)]>0)|big&(d[h]<40)];h=h[np.argsort(d[h]*np.where(H[h,7]>60,.2,1.))][:MOST];h=h[np.cumsum(NF[H[h,0].astype(int)])<BUDGET];C=C[seen[C]>0] if n else C;C=C[np.argsort(np.hypot(A[C,0]-cx,A[C,1]-cz),kind='stable')];return k,band,C,H[h,0].astype(np.int32)   # near ones first: they hide the others
def apart(k,s,h):
    """What one sees from a square, in two lists: what the light picture (/trigger lite) shows as well, and the rest. There the far town begins at town.NEARBY, and small things are shown only from close by."""
    global SMALL
    i,j=divmod(k,120);cx,cz=T.X0+16*i+8,T.Z0+16*j+8
    if SMALL is None:_,L=world();SMALL=np.array([(town.CEN[p][0]+dx,town.CEN[p][2]+dz,g>=5) for t,p,g,dx,dy,dz in L]),{int(q[0]):((q[1]+q[4])/2,(q[3]+q[6])/2,q[7]>60 and q[7]<town.FAR+4 and town.THINGS[int(q[0])][1] in town.CARS) for q in loose()}
    A,H=SMALL;d=np.hypot(A[s,0]-cx,A[s,1]-cz);a=d<=np.where(A[s,2]>0,24.,town.NEARBY+15.);b=np.array([np.hypot(H[q][0]-cx,H[q][1]-cz)<=(town.NEARBY if H[q][2] else 30.) for q in h.tolist()],bool);return [*s[a],*(h[b]+100000)],[*s[~a],*(h[~b]+100000)]
SMALL=None
def cells():
    s=set()
    for i,j in T.TILES:
        for a in range(-7,11):
            for b in range(-7,11):
                x,z=i*4+a,j*4+b
                if 0<=x<160 and 0<=z<120:s.add(x*120+z)
    return sorted(s)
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
    P=town.P0;m,t=town.C['s_mat'],town.C['s_tint'];clear=((m==17)&(np.abs(t-[1,1,.9]).max(1)<.02))*2+(m==14);f=mix(*bits(P).T,*bits(np.where(TREE[:,None],0,N)).T,clear);n=len(town.CEN)*G;w=np.zeros(n,np.uint64);np.add.at(w,PIECE,f)
    lo=np.full((n,3),1e9);hi=-lo;np.minimum.at(lo,PIECE,P.min(1));np.maximum.at(hi,PIECE,P.max(1));_,L=world();A=np.array([(t_,p*G+g,x,y,z) for t_,p,g,x,y,z in L],float);p=A[:,1].astype(int);sh=np.round(A[:,2:]*1000)
    a=names(mix(w[p].view(np.int64),A[:,0],*sh.T,LIM[p]*100,np.round(town.CEN[p//G]*1000)[:,0],np.round(town.CEN[p//G]*1000)[:,2]));H=loose();kind=np.array([x[1] for x in town.THINGS]);_,kn=np.unique(kind,return_inverse=True);kn=np.array([int(hashlib.sha1(x.encode()).hexdigest()[:12],16) for x in np.unique(kind)])[kn.ravel()]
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
    here=os.path.dirname(os.path.abspath(__file__));rule=int(hashlib.sha1(open(os.path.join(here,'sight.c'),'rb').read()+''.join(map(inspect.getsource,(one,setup,loose))).encode()+repr((BANDS,MOST,BUDGET,town.FAR,T.X0,T.Z0)).encode()).hexdigest()[:12],16)
    return a,b,mix(c[k//120,k%120].view(np.int64),k,[b_ for _,b_ in J],np.round(lv*1000),np.full(len(k),rule))
def lists():
    """{(square, band): (pieces, loose things)}. Kept in work/sight.npz; only views with something new round them are worked out again (all of them: about four minutes)."""
    f=town.W/'sight.npz';inside={(i*4+a)*120+j*4+b for i,j in T.TILES for a in range(4) for b in range(4)};J=[(k,b) for k in cells() for b in range(4) if b!=1 or k in inside];a,b,now=state(J);keep={}
    if f.exists():
        z=np.load(f)
        if 'now' in z.files:
            at=lambda new,old:(lambda o,i:np.where(new[o[i]]==old,o[i],-1))(*(lambda o:(o,np.minimum(np.searchsorted(new[o],old),len(new)-1)))(np.argsort(new)))
            k,s,h=z['k'],at(a,z['a'])[z['s']].astype(np.int32),at(b,z['b'])[z['h']].astype(np.int32);u,v=np.r_[0,np.cumsum(k[:,2])],np.r_[0,np.cumsum(k[:,3])];keep={(int(q[0]),int(q[1]),n):(s[u[i]:u[i+1]],h[v[i]:v[i+1]]) for i,(q,n) in enumerate(zip(k,z['now'].tolist()))}
            keep={q:v for q,v in keep.items() if not((v[0]<0).any() or (v[1]<0).any())}
    todo=[q for q,n in zip(J,now.tolist()) if (*q,n) not in keep];o={}
    if todo:
        setup();t0=t1=time.time();print(f'  views: {len(todo)} of {len(J)} to work out',flush=True)
        with get_context('fork').Pool(7) as p:
            for i,(k,band,s,h) in enumerate(p.imap_unordered(one,todo,chunksize=4),1):
                o[k,band]=s,h
                if time.time()-t1>5:t1=time.time();print(f'  views: {i}/{len(todo)}, about {(t1-t0)/i*(len(todo)-i):.0f} s left',flush=True)
    o={q:o[q] if q in o else keep[(*q,n)] for q,n in zip(J,now.tolist())}
    if todo or len(keep)!=len(J):np.savez_compressed(f,now=now,a=a,b=b,k=np.array([(*q,len(s),len(h)) for q,(s,h) in o.items()]),s=np.concatenate([s for s,_ in o.values()]),h=np.concatenate([h for _,h in o.values()]))
    return o
if __name__=='__main__':
    import sys
    if 'try' in sys.argv:
        setup();A=K['A'];cnt=K['cnt'][A[:,2].astype(int)]
        for x,z in((-60,-7),(16,6),(27,-15),(0,41),(-60,41)):
            k=int((x-T.X0)//16)*120+int((z-T.Z0)//16);t=time.time();_,_,s,l=one((k,0));_,_,h,_=one((k,1));print((x,z),'seen',len(s),cnt[s].sum(),'rooms',cnt[s][A[s,6]>0].sum(),'things',len(l),'upstairs',len(h),cnt[h].sum(),round(time.time()-t,2),'s')
    else:t=time.time();l=lists();print(len(l),'lists',sum(len(a)+len(b) for a,b in l.values()),'numbers',round(time.time()-t),'s')
