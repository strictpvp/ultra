"""The whole world: copies of the baked town in three districts, the land round it, and what stands where."""
import sys
from pathlib import Path
import numpy as np
sys.path.append(str(Path(__file__).parent/'city'))
import terrain as T
from shapes import MAT
W=Path(__file__).parent/'city/work';C,U=[dict(np.load(W/n)) for n in('city.npz','outer.npz')]
C['paints'][11]=C['paints'][1];C['place_paint'][C['place_paint']==11]=4          # paint 11: a police car with its lamps on, white like the others
BARK=(.27,.32,.40);SRC=T.SRC;FAR=112.;NEARBY=56.;RT=156.;RTLOW=96.;TX,TZ=40,30
def code(k,s):return T.CODE[k]+5*s                                                   # 0..9
tx=lambda i:T.X0+64*i
tz=lambda j:T.Z0+64*j
def shift(t):
    """What is added to a source place to get the world place of a tile."""
    k,s,lv,_=T.TILES[t];return np.array((tx(t[0])-SRC[k],lv,tz(t[1])-(0 if s else -64)))
def weld(P,mat,tint):
    """Trunks bend a little at every joint; the rings above and below a joint are put together so that no sky shows between them."""
    P=P.copy();up=P[:,(0,3)].mean(1)-P[:,(1,2)].mean(1);L=np.linalg.norm(up,axis=1);w=np.linalg.norm(P[:,1]-P[:,2],axis=1)
    f=np.nonzero((mat==5)&(np.abs(tint-BARK).max(1)<.004)&(up[:,1]>.93*L)&(w>.05))[0];n=0
    if not len(f):return P
    T=P[f][:,(0,3)].reshape(-1,3);B=P[f][:,(1,2)].reshape(-1,3);cell={}
    for i,b in enumerate(B):cell.setdefault((int(b[0]//1),int(b[2]//1)),[]).append(i)
    T2,B2=T.copy(),B.copy()
    for i,q in enumerate(T):
        c=[j for a in(-1,0,1) for e in(-1,0,1) for j in cell.get((int(q[0]//1)+a,int(q[2]//1)+e),())]
        if not c:continue
        d=np.linalg.norm(B[c]-q,axis=1);k=d.min()
        if k<.06:j=[c[m] for m in np.nonzero(d<k+1e-4)[0]];v=(q+B[j[0]])/2;T2[i]=v;B2[j]=v;n+=1
    X=P[f];X[:,(0,3)]=T2.reshape(-1,2,3);X[:,(1,2)]=B2.reshape(-1,2,3);P[f]=X;return P
SHOP=(C['s_mat']==MAT['glass'])&(np.abs(C['s_tint']-(.98,.96,.92)).max(1)<.012)                                       # shop glass, SEE in city/city.py: can be looked through
C['s_P']=weld(C['s_P'],C['s_mat'],C['s_tint'])
for n in[k[:-2] for k in U if k.startswith('i_tree') and k.endswith('_P')]:U[n+'_P']=weld(U[n+'_P'],U[n+'_mat'],U[n+'_tint'])
P0=C['s_P'];M0=P0.mean(1);PART=C['part'].copy()
# the ground joins the squares
sq=np.clip((M0[:,0]+144)//16,0,17).astype(int)*8+np.clip((M0[:,2]+64)//16,0,7).astype(int);PART[PART==144]=sq[PART==144];CEN=C['cen']
def intile(x,z):
    """(source column letter, strip) of a source place."""
    return next((k for k in 'LABCR' if SRC[k]<=x<SRC[k]+64),'R' if x>0 else 'L'),int(z>=0)
WHERE={}
for t,(k,s,lv,v) in T.TILES.items():WHERE.setdefault((k,s),[]).append(t)
ROOMK=C['roomk'].tolist();ROOMT=[intile(x,z) for x,_,z in C['rooms']]
PN=C['prop'].tolist();HULL={n:C['h_'+n].tolist() for n in PN};MATS=['wood','metal','plastic','glass','box','pot','cloth','car'];KIND={n:str(C['k_'+n]) for n in PN}
CARS=('sedan','hatch','suv','van','taxi','police','truck');BIG=CARS+('moto','scooter','vending','parasol','mailbox','barrier','drum')
def panes():
    """The panes one sees through, all of them facing z: (x0, x1, low, high, z), and for every solid with panes in it their numbers."""
    g=SHOP;P=C['s_P'][g];a,b=P.min(1),P.max(1);o=[];w={}
    for p,q in zip(a.astype(float),b.astype(float)):
        x,y,z=(p+q)/2;hit=[i for i,s in enumerate(BOXES) if s[0]-.02<=x<=s[2]+.02 and s[1]-.02<=z<=s[3]+.02 and s[4]-.02<=y<=s[5]+.02 and min(s[2]-s[0],s[3]-s[1])<.5]
        if not hit or q[1]-p[1]<.35:continue
        for i in hit:w.setdefault(i,[]).append(len(o))
        o.append((p[0],q[0],p[1],q[1],z))
    assert len(o)<1000 and all(max(o[j][4] for j in l)-min(o[j][4] for j in l)<.12 for l in w.values());return o,w
def inway(x,z):
    """Where a car that stands is in the way of those that drive: beside the borders of a block, where the streets run, along the wide street through its middle, and on the crossings."""
    a,b=[min(v%64,64-v%64) for v in(x-T.X0,z-T.Z0)];c=(z-T.Z0)%64;return min(a,b)<5.5 or max(a,b)<9.6 or min(abs(c-20.6),abs(c-43.5))<.3
def bay(x,z):
    """Whether a place of the source town is in a car park: the two open ones and the one of the flats."""
    return abs(abs(z)-55.4)<.6 or 102<x<140 and abs(z-32.7)<.6
BAYS=[(x,-55.4) for x in(116.05,118.95,130.55,136.35)]+[(x,55.4) for x in(14.85,11.95,6.15,.35,-5.45,-11.2,-14.1,-17.)]+[(x,32.7) for x in(108.5,117.05,125.6)]      # bays without a car: two-wheelers stand there
def things():
    """(tile, name, paint, x, y, z, turn) of every loose thing in the world."""
    r=np.random.default_rng(5);o=[]
    places=list(zip(C['place_name'].tolist(),C['place_paint'].tolist(),C['place'].tolist()))+[(('moto','scooter','moto','scooter','bike','kick')[(i*2+k)%6],0,(x+k*1.1-.55,.12,z,8.)) for i,(x,z) in enumerate(BAYS) for k in(0,1)]
    for n,p,(x0,y,z0,t) in places:
        for w in WHERE.get(intile(x0,z0),()):
            d=shift(w);x,z=x0+d[0],z0+d[2]
            if n in CARS+('moto','bike','scooter') and r.random()<.25 or n in CARS+('moto','scooter') and (inway(x,z) or not bay(x0,z0)) and not(n in CARS and abs(abs(z0)-4.3)<.05 and r.random()<.55):continue      # some along the main streets, between the line and the kerb
            o.append((w,n,int(p) if n not in CARS or n in('taxi','police') else int(r.integers(12)),x,y+d[1],z,t))
    y=float(T.height(*U['rest']))
    a=T.PADS[0]
    for i,(k,p) in enumerate((('suv',2),('sedan',5),('truck',1),('hatch',8),('moto',4),('sedan',7))):
        x=a[0]+11.4+2.7*[0,2,3,6,9,12][i]+(56 if [0,2,3,6,9,12][i]>8 else 0);o.append((((int(x)-T.X0)//64,(int(a[3])-T.Z0)//64),k,p,x,float(T.height(x,a[3]-4)),a[3]-4.,180.))
    for i in range(6):x=a[0]+30+i*12.;o.append((((int(x)-T.X0)//64,(int(a[3])+3-T.Z0)//64),'bench',0,x,float(T.height(x,a[3]-.2)),a[3]-.4,180.))
    for i in range(2):x=U['rest'][0]+9.8+i*1.2;z=U['rest'][1]+6-11.4;o.append((((int(x)-T.X0)//64,(int(z)-T.Z0)//64),'vending',0,x,float(T.height(x,z)),z,180.))
    for x0,z0,t,v in[(U['rest'][0],U['rest'][1]+6,180,y)]+T.STATION:                        # the pumps of the filling stations
        s=-1 if t else 1
        for a_ in(-6,6):
            for b_ in(-1.4,1.4):x,z=x0+a_*s,z0+b_*s;o.append((((int(x)-T.X0)//64,(int(z)-T.Z0)//64),'pump',0,x,v+.16,z,0.))
    for i,(x,z,t) in enumerate(U['boat'].tolist()):o.append((((int(x)-T.X0)//64,(int(z)-T.Z0)//64),'boat',(2,5,8,3)[i%4],x,T.SEA-.45,z,t%360))
    return o
THINGS=things();NAMES=U['names'].tolist();PUT=[(NAMES[int(a)],*map(float,q)) for a,*q in U['put']]
BOXES=[tuple(b) for b in C['boxes']]                                                 # source solids: x0 z0 x1 z1 low high material camera
OUTER=[tuple(b) for b in U['box']]
for n,x,y,z,t in PUT:                                                                # solids of the things outside, turned with them
    for b in U['b_'+n]:
        c,s=np.cos(np.radians(t)),np.sin(np.radians(t));q=np.array([(u*c+v*s+x,-u*s+v*c+z) for u in(b[0],b[2]) for v in(b[1],b[3])]);OUTER.append((*q.min(0),*q.max(0),b[4]+y,b[5]+y,b[6],b[7]))
def seats():
    return [(w,*(np.array(q[:3])+shift(w)),q[3]) for q in C['seat'].tolist() for w in WHERE.get(intile(q[0],q[2]),())]
if __name__=='__main__':
    f=np.bincount(PART,minlength=len(CEN));print('tiles',len(T.TILES),'things',len(THINGS),'most in a tile',max(np.unique([t[0][0]*99+t[0][1] for t in THINGS],return_counts=True)[1]),'outer solids',len(OUTER),'seats',len(seats()));print('rooms in the world',sum(len(WHERE.get(k,())) for k in ROOMT));print({k:len(v) for k,v in WHERE.items()})
