"""The people of the town (skins: skins.py): a skinned box body for the item shader, and the bones of their motions."""
import sys
from pathlib import Path
import numpy as np
sys.path.append(str(Path(__file__).parent/'rig'))
from rig import *
Z=np.load(Path(__file__).parent/'rig/work/clips.npz');CN=Z['names'].tolist();AT=np.cumsum([0]+Z['frames'].tolist());STRIDE=dict(zip(CN,Z['stride'].tolist()))
def clip(n):i=CN.index(n);return Z['data'][AT[i]:AT[i+1]]
UP=[i for i,f in enumerate(FIELDS) if f[:2] in('ls','la','le','rs','ra','re') and f not in('la','ra') or f[0]=='g']
def armed(base,pose,head=True):
    """Arms and weapon of a pose on the legs of another motion."""
    a=clip(base).copy();p=clip(pose)[0];a[:,UP]=p[UP];a[:,K['cy']]=p[K['cy']]*.5-a[:,K['pry']];a[:,K['hy']]=p[K['hy']]-p[K['cy']]*.4;return a
WALK,RUN=1.25,4.0                                                                # m/s
per=lambda n,v:STRIDE[n]*PX/(v/20)
#       name      frames                 ticks                loops
MOVES=[('idle',clip('idle'),84,1),('walk',clip('walk'),per('walk',WALK),1),('run',clip('jog'),per('jog',RUN),1),('angry',clip('angry'),52,0),('scared',clip('scared'),40,1),('talk',clip('talk'),150,1),('punch',np.concatenate([clip('jab')[:18],clip('cross')]),17,0),
       ('hurt',clip('hurt'),10,0),('fly',clip('fly'),34,0),('fallf',clip('fallf'),34,0),('getup',clip('getup'),30,0),('aim',armed('idle','pis_aim'),84,1),('pulled',np.concatenate([clip('pulled'),clip('getupf')[16:]]),50,0),('drive',clip('drive'),60,1),('ride',clip('ride'),60,1),('sit',clip('sit'),90,1),
       ('getupf',clip('getupf'),30,0),('slump',clip('slump'),60,1)]                                             # the last one is chosen by the shader, after a fall on the belly
ID={m[0]:i for i,m in enumerate(MOVES)};assert len(MOVES)==18                                       # slump: said as 13 with 15 before it
def quat(M):
    t=np.trace(M)
    if t>0:s=np.sqrt(t+1)*2;q=A([(M[2,1]-M[1,2])/s,(M[0,2]-M[2,0])/s,(M[1,0]-M[0,1])/s,s/4])
    else:
        i=int(np.argmax(np.diag(M)));j,k=(i+1)%3,(i+2)%3;s=np.sqrt(max(1+M[i,i]-M[j,j]-M[k,k],1e-12))*2;q=np.zeros(4);q[i]=s/4;q[3]=(M[k,j]-M[j,k])/s;q[j]=(M[j,i]+M[i,j])/s;q[k]=(M[k,i]+M[i,k])/s
    return q if q[3]>=0 else -q
