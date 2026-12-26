"""Build the world: python3 build.py. Needs the 26.3 client jar and NumPy."""
from pathlib import Path
import gzip,json,re,shutil,struct,subprocess,zipfile
import numpy as np
import guns,mc,logic,multi,sounds,sheet,shade,town,people,skins,ui,world,afar,sight,fountain
from shapes import MAT
LONG=44.                                                                        # half size of the pieces draped over the land
ROOT=Path(__file__).parent;BUSES=10;FACES=393216;JAR=Path.home()/'.minecraft/versions/26.3/26.3.jar';NAME='ULTRA';OUT=ROOT/'dist/ULTRA';SH=ROOT/'shaders'
def text(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s,encoding='utf8')
def data(p,o,**k):text(p,json.dumps(o,ensure_ascii=False,**(k or dict(separators=(',',':'))))+'\n')
def swap(s,old,new):
    assert s.count(old)==1,(s.count(old),old);return s.replace(old,new)
vec=lambda t,n,v:f'const {t} {n}[{len(v)}]={t}[{len(v)}]('+','.join((t+'('+','.join(f'{float(a):.4f}' for a in x)+')') if t[0]=='v' else (str(int(x)) if t=='int' else f'{float(x):.4f}') for x in v)+');\n'
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
enc=lambda c:np.clip(c/4.,0,1)**(1/2.2)
u8=lambda a:np.clip(np.round(np.asarray(a)*255),0,255).astype(np.uint8)
def smooth(a,chart,k):
    """Take the grain out of the light, inside each face only."""
    for x,y,w,h in chart//k:
        if w*h<6:continue
        t=a[y:y+h,x:x+w].copy();l=np.log(t.mean(-1)+.02);s=(np.median(np.abs(np.diff(l,axis=1))) if w>1 else 0)+(np.median(np.abs(np.diff(l,axis=0))) if h>1 else 0);rough=max(1.,s*3.5)
        if s>.2:                                                                 # dim rooms: single bright dots go first
            e=np.pad(t,((1,1),(1,1),(0,0)),'edge');t=np.median([e[i:i+h,j:j+w] for i in range(3) for j in range(3)],0);l=np.log(t.mean(-1)+.02)
        for step,edge in((1,.7),(1,.5),(2,.4),(3,.3),(5,.25)):                    # wider and wider rings; real shadow edges stay
            if step>1 and max(w,h)<(3 if rough<=1 else 2)*step:break
            edge=edge*rough
            n=t.copy();q=np.ones((h,w));ln=l.copy()
            for dy,dx in((0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,-1),(1,-1),(-1,1)):
                iy=np.clip(np.arange(h)+dy*step,0,h-1);ix=np.clip(np.arange(w)+dx*step,0,w-1);o=l[iy][:,ix];g=np.exp(-((o-l)/edge)**2);n+=t[iy][:,ix]*g[...,None];ln+=o*g;q+=g
            t=n/q[...,None];l=ln/q
        a[y:y+h,x:x+w]=t
def euler(R):
    """Angles for R = Rz Ry Rx, degrees."""
    y=np.arcsin(np.clip(-R[2,0],-1,1))
    if abs(R[2,0])<.99999:x,z=np.arctan2(R[2,1],R[2,2]),np.arctan2(R[1,0],R[0,0])
    else:z=0.;x=np.arctan2(-R[1,2],R[1,1])
    return np.degrees((x,y,z))
def awnings():
    """The camera must not get into the awnings over the shop doors: boxes made from their front lips (two faces each, the outer one first)."""
    P,n=town.C['s_P'],town.C['s_N'][:,0];lo,hi=P.min(1),P.max(1);k=(np.abs(hi[:,1]-lo[:,1]-.2)<.003)&(np.abs(n[:,1])<.01)&(np.abs(hi[:,1]-2.5)<.004)&((hi-lo)[:,[0,2]].max(1)>1.5);o=[]
    for a,b,m in zip(lo[k][::2],hi[k][::2],n[k][::2]):
        q=np.minimum(a-m*1.15,a),np.maximum(b-m*1.15,b);o.append((q[0][0],q[0][2],q[1][0],q[1][2],2.3,2.9))
    return o
def distance(boxes,shape,origin,step,most):
    """Metres to the nearest solid on a grid (0 inside)."""
    D=np.full(shape,most,np.float32);ax=[origin[i]+(np.arange(shape[i])+.5)*step for i in range(3)]
    for b in boxes:
        lo,hi=(b[0],b[4],b[1]),(b[2],b[5],b[3]);s=[];d=[]
        for k in range(3):i=slice(int(np.searchsorted(ax[k],lo[k]-most)),int(np.searchsorted(ax[k],hi[k]+most)));s.append(i);v=ax[k][i];d.append(np.maximum(np.maximum(lo[k]-v,v-hi[k]),0))
        if all(len(v) for v in d):D[tuple(s)]=np.minimum(D[tuple(s)],np.sqrt(d[0][:,None,None]**2+d[1][None,:,None]**2+d[2][None,None,:]**2))
    return D
def grow(P,mat,by=.002):
    """Every face reaches two millimetres further than it should: where the corner of one lies on the edge of another, single pixels of what is behind would shine through."""
    o=np.zeros_like(P)
    for k in(1,3):e=P-np.roll(P,-k,1);l=np.linalg.norm(e,axis=2,keepdims=True);o+=np.where(l>1e-6,e/np.maximum(l,1e-6),0)
    d=np.linalg.norm(np.cross(P[:,2]-P[:,0],P[:,3]-P[:,1]),axis=1)/2;return P+o*by*((d>.02)&~np.isin(mat,(MAT['leaf'],MAT['glass'])))[:,None,None]
def outer(P,N):
    """The order in which faces that belong together are drawn: what lies furthest out on its own side first. It hides the rest from anybody who can see it, and what is hidden is not worked out."""
    P=np.asarray(P,float);N=np.asarray(N,float);N=N[:,0] if N.ndim==3 else N;c=P.mean(1) if P.ndim==3 else P;return np.argsort(-((c-(c.min(0)+c.max(0))/2)*N).sum(1).round(3),kind='stable')
def roof_map():
    """For the camera above 9 m, where the wall distances end: per half metre the height one stands on (steps of .16 m) and the distance to what is higher than that by more than a parapet (steps of .02 m, lowest bit: under a roof)."""
    B=np.array([b[:6] for b in town.BOXES if min(b[2]-b[0],b[3]-b[1])>.11 and b[5]-b[4]>.01],float);X=-144+(np.arange(576)+.5)*.5;Z=-64+(np.arange(256)+.5)*.5;A=np.zeros((256,576));cov=np.zeros((256,576),bool)
    cell={}
    for i,b in enumerate(B):
        for q in range(*np.searchsorted(Z,(b[1],b[3]))):
            for p in range(*np.searchsorted(X,(b[0],b[2]))):cell.setdefault((q,p),[]).append(i)
    for (q,p),l in cell.items():
        l=sorted(l,key=lambda i:B[i,5]);top=l[-1];lo=B[top,4];A[q,p]=B[top,5];s=[top]
        for i in reversed(l[:-1]):                                              # a thin cover with room for a body under it, high up: a stair house
            if B[i,5]<lo-1.7:
                if B[i,5]>7.5 and B[top,5]-lo<.4:A[q,p]=B[i,5];cov[q,p]=True
                break
            lo=min(lo,B[i,4])
    D=np.full((256,576),2.54)
    for a in np.unique(A.round(2)):
        w=A.round(2)==a;b=B[(B[:,5]>a+1.25)&(B[:,4]<a+1.8)]
        for x0,z0,x1,z1,_,_ in b:
            i=slice(*np.searchsorted(X,(x0-2.6,x1+2.6)));j=slice(*np.searchsorted(Z,(z0-2.6,z1+2.6)));m=w[j,i]
            if m.any():d=np.hypot(np.maximum(np.maximum(x0-X[i],X[i]-x1),0)[None],np.maximum(np.maximum(z0-Z[j],Z[j]-z1),0)[:,None]);D[j,i]=np.where(m,np.minimum(D[j,i],d),D[j,i])
    return np.stack([np.clip(np.round(A/.16),0,255),np.round(D/.02)*2+cov],-1).astype(np.uint8)
