"""Props as rectangles for item models, corner shading (ambient occlusion) and one small distance volume per kind. Writes work/props.npz."""
from shapes import *
from props import P
from cars import DOOR,HINGE
import heapq,hashlib,keep
G=32
def rects(a,tol=1.5e-3):
    """Every piece lies in a rectangle; a face with two parallel sides is cut out of it by l and r (top, bottom). Other faces are halved into triangles.
    Returns centre, frame, size, cuts, tile uv and normals (in the frame) at the rectangle's corners, number of the face."""
    out=[]
    def frame(p):
        u=p[2]-p[1]
        if np.linalg.norm(u)<1e-6:u=p[3]-p[0]
        u=unit(u);n=np.cross(p[2]-p[1],p[0]-p[1])
        if np.linalg.norm(n)<1e-9:n=np.cross(p[3]-p[2],p[1]-p[2])
        if np.linalg.norm(n)<1e-9:n=np.cross(p[3]-p[0],p[0]-p[1])
        if np.linalg.norm(n)<1e-10:return None
        n=unit(n);return u,np.cross(n,u),n
    def add(i,p,T,N,test=True):
        f=frame(p)
        if f is None:return True
        u,v,n=f;U=p@u;V=p@v
        if test and (abs(V[0]-V[3])>tol or abs(V[1]-V[2])>tol or np.ptp(p@n)>tol or U[3]<U[0]-1e-4 or U[2]<U[1]-1e-4):return False
        u0,u1,v0,v1=U.min(),U.max(),V.min(),V.max();w,h=u1-u0,v1-v0
        if w<1e-5 or h<1e-5:return True
        F=np.stack([u,v,n],1);q=np.stack([(U-u0)/w,(V-v0)/h,np.ones(4)],1);X=np.linalg.lstsq(q,np.concatenate([T,N@F],1),rcond=None)[0];X=A((0,1,1),(0,0,1),(1,0,1),(1,1,1))@X;nn=X[:,2:];nn=nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-6)
        out.append((u*(u0+u1)/2+v*(v0+v1)/2+n*(p@n).mean(),F,w,h,((U[0]-u0)/w,(U[1]-u0)/w),((U[3]-u0)/w,(U[2]-u0)/w),X[:,:2],nn,i));return True
    for i,p in enumerate(a['P']):
        if add(i,p,a['T'][i],a['N'][i]):continue
        for t in((0,1,2),(0,2,3)):
            L=[np.linalg.norm(p[t[(k+1)%3]]-p[t[k]]) for k in range(3)];k=int(np.argmax(L));o=[t[(k+2)%3],t[k],t[(k+1)%3],t[(k+2)%3]];add(i,p[o],a['T'][i][o],a['N'][i][o],False)
    return out
def tris(a):return np.concatenate([a['P'][:,[0,1,2]],a['P'][:,[0,2,3]]])
import ctypes
from lining import RAYS,arr
def occluded(o,d,t,far):
    """Any hit within far for rays o,d (n,3)."""
    o,d,t=arr(o),arr(d),arr(t);hit=np.zeros(len(o),np.uint8);p=lambda a:a.ctypes.data_as(ctypes.c_void_p);RAYS.occluded(len(o),p(o),p(d),len(t),p(t),ctypes.c_double(far),p(hit));return hit.astype(bool)
def dist(pt,t):
    """Distance from points to triangles."""
    pt,t=arr(pt),arr(t);out=np.zeros(len(pt));p=lambda a:a.ctypes.data_as(ctypes.c_void_p);RAYS.dist(len(pt),p(pt),len(t),p(t),p(out));return out
