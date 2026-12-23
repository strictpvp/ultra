"""What happens in the town: things to use, weapons, vehicles, traffic, people and their tempers. Units 0.1 mm, ticks, hundredths of a degree."""
import numpy as np
from mc import *
import mc,town,props,skins,traffic,people
DEEP=300;U=lambda v:round(v*10000);ID=people.ID;NEAR=props.NEAR
NPC='@e[type=item_display,tag=u.npc]';CAR='@e[type=item_display,tag=u.car]';POL='@e[type=item_display,tag=u.pol]';MINE='@e[type=item_display,tag=u.mine,limit=1]'
SEATF,FEET='0-0-0-0-1','0-0-0-0-10'
# scores of people: place, heading, state, timer, way, step on it, next place, motion now and before, gun, skin, temper, health, speed when thrown, home, anger, wait, job
PS='nx ny nz nh ns nt nw nc tx ty tz th nm nl ng nk nr ne nu na nb hx_ hz_ hh ni nf nj n4 sd bl mt'.split()
# scores of cars: round, step, way on it, speed, two points with height, heading, limit; half length, half width, state, wait
CS='cl ci cf cv ax ay az ah av bx by bz bh bv hl hw cs ct ck cp wa do dw oc'.split()        # do: the door as the shader reads it, dw: heading for it, oc: whose car it is
WALKERS,CARS=20,11
#  what can be used: 1 seat (height above its foot), 2 vending machine, 3 till, 4 car, 5 motorbike
USE={**{n:(1,h) for n,h in dict(chair_wood=.45,chair_steel=.45,stool=.45,bench=.43,chair_game=.50,chair_office=.48,chair_hair=.52,stool_bar=.74).items()},'vending':(2,0),'drawer':(3,0),**{n:(4,0) for n in('sedan','hatch','suv','van','taxi','police','truck')},'moto':(5,0),'scooter':(5,0)}
#       half length, half width, fastest 0.1 mm a tick, pull, seat to the left, seat height, seat forward
VEH=dict(sedan=(2.36,.97,15500,125,.36,-.035,-.08),hatch=(2.04,.95,14500,120,.36,-.015,-.08),suv=(2.32,1.0,14500,115,.36,.205,.0),van=(2.46,1.0,12500,95,.36,.30,.78),taxi=(2.36,.97,15000,122,.36,-.035,-.08),police=(2.32,1.0,17500,150,.36,.205,.0),truck=(2.50,.98,11500,80,.38,.48,1.42),moto=(.98,.32,17500,190,0,-.05,-.10),scooter=(.84,.30,8500,110,0,-.20,-.12))
HINGE=dict(sedan=.86,hatch=.82,suv=.88,van=1.0,taxi=.86,police=.88,truck=2.08)       # front edge of the driver's door
VN=list(VEH);BIKE=('moto','scooter')
#        rounds, ticks between shots, hurt, reload ticks. There is no end of spare ones
GUN=[(30,2,15,44),(12,5,26,36)]
SAY=dict(no='entity.villager.no',hm='entity.villager.ambient',hurt='entity.player.hurt',yes='entity.villager.yes',scream='entity.villager.hurt')
def objectives():
    return [f'scoreboard objectives add u.{s} dummy' for s in dict.fromkeys(PS+CS+['use','sh','taken'])]
r=np.random.default_rng(11)
def ints(a):return '[I;'+','.join(str(int(v)) for v in a)+']'
def rest():
    return calc('gone_=0;dst=0;dage=0;dcl=0;xt_=0;mcar=0;ocn=0;ent=0;ext=0;hum=0;hut=0;vcol=-1;how=0;swv=0;hst=0;hmt=0;stun=0;sc=0;scb=0;scs=0;pr=0;prs=0;rl=0;rls=0;cool=0;ht=0;hs=0;dead=0;regen=0;kmh=0;hp=max(hp,1);wob=0;aimq=0;fire=0;fires=0;hitm=0;w2=0;w4=0;w5=0;w6=0;w7=0;w8=0;heat=0;tzc=0;safe=0;alarm=0;copn=0;alx=0;alz=0;show=0;m0=30;m1=12;sw=0;swt=0;cops=0;rcam=0;ste=0;vv=0;pit=0;last=2;q2=-1;q3=-1;q4=0;q5=-1;q6=-1;q7=0;q8=-1;bx_=x;bz_=z')
def sends(send):
    return [calc('hhp=hp*5000;kq4=kmh*2500;aimc=ama'),send(4,('fxx',.0001),('fxy',.0001),('fxz',.0001)),send(5,('ama',.0001),('zero',1),('zero',1)),send(7,('zero',1),('zero',1),('kq4',.0001)),send(8,('hhp',.0001),('zero',1),('zero',1))]
