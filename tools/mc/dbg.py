import pathlib,sys
d=pathlib.Path('saves/U/datapacks/ultra/data/minecraft/function');d.mkdir(parents=True,exist_ok=True)
S='scoreboard players set '
(d/'at.mcfunction').write_text('\n'.join('$'+S+l for l in('#x v $(x)','#z v $(z)','#y v $(y)'))+'\n'+'\n'.join('scoreboard players operation '+l for l in('#cx v = #x v','#cz v = #z v','#cy v = #y v','#ax1 v = #x v','#az1 v = #z v','#ay1 v = #y v'))+'\n'+'\n'.join(S+l for l in('#vx v 0','#vz v 0','#vy v 0','#ground v 0','#mode v 9'))+'\n$rotate @s $(w) $(p)\n')
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[2]))
from mc import calc,flat,when
import mc
w=lambda n,*l:(d/(n+'.mcfunction')).write_text('\n'.join(flat(*l))+'\n')
CAR='@e[type=item_display,tag=u.car,limit=1,sort=nearest,scores={u.ck=%s}]'
# beside the nearest car that drives (left, behind); looks at it
for n,k in(('tocar','0..3'),('tobike','7..8'),('tovan','3..6')):w(n,when('st==1','function ultra:veh/out'),'execute as '+CAR%k+' run function minecraft:tocar1','function minecraft:tocar2 with storage ultra:g')
w('tocar1',calc('s.cs=900;s.cv=0;ux=(s.bx-s.ax)//4;uz=(s.bz-s.az)//4;x=s.nx+uz*30//10-ux*12//10;z=s.nz-ux*30//10-uz*12//10;y=s.ny;cx=x;cz=z;cy=y;ax1=x;az1=z;ay1=y;vx=0;vz=0;vy=0;ground=0;mode=9;t=s.nh+7500'),'execute store result storage ultra:g w double 0.01 run scoreboard players get #t v')
w('tocar2','$rotate @s $(w) 8')
for k in mc.CONST:pass
(d/'consts.mcfunction').write_text('\n'.join(f'scoreboard players set #c{k} v {k}' for k in sorted(mc.CONST))+'\n')
w('ram','$scoreboard players set #mx v $(x)','$scoreboard players set #mz v $(z)','$scoreboard players set #head v $(h)','$scoreboard players set #vv v $(v)',calc('mvx=0;mvz=0;x=mx;z=mz;cx=x;cz=z'),'$rotate @s $(r) 12')
w('ov',calc('ovn+=1'),'execute as @e[type=item_display,tag=u.car] at @s if entity @e[type=item_display,tag=u.car,distance=.05..2.4] run scoreboard players add #ov v 1','schedule function minecraft:ov 1t')
w('tomoto',when('st==1','function ultra:veh/out'),'execute as @e[type=item_display,scores={u.use=5},limit=1,sort=nearest] run function minecraft:tomoto1')
w('tomoto1',calc('x=s.px+9000;z=s.pz;y=s.py-3000;cx=x;cz=z;cy=y;ax1=x;az1=z;ay1=y;vx=0;vz=0;vy=0;ground=0;mode=9'))

