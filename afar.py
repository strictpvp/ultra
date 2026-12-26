"""The far town, the sea and the grass: which parts of them can be seen from every square of 16 m, so that the game draws no others. Kept in city/work/afar.npz."""
import ctypes as c,numpy as np,subprocess,os,hashlib,tempfile,time
from pathlib import Path
import sight,town
import keep
T=town.T;v_=sight.v_;HERE=os.path.dirname(os.path.abspath(__file__))
BITS=10;MOSTF=48;TRIES=100;POINTS=150;LOOKS=12000                                              # parts of a block, faces of a part; rays at each part, places they start from (what the eight squares round it see counts as well)
RINGS=('grass0','grass1','grass2','sea0');REACH=((0,14.),(9.,28.),(18.,56.),(0,69.))   # what goes round with the eye, and from how far to how far it reaches (see mat 19 and 21 in item_v.glsl)
WAYS=8;SEA=((68.,251.),(249.,6100.))                                             # the sea further out: directions, and two rings of each
BLOCK=[];PARTS=[];NEAR=(town.FAR,town.NEARBY)                                    # filled in by divide: middle, width and whether it is in the lighter pipeline; the faces of every part of every block
def divide(P,N,mat,use,light):
    """Faces P (metres) with normals N into parts that look one way, and those into blocks; use: which ones, light: which pipeline."""
    m=P.mean(1);n=N[:,0] if N.ndim==3 else N;turn=n[:,1]<-.99;a=np.abs(n);side=np.where(turn,5,np.where(a[:,1]>.6,4,np.where(a[:,0]>a[:,2],np.where(n[:,0]>0,0,1),np.where(n[:,2]>0,2,3))))
    k=((np.clip((m[:,0]-T.X0)//160,0,15).astype(int)*12+np.clip((m[:,2]-T.Z0)//160,0,11).astype(int))*2+light);BLOCK.clear();PARTS.clear()
    def halves(q,x,done):
        o=[];st=[q]
        while st:
            q=st.pop();w=np.ptp(x[q],0)
            if done(q,w):o.append(q);continue
            r=q[np.argsort(x[q,int(w.argmax())],kind='stable')];st+=[r[len(r)//2:],r[:len(r)//2]]
        return o
    for b in np.unique(k[use]):
        g=[p for u in range(6) for q in[np.nonzero(use&(k==b)&(side==u))[0]] if len(q) for p in halves(q,m,lambda q,w:len(q)<=MOSTF or w.max()<1)];x=np.array([m[p].mean(0) for p in g])*(1,0,1)
        for l in halves(np.arange(len(g)),x,lambda q,w:len(q)<=BITS):
            f=[g[i] for i in l];r=P[np.concatenate(f)].reshape(-1,3);w=np.concatenate(f);wide=np.where(turn[w],(n[w,0]*.5+.5)*8,0).max();lo,hi=r.min(0)-wide,r.max(0)+wide;BLOCK.append(((lo+hi)/2,(hi-lo)[[0,2]].max(),bool(b%2)));PARTS.append(f)
def waters():
    """Where grass and where the sea can show at all, every 2 m: grass on open and level land, the sea wherever a wave can reach."""
    x,z=np.meshgrid(T.X0+2.*np.arange(1280)+1,T.Z0+2.*np.arange(960)+1);tile=np.zeros(x.shape,bool)
    for i,j in T.TILES:tile[j*32:j*32+32,i*32:i*32+32]=True
    h=T.height(x.ravel(),z.ravel()).reshape(x.shape);u,v=((x-T.X0)//8).astype(int),((z-T.Z0)//8).astype(int);d=[T.DROP[v+a,u+b] for a in(0,1) for b in(0,1)];lo,hi=np.minimum.reduce(d),np.maximum.reduce(d);return ~tile&(lo<=.34)&(h>=T.SEA+5.2),h-hi<=T.SEA+6.4,h-lo
K={}
def lib():
    so=os.path.join(tempfile.gettempdir(),f'afar_{os.getpid()}_{len(K)}.so');subprocess.run(['gcc','-O3','-march=native','-ffast-math','-shared','-fPIC','-o',so,HERE+'/afar.c','-lm'],check=True);l=c.CDLL(so);os.unlink(so);return l
def setup(P,N,mat,cls,key):
    n=N[:,0] if N.ndim==3 else N;P=P.astype(np.float32).copy(order='C');turn=n[:,1]<-.99;wide=np.where(turn,(n[:,0]*.5+.5)*8,0).astype(np.float32);g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])+np.cross(P[:,2]-P[:,0],P[:,3]-P[:,0]);area=np.linalg.norm(g,axis=1)/2;g=g/np.maximum(2*area,1e-9)[:,None]
    g=np.where((((g*n).sum(1)<0)&~turn)[:,None],-g,g).astype(np.float32);area=np.maximum(np.where(turn,(P[:,0,1]-P[:,1,1])*wide*2,area),1e-3);F=[f for b in PARTS for f in b];cn=np.array([len(f) for f in F],np.int32);order=np.concatenate(F).astype(np.int32);first=np.r_[0,np.cumsum(cn)[:-1]].astype(np.int32)
    lab=np.full(len(P),-1);lab[order]=np.repeat(np.arange(len(F)),cn);sm=np.concatenate([np.cumsum(area[f]) for f in F]).astype(np.float32);mid=np.where((cls==0)[:,None],key[:,:2]*16+8,key[:,:2]*64+32)+np.array([T.X0,T.Z0])
    sight.setup();A=lib();K['a']=A;B=lib();q=sight.K['keep'][0];A.init(len(q),v_(q));occ=order[~turn[order]&(mat[order]!=14)];OP=P[occ].copy(order='C');B.init(len(OP),v_(OP))
    K.update(ON=g[occ].copy(order='C'),og=lab[occ].astype(np.int32),b=B,P=P,N=g,wide=wide,first=first,cn=cn,order=order,sm=sm,lab=lab,mid=mid,cls=cls,occ=occ,OP=OP,water=waters(),far=None)
def view(k,band,lite,tile):
    """The parts that can be seen from one square (or from a whole tile, where there is nothing near by), then the rings, then the sea by directions."""
    near=NEAR[lite];s=64 if tile else 16;i,j=divmod(k,30 if tile else 120);cx,cz=T.X0+s*i+s/2,T.Z0+s*j+s/2;lv=sight.level(cx,cz);lv=float(T.height(cx,cz)) if lv is None else lv;y0,y1=sight.BANDS[band];y1=190. if band==3 else y1
    if K['far']!=near:c_=K['cls'][K['occ']];K['from']=np.where(c_==0,near+18,np.where(c_==3,town.RT+51,0)).astype(np.float32);K['b'].surely(v_(K['from']));K['far']=near
    q=K['mid'];d=np.hypot(np.abs(q[:,0]-cx)+s/2,np.abs(q[:,1]-cz)+s/2);cl=K['cls'];ok=(K['lab']>=0)&np.where(cl==0,d>near,np.where(cl==3,d>town.RTLOW,True));n=len(K['cn']);g=n+len(RINGS)+WAYS*len(SEA);there=np.zeros(g,np.uint8);there[K['lab'][ok]]=1;ot=ok[K['occ']].astype(np.uint8);seen=np.zeros(g,np.uint8)
    r=np.random.default_rng(k*8+band*2+lite);grass,sea,low=K['water'];X=[];G=[]
    def at(x,z,which,y,g):
        u,v=np.floor((x-T.X0)/2).astype(int),np.floor((z-T.Z0)/2).astype(int);in_=(u>=0)&(v>=0)&(u<1280)&(v<960);u,v=u.clip(0,1279),v.clip(0,959);m=np.where(in_,(grass,sea)[which][v,u],which==1);X.append(np.stack([x,np.where(m&(which==0),low[v,u]+.3,T.SEA+y),z],-1)[m]);G.append(np.broadcast_to(g,x.shape)[m])
    ex=lambda m:(cx+r.uniform(-s/2,s/2,m),cz+r.uniform(-s/2,s/2,m))
    for e,(a,b) in enumerate(REACH):m=400;x,z=ex(m);t=r.uniform(0,2*np.pi,m);l=np.sqrt(r.uniform(a*a,b*b,m));at(x+l*np.cos(t),z+l*np.sin(t),int(e==3),1.,n+e)
    for e,(a,b) in enumerate(SEA):m=150*WAYS;x,z=ex(m);w=np.repeat(np.arange(WAYS),150);t=(w+r.uniform(0,1,m))*2*np.pi/WAYS;l=np.exp(r.uniform(np.log(a),np.log(b),m));at(x+l*np.cos(t),z+l*np.sin(t),1,1.,n+len(RINGS)+w*len(SEA)+e)
    X=np.concatenate(X).astype(np.float32);G=np.concatenate(G).astype(np.int32)
    K['a'].horizon(c.byref(sight.K['w']),K['b'].blocked,c.c_float(cx),c.c_float(cz),c.c_float(s/2+5),c.c_float(lv+y0),c.c_float(lv+y1),c.c_float(near-18),POINTS,TRIES*(2 if tile else 1),n,v_(K['first']),v_(K['cn']),v_(K['order']),v_(K['sm']),v_(K['P']),v_(K['N']),v_(K['wide']),v_(there),v_(seen),len(X),v_(X),v_(G),LOOKS,K['b'].meets,K['b'].sure,v_(K['ON']),v_(ot),v_(K['og']),k*8+band*2+lite+1);return seen
def lists(P,N,mat,cls,key):
    """{(square or 1e6 + tile, band, lite): (bits of the rings, [(block, bits of its parts)])}; the blocks beyond len(BLOCK) are the directions of the sea."""
    inside={(i*4+a)*120+j*4+b for i,j in T.TILES for a in range(4) for b in range(4)};J=[(k,b,l,0) for k in sight.cells() for b in(0,1) if not b or k in inside for l in(0,1)]+[(k,b,l,1) for k in range(1200) for b in(0,2,3) for l in(0,1)]
    # a square is looked at again when something large has changed within reach of its near town (small things hide nothing that is so far away), or anything in the far town itself
    big=np.nonzero(np.linalg.norm(np.cross(town.P0[:,2]-town.P0[:,0],town.P0[:,3]-town.P0[:,1]),axis=1)>1.6)[0];Q=town.P0[big];name=keep.names(Q,town.SHOP[big],town.C['s_mat'][big]==14);own=sight.OWNER[town.PART[big]];R=keep.Round(town.FAR,16.,T.X0,T.Z0,T.X1,T.Z1)
    for (i,j),(k,st,lv,_) in T.TILES.items():w=own==town.code(k,st);v=np.array(town.shift((i,j)));R.faces(keep.mix(name[w],np.full(w.sum(),round(lv*100))),Q[w]+v)
    all_=keep.rule(hashlib.sha1(b''.join(np.ascontiguousarray(a).tobytes() for a in(P.astype(np.float32),N.astype(np.float32),mat,cls,key,*[x for b in PARTS for x in b]))).hexdigest(),sorted(T.TILES),town.FAR,town.NEARBY,town.RT,town.RTLOW,BITS,TRIES,POINTS,LOOKS,REACH,WAYS,SEA,sight.BANDS,waters,setup,view,Path(HERE)/'afar.c',Path(HERE)/'sight.c')
    A=np.array(J);side_=np.where(A[:,3]>0,64,16);n_=np.where(A[:,3]>0,30,120);x,z=T.X0+side_*(A[:,0]//n_)+side_/2,T.Z0+side_*(A[:,0]%n_)+side_/2
    def work(w):
        setup(P,N,mat,cls,key);t0=time.time();print(f'  far town: {len(BLOCK)} blocks, {sum(map(len,PARTS))} parts, looking from {len(w)} places',flush=True);w=np.random.default_rng(1).permutation(w);C=np.array_split(w,max(len(w)//140,1));done=sight.get_context('fork').Value('i',0)
        def some(i):
            o=np.stack([view(*J[a]) for a in C[i]])
            with done.get_lock():done.value+=1;n=done.value
            if n%16==0:print(f'  far town: {n}/{len(C)}, about {(time.time()-t0)/n*(len(C)-n):.0f} s left',flush=True)
            return np.packbits(o,axis=1)
        return np.concatenate(sight.share(some,[(i,) for i in range(len(C))]))[np.argsort(w)]
    S=np.unpackbits(keep.recall('../afar',keep.mix(*A.T,R.at(x,z),np.full(len(A),all_)),work),axis=1)
    at={a:i for i,a in enumerate(J)};S=S.astype(bool);O=S.copy();side=[(a,b) for a in(-1,0,1) for b in(-1,0,1) if a or b]
    for (k,b,l,t),i in at.items():                                           # what is seen from the squares beside this one belongs to it too: nothing is missing on the way across, and a ray that found something counts for all
        r=30 if t else 120;x,z=divmod(k,r)
        for a,e in side:
            q=at.get(((x+a)*r+z+e,b,l,t)) if 0<=z+e<r else None
            if q is not None:O[i]|=S[q]
    n=sum(map(len,PARTS));e=np.concatenate([[i]*len(b) for i,b in enumerate(PARTS)]+[len(PARTS)+np.repeat(np.arange(WAYS),len(SEA))]);bit=np.concatenate([2**np.arange(len(b)) for b in PARTS]+[np.tile(2**np.arange(len(SEA)),WAYS)]);col=np.r_[np.arange(n),n+len(RINGS)+np.arange(WAYS*len(SEA))];o={}
    for (k,b,l,t),i in at.items():m=np.bincount(e,weights=O[i,col]*bit).astype(int);q=np.nonzero(m)[0];o[k+1000000*t,b,l]=int((O[i,n:n+len(RINGS)]*2**np.arange(len(RINGS))).sum()),np.stack([q,m[q]],1)
    return o
