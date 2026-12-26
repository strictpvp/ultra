"""Loose things: rigid bodies (phys.py) that wake when touched, struck or hit, and hand their numbers to the shadow pass while they are near."""
import re
import numpy as np
from mc import *
import mc,phys,town
USE={};Q_=np.load(town.W/'props.npz')
PN,HULL,KIND=town.PN,town.HULL,town.KIND;SLOTS=150;U=lambda v:round(v*10000)
SCORES=phys.S+phys.C+['r','rest','on','hit','snd','old','hx','hz','slot','paint','kind'];FX,EAR='0-0-0-0-14','0-0-0-0-5'
SOUND=dict(wood=('block.wood.hit',.8,'block.wood.place',.7),metal=('block.metal.hit',.75,'block.chain.place',.8),plastic=('block.scaffolding.hit',.9,'block.bamboo_wood.place',.8),glass=('block.glass.hit',1.1,'block.glass.place',1.),box=('block.wool.hit',.8,'block.barrel.close',1.5),pot=('block.decorated_pot.hit',.9,'block.stone.place',1.1),cloth=('block.wool.hit',.7,'item.armor.equip_leather',.8),car=('block.anvil.land',1.6,'block.metal.break',.6))
NEAR='@e[type=item_display,tag=u.prop,tag=u.near]';CLOSE=NEAR.replace('near','close')       # close: what the player could reach before prop/sort looks again
def rad(n):a,b,c,m=HULL[n];return round((a+c)*.5e4)
def objectives():return ['scoreboard objectives add w dummy']+[f'scoreboard objectives add u.{s} dummy' for s in SCORES]+['gamerule minecraft:max_command_sequence_length 2000000','data modify storage ultra:s free set value ['+','.join(map(str,range(1,SLOTS+1)))+']']
def private(fn):
    """Physics has its own registers (objective w); g_name reaches the shared ones."""
    def f(name,*l):fn(name,[re.sub(r'#g_(\w+) w\b',r'#\1 v',re.sub(r'(#\w+) v\b',r'\1 w',x)) for x in flat(*l)])
    return f