# a far jump: everything is put up again there, as after dying
w('go','$scoreboard players set #x v $(x)','$scoreboard players set #z v $(z)','$rotate @s $(w) $(p)','function ultra:warp')
# beside the nearest parked car
w('topark',when('st==1','function ultra:veh/out'),'execute as @e[type=item_display,scores={u.use=4},limit=1,sort=nearest] run function minecraft:topark1','function minecraft:tocar2 with storage ultra:g')
w('topark1','function ultra:front','function ultra:dir',calc('x=s.px+dz*24//10-dx*18//10;z=s.pz-dx*24//10-dz*18//10;y=s.py-3000;cx=x;cz=z;cy=y;ax1=x;az1=z;ay1=y;vx=0;vz=0;vy=0;ground=0;mode=9;t=dh+7500'),'execute store result storage ultra:g w double 0.01 run scoreboard players get #t v')
w('outdbg','function ultra:veh/out',calc('xa=x;za=z;xb=0;xc=0'),'schedule function minecraft:outdbg2 1t')
w('outdbg2',calc('xb=x;zb=z'),'schedule function minecraft:outdbg3 1t')
w('outdbg3',calc('xc=x;zc=z'))
# in front of the nearest walking citizen, looking at them
w('tonpc','execute as @e[type=item_display,scores={u.ns=0..3,u.nj=0},limit=1,sort=nearest] run function minecraft:tonpc1','function minecraft:tocar2 with storage ultra:g')
w('tonpc1','tag @e[tag=dbgn] remove dbgn','tag @s add dbgn',calc('x=s.nx+42000;z=s.nz;y=s.ny;cx=x;cz=z;cy=y;ax1=x;az1=z;ay1=y;vx=0;vz=0;vy=0;ground=0;mode=9;t=9000'),'execute store result storage ultra:g w double 0.01 run scoreboard players get #t v')
w('nst','execute as @e[tag=dbgn] run scoreboard players get @s u.ns')
# keeps that citizen on the line of the cross hair for three seconds
w('holdn',calc('hn=60'),'function minecraft:holdn1')
w('holdn1','execute as @e[tag=dbgn] if score @s u.ns matches ..3 run function minecraft:holdn2',calc('hn-=1'),'execute if score #hn v matches 1.. run schedule function minecraft:holdn1 1t')
w('holdn2',calc('s.nx=camx-fx*7;s.nz=camz-fz*7') if False else calc('s.nx=x-42000;s.nz=z-5000'))
w('holdn1','execute as @e[tag=dbgn] if score @s u.ns matches ..3 run function minecraft:holdn2',calc('hn-=1;za=max(za,aim)'),'execute as @e[tag=dbgn] run scoreboard players operation #zb v = @s u.ns','execute if score #zb v matches 4.. run scoreboard players operation #zc v = #zb v','execute if score #hn v matches 1.. run schedule function minecraft:holdn1 1t')
w('holdn2',calc('s.nx=x-42000;s.nz=z-5000'))
w('holdn',calc('hn=90;za=0;zc=0'),'function minecraft:holdn1')
w('tagn','tag @e[tag=dbgn] remove dbgn','tag @e[type=item_display,scores={u.ns=0..3,u.nj=0},limit=1,sort=nearest] add dbgn')
w('holdn2',calc('s.nx=x+fx*42//10-fz*5//10;s.nz=z+fz*42//10+fx*5//10;s.ny=y'))

w('tofront',when('st==1','function ultra:veh/out'),'tag @e[tag=dbgc] remove dbgc','tag '+CAR%'0..3'+' add dbgc','execute as @e[tag=dbgc] run function minecraft:tofront1','function minecraft:tocar3 with storage ultra:g')
w('tocar3','$rotate @s $(w) 3.2')
w('tofront1',calc('s.cs=900;s.cv=0;ux=(s.bx-s.ax)//4;uz=(s.bz-s.az)//4;x=s.nx+ux*7;z=s.nz+uz*7;y=s.ny;cx=x;cz=z;cy=y;ax1=x;az1=z;ay1=y;vx=0;vz=0;vy=0;ground=0;mode=9;t=s.nh+18000'),'execute store result storage ultra:g w double 0.01 run scoreboard players get #t v')
w('drv','execute as @e[tag=dbgc] run scoreboard players get @s u.ne','execute as @e[tag=dbgc] on passengers run data get entity @s Tags')
w('nn',calc('ax_=s.nx;ay_=s.ny;az_=s.nz'))
w('god',calc('hp=100'),'schedule function minecraft:god 2t')
w('hot',calc('heat=215'))

# keeps the player turned to the helicopter (#lk 1: every tick; #lo: so many tenths of a degree beside it)
w('lock','execute as @e[type=item_display,tag=u.heli,limit=1] run function minecraft:nn',*[f'execute store result score #p{a}_ v run data get entity @s Pos[{i}] 1000' for i,a in enumerate('xyz')],calc('px_+=(ax_-x)//10;py_+=(ay_-y-14000)//10-1620;pz_+=(az_-z)//10'),*[f'execute store result storage ultra:g l{a} double 0.001 run scoreboard players get #p{a}_ v' for a in 'xyz'],'execute store result storage ultra:g lo double 0.1 run scoreboard players get #lo v','function minecraft:lock1 with storage ultra:g','execute if score #lk v matches 1 as @a run schedule function minecraft:lock0 1t')
w('lock0','execute as @a at @s run function minecraft:lock')
w('lock1','$rotate @s facing $(lx) $(ly) $(lz)','$execute rotated as @s run rotate @s ~$(lo) ~')

