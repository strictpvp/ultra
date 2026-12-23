"""Where can somebody inside a house look out through a gap, or see the back of a face (which the game does not draw)? python3 tools/leaks.py [house numbers]"""
import sys,os
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'city'))
import lining as L
from shapes import MAT
C=np.load(L.HERE/'work/city.npz');P=C['s_P'].astype(float);mat=C['s_mat'];B=C['boxes'];H=C['houses'];K=C['roomk'].tolist();names=list(MAT);AREA=np.linalg.norm(np.cross(P[:,2]-P[:,0],P[:,3]-P[:,1]),axis=1)/2;thin=(mat==MAT['leaf']);D=L.ball(900)
name=lambda i:names[mat[i]] if mat[i]<len(names) else int(mat[i])
def leaks(h,say=True):
    w=L.walk(H[h],B);x0,z0,x1,z1,top=H[h][:5];w=w[w[:,1]<top-1.];top+=2.7*(K[h]=='villa' and top<12);r=np.random.default_rng(1);lv=np.unique(w[:,1].round(1));w=w[r.permutation(len(w))[:260]]
    if not len(w):print(h,K[h],'cannot be entered');return []
    o=np.concatenate([np.repeat(w+(0,e,0),len(D),0) for e in(1.62,.9)]);d=np.tile(D,(2*len(w),1));q,far,back=L.first(o,d,P,thin);p=o+d*np.where(q<0,400,far)[:,None]
    inv=1/np.where(np.abs(d)<1e-9,1e-9,d);tx=np.where(d[:,0]>0,(x1-o[:,0])*inv[:,0],(x0-o[:,0])*inv[:,0]);tz=np.where(d[:,2]>0,(z1-o[:,2])*inv[:,2],(z0-o[:,2])*inv[:,2]);ty=np.where(d[:,1]>0,(top-o[:,1])*inv[:,1],(-.2-o[:,1])*inv[:,1]);t=np.minimum(np.minimum(tx,tz),ty);leave=(far>t+.25)|(q<0);e=o+d*t[:,None]
    front=(C['rooms'][h][2]>0)==(d[:,2]<0);n=0                                       # rough: the street side
    pane=(q>=0)&(mat[q]==MAT['glass']);near=(back&(far<.3)).reshape(2*len(w),-1).mean(1)>.04;near=np.repeat(near,len(D));bad=(back&~leave&~pane&~near&(AREA[q]>.03))|leave&~((tz<=t+1e-6)&(e[:,1]<3.7));out=[]
    kind=np.where(leave,1,0)[bad];at=np.where(leave[:,None],e,p)[bad];ey=o[bad];qi=q[bad];key={}
    for a,k,s,i in zip(at,kind,ey,qi):key.setdefault((int(k),*np.floor(a/.8).astype(int)),[]).append((a,s,i))
    ins={}
    for a,i in zip(p[near&back&(far<.3)],q[near&back&(far<.3)]):ins.setdefault(tuple(np.floor((a-(x0,0,z0))/.6).astype(int)),set()).add(name(i))
    l=sorted(key.items(),key=lambda v:-len(v[1]))
    if say:
        print(h,K[h],'floors reached',lv.tolist()[:20],'places',len(w),'bad rays',bad.sum(),'of',len(bad))
        for a,m in list(ins.items())[:12]:print('   head can stand inside',[round(float(v)*.6+.3,1) for v in a],m)
        for k,v in [u for u in l if len(u[1])>2][:14]:
            a=np.mean([u[0] for u in v],0);s=v[0][1];i=v[0][2];print('  ','OUT ' if k[0] else 'BACK',len(v),'at',(a-(x0,0,z0)).round(2).tolist(),'seen from',(s-(x0,0,z0)).round(2).tolist(),'' if k[0] else name(i))
    return l
if __name__=='__main__':
    hs=[int(a) for a in sys.argv[1:]] or range(len(K))
    for h in hs:leaks(h)
