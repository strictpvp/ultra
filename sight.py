"""Works out which pieces of the town can be seen from every square of 16 m, so that the game only ever draws those. Kept in city/work/sight.npz."""
import ctypes as c,numpy as np,subprocess,os,hashlib,tempfile
from multiprocessing import get_context
import town
T=town.T;G=10;NEAR=[(i,j) for i in range(-7,8) for j in range(-7,8) if i*i+j*j<=45];INNER=[(i,j) for i in range(-3,4) for j in range(-3,4) if i*i+j*j<=9]
N=town.C['s_N'][:,0].astype(np.float32) if town.C['s_N'].ndim==3 else town.C['s_N'].astype(np.float32)
# trees belong together: their leaves carry normals of the whole crown and say nothing about which side is seen
TREE=(town.C['s_mat']==14)|(town.C['s_mat']==5)&(np.abs(town.C['s_tint']-(.42,.37,.33)).max(1)<.02)
# a piece: the faces of one part that look the same way (+z, -z, +x, -x, the rest); small ones go with the rest
def groups():
    g=np.full(len(N),4);g[N[:,2]>.6]=0;g[N[:,2]<-.6]=1;g[N[:,0]>.6]=2;g[N[:,0]<-.6]=3;g[TREE]=4;p=town.PART*G+g;n=np.bincount(p,minlength=len(town.CEN)*G)
    small=n<48;p=np.where(small[p],town.PART*G+4,p)
    # goods on the shelves, other little things and narrow edges are pieces of their own, shown only from close by
    P=town.P0;e=(P.max(1)-P.min(1)).max(1);wide=np.linalg.norm(np.cross(P[:,2]-P[:,0],P[:,3]-P[:,1]),axis=1)/2/np.maximum(e,1e-6);thin=(wide<.065)&(e<3.2);room=(town.PART>=145)&(town.PART<len(town.C['cen']));f=np.where(room,e<.4,(e<.25)|thin&~TREE);q=np.where(f,p+5,p);n=np.bincount(q,minlength=len(town.CEN)*G);return np.where(f&(n[q]<48),p,q)
