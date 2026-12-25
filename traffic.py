"""Ways that are worked out beforehand: rounds on foot about every block of the baked town, and rounds for cars over the whole map."""
import heapq
from pathlib import Path
import numpy as np
import town
T=town.T;C=town.C;KEEP=Path(__file__).parent/'city/work/ways.npz'
yaw=lambda dx,dz:np.degrees(np.arctan2(-dx,dz))                                        # as Minecraft counts it
def resample(p,step,closed=True):
    if closed:p=np.vstack([p,p[:1]])
    l=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];n=max(int(round(l[-1]/step)),3);t=np.linspace(0,l[-1],n+1)[:n if closed else n+1];return np.stack([np.interp(t,l,p[:,k]) for k in(0,1)],1)
def soften(p,s,closed=True):
    k=int(3*s);w=np.exp(-.5*(np.arange(-k,k+1)/s)**2);w/=w.sum();q=np.pad(p,((k,k),(0,0)),mode='wrap' if closed else 'edge');return np.stack([np.convolve(q[:,i],w,'valid') for i in range(q.shape[1])],1)
def tangent(p):d=np.roll(p,-1,0)-np.roll(p,1,0);return d/np.maximum(np.hypot(*d.T),1e-9)[:,None]
# --- on foot, in the frame of the baked town
def walks():
    q=.25;W,D=int(288/q),int(128/q);free=np.ones((D,W),bool);cx=-144+q*(np.arange(W)+.5);cz=-64+q*(np.arange(D)+.5);r=.33
    def block(x0,z0,x1,z1):free[np.ix_((cz>z0-r)&(cz<z1+r),(cx>x0-r)&(cx<x1+r))]=False
    for b in town.BOXES:
        if b[4]<1.7 and b[5]>.45:block(*b[:4])
    for n,(x,y,z,t) in zip(C['place_name'].tolist(),C['place'].tolist()):
        if y<.5:a,_,c,_=town.HULL[n];k=abs(np.sin(np.radians(t)));m=abs(np.cos(np.radians(t)));block(x-a*m-c*k,z-c*m-a*k,x+a*m+c*k,z+c*m+a*k)
    dist=np.where(free,9.,0.)                                                          # distance to the next obstacle, so that the way keeps clear of them
    for _ in range(6):
        n=dist.copy()
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0)):n=np.minimum(n,np.roll(dist,(dy,dx),(0,1))+q)
        dist=n
    pave=np.zeros((D,W),bool)                                                          # the kerb runs round everything that is no carriageway
    for b in town.BOXES:
        if .03<b[5]<.35:pave[np.ix_((cz>b[1]+.25)&(cz<b[3]-.25),(cx>b[0]+.25)&(cx<b[2]-.25))]=True
    cost=np.where(free,np.where(pave,1.,9.)+1.2*np.clip(.9-dist,0,1),np.inf)
    def way(a,b):
        cell=lambda p:(int((p[1]+64)/q),int((p[0]+144)/q))
        def open_(c):
            if free[c]:return c
            y,x=np.nonzero(free);i=np.argmin((y-c[0])**2+(x-c[1])**2);return int(y[i]),int(x[i])
        s,e=open_(cell(a)),open_(cell(b));best={s:0.};came={};heap=[(0.,s)]
        while heap:
            f,u=heapq.heappop(heap)
            if u==e:break
            for dy,dx in((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)):
                v=(u[0]+dy,u[1]+dx)
                if not(0<=v[0]<D and 0<=v[1]<W) or not free[v]:continue
                g=best[u]+cost[v]*(1.414 if dy and dx else 1)
                if g<best.get(v,1e18):best[v]=g;came[v]=u;heapq.heappush(heap,(g+np.hypot(v[0]-e[0],v[1]-e[1]),v))
        o=[e]
        while o[-1]!=s:o.append(came[o[-1]])
        return [(cx[x],cz[y]) for y,x in o[::-1]]
    out={}
    for k in 'LABCR':
        for s in(0,1):
            sg=1 if s else -1;x0=-130. if k=='L' else town.SRC[k]+6.7;x1=(141.5 if s else 126.) if k=='R' else town.SRC[k]+64-6.7;P=[(x0,7.7*sg),(x1,7.7*sg),(x1,36.8*sg),(x0,36.8*sg)];l=[]
            for a,b in zip(P,P[1:]+P[:1]):l+=way(a,b)[:-1]
            p=resample(soften(resample(np.array(l),.25),2.4),1.5)
            for d in(0,1):
                v=p if d==0 else p[::-1];t=tangent(v);w=v+np.stack([-t[:,1],t[:,0]],1)*.35                 # everybody keeps to the right a little
                iy=((w[:,1]+64)/q).astype(int);ix=((w[:,0]+144)/q).astype(int);iv,jv=((v[:,1]+64)/q).astype(int),((v[:,0]+144)/q).astype(int);w=np.where((free[iy,ix]&(pave[iy,ix]|~pave[iv,jv]))[:,None],w,v)
                y=np.zeros(len(w))
                for b in town.BOXES:
                    if b[5]<.35:y=np.where((w[:,0]>b[0])&(w[:,0]<b[2])&(w[:,1]>b[1])&(w[:,1]<b[3]),np.maximum(y,b[5]),y)
                g=np.roll(w,-1,0)-w;out[town.code(k,s)*2+d]=np.stack([w[:,0],w[:,1],y,yaw(g[:,0],g[:,1])],1)
    return [out[i] for i in range(20)]