SLACK=.03                                                                       # how far anything may move in the simple model: half a pixel from 40 m on
def simple(a):
    """What is left of a thing seen from 40 m and more: nothing that is hidden or finer than a third of a pixel, and neighbouring faces of one colour put together where that moves nothing by more than SLACK."""
    r=np.random.default_rng(2);p,no=a['P'],a['N'];f,K=len(p),96;n=np.cross(p[:,2]-p[:,0],p[:,3]-p[:,1]);area=np.linalg.norm(n,axis=1)/2;n=n/np.maximum(2*area,1e-12)[:,None];glass=a['mat']==MAT['glass'];u,v=r.random((2,f,K,1));q=(p[:,None,0]*(1-u)+p[:,None,3]*u)*(1-v)+(p[:,None,1]*(1-u)+p[:,None,2]*u)*v
    az=r.random((f,K))*2*np.pi;el=np.radians(r.random((f,K))*65-5);d=np.stack([np.cos(el)*np.cos(az),np.sin(el),np.cos(el)*np.sin(az)],-1);c=(d*n[:,None]).sum(-1);s=c>.02;half=lambda k:np.concatenate([p[k][:,[0,1,2]],p[k][:,[0,2,3]]]);see=np.zeros((2,f,K))
    for i,t in enumerate((half(~glass),half(glass))):see[i][s]=~occluded((q+n[:,None]*.004)[s],d[s],t,9.) if len(t) else 1
    big=lambda m:(m*np.maximum(c,0)).mean(1)*area;long=np.maximum(np.linalg.norm(p[:,2]-p[:,1],axis=1),np.linalg.norm(p[:,1]-p[:,0],axis=1));keep=(area/np.maximum(long,1e-6)>.009)&((big(see[0]*see[1])>1.2e-4)|(big(see[0])>1.2e-3))
    V={};at=lambda x:V.setdefault(tuple(np.round(x/.004).astype(int).tolist()),len(V));F={int(i):[[at(x) for x in p[i]],p[i],no[i],0.] for i in np.nonzero(keep)[0]};look={i:(int(a['mat'][i]),*np.round(a['tint'][i],3).tolist(),int(a['grp'][i])) for i in F};fine={MAT[k] for k in('sign','glow','rim')};E={}
    def edges(i):return [frozenset((F[i][0][k],F[i][0][(k+1)%4])) for k in range(4) if F[i][0][k]!=F[i][0][(k+1)%4]]
    for i in F:
        for e in edges(i):E.setdefault(e,set()).add(i)
    def off(x,a_,b):d=b-a_;return np.linalg.norm(x-a_-d*np.clip((x-a_)@d/max(d@d,1e-12),0,1))
    def join(i,j):
        A_,B=F[i],F[j];w=set(A_[0])&set(B[0])
        if look[i]!=look[j] or look[i][0] in fine or len(w)!=2 or len(set(A_[0]))<4 or len(set(B[0]))<4:return None
        k=[k for k in range(4) if {A_[0][k],A_[0][(k+1)%4]}==w];m=[m for m in range(4) if {B[0][m],B[0][(m+1)%4]}==w]
        if not k or not m:return None
        k,m=k[0],m[0];o=[(A_,(k+2)%4),(A_,(k+3)%4),(B,(m+2)%4),(B,(m+3)%4)];x=np.array([g[1][h] for g,h in o]);e=max(A_[3],B[3])+max(off(A_[1][k],x[1],x[2]),off(A_[1][(k+1)%4],x[3],x[0]));g=np.cross(x[2]-x[0],x[3]-x[1]);l=np.linalg.norm(g)
        if e>SLACK or l<1e-6 or min(np.cross(y[2]-y[0],y[3]-y[1])@g/l/max(np.linalg.norm(np.cross(y[2]-y[0],y[3]-y[1])),1e-9) for y in(A_[1],B[1]))<.8:return None
        return e,[[g[0][h] for g,h in o],x,np.array([g[2][h] for g,h in o]),e]
    H=[];tell=lambda i:[heapq.heappush(H,(z[0],i,j,id(F[i]),id(F[j]))) for e in edges(i) for j in E[e] if j!=i for z in[join(i,j)] if z]
    for i in list(F):tell(i)
    while H:
        _,i,j,u,v=heapq.heappop(H)
        if i not in F or j not in F or id(F[i])!=u or id(F[j])!=v:continue
        z=join(i,j)
        for k in(i,j):
            for e in edges(k):E[e].discard(k)
        old.append(F.pop(j));old.append(F[i]);F[i]=z[1]                          # kept, so that no new one gets their number
        for e in edges(i):E.setdefault(e,set()).add(i)
        tell(i)
    i=np.array(sorted(F));q=np.array([F[k][1] for k in i]);T_=a['T'][i].copy()
    for m,k in enumerate(i):
        if F[k][3]>0:w=q[m][2]-q[m][1];w=unit(w if np.linalg.norm(w)>1e-6 else q[m][3]-q[m][0]);h=np.cross(np.cross(q[m][2]-q[m][0],q[m][3]-q[m][1]),w);h=h/max(np.linalg.norm(h),1e-9);T_[m]=np.stack([q[m]@w,q[m]@h],1)
    return dict(P=q,N=np.array([F[k][2] for k in i]),T=T_,mat=a['mat'][i],tint=a['tint'][i],grp=a['grp'][i])
old=[]
def one(n):
    """The model, and as n_ the one for far away."""
    a=P[n]['mesh'].arrays();o,v=model(n,a,a,4e-3 if P[n]['kind']=='car' else 1.5e-3);b=simple(a);o.update({n+'_'+k[len(n):]:x for k,x in model(n,b,a,.02,.008)[0].items() if k!=n+'_lim'});return o,v
