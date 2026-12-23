"""Runs the generated commands themselves in a small scoreboard interpreter and checks that bodies behave."""
import re,math,sys
import numpy as np
from mc import *
import mc,phys
class Sim:
    def __init__(s,boxes,kerb=None):
        s.F={};s.v={};s.wrap=0;s.count=0
        phys.functions(lambda n,*l:s.F.__setitem__('ultra:'+n,flat(*l)),boxes=boxes,kerb=kerb)
        for k in mc.CONST:s.v[f'#c{k}','v']=k
    def cond(s,t):
        i=0
        while t[i]!='run':
            w=t[i]=='if';assert t[i+1]=='score';a=s.v.get((t[i+2],t[i+3]),0)
            if t[i+4]=='matches':
                r=t[i+5]
                if '..' in r:lo,hi=r.split('..');ok=(lo=='' or a>=int(lo)) and (hi=='' or a<=int(hi))
                else:ok=a==int(r)
                i+=6
            else:b=s.v.get((t[i+5],t[i+6]),0);ok={'<':a<b,'<=':a<=b,'>':a>b,'>=':a>=b,'=':a==b}[t[i+4]];i+=7
            if ok!=w:return None
        return t[i+1:]
    def run(s,name):
        for l in s.F[name]:
            r=s.do(l.split(' '))
            if r=='ret':return
    def do(s,t):
        s.count+=1
        if t[0]=='execute':
            if t[1:3]==['store','success']:s.v[(t[4],t[5])]=int(s.cond(t[6:]+['run','x']) is not None);return
            t=s.cond(t[1:]);return s.do(t) if t else None
        if t[0]=='return':
            if t[1]=='run':s.do(t[2:])
            return 'ret'
        if t[0]=='function':s.run(t[1]);return
        k=(t[3],t[4]);a=s.v.get(k,0)
        if t[2]=='set':a=int(t[5])
        elif t[2]=='add':a+=int(t[5])
        elif t[2]=='remove':a-=int(t[5])
        else:
            b=s.v[(t[6],t[7])] if (t[6],t[7]) in s.v else 0;o=t[5]
            a={'=':lambda:b,'+=':lambda:a+b,'-=':lambda:a-b,'*=':lambda:a*b,'/=':lambda:a//b if b else a,'%=':lambda:a%b if b else a,'<':lambda:min(a,b),'>':lambda:max(a,b)}[o]()
        if not -2**31<=a<2**31:s.wrap+=1
        s.v[k]=(a+2**31)%2**32-2**31
    def body(s,**k):
        for n in phys.S+phys.C+['rest','on','hit','old']:s.v['@s','u.'+n]=k.get(n,15000 if n=='qw' else 0)
    def g(s,n):return s.v['@s','u.'+n]
def up(s):q=[s.g('q'+a)/15000 for a in 'wxyz'];return 1-2*(q[1]**2+q[3]**2)
if __name__=='__main__':
    B=[(3,-5,5,5,0,3)];bad=0
    cases=[('drop flat',(.25,.45,.25),dict(py=20000),0),('push high',(.25,.45,.25),dict(py=4500,vx=900,wz=-9000),1),('strong kick',(.25,.45,.25),dict(py=4500,vx=2600,vy=900,wz=-22000,wy=9000),1),
      ('table shove',(.6,.38,.4),dict(py=3800,vx=1100,vz=300),0),('spinning cone',(.18,.35,.18),dict(py=9000,vz=1500,wx=30000,wy=20000,wz=-11000),1),('into the wall',(.3,.5,.3),dict(px=15000,py=5000,vx=3500,wy=12000),2),('thin board',(.3,.5,.04),dict(py=5000,vz=700,wx=5000),1),('tall bin',(.28,.5,.28),dict(py=5000,vx=300),0)]
    for n,h,st,kind in cases:
        s=Sim(B);s.body(**phys.body(h,10),**st,on=1);t=0;low=9e9;E=0;mxq=0
        while s.g('on') and t<400:
            s.run('ultra:phys/step');t+=1;q=np.array([s.g('q'+a) for a in 'wxyz'])/15000;mxq=max(mxq,abs(np.linalg.norm(q)-1))
            w,x,y,z=q;R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
            low=min(low,s.g('py')/1e4-(abs(R[1])@np.array(h)))
        rest=s.g('py')/1e4-(abs(R[1])@np.array(h));ok=not s.g('on') and s.wrap==0 and low>-.06 and abs(rest)<.02 and mxq<.03 and s.g('px')/1e4<3.05
        bad+=not ok;print(f"{'ok ' if ok else 'BAD'} {n:14s} rests after {t/20:4.1f}s at ({s.g('px')/1e4:5.2f},{s.g('py')/1e4:5.2f},{s.g('pz')/1e4:5.2f}) up {up(s):5.2f}  deepest {low*100:5.1f}cm  gap {rest*100:4.1f}cm  |q| err {mxq:.4f}  overflow {s.wrap}  commands/tick {s.count//max(t,1)}")
    # things of the real town, hit at random among the walls round them: they stay above ground, outside walls, and come to rest
    import town
    A=[tuple(map(float,b[:6])) for b in town.C['boxes']];r=np.random.default_rng(3);cm=[];tt=[];L=[(0,n,0,*map(float,p)) for n,p in zip(town.C['place_name'].tolist(),town.C['place'])]
    L=[l for l in L if l[1] in town.HULL and town.HULL[l[1]][3]<100];most=0
    for j in r.choice(len(L),60,replace=False):
        _,n,_,x,y,z,t=L[j];h=town.HULL[n]
        B=[b for b in A if b[0]-6<x<b[2]+6 and b[1]-6<z<b[3]+6][:40];most=max(most,len(B));s=Sim(B)
        a=np.radians(t)/2;k=r.random()*6.28;p=(2600+3400*r.random())*22/(16+h[3]);q=0;base=round((y+h[1])*1e4)
        s.body(**phys.body(h[:3],h[3]),px=round(x*1e4),py=base,pz=round(z*1e4),qy=round(15000*np.sin(a)),qw=round(15000*np.cos(a)),vx=int(p*np.cos(k)),vz=int(p*np.sin(k)),vy=int(p*.35),wx=int(r.integers(-20000,20000)),wz=int(r.integers(-20000,20000)),on=1)
        while s.g('on') and q<400:s.run('ultra:phys/step');q+=1
        R=max(h[0],h[2]);P=[s.g(c)/1e4 for c in('px','py','pz')];wall=[b for b in B if b[0]+.1<P[0]<b[2]-.1 and b[1]+.1<P[2]<b[3]-.1 and b[4]<P[1]<b[5]-.02 and not(b[0]-R<x<b[2]+R and b[1]-R<z<b[3]+R)]      # chairs pushed under a desk start inside its box
        ok=not s.g('on') and not s.wrap and P[1]>-.02 and not wall;bad+=not ok;cm.append(s.count/max(q,1));tt.append(q/20)
        if not ok:print('BAD',n,'ticks',q,'overflow',s.wrap,'at',P,'inside',wall[:1])
    print('town: %d things, commands per tick %.0f, rest after %.1fs (longest %.1fs)'%(len(cm),np.mean(cm),np.mean(tt),max(tt)))
    sys.exit(bad>0)