def pictures():
    """Light of the lamps and share of the sky, both for faces and for cells, and wall distances as pictures; kept in work/pictures.npz until their sources change."""
    W=ROOT/'city/work';keep=W/'pictures.npz'
    if keep.exists() and keep.stat().st_mtime>max((W/n).stat().st_mtime for n in('city.npz','light.npz','probe.npz')):z=np.load(keep);return [z[k] for k in('li','ls','p','wl')]
    C=town.C;L,B=[np.load(W/f'{n}.npz') for n in('light','probe')]
    li=[];ls=[]
    for k in range(3):
        a=L['lamp'][k].astype(float);b=np.repeat(L['sky'][k].astype(float)[...,None],3,-1);c=C['chart'][C['page']==k];smooth(a,c,2);smooth(b,c,2);li.append(u8(enc(a)));ls.append(u8(b[...,0]))
    li=np.concatenate(li);ls=np.stack(ls,-1)
    p=np.zeros((*C['need'].shape,4));p[C['need']]=np.concatenate([B['lamp'],B['sky'][:,None]],-1);dead=~C['need']|(p.sum(-1)<.03)
    for _ in range(3):                                                          # cells inside walls take the light of their neighbours
        n=np.zeros_like(p);q=np.zeros(p.shape[:3])
        for ax in range(3):
            for d in(1,-1):o=np.roll(~dead,d,ax);n+=np.roll(p,d,ax)*o[...,None];q+=o
        f=dead&(q>0);p[f]=n[f]/q[f][:,None];dead=dead&~f
    p[dead]=(0,0,0,1);p=np.concatenate([enc(p[...,:3]),np.clip(p[...,3:],0,1)],-1).transpose(1,2,0,3).reshape(2560,576,4);p=u8(p)
    D=distance([b for b in town.BOXES if b[7]>0]+[(b[0]-.1,b[1]-.1,b[2]+.1,b[3]+.1,*b[4:]) for b in town.BOXES if b[7]==0 and b[5]>2 and b[5]-b[4]>1.5 and min(b[2]-b[0],b[3]-b[1])<=.35]+awnings(),(576,18,256),(-144,0,-64),.5,2.55);wl=np.clip(np.round(D*100),0,255).astype(np.uint8)
    np.savez(keep,li=li,ls=ls,p=p,wl=wl);return li,ls,p,wl
def far_ground():
    """Streets and pavements of the districts as few flat pieces, one group per 16 m square."""
    P=[];M=[];C=[];S=[];road=lambda x,z:abs(z)<5.5 or 38<abs(z)<45 or abs((x+64)%64-32)<6
    for t,(k,s,lv,sh) in town.T.TILES.items():
        d=town.shift(t)
        for i in range(4):
            for j in range(4):
                x0=town.SRC[k]+16*i;z0=(0 if s else -64)+16*j
                if not -144<=x0<144:continue
                cx=sorted({x0,x0+16,*[v for v in(np.arange(-160,161,64)[:,None]+(-6,6)).ravel()+32 if x0<v<x0+16]});cz=sorted({z0,z0+16,*[v for v in(-45,-38,-5.5,5.5,38,45) if z0<v<z0+16]})
                for a,b in zip(cx,cx[1:]):
                    for c,e in zip(cz,cz[1:]):
                        r=road((a+b)/2,(c+e)/2);y=lv+(-.03 if r else .08);P.append([(a+d[0],y,c+d[2]),(a+d[0],y,e+d[2]),(b+d[0],y,e+d[2]),(b+d[0],y,c+d[2])]);M.append(1 if r else 10);C.append((.95,.95,.97) if r else (.80,.78,.75));S.append((t[0]*4+i,t[1]*4+j,0))
    return np.array(P),np.array(M),np.array(C),np.array(S)
