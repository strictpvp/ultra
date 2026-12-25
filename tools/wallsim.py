"""People who run at thin walls, and police cars at a building and at thin walls: runs the generated commands of a built datapack (npc/step, car/roll) with the walls of cartest.py. Nobody may come out behind a wall, and the corners of a car may not stand deep in it. python3 tools/wallsim.py [folder with both packs]"""
import sys,math,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import cartest
def sim(boxes,**k):
    s=cartest.Sim(boxes);s.own['ultra:npc/put']=lambda:None
    for a,v in k.items():s.v['@s','u.'+a]=int(v)
    return s,lambda a:s.v.get(('@s','u.'+a),0)
def people(stp,th,n=60):
    bad=0
    for k in range(n):
        s,g=sim([(-50,0,50,th,0,3)],nx=0,nz=-20000-random.randrange(6000),ny=0,bl=0,sd=1);a=math.radians(random.uniform(-50,50))
        for t in range(60):
            s.set(mvx_=math.sin(a)*1e4,mvz_=math.cos(a)*1e4,stp=stp);s.run('ultra:npc/step')
            if g('nz')>th*1e4:bad+=1;break
    return bad
def car(boxes,ticks,steer,**k):
    s,g=sim(boxes,ny=0,hw=10000,hl=23200,cv=9000,cs=0,nt=0,bl=0,**k)
    for t in range(ticks):
        r=math.radians(g('nh')/100);ux,uz=-math.sin(r),math.cos(r);s.set(ux_=ux*1e4,uz_=uz*1e4,goal=9000,brq_=330,ang_=steer(t,g('nh')),apx=0,apz=0);s.run('ultra:car/roll');yield g('nx')/1e4,g('nz')/1e4,ux,uz
def corner():
    D=[]
    for k in range(40):
        h=random.uniform(-60,60);w=0
        for x,z,ux,uz in car([(0,0,20,20,0,8)],70,lambda t,nh:max(-3000,min(3000,(h*100+(t%35-17)*300)-(nh+9000))),nx=-60000,nz=random.randrange(-60000,120000),nh=-9000):
            for f in(2.32,1.2,0,-1.2,-2.32):
                for q in(-1,1):
                    a=x+ux*f+uz*q;b=z+uz*f-ux*q
                    if 0<a<20 and 0<b<20:w=max(w,min(a,b,20-b,20-a))
        D.append(w)
    D.sort();return D
def thin(th):return sum(any(x>th for x,*_ in car([(0,-60,th,60,0,3)],45,lambda *_:0,nx=-150000,nz=0,nh=-9000+random.uniform(-45,45)*100)) for k in range(16))
if __name__=='__main__':
    random.seed(1)
    for stp in(3900,4700,5800):print(f'people, steps of {stp/1e4} m:',{f'{th*100:.0f} cm':people(stp,th) for th in(.05,.1,.2,.3)},'of 60 come through')
    D=corner();print(f'corners of the car in a building: median {D[20]:.2f}, worst {D[-1]:.2f} m');print('cars through thin walls:',{f'{th*100:.0f} cm':thin(th) for th in(.1,.25)},'of 16')