w('mood','$scoreboard players set #mood v $(m)','function minecraft:tofront','execute as @e[tag=dbgc] run function minecraft:mood1',calc('qi=0'),'function minecraft:mlog')
w('mood1',calc('s.md=mood'),'function ultra:car/temper')
w('mlog',calc('qi+=1;w1=0;w2=0;w3=0;w4=0;w5=-1;w6=-1'),'execute as @e[tag=dbgc] run function minecraft:mlog1','execute as @e[type=item_display,tag=u.npc,scores={u.nj=7},limit=1,sort=nearest] run function minecraft:mlog2','tellraw @a ["LOG",'+','.join('" ",{score:{name:"#%s",objective:"v"}}'%k for k in('qi','w1','w2','w3','w4','w5','w6','hp','st'))+']','execute if score #qi v matches ..24 run schedule function minecraft:mlog 10t')
w('mlog1',calc('w1=max(abs(s.nx-x),abs(s.nz-z))//10000;w2=s.cv;w3=s.md;w4=s.nc'),'execute if entity @s[tag=u.mad] run scoreboard players add #w3 v 10')
w('mlog2',calc('w5=s.ns;w6=max(abs(s.nx-x),abs(s.nz-z))//10000'))

# beside the nearest chair, looking at it; topple turns that chair over
w('tochair','tag @e[tag=dbgs] remove dbgs','tag @e[type=item_display,scores={u.use=1},limit=1,sort=nearest] add dbgs','execute as @e[tag=dbgs] run function minecraft:tochair1','function minecraft:tocar2 with storage ultra:g')
w('tochair1',calc('x=s.px;z=s.pz-11000;y=s.py-4000;cx=x;cz=z;cy=y;ax1=x;az1=z;ay1=y;vx=0;vz=0;vy=0;ground=0;t=0'),'execute store result storage ultra:g w double 0.01 run scoreboard players get #t v')
w('sitinfo','execute as @e[tag=dbgs] run function minecraft:sitinfo1')
w('sitinfo1',calc('w1=(s.px-x)//100;w2=(s.py-y)//100;w3=(s.pz-z)//100;w4=s.on;w5=10000-2*(s.qx*(s.qx//10)+s.qz*(s.qz//10))//2250'))
w('nhq','execute as '+CAR%'0..3'+' run scoreboard players operation #w1 v = @s u.nh')
w('indoor','function minecraft:tochair',calc('z+=75000;cz=z;az1=z'),'function minecraft:hot')
w('eye',calc('zq1=-1;zq2=-1;zq3=-1'),'execute as @e[type=item_display,tag=u.heli,limit=1] run function minecraft:eye1')
w('eye1',calc('zq1=s.n4;zq2=s.bu;zq3=max(abs(s.nx-x),abs(s.nz-z))//10000'))

w('toboat','execute as @e[type=item_display,scores={u.use=5},limit=1,sort=nearest] run function minecraft:toboat1')
w('toboat1',calc('zq1=(s.px-x)//1000;zq2=(s.py-y)//1000;zq3=(s.pz-z)//1000'))
w('lanes',calc('zq4=0'),'execute as @e[type=item_display,tag=u.car] run function minecraft:lanes1')
w('lanes1',calc('zq4+=1;zq5=(s.nx-x)//1000;zq6=(s.nz-z)//1000;zq7=s.cv'),'tellraw @a ["CAR",'+','.join('" ",{score:{name:"#%s",objective:"v"}}'%k for k in('zq4','zq5','zq6','zq7'))+']')
w('blog',calc('zq8+=1;zq5=x//1000;zq6=z//1000'),'tellraw @a ["BOT",'+','.join('" ",{score:{name:"#%s",objective:"v"}}'%k for k in('zq8','zq5','zq6','vv','bdp','ybo','head'))+']','execute if score #zq8 v matches ..20 run schedule function minecraft:blog 10t')

