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