_n=np.arange(len(town.CEN)*G);_room=(_n//G>=145)&(_n//G<len(town.C['cen']))
LIM=np.where(_n%G<5,np.where(_room,25.,town.FAR+3.),np.where(_room,19.,54.)).astype(np.float32)              # from how far a piece is worth showing: shop windows let nothing through beyond 22 m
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
BANDS=((.25,4.6),(3.6,11.5));MOST=140;BUDGET=7000
Q=np.load(town.W/'props.npz');NF=np.array([(len(Q[t[1]+'_c'])+10,(int(Q[t[1]+'_low'].sum()) or len(Q[t[1]+'_c']))+10) for t in town.THINGS])
def level(cx,cz):
    t=T.TILES.get((int((cx-T.X0)//64),int((cz-T.Z0)//64)));return None if t is None else t[2]
def loose():
    """Loose things that stand in the town: number, box, how far they are shown."""
    o=[];n=len(town.C['cen']);LO=np.full((len(town.CEN),3),1e9);HI=-LO;np.minimum.at(LO,town.PART,town.P0.min(1));np.maximum.at(HI,town.PART,town.P0.max(1));LO,HI=LO[145:n],HI[145:n]
    for h,((i,j),n,p,x,y,z,t) in enumerate(town.THINGS):
        if (i,j) not in T.TILES:continue
        a,b,c_=town.HULL[n][:3];r=np.hypot(a,c_)*.8;q=np.array([x,y+b,z])-town.shift((i,j));indoor=((q>LO-.3)&(q<HI+.3)).all(1).any();big=n in town.CARS+('moto','scooter');o.append((h,x-r,y+.05,z-r,x+r,y+2*b,z+r,105. if big else 24. if indoor else 46. if max(a,b,c_)>.45 else 30.))
    return np.array(o)
def one(a):
    k,band=a;i,j=divmod(k,120);cx,cz=T.X0+16*i+8,T.Z0+16*j+8;A=K['A'];q,r=K['sq']//120-i,K['sq']%120-j;d2=q*q+r*r;C=np.nonzero(np.where(A[:,6]>0,d2<=5,d2<=64))[0].astype(np.int32)
    if not len(C):return k,band,C,C
    lv=level(cx,cz)
    if lv is None:lv=float(T.height(cx,cz))
    y0,y1=BANDS[band];p=A[C,2].astype(int);seen=np.zeros(len(A)+8,np.uint8);f0,fn,sh=K['first'][p],K['cnt'][p],A[C,3:6].astype(np.float32).copy(order='C');v=lambda x:x.ctypes.data_as(c.c_void_p)
    H=K['H'];d=np.hypot((H[:,1]+H[:,4])/2-cx,(H[:,3]+H[:,6])/2-cz);h=np.nonzero(d<H[:,7]+10)[0];B=H[h,1:8].astype(np.float32).copy(order='C');sb=np.zeros(len(h)+1,np.uint8)
    n=K['l'].cell(c.byref(K['w']),c.c_float(cx),c.c_float(cz),c.c_float(13.),c.c_float(lv+y0),c.c_float(lv+y1),160,260,len(C),v(C),v(f0),v(fn),v(sh),v(p.astype(np.int32)),v(K['order']),500,c.c_float(118.),v(seen),k*2+band+1,len(h),v(B),v(sb))
    big=H[h,7]>60;h=h[(sb[:len(h)]>0)|big&(d[h]<34)];h=h[np.argsort(d[h]*np.where(H[h,7]>60,.2,1.))][:MOST];h=h[np.cumsum(NF[H[h,0].astype(int),(d[h]>30).astype(int)])<BUDGET];C=C[seen[C]>0] if n else C;C=C[np.argsort(np.hypot(A[C,0]-cx,A[C,1]-cz),kind='stable')];return k,band,C,H[h,0].astype(np.int32)   # near ones first: they hide the others
def cells():
    s=set()
    for i,j in T.TILES:
        for a in range(-7,11):
            for b in range(-7,11):
                x,z=i*4+a,j*4+b
                if 0<=x<160 and 0<=z<120:s.add(x*120+z)
    return sorted(s)
def key():return hashlib.sha1(b''.join([open(os.path.join(os.path.dirname(os.path.abspath(__file__)),f),'rb').read() for f in('sight.c','sight.py')]+[town.P0.tobytes(),PIECE.tobytes(),repr(sorted(T.TILES.items())).encode(),repr(town.THINGS[::7]).encode()])).hexdigest()
def lists():
    """{(square, band): (pieces, loose things)} — worked out once, about two minutes, and kept until the town changes."""
    f=town.W/'sight.npz';q=key()
    if not f.exists() or str(np.load(f)['tag'])!=q:
        inside={(i*4+a)*120+j*4+b for i,j in T.TILES for a in range(4) for b in range(4)};J=[(k,b) for k in cells() for b in(0,1) if b==0 or k in inside];setup();print('views from',len(J),'places')
        with get_context("fork").Pool(6) as p:o=p.map(one,J,chunksize=8)
        np.savez_compressed(f,tag=np.array(q),k=np.array([(a,b,len(s),len(h)) for a,b,s,h in o]),s=np.concatenate([s for _,_,s,_ in o]),h=np.concatenate([h for *_,h in o]))
    z=np.load(f);k,s,h=z['k'],z['s'],z['h'];a=np.cumsum(k[:,2])-k[:,2];b=np.cumsum(k[:,3])-k[:,3];return {(int(q[0]),int(q[1])):(s[a[i]:a[i]+q[2]],h[b[i]:b[i]+q[3]]) for i,q in enumerate(k)}
if __name__=='__main__':
    import sys,time
    if 'try' in sys.argv:
        setup();A=K['A'];cnt=K['cnt'][A[:,2].astype(int)]
        for x,z in((-60,-7),(16,6),(27,-15),(0,41),(-60,41)):
            k=int((x-T.X0)//16)*120+int((z-T.Z0)//16);t=time.time();_,_,s,l=one((k,0));_,_,h,_=one((k,1));print((x,z),'seen',len(s),cnt[s].sum(),'rooms',cnt[s][A[s,6]>0].sum(),'things',len(l),'upstairs',len(h),cnt[h].sum(),round(time.time()-t,2),'s')
    else:t=time.time();l=lists();print(len(l),'lists',sum(len(a)+len(b) for a,b in l.values()),'numbers',round(time.time()-t),'s')
