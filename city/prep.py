"""Collects town, far view and loose things: light map places, light cells that are needed, distant boxes, colours, map picture. Writes work/city.npz."""
from shapes import *
import city,props,cairo,lining
LM=2048;PAGES=3;CHUNK=16;NX,NZ=18,8;PG=(576,10,256);SEE=36.
S,F=city.S,city.F;was=len(S.q);lining.close(S,city.INT,city.BOX,city.ROOMK);lining.rest(S,city.HOUSES,city.BOX);lining.twins(S,was);a=S.arrays();P=a['P'];mat,probe,grp=a['mat'],a['probe'],a['grp'];OUT=Path(__file__).parent/'work'
def pack(w,h):
    """Shelf packing of whole-texel rectangles, tallest first; a shelf never crosses a page."""
    o=np.lexsort((-w,-h));X=np.zeros(len(w),int);Y=X.copy();x=y=0;row=0
    for i,wi,hi in zip(o.tolist(),w[o].tolist(),h[o].tolist()):
        if x+wi>LM:x=0;y+=row;row=0
        if row==0:
            row=hi
            if y//LM!=(y+row-1)//LM:y=(y//LM+1)*LM
        X[i]=x;Y[i]=y;x+=wi
    return X,Y,y+row
ln=lambda i,j:np.linalg.norm(P[:,i]-P[:,j],axis=1);W=np.maximum(ln(1,2),ln(0,3));H=np.maximum(ln(0,1),ln(3,2));big=np.nonzero(probe==0)[0];n=a['N'].mean(1)
k=np.where(mat==17,.2,np.where(mat==18,.1,np.where(grp>=0,.62,np.where((n[:,1]<-.5)|(P[:,:,1].min(1)>7.),.5,1.))))[big];W,H=W[big],H[big]
def fits(d):
    w=2*np.clip(np.ceil(W*d*k/2),1,LM//4).astype(int);h=2*np.clip(np.ceil(H*d*k/2),1,LM//4).astype(int)
    if (w*h).sum()>LM*LM*PAGES:return None
    X,Y,t=pack(w,h);return (X,Y,w,h) if t<=LM*PAGES else None
# the same fineness as last time as long as everything still fits: what has not changed can then keep its light (see light.py)
was_=np.load(OUT/'city.npz') if (OUT/'city.npz').exists() else {};lo=float(was_['fine']) if 'fine' in was_ else 0;best=fits(lo) if lo else None
if best is None:
    lo,hi=2.,40.
    for _ in range(9):
        d=(lo+hi)/2;q_=fits(d)
        if q_ is None:hi=d
        else:lo=d;best=q_
X,Y,w,h=best;print('light map texels per metre %.1f, faces with a light map %d'%(lo,len(big)))
c=np.array([(0,1),(0,0),(1,0),(1,1)],float);page=np.zeros(len(P),int);page[big]=Y//LM;Y=Y%LM;full=np.zeros((len(P),4,2));inner=full.copy();chart=np.zeros((len(P),4),int)
full[big]=np.stack([X[:,None]+c[None,:,0]*w[:,None],Y[:,None]+c[None,:,1]*h[:,None]],-1)/LM;inner[big]=np.stack([X[:,None]+1+c[None,:,0]*(w[:,None]-2),Y[:,None]+1+c[None,:,1]*(h[:,None]-2)],-1)/LM;chart[big]=np.stack([X,Y,w,h],1)
# distant view of houses and trees: shown where a square of the town is too far away for its real faces
L=Mesh();LC=[];q=1/16
sq=lambda x,z:(min(NX-1,max(0,int((x+144)//CHUNK))),min(NZ-1,max(0,int((z+64)//CHUNK))))
def lod(x,z):i,j=sq(x,z);LC.extend([i*NZ+j]*(len(L.q)-len(LC)))
for x0,z0,x1,z1,h_,r,g,b,m in city.HOUSES:
    m=NAMES[int(m)]
    xs=np.unique([x0,x1,*[v for v in range(-144,145,16) if x0<v<x1]]);tint=(r,g,b)
    for u,v in zip(xs,xs[1:]):
        L.box((u*q,3.4*q,z0*q),(v*q,h_*q,z1*q),m,tint,'zZ'+('x' if u==x0 else '')+('X' if v==x1 else ''));L.box((u*q,0,z0*q),(v*q,3.4*q,z1*q),'plain',(.30,.29,.28),'zZ'+('x' if u==x0 else '')+('X' if v==x1 else ''));L.box((u*q,h_*q,z0*q),(v*q,h_*q+.004,z1*q),'concrete',(.8,.82,.8),'Y');lod((u+v)/2,(z0+z1)/2)
HUE=[(.42,.50,.20),(.85,.55,.18),(.95,.72,.74),(.50,.55,.24)]
for x,z,h_,r,u in city.TREES:
    for t in(0,60,120):
        dx,dz=np.cos(np.radians(t))*r*1.05*q,np.sin(np.radians(t))*r*1.05*q;x_,z_=x*q,z*q;y0,y1=(h_-r*1.9)*q,(h_+r*.3)*q
        L.both([(x_-dx,y1,z_-dz),(x_-dx,y0,z_-dz),(x_+dx,y0,z_+dz),(x_+dx,y1,z_+dz)],'leaf',HUE[int(u)%4])
    L.bar((x*q,0,z*q),(x*q,(h_-r)*q,z*q),.22*q,tint=(.22,.16,.12));lod(x,z)
f=F.arrays();l=L.arrays();fn=len(f['P']);far={k:np.concatenate([f[k],l[k]]) for k in f};lodc=np.concatenate([np.full(fn,-1),np.array(LC)]);sp=far['mat']==MAT['leaf'];far['T'][sp]=np.array([(0,1),(0,0),(1,0),(1,1)],float)
# at most 500 colours
T=np.concatenate([a['tint'],far['tint']])
for st in np.arange(.01,.12,.005):
    key=np.round(T/st).astype(int);u,inv,cnt=np.unique(key,axis=0,return_inverse=True,return_counts=True);inv=inv.ravel()
    if len(u)<=500:break
pal=np.stack([np.bincount(inv,T[:,i])/cnt for i in range(3)],1);U,ui,uc=np.unique(np.round(T,3),axis=0,return_inverse=True,return_counts=True);uw=np.sqrt(uc)
for _ in range(25):
    ni=((U[:,None]-pal[None])**2).sum(-1).argmin(1);w_=np.bincount(ni,uw,len(pal));ok=w_>0;pal[ok]=np.stack([np.bincount(ni,uw*U[:,i],len(pal))[ok]/w_[ok] for i in range(3)],1)
inv=ni[ui.ravel()];print('worst colour error %.3f'%np.abs(U-pal[ni]).max());print('colours',len(pal),'step %.3f'%st)
# which square or room a face belongs to: 0..143 squares, 144 the ground, then rooms
m=P.mean(1);sqn=np.clip((m[:,0]+144)//CHUNK,0,NX-1).astype(int)*NZ+np.clip((m[:,2]+64)//CHUNK,0,NZ-1).astype(int);part=np.where(grp==-1,sqn,np.where(grp==-2,NX*NZ,NX*NZ+1+grp))
cen=np.array([(-144+CHUNK*(i+.5),8.,-64+CHUNK*(j+.5)) for i in range(NX) for j in range(NZ)]+[(0,0,0)]+[tuple(v) for v in city.INT]);ext=np.abs(P-cen[part][:,None]).max((1,2));ext[part==NX*NZ]=0;print('largest reach from a centre %.1f'%ext.max(),'most faces in a square',np.bincount(part)[:144].max(),'in a room',np.bincount(part)[145:].max())
# light cells: near small faces, where people walk, in every room
need=np.zeros(PG,bool);g=lambda p:np.clip(np.stack([(p[...,0]+144)*2-.5,p[...,1]-.5,(p[...,2]+64)*2-.5],-1),0,np.array(PG)-1.001)
v=g((P+a['N']*.25)[probe==1].reshape(-1,3)).astype(int)
for dx in(0,1):
    for dy in(0,1):
        for dz in(0,1):need[v[:,0]+dx,v[:,1]+dy,v[:,2]+dz]=True
x0,z0=-144,-64;need[:,:3]=True
for (cx,cy,cz),r in zip(city.INT,range(999)):
    p=P[grp==r];b0=g(p.min((0,1))).astype(int);b1=g(p.max((0,1))).astype(int)+1;need[b0[0]:b1[0]+1,b0[1]:b1[1]+1,b0[2]:b1[2]+1]=True
cx,cy,cz=[np.arange(k) for k in PG]
for b in city.BOX:                                                              # not inside thick walls
    i=(cx/2-143.75>b[0]+.02)&(cx/2-143.75<b[2]-.02);j=(cy+.5>b[4])&(cy+.5<b[5]);k_=(cz/2-63.75>b[1]+.02)&(cz/2-63.75<b[3]-.02);need[np.ix_(i,j,k_)]=False
print('light cells',need.sum(),'of',need.size)
# numbers for the shadow data: two things near each other never share one
pl=np.array([p[1:] for p in city.PLACE]);D=np.hypot(pl[:,None,0]-pl[None,:,0],pl[:,None,2]-pl[None,:,2])<SEE;slot=np.full(len(pl),-1)
for i in np.argsort(-D.sum(1),kind='stable'):
    used=set(slot[D[i]].tolist());j=0
    while j in used:j+=1
    slot[i]=j
print('things',len(pl),'shadow numbers',slot.max()+1)
# the map seen from above, 8 px per metre
K=8;s=cairo.ImageSurface(cairo.FORMAT_ARGB32,2304,1024);x=cairo.Context(s);x.scale(K,K);x.translate(144,64);hexc=lambda h:tuple(int(h[i:i+2],16)/255 for i in(0,2,4))
def rect(x0,z0,x1,z1,c,r=0):
    x.set_source_rgb(*hexc(c));x.new_path()
    if r:[x.arc(cx,cz,r,t*np.pi/2,(t+1)*np.pi/2) for t,(cx,cz) in enumerate(((x1-r,z1-r),(x0+r,z1-r),(x0+r,z0+r),(x1-r,z0+r)))];x.close_path()
    else:x.rectangle(x0,z0,x1-x0,z1-z0)
    x.fill()
x.set_source_rgb(*hexc('2b323d'));x.paint();rect(-140,-64,140,64,'5d6a7a')
for x0,x1 in city.XB:
    for s_ in(1,-1):
        for z0,z1 in((5.5,38),(45,64)):lo_,hi_=sorted((s_*z0,s_*z1));rect(max(x0,-140),lo_,min(x1,140),hi_,'3b4552',1.2)
    for s_ in(1,-1):lo_,hi_=sorted((s_*20.5,s_*24.5));rect(max(x0,-140),lo_,min(x1,140),hi_,'4a5665')
for z in(-41.5,0,41.5):
    x.set_source_rgba(1,.86,.45,.75);x.set_line_width(.35);x.set_dash([2.4,2.0]);x.move_to(-140,z);x.line_to(140,z);x.stroke()
x.set_dash([])
rect(-25.5,-35.5,25.5,-9.5,'4f8a55',2);rect(-26+8,-32.5,-26+10,-12.5,'b9b39a',.8);rect(-25.5,-23.9,25.5,-21.1,'b9b39a',1);rect(-1.4,-35.5,1.4,-9.5,'b9b39a',1);rect(3.5,-19.9,15,-10.1,'b06a4c',.6)
x.set_source_rgb(*hexc('4aa3c7'));x.arc(-9,-22.5,4,0,7);x.fill()
for x0,z0,x1,z1,*_ in city.HOUSES:rect(x0+.45,z0+.35,x1-.05,z1+.55,'1d232b',.5);rect(x0+.2,z0+.2,x1-.2,z1-.2,'8592a3',.5);rect(x0+.7,z0+.7,x1-.7,z1-.7,'96a3b4',.4)
for tx,tz,h_,r,u in city.TREES:x.set_source_rgb(*hexc(('6fae62','d79a4a','e7a9b8','7fb56b')[int(u)%4]));x.arc(tx,tz,r*.62,0,7);x.fill()
s.flush();im=np.ndarray((1024,2304,4),np.uint8,s.get_data())[...,2::-1].copy();s.write_to_png(str(OUT/'map.png'))
out=dict(fine=lo,full=full.astype(np.float32),inner=inner,chart=chart,page=page,part=part,cen=cen,rooms=np.array(city.INT),roomk=city.ROOMK,pal=pal,col=inv[:len(P)],fcol=inv[len(P):],lodc=lodc,need=need,slot=slot,map=im,poi=np.array([(p[1],p[2]) for p in city.POI]),poi_name=[p[0] for p in city.POI])
a['tint']=pal[inv[:len(P)]];far['tint']=pal[inv[len(P):]];out.update({'s_'+k:v.astype(np.float32) if v.dtype==float else v for k,v in a.items()});out.update({'f_'+k:v for k,v in far.items()})
out['boxes']=np.array(city.BOX);out['place_name']=[p[0].split(':')[0] for p in city.PLACE];out['place_paint']=np.array([int((p[0]+':0').split(':')[1]) for p in city.PLACE]);out['paints']=np.array(city.PAINTS);out['seat']=np.array(city.SEAT);out['clerk']=np.array(city.CLERK);out['guest']=np.array(city.GUEST).reshape(-1,5);out['houses']=np.array(city.HOUSES);out['trees']=np.array(city.TREES);out['place']=pl;out['prop']=list(props.P)
for n,p in props.P.items():out.update({f'p_{n}_{k}':v for k,v in p['mesh'].arrays().items()});out[f'h_{n}']=np.array([*p['hull'],p['mass']]);out[f'k_{n}']=p['kind']
bad=~np.isfinite(a['N']).all((1,2));print('bad normals',bad.sum(),'faces',len(P),'far',len(far['P']));np.savez_compressed(OUT/'city.npz',**out)