# --- on wheels, in the world
MID=[]                                                                                 # the middle of every road the rounds use
def roads():
    """The roads as a net for whoever chases somebody: points (x, z, way bent there 0/1), for each pair the next point on the way, and the nearest point of every 32 m square."""
    drives();Q=np.concatenate(MID);grid={};pts=[];ids=[]
    def near(p,r):
        c=(int(p[0]//8),int(p[1]//8));l=[k for a in(-1,0,1) for b in(-1,0,1) for k in grid.get((c[0]+a,c[1]+b),())];l=[(np.hypot(*(pts[k]-p)),k) for k in l];return min(l)[1] if l and min(l)[0]<r else None
    E={}
    for q in MID:                                                                      # a fine net first: a point every 4 m, shared by all that run along there
        last=None
        for p in q[::4].tolist()+[q[-1].tolist()]:
            p=np.array(p);k=near(p,3.9)
            if k is None:k=len(pts);pts.append(p);grid.setdefault((int(p[0]//8),int(p[1]//8)),[]).append(k)
            if last is not None and last!=k:E.setdefault(last,set()).add(k);E.setdefault(k,set()).add(last)
            last=k
    P=np.array(pts);keep={k for k in E if len(E[k])!=2}
    if not keep:keep={0}
    def bow(c):a,b=P[c[0]],P[c[-1]];d=b-a;l=np.hypot(*d);v=P[c]-a;return np.abs(v[:,0]*d[1]-v[:,1]*d[0])/l if l>1e-6 else np.hypot(*v.T)
    def split(c):                                                                      # a stretch of road: straight pieces of at most 70 m
        if len(c)<3:return
        e=bow(c);l=np.hypot(*(P[c[0]]-P[c[-1]]))
        if e.max()>1.1 or l>70:m=int(e.argmax()) if e.max()>1.1 else len(c)//2;m=min(max(m,1),len(c)-2);keep.add(c[m]);split(c[:m+1]);split(c[m:])
    done=set()
    for a in list(keep):
        for b in E[a]:
            c=[a,b]
            while c[-1] not in keep:c.append(next(k for k in E[c[-1]] if k!=c[-2]))
            if (c[-1],c[-2]) in done:continue
            done.add((a,b));split(c)
    ks=sorted(keep);no={k:i for i,k in enumerate(ks)};G=[{} for _ in ks]
    for a in ks:
        for b in E[a]:
            c=[a,b]
            while c[-1] not in keep:c.append(next(k for k in E[c[-1]] if k!=c[-2]))
            l=np.hypot(*np.diff(P[c],axis=0).T).sum()
            if c[-1]!=a:G[no[a]][no[c[-1]]]=min(l,G[no[a]].get(no[c[-1]],1e9))
    n=len(ks);step=np.tile(np.arange(n),(n,1))
    for t in range(n):                                                                 # the way back from every goal
        best=np.full(n,1e18);best[t]=0;h=[(0.,t)]
        while h:
            f,u=heapq.heappop(h)
            if f>best[u]:continue
            for v,l in G[u].items():
                if f+l<best[v]:best[v]=f+l;step[v,t]=u;heapq.heappush(h,(f+l,v))
        assert best.max()<1e17,'a road that leads nowhere'
    X=P[ks];cell=np.zeros((80,60),int)
    for i in range(80):
        for j in range(60):cell[i,j]=np.hypot(X[:,0]-T.X0-32*i-16,X[:,1]-T.Z0-32*j-16).argmin()
    return X,step,cell
def parked():
    """Whatever stands on the road for good: middle, direction, half length and half width."""
    o=[]
    for q in town.things():
        if q[1] in town.CARS or q[1] in('moto','scooter'):a=np.radians(q[6]);h=town.HULL[q[1]];o.append((q[3],q[5],np.sin(a),np.cos(a),h[2],h[0]))
    return np.array(o,float)
def blocked(x,z,h,K,room=.45,half=.97):
    """How far to the left a lane has to move at each of its points to pass what is parked in it."""
    need=np.zeros(len(x));g=np.radians(h);fx,fz=-np.sin(g),np.cos(g)
    for px,pz,sx,sz,l,w in K:
        k=np.flatnonzero(np.hypot(x-px,z-pz)<9.)
        if not len(k):continue
        a,b=px-x[k],pz-z[k];al=a*fx[k]+b*fz[k];sd=-a*fz[k]+b*fx[k];c=np.abs(sx*fx[k]+sz*fz[k]);s=np.sqrt(np.maximum(1-c*c,0));d=half+room-(sd-l*s-w*c)
        k,d=k[(np.abs(al)<l*c+w*s+2.6)&(sd>-w*c-l*s-half)&(d>0)],d[(np.abs(al)<l*c+w*s+2.6)&(sd>-w*c-l*s-half)&(d>0)];need[k]=np.maximum(need[k],d)
    return need
MAIN=1.72                                                                              # the main streets have room for parked cars on both sides, 3.25 m from the middle on
def drives():
    R=T.RING.p[:-1];L=dict((n,P.p) for n,P in T.ROAD);o=[];MID.clear();K=parked()
    def ring(a,b,sign):
        i,j=[int(np.argmin(np.hypot(*(R-np.array(q)).T))) for q in(a,b)];n=len(R);k=[(i+sign*m)%n for m in range((sign*(j-i))%n+1)];return R[k]
    def add(parts,both=True):
        """parts: (points, lane offset, m/s)"""
        P=[];O=[];V=[]
        for p,off,v in parts:
            p=np.array(p,float);q=resample(p,1.,False);MID.append(q);P.append(q);O+= [off]*len(q);V+=[v]*len(q)
        P=np.concatenate(P);O=np.array(O,float);V=np.array(V,float)
        for r in(0,1) if both else (0,):
            p,off,v=(P,O,V) if r==0 else (P[::-1],O[::-1],V[::-1]);k=np.r_[True,np.hypot(*np.diff(p,axis=0).T)>.3];p,off,v=p[k],off[k],v[k]
            c=soften(p,3.2);t=tangent(c);f=np.concatenate([soften(off[:,None],11.),soften(v[:,None],6.)],1);w=c+np.stack([-t[:,1],t[:,0]],1)*f[:,:1];w=soften(w,1.5)
            l=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([w,w[:1]]),axis=0).T))];n=int(round(l[-1]/4.));s=np.linspace(0,l[-1],n+1)[:n];W=np.vstack([w,w[:1]]);x,z=[np.interp(s,l,W[:,i]) for i in(0,1)];vv=np.interp(s,l,np.r_[f[:,1],f[0,1]])
            d=np.stack([np.roll(x,-1)-x,np.roll(z,-1)-z],1);h=yaw(*d.T);turn=np.abs((np.roll(h,-1)-h+180)%360-180);cap=np.sqrt(3.2/np.maximum(np.radians(turn)/4.,1e-3));vv=np.minimum(vv,np.maximum(cap,3.8))
            for _ in range(8):vv=np.minimum(vv,np.roll(vv,-1)+1.6)                    # slow down before a bend
            m=(np.roll(d,1,0)+d)/2;h=yaw(*m.T);b=blocked(x,z,h,K);q=b.copy()
            for k in(-2,-1,1,2):q=np.maximum(q,np.roll(b,k)*(1-.22*abs(k)))
            q=np.minimum(soften(q[:,None],.6)[:,0],3.3);g=np.radians(h);x,z=x+np.cos(g)*q,z+np.sin(g)*q;vv=np.where(q>.5,np.minimum(vv,6.),vv);d=np.stack([np.roll(x,-1)-x,np.roll(z,-1)-z],1);m=(np.roll(d,1,0)+d)/2;h=yaw(*m.T);o.append(np.stack([x,z,T.height(x,z),h,vv],1))
    def block(x0,z0,x1,z1,v=9.):l=lambda z:MAIN if z%64==0 else 1.8;add([([(x0,z0),(x1,z0)],l(z0),v),([(x1,z0),(x1,z1)],3.,v*.8),([(x1,z1),(x0,z1)],l(z1),v),([(x0,z1),(x0,z0)],3.,v*.8)])        # main streets 11 m wide, the crossing ones 12, back streets 7
    for a in((-192,-128,192,0),(-256,0,128,128),(-128,-128,256,128),(-192,-41.5,64,41.5),(0,86.5,256,169.5),(-256,-169.5,0,-86.5),(64,-41.5,192,128),(-128,41.5,0,169.5),(448,448,704,489.5),(512,406.5,640,448),(-832,-448,-576,-406.5),(-768,-489.5,-640,-448)):block(*a)
    E,W=(986.4,0),(-986.4,0);main=[([(-304,0),(-200,0)],2.8,10.),([(-200,0),(200,0)],MAIN,10.),([(200,0),(304,0)],2.8,10.)]
    # the motorway has three lanes each way, their middles 2.7, 6.3 and 9.8 m from the middle of the road; the rounds run in the middle one, car/way moves the cars to the others
    for s,u in((1,6.28),(-1,6.28)):add([*main,(L['east'],2.8,14.),(ring(E,W,-s),u,19.5),(L['west'][::-1],2.8,14.)])   # over the ring road, south or north of the town
    add([([(192,192),(192,0)],2.8,8.),([(192,0),(304,0)],2.8,10.),(L['east'],2.8,14.),(ring(E,(986.4,380),-1),6.28,18.5),(L['harbour east'][::-1],2.8,13.),([(752,448),(400,448)],2.8,10.),(L['harbour west'],2.8,13.)])
    add([([(-192,-192),(-192,0)],2.8,8.),([(-192,0),(-304,0)],2.8,10.),(L['west'],2.8,14.),(ring(W,(-986.4,-380),-1),6.28,21.),(L['hill west'][::-1],2.8,13.),([(-880,-448),(-528,-448)],2.8,10.),(L['hill east'],2.8,13.)])
    return o
def ways():
    f=Path(__file__);src=[f,f.parent/'city/work/city.npz',f.parent/'city/work/outer.npz',f.parent/'city/terrain.py']
    if KEEP.exists() and KEEP.stat().st_mtime>max(p.stat().st_mtime for p in src):z=np.load(KEEP);return [*[[z[f'{k}{i}'] for i in range(int(z['n'+k]))] for k in 'wd'],(z['rx'],z['rs'],z['rc'])]
    w,d,(x,s,c)=walks(),drives(),roads();np.savez_compressed(KEEP,rx=x,rs=s,rc=c,nw=len(w),nd=len(d),**{f'w{i}':a for i,a in enumerate(w)},**{f'd{i}':a for i,a in enumerate(d)});return w,d,(x,s,c)
if __name__=='__main__':
    import ui,sheet,cairo;w,d=walks(),drives()
    print('walks',[len(a) for a in w]);print('drives',[len(a) for a in d],'steepest %.3f'%max(np.abs(np.diff(a[:,2])).max()/4 for a in d),'speeds',[(round(a[:,4].min(),1),round(a[:,4].max(),1)) for a in d][:30:4])
    a=np.array(C['map']).copy();S=Path('/tmp')
    for i,p in enumerate(w):
        for x,z,y,h in p:u,v=int((x+144)*4),int((z+64)*4);a[v-1:v+2,u-1:u+2]=(255,90,60) if i%2 else (60,220,255)
    sheet.png(S/'walks.png',a);m=np.load(ui.W/'world.npy').copy()
    for i,p in enumerate(d):
        c=np.random.default_rng(i).integers(90,255,3)
        for x,z in p[:,:2]:u,v=int(x+1280),int(z+960);m[v-1:v+2,u-1:u+2]=c
    sheet.png(S/'drives.png',m[::2,::2]);sheet.png(S/'drives2.png',m[740:1180,940:1620])
