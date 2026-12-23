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
    k=int(3*s);w=np.exp(-.5*(np.arange(-k,k+1)/s)**2);w/=w.sum();q=np.pad(p,((k,k),(0,0)),mode='wrap' if closed else 'edge');return np.stack([np.convolve(q[:,i],w,'valid') for i in(0,1)],1)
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
    cost=np.where(free,1+1.2*np.clip(.9-dist,0,1),np.inf)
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
            sg=1 if s else -1;x0=-130. if k=='L' else town.SRC[k]+5.2;x1=(141.5 if s else 126.) if k=='R' else town.SRC[k]+64-5.2;P=[(x0,7.7*sg),(x1,7.7*sg),(x1,36.8*sg),(x0,36.8*sg)];l=[]
            for a,b in zip(P,P[1:]+P[:1]):l+=way(a,b)[:-1]
            p=resample(soften(resample(np.array(l),.25),3.),1.5)
            for d in(0,1):
                v=p if d==0 else p[::-1];t=tangent(v);w=v+np.stack([-t[:,1],t[:,0]],1)*.35                 # everybody keeps to the right a little
                iy=((w[:,1]+64)/q).astype(int);ix=((w[:,0]+144)/q).astype(int);w=np.where(free[iy,ix][:,None],w,v)
                y=np.zeros(len(w))
                for b in town.BOXES:
                    if b[5]<.35:y=np.where((w[:,0]>b[0])&(w[:,0]<b[2])&(w[:,1]>b[1])&(w[:,1]<b[3]),np.maximum(y,b[5]),y)
                g=np.roll(w,-1,0)-w;out[town.code(k,s)*2+d]=np.stack([w[:,0],w[:,1],y,yaw(g[:,0],g[:,1])],1)
    return [out[i] for i in range(20)]
# --- on wheels, in the world
def drives():
    R=T.RING.p[:-1];L=dict((n,P.p) for n,P in T.ROAD);o=[]
    def ring(a,b,sign):
        i,j=[int(np.argmin(np.hypot(*(R-np.array(q)).T))) for q in(a,b)];n=len(R);k=[(i+sign*m)%n for m in range((sign*(j-i))%n+1)];return R[k]
    def add(parts,both=True):
        """parts: (points, lane offset, m/s)"""
        P=[];O=[];V=[]
        for p,off,v in parts:
            p=np.array(p,float);q=resample(p,1.,False);P.append(q);O+= [off]*len(q);V+=[v]*len(q)
        P=np.concatenate(P);O=np.array(O,float);V=np.array(V,float)
        for r in(0,1) if both else (0,):
            p,off,v=(P,O,V) if r==0 else (P[::-1],O[::-1],V[::-1]);k=np.r_[True,np.hypot(*np.diff(p,axis=0).T)>.3];p,off,v=p[k],off[k],v[k]
            c=soften(p,3.2);t=tangent(c);f=soften(np.stack([off,v],1),6.);w=c+np.stack([-t[:,1],t[:,0]],1)*f[:,:1];w=soften(w,1.5)
            l=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([w,w[:1]]),axis=0).T))];n=int(round(l[-1]/4.));s=np.linspace(0,l[-1],n+1)[:n];W=np.vstack([w,w[:1]]);x,z=[np.interp(s,l,W[:,i]) for i in(0,1)];vv=np.interp(s,l,np.r_[f[:,1],f[0,1]])
            d=np.stack([np.roll(x,-1)-x,np.roll(z,-1)-z],1);h=yaw(*d.T);turn=np.abs((np.roll(h,-1)-h+180)%360-180);cap=np.sqrt(3.2/np.maximum(np.radians(turn)/4.,1e-3));vv=np.minimum(vv,np.maximum(cap,3.8))
            for _ in range(8):vv=np.minimum(vv,np.roll(vv,-1)+1.6)                    # slow down before a bend
            m=(np.roll(d,1,0)+d)/2;h=yaw(*m.T);o.append(np.stack([x,z,T.height(x,z),h,vv],1))
    def block(x0,z0,x1,z1,v=9.):add([([(x0,z0),(x1,z0)],1.8,v),([(x1,z0),(x1,z1)],1.8,v*.8),([(x1,z1),(x0,z1)],1.8,v),([(x0,z1),(x0,z0)],1.8,v*.8)])
    for a in((-192,-128,192,0),(-256,0,128,128),(-128,-128,256,128),(-192,-41.5,64,41.5),(0,86.5,256,169.5),(-256,-169.5,0,-86.5),(64,-41.5,192,128),(-128,41.5,0,169.5),(448,448,704,489.5),(512,406.5,640,448),(-832,-448,-576,-406.5),(-768,-489.5,-640,-448)):block(*a)
    E,W=(986.4,0),(-986.4,0);main=[(-304,0),(304,0)]
    for s in(1,-1):add([(main,1.8,10.),(L['east'],1.8,14.),(ring(E,W,-s),5.4,20.),(L['west'][::-1],1.8,14.)])   # over the ring road, south or north of the town
    add([([(192,192),(192,0)],1.8,8.),([(192,0),(304,0)],1.8,10.),(L['east'],1.8,14.),(ring(E,(986.4,380),-1),5.4,18.),(L['harbour east'][::-1],1.8,13.),([(752,448),(400,448)],1.8,10.),(L['harbour west'],1.8,13.)])
    add([([(-192,-192),(-192,0)],1.8,8.),([(-192,0),(-304,0)],1.8,10.),(L['west'],1.8,14.),(ring(W,(-986.4,-380),-1),5.4,18.),(L['hill west'][::-1],1.8,13.),([(-880,-448),(-528,-448)],1.8,10.),(L['hill east'],1.8,13.)])
    return o
def ways():
    f=Path(__file__);src=[f,f.parent/'city/work/city.npz',f.parent/'city/work/outer.npz',f.parent/'city/terrain.py']
    if KEEP.exists() and KEEP.stat().st_mtime>max(p.stat().st_mtime for p in src):z=np.load(KEEP);return [[z[f'{k}{i}'] for i in range(int(z['n'+k]))] for k in 'wd']
    w,d=walks(),drives();np.savez_compressed(KEEP,nw=len(w),nd=len(d),**{f'w{i}':a for i,a in enumerate(w)},**{f'd{i}':a for i,a in enumerate(d)});return w,d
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
