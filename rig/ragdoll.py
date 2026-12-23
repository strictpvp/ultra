"""Falls worked out as a loose body: points held together by rods, with joints that only bend the right way, gravity, a floor and friction.
The game moves the place of the player itself (flight and sliding); that is taken off again, the rest becomes a motion of the rig."""
import numpy as np
from rig import *
#       both hips, middle of the pelvis in front, neck, shoulders, chest in front, top of the head, face, elbows, hands, knees, feet, toes
PT=dict(hl=(2,13,0),hr=(-2,13,0),pf=(0,12.5,3),nk=(0,24,0),sl=(6,22,0),sr=(-6,22,0),cf=(0,21,3),ht=(0,32,0),hf=(0,28,5),el=(6.6,17.9,-.6),er=(-6.6,17.9,-.6),al=(6.8,12.2,.8),ar=(-6.8,12.2,.8),kl=(2.1,8.2,.5),kr=(-2.1,8.2,.5),fl=(2.2,1.4,-.2),fr=(-2.2,1.4,-.2),tl=(2.4,1.,3.2),tr=(-2.4,1.,3.2))
N={n:i for i,n in enumerate(PT)};P0=A(list(PT.values()),float);RAD=A([2,2,1.6,2,2,2,1.6,2.6,2.2,1.7,1.7,1.7,1.7,1.7,1.7,1.4,1.4,1.0,1.0],float)
MASS=A([5,5,5,5,4,4,5,2.5,2.5,1.6,1.6,1.1,1.1,3,3,1.6,1.6,.7,.7],float)
def rods():
    g=['hl hr pf','nk sl sr cf','nk ht hf','sl el','sr er','el al','er ar','hl kl','hr kr','kl fl','kr fr','fl tl','fr tr'];o=[]
    for s in g:
        k=s.split()
        for i in range(len(k)):
            for j in range(i):o.append((N[k[i]],N[k[j]]))
    return o
ROD=rods();REST=A([np.linalg.norm(P0[a]-P0[b]) for a,b in ROD])
# never nearer / never further than this (px): spine, neck, thighs against the belly, knees and elbows
def lim(a,b,lo,hi):return N[a],N[b],lo,hi
D0=lambda a,b:float(np.linalg.norm(P0[N[a]]-P0[N[b]]))
LIM=[lim('hl','nk',.90*D0('hl','nk'),D0('hl','nk')*1.01),lim('hr','nk',.90*D0('hr','nk'),D0('hr','nk')*1.01),lim('pf','cf',6.0,10.6),lim('hl','sl',.80*D0('hl','sl'),1.10*D0('hl','sl')),lim('hr','sr',.80*D0('hr','sr'),1.10*D0('hr','sr')),lim('hl','sr',.86*D0('hl','sr'),1.08*D0('hl','sr')),lim('hr','sl',.86*D0('hr','sl'),1.08*D0('hr','sl')),
     lim('ht','cf',8.6,12.8),lim('ht','sl',8.4,14.4),lim('ht','sr',8.4,14.4),lim('hf','sl',6.6,11.4),lim('hf','sr',6.6,11.4),lim('hl','fl',5.4,11.7),lim('hr','fr',5.4,11.7),lim('sl','al',3.6,9.9),lim('sr','ar',3.6,9.9),lim('kl','kr',3.2,13.5),lim('fl','fr',2.8,20),lim('kl','cf',7.5,20),lim('kr','cf',7.5,20),lim('kl','tl',4.6,8.4),lim('kr','tr',4.6,8.4),
     lim('al','nk',3.6,30),lim('ar','nk',3.6,30),lim('el','hl',3.4,30),lim('er','hr',3.4,30),lim('al','ar',2.6,40),lim('el','cf',4.6,30),lim('er','cf',4.6,30),lim('al','cf',2.8,30),lim('ar','cf',2.8,30)]