ORDER=['torso','head','larm','rarm','lthigh','rthigh','lshin','rshin']
def bones():
    """(frames, 9 pieces, 10 numbers in -1..1) as a picture 32 frames wide."""
    V=np.concatenate([m[1] for m in MOVES]);out=np.zeros((len(V),9,10))
    for f,v in enumerate(V):
        P=solve(v);g=lambda *n:[v[K[i]] for i in n]
        for i,n in enumerate(ORDER):o,R,t,t2,tw,_=P[n];out[f,i]=[*(A(o)/64),*quat(R)[:3],t[0]/4,t[1]/4,t2/4,tw/4]
        n,Qh=P['head'][:2];Qc=Qh@turn(*g('hx','hz','hy')).T;out[f,8]=[*((n+Qc@A(g('gx','gy','gz')))/64),*quat(Qc@turn(*g('grx','grz','gry')))[:3],0,0,0,0]
    q=np.clip(np.round((out+1)/2*65535),0,65535).astype(int);b=np.stack([q>>8,q&255],-1).reshape(len(V),9,20);b=np.concatenate([b,np.zeros((len(V),9,1),int)],-1).reshape(len(V),63,3);im=np.zeros((-(-len(V)//32),2016,3),np.uint8)
    for f in range(len(V)):im[f//32,f%32*63:f%32*63+63]=b[f]
    return im
BASE=[(16,16),(0,0),(32,48),(40,16),(16,48),(0,16),(16,48),(0,16)];OVER=[(16,32),(32,0),(48,48),(40,32),(0,48),(0,32),(0,48),(0,32)]
CUT=[[0,2,4,6,8,10,12],[0,8],[0,4,5.5,7,8.4,12],[0,4,5.5,7,8.4,12],[0,1,2.7,4.8],[0,1,2.7,4.8],[0,1.5,3,4.4,5.5,8.2],[0,1.5,3,4.4,5.5,8.2]]
def mesh():
    """Faces (n,4,3) in (across, along, through), normals, skin places, piece numbers, colours."""
    P=[];N=[];T=[];I=[];C=[]
    def face(p,n,t,i,c=(1,1,1)):P.append(p);N.append([n]*4);T.append(t);I.append(i);C.append(c)
    for i in range(8):
        hx,hz=((4,2),(4,4),(2,2),(2,2),(2,2),(2,2),(2,2),(2,2))[i];H=8 if i==1 else 12;W_,D_=2*hx,2*hz
        for over in(0,1):
            g=(.5 if i==1 else .27)*over;x,z=hx+g,hz+g;bu,bv=(OVER if over else BASE)[i];L=CUT[i];full=L[-1]
            row=lambda s:H-s if i<2 else s if i<4 else s-1 if i<6 else s+3.8                # pixel row under the top edge
            for s0,s1 in zip(L,L[1:]):
                a=s0-(g if s0==0 and i!=6 and i!=7 else 0);b=s1+(g if s1==full and i not in(4,5) else 0);t0,t1=np.clip([row(s0),row(s1)],.01,H-.01)
                # four sides: sign of (x, z) and the strip of the picture that belongs to it; limbs run head down, so front and back change places
                f=1 if i<2 else -1
                for n,(p0,p1),(u0,u1) in(((0,0,1),((-x,z),(x,z)),(D_,D_+W_) if f>0 else (2*D_+2*W_,2*D_+W_)),((0,0,-1),((x,-z),(-x,-z)),(2*D_+W_,2*D_+2*W_) if f>0 else (D_+W_,D_)),((1,0,0),((x,z),(x,-z)),(D_+W_,2*D_+W_) if f>0 else (2*D_+W_,D_+W_)),((-1,0,0),((-x,-z),(-x,z)),(0,D_) if f>0 else (D_,0))):
                    e=.02;u0,u1=(u0+e,u1-e) if u0<u1 else (u0-e,u1+e)
                    face([(p0[0],b,p0[1]),(p0[0],a,p0[1]),(p1[0],a,p1[1]),(p1[0],b,p1[1])],n,[(bu+u0,bv+D_+t1),(bu+u0,bv+D_+t0),(bu+u1,bv+D_+t0),(bu+u1,bv+D_+t1)],i)
            for top in(0,1):
                if i in(4,5) or i in(6,7) and not top:continue                              # hidden inside the leg
                s=(full+g) if top else -g;up=(i<2)==bool(top);u=bu+D_+(0 if up else W_);q=[(-x,s,-z),(-x,s,z),(x,s,z),(x,s,-z)];uv=[(u+.02,bv+.02),(u+.02,bv+D_-.02),(u+W_-.02,bv+D_-.02),(u+W_-.02,bv+.02)]
                if i>=2:uv=[uv[1],uv[0],uv[3],uv[2]]
                if not top:q,uv=q[::-1],uv[::-1]
                face(q,(0,1 if top else -1,0),uv,i)
    def box(a,b,c):
        (x0,y0,z0),(x1,y1,z1)=a,b
        for n,q in(((0,0,1),[(x0,y1,z1),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1)]),((0,0,-1),[(x1,y1,z0),(x1,y0,z0),(x0,y0,z0),(x0,y1,z0)]),((1,0,0),[(x1,y1,z1),(x1,y0,z1),(x1,y0,z0),(x1,y1,z0)]),((-1,0,0),[(x0,y1,z0),(x0,y0,z0),(x0,y0,z1),(x0,y1,z1)]),((0,1,0),[(x0,y1,z0),(x0,y1,z1),(x1,y1,z1),(x1,y1,z0)]),((0,-1,0),[(x0,y0,z1),(x0,y0,z0),(x1,y0,z0),(x1,y0,z1)])):face(q,n,[(0,0)]*4,8,c)
    # the pistol, grip at the origin; stored 3 px up because a piece starts at 0
    box((-.24,.6,-1.),(.24,1.5,2.3),(.30,.31,.33));box((-.25,-1.9,-.8),(.25,.6,.0),(.075,.078,.085));box((-.07,.0,.35),(.07,.15,1.15),(.075,.078,.085))
    return A(P),A(N,float),A(T,float),np.array(I),A(C)
if __name__=='__main__':
    im=bones();m=mesh();print('motion frames',sum(len(q[1]) for q in MOVES),im.shape,'faces',len(m[0]),'ticks',[(n,round(t,1)) for n,_,t,_ in MOVES][:3])
