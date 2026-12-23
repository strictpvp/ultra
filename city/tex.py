"""Every surface texture, painted with noise and geometry. python3 tex.py writes work/tex.npz and work/signs.png."""
import numpy as np,subprocess,os,sys
import art
from pathlib import Path
W=Path(__file__).parent/'work';N=512
yy,xx=np.mgrid[0:N,0:N]/N
def rnd(s):return np.random.default_rng(s)
def noise(s,f,octs=5,fy=None,gain=.5):
    """Tileable value noise, 0..1."""
    out=np.zeros((N,N));a=1;t=0;fy=fy or f;r=rnd(s)
    for o in range(octs):
        fx_,fy_=int(f*2**o),int(fy*2**o)
        if max(fx_,fy_)>N:break
        g=r.random((fy_,fx_));x=xx*fx_;y=yy*fy_;i=x.astype(int);j=y.astype(int);u=x-i;v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v)
        q=lambda a,b:g[(j+b)%fy_,(i+a)%fx_]
        out+=a*((q(0,0)*(1-u)+q(1,0)*u)*(1-v)+(q(0,1)*(1-u)+q(1,1)*u)*v);t+=a;a*=gain
    return out/t
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def col(c):return np.array(c,float)/255
def mix(a,b,t):t=t[...,None] if np.ndim(t)==2 else t;return a*(1-t)+b*t
def cells(s,n,sq=1.):
    """Distance to the nearest and second nearest scattered point, tileable, and the id of the nearest."""
    r=rnd(s);p=r.random((n,2));d1=np.full((N,N),9.);d2=d1.copy();w=np.zeros((N,N),int)
    for k,(a,b) in enumerate(p):
        dx=np.abs(xx-a);dx=np.minimum(dx,1-dx);dy=np.abs(yy-b);dy=np.minimum(dy,1-dy)*sq;d=dx*dx+dy*dy;m=d<d1;d2=np.where(m,d1,np.minimum(d2,d));w[m]=k;d1=np.where(m,d,d1)
    return np.sqrt(d1),np.sqrt(d2),w
def bricks(nx,ny,mortar,shift=.5,s=1):
    """Signed edge distance (texels) inside each brick and a random value per brick."""
    r=rnd(s);y=yy*ny;j=y.astype(int);x=xx*nx+(j%2)*shift;i=np.floor(x).astype(int)%nx;fx=x-np.floor(x);fy=y-j
    e=np.minimum(np.minimum(fx,1-fx)*N/nx,np.minimum(fy,1-fy)*N/ny);return e-mortar,r.random((ny,nx))[j,i],r.random((ny,nx))[j,i]
def shade(c,h,k=.5):
    """Darken or lighten by the slope of a height field: baked relief."""
    g=(np.roll(h,1,0)-np.roll(h,-1,0))+.6*(np.roll(h,1,1)-np.roll(h,-1,1));return c*(1+np.clip(-g*k,-.35,.35))[...,None]
