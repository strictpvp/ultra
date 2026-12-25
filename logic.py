"""Datapack. The server moves the character with its own acceleration, gravity and collisions; displays carry the numbers to the shader,
which the client interpolates between ticks. Units: 0.1 mm, ticks, hundredths of a degree.
The player sits on a seat far below the town: real eye = eye in the town - ground height there - OFF, and OFF says how the shader looks (shaders/frame.glsl)."""
import base64
from pathlib import Path
import numpy as np
from mc import *
import guns,mc,world,props,game,town,multi,sounds
KEYS='forward backward left right jump sneak sprint'.split()
SEAT,MARK,SKIN,FAR,GHOST='0-0-0-0-1','0-0-0-0-2','0-0-0-0-4','0-0-0-0-6','0-0-0-0-7';ROOT=Path(__file__).parent;BUSES=10;BUS=[f'0-0-0-0-{0x10+i:x}' for i in range(BUSES)]
WALK,JOG,SPRINT,SNEAK=(int(x*500) for x in(1.5,3.7,6.3,.95))
STRIDE=dict(walk=11484,jog=19922,sprint=29004,sneak=8496)
JUMP,GRAV=3150,500;OFF={1:200000,2:350000,3:780000,4:490000,5:630000}
#          name, ticks, hit at tick, reach, push
MOVES=[('jab',9,3,11500,2600),('cross',10,4,12500,3400),('hook',12,5,11500,4200),('kick',15,6,14500,6000)]
EDGE,AHEAD=[[round(v*.9375/16*10000) for v in l] for l in zip(*np.load(ROOT/'rig/work/clips.npz')['climb'])];END=-AHEAD[-1]    # up a ledge, tick by tick: how far the edge is above the feet, and in front of the body
CREDIT='made by strictpvp';SPAWN=(-1500,65000);GRID='minecraft:cobweb'      # no collision: a solid one makes the client put the player back where they were whenever it breaks, and the camera jerks while shooting
# '"slim"' as it looks inside base64 text, for the three ways it can lie there: first letter of the group of four, letters
SLIM=[(k,base64.b64encode(b'\0'*r+b'"slim"'+b'\0'*3).decode()[k:n]) for r,k,n in((0,0,8),(1,2,9),(2,3,10))]
def ent(kind,uid,pos='~ ~ ~',**k):
    a,b,c,d,e=[int(x,16) for x in uid.split('-')];u=((a<<96)|(b<<80)|(c<<64)|(d<<48)|e);i=[(u>>s)&0xffffffff for s in(96,64,32,0)];i=[x-(1<<32) if x>>31 else x for x in i]
    return f'summon {kind} {pos} '+'{'+f'UUID:[I;{",".join(map(str,i))}],Tags:["ultra"]'+''.join(f',{n}:{v}' for n,v in k.items())+'}'
item=lambda n,c=0:f'{{id:"minecraft:stone",count:1,components:{{"minecraft:item_model":"ultra:{n}","minecraft:custom_model_data":{{colors:[I;{c}]}}}}}}'
def predicates():
    o={k:{'type':'minecraft:entity_properties','entity':'this','predicate':{'minecraft:type_specific/player':{'input':{k:True}}}} for k in KEYS}
    o['riding']={'type':'minecraft:entity_properties','entity':'this','predicate':{'minecraft:vehicle':{}}};return o
OFF_={'type':'minecraft:inverted','term':predicates()['riding']}
ADVANCE={'use':dict(criteria=dict(use=dict(trigger='minecraft:consume_item')),rewards=dict(function='ultra:using')),
    # high up there are no blocks, so there it is looked for every tick
    # the sneak key gets every passenger off, in the middle of the tick: back on the seat before the client hears of it (a motion blur of a mod paints over the picture for whoever does not ride, and the shadows are gone)
    'off':dict(criteria=dict(off=dict(trigger='minecraft:enter_block',conditions=dict(block=GRID,player=OFF_)),high=dict(trigger='minecraft:tick',conditions=dict(player=OFF_))),requirements=[['off','high']],rewards=dict(function='ultra:off'))}