def model(n,a,whole,tol,more=0.):
    r=np.random.default_rng(1);R=rects(a,tol);t=tris(whole);m=len(R);o=[];d=[];K=24
    for c,F,w,h,l,rr,*_ in R:
        for x,y in((-1,1),(-1,-1),(1,-1),(1,1)):
            k=(l[0]+rr[0])/2 if y>0 else (l[1]+rr[1])/2;e=l if x<0 else rr;xx=(e[0] if y>0 else e[1]);xx=xx+(k-xx)*.12-.5;z=F@A(xx*w,y*h*.44,0)+c+F[:,2]*.004;s=r.random((K,2));ph=s[:,0]*2*np.pi;ra=np.sqrt(s[:,1]);o.append(np.repeat(z[None],K,0));d.append(np.stack([ra*np.cos(ph),ra*np.sin(ph),np.sqrt(1-s[:,1])],1)@F.T)
    ao=1-occluded(np.concatenate(o),np.concatenate(d),t,.6).reshape(m,4,K).mean(-1)*.85;lim=np.abs(whole['P']).max((0,1))+.02;g=(np.stack(np.meshgrid(*[(np.arange(G)+.5)/G*2-1]*3,indexing='ij'),-1).reshape(-1,3))*lim
    # wheels: 1 steered, 2 not; 3 the driver's door with its hinge; the way the face looks, and per corner how far it is from the middle of its wheel (x across, z ahead)
    W=np.zeros((m,4,4))
    if n=='boat':                                                              # says to the shader: it swims. Every corner brings its place, so that all of them ride on the same wave
        for i,(c,F,w,h,*_) in enumerate(R):
            for k,(x,y) in enumerate(((-1,1),(-1,-1),(1,-1),(1,1))):o=F@A(x*w/2,y*h/2,0)+c;W[i,k]=(0,np.pi,o[0]*.45/2.75,o[2]*.45/2.75)
    for i,(c,F,w,h,*_,q) in enumerate(R):
        no=a['grp'][q]
        if no<1:continue
        b=whole['P'][whole['grp']==no].reshape(-1,3);mid=(b.min(0)+b.max(0))/2
        if no>=DOOR:hi_=HINGE[dict(taxi='sedan',police='suv').get(n,n)];mid=A(hi_[1],0,hi_[0])
        for k,(x,y) in enumerate(((-1,1),(-1,-1),(1,-1),(1,1))):o=F@A(x*w/2,y*h/2,0)+c-mid;W[i,k]=(1 if no<10 else 2 if no<DOOR else 3,np.arctan2(F[0,2],F[2,2]),o[0],o[2])
    return {n+'_wheel':W,n+'_c':np.array([x[0] for x in R]),n+'_R':np.array([x[1] for x in R]),n+'_wh':np.array([x[2:4] for x in R])+more,n+'_lr':np.array([(*x[4],*x[5]) for x in R]),n+'_T':np.array([x[6] for x in R]),n+'_N':np.array([x[7] for x in R]),n+'_ao':ao,n+'_mat':a['mat'][[x[8] for x in R]],n+'_tint':a['tint'][[x[8] for x in R]],n+'_lim':lim},dist(g,t).reshape(G,G,G)
if __name__=='__main__':
    code_=keep.rule(Path(__file__),Path(__file__).parent/'rays.c',DOOR,sorted((k,str(v)) for k,v in HINGE.items()));f=keep.DIR/'props.npz';had=dict(np.load(f,allow_pickle=True)) if f.exists() else {};L=[];store={}
    for n in P:                                                                 # only what has been changed is worked out again
        a=P[n]['mesh'].arrays();k=f'{n}_'+hashlib.sha1(b''.join(np.ascontiguousarray(a[x]).tobytes() for x in sorted(a))+repr((P[n]['kind'],int(code_))).encode()).hexdigest()
        if k in had:q=had[k].item()
        else:q=one(n);print('  anew:',n,flush=True)
        L.append(q);v=np.empty((),object);v[()]=q;store[k]=v
    keep.DIR.mkdir(exist_ok=True);np.savez(f,**store)
    out={k:v for o,_ in L for k,v in o.items()};out['names']=list(P);out['vol']=np.array([v for _,v in L]);np.savez_compressed(Path(__file__).parent/'work/props.npz',**out);print(out['vol'].shape,'faces',sum(len(out[n+'_c']) for n in P),'far away',sum(len(out[n+'__c']) for n in P),'largest half size',max(out[n+'_lim'].max() for n in P))
