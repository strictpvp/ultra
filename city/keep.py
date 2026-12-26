"""What was worked out before and still holds. Every result has a number made of all that it depends on: the thing itself and whatever lies round it.
Only what has no result under its number is worked out again. Kept in work/keep, which can be deleted at any time."""
import hashlib,inspect
from pathlib import Path
import numpy as np
DIR=Path(__file__).parent/'work/keep';U=np.uint64
def mix(*a):
    """One number of 64 bits for every row of the columns a (whole numbers)."""
    h=U(1469598103934665603)
    for v in a:h=(h^np.asarray(v).astype(np.int64).view(U) if np.asarray(v).dtype!=U else h^v)*U(0x9E3779B97F4A7C15);h=h^(h>>U(29));h=h*U(0xBF58476D1CE4E5B9);h=h^(h>>U(32))
    return h
def names(P,*more):
    """A number for every face: corners to a tenth of a millimetre, and what else is given."""
    return mix(*np.round(np.asarray(P,float).reshape(len(P),-1)*1e4).T,*[c for m in more for c in np.asarray(m).reshape(len(P),-1).T])
def rule(*a):
    """A number for the code (functions, files) and the settings something was worked out with."""
    h=hashlib.sha1()
    for x in a:h.update(x.read_bytes() if isinstance(x,Path) else inspect.getsource(x).encode() if callable(x) else repr(x).encode())
    return U(int(h.hexdigest()[:15],16))
class Round:
    """What lies round a place: at(x,z) is a number that changes with every face (lo, hi: its corners, x and z) that reaches to within r of the square of c metres the place is in."""
    def __init__(s,r,c=2.,x0=-200.,z0=-140.,x1=200.,z1=140.):s.r,s.c,s.n=int(np.ceil(r/c)),c,None;s.x0,s.z0=x0,z0;s.w=(int((x1-x0)/c)+1,int((z1-z0)/c)+1);s.d=np.zeros((s.w[0]+1,s.w[1]+1),U)
    def add(s,name,x0,z0,x1,z1):
        a=lambda v,o,m,e:np.clip(np.floor((np.asarray(v)-o)/s.c).astype(int)+e,0,m)
        i0,j0,i1,j1=a(x0,s.x0,s.w[0],-s.r),a(z0,s.z0,s.w[1],-s.r),a(x1,s.x0,s.w[0],s.r+1),a(z1,s.z0,s.w[1],s.r+1);n=mix(name)
        for i,j,g in((i0,j0,n),(i1,j1,n),(i0,j1,U(0)-n),(i1,j0,U(0)-n)):np.add.at(s.d,(i,j),g)
        s.n=None;return s
    def faces(s,name,P):return s.add(name,P[...,0].min(1),P[...,2].min(1),P[...,0].max(1),P[...,2].max(1))
    def at(s,x,z):
        if s.n is None:s.n=np.cumsum(np.cumsum(s.d,0),1)
        i,j=[np.clip(np.floor((np.asarray(v)-o)/s.c).astype(int),0,m-1) for v,o,m in((x,s.x0,s.w[0]),(z,s.z0,s.w[1]))];return s.n[i,j]
def recall(name,key,work,size=None):
    """Results for the numbers key. work(i): the results of those in places i. All of one shape, or with size (how many rows each has) all rows behind each other."""
    f=DIR/(name+'.npz');key=np.asarray(key,U);n=len(key);one=size is None;size=np.ones(n,int) if one else np.asarray(size,int);at=np.r_[0,np.cumsum(size)];old=np.full(n,-1)
    if f.exists():
        z=np.load(f);k,s,v=z['key'],z['size'],z['value'];a=np.r_[0,np.cumsum(s)];o=np.argsort(k,kind='stable');w=np.searchsorted(k[o],key)
        if len(k):w=o[np.minimum(w,len(k)-1)];old=np.where((k[w]==key)&(s[w]==size),w,-1)
    new=np.flatnonzero(old<0);r=np.asarray(work(new)) if len(new) or not f.exists() or not len(k) else v[:0];out=np.zeros((at[-1],*r.shape[1:]),r.dtype)
    rows=lambda a,q,s:np.repeat(a[q]-np.r_[0,np.cumsum(s)[:-1]],s)+np.arange(s.sum()) if len(q) else np.zeros(0,int)
    h=np.flatnonzero(old>=0);out[rows(at,new,size[new])]=r
    if len(h):out[rows(at,h,size[h])]=v[rows(a,old[h],size[h])]
    if len(new) or len(k)!=n:DIR.mkdir(exist_ok=True);np.savez(f,key=key,size=size,value=out)
    print(f'  {name}: {len(new)} of {n} worked out anew',flush=True);return out