# how deep do cars stand in each other, measured at the end of every tick: #zqm the worst with the player's car, #zqn the worst between police and other cars, #zqt ticks with more than 20 cm
w('ovl',calc('zqm=0;zqn=0;zqt=0;zqc=0'),'function minecraft:ovl0')
w('ovl0',calc('zqc+=1;zqh=head;zqa=0'),'execute as @e[type=item_display,tag=u.car] if score #st v matches 1 run function minecraft:ovl1',when('zqa>2000',calc('zqt+=1')),calc('head=zqh;t=zqc%4'),when('t==0','tellraw @a ["OVL",'+','.join('" ",{score:{name:"#%s",objective:"v"}}'%k for k in('zqc','mx','mz','head','vv','zqa','hw','hl','my'))+']'),'execute if score #zqc v matches ..400 run schedule function minecraft:ovl0 1t')
w('ovl1',calc('t=max(abs(s.nx-mx),abs(s.nz-mz))'),when('t>150000','return 0'),calc('hq=head;head=s.nh'),'execute as 0-0-0-0-2 run function ultra:facing',calc('ux_=hx;uz_=hz;head=zqh'),'execute as 0-0-0-0-2 run function ultra:facing',calc('qx_=s.nx;qz_=s.nz;bl_=s.hl;bw_=s.hw'),'function ultra:veh/box',calc('t=max(abs(gox),abs(goz));zqa=max(zqa,t);zqm=max(zqm,t);head=zqh'))
# watches the traffic for 600 ticks: how many car ticks on the motorway in the left, middle and right lane, cars without a driver, cars that stand behind something, longest wait
w('traf',calc('tr0=0;tr1=0;tr2=0;tr3=0;tr4=0;tr5=0;tr6=0;tr7=0;trn=600'),'function minecraft:traf1')
w('traf1',calc('trn-=1'),'execute as @e[type=item_display,tag=u.car,tag=!u.pol] run function minecraft:traf2','execute if score #trn v matches 1.. run schedule function minecraft:traf1 1t','execute if score #trn v matches 0 run tellraw @a ["TRAF",'+','.join('" ",{score:{name:"#%s",objective:"v"}}'%k for k in('tr0','tr1','tr2','tr3','tr4','tr5','tr6','tr7'))+']')
w('traf2',calc('tr0+=1;q_=0'),'execute on passengers run scoreboard players set #q_ v 1',when('q_==0 and s.cs<1000',calc('tr4+=1')),when('s.av>=8000 and s.of<-17000',calc('tr1+=1')),when('s.av>=8000 and s.of>=-17000 and s.of<=17000',calc('tr2+=1')),when('s.av>=8000 and s.of>17000',calc('tr3+=1')),when('s.cv<200',calc('tr5+=1')),calc('tr6=max(tr6,s.ct)'),when('s.op>0',calc('tr7+=1')))
# puts the nearest parked car into the lane at the given place; roundlog: where the cars near it are
w('blockc','$scoreboard players set #zbx v $(x)','$scoreboard players set #zbz v $(z)','execute as @e[type=item_display,scores={u.use=4},limit=1,sort=nearest] run function minecraft:blockc1')
w('blockc1','tag @e[tag=dbgb] remove dbgb','tag @s add dbgb',calc('s.px=zbx;s.pz=zbz'),'function ultra:front',calc('zq1=dx;zq2=dz;zq3=s.a;zq4=s.c'))
w('rlog','execute as @e[type=item_display,tag=u.car] run function minecraft:rlog1')
w('rlog1',calc('zq1=(s.nx-zbx)//1000;zq2=(s.nz-zbz)//1000;zq3=s.of//1000;zq4=s.wa;zq5=s.ct;zq6=s.cv;zq7=s.op//1000;t=max(abs(zq1),abs(zq2))'),'execute if score #t v matches ..900 run tellraw @a ["RL",'+','.join('" ",{score:{name:"#%s",objective:"v"}}'%k for k in('zq1','zq2','zq3','zq4','zq5','zq6','zq7'))+']')
# ... or 22 m ahead of the nearest car that drives
w('blockd','tag @e[tag=dbgb] remove dbgb','tag @e[type=item_display,scores={u.use=4},limit=1,sort=nearest] add dbgb','execute as @e[type=item_display,tag=u.car,scores={u.cv=3000..,u.wa=0},limit=1,sort=nearest] run function minecraft:blockd1','execute as @e[tag=dbgb] run function minecraft:blockd2')
w('blockd1','tag @e[tag=dbgc] remove dbgc','tag @s add dbgc',calc('zbx=s.nx+(s.bx-s.ax)//4*22;zbz=s.nz+(s.bz-s.az)//4*22'))
w('blockd2',calc('s.px=zbx;s.pz=zbz;s.hx=zbx;s.hz=zbz'),'execute store result entity @s Pos[0] double 0.0001 run scoreboard players get #zbx v','execute store result entity @s Pos[2] double 0.0001 run scoreboard players get #zbz v')
w('rlog','execute as @e[tag=dbgc] run function minecraft:rlog1')
w('blockq','execute as @e[tag=dbgb] run function minecraft:blockq1')
w('blockq1',calc('zq1=(s.px-zbx)//1000;zq2=(s.pz-zbz)//1000;zq3=s.use;zq4=s.on'))
# one blow after another to the nearest bystander (slay) or officer (slayp) until down, prints the wanted level
w('slay','tag @e[tag=dbgv] remove dbgv','tag @e[type=item_display,scores={u.nj=0,u.ns=0..5,u.ne=1..},limit=1,sort=nearest] add dbgv','function minecraft:slay1')
w('slayp','tag @e[tag=dbgv] remove dbgv','tag @e[type=item_display,scores={u.nj=3..5,u.ne=1..},limit=1,sort=nearest] add dbgv','function minecraft:slay1')
w('slay1',calc('zq2=0'),'execute as @e[tag=dbgv] at @s run function minecraft:slay2',calc('zq1=(heat+44)//45'),'tellraw @a ["STARS ",{score:{name:"#zq1",objective:"v"}}," heat ",{score:{name:"#heat",objective:"v"}}," blows ",{score:{name:"#zq2",objective:"v"}}]')
w('slay2',calc('dmg=34;pfx=fx;pfz=fz;pow=0;lift=0;zq2+=1'),'function ultra:npc/struck',when('s.ne>0','function minecraft:slay2'))