XZ=.00010000001      # a hair more than 1/10000: a whole number would be moved to the middle of its block
def functions(fn,word):
    S=lambda s,v=.6,p=1.,at=SEATF:f'execute at {at} run playsound minecraft:{s} player @a ~ ~ ~ {v} {p}'
    near=lambda s,v,p='1':f'function ultra:say {{s:"{s}",v:{v},p:{p}}}'                           # heard from where the person or car of @s is
    w,d,net=traffic.ways();WL=[len(a) for a in w];DL=[len(a) for a in d]
    fn('game/data',DATA(w,d,net))
    low=lambda v:[calc(f'dp_={v}-{DEEP*10000}'),g('y','#dp_ v',.0001,'double')]
    g=lambda k,n,s=1,t='int':f'execute store result storage ultra:g {k} {t} {s} run scoreboard players get {n}'
    # sound at a place: x,y,z in #hx1.. seen from the player's ear
    fn('say',calc('ex=s.nx;ey=s.ny+12000;ez=s.nz'),'function ultra:ear',f'$execute at {props.EAR} run playsound minecraft:$(s) neutral @a ~ ~ ~ $(v) $(p)')
    fn('spark',calc('fxx=sx-x;fxy=sy-y;fxz=sz-z;w4=fxk*256+max(now%256,1);fxq=1;fxt=12'),word(4))
    # ======================================================= every tick, before and after the player's own step
    fn('game/before',when('dst>0','function ultra:door/tick'),when('gone_>0',calc('gone_-=1'),when('gone_==0','kill @e[type=item_display,tag=u.going]')),calc('hurt=0;cool=max(cool-1,0);swt=max(swt-1,0);tzc=max(tzc-1,0);safe=max(safe-1,0)'),
       when('st==0',*['function ultra:game/hand']),when('st!=0',calc('aim=0;fire=0')),calc('fire=max(fire-1,0);t=0'),when('aim==1 or mode==4',calc('t=10000')),calc('ama+=(t-ama)*32//100'),
       calc('aimq=aim'),
       calc('t=now%4'),when('t==1','function ultra:use/scan'),when('st==0 and press==1 and pr>0','function ultra:use/go'))
    # ------- weapons
    fn('game/hand',when('pick!=wpn','function ultra:gun/switch'),calc('aim=0'),when('wpn<2 and rc>0 and pr==0 and swt==0',calc('aim=1')),when('aimq==1 and rc>0 and wpn<2',calc('aim=1')),when('roll>0 or swim==1',calc('aim=0')),
       when('wpn==0',calc(f'mag=m0;res={GUN[0][0]}')),when('wpn==1',calc(f'mag=m1;res={GUN[1][0]}')),
       when('rl>0',calc('rl-=1'),'execute if score #rl v matches 1 run function ultra:gun/fill'),when('drop==1 and rl==0 and wpn<2 and swt==0','function ultra:gun/reload'),
       when('wpn==0 and held>0 and cool==0 and rl==0 and swt==0 and roll==0 and swim==0','function ultra:gun/pull'),when('wpn==1 and click==1 and cool==0 and rl==0 and swt==0 and roll==0 and swim==0','function ultra:gun/pull'))
    fn('gun/switch',calc('last=wpn;wpn=pick;sw=max(now%256,1);swt=15;swv=44;rl=0;rls=0;aim=0'),S('item.armor.equip_leather',.5,1.1),when('wpn<2',S('item.crossbow.loading_middle',.35,1.5)))
    fn('gun/reload',*[when(f'wpn=={i}',when(f'm{i}<{c}',calc(f'rl={t};rls=max(now%256,1)'),S('item.crossbow.loading_start',.7,1.4))) for i,(c,_,_,t) in enumerate(GUN)])
    fn('gun/fill',*[when(f'wpn=={i}',calc(f'm{i}={c}')) for i,(c,_,_,t) in enumerate(GUN)],calc('rls=0'),S('item.crossbow.loading_end',.8,1.3))
    fn('gun/pull',when('mag<=0',calc('cool=8'),S('block.lever.click',.5,1.8),'function ultra:gun/reload','return 0'),*[when(f'wpn=={i}',calc(f'cool={w_};m{i}-=1;hurt_={h}')) for i,(_,w_,h,_) in enumerate(GUN)],
       calc('fire=12;fires=max(now%256,1);w7=65536+fires*256;act=0'),when('wpn==0',S('entity.generic.explode',.16,2.0),S('entity.firework_rocket.blast',.55,.75)),when('wpn==1',S('entity.generic.explode',.22,1.7),S('entity.firework_rocket.blast',.6,.6)),
       # the shot starts beside the shoulder, where the line of sight through the cross hair passes
       calc('rx=cx;rz=cz;ry=cy+cd+600'),when('mode==1 or mode==4',calc('rx-=fz*46//100;rz+=fx*46//100')),'execute store result score #q v run random value -60..60','execute store result score #p v run random value -60..60',
       calc('t=1'),when('aim==0',calc('t=3')),calc('dx_=lx_+q*t*fz//10000;dy_=ly_+p*t;dz_=lz_-q*t*fx//10000;rmax=700000'),'function ultra:ray','function ultra:gun/targets',
       calc('sx=rx+dx_*(rt//100)//100;sy=ry+dy_*(rt//100)//100;sz=rz+dz_*(rt//100)//100;alarm=30'),
       when('tgt==1',calc('dmg=hurt_;pfx=dx_;pfz=dz_;pow=700;lift=500;hitm=max(now%256,1);hmt=10;fxk=1'),'execute as @e[type=item_display,tag=u.aimed,limit=1] run function ultra:npc/struck',S('entity.arrow.hit_player',.18,1.6)),
       when('tgt==2',calc('push=2600;high=9000;fxk=2'),'execute as @e[type=item_display,tag=u.aimed,limit=1] run function ultra:gun/thing'),
       when('tgt==3',calc('fxk=3'),'execute as @e[type=item_display,tag=u.aimed,limit=1] run function ultra:car/shot'),when('tgt==0',calc('fxk=2')),when('rt<690000','function ultra:spark'),'tag @e[type=item_display,tag=u.aimed] remove u.aimed')
    fn('gun/thing','scoreboard players operation #dx w = #dx_ v','scoreboard players operation #dz w = #dz_ v','scoreboard players set #sd w 0','function ultra:prop/struck')
    fn('gun/targets',calc('tgt=0'),f'execute as {NPC} run function ultra:gun/man',f'execute as {CAR} run function ultra:gun/car',f'execute as {NEAR} run function ultra:gun/prop')
    pick=lambda k:[f'tag @e[type=item_display,tag=u.aimed] remove u.aimed','tag @s add u.aimed',calc(f'tgt={k}')]
    # nearest point of the line to a standing body: along = how far, off = how far beside it
    line=lambda px,pz:[calc(f'ax=({px}-rx)//10;az=({pz}-rz)//10;l2=(dx_*dx_+dz_*dz_)//10000;along=(ax*(dx_//10)+az*(dz_//10))//100*1000//max(l2//10,1)'),]
    fn('gun/man',when('s.ns==10','return 0'),*line('s.nx','s.nz'),calc('off=abs(ax*(dz_//10)-az*(dx_//10))//100;hy=ry+dy_*(along//100)//100-s.ny'),'execute if score #along v matches ..0 run return 0','execute if score #along v >= #rt v run return 0','execute if score #off v matches 3400.. run return 0','execute unless score #hy v matches 0..18600 run return 0',calc('rt=along'),*pick(1),when('hy>13800',calc('hurt_=hurt_*3')))
    fn('gun/prop',*line('s.px','s.pz'),calc('off=abs(ax*(dz_//10)-az*(dx_//10))//100;hy=ry+dy_*(along//100)//100-s.py;hy=abs(hy)-s.b'),'execute if score #along v matches ..0 run return 0','execute if score #along v >= #rt v run return 0','execute if score #off v > @s u.r run return 0','execute if score #hy v matches 1.. run return 0',calc('rt=along'),*pick(2))
    fn('gun/car',*line('s.nx','s.nz'),calc('off=abs(ax*(dz_//10)-az*(dx_//10))//100;hy=ry+dy_*(along//100)//100-s.ny'),'execute if score #along v matches ..0 run return 0','execute if score #along v >= #rt v run return 0','execute if score #off v matches 11000.. run return 0','execute unless score #hy v matches 0..15000 run return 0',calc('rt=along-8000'),*pick(3))
    # ------- a straight line against the solids: from rx ry rz along dx_ dy_ dz_ (length 10000), out rt
    fn('ray',calc('rt=rmax;rs=10000;who=2'),*[when(f'{a}>-12 and {a}<12',calc(f'{a}=12')) for a in('dx_','dy_','dz_')],'function ultra:ray/step',calc('who=0'))
    fn('ray/step','execute if score #rs v > #rt v run return 0',calc('gx=rx+dx_*(rs//100)//100;gz=rz+dz_*(rs//100)//100;gy=ry+dy_*(rs//100)//100'),'function ultra:frame',calc('bx=gx-ox;bz=gz-oz;ro=rx-ox;rq=rz-oz;rp=ry-oy'),
       when('town==1',calc('t=(oy-gy)'),when('t>0',calc('t=(oy-ry)*100//min(dy_//100,-1);rt=min(rt,t)')),calc('zn=(bx+1440000)//160000*8+(bz+640000)//160000'),'execute store result storage ultra:g z int 1 run scoreboard players get #zn v','function ultra:zone_ with storage ultra:g'),
       when('town==0 and dy_<0','function ultra:ground',calc('t=gl-gy'),when('t>0',calc('rt=min(rt,rs)'))),calc('bx=gx;bz=gz;ro=rx;rq=rz;rp=ry'),'function ultra:outer_ with storage ultra:g',calc('rs+=20000'),'function ultra:ray/step')
    fn('ray/box',*[calc(f'p{2*i}=({a}-{o_})*100//({d_}//10)*10;p{2*i+1}=({b}-{o_})*100//({d_}//10)*10') for i,(a,b,o_,d_) in enumerate((('k0','k1','ro','dx_'),('k4','k5','rp','dy_'),('k2','k3','rq','dz_')))],
       calc('t0=max(min(p0,p1),min(p2,p3),min(p4,p5));t1=min(max(p0,p1),max(p2,p3),max(p4,p5))'),'execute if score #t0 v > #t1 v run return 0','execute if score #t1 v matches ..0 run return 0',calc('t0=max(t0,0);rt=min(rt,t0)'))
    # ------- a blow with the hand
    fn('game/blow',calc('dmg=9'),when('combo==4',calc('dmg=18')),f'execute as {NPC} run function ultra:npc/blow')
    fn('npc/blow',when('s.ns==10','return 0'),calc('ax=s.nx-x;az=s.nz-z;f=(ax*hx+az*hz)//10000;sd=abs(ax*hz-az*hx)//10000;dy=abs(s.ny-y)'),'execute if score #dy v matches 14000.. run return 0','execute unless score #f v matches 0..15500 run return 0','execute if score #sd v matches 6000.. run return 0',
       calc('pfx=hx;pfz=hz;pow=900;lift=300;hitm=max(now%256,1);hmt=10;fxk=1'),when('combo==4',calc('pow=2300;lift=1300;fxk=2')),calc('sx=s.nx-hx*20//100;sz=s.nz-hz*20//100;sy=s.ny+13000'),'function ultra:spark',S('entity.player.attack.strong',.8,.95),'function ultra:npc/struck')
    # ======================================================= using things
    cand=lambda:['tag @e[type=item_display,tag=u.use] remove u.use','tag @s add u.use']
    fn('use/scan',calc('pr=0;best=99999999'),when('st!=0','return 0'),f'execute as {NEAR} if score @s u.use matches 1.. run function ultra:use/look',f'execute as {CAR} run function ultra:use/car',
       calc(f'k_=(x-({town.T.X0*10000}))//160000*120+(z-({town.T.Z0*10000}))//160000'),'execute store result storage ultra:g k int 1 run scoreboard players get #k_ v','function ultra:seat_ with storage ultra:g',when('aimq==1',calc('pr=0')))
    fn('seat_','$function ultra:seat/$(k)')
    fn('use/look',calc('ax=s.px-x;az=s.pz-z;dy=abs(s.py-y-6000);d=max(abs(ax),abs(az))+min(abs(ax),abs(az))*4//10;f=(ax*fx+az*fz)//10000'),'execute if score #dy v matches 13000.. run return 0',calc('q=13500'),when('s.use>3',calc('d-=s.r*8//10;f=1'),when('wpn==2',calc('q=30000'))),when('s.use==2',calc('d-=2000')),'execute if score #d v >= #q v run return 0','execute if score #f v matches ..-3000 run return 0','execute if score #d v >= #best v run return 0',calc('best=d;pr=s.use;src=0'),cand())
    fn('use/car',calc('ax=s.nx-x;az=s.nz-z;d=max(abs(ax),abs(az))+min(abs(ax),abs(az))*4//10-14000;q=11000'),when('wpn==2',calc('q=34000')),'execute if score #d v >= #q v run return 0','execute if score #d v >= #best v run return 0','execute if score @s u.cv matches 3200.. run return 0',calc('best=d;pr=4;src=1'),when('s.ck>6',calc('pr=5')),cand())
    seat={}
    for (_,x,y,z,t) in town.seats():
        for a in(-1.4,1.4):
            for b in(-1.4,1.4):seat.setdefault(int((x+a-town.T.X0)//16)*120+int((z+b-town.T.Z0)//16),set()).add((round(float(x),2),round(float(y),2),round(float(z),2),round(float(t))%360))
    for k,l in seat.items():fn(f'seat/{k}',[f'execute if score #x v matches {U(x-1.35)}..{U(x+1.35)} if score #z v matches {U(z-1.35)}..{U(z+1.35)} if score #y v matches {U(y-1.4)}..{U(y+1)} run function ultra:use/seat {{x:{U(x)},y:{U(y-.41)},z:{U(z)},t:{(-t*100)%36000}}}' for x,y,z,t in sorted(l)])
    fn('use/seat','$scoreboard players set #qx v $(x)','$scoreboard players set #qz v $(z)',calc('ax=qx-x;az=qz-z;d=max(abs(ax),abs(az))+min(abs(ax),abs(az))*4//10;f=(ax*fx+az*fz)//10000'),'execute if score #f v matches ..-3000 run return 0','execute if score #d v matches 13500.. run return 0','execute if score #d v >= #best v run return 0',calc('best=d;pr=1;src=2;ux=qx;uz=qz'),'$scoreboard players set #uy v $(y)','$scoreboard players set #uh v $(t)')
    sc=lambda n:calc(f'scb=sc;sc={n};scs=max(now%256,1);sct=0')
    U1='@e[type=item_display,tag=u.use,limit=1]'
    fn('use/go',calc('act=0;combo=0;rl=0;rls=0;go_=pr'),when('go_==1',when('src==0',f'execute as {U1} run function ultra:use/chair'),'function ultra:use/sit'),when('go_==2',f'execute as {U1} run function ultra:use/vend'),when('go_==3',f'execute as {U1} run function ultra:use/till'),when('go_>=4',f'execute as {U1} run function ultra:veh/want'),calc('pr=0'))
    fn('front',calc('dx=2*(s.qx*(s.qz//10)+s.qw*(s.qy//10))//2250;dz=10000-2*(s.qx*(s.qx//10)+s.qy*(s.qy//10))//2250'))      # where a thing looks, from its rotation (scaled 15000)
    fn('dir',*[f'execute store result storage ultra:g {k} double 0.0001 run scoreboard players get #{n} v' for k,n in(('x','dx'),('z','dz'))],'execute as 0-0-0-0-2 run function ultra:dir_ with storage ultra:g','execute store result score #dh v run data get entity 0-0-0-0-2 Rotation[0] 100')
    fn('dir_','$execute positioned 0.0 0 0.0 facing $(x) 0 $(z) run tp @s 0.0 0 0.0 ~ 0')
    fn('use/chair','function ultra:front','function ultra:dir',calc('ux=s.px;uz=s.pz;uh=dh;uy=s.py-s.b+s.sh'))
    fn('use/sit',calc('st=3;how=1;show=60'),sc(1),S('item.armor.equip_leather',.4,.8))
    fn('use/vend','function ultra:front','tag @e[type=item_display] remove u.vend','tag @s add u.vend',calc('ux=s.px+dx*8300//10000;uz=s.pz+dz*8300//10000;uy=y;dx=-dx;dz=-dz'),'function ultra:dir',calc('uh=dh;st=3;how=2'),sc(4))
    fn('use/till',calc('ax=s.px-x;az=s.pz-z;dx=ax;dz=az'),'function ultra:dir',calc('uh=dh;ux=x;uz=z;uy=y;st=3;how=3'),sc(7),'tag @e[type=item_display] remove u.vend','tag @s add u.vend')
    # the drawer runs out of the till or back in
    fn('use/drawer','function ultra:front',calc('t=1900'),when('s.old==77',calc('t=-1900')),calc('s.px+=dx*t//10000;s.pz+=dz*t//10000'),'execute store result score #q v if score @s u.old matches 77','execute if score #q v matches 0 run scoreboard players set @s u.old 77','execute if score #q v matches 1 run scoreboard players set @s u.old 0','data modify entity @s interpolation_duration set value 5','function ultra:prop/send')
    fn('game/state',when('st==3 and how<4','function ultra:use/do'),when('st==3 and how==4','return run function ultra:veh/walk'),when('st==3 and how==5','function ultra:veh/door'),when('st==1','function ultra:veh/tick'),when('st==2','function ultra:fall/tick'),when('st==4','function ultra:fall/dead'),calc('kjp=kj'))
    fn('calm',calc('vx=0;vz=0;vy=0;speed=0;ground=1;lf=lf*70//100;ls=ls*70//100;skid=skid*70//100;crouch=crouch*68//100;air=air*50//100;act=0;low=0;swim=0'))
    fn('use/do','function ultra:calm',calc('sct+=1;floor=uy;y+=(uy-y)*35//100;x+=(ux-x)*28//100;z+=(uz-z)*28//100;dh=(uh-head+18000)%36000-18000;head+=dh*28//100'),f'execute as 0-0-0-0-2 run function ultra:facing',
       when('how==1','function ultra:use/sitting'),when('how==2','function ultra:use/vending'),when('how==3',when('sct==13',f'execute as @e[type=item_display,tag=u.vend,limit=1] run function ultra:use/drawer',S('block.note_block.bell',.5,1.6),S('block.chest.open',.4,1.7)),when('sct>=29','function ultra:use/end')))
    fn('use/sitting',when('sc==1 and sct>14',calc('t=kf+kb+kl+kr+kj+press'),when('t>0',sc(12),S('item.armor.equip_leather',.4,1.)),when('hurt>0','function ultra:use/end')),when('sc==12 and sct>=15','function ultra:use/end'))
    fn('use/end',calc('st=0;scb=sc;sc=0;scs=max(now%256,1);wait=6;how=0'))
    can='@e[type=item_display,tag=u.can,limit=1]'
    fn('use/vending',when('sc==4 and sct==17',S('block.note_block.bit',.4,1.5)),when('sc==4 and sct==24',S('block.iron_trapdoor.open',.35,.7)),when('sc==4 and sct==34',S('block.chain.fall',.8,.8),'function ultra:use/can'),when('sc==4 and sct>=48',sc(5)),
       when('sc==5 and sct==21',f'execute as {can} run function ultra:prop/gone',S('entity.item.pickup',.4,.9)),when('sc==5 and sct>=40',sc(6),S('block.lava.extinguish',.25,2.)),
       when('sc==6 and sct==14',S('entity.generic.drink',.6,1.)),when('sc==6 and sct==26',S('entity.generic.drink',.6,1.)),when('sc==6 and sct>=62',calc('hp=min(hp+30,100);msg=10;msgt=50'),'function ultra:use/end'))
    fn('use/can',calc('py=uy+3300;dx=ux+hx*48//100;dz=uz+hz*48//100'),'function ultra:spawn/at {n:"can"}','tag @e[type=item_display,tag=u.new] add u.can','tag @e[type=item_display,tag=u.new] remove u.new')
    # a new loose thing at dx, py, dz
    fn('spawn/at','$data modify storage ultra:g n set value "$(n)"',g('x','#dx v',XZ,'double'),g('z','#dz v',XZ,'double'),'function ultra:spawn/at_ with storage ultra:g')
    fn('spawn/at_','$execute positioned $(x) -90 $(z) summon item_display run function ultra:spawn/$(n)')
    # ======================================================= hurt, thrown, dead
    fn('game/hurt',when('dead==1','return 0'),calc('hp-=hurt;hs=max(now%256,1);hst=20;regen=100'),S('entity.player.hurt',.8,1.),when('hp<=0',calc('hp=0'),when('st!=2',calc('pvy=1500;pvx=vx;pvz=vz'),'function ultra:fall/go')))
    # pvx pvy pvz: how fast the player is thrown
    fn('fall/go',when('st==1','function ultra:veh/out'),calc('t=pvx*hx//10000+pvz*hz//10000;how=0'),when('t>0',calc('how=1')),calc('dx=pvx;dz=pvz'),when('how==0',calc('dx=-pvx;dz=-pvz')),calc('t=abs(pvx)+abs(pvz);roh=head'),when('t>300','function ultra:dir',calc('roh=dh')),
       calc('st=2;vx=pvx;vz=pvz;vy=pvy;ground=0;lay=0;aim=0;rl=0;act=0;roll=0;y+=400;uf=0;stun=0'),when('how==0',sc(9)),when('how==1',sc(14)))
    # the taser: every muscle locks, and it takes a while to come round
    fn('fall/taser',when('st!=0','return 0'),calc('st=2;how=2;vx=vx//3;vz=vz//3;vy=0;ground=0;lay=0;aim=0;rl=0;act=0;roll=0;uf=0;roh=head;stun=70'),sc(15),S('entity.bee.hurt',.9,1.9),S('entity.firework_rocket.twinkle',.8,1.6))
    fn('fall/tick',calc('sct+=1;act=0;low=0;crouch=crouch*70//100;lf=lf*80//100;ls=ls*80//100;skid=0;dh=(roh-head+18000)%36000-18000;head+=dh*30//100'),when('stun>0',calc('stun-=1;t=stun%9'),when('t==0 and stun>20',S('entity.bee.hurt',.5,2.),calc('fxk=5;sx=x;sy=y+4000;sz=z'),'function ultra:spark')),
       when('lay==0',when('ground==1',calc('vx=vx*80//100;vz=vz*80//100')),'function ultra:fall/body',calc('t=abs(vx)+abs(vz)'),when('ground==1 and t<420 and sct>28',calc('lay=1;sct=0;vx=0;vz=0')),when('sct>140',calc('lay=1;sct=0'))),
       when('lay==1',calc('vx=0;vz=0'),when('hp<=0 and sct>10',calc('st=4;dead=1;ds=max(now%256,1);dt=0;heat=0')),when('hp>0 and sct>12 and stun<=0',sc(11),calc('lay=2'))),when('lay==2 and sct>=31','function ultra:use/end'),
       f'execute as 0-0-0-0-2 run function ultra:facing')
    fn('fall/body',calc('x=clamp(x+vx,-23000000,23000000);z=clamp(z+vz,-19800000,19800000);px=x;pz=z;gx=x;gz=z;gy=y;rr=3000'),'function ultra:walls',calc('x=gx;z=gz;floor=max(gl,-101500)'),when('hits>0',calc('vx=(x-px)*3//10+vx//3;vz=(z-pz)*3//10+vz//3')),
       when('ground==1 and floor<y',calc('ground=0;vy=0')),when('ground==0',calc('vy-=500;y+=vy'),when('y<=floor',calc('y=floor;t=-vy;vy=t*22//100;vx=vx*72//100;vz=vz*72//100'),when('t>900',S('entity.player.big_fall',.7,.8)),when('vy<500',calc('vy=0;ground=1')))),when('ground==1 and floor>y',calc('y=floor')))
    fn('fall/dead','function ultra:calm',calc('dt+=1'),when('dt>=95','function ultra:fall/back'))
    foot=np.concatenate([np.asarray(a)[:,:3] for a in w])          # x z y of the pavements; one wakes up on the pavement nearest to a clinic
    clinic=[(float(p[0]+s[0]),float(p[2]+s[1]),float(p[1]+s[2])) for (x,_,z),k in zip(town.C['rooms'],town.ROOMK) if k in('clinic','dental') for p in[foot[np.abs(foot[:,:2]-[x,z]).sum(1).argmin()]] for t in town.WHERE[town.intile(x,z)] for s in[town.shift(t)]]
    fn('fall/back',calc('best=999999999'),*[l for x,y,z in clinic for l in(calc(f't=max(abs(x-{U(x)}),abs(z-{U(z)}))'),'execute if score #t v < #best v run function ultra:fall/near {x:%d,y:%d,z:%d}'%(U(x),U(y),U(z)))],calc('x=ux;y=uy;z=uz;hp=100;dead=0;st=0;pick=2;wpn=2'),'function ultra:warp')
    fn('fall/near',calc('best=t'),*[f'$scoreboard players set #u{k} v $({k})' for k in 'xyz'])
    # ======================================================= driving
    GOAL='@e[type=item_display,tag=u.goal,limit=1]'
    # to the door on the left: beside the car straight there, from the other side round the nearer end
    fn('veh/want','tag @e[type=item_display] remove u.goal','tag @s add u.goal',when('src==0',*[when(f's.kind=={town.PN.index(n)}',calc(f'vk={i}')) for i,n in enumerate(VN)]),when('src==1',calc('vk=s.ck;s.cs=400')),g('k','#vk v'),'function ultra:veh/kind with storage ultra:g','function ultra:veh/where',calc('t=(x-gmx)*gmf//10000+(z-gmz)*gmg//10000-sf;end_=1'),when('t<0',calc('end_=-1')),calc('st=3;how=4;show=0;wt_=0;sc=0'))
    fn('veh/where',when('src==0','function ultra:front','function ultra:dir',calc('gmx=s.px;gmz=s.pz;gmh=dh;gmy=s.py-s.b')),when('src==1',calc('gmx=s.nx;gmz=s.nz;gmh=s.nh;gmy=s.ny')),calc('hq=head;head=gmh'),'execute as 0-0-0-0-2 run function ultra:facing',calc('gmf=hx;gmg=hz;head=hq'),'execute as 0-0-0-0-2 run function ultra:facing')
    fn('veh/walk',f'execute unless entity {GOAL} run return run function ultra:use/end',f'execute as {GOAL} run function ultra:veh/where',calc('wt_+=1;pf=((x-gmx)*gmf+(z-gmz)*gmg)//10000;pl=((x-gmx)*gmg-(z-gmz)*gmf)//10000;tf=df;tl=dl'),
       when('pl<hw+1500',calc('tf=end_*(hl+5500)'),when('pf<hl+3500 and pf>-hl-3500',calc('tl=min(pl,-hw-4200)'))),
       calc('ux=gmx+(gmf*tf+gmg*tl)//10000;uz=gmz+(gmg*tf-gmf*tl)//10000;dx=ux-x;dz=uz-z;l=max(max(abs(dx),abs(dz))+min(abs(dx),abs(dz))*4//10,1);t=min(l,2300);vx=dx*t//l;vz=dz*t//l;x+=vx;z+=vz;y+=clamp(gmy-y,-600,600);floor=y;ground=1;speed+=(t-speed)*35//100;act=0;low=0;air=0;crouch=0;skid=0;lf=0;ls=0'),
       when('l>700','function ultra:dir',calc('t=(dh-head+18000)%36000-18000;head+=t*35//100')),'execute as 0-0-0-0-2 run function ultra:facing','function ultra:stride',calc('p1=(phase+90000000)//5000;phase+=speed*10000//st_;p2=(phase+90000000)//5000'),when('p1!=p2 and speed>250','function ultra:step'),
       when('l<700 and tf==df',calc('how=5;wt_=0;speed=0;vx=0;vz=0')),when('wt_>120',calc('how=5;wt_=0;speed=0;vx=0;vz=0')))
    fn('veh/door',f'execute unless entity {GOAL} run return run function ultra:use/end',f'execute as {GOAL} run function ultra:veh/where',calc('wt_+=1;speed=0;vx=0;vz=0;t=(gmh+9000-head+18000)%36000-18000;head+=t*30//100'),'execute as 0-0-0-0-2 run function ultra:facing',when('wt_==2',sc(7)),
        when('vk<7',when('wt_==3',f'execute as {GOAL} run function ultra:door/open'),when('src==1 and wt_==14',f'execute as {GOAL} run function ultra:car/pull'),calc('q=15'),when('src==1',calc('q=30')),
            when('wt_>q',calc('ux=gmx+(gmf*sf+gmg*(hw+3500))//10000;uz=gmz+(gmg*sf-gmf*(hw+3500))//10000;dx=ux-x;dz=uz-z;l=max(max(abs(dx),abs(dz))+min(abs(dx),abs(dz))*4//10,1);t=min(l,1100);x+=dx*t//l;z+=dz*t//l;q+=8'),when('wt_>=q',f'execute as {GOAL} run function ultra:veh/in'))),
        when('vk>6',when('src==1',when('wt_==9',f'execute as {GOAL} run function ultra:car/pull'),when('wt_>=26',f'execute as {GOAL} run function ultra:veh/in')),when('src==0 and wt_>=10',f'execute as {GOAL} run function ultra:veh/in')))
    # ------- the driver's door. One door in the world moves at a time: tag u.door; dst as in the shader, dage ticks since then, dcl ticks until it is shut again
    DOOR_='@e[type=item_display,tag=u.door,limit=1]'
    fn('door/open',when('dst>0','function ultra:door/none'),'tag @s add u.door',calc('dst=1+(now+1)//2%8;dage=0;dcl=0;s.dw=(72000-gmh)%36000*256//36000*65536'),'function ultra:door/word',S('block.iron_door.open',.6,1.3))
    fn('door/shut',when('dst<10',calc('dcl=2'),'return 0'),when('dst>10','return 0'),calc('dst=11+(now+1)//2%8;dage=0'),f'execute as {DOOR_} run function ultra:door/word')
    fn('door/none',calc('dst=0;dcl=0'),f'execute as {DOOR_} run function ultra:door/word','tag @e[type=item_display] remove u.door')
    fn('door/tick',calc('dage+=1'),when('dst<10 and dage>=14',calc('dst=10'),f'execute as {DOOR_} run function ultra:door/word'),when('dst>10 and dage==10',S('block.iron_door.close',.6,1.2)),when('dst>10 and dage>=14','function ultra:door/none'),when('dcl>0',calc('dcl-=1'),when('dcl==0','function ultra:door/shut')))
    fn('door/word',calc('s.do=dst'),'execute if entity @s[tag=u.mine] run return 0','execute if entity @s[tag=u.car] run return run function ultra:car/word','function ultra:prop/tint')
    # it goes over to what takes the place of the car
    fn('door/pass','tag @e[type=item_display] remove u.door','tag @s add u.door',calc('s.do=dst;s.dw=(72000-gmh)%36000*256//36000*65536'))
    fn('veh/in','tag @e[type=item_display] remove u.mine',calc('ux=x;uz=z;ent=9'),when('src==0',*[when(f's.kind=={town.PN.index(n)}',calc(f'vk={i}')) for i,n in enumerate(VN)],'function ultra:front','function ultra:dir',calc('mx=s.px;mz=s.pz;my=s.py-s.b;head=dh;vp=s.paint;vv=0;mcar=s.oc'),'execute store result storage ultra:g i int 1 run scoreboard players get @s u.taken','execute if score @s u.taken matches 0.. run function ultra:veh/taken with storage ultra:g','function ultra:prop/going'),
       when('src==1',calc('vk=s.ck;vp=s.cp;mx=s.nx;mz=s.nz;my=s.ny;head=s.nh;vv=0'),when(f'vk=={VN.index("police")}',calc(f'vp={town_paint("police")}')),'function ultra:car/robbed'),'function ultra:veh/make',calc('st=1;ste=0;pit=0;mvy=0;show=70;first=0;kpr=1;mgr=1;mvx=0;mvz=0'),sc(2),when('vk>6',calc('sc=3')),S('entity.iron_golem.repair',.25,.6),g('r','#head v',.01,'double'),'function ultra:veh/look with storage ultra:g')
    fn('veh/look','$rotate @p[tag=u.play] $(r) 9')
    for i,n in enumerate(VN):hl,hw,vm,ac,sl,sy,sf=VEH[n];fn(f'veh/k{i}',calc(f'hl={U(hl)};hw={U(hw)};vmax={vm};acc={ac};sl={U(sl)};sy_={U(sy)};sf={U(sf)};clen=hl;cwid=hw;df={U(HINGE[n]-1.25) if n in HINGE else U(sf+.25)};dl=hw+{5000 if n in HINGE else 4200}'),f'data merge storage ultra:g {{n:"{n}",b:{DEEP+town.HULL[n][1]:.2f}d}}')
    fn('veh/taken','$scoreboard players set $(i) u.taken 1')
    fn('veh/kind','$function ultra:veh/k$(k)')
    # The game leaves out whatever stands in a part of the world that was never on the screen, unless it is outside the world: so everything that moves stands DEEP metres
    # below its place and is drawn that much higher, with a box round it that reaches from there to well above the eye.
    disp=lambda tags,n,col=0,ty=0:f'data merge entity @s {{Tags:["ultra",{tags}],width:16f,height:460f,view_range:16f,teleport_duration:2,interpolation_duration:2,item:{{id:"minecraft:stone",count:1,components:{{"minecraft:item_model":"ultra:{n}","minecraft:custom_model_data":{{colors:[I;{col}]}}}}}},transformation:{{translation:[0f,{DEEP+ty}f,0f],left_rotation:[0f,0f,0f,1f],scale:[2f,2f,2f],right_rotation:[0f,0f,0f,1f]}}}}'
    col='execute store result entity @s item.components."minecraft:custom_model_data".colors[0] int 1 run scoreboard players get #t v'
    fn('veh/make',g('k','#vk v'),'function ultra:veh/kind with storage ultra:g',g('x','#mx v',XZ,'double'),*low('my'),g('z','#mz v',XZ,'double'),g('r','#head v',.01,'double'),'function ultra:veh/make_ with storage ultra:g')
    fn('veh/make_','$execute positioned $(x) $(y) $(z) summon item_display run function ultra:veh/init {n:"$(n)",b:$(b)}')
    fn('veh/init',['$'+disp('"u.mine"','p_$(n)').replace(f'[0f,{DEEP}f,0f]','[0f,$(b)f,0f]')],when('vk<7 and dst>0',calc('gmh=head;dcl=11'),'function ultra:door/pass'),calc('t=(vp+s.do*12)*256+200'),when('s.do>0',calc('t+=s.dw')),calc('vcol=t'),col)
    fn('veh/out','function ultra:veh/hush',calc('xt_=0;mdo=0'),f'execute as {MINE} run scoreboard players operation #mdo v = @s u.do',calc('dx=mx;dz=mz;t=my+hh_;py=my'),*[when(f'vk=={i}',calc(f'py+={U(town.HULL[n][1])}'),*[when(f'vp=={p}',f'function ultra:spawn/at {{n:"{n}{p}"}}') for p in PAINTS(n)]) for i,n in enumerate(VN)],'execute as @e[type=item_display,tag=u.new] run function ultra:veh/left',f'tag {MINE} add u.going','tag @e[type=item_display,tag=u.going] remove u.mine',calc('gone_=4;exx=bx_;exz=bz_;ext=7'),
       # step out to the left; the walls push the player to a free place
       calc('y=my;st=0;scb=sc;sc=0;scs=max(now%256,1);vx=0;vz=0;vv=0;wait=8;kmh=0;snap=1;side=1'),'function ultra:veh/side',when('off<hw+1500',calc('side=-1'),'function ultra:veh/side'),calc('x=gx;z=gz;y=gl;floor=gl;ground=1'))
    # in small steps, so that nobody comes out behind a wall
    fn('veh/side',calc('gx=mx+hx*sf//10000;gz=mz+hz*sf//10000;gy=my+3000;rr=2600'),*[l for _ in range(6) for l in(calc('gx+=side*hz*(hw+5500)//60000;gz-=side*hx*(hw+5500)//60000'),'function ultra:walls')],calc('off=((gx-mx)*hz-(gz-mz)*hx)//10000*side'))
    fn('veh/left',calc('hq=head;head=hq%36000//2'),'execute as 0-0-0-0-2 run function ultra:facing',calc('s.qy=hx*3//2;s.qw=hz*3//2;s.qx=0;s.qz=0;s.vx=vx;s.vz=vz;t=abs(vx)+abs(vz);s.oc=mcar;mcar=0'),when('t>600',calc('s.on=1')),when('mdo>0 and dst>0',calc('gmh=hq;dcl=max(dcl,9)'),'function ultra:door/pass','function ultra:prop/tint'),'function ultra:prop/send','tag @s add u.near','tag @s remove u.new',calc('head=hq'),'execute as 0-0-0-0-2 run function ultra:facing')
    fn('veh/tick',calc('sct+=1;th_=kf-kb'),when('xt_>0',calc('xt_-=1;th_=0;vv=vv*86//100')),calc('ste+=((kr-kl)*10000-ste)*17//100;av=abs(vv);snd=now%12'),
       when('th_==1 and vv>=0',calc('vv+=acc*(vmax-vv)//vmax')),when('th_==1 and vv<0',calc('vv+=300')),when('th_==-1 and vv>300',calc('vv-=290')),when('th_==-1 and vv<=300 and vv>-3600',calc('vv-=80')),when('th_==0',calc('vv-=vv*8//1000'),when('vv>14',calc('vv-=14')),when('vv<-14',calc('vv+=14')),when('vv>=-14 and vv<=14',calc('vv=0'))),
       when('kj==1',calc('vv=vv*95//100')),when('my<-96000',calc('vv=clamp(vv*90//100,-900,900)')),
       calc('w_=min(av*13//100,1250000//max(av,300));w_=ste*w_//10000'),when('kj==1',calc('w_=w_*15//10')),when('vv<0',calc('w_=-w_')),calc('head+=w_'),'execute as 0-0-0-0-2 run function ultra:facing',
       # what slides sideways dies away; with the hand brake it lasts
       calc('sl_=(mvx*-hz+mvz*hx)//10000;k=62'),when('kj==1',calc('k=92')),calc('sl_=sl_*k//100;mvx=(hx*vv-hz*sl_)//10000;mvz=(hz*vv+hx*sl_)//10000;mx+=mvx;mz+=mvz;mx=clamp(mx,-22950000,22950000);mz=clamp(mz,-19750000,19750000);lz=max(hl-hw,2000);oxx=0;ozz=0;tw=0;hits_=0'),
       # two circles, front and back, against the walls
       *[l for sg in(1,-1) for l in(calc(f'gx=mx+hx*lz//10000*{sg};gz=mz+hz*lz//10000*{sg};px=gx;pz=gz;gy=my+2500;rr=hw'),'function ultra:walls',calc(f'dx=gx-px;dz=gz-pz;oxx+=dx;ozz+=dz;tw+={sg}*(dz*hx-dx*hz)//10000;hits_+=hits;y{"f" if sg>0 else "r"}=max(gl,-101000)'))],
       when('hits_>0','function ultra:veh/crash'),calc('ty=(yf+yr)//2'),when('my>ty and mgr==0',calc('mvy-=500;my+=mvy')),when('mgr==1',calc('mvy=clamp(ty-omy,-1500,1500)'),when('ty>=my-900',calc('my=ty')),when('ty<my-900',calc('mgr=0;my+=mvy'))),when('my<=ty',when('mvy<-2600',S('entity.iron_golem.hurt',.5,.7)),calc('my=ty;mgr=1')),calc('omy=ty'),
       calc('t=clamp((yr-yf)*2865//max(lz,1000),-3500,3500);pit+=(t-pit)*35//100;hh_=0'),
       # the thing itself, then the player on the seat
       'data merge storage ultra:g {}',g('x','#mx v',XZ,'double'),*low('my'),g('z','#mz v',XZ,'double'),f'execute as {MINE} run function ultra:put5 with storage ultra:g',f'execute as {MINE} run function ultra:veh/turn',
       calc('x=mx;z=mz;vx=mvx;vz=mvz;speed=0;y=my+sy_-sf*pit//5730;floor=y;bx_=x+hx*sf//10000+hz*sl//10000;bz_=z+hz*sf//10000-hx*sl//10000;t=0;g_=0;ground=1;air=0;crouch=0;lf=0;skid=0;kmh=av*72//10000;t=pit'),
       when('ent>0',calc('ent-=1;bx_+=(ux-bx_)*ent*ent//81;bz_+=(uz-bz_)*ent*ent//81')),
       when('slow>0',calc('slow=min(slow,abs(vv))'),when('vv<0',calc('slow=-slow')),calc('vv-=slow')),calc('slow=0;crash=0'),
       when('snd==0','function ultra:veh/hum'),calc('hut=max(hut-1,0)'),*[when(f'hut==1 and hum=={i}',f'stopsound @a {a} ultra:engine',f'stopsound @a {a} ultra:road') for i,a in enumerate(('neutral','player'))],calc('t=abs(sl_)'),when('t>1300 and ground==1',calc('t=now%4'),when('t==0',S('block.netherrack.break',.18,1.7))),
       when('press==0 and ks==0',calc('kpr=0')),when('kpr==0',calc('t=press+ks'),when('t>0 and xt_==0',when('vk>6 or av>2600',calc('xt_=1')),when('xt_==0',calc('xt_=15;gmh=head'),f'execute as {MINE} run function ultra:door/open'))),when('xt_==1',calc('pvx=mvx;pvz=mvz'),'function ultra:veh/out'))
    fn('put5','$tp @s $(x) $(y) $(z) 0 0')
    fn('veh/turn',calc('t=(128+clamp(ste//79,-127,127))*65536+vp*256+200'),when('s.do>0',calc('t=((72000-head)%36000*256//36000*256+vp+s.do*12)*256+200')),when('t!=vcol',calc('vcol=t'),col),calc('l=0'),when('vk>6',calc('t=clamp(ste*av//30000,-5200,5200);ls+=(t-ls)*30//100;l=ls//2')),calc('hq=head;head=hq%36000//2'),'execute as 0-0-0-0-2 run function ultra:facing',calc('s_=hx;c_=hz;head=hq'),'execute as 0-0-0-0-2 run function ultra:facing',
       calc('a_=pit*873//1000;b_=10000-a_*a_//20000;d_=10000-l*l//20000;x1_=c_*a_//10000;y1_=s_*b_//10000;z1_=-s_*a_//10000;w1_=c_*b_//10000;qa=(x1_*d_+y1_*l)//10000;qb=(y1_*d_-x1_*l)//10000;qc=(z1_*d_+w1_*l)//10000;qd=(w1_*d_-z1_*l)//10000'),
       'data modify storage ultra:t r set value {start_interpolation:0,transformation:{left_rotation:[0f,0f,0f,1f]}}',*[f'execute store result storage ultra:t r.transformation.left_rotation[{i}] float 0.0001 run scoreboard players get #q{"abcd"[i]} v' for i in range(4)],'data modify entity @s {} merge from storage ultra:t r')
    fn('veh/crash',calc('mx+=oxx//2;mz+=ozz//2;head+=clamp(tw*2865//max(lz,1000),-700,700);t=(oxx*hx+ozz*hz)//10000;q=abs(t)'),when('vv>0 and t<0',calc('vv=max(vv+t*2,0)')),when('vv<0 and t>0',calc('vv=min(vv+t*2,0)')),calc('vv=vv*94//100'),
       when('q>1500 and mute<=0',calc('mute=8;w4=0;fxk=4;sx=mx+hx*hl//10000;sz=mz+hz*hl//10000;sy=my+6000'),'function ultra:spark',S('entity.iron_golem.damage',.9,.7),S('block.glass.break',.5,.8),when('q>5200',calc('hurt=(q-4200)//300'),'function ultra:game/hurt')))
    # engine: a low buzz whose pitch climbs in every gear. Two sources take turns, so that never two of them lie over each other for long
    fn('veh/hum',calc('lo=0;up=2800;gr=0'),*[when(f'av>={a}',calc(f'lo={a};up={b};gr={i}')) for i,(a,b) in enumerate(((2800,5600),(5600,8800),(8800,12400),(12400,17600)),1)],calc('p=500+(av-lo)*(470-gr*45)//(up-lo)+gr*42;q=30;hum=1-hum'),when('gr==0',calc('p=500+av*400//2800')),when('th_==1',calc('p+=60;q=48')),when('av<120 and th_==0',calc('p=500;q=20')),when('vk==6',calc('p=p*85//100')),when('vk>6',calc('p=p*145//100')),
       calc('p=clamp(p,500,1700);t=min(av//320,38)'),g('p','#p v',.001,'double'),g('v','#q v',.01,'double'),g('w','#t v',.01,'double'),*[when(f'hum=={i}',f'function ultra:veh/hum{i} with storage ultra:g') for i in(0,1)])
    for i,(a,b) in enumerate((('player','neutral'),('neutral','player'))):fn(f'veh/hum{i}',f'$execute at {SEATF} run playsound ultra:engine {a} @a ~ ~ ~ $(v) $(p)',f'$execute at {SEATF} run playsound ultra:road {a} @a ~ ~ ~ $(w) .6',calc('hut=3'))
    fn('veh/hush',*[f'stopsound @a {a} ultra:{b}' for a in('player','neutral') for b in('engine','road')])
    # ======================================================= the other cars
    T1='@e[type=item_display,tag=u.fresh,limit=1]'
    fn('car/more',f'execute store result score #n_ v if entity {CAR[:-1]},tag=!u.pol]',f'execute if score #n_ v matches {CARS}.. run return 0','execute store result score #a_ v run random value -2..2','execute store result score #b_ v run random value -2..2',calc(f'c_=((x-({town.T.X0*10000}))//640000+a_)*30+(z-({town.T.Z0*10000}))//640000+b_'),g('c','#c_ v'),'function ultra:car/pick with storage ultra:g')
    fn('car/pick','$execute unless data storage ultra:way c.c$(c) run return 0','$execute store result score #q v run data get storage ultra:way c.c$(c)','execute store result score #p v run random value 0..99999',calc('p%=q'),g('i','#p v'),'function ultra:car/pick2 with storage ultra:g')
    fn('car/pick2','$execute store result score #q v run data get storage ultra:way c.c$(c)[$(i)]',calc('cl_=q//4096;ci_=q%4096'),g('l','#cl_ v'),g('i','#ci_ v'),'function ultra:car/pick3 with storage ultra:g')
    fn('car/pick3','$data modify storage ultra:g a set from storage ultra:way d.d$(l)[$(i)]','execute store result score #sx v run data get storage ultra:g a[0]','execute store result score #sz v run data get storage ultra:g a[1]','execute store result score #sy v run data get storage ultra:g a[2]','execute store result score #sh v run data get storage ultra:g a[3]',
       calc('ax=abs(sx-x);az=abs(sz-z);d=max(ax,az)'),'execute unless score #d v matches 480000..1500000 run return 0',calc('f=(sx-x)//100*(fx//100)+(sz-z)//100*(fz//100)'),when('f>0 and d<950000','return 0'),calc('free_=1'),f'execute as {CAR} run function ultra:car/clear',when('free_==0','return 0'),
       g('x','#sx v',XZ,'double'),g('z','#sz v',XZ,'double'),'function ultra:car/new_ with storage ultra:g')
    fn('car/clear',calc('ax=abs(s.nx-sx);az=abs(s.nz-sz);d=max(ax,az)'),when('d<170000',calc('free_=0')))
    fn('car/new_',f'$execute positioned $(x) -{DEEP} $(z) summon item_display run function ultra:car/init')
    mix=['sedan']*4+['hatch']*3+['suv']*3+['van','truck','truck','taxi','taxi','moto','moto','scooter'];
    fn('car/init',f'execute store result score #q v run random value 0..{len(mix)-1}','execute store result score #p v run random value 0..10',*[when(f'q=={i}',calc(f'ck_={VN.index(n)}'+(f';p={town_paint(n)}' if n=='taxi' else ''))) for i,n in enumerate(mix)],*[when(f'ck_=={i}',f'function ultra:car/k{i}') for i in range(len(VN))],
       calc('s.cl=cl_;s.ci=ci_;s.cf=0;s.cv=2000;s.nx=sx;s.nz=sz;s.ny=sy;s.nh=sh;s.cs=0;s.ct=0;s.ck=ck_;s.cp=p;s.ns=20;s.wa=0;s.slot=0;s.bl=0'),'execute store result score @s u.slot run data get storage ultra:s vehs[-1]','data remove storage ultra:s vehs[-1]',calc('t=p*256+s.slot'),col,'function ultra:car/fetch','tag @s add u.me','function ultra:car/driver','tag @s remove u.me')
    for i,n in enumerate(VN):fn(f'car/k{i}',disp('"u.car"','p_'+n,0,round(town.HULL[n][1],2)),calc(f's.hl={U(VEH[n][0])};s.hw={U(VEH[n][1])}'))
    # somebody sits in it
    fn('car/driver','data modify storage ultra:g s set from storage ultra:s skin[0]','data remove storage ultra:s skin[0]','execute store result score #k v run data get storage ultra:g s','function ultra:car/seat')
    fn('car/seat',*[when(f'ck_=={i}','execute at @s summon item_display run function ultra:car/sit {x:%.2f,y:%.2f,z:%.2f,m:%d}'%(VEH[n][4],DEEP+VEH[n][5],VEH[n][6],ID['ride'] if n in BIKE else ID['drive'])) for i,n in enumerate(VN)],f'ride {T1} mount @s',f'tag {T1} remove u.fresh')
    fn('car/sit',['$'+disp('"u.driver","u.fresh"','man').replace(f'translation:[0f,{DEEP}f,0f]','translation:[$(x)f,$(y)f,$(z)f]')],calc('s.nk=k'),'$scoreboard players set #t v $(m)',calc('t=(t+t*16)*65536+k'),col)
    fn('car/fetch',calc('s.ci=s.ci'),g('l','@s u.cl'),g('i','@s u.ci'),*[calc(f'k_=s.cl;j_=s.ci+1')],*[when(f'k_=={i} and j_>={n}',calc('j_=0')) for i,n in enumerate(DL)],g('j','#j_ v'),'function ultra:car/fetch_ with storage ultra:g',*[f'execute store result score @s u.{p}{n} run data get storage ultra:g {q}[{i}]' for p,q in(('a','a'),('b','b')) for i,n in enumerate('xzyhv')],'function ultra:car/word')
    fn('car/word',calc('t=(s.bh-s.ah+18000)%36000-18000;t=(128+clamp(t*26//1000,-127,127))*65536+s.cp*256+s.slot'),when('s.do>0',calc('t=s.dw+(s.cp+s.do*12)*256+s.slot')),col)
    fn('car/fetch_','$data modify storage ultra:g a set from storage ultra:way d.d$(l)[$(i)]','$data modify storage ultra:g b set from storage ultra:way d.d$(l)[$(j)]')
    fn('car/tick','execute if entity @s[tag=u.pol] run return run function ultra:pol/tick',calc('ax=x-s.nx;az=z-s.nz;d=max(abs(ax),abs(az))'),'execute if score #d v matches 1900000.. run return run function ultra:car/gone',
       calc('ux_=(s.bx-s.ax)//4;uz_=(s.bz-s.az)//4;goal=min(s.av,s.bv);f=(ax*(ux_//10)+az*(uz_//10))//1000;sd=(ax*(uz_//10)-az*(ux_//10))//1000;sd=abs(sd);dy=abs(y-s.ny);wall_=0'),
       # gently to a stop for whoever stands on the road ahead
       calc('look_=s.hl+26000+s.cv*13;w_=s.hw+6500'),when('st==1',calc('look_+=22000;w_+=6000')),when('f>0 and dy<25000 and mode>0',when('f<look_ and sd<w_',calc('goal=0;wall_=1'))),
       'function ultra:car/men',calc('t=(now+s.slot)%3'),when('t==0','function ultra:car/ahead'),when('s.wa>0',calc('wall_=2')),
       when('wall_>0',calc('goal=0;s.ct+=1')),when('wall_==0',calc('s.ct=max(s.ct-4,0)')),when('wall_==1 and s.ct>130',calc('s.ct=60')),when('wall_==1 and s.ct>33 and s.ct<42',when('s.ct==34 or s.ct==39','function ultra:car/horn')),
       # stands in the way of others for long: away with it as soon as nobody looks
       when('s.ct>80 and wall_==2',calc('t=(s.nx-x)//100*(fx//100)+(s.nz-z)//100*(fz//100)'),when('t<0 and d>200000','return run function ultra:car/gone'),when('d>650000','return run function ultra:car/gone')),
       when('s.cs>0',calc('goal=0;s.cs-=1')),
       when('s.cv<goal',calc('s.cv=min(s.cv+70,goal)')),when('s.cv>goal',calc('t=170'),when('f<s.hl+30000 and wall_==1',calc('t=210')),when('wall_==2',calc('t=420')),calc('s.cv=max(s.cv-t,goal)')),
       calc('s.cf+=s.cv'),when('s.cf>=40000',calc('s.cf-=40000;s.ci+=1'),*[when(f's.cl=={i} and s.ci>={n}',calc('s.ci=0')) for i,n in enumerate(DL)],'function ultra:car/fetch'),
       calc('k=s.cf//40;s.nx=s.ax+(s.bx-s.ax)*k//1000;s.nz=s.az+(s.bz-s.az)*k//1000;s.ny=s.ay+(s.by-s.ay)*k//1000;t=(s.bh-s.ah+18000)%36000-18000;s.nh=s.ah+t*k//1000;t=(s.ay-s.by)*143//1000'),
       'execute if score @s u.cv matches 1.. run function ultra:car/put','function ultra:car/lod',when('d<130000 and dy<25000','function ultra:car/near'))
    # further off a simpler model
    fn('car/lod',calc('t=(now+s.slot)%8'),when('t!=0','return 0'),'execute if entity @s[tag=!u.low] if score #d v matches 290000.. run function ultra:car/low','execute if entity @s[tag=u.low] if score #d v matches ..250000 run function ultra:car/full')
    for w,e in(('low','_l'),('full','')):fn('car/'+w,f'tag @s {"add" if e else "remove"} u.low',*[when(f's.ck=={i}',f'data modify entity @s item.components."minecraft:item_model" set value "ultra:p_{n}{e}"') for i,n in enumerate(VN) if n in props.LOWS])
    fn('car/horn',calc('t=0'),when(f's.ck=={VN.index("truck")}',calc('t=1')),when('s.ck>6',calc('t=2')),*[when(f't=={i}',near('block.note_block.trumpet',1.,a),near('block.note_block.trumpet',.9,b)) for i,(a,b) in enumerate(((1.,1.26),(.75,.94),(1.41,1.41)))])
    # is another car in this one's lane? The boxes of both, seen along this one's way; whoever comes later also looks at where the others will be
    fn('car/ahead',calc('s.wa=0;mex=s.nx;mez=s.nz;mel=s.hl;mew=s.hw;mes=s.slot;mev=s.cv;far_=9000+s.cv*13+s.cv//10*(s.cv//10)//8;far_=min(far_,220000);hit_=0'),'tag @s add u.me','execute at @s as @e[type=item_display,tag=u.car,tag=!u.me,distance=..26] run function ultra:car/other',f'execute as {NEAR} if score @s u.use matches 4..5 run function ultra:car/parked','tag @s remove u.me',when('hit_==1',calc('s.wa=1')))
    fn('car/other',when('hit_==1','return 0'),calc('ox_=(s.bx-s.ax)//4;oz_=(s.bz-s.az)//4;ax=s.nx-mex;az=s.nz-mez;bl_=s.hl;bw_=s.hw;sp_=2200'),'function ultra:car/lane',when('hit_==0 and s.slot<mes and s.cv>900',calc('ax+=ox_*(s.cv//10)//1000*13;az+=oz_*(s.cv//10)//1000*13'),'function ultra:car/lane',when('hit_==0',calc('ax+=ox_*(s.cv//10)//1000*13;az+=oz_*(s.cv//10)//1000*13'),'function ultra:car/lane')))
    fn('car/parked',when('hit_==1','return 0'),calc('ax=s.px-mex;az=s.pz-mez;t=max(abs(ax),abs(az))'),'execute if score #t v matches 260000.. run return 0','function ultra:front',calc('ox_=dx;oz_=dz;bl_=s.c;bw_=s.a;sp_=900'),'function ultra:car/lane')
    fn('car/lane',calc('f_=(ax*(ux_//10)+az*(uz_//10))//1000;sd_=(ax*(uz_//10)-az*(ux_//10))//1000;c_=abs(ox_*ux_//10000+oz_*uz_//10000);q_=abs(ox_*uz_//10000-oz_*ux_//10000);t=f_-mel-(c_*bl_+q_*bw_)//10000;l_=abs(sd_)-mew-(q_*bl_+c_*bw_)//10000-sp_'),'execute if score #f_ v matches ..0 run return 0','execute if score #l_ v matches 0.. run return 0','execute if score #t v > #far_ v run return 0',calc('hit_=1'))
    fn('car/men',calc('mex=s.nx;mez=s.nz;mey=s.ny;mel=s.hl;mew=s.hw;mev=s.cv;brk_=mel+13000+mev*14;mhit=0'),'execute at @s positioned ^ ^ ^2 as @e[type=item_display,tag=u.npc,distance=..9] run function ultra:car/man',when('mhit==1',calc('s.cs=50;s.cv=s.cv*50//100')))
    fn('car/man',when('s.ns==7','return 0'),calc('px=s.nx-mex;pz=s.nz-mez;f_=(px*(ux_//10)+pz*(uz_//10))//1000;sd_=(px*(uz_//10)-pz*(ux_//10))//1000;t=abs(s.ny-mey);ps=mew+2300-abs(sd_);pf=mel+2300-abs(f_)'),when('t>15000 or s.ns==13','return 0'),when('f_>0 and f_<brk_ and ps>-2600',calc('wall_=1')),
       'execute if score #pf v matches ..0 run return 0','execute if score #ps v matches ..0 run return 0',when('s.ns>7 and s.ns<11','return 0'),
       when('mev>1300 and f_>0',calc('pfx=ux_;pfz=uz_;pow=max(mev*95//100,1500);lift=1000+mev//6;s.ne-=6+mev//160;s.ni+=2;mhit=1;t=heat'),'function ultra:npc/react',calc('heat=t'),near('entity.iron_golem.damage',.8,.6),near('entity.player.hurt',.9,1.),'return run function ultra:npc/throw'),
       calc('q=1'),when('sd_<0',calc('q=-1')),calc('t=min(ps,900)*q;s.nx+=uz_*t//10000;s.nz-=ux_*t//10000'),'function ultra:npc/put')
    # walkers go round what is parked in their way
    fn('npc/round',calc('mex=s.nx;mez=s.nz;mey=s.ny'),f'execute as {NEAR[:-1]},scores={{u.use=4..5}}] run function ultra:npc/car_',calc('s.nx=mex;s.nz=mez'))
    fn('npc/car_',calc('px=mex-s.px;pz=mez-s.pz;t=max(abs(px),abs(pz))'),'execute if score #t v matches 36000.. run return 0','function ultra:front',calc('f_=(px*(dx//10)+pz*(dz//10))//1000;sd_=(px*(dz//10)-pz*(dx//10))//1000;ps=s.a+2600-abs(sd_);pf=s.c+2600-abs(f_)'),'execute if score #pf v matches ..0 run return 0','execute if score #ps v matches ..0 run return 0',
       calc('q=1'),when('sd_<0',calc('q=-1')),when('ps<=pf',calc('mex+=dz*ps//10000*q;mez-=dx*ps//10000*q')),when('ps>pf',calc('q=1'),when('f_<0',calc('q=-1')),calc('mex+=dx*pf//10000*q;mez+=dz*pf//10000*q')))
    fn('car/put',g('x','@s u.nx',XZ,'double'),g('z','@s u.nz',XZ,'double'),g('r','@s u.nh',.01,'double'),when('t!=s.bl',calc('s.bl=t;t=t*873//1000'),'data modify entity @s start_interpolation set value 0','execute store result entity @s transformation.left_rotation[0] float 0.0001 run scoreboard players get #t v'),*low('s.ny'),'function ultra:car/put_ with storage ultra:g')
    fn('car/put_','$tp @s $(x) $(y) $(z) $(r) 0','$execute on passengers run rotate @s $(r) 0')
    # beside the player: it is solid, and when it is fast it throws
    fn('car/near',when('st==1','return run function ultra:car/meet'),calc('ax=x-s.nx;az=z-s.nz;f=(ax*(ux_//10)+az*(uz_//10))//1000;sd=(ax*(uz_//10)-az*(ux_//10))//1000;pf=s.hl+2600-abs(f);ps=s.hw+2600-abs(sd)'),'execute if score #pf v matches ..0 run return 0','execute if score #ps v matches ..0 run return 0',
       when('st>1','return 0'),when('s.cv>1500 and f>0','return run function ultra:car/hits'),
       when('ps<=pf',when('sd>=0',calc('x+=uz_*ps//10000;z-=ux_*ps//10000')),when('sd<0',calc('x-=uz_*ps//10000;z+=ux_*ps//10000'))),when('ps>pf',when('f>=0',calc('x+=ux_*pf//10000;z+=uz_*pf//10000')),when('f<0',calc('x-=ux_*pf//10000;z-=uz_*pf//10000'))))
    fn('car/hits',when('safe>0','return 0'),calc('pvx=ux_*s.cv//9000;pvz=uz_*s.cv//9000;pvy=1500+s.cv//5;hurt=min(4+s.cv//450,30);safe=90;s.cs=80;s.cv=s.cv*35//100;fxk=3;sx=x;sy=y+9000;sz=z'),'function ultra:spark',S('entity.iron_golem.damage',1.,.6),S('entity.player.big_fall',.9,.7),'function ultra:game/hurt','execute unless score #st v matches 2 run function ultra:fall/go')
    # the player's car against a box at qx_ qz_ looking along ux_ uz_, half sizes bl_ bw_: three circles, each pushed out by the shorter way. nx_ nz_ = which way
    fn('veh/box',calc('gox=0;goz=0;twi=0;nx_=0;nz_=0;lz=max(hl-hw,2000)'),*[l for o in(1,-1,0) for l in(calc(f'ax=mx+gox+hx*lz//10000*{o}-qx_;az=mz+goz+hz*lz//10000*{o};az-=qz_;f=(ax*(ux_//10)+az*(uz_//10))//1000;sd=(ax*(uz_//10)-az*(ux_//10))//1000;pf=bl_+hw-abs(f);ps=bw_+hw-abs(sd);o_={o}'),'execute if score #pf v matches 1.. if score #ps v matches 1.. run function ultra:veh/shove')],
       when('gox==0 and goz==0','return 0'),calc('mx+=gox;mz+=goz;head+=clamp(twi*1400//lz,-500,500);x+=gox;z+=goz;bx_+=gox;bz_+=goz;hn=(hx*nx_+hz*nz_)//10000;vn=vv*hn//10000'),when('vn<0',calc('vv-=vn*hn//10000*11//10')))
    fn('veh/shove',when('ps<=pf',calc('q=1'),when('sd<0',calc('q=-1')),calc('nx_=uz_*q;nz_=-ux_*q;t=ps')),when('ps>pf',calc('q=1'),when('f<0',calc('q=-1')),calc('nx_=ux_*q;nz_=uz_*q;t=pf')),calc('gox+=nx_*t//10000;goz+=nz_*t//10000;twi+=o_*(nz_*hx//10000-nx_*hz//10000)*(t//10)//1000'))
    fn('car/meet',calc('qx_=s.nx;qz_=s.nz;bl_=s.hl;bw_=s.hw'),'function ultra:veh/box',when('gox==0 and goz==0','return 0'),calc('t=(ux_*nx_+uz_*nz_)//10000*s.cv//10000;rel=max(t-vn,0);s.cs=70;s.cv=0'),when('f<0 and vn<0',calc('s.cv=-vn*6//10')),
       when('rel>1800 and mute<=0',calc('mute=10;fxk=4;q=abs(hn);q=(q*hl+(10000-q)*hw)//10000;sx=mx-nx_*q//10000;sz=mz-nz_*q//10000;sy=y+7000;heat=min(heat+12,220)'),'function ultra:spark',S('entity.iron_golem.damage',1.,.75),S('block.glass.break',.6,.8),when('rel>7000',calc('hurt=(rel-5000)//320'),'function ultra:game/hurt')))
    # a parked one gives way slowly
    fn('veh/parked',when('st!=1','return 0'),'function ultra:front',calc('ux_=dx;uz_=dz;qx_=s.px;qz_=s.pz;bl_=s.c;bw_=s.a;t=abs(s.py-s.b-my)'),'execute if score #t v matches 12000.. run return 0','function ultra:veh/box',when('gox==0 and goz==0','return 0'),
       when('vn<-250',calc('t=-vn*45//100;s.vx-=nx_*t//10000;s.vz-=nz_*t//10000;s.wy+=clamp(twi*2,-9000,9000);s.on=1;s.rest=0')),when('vn<-1800 and mute<=0',calc('mute=8;fxk=4;q=abs(hn);q=(q*hl+(10000-q)*hw)//10000;sx=mx-nx_*q//10000;sz=mz-nz_*q//10000;sy=my+7000'),'function ultra:spark',S('entity.iron_golem.damage',.9,.7),S('block.glass.break',.5,.8),when('vn<-7000',calc('hurt=(-vn-5000)//320'),'function ultra:game/hurt')))
    fn('car/shot',calc('s.cs=50;heat=min(heat+8,220)'),near('entity.iron_golem.hurt',.8,1.3))
    fn('car/gone','execute on passengers run function ultra:car/leave','function ultra:car/unslot','kill @s')
    fn('car/unslot',when('s.slot<=0','return 0'),'data modify storage ultra:s vehs append value 0','execute store result storage ultra:s vehs[-1] int 1 run scoreboard players get @s u.slot',calc('s.slot=0'))
    fn('car/leave',f'execute if score @s u.nk matches {skins.POLICE[0]} run return run kill @s',f'execute if score @s u.nk matches {skins.POLICE[1]} run return run kill @s','data modify storage ultra:s skin append value 0','execute store result storage ultra:s skin[-1] int 1 run scoreboard players get @s u.nk','kill @s')
    # the driver is pulled out, gets up and then runs or fights; the empty car stays for the player
    fn('car/pull',calc('kk_=-1'),'execute on passengers run scoreboard players operation #kk_ v = @s u.nk','execute on passengers run kill @s',calc('sx=gmx+(gmf*sf+gmg*sl)//10000;sz=gmz+(gmg*sf-gmf*sl)//10000;sy=gmy+sy_;sh=gmh;job=7;ocn=ocn%30000+1;mcar=ocn;heat=min(heat+25,220);ex=gmx+(gmf*(df-13000)+gmg*(hw+8500))//10000;ez=gmz+(gmg*(df-13000)-gmf*(hw+8500))//10000;ey=gmy'),'function ultra:npc/new','execute as @e[type=item_display,tag=u.npc,tag=!u.set] run function ultra:npc/drag',S('item.armor.equip_leather',.8,.7))
    fn('car/robbed',calc('t=0'),'execute on passengers run scoreboard players set #t v 1',when('t==1','function ultra:car/pull'),'function ultra:car/unslot','tag @s remove u.car','tag @s remove u.pol','tag @s add u.going',calc('gone_=4'))
    # ======================================================= people
    mo=lambda n:[calc(f'mo={ID[n]}'),'function ultra:npc/mo']
    fn('npc/mo',when('s.nm==mo','return 0'),calc('s.nl=s.nm;s.nm=mo;s.mt=now%256'),'function ultra:npc/tint')
    fn('npc/tint',calc('t=(max(s.nm,0)+max(s.nl,0)*16)*65536+s.mt*256+s.nk+s.ng*128'),col)
    fn('npc/put',g('x','@s u.nx',XZ,'double'),g('z','@s u.nz',XZ,'double'),g('r','@s u.nh',.01,'double'),*low('s.ny'),'function ultra:npc/put_ with storage ultra:g')
    fn('npc/put_','$tp @s $(x) $(y) $(z) $(r) 0')
    fn('npc/face',calc('dx=x-s.nx;dz=z-s.nz'),'function ultra:dir',calc('s.nh=dh'))
    # new: at sx sy sz sh, #job 0 walker 1 staff 2 guest 3 police
    fn('npc/new',g('x','#sx v',XZ,'double'),g('z','#sz v',XZ,'double'),*low('sy'),g('r','#sh v',.01,'double'),'function ultra:npc/new_ with storage ultra:g')
    fn('npc/new_','$execute positioned $(x) $(y) $(z) rotated $(r) 0 summon item_display run function ultra:npc/init')
    fn('npc/init',disp('"u.npc"','man').replace('scale:[2f,2f,2f]','scale:[1f,1f,1f]').replace('width:16f','width:5f'),calc('s.nx=sx;s.ny=sy;s.nz=sz;s.nh=sh;s.hx_=sx;s.hz_=sz;s.hh=sh;s.nj=job;s.ns=0;s.nt=0;s.nf=0;s.ni=0;s.ne=100;s.ng=0;s.nl=0;s.nm=0;s.mt=(now-60)%256;s.bl=0;s.sd=1;s.n4=0;s.oc=0;s.nk=kk_'),
       when('job!=1 and job!=3 and job!=5 and job!=6','execute if score #kk_ v matches ..-1 store result score @s u.nk run data get storage ultra:s skin[0]','execute if score #kk_ v matches ..-1 run data remove storage ultra:s skin[0]'),'execute store result score #q v run random value 0..99',calc('s.nr=0'),when('q>44',calc('s.nr=1')),when('q>73',calc('s.nr=2')),when('q>91',calc('s.nr=3')),when('job==1',calc('s.nr=min(s.nr,1);s.ns=12')),when('job==2',calc('s.ns=1;s.nr=min(s.nr,2)')),when('job==3',calc('s.nr=3;s.ne=150;s.ng=1;s.ns=6')),when('job==5',calc('s.nr=3;s.ne=150;s.ns=12')),when('job==6',calc('s.nr=min(s.nr,1);s.ns=13;s.nj=1')),
       'function ultra:npc/tint','function ultra:npc/shade','function ultra:npc/put',calc('kk_=-1'))
    fn('npc/shade','execute unless data storage ultra:s mans[0] run return 0','execute store result score #t v run data get storage ultra:s mans[-1]','data remove storage ultra:s mans[-1]','execute at @s summon item_display run function ultra:npc/ghost','ride @e[type=item_display,tag=u.fresh,limit=1] mount @s','tag @e[type=item_display,tag=u.fresh] remove u.fresh')
    fn('npc/ghost',disp('"u.ghost","u.fresh"','cells_man',0,.88).replace('width:16f','width:5f'),calc('s.slot=t'),col)
    fn('npc/gone','execute on passengers run function ultra:npc/unghost',when(f's.nj!=1 and s.nj!=3 and s.nj!=5 and s.nk!={skins.POLICE[0]} and s.nk!={skins.POLICE[1]}','data modify storage ultra:s skin append value 0','execute store result storage ultra:s skin[-1] int 1 run scoreboard players get @s u.nk'),'kill @s')
    fn('npc/unghost','data modify storage ultra:s mans append value 0','execute store result storage ultra:s mans[-1] int 1 run scoreboard players get @s u.slot','kill @s')
    # walkers: a random spot of a round near the player, not right before the eyes
    fn('npc/more',f'execute store result score #n_ v if entity @e[type=item_display,tag=u.npc,scores={{u.nj=0}}]',f'execute if score #n_ v matches {WALKERS}.. run return 0',calc('job=0;kk_=-1'),'function ultra:npc/spot')
    fn('npc/spot','execute store result score #a_ v run random value -1..1','execute store result score #b_ v run random value -1..1',calc('gx=x+a_*640000;gz=z+b_*640000'),'function ultra:frame',when('town==0','return 0'),'function ultra:tcode/go','execute store result score #p v run random value 0..99999','execute store result score #q v run random value 0..1',calc('c_=code*2+q'),*[when(f'c_=={i}',calc(f'p%={n}')) for i,n in enumerate(WL)],
       calc('i_=p'),g('c','#c_ v'),g('i','#i_ v'),'function ultra:npc/spot_ with storage ultra:g',calc('sx+=ox;sz+=oz;sy+=oy;ax=sx-x;az=sz-z;d=max(abs(ax),abs(az));f=ax//100*(fx//100)+az//100*(fz//100)'),'execute if score #d v matches 850000.. run return 0','execute if score #d v matches ..170000 run return 0',when('d<430000 and f>0','return 0'),when('job==3 and copn<6','function ultra:npc/clear',when('ok==0',calc('copn+=1'),'return 0')),calc('copn=0'),'function ultra:npc/new',
       f'execute as @e[type=item_display,tag=u.npc,tag=!u.set] run function ultra:npc/onway')
    # police come from where they can see the player
    fn('npc/clear',calc('ok=0'),when('d>480000','return 0'),calc('px=x-sx;pz=z-sz;l=max(max(abs(px),abs(pz))+min(abs(px),abs(pz))*4//10,1);rx=sx;ry=sy+15000;rz=sz;dx_=px//100*1000//(l//100+1)*10;dz_=pz//100*1000//(l//100+1)*10;dy_=(y-sy-2000)//10*1000//(l//10+1);rmax=l*96//100'),'function ultra:ray',when('rt>=rmax',calc('ok=1')))
    fn('npc/onway','tag @s add u.set',when('job!=0 and job!=3','return 0'),calc('s.nc=c_;s.nw=i_;s.hx_=ox;s.hz_=oz;s.hh=oy'),'function ultra:npc/next')
    fn('npc/spot_','$data modify storage ultra:g a set from storage ultra:way w.w$(c)[$(i)]',*[f'execute store result score #{n} v run data get storage ultra:g a[{i}]' for i,n in enumerate(('sx','sz','sy','sh'))])
    fn('tcode/go',g('t','#tn v'),'function ultra:tcode/go_ with storage ultra:g');fn('tcode/go_','$function ultra:tcode/$(t)')
    for (i,j),(k,s,lv,_) in town.T.TILES.items():fn(f'tcode/{i*30+j}',calc(f'code={town.code(k,s)}'))
    fn('npc/next',calc('s.nw+=1;c_=s.nc'),*[when(f'c_=={i} and s.nw>={n}',calc('s.nw=0')) for i,n in enumerate(WL)],g('c','@s u.nc'),g('i','@s u.nw'),'function ultra:npc/next_ with storage ultra:g',calc('s.tx+=s.hx_;s.tz+=s.hz_;s.ty+=s.hh'))
    fn('npc/next_','$data modify storage ultra:g a set from storage ultra:way w.w$(c)[$(i)]',*[f'execute store result score @s u.{n} run data get storage ultra:g a[{i}]' for i,n in enumerate(('tx','tz','ty','th'))])
    # ------- one person, every other tick
    fn('npc/tick',when('s.ns==7','return run function ultra:npc/fly'),calc('t=(now+s.nk)%2'),when('t==1','return 0'),calc('ax=x-s.nx;az=z-s.nz;d=max(abs(ax),abs(az))+min(abs(ax),abs(az))*4//10;s.nf=max(s.nf-2,0);age=(now-s.mt)%256'),when('age>150',calc('s.mt=(now-60)%256;s.nl=s.nm'),'function ultra:npc/tint'),'execute if score #d v matches 1050000.. run return run function ultra:npc/gone',
       when('d<30000 and dead==0','function ultra:npc/near'),when('aim==1 and wpn<2 and st==0 and d<260000',when('s.ns<4 or s.ns>10',when('s.ns!=14 and s.ns!=16','function ultra:npc/aimed'))),when('alarm>0 and d<330000','function ultra:npc/hear'),
       calc('q=s.ns'),*[when(f'q=={i}',f'return run function ultra:npc/{n}') for i,n in((0,'walk'),(1,'stand'),(2,'back'),(3,'angry'),(4,'flee'),(5,'chase'),(6,'shoot'),(8,'lie'),(9,'rise'),(10,'dead'),(11,'cower'),(12,'staff'),(13,'sit'),(14,'daze'),(15,'greet'),(16,'pulled'),(17,'owner'),(18,'take'))])
    fn('npc/walk',calc('ex=s.tx-s.nx;ez=s.tz-s.nz;l=max(abs(ex),abs(ez))+min(abs(ex),abs(ez))*4//10'),when('l<2600','function ultra:npc/next',calc('ex=s.tx-s.nx;ez=s.tz-s.nz;l=max(abs(ex),abs(ez))+min(abs(ex),abs(ez))*4//10')),calc('l=max(l,1);s.nx+=ex*1250//l;s.nz+=ez*1250//l;s.ny+=clamp(s.ty-s.ny,-500,500);t=(s.th-s.nh+18000)%36000-18000;s.nh+=t*16//100'),mo('walk'),when('d<200000','function ultra:npc/round'),'function ultra:npc/put',
       calc('t=(now//2+s.nk*7)%240'),when('t==0','execute store result score #q v run random value 0..9',when('q<4',calc('s.ns=1;s.nt=90'))))
    fn('npc/stand',calc('s.nt-=2;t=(s.nk*31)%3'),when('s.nj==2','return run function ultra:npc/shop'),when('t==0',mo('talk')),when('t>0',mo('idle')),when('s.nt<=0',calc('s.ns=0')))
    # guests in a shop look here and there
    fn('npc/shop',mo('idle'),calc('t=(now//2+s.nk*13)%130'),when('t==0','execute store result score #q v run random value -9000..9000',calc('s.nh=s.hh+q'),'function ultra:npc/put'))
    fn('npc/heed',calc('t=s.hh'),when('d<70000','function ultra:npc/heed_'),calc('t=(t-s.nh+18000)%36000-18000'),when('t<120 and t>-120','return 0'),calc('s.nh+=clamp(t*22//100,-1100,1100)'),'function ultra:npc/put')
    fn('npc/heed_',calc('dx=ax;dz=az'),'function ultra:dir',calc('t=clamp((dh-s.hh+18000)%36000-18000,-9000,9000)+s.hh'))
    fn('npc/staff','function ultra:npc/heed',mo('idle'),when('d<42000 and s.nt<=0',calc('s.nt=600;s.ns=1;s.nf=0'),near('entity.villager.ambient',.5,1.1),mo('talk'),calc('s.ns=15')),calc('s.nt=max(s.nt-2,0)'))
    fn('npc/sit',mo('sit'))
    fn('npc/greet','function ultra:npc/heed',calc('s.nt-=2'),when('s.nt<510',calc('s.ns=12')))
    # from the seat to the road beside the car, then up again
    fn('npc/drag','tag @s add u.set',calc('s.oc=ocn;s.ns=16;s.nt=0;s.tx=ex;s.tz=ez;s.ty=ey;s.nc=0;s.nw=0;s.nl=0;s.nm=-1'),mo('pulled'),near('entity.villager.hurt',.9,1.1))
    fn('npc/pulled',calc('s.nt+=2;k=clamp(s.nt*625,0,10000);k=k*(20000-k)//10000;s.nx=s.hx_+(s.tx-s.hx_)*(k//10)//1000;s.nz=s.hz_+(s.tz-s.hz_)*(k//10)//1000;t=clamp(s.nt*1000,0,10000);s.ny=s.ty+(sy_*(10000-t))//10000'),when('s.nt>=12',calc('s.ny=s.ty')),'function ultra:npc/put',when('s.nt>=50',calc('s.ns=17;s.nt=0;s.nf=0;s.nw=26')))
    # ------- it was their car (s.oc = its number): after it as long as the player can be seen, and when it stands still the player is pulled out and the car goes back on the road
    # which car, own_: 0 none within reach, 1 the player sits in it, 2 it stands there empty. gmx gmz gmy gmh gmf gmg = its place, vk its kind
    fn('own/find',calc('own_=0;oc_=s.oc'),when('st==1 and mcar==s.oc',calc('own_=1;gmx=mx;gmz=mz;gmy=my;gmh=head;gmf=hx;gmg=hz;av=abs(vv)')),when('st!=1 and st!=3','execute as @e[type=item_display,tag=u.prop,scores={u.oc=1..}] if score @s u.oc = #oc_ v run function ultra:own/prop'))
    fn('own/prop',calc('own_=2;av=0;src=0'),*[when(f's.kind=={town.PN.index(n)}',calc(f'vk={i}')) for i,n in enumerate(VN)],g('k','#vk v'),'function ultra:veh/kind with storage ultra:g','function ultra:veh/where')
    fn('npc/owner',when('dead==1',calc('s.oc=0;s.ns=3;s.nt=52'),'return 0'),calc('s.nt+=2'),when('s.nw>0',calc('s.nw-=2'),'function ultra:npc/face','function ultra:npc/put',mo('angry'),'return 0'),when('s.nf<=0','function ultra:npc/see',calc('s.nf=16'),when('s.n4==1',calc('s.nt=0'))),when('s.nt>150',calc('s.oc=0;s.ni=0;s.ns=3;s.nt=52'),'return 0'),
        calc('t=(now//2+s.nk*3)%34'),when('t==0',near('entity.villager.no',.9,.8)),'function ultra:own/find',when('own_==0',when('st==0 and s.n4==1 and d<330000',calc('s.ns=5;s.nt=300;s.nf=0'),'return 0'),when('d<16000','function ultra:npc/face','function ultra:npc/put',mo('angry'),'return 0'),calc('ex=ax;ez=az')),
        when('own_>0','function ultra:own/way'),calc('l=max(abs(ex),abs(ez))+min(abs(ex),abs(ez))*4//10'),when('own_>0 and l<4200 and av<700 and tf==df',calc('s.ns=18;s.nt=0;s.nm=-1;s.tx=s.nx;s.tz=s.nz'),'return 0'),when('own_>0 and l<3000',calc('s.nh=gmh+9000'),'function ultra:npc/put',mo('angry'),'return 0'),
        calc('l=max(l,1);mvx_=ex//10*1000//(l//10+1)*10;mvz_=ez//10*1000//(l//10+1)*10;stp=min(l,5800)'),mo('run'),'function ultra:npc/step')
    # to the driver's door, round the nearer end when it is on the other side
    fn('own/way',calc('px=s.nx-gmx;pz=s.nz-gmz;t=max(abs(px),abs(pz))'),when('t>140000',calc('ex=-px;ez=-pz;tf=-999999'),'return 0'),calc('pf=(px*gmf+pz*gmg)//10000;pl=(px*gmg-pz*gmf)//10000;tf=df;tl=dl+800;end_=1'),when('pf<sf',calc('end_=-1')),when('pl<hw+1500',calc('tf=end_*(hl+5500)'),when('pf<hl+3500 and pf>-hl-3500',calc('tl=min(pl,-hw-4200)'))),
        calc('ex=gmx+(gmf*tf+gmg*tl)//10000-s.nx;ez=gmz+(gmg*tf-gmf*tl)//10000-s.nz'))
    # the door open, the player out, in, and off
    fn('npc/take','function ultra:own/find',when('own_==0 or dead==1',calc('s.ns=17;s.nt=0'),'return 0'),calc('s.nt+=2'),when('own_==1 and av>1700 and s.nt<16',calc('s.ns=17;s.nt=0'),when('dst>0',calc('dcl=2')),'return 0'),
        when('own_==1 and s.nt>16',calc('s.nt=16')),when('s.nt==2',mo('punch'),when('vk<7',when('own_==1',f'execute as {MINE} run function ultra:door/open'),when('own_==2','execute as @e[type=item_display,tag=u.prop,scores={u.oc=1..}] if score @s u.oc = #oc_ v run function ultra:door/open'),calc('dcl=60'))),
        when('s.nt==16 and own_==1',calc('s.nm=-1'),mo('punch'),near('entity.villager.no',1.,.7),'function ultra:own/throw','return 0'),
        calc('t=clamp((s.nt-20)*1000,0,10000);k=df+(sf-df)*t//10000;l=dl+(sl-dl)*t//10000;ex=gmx+(gmf*k+gmg*l)//10000;ez=gmz+(gmg*k-gmf*l)//10000;s.nx+=(ex-s.nx)*40//100;s.nz+=(ez-s.nz)*40//100;s.nh=gmh+9000'),when('s.nt>20 and s.nt<26',mo('walk')),'function ultra:npc/put',when('s.nt>=30','function ultra:own/drive'))
    fn('own/throw',calc('pvx=gmg*1700//10000;pvz=-gmf*1700//10000;pvy=1500;hurt=4'),S('item.armor.equip_leather',.9,.7),'function ultra:game/hurt','execute if score #st v matches 1 run function ultra:fall/go')
    fn('own/drive',calc('k=s.nk;ck_=vk;kk_=s.oc'),'execute as @e[type=item_display,tag=u.prop,scores={u.oc=1..}] if score @s u.oc = #oc_ v run function ultra:own/swap',when('own_!=3',calc('s.ns=17;s.nt=0'),'return 0'),'execute on passengers run function ultra:npc/unghost','kill @s')
    fn('own/swap',calc('p=s.paint;own_=3'),'function ultra:own/lane',g('x','#gmx v',XZ,'double'),g('z','#gmz v',XZ,'double'),*low('gmy'),g('r','#gmh v',.01,'double'),'function ultra:own/swap_ with storage ultra:g','function ultra:prop/going')
    fn('own/swap_','$execute positioned $(x) $(y) $(z) rotated $(r) 0 summon item_display run function ultra:own/init')
    fn('own/init',*[when(f'ck_=={i}',f'function ultra:car/k{i}') for i in range(len(VN))],calc('s.cl=bcl;s.ci=bci-1;s.cf=0;s.cv=0;s.nx=gmx;s.nz=gmz;s.ny=gmy;s.nh=gmh;s.cs=24;s.ct=0;s.ck=ck_;s.cp=p;s.ns=20;s.wa=0;s.slot=0;s.bl=0;s.ax=gmx;s.az=gmz;s.ay=gmy;s.ah=gmh;s.av=9000;s.bv=9000;s.bx=bbx;s.bz=bbz;s.by=bby;s.bh=bbh'),
        'execute store result score @s u.slot run data get storage ultra:s vehs[-1]','data remove storage ultra:s vehs[-1]',when('best>=300000',calc('s.cs=900000000')),when('best<300000','function ultra:own/join'),when('vk<7 and dst>0',calc('dcl=4'),'function ultra:door/pass'),'function ultra:car/word','tag @s add u.me','function ultra:car/seat','tag @s remove u.me',calc('t=(s.ay-s.by)*143//1000;s.bl=t+1'),'function ultra:car/put')
    fn('own/join',calc('ex=bbx-gmx;ez=bbz-gmz;px=ex//10;pz=ez//10;q=px*px+pz*pz;l=max(abs(px),abs(pz))+min(abs(px),abs(pz))*4//10;l=max(l,1);l=(l+q//l)//2;l=(l+q//l)//2'),'execute if score #l v matches ..4000 run return 0',
        calc('t=(bbh-gmh+18000)%36000-18000;s.cf=40000-l*10;s.ax=bbx-ex*100//(l//40);s.az=bbz-ez*100//(l//40);s.ay=bby-(bby-gmy)*100//(l//40);s.ah=bbh-t*100//(l//40)'))
    # the point of a lane some metres ahead that suits best: beside the car, far, wrong way = dear
    fn('own/lane',calc(f'best=300000;bcl=0;bci=1;bbx=gmx+gmf*4;bbz=gmz+gmg*4;bby=gmy;bbh=gmh;c_=((gmx+gmf*7)-({town.T.X0*10000}))//640000*30+((gmz+gmg*7)-({town.T.Z0*10000}))//640000'),g('c','#c_ v'),'data modify storage ultra:g L set value []','function ultra:own/list with storage ultra:g','function ultra:own/next')
    fn('own/list','$data modify storage ultra:g L set from storage ultra:way c.c$(c)')
    fn('own/next','execute unless data storage ultra:g L[0] run return 0','execute store result score #q v run data get storage ultra:g L[-1]','data remove storage ultra:g L[-1]',calc('cl_=q//4096;ci_=q%4096'),g('l','#cl_ v'),g('i','#ci_ v'),'function ultra:own/point with storage ultra:g','function ultra:own/next')
    fn('own/point','$data modify storage ultra:g a set from storage ultra:way d.d$(l)[$(i)]','execute store result score #sx v run data get storage ultra:g a[0]','execute store result score #sz v run data get storage ultra:g a[1]',calc('ex=sx-gmx;ez=sz-gmz;t=max(abs(ex),abs(ez))'),'execute if score #t v matches 200000.. run return 0','execute store result score #sy v run data get storage ultra:g a[2]','execute store result score #sh v run data get storage ultra:g a[3]',
        calc('f=ex//100*gmf//100+ez//100*gmg//100;sd=ex//100*gmg//100-ez//100*gmf//100;t=(sh-gmh+18000)%36000-18000;q=abs(sd)+abs(f-75000)+abs(t)*9'),when('f<30000',calc('q+=100000')),when('q<best',calc('best=q;bcl=cl_;bci=ci_;bbx=sx;bbz=sz;bby=sy;bbh=sh')))
    fn('npc/cower',mo('scared'),calc('s.nt-=2'),when('s.nt<=0','function ultra:npc/home'))
    fn('npc/home',when('s.nj==7',when('s.oc>0 and d<600000',calc('s.ns=17;s.nt=0;s.nf=0'),'return 0'),calc('s.ns=1;s.nt=30000;s.oc=0'),'return 0'),calc('s.ns=2;s.bl=0'),when('s.nj==5',calc('s.ng=0'),'function ultra:npc/tint'),when('s.nj==1 or s.nj==5',calc('s.ns=12;s.nt=400;s.nh=s.hh;s.nx=s.hx_;s.nz=s.hz_'),'function ultra:npc/put'),when('s.nj==2',calc('s.ns=1;s.nx=s.hx_;s.nz=s.hz_;s.nh=s.hh'),'function ultra:npc/put'))
    fn('npc/daze',calc('s.nt-=2'),when('s.nt<=0',calc('s.ns=s.n4;s.nt=240;s.nf=10'),when('s.ns==3',calc('s.nt=52')),when('s.ns==6 and s.ng==0',calc('s.ng=1'),near('item.crossbow.loading_middle',.7,1.4),'function ultra:npc/tint')))
    fn('npc/angry','function ultra:npc/face','function ultra:npc/put',mo('angry'),calc('s.nt-=2'),when('s.nt<=0',calc('t=s.ni'),when('t>=3 and s.nr>0',calc('s.ns=5;s.nt=400;s.ni=0')),when('t<3','function ultra:npc/home')))
    # a step in the direction mvx mvz (length 10000) with the length stp; who runs against something goes along it
    fn('npc/step',when('s.bl>0',calc('s.bl-=1;t=mvx_;mvx_=-mvz_*s.sd;mvz_=t*s.sd')),calc('gx=s.nx+mvx_*stp//10000;gz=s.nz+mvz_*stp//10000;gy=s.ny;rr=2600;px=s.nx;pz=s.nz'),'function ultra:walls',calc('s.nx=gx;s.nz=gz;s.ny+=clamp(max(gl,-100000)-s.ny,-3000,2500);t=(abs(gx-px)+abs(gz-pz))*2'),when('t<stp and s.bl==0',calc('s.bl=9;s.sd=-s.sd')),
       calc('dx=mvx_;dz=mvz_'),'function ultra:dir',calc('t=(dh-s.nh+18000)%36000-18000;s.nh+=t*40//100'),'function ultra:npc/put')
    fn('npc/back',calc('ex=s.tx-s.nx;ez=s.tz-s.nz;l=max(abs(ex),abs(ez))+min(abs(ex),abs(ez))*4//10'),when('l<9000',calc('s.ns=0')),when('l>300000 and d>300000','return run function ultra:npc/gone'),calc('l=max(l,1);mvx_=ex//10*1000//(l//10+1)*10;mvz_=ez//10*1000//(l//10+1)*10;stp=1250'),mo('walk'),'function ultra:npc/step')
    fn('npc/flee',calc('l=max(d,1);mvx_=-(ax//100*1000//(l//100+1))*10;mvz_=-(az//100*1000//(l//100+1))*10;stp=4100;s.nt-=2'),mo('run'),when('d>520000','return run function ultra:npc/gone'),'function ultra:npc/step',calc('t=(now//2+s.nk)%46'),when('t==0 and d<200000',near('entity.villager.hurt',.7,1.25)),when('s.nt<=0 and d>260000','function ultra:npc/home'),when('s.nt<=0',calc('s.nt=60')))
    fn('npc/chase',when('s.oc>0 and st!=0 and st!=2',calc('s.ns=17;s.nt=0;s.nf=0'),'return 0'),when('dead==1',calc('s.nt=0;s.ns=3;s.ni=0'),'return 0'),calc('s.nt-=2;t=s.nt%32'),when('s.oc>0 and t==0','function ultra:npc/see',when('s.n4==0',calc('s.ns=17;s.nt=0;s.nf=16'),'return 0')),when('d>420000','return run function ultra:npc/home'),when('s.nt<=0',calc('s.ns=3;s.ni=0;s.nt=52')),
       when('s.nf==16 and s.nm==%d'%ID['punch'],when('d<17500 and st<2',calc('hurt=3+s.nk%4;pvx=ax*1200//max(d,1);pvz=az*1200//max(d,1)'),when('st==0',calc('vx+=pvx;vz+=pvz')),near('entity.player.attack.strong',.8,1.),'function ultra:game/hurt')),
       when('d<13500','function ultra:npc/face','function ultra:npc/put',when('s.nf<=0',calc('s.nf=24;s.nm=-1'),mo('punch')),when('s.nf<8',mo('idle')),'return 0'),
       calc('mvx_=ax//100*1000//(d//100+1)*10;mvz_=az//100*1000//(d//100+1)*10;stp=4700'),mo('run'),'function ultra:npc/step')
    fn('npc/shoot',when('dead==1',calc('s.ng=0;s.ns=3;s.nt=10;s.ni=0'),when('s.nj==3 or s.nj==5',calc('s.ng=1;s.ns=6')),'return 0'),when('s.nj!=3 and s.nj!=5',calc('s.nt-=2'),when('s.nt<-400','function ultra:npc/home')),when('s.nj==3 and heat<=0',calc('s.ns=4;s.nt=200;s.ng=0'),'return 0'),when('s.nj==5 and heat<=0','return run function ultra:npc/home'),when('d>600000 and s.nj!=3','return run function ultra:npc/home'),
       when('s.nf<=0','function ultra:npc/see',when('s.nj==3',calc('s.nt+=1'),when('s.n4==1',calc('s.nt=0')),when('s.nt>9 and d>180000','return run function ultra:npc/gone'))),when('s.bl<=0 and s.n4==1 and d<220000','function ultra:npc/face','function ultra:npc/put',mo('aim'),when('s.nf==0','function ultra:npc/fire'),'return 0'),
       calc('mvx_=ax//100*1000//(d//100+1)*10;mvz_=az//100*1000//(d//100+1)*10;stp=3900'),mo('run'),when('s.nf<=0',calc('s.nf=16')),'function ultra:npc/step')
    # is there a free line to the player?
    fn('npc/see',calc('rx=s.nx;ry=s.ny+15000;rz=s.nz;l=max(d,1);dx_=ax//100*1000//(l//100+1)*10;dz_=az//100*1000//(l//100+1)*10;dy_=(y-s.ny-2000)//10*1000//(l//10+1);rmax=min(d*90//100,400000)'),'function ultra:ray',calc('s.n4=0'),when('rt>=rmax',calc('s.n4=1')))
    fn('npc/fire','execute store result score #q v run random value 0..99',calc('t=88-d//6000-speed//400-crouch//900'),when('st==1',calc('t-=av//500')),when('roll>0',calc('t=0')),when('d<95000 and st==0',when('s.nj==3 or s.nj==5',when('tzc==0','return run function ultra:npc/taser'))),when('s.nj==3 and heat<91',calc('s.nf=20'),'return 0'),
       'execute store result score #p v run random value 22..38',calc('s.nf=p;fxk=1;sx=s.nx+dx_*7//10;sz=s.nz+dz_*7//10;sy=s.ny+14000'),near('entity.generic.explode',.35,1.8),near('entity.firework_rocket.blast',.9,.65),'function ultra:spark',when('q<t',calc('hurt=5'),'function ultra:game/hurt'))
    fn('npc/taser','execute store result score #p v run random value 44..64',calc('s.nf=p;fxk=5;sx=s.nx+dx_*7//10;sz=s.nz+dz_*7//10;sy=s.ny+14000'),near('entity.firework_rocket.launch',.8,1.9),near('entity.bee.hurt',.6,2.),when('q<t',calc('hurt=2;tzc=300;sx=x;sz=z;sy=y+11000'),'function ultra:game/hurt','execute if score #st v matches 0 run function ultra:fall/taser'),'function ultra:spark')
    # a gun is pointed at them: along = how far on the line of sight, off = how far beside it
    fn('npc/aimed',calc('t=-(ax//10*(fx//10)+az//10*(fz//10))//100000*1;l=abs((ax//10*(fz//10)-az//10*(fx//10))//100000-5)'),'execute if score #t v matches ..3 run return 0',calc('l-=t//14'),'execute if score #l v matches 4.. run return 0','function ultra:npc/see',when('s.n4==1','function ultra:npc/afraid'))
    # ------- close to the player
    fn('npc/near',calc('dy=abs(y-s.ny)'),'execute if score #dy v matches 16000.. run return 0',when('st==1','return run function ultra:npc/run_over'),when('s.ns>=8 and s.ns<=10','return 0'),when('st!=0','return 0'),
       'execute if score #d v matches 5400.. run return 0',calc('t=(5400-d)*7//10;x+=ax*t//max(d,1);z+=az*t//max(d,1)'),when('speed>2300 and s.nf<=0 and s.ns<4','function ultra:npc/bumped'))
    fn('npc/afraid',when('s.nj==3 or s.nj==5',calc('s.ns=6;s.ng=1;s.nt=0;s.nf=10;heat=max(heat,60)'),'return run function ultra:npc/tint'),when('s.ns==11',calc('s.nt=max(s.nt,110)'),'return 0'),'execute store result score #q v run random value 0..99',
       calc('s.ns=11;s.nt=170'),when('s.nr==1 and q<65',calc('s.ns=4;s.nt=260')),when('s.nr==2 and q<50',calc('s.ns=4;s.nt=260')),when('s.nr==3 and q<45',calc('s.ns=14;s.n4=6;s.nt=12')),when('s.nj==1 or s.nj==2',calc('s.ns=11;s.nt=200')),near('entity.villager.hurt',.9,1.3))
    fn('npc/bumped',calc('s.nf=40;s.ni+=1;s.nx-=ax*2200//max(d,1);s.nz-=az*2200//max(d,1);s.ns=14;s.n4=3;s.nt=10'),mo('hurt'),near('entity.villager.no',.9,.95),when('s.nr==0 and s.ni<2',calc('s.n4=2'),when('s.nj>0',calc('s.n4=3'))))
    fn('npc/run_over',calc('av=abs(vv)'),when('s.ns==10','return 0'),calc('px=s.nx-mx;pz=s.nz-mz;f=abs(px*hx+pz*hz)//10000-hl-2000;t=abs(px*hz-pz*hx)//10000-hw-2000'),'execute if score #f v matches 0.. run return 0','execute if score #t v matches 0.. run return 0',
       when('av<900',calc('s.nx+=hz*600//10000;s.nz-=hx*600//10000'),'return 0'),calc('dmg=10+av//110;pfx=mvx*10000//av;pfz=mvz*10000//av;pow=av*105//100;lift=1400+av//6;vv=vv*90//100;fxk=3;sx=s.nx;sy=s.ny+8000;sz=s.nz'),'function ultra:spark',S('entity.iron_golem.damage',.9,.6),'function ultra:npc/struck')
    # ------- struck: dmg, push pfx pfz (10000), pow, lift
    fn('npc/struck',calc('s.ne-=dmg;s.ni+=2;heat=min(heat+9,220);alarm=max(alarm,16)'),'function ultra:npc/react',near('entity.player.hurt',.9,1.),when('s.ne<=0',calc('pow=max(pow,1500);lift=max(lift,900);heat=min(heat+35,220)')),when('pow>=1500','return run function ultra:npc/throw'),
       calc('s.nx+=pfx*900//10000;s.nz+=pfz*900//10000;s.ns=14;s.nt=10;s.nm=-1'),mo('hurt'),'function ultra:npc/put')
    fn('npc/react','execute store result score #q v run random value 0..99',calc('s.n4=4'),when('s.nr==1 and q<55',calc('s.n4=5')),when('s.nr==2',calc('s.n4=5')),when('s.nr==3',calc('s.n4=6')),when('s.nj==1',calc('s.n4=11')),when('s.nj==5 or s.nj==3',calc('s.n4=6;heat=max(heat,60)')),when('s.oc>0 and q>25',calc('s.n4=17')))
    fn('npc/throw',calc('s.nu=pfx*pow//10000;s.nb=pfz*pow//10000;s.na=lift;s.ns=7;s.nt=0;s.ny+=300;dx=pfx;dz=pfz'),'function ultra:dir','execute store result score #q v run random value -2600..2600',calc('t=(dh-s.nh+18000)%36000-18000;t=abs(t);s.nh=dh+q;s.nm=-1'),when('t<9000',mo('fallf')),when('t>=9000',calc('s.nh+=18000'),mo('fly')),'data modify entity @s teleport_duration set value 1')
    fn('npc/fly',calc('s.nt+=1;s.na-=500;gx=s.nx+s.nu;gz=s.nz+s.nb;px=gx;pz=gz;gy=s.ny;rr=3000'),'function ultra:walls',when('hits>0',calc('s.nu=s.nu*-25//100;s.nb=s.nb*-25//100')),calc('s.nx=gx;s.nz=gz;s.ny+=s.na;gl=max(gl,-101000)'),
       when('s.ny<=gl',calc('s.ny=gl;s.nu=s.nu*68//100;s.nb=s.nb*68//100'),when('s.na<-1200',near('entity.player.big_fall',.7,.8)),calc('s.na=-s.na*20//100;t=abs(s.nu)+abs(s.nb)'),when('t<350 and s.na<300','function ultra:npc/down')),when('s.nt>120','function ultra:npc/down'),'function ultra:npc/put')
    fn('npc/down',calc('s.ns=8;s.nt=44;s.ny=gl'),when('s.ne<=0',calc('s.ns=10;s.nt=500')),'data modify entity @s teleport_duration set value 2')
    fn('npc/lie',calc('s.nt-=2'),when('s.nt<=0',calc('s.ns=9;s.nt=30'),mo('getup')))
    fn('npc/rise',calc('s.nt-=2'),when('s.nt<=0',calc('s.ns=14;s.nt=2'),mo('idle')))
    fn('npc/dead',calc('s.nt-=2'),when('s.nt<=0 and d>240000','return run function ultra:npc/gone'),when('s.nt<-900','function ultra:npc/gone'))
    # ------- shots and screams make the others run
    fn('npc/hear',when('s.ns!=0 and s.ns!=1 and s.ns!=12 and s.ns!=13 and s.ns!=15 and s.ns!=2','return 0'),'execute store result score #q v run random value 0..9',when('q>3','return 0'),when('s.nj==5',calc('s.ns=14;s.n4=6;s.nt=14;heat=max(heat,60)'),'return 0'),when('s.nj==1',calc('s.ns=11;s.nt=220'),'return 0'),when('s.nr<2',calc('s.ns=4;s.nt=240')),when('s.nr>=2',calc('s.ns=3;s.nt=52;s.ni=0')))
    # ------- the police come when it gets bad
    # one star: two on foot; from two stars on cars with sirens, one more for every star; from four a helicopter. They calm down while nobody of them sees the player
    fn('npc/police',calc('stars=min((heat+44)//45,5);want=min(stars+1,3);wcar=max(stars-1,0);t=now%20'),
       when('t==0 and heat>0',calc('sees=0'),'execute if entity @e[type=item_display,tag=u.npc,scores={u.nj=3,u.ns=6,u.n4=1}] run scoreboard players set #sees v 1','execute if entity @e[type=item_display,tag=u.pol,scores={u.n4=1}] run scoreboard players set #sees v 1',calc('heat-=1'),when('sees==0',calc('heat-=1')),calc('heat=max(heat,0)')),
       when('t==0 and heat>0 and dead==0','execute as @e[type=item_display,tag=u.npc,scores={u.nj=3,u.ns=0..5}] run scoreboard players set @s u.ns 6'),when('t==0 and heat>44 and dead==0','execute as @e[type=item_display,tag=u.npc,scores={u.nj=5,u.ns=12..15}] at @s if entity @p[tag=u.play,distance=..260] run function ultra:npc/alert'),
       calc('t=now%10'),when('t==1',calc(f'c_=(x-({town.T.X0*10000}))//320000*60+(z-({town.T.Z0*10000}))//320000'),g('c','#c_ v'),'function ultra:pol/here with storage ultra:g'),when('t==3',f'execute store result score #n_ v if entity {POL}',when('n_<wcar',*['function ultra:pol/more']*4)),
       when('t==5 and stars>3','execute unless entity @e[type=item_display,tag=u.heli] run function ultra:heli/new'),
       f'execute store result score #cops v if entity @e[type=item_display,tag=u.npc,scores={{u.nj=3}}]','execute if score #cops v >= #want v run return 0',calc('t=now%8'),when('t!=0','return 0'),'function ultra:pol/face',calc('job=3'),'function ultra:npc/spot',calc('kk_=-1'))
    fn('pol/face',calc('cop=1-cop;kk_=%d+cop*%d'%(skins.POLICE[0],skins.POLICE[1]-skins.POLICE[0])))
    fn('pol/here','$execute store result score #pn_ v run data get storage ultra:way rc[$(c)]')
    # ------- police cars: along the net of roads to the point nearest to the player, then straight at them. s.ci = the point they drive to, s.n4 = sees the player, s.nj = the partner has got out
    fn('pol/more',f'execute if score #n_ v >= #wcar v run return 0','execute unless data storage ultra:s vehs[0] run return 0',f'execute store result score #i_ v run random value 0..{len(net[0])-1}',g('i','#i_ v'),'function ultra:pol/point with storage ultra:g',calc('sx=nx_;sz=nz_;ax=abs(sx-x);az=abs(sz-z);d=max(ax,az);f=(sx-x)//100*(fx//100)+(sz-z)//100*(fz//100)'),
       'execute unless score #d v matches 650000..1900000 run return 0',when('f>0 and d<1000000','return 0'),calc('free_=1'),f'execute as {CAR} run function ultra:car/clear',when('free_==0','return 0'),calc('n_+=1'),g('j','#pn_ v'),'function ultra:pol/step with storage ultra:g',g('i','#i_ v'),'function ultra:pol/point with storage ultra:g',
       calc('dx=nx_-sx;dz=nz_-sz'),when('dx==0 and dz==0',calc('dx=1')),'function ultra:dir',g('x','#sx v',XZ,'double'),g('z','#sz v',XZ,'double'),'function ultra:pol/new_ with storage ultra:g')
    fn('pol/point','$execute store result score #nx_ v run data get storage ultra:way rx[$(i)]','$execute store result score #nz_ v run data get storage ultra:way rz[$(i)]')
    fn('pol/step','$execute store result score #i_ v run data get storage ultra:way rs.r$(i)[$(j)]')
    fn('pol/new_',f'$execute positioned $(x) -{DEEP} $(z) summon item_display run function ultra:pol/init')
    fn('pol/init',calc(f'ck_={VN.index("police")};gx=sx;gz=sz;gy=2000000'),f'function ultra:car/k{VN.index("police")}','tag @s add u.pol',calc('s.ci=i_'),'function ultra:ground',calc('s.cl=-1;s.cf=0;s.cv=4000;s.nx=sx;s.nz=sz;s.ny=gl;s.nh=dh;s.tx=nx_;s.tz=nz_;s.cs=0;s.ct=0;s.ck=ck_;s.cp=11;s.ns=20;s.wa=0;s.slot=0;s.bl=0;s.nj=0;s.n4=0;s.nt=0;s.nk=now%256;s.ax=0;s.az=0;s.ay=0;s.by=0;s.ah=0;s.bh=0;s.do=0'),
       'execute store result score @s u.slot run data get storage ultra:s vehs[-1]','data remove storage ultra:s vehs[-1]','function ultra:car/word','function ultra:pol/face',calc('k=kk_;kk_=-1'),'tag @s add u.me','function ultra:car/seat','tag @s remove u.me',calc('t=0'),'function ultra:car/put')
    fn('pol/tick',calc('ax=x-s.nx;az=z-s.nz;d=max(abs(ax),abs(az))+min(abs(ax),abs(az))*4//10;dy=abs(y-s.ny)'),when('d>2600000','return run function ultra:car/gone'),when('heat<=0 and d>600000','return run function ultra:car/gone'),when('heat<=0 and s.cp==11',calc(f's.cp={town_paint("police")}'),'function ultra:car/word'),when('heat>0 and s.cp!=11',calc('s.cp=11'),'function ultra:car/word'),
       calc('hq=head;head=s.nh'),'execute as 0-0-0-0-2 run function ultra:facing',calc('ux_=hx;uz_=hz;head=hq'),'execute as 0-0-0-0-2 run function ultra:facing',calc('s.bx=ux_*4;s.bz=uz_*4;t=(now+s.slot)%10'),when('t==0','function ultra:npc/see'),when('d>430000 or heat<=0',calc('s.n4=0')),calc('t=(now+s.slot)%10'),when('t==0 and s.n4==1','function ultra:pol/back'),
       calc('t=(now+s.slot)%3;wall_=0'),when('t==0','function ultra:car/ahead'),'function ultra:car/men',
       # where to, how fast
       calc('ex=s.tx-s.nx;ez=s.tz-s.nz;l=max(abs(ex),abs(ez))+min(abs(ex),abs(ez))*4//10'),when('l<100000','function ultra:pol/next',calc('ex=s.tx-s.nx;ez=s.tz-s.nz;l=max(abs(ex),abs(ez))+min(abs(ex),abs(ez))*4//10')),calc('goal=min(5600+l//20,15500);jn_=17000'),when('s.wa>0',calc('jn_=-19000')),
       calc('q=max(l,1);t=ex*jn_//q;ex-=ez*jn_//q;ez+=t'),
       when('s.n4==1',calc('ex=ax+vx*8;ez=az+vz*8;goal=15500'),when('st!=1',calc('ex=ax;ez=az;goal=clamp((d-120000)//18,0,15500)'))),when('dead==1',calc('goal=0')),calc('dx=ex;dz=ez'),'function ultra:dir',calc('ang_=(dh-s.nh+18000)%36000-18000;t=abs(ang_)'),when('t>2600',calc('goal=min(goal,5200)')),when('t>6000',calc('goal=min(goal,2800)')),when('wall_==1 and s.nt<=0',calc('goal=min(goal,1200)')),'function ultra:pol/apart',
       when('s.cs>0',calc('goal=0;s.cs-=1')),when('s.nt>0',calc('s.nt-=1;goal=-3000')),calc('t=max(abs(s.cv),1);q=min(t*11//100,1700000//t);s.nh+=clamp(ang_*25//100,-q,q);s.cv+=clamp(goal-s.cv,-330,140)'),
       # the way, the walls (one circle under the bonnet), the ground
       calc('px=s.nx+ux_*13//10;pz=s.nz+uz_*13//10;gx=px+ux_*s.cv//10000+apx;gz=pz+uz_*s.cv//10000+apz;gy=s.ny+2500;rr=s.hw+300'),'function ultra:walls',calc('gx-=px;gz-=pz;s.nx+=gx;s.nz+=gz;q=(max(gl,-101000)-s.ny)*40//100;s.ny+=q;t=clamp(-q*5730//max(abs(s.cv),900),-2200,2200);bl_=(s.bl*7+t)//8;t=abs(gx)+abs(gz)'),when('hits>0 and s.cv>2600',calc('s.cv=s.cv*93//100')),
       when('goal>1500 and t<500',calc('s.ct+=1')),when('t>=500',calc('s.ct=max(s.ct-2,0)')),when('s.ct>24',calc('s.ct=0;s.nt=26;s.ah+=1'),'function ultra:pol/back',when('s.ah>3 and d>300000','return run function ultra:car/gone')),calc('t=(now+s.slot)%4;s.bh=ang_'),when('t==0','function ultra:car/word'),calc('t=bl_'),'function ultra:car/put',
       'function ultra:car/lod',when('d<240000 and st!=1 and s.nj==0 and s.cv<1800 and s.n4==1 and heat>0 and dead==0','function ultra:pol/out'),when('st==1 and d>300000',calc('s.nj=0')),calc('t=(now+s.slot)%2'),when('t==0 and heat>0 and d<900000 and srn<2','function ultra:pol/siren'),when('d<130000 and dy<25000','function ultra:car/near'))
    fn('pol/next',calc('i_=s.ci;t=pn_'),when('heat<=0',calc(f't=(s.slot*37)%{len(net[0])}')),when('i_==t','return 0'),g('i','#i_ v'),g('j','#t v'),'function ultra:pol/step with storage ultra:g',g('i','#i_ v'),'function ultra:pol/point with storage ultra:g',calc('s.ci=i_;s.tx=nx_;s.tz=nz_;s.ah=0'))
    # after a straight chase or a bump: on from the point of the net that is nearest
    fn('pol/back',calc(f'c_=(s.nx-({town.T.X0*10000}))//320000*60+(s.nz-({town.T.Z0*10000}))//320000'),g('c','#c_ v'),'function ultra:pol/back_ with storage ultra:g',g('i','#i_ v'),'function ultra:pol/point with storage ultra:g',calc('s.ci=i_;s.tx=nx_;s.tz=nz_'))
    # not into the other cars: pushed out of them, and no faster than whoever is in front
    fn('pol/apart',calc('apx=0;apz=0;mex=s.nx;mez=s.nz;mel=s.hl;mew=s.hw'),'tag @s add u.me','execute at @s as @e[type=item_display,tag=u.car,tag=!u.me,distance=..11] run function ultra:pol/apart_','tag @s remove u.me',calc('apx=clamp(apx,-1200,1200);apz=clamp(apz,-1200,1200)'))
    fn('pol/apart_',calc('px=mex-s.nx;pz=mez-s.nz;dx=(s.bx-s.ax)//400;dz=(s.bz-s.az)//400;c_=abs(dx*(ux_//100)+dz*(uz_//100));q=abs(dx*(uz_//100)-dz*(ux_//100));f_=(px*(ux_//10)+pz*(uz_//10))//1000;sd_=(px*(uz_//10)-pz*(ux_//10))//1000;pf=mel+(s.hl*c_+s.hw*q)//10000+2000-abs(f_);ps=mew+(s.hl*q+s.hw*c_)//10000+1500-abs(sd_)'),
       when('ps>0 and f_<0 and pf<=0',calc('goal=min(goal,max(s.cv-pf//5,1600))')),when('ps<=0 or pf<=0','return 0'),when('f_<0',calc('goal=min(goal,1600)')),
       when('ps<pf',calc('t=ps//4'),when('sd_<0',calc('t=-t')),calc('apx+=uz_*t//10000;apz-=ux_*t//10000')),when('ps>=pf',calc('t=pf//4'),when('f_<0',calc('t=-t')),calc('apx+=ux_*t//10000;apz+=uz_*t//10000')))
    fn('pol/back_','$execute store result score #i_ v run data get storage ultra:way rc[$(c)]')
    # the one beside the driver gets out on the right
    fn('pol/out',calc('s.nj=1'),'execute if score #cops v matches 5.. run return 0',calc('sx=s.nx-uz_*17//10;sz=s.nz+ux_*17//10;sy=s.ny;sh=s.nh-9000;job=3;t=d'),'function ultra:pol/face','function ultra:npc/new','execute as @e[type=item_display,tag=u.npc,tag=!u.set] run function ultra:pol/set',calc('d=t;cops+=1'),near('block.iron_door.close',.6,1.2))
    fn('pol/set','tag @s add u.set',calc('s.ns=6;s.nt=0;s.nf=12;s.nc=0;s.nw=0;s.tx=s.nx;s.tz=s.nz'))
    # up and down again within two seconds
    fn('pol/siren',calc('srn+=1;t=(now+s.slot*7)%40;t=abs(t-20);t=700+(20-t)*42;ex=s.nx;ey=s.ny+16000;ez=s.nz'),g('p','#t v',.001,'double'),'function ultra:ear','function ultra:pol/siren_ with storage ultra:g')
    fn('pol/siren_',f'$execute at {props.EAR} run playsound minecraft:block.note_block.bit neutral @a ~ ~ ~ 4 $(p)')
    # ------- the helicopter: round and round above the player, nose towards them; it shoots when it is very bad
    fn('heli/new','execute store result score #q v run random value 0..35999',calc('hq=head;head=q'),'execute as 0-0-0-0-2 run function ultra:facing',calc('sx=x+hx*130;sz=z+hz*130;sy=y+450000;head=hq'),'execute as 0-0-0-0-2 run function ultra:facing',g('x','#sx v',XZ,'double'),*low('sy'),g('z','#sz v',XZ,'double'),'function ultra:heli/new_ with storage ultra:g')
    fn('heli/new_','$execute positioned $(x) $(y) $(z) summon item_display run function ultra:heli/init')
    fn('heli/init',disp('"u.heli"','p_heli',11<<8,0).replace('scale:[2f,2f,2f]','scale:[3.6f,3.6f,3.6f]'),calc('s.nx=sx;s.ny=sy;s.nz=sz;s.nh=0;s.nu=0;s.na=0;s.nb=0;s.nt=0;s.nf=60;s.nj=9;s.n4=0;s.bl=0;s.ns=6'),'execute at @s summon item_display run function ultra:heli/rotor','ride @e[type=item_display,tag=u.fresh,limit=1] mount @s','tag @e[type=item_display,tag=u.fresh] remove u.fresh')
    fn('heli/rotor',disp('"u.rotor","u.fresh"','p_rotor',0,1.62).replace('scale:[2f,2f,2f]','scale:[3.6f,3.6f,3.6f]'))
    fn('heli/tick',calc('ax=x-s.nx;az=z-s.nz;d=max(abs(ax),abs(az))+min(abs(ax),abs(az))*4//10;s.nt=(s.nt+85)%36000'),when('heat<120 and d>1600000','return run function ultra:heli/gone'),calc('hq=head;head=s.nt'),'execute as 0-0-0-0-2 run function ultra:facing',calc('ex=x+hx*21-s.nx;ez=z+hz*21-s.nz;ey=y+250000-s.ny;head=s.nh'),'execute as 0-0-0-0-2 run function ultra:facing',calc('ux_=hx;uz_=hz;head=hq'),'execute as 0-0-0-0-2 run function ultra:facing',
       when('heat<120',calc('ex=-ax*4;ez=-az*4;ey=600000')),calc('s.nu+=clamp(clamp(ex//28,-9500,9500)-s.nu,-95,95);s.nb+=clamp(clamp(ez//28,-9500,9500)-s.nb,-95,95);s.na+=clamp(clamp(ey//30,-2600,2600)-s.na,-70,70);s.nx+=s.nu;s.ny+=s.na;s.nz+=s.nb;dx=ax;dz=az'),when('heat<120',calc('dx=-ax;dz=-az')),'function ultra:dir',
       calc('t=(dh-s.nh+18000)%36000-18000;s.nh+=clamp(t*5//100,-160,160);t=clamp((s.nu*ux_+s.nb*uz_)//10000//4,-1500,1900);t=(s.bl*11+t)//12;s.nw=(s.nw+7300)%36000'),'function ultra:car/put',g('r','@s u.nw',.01,'double'),'function ultra:heli/spin with storage ultra:g',calc('t=now%3'),when('t==0 and d<1100000',near('entity.ender_dragon.flap',3.2,1.75)),
       calc('s.nf-=1'),when('s.nf<=0',calc('s.nf=20'),when('heat>180 and d<520000 and dead==0','function ultra:npc/see',when('s.n4==1','function ultra:npc/fire'))))
    fn('heli/spin','$execute on passengers run rotate @s $(r) 0')
    fn('heli/gone','execute on passengers run kill @s','kill @s')
    fn('npc/alert',calc('d=max(abs(x-s.nx),abs(z-s.nz))'),when('d<280000',calc('s.ns=6;s.ng=1;s.nt=0'),'function ultra:npc/tint'))
    # staff and guests come and go with the rooms
    fn('npc/at',*[f'$scoreboard players set #{k} v $({k})' for k in('sx','sy','sz','sh','job','kk_')],'function ultra:npc/new','execute as @e[type=item_display,tag=u.npc,tag=!u.set] run function ultra:npc/room','$tag @e[type=item_display,tag=u.fresh2] add $(t)','tag @e[type=item_display,tag=u.fresh2] remove u.fresh2')
    fn('npc/room','tag @s add u.set','tag @s add u.fresh2',when('job==4',calc('s.ns=13;s.nj=2')))
    # ======================================================= at the end of the tick: everybody, then the display words
    fn('game/after',when('mute>0',calc('mute=mute')),calc('alarm=max(alarm-1,0);srn=0'),f'execute as {CAR} run function ultra:car/tick',f'execute as {NPC} run function ultra:npc/tick','execute as @e[type=item_display,tag=u.heli] run function ultra:heli/tick',calc('t=now%5'),when('t==2','function ultra:npc/more'),when('t==4','function ultra:car/more'),when('heat>0','function ultra:npc/police'),
       when('regen>0',calc('regen-=1')),calc('t=now%4'),when('regen==0 and t==0 and hp<100 and hp>0',calc('hp+=1')),
       # line of text
       calc('line_=0'),when('st==0 and pr>0',calc('line_=pr')),when('show>0',calc('show-=1'),when('st==1',calc('line_=6')),when('st==3 and how==1',calc('line_=7'))),when('msgt>0',calc('msgt-=1;line_=msg')),when('st==0 and wpn<2 and mag==0 and pr==0',calc('line_=8')),
       when('fxt>0',calc('fxt-=1'),when('fxt==0',calc('w4=0'),word(4))),
       when('hst>0',calc('hst-=1'),when('hst==0',calc('hs=0'))),when('swv>0',calc('swv-=1'),when('swv==0',calc('sw=0'))),calc('t=(now-scs)%256'),when('t>9 and t<200 and sc!=11',calc('scb=0')),when('t>150 and t<200 and sc>0',calc('q=60'),when('sc==1',calc('q=90')),calc('scs=max((scs+q)%256,1)')),
       calc('w2=sc*65536+scs*256+scb;w3=(wpn+last*4)*65536+sw*256+rls;t=dead+arm_*8'),when('st==1',calc('t+=4')),calc('w5=hs*65536+t*256+ds;w6=line_'),when('wpn<2',calc('w6+=mag*65536+res*256')),when('fire==0',calc('w7=0')),when('hmt>0',calc('hmt-=1'),when('hmt==0',calc('hitm=0'))),calc('w8=hitm*256+min((heat+44)//45,5)'),
       calc('t=now%24'),*[l for i in(2,3,5,6,7,8) for l in when(f't=={i*3-5}',calc(f'q{i}=-1'))],       # once in a while anyway: a carrier in a square that is not loaded yet hears nothing
       *[l for i in(2,3,5,6,7,8) for l in when(f'w{i}!=q{i}',word(i),calc(f'q{i}=w{i}'))])
def PAINTS(n):return [town_paint(n)] if n in('taxi','police') else range(12) if n not in BIKE else range(12)
def town_paint(n):return next((int(p) for m,p in zip(town.C['place_name'].tolist(),town.C['place_paint'].tolist()) if m==n),0)
def DATA(w,d,net):
    o=['data modify storage ultra:way w set value {}','data modify storage ultra:way d set value {}','data modify storage ultra:way c set value {}'];near={}
    for i,a in enumerate(w):o.append(f'data modify storage ultra:way w.w{i} set value ['+','.join(ints((x*1e4,z*1e4,y*1e4,h*100)) for x,z,y,h in a)+']')
    for i,a in enumerate(d):
        o.append(f'data modify storage ultra:way d.d{i} set value ['+','.join(ints((x*1e4,z*1e4,y*1e4,h*100,v*500)) for x,z,y,h,v in a)+']')
        for k,(x,z) in enumerate(a[:,:2]):near.setdefault(int((x-town.T.X0)//64)*30+int((z-town.T.Z0)//64),[]).append(i*4096+k)
    for t,l in near.items():o.append(f'data modify storage ultra:way c.c{t} set value {ints(l)}')
    x,step,cell=net;o+=[f'data modify storage ultra:way rx set value {ints(x[:,0]*1e4)}',f'data modify storage ultra:way rz set value {ints(x[:,1]*1e4)}',f'data modify storage ultra:way rc set value {ints(cell.ravel())}','data modify storage ultra:way rs set value {}']+[f'data modify storage ultra:way rs.r{i} set value {ints(a)}' for i,a in enumerate(step)]
    order=list(skins.STREET);r.shuffle(order)
    return o+['data modify storage ultra:s skin set value ['+','.join(map(str,order))+']','data modify storage ultra:s mans set value ['+','.join(map(str,range(151,183)))+']','data modify storage ultra:s vehs set value ['+','.join(map(str,range(183,200)))+']']
def begin():return ['function ultra:game/data',calc('kk_=-1;ama=0;aimc=0;swm=0;pn_=0;fxx=0;fxy=0;fxz=0;fxt=0;omy=0;msgt=0;cop=0')]
def crowd():
    """Staff behind the counters and guests: (place x y z, heading, job, skin or -1) in the world."""
    C=town.C;role=dict(mart='shop',mart2='shop',mart3='shop',cafe='cafe',cafe2='cafe',cafe3='cafe',bakery='cafe',chicken='cook',chicken2='cook',bbq='cook',bunsik='cook',bunsik2='cook',noodle='cook',bar='cafe',clinic='doctor',dental='doctor',vet='doctor',phar='doctor',phar2='doctor',garage='repair',hard='repair',gym='coach',hair='hair',bank='office',estate='office',hotel='office',phone='office',study='office',photo='office',police='police',fish='market',flower='market')
    o=[];n={};rooms=C['rooms'];q=np.random.default_rng(4);eat=('cafe','cafe2','cafe3','chicken','chicken2','bbq','bunsik','bunsik2','noodle','bar','pc','pc2','study','hair')
    kind=lambda x,z:town.ROOMK[int(np.argmin(np.hypot(rooms[:,0]-x,rooms[:,2]-z)+9*(rooms[:,1]>3)))]
    chairs=[(p,m) for m,p in zip(C['place_name'].tolist(),C['place'].tolist()) if m in('chair_wood','chair_steel','stool','chair_game','chair_office') and p[1]<1]
    for t,(k,s,lv,_) in town.T.TILES.items():
        d=town.shift(t)
        for x,y,z,h,_r in C['clerk'].tolist():
            if town.intile(x,z)!=(k,s):continue
            rk=kind(x,z);law=role.get(rk)=='police';L=skins.POLICE if law else skins.ROLE[role.get(rk,'shop')];i=n.get(rk,0);n[rk]=i+1;at=(x,y,z);job=5 if law else 1
            if rk=='bank':                                                      # they sit at the counter
                c=min((p for p,m in chairs if m=='chair_office'),key=lambda p:np.hypot(p[0]-x,p[2]-z));assert np.hypot(c[0]-x,c[2]-z)<1.6;at=(c[0],c[1]+USE['chair_office'][1]-.41,c[2]);job=6
            o.append((at[0]+d[0],at[1]+d[1],at[2]+d[2],-h,job,L[i%len(L)]))
            if law:                                                             # and colleagues at the desks behind
                for k,(p,m) in enumerate((p,m) for p,m in chairs if m=='chair_office' and np.hypot(p[0]-x,p[2]-z)<5):o.append((p[0]+d[0]+.75,y+d[1],p[2]+d[2],-h,5,L[(i+k+1)%len(L)]))
        for x,y,z,h,_r in C['guest'].tolist():
            if town.intile(x,z)==(k,s) and q.random()<.6:o.append((x+d[0],y+d[1],z+d[2],-h,2,-1))
        done={}
        for (x,y,z,h),m in chairs:
            if town.intile(x,z)!=(k,s) or kind(x,z) not in eat or np.min(np.hypot(rooms[:,0]-x,rooms[:,2]-z))>9:continue
            rk=kind(x,z)
            if done.get(rk,0)<2 and q.random()<.16:done[rk]=done.get(rk,0)+1;o.append((x+d[0],y+d[1]+USE[m][1]-.41,z+d[2],-h,4,-1))
    return o