T={}
def add(name,img,size,rough,metal=0):T[name]=(np.clip(img,0,1)**1.*255+.5,size,rough,metal)
def make():
    n1,n2,n3=noise(1,4),noise(2,16),noise(3,64,3)
    add('plain',np.ones((N,N,3))*(.93+.05*(n1-.5)+.07*(n3-.5))[...,None],2.,.62)
    g=noise(4,128,2);d,_,w=cells(5,900);peb=ss(.017,.008,d)*(rnd(6).random(900)[w]);c=mix(col((58,59,62)),col((86,86,87)),ss(.35,.75,g));c=mix(c,col((128,125,120)),peb*.55);c=c*(.86+.28*n1)[...,None]
    cr=np.abs(noise(7,3,6)-.5);crack=ss(.006,.001,cr)*ss(.45,.6,noise(8,2,2));c=mix(c,col((28,28,30)),crack*.8);add('asphalt',shade(c,g*.6+peb,.35),3.,.88)
    e,v,v2=bricks(4,8,2.2,s=9);h=ss(0,3.5,e);c=mix(col((168,163,156)),col((188,180,168)),v);c=mix(c,col((150,150,152)),ss(.7,.8,v2)*.7)*(.86+.20*n2+.10*(n1-.5)+.10*(n3-.5))[...,None];c=mix(col((92,88,84)),c,h);sp=ss(.78,.86,noise(10,6,4));c=mix(c,c*.72,sp*.6);add('paver',shade(c,h*1.4+n3*.3,.30),2.4,.80)
    c=np.ones((N,N,3))*(.88+.10*(n1-.5)+.07*(noise(11,64,3)-.5))[...,None];st=noise(12,24,4,3);c*=(1-.10*ss(.55,.85,st))[...,None];add('stucco',shade(c,noise(11,64,3),.22),3.,.90)
    e,v,v2=bricks(8,24,2.0,s=13);h=ss(0,2.5,e);c=mix(col((150,78,56)),col((188,106,76)),v);c=mix(c,col((112,58,48)),ss(.8,.9,v2)*.8)*(.80+.34*n2)[...,None];c=mix(col((176,168,156))*(.8+.3*n3)[...,None],c,h);add('brick',shade(c,h*1.6+n3*.4,.32),2.,.88)
    j=(xx*6).astype(int);fx=xx*6-j;ed=np.minimum(fx,1-fx)*N/6;r=rnd(14).random(6)[j];gr=noise(15,48,4,3);wob=noise(16,10,3,2);ring=.5+.5*np.sin((fx*7+wob*9+r*20)*3.1);c=mix(col((132,88,54)),col((178,128,82)),.55*gr+.45*ring*.6);c*=(.78+.34*r)[...,None];h=ss(0,3.,ed);c=mix(col((42,28,20)),c,h);add('planks',shade(c,h+gr*.4,.35),1.5,.66)
    gr=noise(17,64,4,2);wob=noise(18,5,3,1);ring=.5+.5*np.sin((xx*16+wob*14)*3.1);c=mix(col((196,154,108)),col((222,186,140)),.5*gr+.5*ring);add('wood',c*(.95+.08*(n3-.5))[...,None],1.,.48)
    f=(xx*16)%1;h=.5-.5*np.cos(f*2*np.pi);c=np.ones((N,N,3))*(.72+.24*h)[...,None]*(.90+.14*n2)[...,None];ru=ss(.72,.85,noise(19,6,5));c=mix(c,col((140,86,52)),ru*.45);add('ribbed',c,1.6,.45,1)
    f=(yy*20)%1;c=np.ones((N,N,3))*(.70+.26*ss(0,.25,f)*ss(1,.55,f))[...,None]*(.93+.10*n2)[...,None];add('shutter',c,2.,.50,1)
    e=np.minimum(np.minimum(xx*4%1,1-xx*4%1),np.minimum(yy*4%1,1-yy*4%1))*N/4;d,_,w=cells(20,1400);chip=ss(.014,.009,d);pal=np.array([(214,208,198),(120,112,104),(232,224,210),(170,120,96),(98,104,108)])/255.;c=mix(col((222,216,206)),pal[rnd(21).integers(0,5,1400)[w]],chip*.55);c=mix(col((150,144,136)),c,ss(.6,2.,e));add('terrazzo',c*(.96+.06*(n1-.5))[...,None],2.4,.24)
    c=mix(col((150,148,144)),col((186,183,176)),n1)*(.90+.16*n3)[...,None];st=noise(22,20,4,2);c=mix(c,c*.70,ss(.60,.85,st)*.6);d,_,_=cells(23,60);c=mix(c,c*.55,ss(.010,.004,d)*.7);add('concrete',shade(c,n3,.5),4.,.86)
    s=(xx*4).astype(int)%2;we=.92+.06*np.sin(xx*N*np.pi/2)*np.sin(yy*N*np.pi/2)+.06*(n2-.5);c=mix(np.ones((N,N,3)),np.ones((N,N,3))*.9,s*0.)*we[...,None];add('fabric',c,1.,.92)
    c=np.where(((xx*4).astype(int)%2==0)[...,None],1.,0.)*np.ones(3);add('stripes',np.where(c>.5,col((244,240,230)),col((190,52,44)))*we[...,None],1.6,.92)
    # lawn
    b1=noise(24,170,2,40);b2=noise(27,120,2,70);c=mix(col((52,78,30)),col((112,138,58)),ss(.25,.8,.55*b1+.45*b2));c=mix(c,col((150,146,84)),ss(.62,.85,noise(28,5,4))*.45);add('grass',shade(c*(.72+.4*n2)[...,None],b1,.5),2.4,.92)
    c,m=art.leaf(N);c=np.where(m[...,None]>.5,c,np.array([0,0,1.]));c[...,2]=np.where(m>.5,np.minimum(c[...,2],.70),1);c[...,0]=np.where(m>.5,np.maximum(c[...,0],.12),0);add('leaf',c,1.,.7)
    j=(xx*10).astype(int);r=rnd(26).random((10,10))[(yy*10).astype(int),j];e=np.minimum(np.minimum(xx*10%1,1-xx*10%1),np.minimum(yy*10%1,1-yy*10%1))*N/10;h=ss(.8,3,e);c=mix(col((228,232,230)),col((206,220,222)),r)*(.95+.06*n2)[...,None];c=mix(col((176,176,172)),c,h);add('tiles',shade(c,h,.2),1.5,.18)
    return T
def signs():
    """All printed things on one 2048 sheet."""
    J={n:art.board(n,512,88) for n in art.BOARD};J.update({n:art.small(n,192,56) for n in art.SMALL});J.update({'b_'+n:art.blade(n,56,216) for n in art.BOARD if n not in('apt','apt2')});J.update(art.misc())
    A=np.zeros((2048,2048,3),np.uint8);A[:]=120;pos={};x=y=h=0
    for n,a in sorted(J.items(),key=lambda k:(-k[1].shape[0],-k[1].shape[1])):
        hh,w=a.shape[:2]
        if x+w>2048:x=0;y+=h;h=0
        pos[n]=(x,y,w,hh);x+=w;h=max(h,hh)
    print('sign rows',y+h);assert y+h<=2048
    for n,(x,y,w,hh) in pos.items():A[y:y+hh,x:x+w]=J[n][...,:3]
    g=np.random.default_rng(3).normal(0,1.6,A.shape);return np.clip(A+g,0,255).astype(np.uint8),pos
def save(p,a):
    h,w,_=a.shape;subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-i','-',str(p)],input=a.tobytes(),check=True)
if __name__=='__main__':
    make();S,pos=signs();names=list(T);A=np.stack([T[n][0].astype(np.uint8) for n in names])
    np.savez(W/'tex.npz',names=names,img=A,size=[T[n][1] for n in names],rough=[T[n][2] for n in names],metal=[T[n][3] for n in names],signs=S,sname=list(pos),spos=np.array(list(pos.values())))
    save(W/'signs.png',S);np.save(W/'icons.npy',art.icons());k=len(names);r=-(-k//6);sheet=np.zeros((r*256,6*256,3),np.uint8)
    for i in range(k):sheet[i//6*256:i//6*256+256,i%6*256:i%6*256+256]=A[i][::2,::2]
    save(W/'tex.jpg',sheet);print(names)