# two players: any of the functions above for the player who has place s
w('p2f','$scoreboard players set #slot v $(s)','function ultra:slot/to','$execute as @a[scores={u.pl=$(s)},limit=1] at @s run function $(f) $(a)')
w('p2n','$scoreboard players set #slot v $(s)','function ultra:slot/to','$execute as @a[scores={u.pl=$(s)},limit=1] at @s run function $(f)')

# witnesses and stars, every fifth tick for n lines; j7 = people pulled out of cars, wts = witnesses, clo = distance of the nearest officer or police car in metres
w('wl','$scoreboard players set #wln v $(n)','function minecraft:wl1')
w('wl1',calc('wln-=1;clo=9999;zst=st'),'execute store result score #wts v if entity @e[type=item_display,tag=u.npc,scores={u.wt=1..}]','execute store result score #j7 v if entity @e[type=item_display,tag=u.npc,scores={u.nj=7}]','execute store result score #ncl v if entity @e[type=item_display,tag=u.npc,scores={u.ns=19}]','execute store result score #npl v if entity @e[type=item_display,tag=u.pol]','execute as @e[type=item_display,tag=u.npc,scores={u.nj=3}] run function minecraft:wl2','execute as @e[type=item_display,tag=u.pol] run function minecraft:wl2',
  'tellraw @a ["PB ",'+','.join('"%s=",{score:{name:"#%s",objective:"v"}}," "'%(k,k) for k in('now','heat','rph','sees','lost','wts','ncl','j7','cops','npl','clo','zst','how','msg','wdl','x','z','lkx','lkz','hp'))+']','execute if score #wln v matches 1.. run schedule function minecraft:wl1 5t')