def functions(fn,kinds):
    BOAT=PN.index('boat');PUMP=PN.index('pump') if 'pump' in PN else -1      # a pump goes up when somebody hits it, drives into it or throws something at it; walking into it does nothing
    blow=lambda more='':when(f's.kind=={PUMP}{more}','tag @s add u.lit',when('g_bmt<28',calc('g_bmt=28')),'return 0')      # game/before sets off what is lit when bmt is 28
    f=private(fn);phys.functions(f)
    f('phys/ground',calc('g_gx=px;g_gz=pz;g_by=py;g_who=1;g_ground_=0'),'function ultra:ground','function ultra:frame',when('g_town==1',calc('g_gl=g_oy')),calc('fl=g_gl;g_bx=px-g_ox;g_bz=pz-g_oz;g_by=py-g_oy'),
      when('g_town==1',calc('g_zn=(g_bx+1440000)//160000*8+(g_bz+640000)//160000'),'execute store result storage ultra:g z int 1 run scoreboard players get #g_zn v','function ultra:zone_ with storage ultra:g'),calc('g_ox=0;g_oy=0;g_oz=0;g_bx=px;g_bz=pz;g_by=py'),'function ultra:outer_ with storage ultra:g',when(f's.kind=={BOAT}',calc('fl=max(fl,-94500)')))
    f('phys/near',calc('t=g_k4-3000'),'execute if score #g_by v < #t v run return 0',calc('s0=g_k0-g_bx;s1=g_bx-g_k1;s2=g_k2-g_bz;s3=g_bz-g_k3;mx=max(s0,s1,s2,s3)'),'execute if score #g_by v >= #g_k5 v run return run function ultra:phys/top','execute if score #mx v matches 9000.. run return 0',
      when('mx==s0',calc('hasx=-1;atx=g_k0+g_ox'),'return 0'),when('mx==s1',calc('hasx=1;atx=g_k1+g_ox'),'return 0'),when('mx==s2',calc('hasz=-1;atz=g_k2+g_oz'),'return 0'),calc('hasz=1;atz=g_k3+g_oz'))
    f('phys/top',when('mx<=0',calc('t=g_k5+g_oy;fl=max(fl,t)')))
    for n in PN:
        b=phys.body(HULL[n][:3],HULL[n][3]);fn('prop/kind_'+n,calc(';'.join(f's.{k}={v}' for k,v in {**b,'r':rad(n),'kind':PN.index(n),'use':USE.get(n,(0,0))[0],'sh':round((USE.get(n,(0,.41))[1]-.41)*10000),'snd':list(SOUND).index(KIND[n])}.items())))
    for (n,p,t),k in kinds.items():
        h=np.radians(t)/2;big=8+3*max(HULL[n][:3])
        fn(f'new/{k}',f'data merge entity @s {{Tags:["ultra","u.prop","u.new"],width:{big:.1f}f,height:540f,view_range:16f,interpolation_duration:2,item:{{id:"minecraft:stone",count:1,components:{{"minecraft:item_model":"ultra:p_{n}","minecraft:custom_model_data":{{colors:[I;{p<<8}]}}}}}}}}',
           *[f'execute store result score @s u.{a} run data get entity @s Pos[{i}] 10000' for i,a in((0,'px'),(2,'pz'))],calc(f's.py=py;s.hx=s.px;s.hz=s.pz;s.qx=0;s.qy={round(15000*np.sin(h))};s.qz=0;s.qw={round(15000*np.cos(h))};s.paint={p}'),f'function ultra:prop/kind_{n}','function ultra:prop/new_')
    fn('prop/new_','function ultra:prop/still')
    fn('prop/still',calc(';'.join(f's.{k}=0' for k in 'vx vy vz wx wy wz on rest old hit slot'.split())),'function ultra:prop/send','data modify entity @s start_interpolation set value 0',calc('t=max(abs(s.px-x),abs(s.pz-z))'),'execute if score #t v matches ..350000 run tag @s add u.near','tag @s add u.close')
    fn('prop/gone','tag @s remove u.near','tag @s remove u.close','execute if score @s u.slot matches 1.. run function ultra:prop/free','kill @s')
    fn('prop/going','tag @s remove u.near','tag @s remove u.close','tag @s remove u.prop','tag @s add u.going','scoreboard players set #gone_ v 4','execute if score @s u.slot matches 1.. run function ultra:prop/free')
    fn('prop/free','data modify storage ultra:s free append value 0','execute store result storage ultra:s free[-1] int 1 run scoreboard players get @s u.slot',calc('s.slot=0'),'function ultra:prop/tint')
    fn('prop/take','execute store result score @s u.slot run data get storage ultra:s free[-1]','data remove storage ultra:s free[-1]','function ultra:prop/tint')
    fn('prop/tint',calc('t=(s.paint+s.do*12)*256+s.slot'),when(f's.do>0 or s.kind=={BOAT}',calc('t+=s.dw')),'execute store result entity @s item.components."minecraft:custom_model_data".colors[0] int 1 run scoreboard players get #t v')
    st=lambda path,k,n:f'execute store result storage ultra:t p.transformation.{path} float {k} run scoreboard players get {n}'
    fn('prop/send','data modify storage ultra:t p set value {start_interpolation:0,transformation:{translation:[0f,0f,0f],left_rotation:[0f,0f,0f,1f],scale:[2f,2f,2f],right_rotation:[0f,0f,0f,1f]}}',calc(f'tx=s.px-s.hx;ty=s.py+{-mc.LOW*10000};tz=s.pz-s.hz'),
       *[st(f'translation[{i}]','0.0001',f'#{n} v') for i,n in enumerate(('tx','ty','tz'))],*[st(f'left_rotation[{i}]','0.0000666667','@s u.'+n) for i,n in enumerate(('qx','qy','qz','qw'))],'data modify entity @s {} merge from storage ultra:t p','tag @s add u.off','execute if score #tx v matches -30000..30000 if score #tz v matches -30000..30000 run tag @s remove u.off',when(f's.kind=={BOAT}','function ultra:prop/yaw'))
    # a boat tells the picture how it lies, see afloat in waves.glsl
    fn('prop/yaw',calc('bdx=dx;bdz=dz;bdh=dh'),'function ultra:front','function ultra:dir',calc('s.dw=(72000-dh)%36000*256//36000*65536;dx=bdx;dz=bdz;dh=bdh'),'function ultra:prop/tint')
    # every half second: which things are near, and which of them cast a dynamic shadow
    fn('prop/far','tag @s remove u.close','tag @s remove u.near')
    # most are far away and lie still: they need no more than that
    fn('prop/sort',calc('ax=s.px-x;az=s.pz-z'),*['execute if score #lim v matches ..260000 unless score #%s v matches -260000..260000 if score @s u.on matches 0 if score @s u.slot matches 0 run return run function ultra:prop/far'%a for a in('ax','az')],calc('d=max(abs(ax),abs(az))'),'execute if score #d v <= #lim v run tag @s add u.close','execute if score #d v > #lim v run tag @s remove u.close','execute if score #d v matches ..260000 run tag @s add u.near','execute unless score #d v matches ..260000 if score @s u.on matches 0 run tag @s remove u.near',when('d>210000 and s.slot>0','function ultra:prop/shade'),when('d<190000 and s.slot==0','execute if data storage ultra:s free[0] run function ultra:prop/take'))
    fn('prop/shade',when('live>1',calc('ex=s.px;ez=s.pz'),'function ultra:slot/near',calc('d=nd')),when('d>210000','function ultra:prop/free'))
    # Looking at each thing is dear, so only those are looked at for which something can have changed: what is near, and what has come within 26 m (3 m more: u.off is on whatever lies further than that from where it was put).
    fn('prop/new_near',mc.floor_(30,'tag=u.prop,tag=!u.near]')+' run function ultra:prop/sort')
    fn('prop/every',*[mc.floor_(110,f'tag=u.prop,tag=!u.near,{a}]')+' run function ultra:prop/sort' for a in('tag=u.off','scores={u.slot=1..}')])
    fn('prop/sorts',calc('lim=95000+max(abs(vx),abs(vz))*12;q_=max(abs(x-sox),abs(z-soz));all_=0'),when('t==5',calc('all_=1')),when('all_==1','function ultra:prop/every'),
       when('q_<8000',*when('stir>0',mc.floor_(110,'tag=u.prop,scores={u.on=1}]')+' run function ultra:prop/sort'),when('all_==1','function ultra:prop/new_near',f'execute as @e[type=item_display,y={mc.LOW},distance=..64,tag=u.prop,tag=u.near,scores={{u.slot=0}}] run function ultra:prop/sort',calc('stir=max(stir,1)')),'return 0'),
       calc('sox=x;soz=z'),'function ultra:prop/new_near',f'execute as @e[type=item_display,y={mc.LOW},distance=..200,tag=u.prop,tag=u.near] run function ultra:prop/sort',when('all_==1',f'execute as @e[type=item_display,y={mc.LOW},distance=200..,tag=u.prop,tag=u.near] run function ultra:prop/sort',calc('stir=max(stir,1)')))
    fn('prop/all',calc('t=(now+slot*3)%40;q=t%10'),when('q==5','function ultra:prop/sorts'),when('mute>0',calc('mute-=1')),'scoreboard players set #busy w 0',*when('stir>0','function ultra:prop/moving'),
       # standing still: what lies still touches nobody, and what moves looks for itself (prop/tick)
       when('still_>25 and q!=7','return 0'),when('st==0','return run function ultra:prop/foot'),f'execute as {CLOSE[:-1]},scores={{u.on=0}}] run function ultra:prop/by')
    fn('prop/foot',f'execute as {CLOSE[:-1]},scores={{u.on=0}}] run function ultra:prop/step')
    f('prop/step',calc('ax=g_x-s.px'),'execute unless score #ax v matches -30000..30000 run return 0',calc('az=g_z-s.pz'),'execute if score #az v matches -30000..30000 run function ultra:prop/touch')
    fn('prop/moving',f'execute as {NEAR[:-1]},scores={{u.on=1}}] run function ultra:prop/tick')
    f('prop/tick',calc('g_stir=60;busy+=1'),when('busy<=9 and s.tk!=g_now',calc('s.tk=g_now'),'function ultra:prop/live'),'function ultra:prop/by')
    f('prop/by',calc('ax=g_x-s.px'),'execute unless score #ax v matches -52000..52000 run return 0',calc('az=g_z-s.pz'),'execute unless score #az v matches -52000..52000 run return 0',when('g_pas==1','return 0'),when('g_st==1 and s.m>4000','execute if score #ax v matches -52000..52000 if score #az v matches -52000..52000 run function ultra:veh/parked','return 0'),'execute if score #ax v matches -30000..30000 if score #az v matches -30000..30000 run function ultra:prop/touch')
    f('prop/live',calc('s.hit=0'),'function ultra:phys/step',calc('t=(g_now+busy)%2'),when('still>450 and t==0','function ultra:prop/knocks'),when('s.hit>650 and g_mute<=0',calc('loud=s.hit'),'function ultra:prop/noise'),'function ultra:prop/send')
    f('prop/knocks','tag @s add u.me',calc('rr=s.r'),f'execute as {NEAR[:-1]},tag=!u.me] run function ultra:prop/bump','tag @s remove u.me',calc('s.vx=vx;s.vz=vz'))
    f('prop/bump',calc('ax=s.px-px;az=s.pz-pz;ay=abs(s.py-py)-b-s.b;mx=max(abs(ax),abs(az));mn=min(abs(ax),abs(az))'),'execute if score #mx v matches 60000.. run return 0',calc('d=(mx*19+mn*8)//20-rr-s.r'),'execute if score #ay v matches 0.. run return 0','execute if score #d v matches 0.. run return 0',
       calc('d=(mx*19+mn*8)//20+1;rv=((vx-s.vx)*(ax//10)+(vz-s.vz)*(az//10))//(d//10+1)'),'execute if score #rv v matches ..250 run return 0',blow(' and rv>900'),
       calc('rv=rv*13//10;j1=rv*s.m//(m+s.m);j2=rv*m//(m+s.m);jx=j2*(ax//10)//(d//10+1);jz=j2*(az//10)//(d//10+1);s.vx+=jx;s.vz+=jz;s.vy+=j2//6;s.wx+=jz*11;s.wz-=jx*11;vx-=j1*(ax//10)//(d//10+1);vz-=j1*(az//10)//(d//10+1);s.on=1;s.rest=0'),when('g_mute<=0',calc('loud=rv'),'function ultra:prop/noise'))
    # the player walks into it: light things are shoved along, heavy ones stop the player
    f('prop/touch',when('g_st==1','return run function ultra:prop/ram'),when('g_seat>0','return 0'),calc('t=max(abs(ax),abs(az))-s.a-s.b-s.c'),'execute if score #t v matches 2700.. run return 0',calc('ox=ax;oz=az'),'function ultra:phys/load','function ultra:phys/rot',calc('dy=clamp(py,g_y+1500,g_y+16500)-py;ox=ox//10;oz=oz//10;dy=dy//10;lx=(r00*ox+r10*dy+r20*oz)//1000;ly=(r01*ox+r11*dy+r21*oz)//1000;lz=(r02*ox+r12*dy+r22*oz)//1000;e0=abs(lx)-a;e1=abs(ly)-b;e2=abs(lz)-c;e=max(e0,e1,e2)'),
       'execute if score #e v matches 2700.. run return 0',when('e==e0',calc('nx=r00;nz=r20;l=lx')),when('e==e1',calc('nx=r01;nz=r21;l=ly')),when('e==e2',calc('nx=r02;nz=r22;l=lz')),when('l<0',calc('nx=-nx;nz=-nz')),
       calc('t=max(abs(nx),abs(nz))'),'execute if score #t v matches ..3500 run return 0',calc('pen=2700-e;k=clamp(m//4,25,100);g_x+=nx*pen//10000*k//100;g_z+=nz*pen//10000*k//100;pv=-(g_vx*nx+g_vz*nz)//10000;t=pv+pen*20//100+(vx*nx+vz*nz)//10000;t=t*clamp(115-m//5,0,100)//100'),
       'execute if score #t v matches ..60 run return 0',when(f's.kind=={PUMP}','return 0'),calc('t=min(t,2600);jx=-nx*t//10000;jz=-nz*t//10000;s.vx+=jx;s.vz+=jz;s.wx+=jz*5;s.wz-=jx*5;s.on=1;s.rest=0'),when('t>900 and g_mute<=0',calc('loud=t'),'function ultra:prop/noise'))
    # a car runs into it: thrown ahead; the lighter it is the further
    f('prop/ram',calc('f=(ax*g_hx//10000+az*g_hz//10000)*-1;sd=(ax*g_hz//10000-az*g_hx//10000);t=abs(f)-s.r-g_clen;u=abs(sd)-s.r*7//10-g_cwid'),'execute if score #t v matches 0.. run return 0','execute if score #u v matches 0.. run return 0','execute if score #g_av v matches ..200 run return 0',
       calc('rv=(g_vx*g_hx+g_vz*g_hz)//10000-(s.vx*g_hx+s.vz*g_hz)//10000'),when('rv<0 and f>0','return 0'),when('rv>0 and f<0','return 0'),blow(),calc('p=rv*12000//(12000+s.m)*12//10;h=p*1600//(1600+s.m);s.vx+=g_hx*p//10000-g_hz*(sd//6)//10000;s.vz+=g_hz*p//10000+g_hx*(sd//6)//10000;s.vy+=min(abs(h)*28//100,1400);s.wx=clamp(s.wx+g_hz*h//3000,-36000,36000);s.wz=clamp(s.wz-g_hx*h//3000,-36000,36000);s.wy+=sd//2;s.on=1;s.rest=0;t=abs(rv)*(s.m*100//(12000+s.m))//100;g_slow=max(g_slow,t);loud=abs(rv)*2;g_crash=max(g_crash,s.m*abs(rv)//4000)'),when('g_mute<=0','function ultra:prop/noise'))
    # a blow: in reach, in front, at a height it can touch
    f('prop/try',calc('ax=s.px-g_x;az=s.pz-g_z'),'execute if score #ax v matches 40000.. run return 0','execute if score #ax v matches ..-40000 run return 0','execute if score #az v matches 40000.. run return 0','execute if score #az v matches ..-40000 run return 0',calc('f=(ax*g_hx+az*g_hz)//10000-s.r'),
       'execute if score #f v > #g_reach v run return 0',calc('f+=s.r*2;sd=(ax*g_hz-az*g_hx)//10000;t=abs(sd)-s.r;dy=abs(s.py-g_y-9000)-s.b'),'execute if score #f v matches ..0 run return 0','execute if score #t v matches 4500.. run return 0','execute if score #dy v matches 10000.. run return 0',calc('dx=g_hx;dz=g_hz'),'function ultra:prop/struck')
    f('prop/struck',blow(),'function ultra:phys/load','function ultra:phys/frame',calc('p=g_push*220//(160+m);sd=clamp(sd,-4000,4000);jx=dx*p//10000+dz*sd//10000*p//11000;jz=dz*p//10000-dx*sd//10000*p//11000;jy=p*34//100'),
       calc('ext=(abs(r10)*a+abs(r11)*b+abs(r12)*c)//10000;ry=clamp(g_y+g_high-py,-ext,ext)*8//10;l=s.r*7//10;t=sd//2;rx=(-dx*l-dz*t)//10000;rz=(-dz*l+dx*t)//10000'),
       calc(phys.push('x','jx')),calc(phys.push('z','jz')),calc(phys.push('y','jy')),calc('wx=clamp(wx,-36000,36000);wy=clamp(wy,-30000,30000);wz=clamp(wz,-36000,36000);s.on=1;s.rest=0'),'function ultra:phys/save',calc('g_sx=px+rx;g_sy=py+ry;g_sz=pz+rz'),'function ultra:spark',calc('loud=2400;g_mute=0'),'function ultra:prop/noise',
       'tag @s add u.me',f'execute as {NEAR[:-1]},tag=!u.me] run function ultra:prop/above','tag @s remove u.me')
    f('prop/above',calc('ax=abs(s.px-px)-7000;az=abs(s.pz-pz)-7000;t=s.py-py'),when('ax<0 and az<0 and t>1000 and s.on==0',calc('s.on=1;s.rest=0')))
    f('prop/noise',calc('g_mute=2;g_ex=s.px;g_ey=s.py;g_ez=s.pz'),'function ultra:ear',*[l for i,(a,p,b,q) in enumerate(SOUND.values()) for lo,hi,v in((0,1300,.4),(1301,99999,.9)) for l in when(f's.snd=={i} and loud>={lo} and loud<={hi}',f'execute at {EAR} run playsound minecraft:{a} player @a[tag=u.hear] ~ ~ ~ {v} {p}',f'execute at {EAR} run playsound minecraft:{b} player @a[tag=u.hear] ~ ~ ~ {v*.7:.2f} {q}')])