def street(s,u,models):
    """Town, land, distance, loose things and people: faces, pictures and the constants the shaders need."""
    W=ROOT/'city/work';C,U=town.C,town.U;X,Q=[np.load(W/f'{n}.npz') for n in('tex','props')];T=town.T
    pal=C['pal'].astype(float)
    for t in(U['w_tint'],U['d_tint'],U['f_tint'],*[U[f'i_{n}_tint'] for n in town.NAMES]):                # new colours only where nothing similar is there
        for c in np.unique(np.round(t,3),axis=0):
            if ((pal-c)**2).sum(1).min()>.004 and len(pal)<508:pal=np.vstack([pal,c])
    col=lambda t:((np.asarray(t,float)[:,None]-pal[None])**2).sum(-1).argmin(1) if len(t)<4000 else np.concatenate([col(t[i:i+3000]) for i in range(0,len(t),3000)])
    print('colours',len(pal));flat=lambda n,v:np.tile(np.array(v,float),(n,4,1))
    # town: squares, closed road mouths, rooms
    P,N=grow(C['s_P'].astype(float),C['s_mat']),C['s_N'].astype(float);tag=1|(C['page']<<5)|((C['s_probe']==1)*128)
    mid,_=world.pieces()
    for k in np.unique(sight.PIECE).tolist():
        q=np.nonzero(sight.PIECE==k)[0];q=q[outer(P[q],N[q])];room=sight.ROOM[sight.OWN[k]];models[f'c{k}']=('p',s.quads(tag[q]|(8 if room else 0),P[q]-mid[k],N[q],C['inner'][q],C['s_T'][q],C['s_mat'][q],C['col'][q]))
    # near land: one patch for every tile, road pieces, things used many times
    g=np.arange(8)*8.;a,b=[v.ravel() for v in np.meshgrid(g,g)];q=np.stack([np.stack([a+dx-32,a*0,b+dz-32],-1) for dx,dz in((0,0),(0,8),(8,8),(8,0))],1);uv=np.stack([(q[...,0]+32)-(a//2.4*2.4)[:,None],(b//2.4*2.4)[:,None]-(q[...,2]+32)],-1)
    models['land']=('p',s.quads(1|3<<3,q,flat(64,(0,1,0)),None,uv,13,col(np.array([(1.,1.,1.)]*64)),span=LONG))
    m=U['w_P'].mean(1);t=((m[:,0]-T.X0)//64).astype(int)*30+((m[:,2]-T.Z0)//64).astype(int)
    for k in np.unique(t):
        q=np.nonzero(t==k)[0];c=np.array((T.X0+64*(k//30)+32,0,T.Z0+64*(k%30)+32));tt=U['w_T'][q];tt=tt-np.round(tt.mean(1,keepdims=True)/12)*12
        models[f'r{k}']=('p',s.quads(1|3<<3,U['w_P'][q]-c,U['w_N'][q],None,tt,U['w_mat'][q],col(U['w_tint'][q]),span=LONG))
    a,b,c,d=fountain.mesh();models['fountain']=('p',s.quads(1|2<<3,a,b,c,d,22,col(flat(len(a),(1,1,1))[:,0])));F=np.diag((-1.,1.,-1.))
    for n in town.NAMES:models['i_'+n]=('p',s.quads(1|2<<3,U[f'i_{n}_P'],U[f'i_{n}_N'],None,U[f'i_{n}_T'],U[f'i_{n}_mat'],col(U[f'i_{n}_tint'])))
    # what is seen from afar, in absolute places
    AB=np.array((1600.,288.,1600.));parts=[]
    def add(kind,P,N,L,T_,M,C_,span=None,l8=None):
        n=len(P);full=lambda v,k:np.zeros((n,4,k)) if v is None else np.asarray(v,float);parts.append((np.full(n,kind),np.asarray(P,float),np.asarray(N,float),full(T_,2),np.broadcast_to(np.asarray(M),(n,)),np.broadcast_to(np.asarray(C_),(n,)),full(l8,3)))
    key=lambda k:np.repeat(np.asarray(k,int)[:,None],4,1);tile=lambda m:np.stack([(m[:,0]-T.X0)//64,(m[:,2]-T.Z0)//64,m[:,0]*0],-1).clip(0,255)
    m=C['f_P'].mean(1)*16;lc=C['lodc']
    for t,(k,st,lv,sh) in T.TILES.items():
        d=town.shift(t);i,j=np.maximum(lc,0)//8,np.maximum(lc,0)%8;sx,sz=-144+16*i+8,-64+16*j+8;q=np.nonzero((lc>=0)&(sx>town.SRC[k])&(sx<town.SRC[k]+64)&((sz>0)==bool(st)))[0]
        add(4,C['f_P'][q]*16+d,C['f_N'][q],None,np.clip(C['f_T'][q]*np.where(C['f_mat'][q]==14,1,16)[:,None,None],-16,16),C['f_mat'][q],C['fcol'][q],span=AB,l8=key(np.stack([(sx[q]+d[0]-T.X0)//16,(sz[q]+d[2]-T.Z0)//16,q*0+sh],-1)))
    p,mt,c,sq=far_ground();add(4,p,flat(len(p),(0,1,0)),None,(p[...,(0,2)]-p[:,:1,(0,2)])%16,mt,col(c),span=AB,l8=key(sq))
    low=T.H-T.DROP;h=np.full((T.NZ//4+1,T.NX//4+1),0.);road=np.zeros_like(T.H,bool)
    for r in[T.RING]+[r for _,r in T.ROAD]:v,_=T.near(r,T.gx,T.gz);road|=v<34
    for j in range(h.shape[0]):
        for i in range(h.shape[1]):y,x=j*4,i*4;w=(slice(max(y-4,0),y+5),slice(max(x-4,0),x+5));h[j,i]=low[w].min()-.25 if road[w].any() else low[y,x]-.35
    j,i=[v.ravel() for v in np.mgrid[0:h.shape[0]-1,0:h.shape[1]-1]];c=[(0,0),(0,1),(1,1),(1,0)];p=np.stack([np.stack([T.X0+32.*(i+a),h[j+b,i+a],T.Z0+32.*(j+b)],-1) for a,b in c],1)
    gy,gx_=np.gradient(h,32.);nm=np.stack([-gx_,np.ones_like(h),-gy],-1);nm/=np.linalg.norm(nm,axis=-1,keepdims=True);nm=np.stack([nm[j+b,i+a] for a,b in c],1)
    add(4|3<<3,p,nm,None,np.stack([p[...,0]-p[:,:1,0],-(p[...,2]-p[:,:1,2])],-1)*.5,13,col(np.array([(1.,1.,1.)]*len(p))),span=AB,l8=key(tile(p.mean(1))))
    # round the eye: the sea (direction times 0..1, the shader makes rings out to the horizon) and the grass (three rings, see item_v)
    t=np.linspace(0,1,49);w=2*np.pi/64;k,r=[v.ravel() for v in np.meshgrid(np.arange(64),np.arange(48))];at=lambda k,r:np.stack([np.cos(k*w)*t[r],k*0.,np.sin(k*w)*t[r]],-1)*AB
    ROUND=[np.stack([at(k,r),at(k+1,r),at(k+1,r+1),at(k,r+1)],1)];add(4|1<<3,ROUND[0],flat(len(k),(0,1,0)),None,None,19,0,span=AB)
    g=(np.arange(64)-32)/32.;a,b=[v.ravel() for v in np.meshgrid(g,g)];l=np.hypot(a,b);ROUND.append(np.concatenate([np.repeat(np.stack([a[o]+1/128,a[o]*0+i*.25,b[o]+1/128],-1)[:,None],4,1)*AB for i,o in((i,(l<.89)&(l>(.32 if i else -1))) for i in range(3))]));add(4|1<<3,ROUND[1],flat(len(ROUND[1]),(0,1,0)),None,None,21,0,span=AB);sea=np.arange(len(ROUND[0]))//64;ring=np.concatenate([np.select([sea<20,sea<28],[3,4],5),np.round(ROUND[1][:,0,1]/AB[1]*4).astype(int)]);ROUND=len(ring);first=sum(len(v[0]) for v in parts)-ROUND
    p=U['far_P'].copy();p[...,1]+=T.height(p[...,0],p[...,2])+.02;add(4|3<<3,p,U['far_N'],None,np.clip(U['far_T'],-16,16),1,col(U['far_tint']),span=AB,l8=key(tile(p.mean(1))))
    add(4|1<<3,U['f_P'],U['f_N'],None,np.clip(U['f_T'],-16,16),U['f_mat'],col(U['f_tint']),span=AB)
    flats=sum(len(v[0]) for v in parts);add(4|2<<3,U['d_P'],U['d_N'],None,np.clip(U['d_T'],-16,16),U['d_mat'],col(U['d_tint']),span=AB)
    tr=[(n,x,y,z) for n,x,y,z,_ in town.PUT if n[:4]=='tree'];lod=dict(zip(town.NAMES,U['lod']));hue=[(.42,.50,.20),(.85,.55,.18),(.95,.72,.74),(.34,.46,.18)];p=[];nn=[];cc=[]
    for n,x,y,z in tr:H_,r,g_=lod[n];y0,y1=y+(H_-r*2.1),y+H_+r*.2;p.append([(x,y1,z),(x,y0,z),(x,y0,z),(x,y1,z)]);nn.append((r*1.05/8*2-1,-1,0));cc.append(hue[int(g_)%4])
    p=np.array(p);add(4|3<<3,p,np.repeat(np.array(nn)[:,None],4,1),None,np.tile(np.array([(0,1),(0,0),(1,0),(1,1)],float),(len(p),1,1)),14,col(np.array(cc)),span=AB,l8=key(tile(p.mean(1))));far=[np.concatenate(v) for v in zip(*parts)]
    # what can be seen of it from where: in parts, several of them in one block. The sea and the grass turn with the eye: near rings, and further out one piece for every direction
    use=np.ones(len(far[1]),bool);use[first:first+ROUND]=False;light=np.ones(len(use),int);light[flats:flats+len(U['d_P'])]=0;afar.divide(far[1],far[2],far[4],use,light);n=len(afar.BLOCK)
    put=lambda q:(lambda f:s.quads(f[0],f[1],f[2],None,f[3],f[4],f[5],span=AB,l8=f[6]))([v[q] for v in far])
    for i,b in enumerate(afar.PARTS):models[f'far{i}']=('parts',[put(q[outer(far[1][q],far[2][q])]) for q in b])
    models['round']=('parts',[put(first+np.nonzero(ring==k)[0]) for k in range(4)])
    for w in range(afar.WAYS):models[f'far{n+w}']=('parts',[put(first+np.nonzero((ring==k)&(np.arange(ROUND)%64//(64//afar.WAYS)==w))[0]) for k in(4,5)])
    world.VIEWS=afar.lists(far[1],far[2],far[4],far[0]>>3&3,far[6][:,0]);print('far faces',len(far[0]),'in',n,'blocks')
    # loose things: real rectangles, half a turn round because item displays turn models
    z4=lambda n:np.zeros((n,4,3));cells=s.quads(3,z4(9),z4(9),l8=key([(i,0,0) for i in range(9)]));kinds=s.quads(3,z4(len(town.PN)),z4(len(town.PN)),l8=key([(9,i+1,0) for i in range(len(town.PN))]))
    pts=[F@np.array(p,float) for p in((0,0,0),(1,0,0),(0,1,0))];spots=[(pts[i//3 if i<9 else 0],(0,0,0),2e-4,2e-4) for i in range(10)]
    known={}                                                                    # faces of the models by colour and material: those for far away borrow them wherever nobody could tell
    for i_,n in[*enumerate(town.PN),*((i,n+'_') for i,n in enumerate(town.PN) if n in sight.PLAIN)]:
        o=outer(Q[n+'_c'],Q[n+'_N']);g=lambda k:Q[f'{n}_{k}'][o];f=len(o);lr=g('lr');raw=np.zeros((f,4,6));raw[...,:3]=np.clip(g('tint')/2*255,0,255).round()[:,None]
        for c,k in(((0,3),(0,2)),((1,2),(1,3))):
            for e,v in enumerate(k):raw[:,c,3+e]=np.round(lr[:,v]*255)[:,None]
        ao=np.zeros((f,4,4));ao[...,0]=np.round(np.clip(g('ao'),0,1)*255);wh=g('wheel');ao[...,1]=np.round(wh[...,1]/(2*np.pi)*256)%256;far_=np.where(wh[...,0]>2,2.,.45);ao[...,2]=np.round(wh[...,3]/far_*127+128);ao[...,3]=np.round(wh[...,2]/far_*127+128);ao=np.clip(ao,0,255) if n[-1]=='_' else ao;assert ao.min()>=0 and ao.max()<256;t=g('T');t=t-np.round(t.mean(1,keepdims=True)/12)*12
        kind=2+8*wh[:,0,0].astype(int);mat=g('mat');same=[(int(a),int(b),*c) for a,b,c in zip(kind,mat,raw[:,0,:3].astype(int).tolist())];sort=np.concatenate([g('N').reshape(f,12)*127,(raw[:,:2,3:5].reshape(f,4)*1.6),ao[...,0]*.5,ao[...,1:].reshape(f,12)*np.where((kind>2)|(n[:4]=='boat'),4.,0.)[:,None]],1)
        i=np.full(f,-1)
        if n[-1]=='_':
            for q,k in enumerate(same):
                if k in known and k[1] not in(MAT['sign'],MAT['glow'],MAT['rim']):d=abs(np.array([v for v,_ in known[k]])-sort[q]).max(1);i[q]=known[k][int(d.argmin())][1] if d.min()<13 else -1
        m=i<0;i[m]=s.quads(kind[m],z4(m.sum()),g('N')[m],None,t[m],mat[m],0,raw[m],l8=ao[m])
        for q in np.nonzero(m)[0]:known.setdefault(same[q],[]).append((sort[q],int(i[q])))
        if n[-1]=='_':print('far away',n[:-1],f,'faces, new',int(m.sum()))
        models['p_'+n]=(np.concatenate([cells,kinds[i_:i_+1],i]),spots+[(F@c,euler(F@R),w,h) for c,R,(w,h) in zip(g('c'),g('R'),g('wh'))])
    # people; and the bare numbers of one, for the shadow
    kd=s.quads(3,z4(1),z4(1),l8=key([(9,len(town.PN)+1,0)]));models['cells_man']=(np.concatenate([cells,kd]),spots)
    p,n,t,i,c=people.mesh();models['man']=(s.quads(6,p/36*sheet.SPAN,n,None,t/2-16,i,col(c)),None)
    # pictures: every material in a 4 x 4 sheet with its smaller copies, signs, light
    tex=lin(X['img'].astype(float)/255);leaf=X['names'].tolist().index('leaf');a=X['img'][leaf];hole=(a[...,2]>200)&(a[...,0]<30);t=tex[leaf];t[hole]=t[~hole].mean(0);t[...,2]=~hole
    unl=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,None)**(1/2.4)-.055);half=lambda a:(a[...,0::2,0::2,:]+a[...,1::2,0::2,:]+a[...,0::2,1::2,:]+a[...,1::2,1::2,:])/4;MIP=[]
    for l in range(8):
        z=512>>l;im=unl(tex);im[leaf,...,2]=np.clip(tex[leaf,...,2]*(1+.18*l),0,1);sh=np.zeros((4*z,4*z,3))
        for i in range(16):sh[i//4*z:i//4*z+z,i%4*z:i%4*z+z]=im[i]
        MIP.append(u8(sh));tex=half(tex)
    sg=lin(X['signs'].astype(float)/255);SG=[]
    for l in range(5):SG.append(u8(unl(sg)));sg=half(sg)
    li,ls,p,wl=pictures();sheet.png(u/'textures/effect/probe.png',p);near,wide=shade.near(),shade.far();sheet.png(u/'textures/effect/near.png',near);sheet.png(u/'textures/effect/far.png',wide);sk,slim=skins.sheet();lv=sorted({t[2] for t in T.TILES.values()})
    v=np.clip(np.round((T.H+32)*256),0,65535).astype(int);both=np.zeros((T.NZ,T.NX+40,3),np.uint8);both[:,:T.NX]=np.stack([v>>8,v&255,np.clip(np.round(T.DROP*255),0,255).astype(int)],-1)
    for (i,j),(k,st,l,sh) in T.TILES.items():both[j,T.NX+i]=(town.code(k,st)+1,sh,lv.index(l))
    sheet.png(u/'textures/effect/land.png',both)
    # small pictures share one band of 7 x 4 places, 576 x 256 each: 0-9 light cells, 10-13 their share of the sky (three layers in one; the last two of them hold the roofs for the camera), 14-19 walls (same), 21-24 skins, 25 land and tiny copies, 26 small copies, 20+27 materials
    band=np.zeros((1024,4032,3),np.uint8);place=lambda k,a,x=0,y=0:band.__setitem__((slice(k//7*256+y,k//7*256+y+a.shape[0]),slice(k%7*576+x,k%7*576+x+a.shape[1])),a);three=lambda a:np.dstack([a,np.zeros((256,576,3-a.shape[2]),np.uint8)])
    for y in range(10):place(y,p[y*256:y*256+256,:,:3])
    for g in range(4):place(10+g,three(np.stack([p[y*256:y*256+256,:,3] for y in range(g*3,min(g*3+3,10))],-1)))
    roof=roof_map();y,x=13//7*256,13%7*576;band[y:y+256,x:x+576,1:]=roof                     # two channels nothing else needs
    for g in range(6):place(14+g,wl[:,g*3:g*3+3].transpose(2,0,1))
    for g in range(4):place(21+g,np.concatenate([sk[g*64:g*64+64,512*k:512*k+512] for k in range(4)]))
    place(20,MIP[2]);place(25,both);place(25,MIP[4],361);place(25,SG[4],361,128);place(25,MIP[5],489);place(25,MIP[6],489,64);place(25,MIP[7],521,64);place(26,MIP[3]);place(26,SG[3],256)
    bn=people.bones();sg0=SG[0].copy();assert len(bn)<27 and (X['spos'][:,1]+X['spos'][:,3]).max()<2019;sg0[2020:2020+len(bn),:2016]=bn;sg0=sg0[:,:2046]      # the sheet is 4094 wide (sheet.py); the shader repeats the last column
    v=Q['vol'];im=np.zeros((-(-len(v)*32//64)*32,2048),np.uint8)
    for i in range(len(v)):
        for z in range(32):t=i*32+z;im[t//64*32:t//64*32+32,t%64*32:t%64*32+32]=u8(np.clip(v[i,:,:,z].T/.25,0,1))
    # The pipeline of the town has a second picture that the graphics chip smooths by itself: the materials with an edge all round, and the light of the faces with its share of the sky. One look instead of four.
    ed=lambda a,m:np.pad(a,((1,1),(1,1),(0,0)),mode=m);soft=np.zeros((3084,3088,4),np.uint8);spot=[(0,0),(2056,0),(2056,1032)]+[(2576,1032+sum((2048>>j)+8 for j in range(3,l))) for l in range(3,8)]
    for l,(x,y) in enumerate(spot):
        z=512>>l
        for i in range(16):r,c=i//4,i%4;soft[y+r*(z+2):y+(r+1)*(z+2),x+c*(z+2):x+(c+1)*(z+2),:3]=ed(MIP[l][r*z:r*z+z,c*z:c*z+z],'wrap')
    assert spot[-1][1]+24<2058
    for k in range(3):soft[2058:,1026*k:1026*k+1026]=ed(np.dstack([li[1024*k:1024*k+1024],ls[...,k]]),'edge')
    q=u.parent/'minecraft/textures/misc/enchanted_glint_item.png';sheet.png(q,soft);data(q.with_name(q.name+'.mcmeta'),dict(texture=dict(blur=True)))
    sheet.png(u/'textures/effect/vol.png',np.repeat(im[...,None],3,2))
    c=np.zeros((1,512,3));c[0,:len(pal)]=pal/2;[place(25,u8(c)[:,64*k:64*k+64],489,100+k) for k in range(8)];ims=dict(m0=MIP[0],g0=sg0,ls=ls,la=li[:2048],lb=li[2048:],m1=MIP[1],bd=band);ims={k:s.image(v) for k,v in ims.items()};at=s.finish();at={k:at[v] for k,v in ims.items()};bx,by=at['bd'];B_=lambda k,x=0,y=0:(bx+k%7*576+x,by+k//7*256+y);iv=lambda q:f'ivec2({int(q[0])},{int(q[1])})';arr=lambda n,l:f'const ivec2 {n}[{len(l)}]=ivec2[{len(l)}]('+','.join(map(iv,l))+');\n'
    DECK=U['deck'].tolist();TILES=f'const int DECKS={len(DECK)};const vec4 DECK[{len(DECK)}]=vec4[{len(DECK)}]('+','.join('vec4(%.2f,%.2f,%.2f,%.2f)'%tuple(d[:4]) for d in DECK)+');\n'+vec('float','DECKY',[d[4] for d in DECK])+vec('float','SRCX',[town.SRC[k] for k in 'LABCR'])+vec('float','LEVEL',lv);lx,ly=B_(25)
    SH8=[(1,1,1),(1.10,.98,.84),(.84,.94,1.08),(1.06,.86,.80),(.88,1.02,.88),(1.12,1.08,.98),(.80,.80,.86),(1.10,.92,.94)]
    TEX=f'const float SPAN={sheet.SPAN:.1f},LONG={LONG:.1f},FAR={town.FAR:.1f},NEARBY={town.NEARBY:.1f},RT={town.RT:.1f};\n'+arr('MIP',[at['m0'],at['m1'],B_(20),B_(26),B_(25,361),B_(25,489),B_(25,489,64),B_(25,521,64)])+arr('SIGN',[at['g0'],at['g0'],at['g0'],B_(26,256),B_(25,361,128)])+arr('SOFT',spot)+f'const vec2 SOFTLY=vec2(1./{soft.shape[1]}.,1./{soft.shape[0]}.);\n'+arr('LIND',[at['la'],(at['la'][0],at['la'][1]+1024),at['lb']])+''.join(f'const ivec2 {n}={iv(q)};\n' for n,q in dict(BAND=(bx,by),PALETTE=B_(25,489,100),LSKY=at['ls'],BONES=(at['g0'][0],at['g0'][1]+2020),BLOCK=s.block).items())+f'const int MAIN={sheet.MAIN};\n'+'ivec2 slot(int k){return BAND+ivec2(k%7*576,k/7*256);}\n'+f'const ivec2 LAND={iv((lx,ly))},TILEMAP={iv((lx+T.NX,ly))};\n'
    TEX+=vec('float','SIZE',X['size'])+vec('float','ROUGH',[*X['rough'],.45])+vec('int','METAL',[*X['metal'],0])+vec('vec3','PAINT',C['paints'])+vec('vec3','SHADE',SH8)+'const uint SLIM[4]=uint[4]('+','.join(f'{sum(b<<i for i,b in enumerate(slim[k:k+32]))}u' for k in range(0,128,32))+');\n'+f'const int LAW[2]=int[2]({skins.POLICE[0]},{skins.POLICE[1]});\n'
    TEX+=vec('int','NF',[len(m[1]) for m in people.MOVES])+vec('int','N0',np.cumsum([0]+[len(m[1]) for m in people.MOVES])[:-1])+vec('float','NT',[m[2] for m in people.MOVES])+vec('int','NLOOP',[m[3] for m in people.MOVES])
    lim=[Q[n+'_lim'] for n in town.PN]+[np.array((.23,.88,.17))];return TEX,TILES,vec('vec3','LIM',lim)+vec('float','RAD',[np.linalg.norm(l) for l in lim]),im.shape
def resources(rp):
    u,mc=rp/'assets/ultra',rp/'assets/minecraft'
    data(rp/'pack.mcmeta',dict(pack=dict(min_format=[97,1],max_format=[97,1],description=NAME)))
    s=sheet.Sheet(FACES);models={};z=lambda n:np.zeros((n,4,3));cell=lambda r,c=0:s.quads(5|c<<3,z(len(r)),z(len(r)),l8=np.repeat(np.array([(i,0,0) for i in r])[:,None],4,1))
    models['bus0']=(np.concatenate([cell([0],1),cell(range(17)),cell(range(40,44))]),None)
    for k in range(1,BUSES):models[f'bus{k}']=(cell(range(40+4*k,44+4*k)),None)
    models['hand']=(cell([17]),None)                                            # held in the hand and seen by nobody: tells whether the display is hidden
    TEX,TILES,PROPS,VOL=street(s,u,models);sheet.png(u/'textures/item/sheet.png',s.a)
    for k in sheet.STEP:data(u/f'models/item/q{k}.json',s.model(range(k)))
    for n,(ids,shape) in models.items():
        if isinstance(ids,str) and ids=='parts':data(u/f'items/{n}.json',dict(model=dict(type='minecraft:composite',models=[dict(type='minecraft:condition',property='minecraft:custom_model_data',index=i,on_true=sheet.pieces(int(q[0]),len(q)),on_false=dict(type='minecraft:empty')) for i,q in enumerate(shape)])))
        elif isinstance(ids,str):
            q=shape;assert (np.diff(q)==1).all()
            for sh in(range(8) if n[0]=='c' and not sight.ROOM[sight.OWN[int(n[1:])]] else [0]):data(u/f'items/{n}{"_%d"%sh if n[0]=="c" else ""}.json',dict(model=sheet.pieces(int(q[0])+(sh<<19),len(q))))
        else:
            data(u/f'models/item/{n}.json',s.model(ids,shape));data(u/f'items/{n}.json',dict(model=dict(type='minecraft:model',model='ultra:item/'+n,tints=[dict(type='minecraft:custom_model_data',index=0,default=0)])))
    print('quads',s.n,'of',s.room,'sheet',s.a.shape)
    # --- motions
    z=np.load(ROOT/'rig/work/clips.npz');F=z['frames'].tolist();a=z['data'];assert abs(a).max()<12
    h,l=sheet.hl(a,-12,12);img=np.zeros((*a.shape,3),np.uint8);img[...,0]=h;img[...,1]=l;sheet.png(u/'textures/effect/anim.png',img)
    clips=''.join(f'const int {k}_={z["names"].tolist().index(k.lower())};\n' for k in('BIKE','BOARD','RIDER','PILLION'))+vec('int','FIRST',np.cumsum([0]+F[:-1]))+vec('int','FRAMES',F)+vec('float','TIME',[m[1] for m in logic.MOVES])
    gunv,gunf,gunr,gunl=guns.tables();[sheet.png(u/f'textures/effect/gun_{k}.png',guns.ART[k]) for k in('relief','colour','normal')];pic,wide=ui.atlas();sheet.png(u/'textures/effect/ui.png',pic);sheet.png(u/'textures/effect/town.png',town.C['map']);keep=ROOT/'city/work/world.npy'
    if not keep.exists() or keep.stat().st_mtime<max((ROOT/n).stat().st_mtime for n in('ui.py','city/terrain.py','city/work/outer.npz')):np.save(keep,ui.world())
    sheet.png(u/'textures/effect/world.png',np.load(keep))
    # the blocks that feel the left button are invisible and silent, the items in the hand as well
    data(u/'items/none.json',dict(model=dict(type='minecraft:select',property='minecraft:display_context',cases=[dict(when=['firstperson_righthand','firstperson_lefthand'],model=dict(type='minecraft:model',model='ultra:item/hand'))],fallback=dict(type='minecraft:empty'))));B_='cobweb';sheet.png(u/'textures/block/none.png',np.zeros((16,16,4),np.uint8))
    data(mc/f'blockstates/{B_}.json',dict(variants={'':dict(model='ultra:block/none')}));data(u/'models/block/none.json',dict(textures=dict(particle='ultra:block/none'),elements=[]))
    data(mc/'sounds.json',{k:dict(replace=True,sounds=[]) for k in('ambient.cave',*(f'block.cobweb.{i}' for i in('break','step','place','hit','fall')))})
    data(u/'sounds.json',sounds.table())
    # --- shaders
    LAKES='const vec3 LAKE[4]=vec3[4](%s);'%','.join('vec3(%.1f,%.1f,%.1f)'%(x,z,max(a,b)) for x,z,a,b,_ in town.T.LAKE)+'const vec4 STREAM=vec4(%.1f,%.1f,%.1f,%.1f);'%(*town.T.RIVER.p[8],*town.T.RIVER.p[-12]);inc=u/'shaders/include';post=u/'shaders/post'
    for f in SH.glob('*.glsl'):
        if not f.name.startswith('item_'):text(inc/f.name,f.read_text().replace('//CLIPS',clips).replace('//GUNSV',gunv).replace('//GUNSF',gunf).replace('//PROPS',PROPS).replace('//TILES',TILES).replace('//LAKES',LAKES))
    for f in SH.glob('*.?sh'):text(post/f.name,f.read_text().replace('//WIDE',','.join(f'{w:.1f}' for w in wide)).replace('//GUNSL',gunl).replace('//GUNSR',gunr))
    for e in('vsh','fsh'):text(post/f'busy.{e}',(post/f'light.{e}').read_text().replace('require\n','require\n#define BUSY\n',1))
    for k in range(1,multi.SLOTS):                                                             # the bodies of the other players
        for f in('pose.vsh','outline.vsh','trace.fsh','form.fsh','spots.vsh','body.vsh','body.fsh','gun.vsh','gun.fsh'):text(post/f.replace('.',f'{k}.'),(post/f).read_text().replace('require\n',f'require\n#define OTHER {k}\n',1))
    for n in('sun','soft','light','busy','final','cast',*[f'{n}{k or ""}' for n in('trace','body') for k in range(multi.SLOTS)]):text(post/f'{n}_l.fsh',(post/f'{n}.fsh').read_text().replace('require\n','require\n#define LITE\n',1))
    with zipfile.ZipFile(JAR) as jar:
        read=lambda n:jar.read('assets/minecraft/shaders/core/'+n).decode()
        shared='#include <minecraft:globals.glsl>\n#include <ultra:light.glsl>\n#include <ultra:frame.glsl>\n'
        blank='\n    if(ultra()){\n        send();\n    #ifdef GLINT\n        texCoordGlint=vec2(0.);\n    #endif\n        return;\n    }\n    uFlat=ivec4(0);\n'
        # the outline of the invisible blocks round the eye is not wanted; in creative mode lines are drawn as ever
        l=read('rendertype_lines.vsh');i=l.rindex('}');text(mc/'shaders/core/rendertype_lines.vsh',swap(l[:i]+'    if(modeOf(float(CameraBlockPos.y)-CameraOffset.y)>0)gl_Position=vec4(2.,2.,2.,1.);\n}\n','void main() {','#include <ultra:frame.glsl>\nvoid main() {'))
        text(mc/'shaders/core/item.vsh',swap(read('item.vsh'),'void main() {',shared+(SH/'item_v.glsl').read_text().replace('//TEX',TEX)+'\nvoid main() {'+blank))
        f=swap(read('item.fsh'),'#ifdef GLINT\n#include <minecraft:globals.glsl>\n#endif\n',shared)
        f=swap(f,'texture(GlintSampler, texCoordGlint)','vec4(.50,.25,.80,1.)*(.35+.35*sin(texCoordGlint.x*40.))')      # its picture holds something else now, see SOFT
        f=swap(f,'void main() {',(SH/'item_f.glsl').read_text().replace('//TEX',TEX)+'\nvoid main() {\n#ifndef OIT_ALPHA_ONLY\n    if(uFlat.x==0){      // vanilla items first: what comes last keeps its inputs in registers all the way\n#endif');i=f.rindex('}')
        text(mc/'shaders/core/item.fsh',f[:i]+'#ifndef OIT_ALPHA_ONLY\n    return;}\n    fragColor=ultraColour();\n#endif\n}\n')
        # the skin of whoever plays: one face of a player head is unfolded into the data area with the whole skin picture on it
        v=swap(read('entity.vsh'),'void main() {','#include <minecraft:globals.glsl>\n#include <ultra:light.glsl>\n#include <ultra:frame.glsl>\nuniform sampler2D Sampler0;\nlayout(location=8) flat out int uSkin;\nlayout(location=9) flat out ivec2 uBase;\nvoid main() {\n    uSkin=UV2.x==48&&UV2.y>=64&&UV2.y<=176?1+blockOf(ownerOf(UV2),slotOf(float(CameraBlockPos.y)-CameraOffset.y)):0;uBase=uSkin>0?blockAt(uSkin-1,ScreenSize):ivec2(0);')
        i=v.rindex('}');v=v[:i]+'''    if(uSkin>0){
        vec2 q=round(UV0*64.);                                    // the face of the head: its corners and which way it looks (vertex numbers shift with what else is drawn)
        if(modeOf(float(CameraBlockPos.y)-CameraOffset.y)>0&&textureSize(Sampler0,0)==ivec2(64)&&abs(Normal.z)>.9&&(q.x==8.||q.x==16.)&&(q.y==8.||q.y==16.)){
            texCoord0=vec2(q.x>12.?1.:0.,q.y>12.?1.:0.);
            gl_Position=vec4((uSkin==1?vec2(0.,5.)+texCoord0*vec2(512.,8.):vec2(uBase)+vec2(0.,2.)+texCoord0*vec2(448.,10.))/ScreenSize*2.-1.,.99995,1.);
        }else gl_Position=vec4(2.,2.,2.,1.);
    }
}
''';v=v.replace('gl_VertexID','gl_VertexIndex') if 'gl_VertexIndex' in (SH/'scene.glsl').read_text() else v
        text(mc/'shaders/core/entity.vsh',v)
        f=read('entity.fsh');i=f.rindex('void main() {')+len('void main() {')
        text(mc/'shaders/core/entity.fsh',f[:i].replace('void main() {','layout(location=8) flat in int uSkin;\nlayout(location=9) flat in ivec2 uBase;\nvoid main() {')+'\n#ifndef OIT_ALPHA_ONLY\n    if(uSkin>0){ivec2 q=ivec2(gl_FragCoord.xy)-uBase;vec4 s=texelFetch(Sampler0,uSkin==1?ivec2(q.x%64,(q.y-5)*8+q.x/64):ivec2(q.x%64,min((q.y-2)*7+q.x/64,63)),0);fragColor=s.a<.5?vec4(1.,0.,1.,1.):vec4(s.rgb,1.);return;}\n#endif'+f[i:])
        f=swap(read('position_tex_color.fsh'),'uniform sampler2D Sampler0;','#include <minecraft:globals.glsl>\n#include <ultra:frame.glsl>\nuniform sampler2D Sampler0;')
        text(mc/'shaders/core/position_tex_color.fsh',swap(f,'    vec4 color = texture(Sampler0, texCoord0) * vertexColor;','    vec4 color=texture(Sampler0,texCoord0);ivec4 mark=ivec4(round(color*255.));if((mark.a&7)==5&&(mark.rgb&3)==ivec3(1,2,3)&&modeOf(float(CameraBlockPos.y)-CameraOffset.y)>0)discard;color*=vertexColor;'))
        for n in('clouds.fsh','stars.fsh'):
            f=read(n);i=f.index('void main() {')+len('void main() {');text(mc/f'shaders/core/{n}',f[:i]+'\n    discard;\n'+f[i:])
        k=np.zeros((3,5,4),np.uint8);k[...,3]=255;sheet.png(rp/'assets/minecraft/textures/misc/vignette.png',k)      # the game's own dark edge covers the whole picture: black takes nothing away, and known by its size it is not drawn at all
        f=read('position_tex_color.vsh');i=f.rindex('}');text(mc/'shaders/core/position_tex_color.vsh',swap(f[:i]+'    if(textureSize(Sampler0,0)==ivec2(5,3))gl_Position=vec4(2.,2.,2.,1.);\n}\n','void main() {','uniform sampler2D Sampler0;\nvoid main() {'))
        q='assets/minecraft/textures/gui/sprites/hud/'
        for n in jar.namelist():
            if n.startswith(q) and n.endswith('.png') and n[len(q):].startswith(('heart/','food','armor','air','experience','hotbar','crosshair','jump_bar','locator')):
                w,h=struct.unpack('>II',jar.read(n)[16:24]);k=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','-','-f','rawvideo','-pix_fmt','rgba','-'],input=jar.read(n),stdout=subprocess.PIPE,check=True).stdout,np.uint8).reshape(h,w,4).copy()
                k[...,3]=np.where(k[...,3]>0,k[...,3]&0xf8|5,0);k[...,:3]=k[...,:3]&0xfc|np.array([1,2,3],np.uint8);sheet.png(rp/n,k)      # marked in the lowest bits: the shader leaves them out while playing, creative mode shows them
                if n+'.mcmeta' in jar.namelist():(rp/(n+'.mcmeta')).write_bytes(jar.read(n+'.mcmeta'))
    # --- post effect
    main='minecraft:main'
    t=lambda k,target,depth=False,smooth=False:dict(sampler_name=k,target=target,use_depth_buffer=depth,bilinear=smooth)
    tex=lambda k,n,w,h,smooth=False:dict(sampler_name=k,location='ultra:'+n,width=w,height=h,bilinear=smooth)
    step=lambda vert,frag,out,*i,**un:dict(vertex_shader=vert,fragment_shader=f'ultra:post/{frag}',inputs=list(i),output=out,**un)
    rays=(tex('Near','near',2304,1280),tex('Far','far',3200,1920));around=(t('Grid','grid'),tex('Vol','vol',VOL[1],VOL[0],True),tex('Probe','probe',576,2560,True));arms=tuple(tex(k.capitalize(),'gun_'+k,guns.ART[k].shape[1],guns.ART[k].shape[0],True) for k in('relief','colour','normal'));quad='minecraft:core/screenquad';small=dict(width=320,height=180);way=lambda x,y:dict(uniforms=dict(Blur=[dict(name='Direction',type='vec2',value=[x,y])]))
    # four of them: alone or with the bodies of the others, and both once more as the light picture for slow computers (/trigger lite, see look/pick in logic.py): a quarter of the rays to the sun, no glow, no smoothing of edges
    def frame(L,alone):
        half=dict(width=480,height=270) if L else dict(width=960,height=540)
        return dict(targets=dict(cam=dict(width=4,height=1,persistent=True),turn=dict(width=4,height=1),body=dict(clear_color=0xffffff),hit={},**({} if L else dict(form={})),spots=dict(width=5,height=8),pose=dict(width=120,height=multi.SLOTS),grid=dict(width=64,height=64),data=dict(width=512,height=16),cone=dict(width=240,height=135),sun=half,soft=half,lit={},**({} if L else dict(clear={},a=small,b=small)),brass=dict(width=8,height=32,persistent=True),fresh=dict(width=8,height=32)),passes=[
            step(quad,'copy','data',t('In',main)),step(quad,'smooth','turn',t('Cam','cam'),t('Data','data')),step(quad,'same','cam',t('In','turn')),*[step(f'ultra:post/pose{k or ""}','pose','pose',t('In',main),tex('Anim','anim',40,sum(F)),tex('Land','land',town.T.NX+40,town.T.NZ)) for k in range(1 if alone else multi.SLOTS)],step(quad,'grid','grid',t('In','data')),step('ultra:post/case','case','fresh',t('In',main),t('Case','brass'),t('Pose','pose'),tex('Land','land',town.T.NX+40,town.T.NZ)),step(quad,'same','brass',t('In','fresh')),step('ultra:post/cone','cone','cone',t('In','data'),t('Pose','pose'),tex('Land','land',town.T.NX+40,town.T.NZ)),*[step('ultra:post/'+v,n,to,t('In',main),*more,t('Pose','pose'),tex('Land','land',town.T.NX+40,town.T.NZ)) for v,n,to,more in(
                ('outline','trace'+L,'hit',(t('Depth',main,True),t('Cone','cone'))),*([] if L else [('outline','form','form',(t('Hit','hit'),))]),('cast','cast'+L,'body',(t('Depth',main,True),t('Hit','hit'))),('spots','spots','spots',rays),('body','body'+L,'body',(*around,t('Hit','hit'),*([] if L else [t('Form','form')]),t('Spots','spots'))),('gun','gun','body',(t('Depth',main,True),t('Spots','spots'),*around,t('Hit','hit'),*arms)),
                *[p for k in range(1,1 if alone else multi.SLOTS) for p in((f'outline{k}',f'trace{k}'+L,'hit',(t('Depth',main,True),t('Body','body'))),*([] if L else [(f'outline{k}',f'form{k}','form',(t('Hit','hit'),))]),(f'spots{k}','spots','spots',rays),(f'body{k}',f'body{k}'+L,'body',(*around,t('Hit','hit'),*([] if L else [t('Form','form')]),t('Spots','spots'))),(f'gun{k}',f'gun{k}','body',(t('Depth',main,True),t('Spots','spots'),*around,t('Hit','hit'),*arms)))])],
            step('ultra:post/sun','sun'+L,'sun',*(around if L else ()),t('In',main),t('Depth',main,True),*rays,t('Pose','pose'),tex('Land','land',town.T.NX+40,town.T.NZ)),step(quad,'soft'+L,'soft',t('In','sun')),
            *[step(f'ultra:post/{n}',n+L,'lit',t('In',main),t('Sun','soft'),t('Body','body'),t('Depth',main,True),t('Grid','grid'),t('Pose','pose'),tex('Vol','vol',VOL[1],VOL[0],True),tex('Probe','probe',576,2560,True),tex('Land','land',town.T.NX+40,town.T.NZ),*([t('Case','fresh')] if n=='busy' else [])) for n in('light','busy')],
            *([] if L else [step(quad,'pane','clear',t('In','lit')),step(quad,'bright','a',t('In','clear',smooth=True)),step(quad,'blur','b',t('In','a',smooth=True),**way(1.,0.)),step(quad,'blur','a',t('In','b',smooth=True),**way(0.,1.))]),
            step('ultra:post/final','final'+L,main,t('In','lit' if L else 'clear',smooth=True),t('Data','data'),t('Cam','turn'),*([] if L else [t('Bloom','a',smooth=True)]),tex('Land','land',town.T.NX+40,town.T.NZ),tex('Town','town',town.C['map'].shape[1],town.C['map'].shape[0],True),tex('World','world',5120,3840,True),tex('Ui','ui',1024,1024,True))])
    for n,L in(('frame',''),('lite','_l')):
        for a in(0,1):data(u/f'post_effect/{n if not a else "alone" if not L else "lite_alone"}.json',frame(L,a))
# what belongs to the town and not to the game: heights, tiles, solids, panes, seats, lanes, and the pieces that are put round a player and taken away. Names as in the code; they go to a pack of their own and are called map:...
CALL=re.compile(r'(?<=function )ultra:(\S+)')
def split(F):
    """The functions of the game and those of the town, with every call written out as map: or ultra:."""
    M={n for n in F if mc.MAP.match(n)};by={}
    for n,l in F.items():
        for c in l:
            for g in CALL.findall(c):by.setdefault(g,set()).add(n)
    M|={n for n in F if n[:2]=='f/' and n in by and all(k in M or k[:2]=='f/' and by.get(k,{0})<=M for k in by[n])}      # what mc.fold has taken out of them alone
    name=lambda m:('map:' if m[1] in M or '$' in m[1] and mc.MAP.match(m[1]) else 'ultra:')+m[1];o=({},{})
    for n,l in F.items():o[n in M][n]=[CALL.sub(name,c) if 'function ' in c else c for c in l]
    return o
def datapack(to):
    """Two packs: ultra is the game, ultra_map the town. The town is loaded first."""
    dp=to/'ultra';mp=to/'ultra_map'
    for d,t in((dp,NAME),(mp,NAME+' map')):data(d/'pack.mcmeta',dict(pack=dict(min_format=[121,0],max_format=[121,0],description=t)))
    for n in('load','tick'):data(dp/f'data/minecraft/tags/function/{n}.json',dict(values=['ultra:'+n]))
    data(mp/'data/minecraft/tags/function/load.json',dict(values=['map:setup']))
    F=mc.fold(logic.functions());G,M=split(F)
    for d,H in((dp/'data/ultra',G),(mp/'data/map',M)):
        for n,l in H.items():text(d/f'function/{n}.mcfunction','\n'.join(l)+'\n')
    p=logic.predicates()
    for n,o in logic.ADVANCE.items():data(dp/f'data/ultra/advancement/{n}.json',o)
    for n,o in p.items():data(dp/f'data/ultra/predicate/{n}.json',o)
    data(dp/'data/ultra/item_modifier/skin.json',dict(type='minecraft:fill_player_head',entity='this'))
    print('functions',len(G),'+',len(M),'commands',sum(map(len,F.values())))
def pack(base,file):
    with zipfile.ZipFile(file,'w',zipfile.ZIP_DEFLATED) as z:
        for f in sorted(base.rglob('*')):
            if f.is_file():z.write(f,f.relative_to(base.parent if base==OUT else base))
def dataversion(d):i=d.index(b'\3\0\x0bDataVersion')+14;return struct.unpack('>i',d[i:i+4])[0]
def level():
    p=OUT/'level.dat';d=gzip.decompress(p.read_bytes());st=lambda s:struct.pack('>H',len(s.encode()))+s.encode()
    d=swap(d,st('SONDE  /  ESCAPE'),st(NAME));d=swap(d,b'\0\0\0\2'+st('vanilla')+st('file/sonde'),b'\0\0\0\3'+st('vanilla')+st('file/ultra_map')+st('file/ultra'));d=swap(d,struct.pack('>4i',3,0,100,-19),struct.pack('>4i',3,0,0,0));p.write_bytes(gzip.compress(d))
    # whoever opens the world for the first time holds the third slot (empty hands): the player's file is there already, under the number the world gives to its owner
    n=b'\0\4Data';i=d.index(b'\x0a'+n)+7;own=(0x756c7472,0x614d8000,-0x7fffffff,1);d=d[:i]+b'\x0b'+st('singleplayer_uuid')+struct.pack('>5i',4,*own)+d[i:];p.write_bytes(gzip.compress(d))
    tag=lambda t,k,v:bytes([t])+st(k)+v;x,y,z=(.5,65.,.5);me=tag(3,'DataVersion',struct.pack('>i',dataversion(d)))+tag(9,'Pos',b'\6'+struct.pack('>i3d',3,x,y,z))+tag(9,'Rotation',b'\5'+struct.pack('>i2f',2,0.,0.))+tag(8,'Dimension',st('minecraft:overworld'))+tag(3,'playerGameType',struct.pack('>i',2))+tag(3,'SelectedItemSlot',struct.pack('>i',2))+tag(5,'Health',struct.pack('>f',20.))+tag(3,'foodLevel',struct.pack('>i',20))
    h=b''.join(struct.pack('>i',v) for v in own).hex();f=OUT/f'players/data/{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:]}.dat';f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(gzip.compress(b'\x0a\0\0'+me+b'\0'))
    # an invisible floor at the height of the streets, for creative mode: 63 layers of air, one of barriers
    p=OUT/'data/minecraft/world_gen_settings.dat';d=gzip.decompress(p.read_bytes());lay=lambda n,h:st('block')+st('minecraft:'+n)+b'\3'+st('height')+struct.pack('>i',h)
    d=swap(d,lay('air',1),lay('air',63));d=swap(d,lay('air',67),lay('barrier',1));p.write_bytes(gzip.compress(d))
if __name__=='__main__':
    work=ROOT/'generated'
    for d in(work,OUT):
        if d.exists():shutil.rmtree(d)
    say=lambda s:print('--',s,flush=True)
    work.mkdir();say('모델과 셰이더');resources(work/'resourcepack');say('데이터팩: 명령과 점수판');datapack(work/'datapacks');say('월드 폴더')
    shutil.copytree(ROOT/'template',OUT);level();shutil.copytree(work/'datapacks',OUT/'datapacks');(OUT/'resourcepacks').mkdir()
    pack(work/'resourcepack',OUT/'resourcepacks/resources.zip')
    shutil.rmtree(work)
    say('dist/ULTRA.zip');pack(OUT,ROOT/'dist/ULTRA.zip')