w('wl2',calc('zt=max(abs(s.nx-x),abs(s.nz-z))//10000;clo=min(clo,zt)'))
w('nowalk','execute as @e[type=item_display,tag=u.npc] run function ultra:npc/gone')
w('slayall','execute as @e[type=item_display,tag=u.npc,scores={u.wt=1..}] run function minecraft:slay2')
w('tell1',calc('crx=x;crz=z;sees=0'),'function ultra:wit/told')
w('eyes','execute as @e[type=item_display,tag=u.npc,scores={u.nj=3}] run function minecraft:eyes1','execute as @e[type=item_display,tag=u.pol] run function minecraft:eyes1')
w('eyes1',calc('zq1=(s.nx-x)//1000;zq2=(s.nz-z)//1000;zq3=s.n4;zq4=s.ns;zq5=(rt-0)//1000;zq6=s.nj;zq7=s.cv;zq8=lost'),'tellraw @a ["EY ",'+','.join('"%s=",{score:{name:"#%s",objective:"v"}}," "'%(n,k) for n,k in(('dx','zq1'),('dz','zq2'),('n4','zq3'),('ns','zq4'),('nj','zq6'),('cv','zq7'),('lost','zq8')))+']')
w('pc','$scoreboard players set #pcn v $(n)','function minecraft:pc1')
w('pc1',calc('pcn-=1'),'execute as @e[type=item_display,tag=u.pol] run function minecraft:pc2','execute if score #pcn v matches 1.. run schedule function minecraft:pc1 5t')
w('pc2',calc('zq1=s.nx//1000;zq2=s.nz//1000;zq3=s.n4;zq4=s.cv;zq5=s.slot;zq6=max(abs(s.nx-x),abs(s.nz-z))//10000'),'tellraw @a ["PC ",'+','.join('"%s=",{score:{name:"#%s",objective:"v"}}," "'%(n,k) for n,k in(('x','zq1'),('z','zq2'),('n4','zq3'),('cv','zq4'),('i','zq5'),('d','zq6')))+']')
for q_,n_ in(('tosedan',48),('tosuv',50)):w(q_,when('st==1','function ultra:veh/out'),'execute as @e[type=item_display,scores={u.use=4,u.kind=%d},limit=1,sort=nearest] run function minecraft:topark1'%n_,'function minecraft:tocar2 with storage ultra:g')
# the camera, tick by tick: n lines
w('cam','$scoreboard players set #cmn v $(n)','function minecraft:cam1')
w('cam1',calc('cmn-=1'),'tellraw @a ["CAM ",'+',",",'.join('{score:{name:"#%s",objective:"v"}}'%k for k in('now','aim','rc','held','mode','ama','x','z','cx','cz','cy','y','head','speed','pend','yaw','fire','wpn'))+']','execute if score #cmn v matches 1.. run schedule function minecraft:cam1 1t')
# drivers that sit in no car: how many drivers, how many of them without one, how many of those still have the mark of somebody new
w('orph',calc('zq1=0;zq2=0;zq3=0;zq5=0;zq8=0'),'execute as @e[type=item_display,tag=u.car] on passengers run scoreboard players add #zq8 v 1','execute as @e[type=item_display,tag=u.driver] run function minecraft:orph1','tellraw @a ["ORPH ",'+'," ",'.join('{score:{name:"#%s",objective:"v"}}'%k for k in('zq1','zq2','zq3','zq5','zq8'))+']')
w('orph1',calc('zq1+=1;zq4=0'),*[l for i in(0,2) for l in(f'execute store result score #zq6 v run data get entity @s Pos[{i}]',f'execute on vehicle store result score #zq7 v run data get entity @s Pos[{i}]',calc('zq7=abs(zq7-zq6)'),when('zq7>4',calc('zq5+=1')))],'execute on vehicle run scoreboard players set #zq4 v 1','execute if score #zq4 v matches 1 run return 0',calc('zq2+=1'),'execute if entity @s[tag=u.fresh] run scoreboard players add #zq3 v 1')
# orph: drivers, those without a car, new ones among them, those who are not where their car is, cars with somebody in them
# a driver dies at the wheel: does the car stop? dead kills the nearest one that drives, deadp prints its speed, how long it stands and where it is
w('dead','tag @e[tag=dbgd] remove dbgd','execute as @e[type=item_display,tag=u.car,tag=!u.pol,scores={u.ck=0..6,u.cv=1500..,u.ne=1..},limit=1,sort=nearest] run function minecraft:dead1')
w('dead1','tag @s add dbgd',calc('dmg=200;pfx=0;pfz=0'),'function ultra:car/hurt')
w('deadp','execute as @e[tag=dbgd] run function minecraft:deadp1')
w('deadp1',calc('zq1=s.cv;zq2=s.cs;zq3=s.nx//1000;zq4=s.nz//1000;zq5=0'),'execute on passengers run scoreboard players set #zq5 v 1','tellraw @a ["DEAD ",'+'," ",'.join('{score:{name:"#%s",objective:"v"}}'%k for k in('zq1','zq2','zq3','zq4','zq5'))+']')
# the numbers and functions of the player under test (PLACE, 0 to 7; /function place takes them there), where they stand now (places.py)
import os,re
P=os.environ.get('PLACE','0');w('place','scoreboard players set @s u.pl '+P,'tag @s remove u.in')
G=pathlib.Path('saves/U/datapacks/ultra/data/ultra/function');own={v for f in(G/('s'+P)).rglob('*.mcfunction') for v in re.findall(rf'#(\w+) p{P}\b',f.read_text())}
for f in d.glob('*.mcfunction'):
    t=re.sub(r'#(\w+) v\b',lambda m:f'#{m[1]} p{P}' if m[1] in own else m[0],f.read_text());t=re.sub(r'function ultra:([\w/]+)',lambda m:f'function ultra:s{P}/{m[1]}' if (G/('s'+P)/(m[1]+'.mcfunction')).exists() else m[0],t);f.write_text(t)
# a right click while the note of what kind of car it is says the wrong thing (a driver who jumped out nearby did that)
for n,k in(('leak',1),('leak0',0)):w(n,f'scoreboard players set #src p0 {k}','function ultra:s0/use/go')