G=9.81/.05859                                                                # px/s2
def simulate(vel,spin,vy,ticks,brace=None,hold=0.,seed=0,slide=.72):
    """vel: how fast it is thrown (x, z, m/s), spin: turning about x, y, z (rad/s), vy up; brace: the pose the muscles look for, hold: how strongly."""
    r=np.random.default_rng(seed);h=1/20/24;u=1/.05859;p=P0+r.normal(0,.12,P0.shape);c=(p*MASS[:,None]).sum(0)/MASS.sum();v=A([vel[0],vy,vel[1]])*u+np.cross(A(spin,float)[None],p-c)+r.normal(0,7,P0.shape);w=1/MASS;out=[]
    gx=np.zeros(3);gv=A([vel[0],vy,vel[1]])*u;ground=False                         # the game: a point that flies, lands and slides
    for t in range(ticks+1):
        out.append((p.copy(),gx.copy()))
        for _ in range(24):
            v[:,1]-=G*h;v*=.9992;q=p+v*h
            if hold>0:                                                        # muscles: every point is drawn to where the held pose has it, seen from the chest and the pelvis
                k=hold*max(0.,1-t/14.)
                if k>0:
                    for grp,ref in((('sl','sr','nk','cf'),'el er al ar ht hf'),(('hl','hr','pf','nk'),'kl kr fl fr tl tr')):
                        i=[N[a] for a in grp];a=q[i]-q[i].mean(0);b=brace[i]-brace[i].mean(0);U,_,V=np.linalg.svd(b.T@a);d=np.sign(np.linalg.det(U@V));R=U@np.diag([1,1,d])@V
                        j=[N[a] for a in ref.split()];to=(brace[j]-brace[i].mean(0))@R+q[i].mean(0);e=(to-q[j])*k;q[j]+=e;m=(e*MASS[j][:,None]).sum(0)/MASS[i].sum();q[i]-=m
            for it in range(14):
                for (a,b),L in zip(ROD,REST):
                    d=q[b]-q[a];l=np.sqrt(d@d)+1e-9;e=d*((l-L)/l/(w[a]+w[b]));q[a]+=e*w[a];q[b]-=e*w[b]
                for a,b,lo,hi in LIM:
                    d=q[b]-q[a];l=np.sqrt(d@d)+1e-9;L=lo if l<lo else hi if l>hi else None
                    if L is not None:e=d*((l-L)/l/(w[a]+w[b])*.6);q[a]+=e*w[a];q[b]-=e*w[b]
                front=np.cross(q[N['nk']]-(q[N['hl']]+q[N['hr']])/2,q[N['hl']]-q[N['hr']]);front=-front/(np.linalg.norm(front)+1e-9);front=front if front@(q[N['pf']]-(q[N['hl']]+q[N['hr']])/2)>0 else -front
                cf=q[N['cf']]-(q[N['sl']]+q[N['sr']])/2;cf/=np.linalg.norm(cf)+1e-9
                for a,m,b,f,s in(('hl','kl','fl',front,1),('hr','kr','fr',front,1),('sl','el','al',cf,-1),('sr','er','ar',cf,-1)):
                    a,m,b=N[a],N[m],N[b];ax=q[b]-q[a];ax=ax/(np.linalg.norm(ax)+1e-9);z=f-ax*(f@ax);l=np.linalg.norm(z)
                    if l<.25:continue
                    z/=l;off=(q[m]-(q[a]+q[b])/2)@z*s
                    if off<.15:e=z*s*(.15-off)*.35;q[m]+=e;q[a]-=e*.5;q[b]-=e*.5
                q[:,1]=np.maximum(q[:,1],RAD)
            nv=(q-p)/h;low=q[:,1]<=RAD+.03
            nv[low,0]*=1-min(1,h*9);nv[low,2]*=1-min(1,h*9);nv[low,1]*=np.where(nv[low,1]>0,.6,1);nv+=(nv.mean(0)-nv)*min(1,h*1.2);v=np.clip(nv,-900,900);p=q
        # the same steps as fall/tick and npc/fly
        if not ground:
            gv[1]-=500*1e-4*20*u;gx=gx+gv/20
            if gx[1]<=0:gx[1]=0;gv=gv*A([slide,-.22,slide]);ground=gv[1]<1.*u*.5;gv[1]=0 if ground else gv[1]
        else:gv=gv*A([.8,0,.8]);gx=gx+gv/20
    return out
def swt(M):
    """Swing towards (tx, tz) and twist about y of a rotation."""
    y=M@A([0,1.,0]);a=np.arccos(np.clip(y[1],-1,1));n=np.hypot(y[0],y[2]);tx,tz=(y[0]/n*a,y[2]/n*a) if n>1e-6 else (0.,0.);R=swing(tx,tz).T@M;return tx,tz,np.arctan2(R[0,2],R[2,2])
