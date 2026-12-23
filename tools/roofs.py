"""Do the roofs block where something stands, and only there? Compares what is seen from above with the solids: python3 tools/roofs.py [house numbers]"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.parent/'city'))
import lining as L
from shapes import MAT
C=np.load(L.HERE/'work/city.npz');P=C['s_P'].astype(float);mat=C['s_mat'];B=C['boxes'].astype(float);H=C['houses'];K=C['roomk'].tolist();NAME=list(MAT);S=.25
AREA=np.linalg.norm(np.cross(P[:,2]-P[:,0],P[:,3]-P[:,1]),axis=1)/2;soft=np.isin(mat,[MAT['leaf']])
def tops(h):
    """Seen and solid height of every column over a house, from 3 m up."""
    x0,z0,x1,z1=H[h][:4];X,Z=np.meshgrid(np.arange(x0+S/2,x1,S),np.arange(z0+S/2,z1,S),indexing='ij');o=np.stack([X.ravel(),np.full(X.size,90.),Z.ravel()],1);d=np.tile((1e-4,-1.,1e-4),(len(o),1));q,far,back=L.first(o,d,P,soft)
    see=np.where(q<0,0,90-far);b=B[(B[:,0]<x1)&(B[:,2]>x0)&(B[:,1]<z1)&(B[:,3]>z0)];hard=np.zeros(len(o))
    for c in b:i=(o[:,0]>c[0])&(o[:,0]<c[2])&(o[:,2]>c[1])&(o[:,2]<c[3]);hard[i]=np.maximum(hard[i],c[5])
    return X.shape,see.reshape(X.shape),hard.reshape(X.shape),q.reshape(X.shape)
def check(h):
    s,see,hard,q=tops(h);out=[]
    for what,bad in(('walks through',(see-hard>.45)&(see>3)),('blocked by nothing',(hard-see>.3)&(hard>3))):
        left=bad.copy()
        while left.any():
            i,j=np.argwhere(left)[0];st=[(i,j)];left[i,j]=False;g=[]
            while st:
                a,b=st.pop();g.append((a,b))
                for u,v in((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                    if 0<=u<s[0] and 0<=v<s[1] and left[u,v]:left[u,v]=False;st.append((u,v))
            g=np.array(g)
            if len(g)>3:u=tuple(g.T);out.append((what,round(len(g)*S*S,1),(g.min(0)*S).tolist(),((g.max(0)+1)*S).tolist(),round(float(np.median(see[u])),2),round(float(np.median(hard[u])),2),NAME[int(np.bincount(mat[q[u]]).argmax())]))
    return out
if __name__=='__main__':
    n=0
    for h in [int(a) for a in sys.argv[1:]] or range(len(K)):
        o=check(h);n+=len(o)
        if o:print(h,K[h],'top',float(H[h][4]));[print('  ',*v) for v in sorted(o,key=lambda v:-v[1])[:8]]
    print('places',n)
