"""Seen from the streets, the alleys and the roofs: where does the view hit the back of a face (which the game does not draw)? python3 tools/slits.py"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from leaks import L,P,mat,B,H,K,D,AREA,thin,name,MAT
r=np.random.default_rng(3);n=26000;o=np.stack([r.uniform(-143,143,n),np.zeros(n),r.uniform(-63,63,n)],1);h=np.full(n,.15);inside=np.zeros(n,bool)
for b in B:
    i=(o[:,0]>b[0]-.3)&(o[:,0]<b[2]+.3)&(o[:,2]>b[1]-.3)&(o[:,2]<b[3]+.3)
    if b[5]<.5 or b[4]>3.4:continue
    inside|=i
for q in H:i=(o[:,0]>q[0])&(o[:,0]<q[2])&(o[:,2]>q[1])&(o[:,2]<q[3]);inside|=i
o[:,1]=h+r.uniform(.4,2.4,n);o=o[~inside][:7000]
up=[]                                                                             # and from the roofs
for q in H:k=12;u=np.stack([r.uniform(q[0]+.5,q[2]-.5,k),np.full(k,q[4]+1.6),r.uniform(q[1]+.5,q[3]-.5,k)],1);up.append(u)
up=np.concatenate(up);w=np.zeros(len(up),bool)
for b in B:w|=(up[:,0]>b[0]-.27)&(up[:,0]<b[2]+.27)&(up[:,2]>b[1]-.27)&(up[:,2]<b[3]+.27)&(up[:,1]-1.6<b[5]-.05)&(up[:,1]>b[4])
o=np.concatenate([o,up[~w]]);out={};tot=0
for a in range(0,len(o),700):
    s=o[a:a+700];e=D[r.permutation(len(D))[:450]];f=np.repeat(s,len(e),0);d=np.tile(e,(len(s),1));q,far,back=L.first(f,d,P,thin);bad=back&(q>=0)&(mat[np.maximum(q,0)]!=MAT['glass'])&(far<60)
    near=(back&(far<.35)).reshape(len(s),-1).mean(1)>.03;bad&=~np.repeat(near,len(e));tot+=len(d)
    p=f+d*far[:,None]
    for w,v,i in zip(p[bad],f[bad],q[bad]):
        g=[k for k,z in enumerate(H) if z[0]-1.7<w[0]<z[2]+1.7 and z[1]-1.7<w[2]<z[3]+1.7][:1];g=g[0] if g else -1;z=H[g] if g>=0 else (0,0,0,0);out.setdefault((K[g] if g>=0 else 'street',name(i),*np.round((w-(z[0],0,z[1]))/1.2).astype(int).tolist()),[]).append((w,v,g))
print('rays',tot,'backs seen',sum(map(len,out.values())),'places',len(out))
for k,v in sorted(out.items(),key=lambda x:-len(x[1]))[:40]:print(len(v),k[0],k[1],'house',v[0][2],'at',v[0][0].round(2).tolist(),'from',v[0][1].round(1).tolist())