def frame(y,z):y=y/np.linalg.norm(y);z=z-y*(z@y);z/=np.linalg.norm(z);return np.stack([np.cross(y,z),y,z],1)
def near_(a,b):return a+2*np.pi*np.round((b-a)/(2*np.pi))
def rigged(track):
    """Points of every tick -> numbers of the rig."""
    F=[];last=None;keep={}
    for p,g in track:
        q=lambda n:p[N[n]];v=np.zeros(len(FIELDS));mh=(q('hl')+q('hr'))/2;ms=(q('sl')+q('sr'))/2
        x=q('hl')-q('hr');x/=np.linalg.norm(x);z=q('pf')-mh;yp=np.cross(z,x);yp/=np.linalg.norm(yp);Qp=frame(yp,np.cross(x,yp));x=q('sl')-q('sr');x/=np.linalg.norm(x);yc=np.cross(q('cf')-ms,x);yc/=np.linalg.norm(yc);Qc=frame(yc,np.cross(x,yc));yh=q('ht')-q('nk');Qh=frame(yh,q('hf')-q('nk'))
        o=mh-Qp@A([0,1.,0]);c=(p*MASS[:,None]).sum(0)/MASS.sum();o[[0,2]]-=c[[0,2]];o[1]-=g[1];v[[K['px'],K['py'],K['pz']]]=o[0],o[1]-12,o[2];v[[K[n] for n in('prx','prz','pry')]]=swt(Qp);v[[K[n] for n in('cx','cz','cy')]]=swt(Qp.T@Qc);v[[K[n] for n in('hx','hz','hy')]]=swt(Qc.T@Qh)
        for s in 'lr':
            u=q('e'+s)-q('s'+s);f=q('a'+s)-q('e'+s);u/=np.linalg.norm(u);f/=np.linalg.norm(f);e=np.arccos(np.clip(u@f,-1,1));b=-(f-u*(f@u));b=b/(np.linalg.norm(b)+1e-9);k=min(e/.35,1);w=keep.get(s+'a',-Qc[:,2]*-1.);b=b*k+w*(1-k);keep[s+'a']=b/np.linalg.norm(b);R=(Qc@FLIP).T@frame(u,b);v[[K[s+n] for n in('ax','az','ay')]]=swt(R);v[K[s+'e']]=min(max(e*1.12,.04),2.4)
            u=q('k'+s)-q('h'+s);f=q('f'+s)-q('k'+s);u/=np.linalg.norm(u);f/=np.linalg.norm(f);e=np.arccos(np.clip(u@f,-1,1));b=f-u*(f@u);b=b/(np.linalg.norm(b)+1e-9);k=min(e/.35,1);w=keep.get(s+'l',-Qp[:,2]);b=b*k+w*(1-k);keep[s+'l']=b/np.linalg.norm(b);R=(Qp@FLIP).T@frame(u,b);v[[K[s+n] for n in('lx','lz','ly')]]=swt(R);v[K[s+'k']]=min(max(e*1.08,.03),2.45)
            t=q('t'+s)-q('f'+s);t/=np.linalg.norm(t);v[K[s+'a']]=np.clip(np.arcsin(np.clip(t@f,-1,1)),-.3,.9)
        if last is not None:
            for n in('pry','cy','hy','lay','ray','lly','rly'):v[K[n]]=near_(v[K[n]],last[K[n]])
        last=v;F.append(v)
    F=A(F)
    for _ in range(2):S=(np.roll(F,1,0)+2*F+np.roll(F,-1,0))/4;S[0]=F[0];S[-1]=F[-1];F=S
    return F
def brace(name):
    q=P0.copy();s=lambda n,*v:q.__setitem__(N[n],A(v,float))
    if name=='front':[s('e'+a,g*7.2,19.2,2.6) or s('a'+a,g*5.4,20.6,8.2) or s('k'+a,g*2.4,8.6,1.9) or s('f'+a,g*2.4,2.4,-2.4) for a,g in(('l',1),('r',-1))]
    if name=='back':[s('e'+a,g*8.6,19.6,2.2) or s('a'+a,g*8.8,19.4,8.) or s('k'+a,g*2.6,9.6,3.2) or s('f'+a,g*2.8,2.8,2.) for a,g in(('l',1),('r',-1))]
    return q
HOW=dict(b=((.35,-4.2),(-3.0,.6,.4),3.0,34,'back',.012,3),f=((.2,4.2),(1.4,.3,.2),2.2,34,'front',0.,1),s=((.1,.9),(1.75,.35,.2),.35,34,'',.30,8))
def fall(k):
    vel,spin,vy,n,br,hold,seed=HOW[k];F=rigged(simulate(vel,spin,vy,n,brace(br),hold,seed))
    for f in('pry','cy','hy','lay','ray','lly','rly'):F[:,K[f]]-=2*np.pi*np.round(F[-1,K[f]]/(2*np.pi))
    return F
HOW=dict(b=((.35,-4.2),(-3.0,.6,.4),3.0,34,'back',.012,3),f=((.2,4.2),(1.4,.3,.2),2.2,34,'front',0.,1),s=((.1,.9),(1.75,.35,.2),.35,34,'',.30,8))
def fall(k):
    vel,spin,vy,n,br,hold,seed=HOW[k];F=rigged(simulate(vel,spin,vy,n,brace(br),hold,seed))
    for f in('pry','cy','hy','lay','ray','lly','rly'):F[:,K[f]]-=2*np.pi*np.round(F[-1,K[f]]/(2*np.pi))
    return F
def falls():
    """name -> frames, one per tick: thrown on the back, forwards over the hands, and stiff like a board (hit by the taser)."""
    from multiprocessing import Pool
    with Pool(3) as p:return dict(zip(HOW,p.map(fall,HOW)))
if __name__=='__main__':
    import time;t=time.time();o=falls()
    for n,F in o.items():print(n,F.shape,'end',{k:round(float(F[-1][K[k]]),2) for k in('px','py','pz','prx','prz','pry')},'largest',round(float(abs(F).max()),2),FIELDS[int(abs(F).max(0).argmax())])
    print('%.1f s'%(time.time()-t))