def functions():
    F={};mc.CONST.clear()
    def fn(n,*l):assert n not in F or n=='phys/ground',n;F[n]=flat(*l)
    at=lambda u,l:f'execute at {u} run {l}'
    fn('load','scoreboard objectives add v dummy','scoreboard objectives add u.left minecraft.custom:minecraft.leave_game','scoreboard objectives add u.hi dummy','scoreboard objectives add u.dc deathCount',*[f'scoreboard objectives add {k} trigger' for k in('weapon','shadow','god','wanted','clear','fly','heal')],'scoreboard players reset * u.hi','#CONST',props.objectives(),game.objectives(),*multi.setup(),
       'gamerule minecraft:advance_time true','gamerule minecraft:advance_weather false','gamerule minecraft:spawn_mobs false','gamerule minecraft:fall_damage false','gamerule minecraft:block_drops false','gamerule minecraft:show_advancement_messages false','gamerule minecraft:random_tick_speed 0','gamerule minecraft:immediate_respawn true','gamerule minecraft:keep_inventory true','gamerule minecraft:show_death_messages false','gamerule minecraft:natural_health_regeneration false','execute store result score #hour v run time query gametime',calc('hour=(hour+1500)%24000'),'execute store result storage ultra:g t int 1 run scoreboard players get #hour v','function ultra:clock with storage ultra:g','weather clear',calc('ready=0'))
    fn('clock','$time set $(t)')                                                 # the game's own clock, for creative mode; the picture itself counts from the age of the world (DAWN in light.glsl)
    fn('tick','execute store result score #now v run time query gametime',calc('now=now%24000'),
       'execute as @a[scores={u.left=1..}] run function ultra:leave','execute as @a unless score @s u.hi matches 21.. run function ultra:hello',
       'function ultra:slot/tick')                                               # then everybody in turn, see multi.py; a real death (/kill) counts only once the player is alive again
    # credit on every join, for every player; it waits a second so that the loading screen does not eat it, then stays 5 s
    fn('hello','scoreboard players add @s u.hi 1','execute unless score @s u.hi matches 21 run return 0','title @s times 10 100 10','title @s title ""',f'title @s subtitle "{CREDIT}"')
    fn('leave','scoreboard players set @s u.left 0','scoreboard players set @s u.hi 0','tag @s remove u.play','tag @s remove u.free','tag @s remove u.in')
    # an item that is used up at once and leaves the same item behind: a held right button repeats every 4 ticks, and the left button still works meanwhile
    part=lambda w:dict(item_model='"ultra:none"',custom_name='""',tooltip_display='{hide_tooltip:true}',custom_data=f'{{w:{w}}}',consumable='{consume_seconds:0,animation:"none",has_consume_particles:false,sound:{sound_id:"ultra:none"}}',
        can_break=f'{{blocks:"{GRID}"}}',tool='{rules:[],default_mining_speed:100000}',attribute_modifiers='[]')
    left=lambda w:'{id:"minecraft:dragon_breath",count:1,components:{'+','.join(f'"minecraft:{k}":{v}' for k,v in part(w).items())+'}}'
    kit=lambda:[f'item replace entity @s hotbar.{i} with minecraft:dragon_breath['+','.join(f'{k}={v}' for k,v in part(i%3).items())+f',use_remainder={left(i%3)}]' for i in range(9)]+['item replace entity @s weapon.offhand with minecraft:stick[item_model="ultra:none",custom_name="",tooltip_display={hide_tooltip:true},custom_data={m:1}]']          # the other hand is never empty: the picture sees by it whether the display is hidden (F1)
    fn('kit','clear @s',kit())
    fn('join','tag @s add u.play','tag @s remove u.free',calc('ready=0;boot=20;pk0=-1;mnt=0'),'function ultra:kit','title @s actionbar ""',
       'effect give @s invisibility infinite 0 true','effect give @s resistance infinite 4 true','effect give @s saturation infinite 0 true','effect give @s night_vision infinite 0 true',
       *[f'attribute @s minecraft:{a} base set {v}' for a,v in dict(block_interaction_range=2,entity_interaction_range=0,camera_distance=0,movement_speed=.1,scale=.0625,gravity=0,block_break_speed=100).items()],
       'posteffect clear @s','posteffect add @s ultra:frame',when('kit!=1',calc(f'kit=1;pri=0;sec=0;nosh=0;god=0;nowt=0;flg=0;cap0={guns.STAT[0][0]};cap1={guns.STAT[guns.LONG][0]}')),calc('hlp=600'),when('met!=1',calc(f'x={SPAWN[0]}+slot*18000;z={SPAWN[1]};y=0;head=18000;met=1;hp=100;wpn=2')),calc('first=0;wpn=2'))
    # real creative mode: an ordinary player at the same place, the town stays visible
    fn('plain',when('ready!=1','return 0'),'tag @s remove u.play','tag @s add u.free','posteffect clear @s','ride @s dismount','effect clear @s','effect give @s minecraft:night_vision infinite 0 true',*[f'attribute @s minecraft:{a} base reset' for a in('block_interaction_range','entity_interaction_range','camera_distance','movement_speed','scale','gravity','block_break_speed')],
       'clear @s minecraft:dragon_breath',*[f'item replace entity @s hotbar.{i} with air' for i in range(9)],'data modify storage ultra:t c.Pos set value [0d,0d,0d]',calc('t=max(y,0)+2000'),*[f'execute store result storage ultra:g {k} double 0.0001 run scoreboard players get #{n} v' for k,n in(('x','x'),('y','t'),('z','z'))],'function ultra:put_player with storage ultra:g',calc('tsi=-99;tri=-99;thi=-99;thj=0'),*[f'kill {u}' for u in(*BUS,SKIN,SEAT,GHOST)],calc('ready=2;rg=31'))
    fn('died','scoreboard players set @s u.dc 0','execute unless entity @s[gamemode=adventure] run return run function ultra:plain','function ultra:join',calc('first=0;msg=11;msgt=100;hlp=0'),'function ultra:fall/back')
    fn('put_player','$tp @s $(x) $(y) $(z)')
    fn('roam',*multi.others(lambda k:[f'execute at @s if entity @a[tag=u.play,scores={{u.pl={k}}},distance=..2] run function ultra:roam/to{k}']),'execute if entity @s[gamemode=adventure] run function ultra:land','execute if entity @s[gamemode=adventure] run return run tag @s remove u.free',*[f'execute store result score #{n} v run data get entity @s Pos[{i}] 10000' for i,n in((0,'x'),(1,'y'),(2,'z'))],f'execute at @s run tp {FAR} ~ ~-150 ~','execute store result score #fy v run data get entity @s Pos[1] 100',when('fy>9700','execute at @s run tp @s ~ 96 ~'),'function ultra:far/go','function ultra:look')
    # to somebody who plays: their real eye is at a height without meaning, so beside their figure
    for k in multi.K:fn(f'roam/to{k}',calc(f'x=px__{k}+9000;z=pz__{k};t=py__{k}+1000'),*[f'execute store result storage ultra:g {a} double 0.0001 run scoreboard players get #{n} v' for a,n in(('x','x'),('y','t'),('z','z'))],'function ultra:put_player with storage ultra:g')
    fn('begin',when('world==0',calc('world=1'),'forceload add -16 -16 15 15','kill @e[tag=ultra]',[f'scoreboard players reset * r.{n}' for n in world.W_],game.begin(),'scoreboard players reset * u.taken'),calc('sqi=-99;sqj=0;ppi=-99;ppj=0;loi=-99;loj=0;ldi=-99;ldj=0;tsi=-99;tsj=0;tri=-99;trj=0;thi=-99;thj=0'),game.start(),ent('item_display',SEAT,teleport_duration=2),'execute unless entity '+MARK+' run '+ent('marker',MARK),'execute unless entity '+props.EAR+' run '+ent('marker',props.EAR),
       ent('marker',FAR,'~ ~-200 ~'),ent('item_display',SKIN,brightness='{block:3,sky:11}',item='{id:"minecraft:player_head",count:1}',item_display='"head"',width='60f',height='700f',view_range='16f'),
       *[ent('item_display',u,'~ ~ ~',interpolation_duration=2,teleport_duration=2 if i==0 else 0,width='400f',height='900f',view_range='16f',item=item(f'bus{i}'),brightness='{block:3,sky:11}') for i,u in enumerate(BUS)],ent('item_display',GHOST,'~ ~ ~',brightness='{block:3,sky:11}',teleport_duration=2,width='400f',height='900f',view_range='16f',item=item('cells_man',0),transformation=f'{{translation:[0f,{game.DEEP+.88}f,0f],left_rotation:[0f,0f,0f,1f],scale:[2f,2f,2f],right_rotation:[0f,0f,0f,1f]}}'),'function ultra:far/new',f'item modify entity {SKIN} contents ultra:skin','function ultra:arms',
       calc('celk=-1;celb=0;celr=0;cela=0;celm=0;hubx=99;hubz=99;ready=1'),'function ultra:rest')
    fn('warp','ride @s dismount',when('live<2',calc('world=0'),'kill @e[tag=ultra]'),when('live>1','function ultra:slot/own','function ultra:slot/leave'),calc('ready=0;boot=8;t=-300000'),when('slot>0',calc('t=700000+slot*640000')),*[f'execute store result storage ultra:g {k} double 0.0001 run scoreboard players get #{n} v' for k,n in(('x','x'),('y','t'),('z','z'))],'function ultra:put_player with storage ultra:g')
    fn('rest',calc('clm=0;hi_=0;sfl=flg;cah=0;stp=1;pend=0;snapc=0;lt=0;yj=0;vx=0;vy=0;vz=0;speed=0;air=0;crouch=0;low=0;act=0;ax1=x;az1=z;cx=x;cz=z;ay1=y;cy=y;lf=0;ls=0;skid=0;af=0;uf=0;wam=0;bdp=0;swim=0;swm=0;phase=0;wait=0;combo=0;next=0;roll=0;ksp=1;ground=1;st=0;pas=0;lock=0;seat=0;mode=1;aim=0;arm=0;snap=1;acts=0;lands=0;floor=y;quiet=1;fxq=1;rc=0;rcp=0;mute=0;hdy=0;bp=0;br=0'),game.rest())
    # broad or slim arms: the player's profile says it, in base64
    fn('arms',calc('arm_=0;at_=0'),'data remove storage ultra:t skin',f'data modify storage ultra:t skin set from entity {SKIN} item.components."minecraft:profile".properties[{{name:"textures"}}].value','execute unless data storage ultra:t skin run return 0',calc('arm_=1'),'execute store result score #len_ v run data get storage ultra:t skin','function ultra:arms/step')
    fn('arms/step',calc('t=at_+10'),when('t>len_ or arm_==2','return 0'),*[l for k,w in SLIM for l in('data remove storage ultra:t cut',calc(f'p=at_+{k};q=p+{len(w)}'),'execute store result storage ultra:g a int 1 run scoreboard players get #p v','execute store result storage ultra:g b int 1 run scoreboard players get #q v','function ultra:arms/cut with storage ultra:g',f'execute if data storage ultra:t {{cut:"{w}"}} run scoreboard players set #arm_ v 2')],calc('at_+=4'),'function ultra:arms/step')
    fn('arms/cut','$data modify storage ultra:t cut set string storage ultra:t skin $(a) $(b)')
    cam='execute store result entity @s Pos[{}] double 0.0001 run scoreboard players get #{} v'
    fn('seat',cam.format(0,'cx'),cam.format(1,'sy'),cam.format(2,'cz'))
    on=lambda k,n:f'execute store success score #{n} v if predicate ultra:{k}'
    send=lambda i,*v:[f'execute store result storage ultra:t b.transformation.translation[{j}] float {s} run scoreboard players get #{n} v' for j,(n,s) in enumerate(v)]+[f'data modify entity {BUS[i]} {{}} merge from storage ultra:t b']
    fn('using','scoreboard players operation #slot v = @s u.pl','function ultra:slot/to',calc('rc=8'))
    fn('off','advancement revoke @s only ultra:off','execute unless entity @s[tag=u.play,tag=u.in,gamemode=adventure] run return 0','scoreboard players operation #slot v = @s u.pl','function ultra:slot/to',when('ready==1','function ultra:tp',when('ready!=1','return 0'),'ride @s mount '+SEAT,'title @s actionbar ""'))
    # /tp. The real eye rides on SEAT, at a height that only tells the picture what to draw, so whoever has got off and is somewhere else was teleported there: the figure follows, down to the floor under the given height.
    # To another player: beside their figure. Near by the world stays as it is, further away or out of a vehicle it is put up again (warp)
    fn('tp',*[f'execute store result score #tp{a} v run data get entity @s Pos[{i}] 10000' for i,a in enumerate('xyz')],calc('dx=tpx-cx;dy=tpy-sy;dz=tpz-cz;t=max(abs(dx),abs(dz))'),when('t<25000 and dy<30000 and dy>-30000','return 0'),
       calc('tpf=t'),when('dy<30000 and dy>-30000',calc('tpy=y')),*multi.others(lambda k:[f'execute at @s if entity @a[tag=u.play,scores={{u.pl={k}}},distance=..2] run function ultra:tp/to{k}']),calc('x=clamp(tpx,-22950000,22950000);z=clamp(tpz,-19750000,19750000);y=tpy'),'function ultra:land',
       when('tpf>400000 or st!=0','return run function ultra:warp'),calc('cx=x;cz=z;cy=y;ax1=x;az1=z;ay1=y;vx=0;vy=0;vz=0;speed=0;ground=0;floor=y;snap=1;mode=9'))
    for k in multi.K:fn(f'tp/to{k}',calc(f'tpx=px__{k}+9000;tpy=py__{k};tpz=pz__{k};tpf=max(abs(tpx-x),abs(tpz-z))'))
    # x y z down to whatever one can stand on below, out of the walls
    fn('land',calc('gx=x;gz=z;gy=max(y,-95000);rr=2600'),'function ultra:walls',calc('x=gx;z=gz;y=max(gl,-94000)'))
    fn('again',*[f'execute if items entity @s weapon.mainhand *[custom_data={{w:{w}}}] run item modify entity @s weapon.mainhand {{type:"minecraft:set_components",components:{{"minecraft:use_remainder":{left(w)}}}}}' for w in range(3)])
    fn('play',when('boot>0',calc('boot-=1'),*['execute if score #boot v matches 0 run function ultra:begin'],'return 0'),when('ready!=1','return 0'),'execute unless predicate ultra:riding run function ultra:tp',when('ready!=1','return 0'),f'execute unless entity {SEAT} run return run function ultra:warp',      # the seat got lost (a jump into land that is not loaded): everything is put up again
       [on(k,n) for k,n in zip(KEYS,('kf','kb','kl','kr','kj','ks','kq'))],'execute unless predicate ultra:riding run scoreboard players set #mnt v 6','execute unless predicate ultra:riding run scoreboard players set #mre v 60','execute unless predicate ultra:riding run ride @s mount '+SEAT,
       # the first message about it can reach the client before the seat does and is lost then, so it is said again
       when('mre>0',calc('mre-=1'),when('mre==40',calc('mnt=6'),'ride @s dismount','ride @s mount '+SEAT),when('mre==5',calc('mnt=6'),'ride @s dismount','ride @s mount '+SEAT)),
       when('mnt>0',calc('mnt-=1'),'title @s actionbar ""'),
       f'execute rotated as @s as {MARK} positioned 0.0 0 0.0 rotated ~ 0 run tp @s ^ ^ ^1 ~ ~','execute rotated as @s as '+props.EAR+' positioned 0.0 0 0.0 run tp @s ^ ^ ^1 ~ ~',
       [f'execute store result score #fx v run data get entity {MARK} Pos[0] 10000',f'execute store result score #fz v run data get entity {MARK} Pos[2] 10000',f'execute store result score #yaw v run data get entity {MARK} Rotation[0] 100'],
       [f'execute store result score #{n} v run data get entity {props.EAR} Pos[{i}] 10000' for i,n in enumerate(('lx_','ly_','lz_'))],
       # left button: invisible blocks round the eye that break at once; right button: an item that is never used up
       calc('hold=0'),when('mode!=3 and mode<6',f'execute store result score #hold v run fill ~-1 ~-1 ~-1 ~1 ~1 ~1 {GRID} replace air',f'fill ~-2 ~-2 ~-2 ~2 ~2 ~2 {GRID} replace air'),calc('held=max(held-1,0)'),when('hold>0 and hold<9',calc('held=4')),calc('click=0'),when('held>0 and heldp==0',calc('click=1')),calc('heldp=held'),
       'advancement revoke @s only ultra:use',when('rc==8','function ultra:again'),'execute unless items entity @s weapon.mainhand * run function ultra:kit',calc('t=now%2;press=0'),when('held==0 or t==0',calc('rc=max(rc-1,0)')),when('rc>0 and rcp==0',calc('press=1')),calc('rcp=rc'),
       'execute unless items entity @s weapon.offhand *[custom_data={m:1}] run function ultra:swap',calc('drop=0'),'execute if entity @e[type=item,distance=..12] run function ultra:dropped',
       *[f'execute if items entity @s weapon.mainhand *[custom_data={{w:{i}}}] run scoreboard players set #pick v {i}' for i in range(3)],
       'function ultra:game/before',calc('was_=st'),when('was_==0','function ultra:walk'),when('was_>0',calc('clm=0'),'function ultra:game/state'),
       # camera pivot: two soft followers in a row, so it starts and stops gently
       'function ultra:pivot','function ultra:bus','function ultra:look','function ultra:prop/all','function ultra:game/after',calc('t=now%80;q=now%150'),when('t==0',sounds.play('breeze',SEAT,.22,1.,'ambient')),when('q==0',sounds.play('road',SEAT,1.,1.,'ambient')))
    fn('swap','function ultra:kit',when('st<2 or st==3',calc('first=1-first')))
    fn('dropped','kill @e[type=item,distance=..12]','function ultra:kit',calc('drop=1'))
    fn('walk',
       when('clm>0','return run function ultra:climb'),calc('low=ks;t=0'),when('swim==1',calc('low=0')),when('flg==1 and ground==0',calc('low=0')),when('ks==1 and ksp==0 and speed>2300 and ground==1 and roll==0 and act==0 and aim==0 and swim==0 and wait<=0',calc('t=1')),calc('ksp=ks'),when('t==1','function ultra:roll'),when('roll>0',calc('roll-=1;low=0;rl=0;rls=0'),when('roll==0',calc('scb=sc;sc=0;scs=max(now%256,1);wait=4'))),
       # wanted direction in the world
       calc('fb=kf-kb;lr=kr-kl;dx=fb*fx-lr*fz;dz=fb*fz+lr*fx;go=abs(fb)+abs(lr)'),when('go==2',calc('dx=dx*7071//10000;dz=dz*7071//10000')),when('go>1',calc('go=1')),when('roll>0',calc('dx=rox;dz=roz;go=1;kj=0')),
       calc(f'want={JOG}'),when('kq==1 and kf==1 and aim==0',calc(f'want={SPRINT}')),when('aim==1',calc(f'want={WALK+350}')),when('low==1',calc(f'want={SNEAK}')),when('act>0 and ground==1',calc('want=want*45//100')),when('swim==1',calc('want=want*40//100')),when('swim==0 and ground==1 and y<-92000',calc('t=min(-90000-y,13500);want=want*(100-t//220)//100')),when('roll>0',calc('want=2900')),when('roll>8',calc('want=3300')),
       calc('ox_=vx;oz_=vz;k=30'),when(f'want=={SPRINT}',calc('k=17')),when('go==0',calc('k=26')),when('ground==0',calc('k=5'),when('flg==1',calc('k=14;want=5500'),when('kq==1',calc('want=11000')),when('aim==1',calc('want=2500')))),
       calc('ex=dx*want//10000-vx;ez=dz*want//10000-vz;vx+=(ex*k+50)//100;vz+=(ez*k+50)//100'),when('go==0 and vx>=-12 and vx<=12 and vz>=-12 and vz<=12',calc('vx=0;vz=0')),
       when('kj==1 and ground==1 and kjp==0 and wait<=0 and swim==0','function ultra:jump'),calc('kjp=kj'),when('wait>0',calc('wait-=1')),
       calc('x+=vx;z+=vz;wet=swim'),'function ultra:body',when('kj==1 and go==1 and nudge>0 and flg==0 and roll==0 and act==0 and lt>y',when('ground==0 or swim==1','function ultra:climb/try')),when('clm>0','return 0'),when('swim==1 or wet==1 or sc>16','function ultra:swim'),
       # speed along the ground (octagon estimate of the length is within 4 %)
       calc('a=abs(vx);b=abs(vz);mx=max(a,b);mn=min(a,b);speed=max(mx,(mx*9+mn*5)//10)'),
       # body heading: towards the keys, or the view while fighting and aiming; it takes the short way round
       when('go==1',calc('turn=0')),*[when(f'fb=={f} and lr=={l}',calc(f'turn={t}')) for f,l,t in((1,1,4500),(0,1,9000),(-1,1,13500),(-1,0,18000),(-1,-1,22500),(0,-1,27000),(1,-1,31500))],
       calc('h0_=head;q=22;face=go'),when('speed>2300',calc('q=15')),when('ground==0',calc('q=8'),when('flg==1',calc('q=24'))),when('act>0',calc('turn=0;q=45;face=1')),when('aim==1',calc('turn=0;q=45;face=1')),when('first==1',calc('turn=0;q=70;face=1')),when('fire>0',calc('turn=0;q=60;face=1')),
       when('roll>0',calc('turn=0;q=60;face=0;dh=(roh-head+18000)%36000-18000;head+=clamp(dh*q//100,-4200,4200)')),when('face==1',calc('dh=(yaw+turn-head+18000)%36000-18000;head+=clamp(dh*q//100,-4200,4200)')),
       calc('w=head-h0_'),f'execute as {MARK} run function ultra:facing',calc('af1=((vx-ox_)*hx+(vz-oz_)*hz)//10000;vf=(vx*hx+vz*hz)//10000'),when('ground==0',calc('af1=0;w=0')),
       calc('t=clamp(af1*7,-2200,2600)'),when('ground==0 and flg==1',calc('t=max(vf,0)')),calc('lf+=(t-lf)*28//100;t=clamp(w*speed//2600,-3200,3200);ls+=(t-ls)*25//100'),
       # skid: fast, wanting to stop or turn back
       calc('t=0'),when('ground==1 and go==0 and speed>1100 and act==0',calc('t=10000')),when('ground==1 and go==1 and speed>1500 and act==0',calc('d=(vx*dx+vz*dz)//10000'),calc('t=clamp(-d*8,0,10000)')),calc('skid+=(t-skid)*35//100;crouch+=(low*10000-crouch)*32//100'),
       # step phase: distance over the stride the shader blends for this speed; backwards while aiming
       'function ultra:stride',calc('t=1'),when('aim==1 and vf<-150',calc('t=-1')),when('first==1 and vf<-150',calc('t=-1')),calc('p1=(phase+90000000)//5000;phase+=speed*10000//st_*t;p2=(phase+90000000)//5000'),when('p1!=p2 and ground==1 and speed>250 and low==0','function ultra:step'),calc('t=0'),when('speed<40 and phase>640000',calc('phase%=10000;snap=1')),when('speed<40 and phase<-640000',calc('phase%=10000;snap=1')),when('speed<40 and head>72000',calc('head-=36000;snap=1')),when('speed<40 and head<-72000',calc('head+=36000;snap=1')),
       calc('t=(1-ground)*10000;air+=(t-air)*50//100;t=clamp(5000-vy*5000//3150,0,10000)'),when('ground==0',calc('uf+=(t-uf)*60//100')),
       when('act>0','function ultra:acting'),when('click==1 and wpn==2 and act==0 and ground==1 and low==0 and st==0 and swim==0','function ultra:attack'),when('click==1 and act>2',calc('next=1')),when('next==1 and act==0 and wpn==2','function ultra:attack'),when('act==0 and combo>0 and rest>0',calc('rest-=1')),when('rest<=0',calc('combo=0')))
    # in the water: flat on the belly, strokes while moving
    fn('swim',calc('t=sc'),when('swim==0 and t>16',calc('t=0')),when('swim==1',when('t!=17',calc('t=18')),when('t==18 and speed>420',calc('t=17')),when('t==17 and speed<200',calc('t=18'))),when('t!=sc',calc('scb=sc;sc=t;scs=max(now%256,1);sct=0')),
       when('swim==1 and wet==0',calc('act=0;combo=0;rl=0;rls=0'),f'execute at {SEAT} run playsound minecraft:entity.generic.splash player @a[tag=u.hear] ~ ~ ~ 0.5 0.9'),calc('sct+=1;t=sct%30'),when('swim==1 and sc==17 and t==15',f'execute at {SEAT} run playsound minecraft:entity.generic.swim player @a[tag=u.hear] ~ ~ ~ 0.35 1.0'))
    # up a ledge that is too high to jump on but within reach of the hands: lt top of the wall in the way, clx which way it is, clw its face, cly its top. The body goes where rig/clips.py (CLIMB) has it, so that the hands stay on the edge
    fn('climb/try',calc('t=lt-y'),when(f't<3000 or t>{EDGE[0]}','return 0'),calc('q=lt-yj'),when('swim==0 and q<8800','return 0'),calc('a=x-px;b=z-pz;p=abs(a);q=abs(b);clx=0;clz=0'),when('p>=q',when('a>0',calc('clx=-1')),when('a<0',calc('clx=1'))),when('p<q',when('b>0',calc('clz=-1')),when('b<0',calc('clz=1'))),calc('t=dx*clx+dz*clz'),when('t<5000','return 0'),
       calc(f'cly=lt;clw=x*abs(clx)+z*abs(clz)+(clx+clz)*2700;gx=x+clx*{2700+END};gz=z+clz*{2700+END};gy=cly;rr=2000'),'function ultra:walls',calc('t=abs(gl-cly)'),when('hits>0 or t>500','return 0'),       # somewhere to stand, and nothing overhead
       calc('clm=1;t=cly-y'),*[when(f't<{EDGE[i]}',calc(f'clm={i+1}')) for i in range(1,12)],calc('scb=sc;sc=19;scs=max((now-clm+2)%256,1);sct=0;vx=0;vz=0;vy=0;swim=0;act=0;combo=0;next=0;rl=0;rls=0;fire=0;aim=0;dx=clx*10000;dz=clz*10000'),'function ultra:dir',calc('roh=dh'),
       f'execute at {SEAT} run playsound minecraft:item.armor.equip_leather player @a[tag=u.hear] ~ ~ ~ 0.5 0.8',f'execute at {SEAT} run playsound minecraft:block.stone.hit player @a[tag=u.hear] ~ ~ ~ 0.4 0.8')
    fn('climb',*[when(f'clm=={i}',calc(f't={EDGE[i]};q={AHEAD[i]}')) for i in range(len(EDGE))],calc('y=cly-t;floor=y;ground=1;aim=0;fire=0;speed=0;af1=0;vf=0;kjp=1;heldp=1'),when('clx!=0',calc('x=clw-clx*q')),when('clz!=0',calc('z=clw-clz*q')),
       calc('dh=(roh-head+18000)%36000-18000;head+=dh*40//100'),f'execute as {MARK} run function ultra:facing',calc('lf=lf*70//100;ls=ls*70//100;skid=skid*60//100;crouch=crouch*68//100;air=air//2;clm+=1'),when('clm==17 or clm==22','function ultra:step'),when('clm==9',f'execute at {SEAT} run playsound minecraft:item.armor.equip_leather player @a[tag=u.hear] ~ ~ ~ 0.4 1.0'),
       when(f'clm>={len(EDGE)}',calc('clm=0;y=cly;floor=cly;scb=sc;sc=0;scs=max(now%256,1);wait=3')))
    # walls, floor, falling, for every state in which the feet are on their own
    fn('body',calc('x=clamp(x,-23000000,23000000);z=clamp(z,-19800000,19800000);px=x;pz=z;gx=x;gz=z;gy=y;rr=2700;stp=1'),when('flg==1 and ground==0 and speed>2800',calc('stp=speed//2800+1;gx=x-vx;gz=z-vz'),'function ultra:hover/way'),when('stp==1','function ultra:walls'),calc('nudge=hits;x=gx;z=gz;floor=gl;hz_=gh;swq_=swim;swim=0;t=-103500'),when('swq_==1',calc('t=-101500')),when('floor<t',when('y<=-95000 or swq_==1',calc('swim=1'))),
       calc('vx+=x-px;vz+=z-pz'),when('swim==1 and flg==1 and kj==1',calc('swim=0;ground=0;y=max(y,-94000)')),when('swim==1',calc('vy=vy*70//100;y+=vy;y+=(-99800-y)*16//100;y=max(y,floor);floor=y;ground=1;uf=0'),'return 0'),when('swq_==1',calc('vy=0')),when('ground==1 and floor>y',calc('y=floor')),calc('t=y-floor'),when('ground==1 and t>0 and t<2600',calc('y=floor')),when('ground==1 and floor<y','function ultra:drop'),when('ground==0',when('flg==1','return run function ultra:hover'),'function ultra:fly'),when('flg==0 and ground==1',calc('sfl=0')))
    fn('hover/way',*[when(f'stp>{i}',calc('gx+=vx//stp;gz+=vz//stp;gy=y'),'function ultra:walls') for i in range(5)])
    # while aiming the camera keeps close to the figure
    fn('pivot',when('st==1',calc('ax1=x;az1=z;ay1=y;cx+=(x-cx)*45//100;cz+=(z-cz)*45//100;cy+=(y-cy)*45//100')),calc('q=42+ama*36//10000'),when('flg==1 and ground==0',calc('q=66')),calc('ax1+=(x-ax1)*q//100;az1+=(z-az1)*q//100;q=52+ama*30//10000;cx+=(ax1-cx)*q//100;cz+=(az1-cz)*q//100;t=max(floor,y-(y-floor)*45//100);t=max(t,y-9000)'),when('flg==1 and ground==0',calc('t=y')),calc('ay1+=(t-ay1)*34//100;cy+=(ay1-cy)*50//100'),when('swim==1',calc('cy=max(cy,-101000)')),calc('swm+=(swim*10000-swm)*14//100;cd=15000-crouch*32//100+swm*52//100;m_=1'),when('st==0 and aim==1 and ama>8800',calc('m_=4')),
       when('st==1',calc('m_=3')),when('first==1 and st<2',calc('m_=2')),when('first==1 and st==3',calc('m_=2')),when('first==1 and st==0 and wpn<2 and ama>8800',calc('m_=5')),when('st==1',calc('cd=11500')),when('st==0 and aim==1 and ama>8800 and gun==3',calc('m_=5')),
       # far above the ground the heights of the other modes would run into each other
       when('sfl==0 or st==1 or cah<115000',calc('hi_=0')),when('sfl==1 and st!=1 and cah>130000',calc('hi_=1')),when('hi_==1',calc('t=m_;m_=6'),when('t==2 or t==5',calc('m_=7'))),calc('t=0'),when('m_==5 and mode==5 and gun==3',calc('t=1')),when('t!=zmd',calc('zmd=t'),when('t==1','attribute @s minecraft:movement_speed base set 0'),when('t==0','attribute @s minecraft:movement_speed base set 0.1')),
       calc('snapc=0'),
       # another height: the seat first stops gliding, and jumps a tick later (the client hears of a move before it hears of the gliding)
       when('m_==mode and pend!=0',calc('pend=0;snapq=1')),when('m_!=mode and pend==1',calc('snapc=1;pend=0;q=min(m_,mode);t=max(m_,mode);mode=m_'),when('q==1 and t==6',calc('t=4')),when('q!=1 or t!=4',calc('cx=x;cz=z;cy=y;ax1=x;az1=z;ay1=y'))),when('m_!=mode and pend==0 and snapc==0',calc('pend=1'),f'data modify entity {SEAT} teleport_duration set value 0'),
       # first person: from the eyes of the body, also on the seat of a car (its own seat, not the middle of the car) and in the water
       when('m_==2 or m_==5 or m_==7',calc('cx=x;cz=z;cy=y;ax1=x;az1=z;ay1=y;cd=15900-crouch*42//100;t=1200+swm*56//100+crouch*14//100'),when('st==1',calc('cx=bx_;cz=bz_;t=150;cd=13250'),when('vk>6',calc('t=4900;cd=16050')),when('vk==9',calc('t=1500;cd=14600')),when('vk==10',calc('t=3300;cd=16900')),when('vk==11',calc('t=1500;cd=16300'))),calc('cx+=hx*(t//10)//1000;cz+=hz*(t//10)//1000')),
       calc('gx=cx;gz=cz'),'function ultra:ground',calc('sy=cy+cd-gh-637'),*[when(f'mode=={m}',calc(f'sy-={o}')) for m,o in OFF.items()],when('slot>0',when('mode!=3 and mode<6',calc('sy+=1000000+slot*640000')),when('mode==3',calc('sy+=3680000+slot*400000'))),calc('cah=cy+cd-gh'),when('mode>5',calc('t=clamp(cah,0,950000)//8-637-1260000'),when('slot>0',calc('t+=5270000+slot*240000')),when('mode==6',calc('t+=120000')),calc('sy=t')),f'execute as {SEAT} run function ultra:seat',when('snapc==0 and pend==0 and snapq==1',f'data modify entity {SEAT} teleport_duration set value 2'),when('snapc==1',calc('snapq=1')),when('snapc==0 and pend==0',calc('snapq=0')),
       # what follows the player everywhere
       f'execute store result score #fy v run data get entity {SEAT} Pos[1] 100','function ultra:far/go',calc('t=now%20'),when('t==0',f'execute at {SEAT} run tp {FAR} ~ ~-200 ~',f'execute at {SEAT} run tp {SKIN} ~ -95 ~'),when('live>1','function ultra:ghost'))
    # the others see this player's shadow the way they see that of the people in the street; in a car there is none
    fn('ghost',calc('t=0'),when('st!=1',calc('t=151+slot')),when('t!=ghq',calc('ghq=t'),f'execute store result entity {GHOST} item.components."minecraft:custom_model_data".colors[0] int 1 run scoreboard players get #t v'),calc(f'dp_=y-{game.DEEP*10000}'),*[f'execute store result storage ultra:g {k} double {s} run scoreboard players get #{n} v' for k,n,s in(('x','bx_',game.XZ),('y','dp_',.0001),('z','bz_',game.XZ))],f'execute as {GHOST} run function ultra:put5 with storage ultra:g')
    fn('bus',calc('t=swim*10000;wd_=-90000-gl'),when('st==1',calc('t=0'),when('vk==9',calc('t=10000;wd_=bdp'))),calc('wam+=(t-wam)*14//100;t=clamp((wd_+6000)*100//36000,0,100);wavg=(1500+t*t*(300-2*t)*85//10000)*(wam//10)//1000;skw=skid-wavg'),when('st!=1',calc('bx_=x;bz_=z'),when('ext>0',calc('ext-=1;bx_+=(exx-x)*ext//7;bz_+=(exz-z)*ext//7'))),calc('a_=(x+640000)//1280000;b_=(z+640000)//1280000'),when('a_!=hubx',calc('hubx=a_;hubm=1')),when('b_!=hubz',calc('hubz=b_;hubm=1')),when('hubm==1','function ultra:hub'),
       'data modify storage ultra:t b set value {start_interpolation:0,interpolation_duration:2,transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],scale:[1f,1f,1f],right_rotation:[0f,0f,0f,1f]}}',
       calc('t=y+2000000'),f'execute as {BUS[0]} run function ultra:feet',send(0,('zero',1),('t',.0001),('zero',1)),
       when('snap==1','data modify storage ultra:t b.interpolation_duration set value 0'),
       send(1,('head',3.14159265/18000),('phase',.0001),('speed',.002)),when('snap==1',calc('snap=0'),'data modify storage ultra:t b.interpolation_duration set value 2'),
       send(2,('lf',.0001),('ls',.0001),('crouch',.0001)),send(3,('air',.0001),('uf',.0001),('skw',.0001)),game.sends(send))
    fn('feet',cam.format(0,'bx_'),cam.format(2,'bz_'),'data modify entity @s Pos[1] set value -200d')
    fn('hub',calc('hubm=0;t=hubx*128;s_=hubz*128'),*[f'execute store result storage ultra:g {k} int 1 run scoreboard players get #{n} v' for k,n in(('x','t'),('z','s_'))],'function ultra:hub_ with storage ultra:g')
    fn('hub_',*[f'$tp {u} $(x).0 -128 $(z).0' for u in BUS[1:]])
    fn('step',when('y<-91500',f'execute at {SEAT} run playsound minecraft:entity.generic.swim player @a[tag=u.hear] ~ ~ ~ 0.22 1.3','return 0'),*[when(c,sounds.play('heel',SEAT,a),sounds.play('grit',SEAT,b),f'execute at {SEAT} run playsound minecraft:item.armor.equip_leather player @a[tag=u.hear] ~ ~ ~ {l} 1.5') for c,a,b,l in(('speed<=1300',.13,.05,.04),('speed>1300 and speed<=2300',.21,.09,.07),('speed>2300',.30,.13,.11))])
    fn('facing','execute store result entity @s Rotation[0] float 0.01 run scoreboard players get #head v','execute at @s positioned 0.0 0 0.0 rotated ~ 0 run tp @s ^ ^ ^1','execute store result score #hx v run data get entity @s Pos[0] 10000','execute store result score #hz v run data get entity @s Pos[2] 10000')
    s=STRIDE;W,J_,S_=WALK,JOG,SPRINT
    fn('stride',calc(f'st_={s["walk"]}'),when(f'speed>{W}',calc(f'st_={s["walk"]}+(speed-{W})*{s["jog"]-s["walk"]}//{J_-W}')),when(f'speed>{J_}',calc(f'st_={s["jog"]}+(speed-{J_})*{s["sprint"]-s["jog"]}//{S_-J_}')),when('crouch>0',calc(f'st_+=({s["sneak"]}-st_)*crouch//10000')))
    fn('roll',calc('roll=19;act=0;combo=0;next=0;fire=0;scb=0;sc=13;scs=max(now%256,1);dx=vx;dz=vz'),'function ultra:dir',calc('roh=dh;t=max(speed,1);rox=vx*10000//t;roz=vz*10000//t'),f'execute at {SEAT} run playsound minecraft:item.armor.equip_leather player @a[tag=u.hear] ~ ~ ~ 0.6 0.7',f'execute at {SEAT} run playsound minecraft:block.wool.fall player @a[tag=u.hear] ~ ~ ~ 0.8 0.8')
    fn('jump',calc(f'vy={JUMP};yj=y;ground=0;low=0;uf=0;wait=4'),when('speed>2300',calc(f'vy={JUMP+250}')),f'execute at {SEAT} run playsound minecraft:item.armor.equip_leather player @a[tag=u.hear] ~ ~ ~ 0.3 0.8')
    fn('drop',calc('ground=0;vy=0;uf=5000;yj=-9999999'))
    # /trigger fly: space up, shift down; whoever comes down to something stands on it as usual. The faster, the more steps, so that no wall is thin enough to pass through
    fn('hover',calc('t=(kj-ks)*3600'),when('kq==1',calc('t=t*2')),calc('vy+=(t-vy)*22//100;y=min(y+vy,hz_+900000)'),when('y>ceil_',calc('y=ceil_;vy=0')),when('y<=floor',calc('y=floor;vy=0;ground=1')))
    fn('fly',calc(f'vy-={GRAV};y+=vy'),when('y<=floor and vy<=0','function ultra:touch'))
    fn('touch',calc('y=floor;ground=1;pw=clamp(-vy//260,1,15);lands=max(now%256,1);fell=-vy;vy=0;wait=3'),when('y<-95000',calc('fell=fell//2')),'function ultra:step',f'execute at {SEAT} run playsound minecraft:block.stone.fall player @a[tag=u.hear] ~ ~ ~ 0.4 0.9','function ultra:words',when('fell>8500 and st==0 and sfl==0',calc('hurt=(fell-8500)//90'),'function ultra:game/hurt'),when('flg==0',calc('sfl=0')))
    fn('attack',calc('next=0;act=1;combo+=1;acts=max(now%256,1);rest=9'),f'execute at {SEAT} run playsound minecraft:entity.player.attack.sweep player @a[tag=u.hear] ~ ~ ~ 0.25 1.3',when('combo>4',calc('combo=1')),'function ultra:words')
    fn('acting',calc('act+=1'),*[l for i,(n,t,h,_,_) in enumerate(MOVES,1) for l in when(f'combo=={i} and act=={h}','function ultra:hit')+when(f'combo=={i} and act>{t-2}',calc('act=0'))])
    fn('hit',*[when(f'combo=={i}',calc(f'reach={r};push={p}')) for i,(_,_,_,r,p) in enumerate(MOVES,1)],calc('high=13500;fxk=2'),when('combo==4',calc('high=8500')),f'execute as {props.NEAR} run function ultra:prop/try','function ultra:game/blow',calc('vx+=hx*350//10000;vz+=hz*350//10000'))
    # stamps count to 256, so a finished move is taken away before its stamp comes round again
    word=lambda i,n='':f'execute store result entity {BUS[i]} item.components."minecraft:custom_model_data".colors[0] int 1 run scoreboard players get #w{i} v'
    fn('words',calc('quiet=40;w0=combo*256+acts;w1=pw*256+lands'),word(0),word(1));fn('quiet',calc('pw=0;w0=0;w1=0;quiet=0'),word(0),word(1))
    fn('ear',calc('ea_=ex-cx;s_=ez-cz;u_=ey-cy'),*[f'execute store result storage ultra:g {k} double 0.0001 run scoreboard players get #{n} v' for k,n in(('x','ea_'),('y','u_'),('z','s_'))],'function ultra:ear2 with storage ultra:g')
    fn('ear2',f'$execute at {SEAT} positioned ~$(x) ~$(y) ~$(z) run tp {props.EAR} ~ ~ ~')
    fn('setup',world.arrays(),'function ultra:views','function ultra:ways')      # what the town keeps in storage, once when the world is opened
    world.functions(fn);world.far(fn);game.functions(fn,word);multi.functions(fn,game.sound);multi.split(F);multi.swap(F)
    F['load']=[x for l in F['load'] for x in([l] if l!='#CONST' else [])]+[f'scoreboard players set #c{k} {o} {k}' for o in('v','w') for k in sorted(mc.CONST)]+['scoreboard players set #zero v 0']
    return F
