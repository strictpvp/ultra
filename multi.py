"""Up to eight players in one town. Everybody has a place (score u.pl, 0 to 7), and the whole game runs once a tick for each of them with their own numbers: the
numbers that have to last stand in p0 to p7, see places.py. What belongs to the
town (cars, people, loose things) exists once: u.own says in whose turn it moves. Names that end in __k are the same for everybody and say what place k is doing."""
import re,sounds
from mc import *
SLOTS=8;K=range(SLOTS)
SHARED={'now','every','stir','slot','cur','live','world','dst','dage','dcl','ocn','hour','zero'}      # one of each for the whole town
MINE_=('mine','goal','vend','can','use','going','aimed','far0','far1','w','near','close')                  # marks of which every place has its own
UID=re.compile(r'\b0-0-0-0-(1|4|6|7|1[0-9])\b(?![0-9a-f-])');FARU=re.compile(r'\b0-0-0-([78])-');NBT=re.compile(r'UUID:\[I;0,0,(0,(?:1|4|6|7|1[6-9]|2[0-5])|458752,(?:\d+|\$\(i\))|524288,(?:\d+|\$\(i\)))\]');LIGHT=re.compile(r'brightness:\{block:3,sky:11\}')
TAG=re.compile(r'(tag=!?|add |remove |")u\.('+'|'.join(MINE_)+r')\b');OWN='u.own=SLOT'
def at(k,c):
    """One command as it is for place k."""
    if c.startswith('scoreboard objectives'):return c
    c=UID.sub(rf'{k}-0-0-0-\1',c);c=FARU.sub(rf'{k}-0-0-\1-',c);c=NBT.sub(rf'UUID:[I;{k},0,\1]',c);c=LIGHT.sub(f'brightness:{{block:3,sky:{11-k}}}',c);c=TAG.sub(rf'\1u.\g<2>{k}',c);return c.replace(OWN,f'u.own={k}').replace('PLACE',str(k))
def gate(k,c):
    m='$' if c[0]=='$' else '';c=c[len(m):];q=f'execute if score #slot v matches {k} '
    return m+q+(c[8:] if c.startswith('execute ') else 'run '+c)
each=lambda f:[l for k in K for l in flat(f(k))]
others=lambda f:[l for k in K for l in when(f'slot!={k} and on__{k}==1',*flat(f(k)))]                 # for every other player who is there
AREA=lambda s,m:f'positioned ~-{m} 320 ~-{m} if entity {s[:-1]},dx={2*m},dy=300,dz={2*m}]'          # near the player on the map, whatever the height
FIELDS=dict(px='bx_',py='y',pz='bz_',st='st',dd='dead',ht='heat',ck='celk',cb='celb',wx='vx',wz='vz',rl='roll',cr='crouch')
WHEEL=dict(mx='mx',my='my',mz='mz',hx='hx',hz='hz',vv='vv',hl='hl',hw='hw',pa='pas',ph='ph',pn='pn',vk='vk',he='head',vw='vw_',mvx='mvx',mvz='mvz',pit='pit',ls='ls',bdp='bdp')      # only asked for while st is 1
def setup():
    return [*(f'scoreboard objectives add p{k} dummy' for k in K),'scoreboard objectives add u.pl dummy','scoreboard objectives add u.own dummy',*(f'scoreboard objectives add r.{n} dummy' for n in('sq','pp','lo','ld','ts','tr','th')),
        'scoreboard players add #cur v 0','scoreboard players set #slot v 0',*each(lambda k:[f'scoreboard players set #ready p{k} 0',calc(f'on__{k}=0;hd__{k}=0;ev__{k}=0;hq__{k}=0;bp__{k}=0;ck__{k}=-9;cb__{k}=0;pv__{k}=0;vi__{k}=0;wx__{k}=0;wz__{k}=0;rl__{k}=0;cr__{k}=0')]),calc('world=0;live=0;slot=cur;hel__=1;cph__=0'),'scoreboard players add #vcn__ v 0','tag @a remove u.play','tag @a remove u.in','tag @a remove u.hear']
def functions(fn,S):
    from game import NPC,CAR
    import props
    # ------- places
    heard=['tag @a[tag=u.hear] remove u.hear','execute as @a[tag=u.in] if score @s u.pl = #slot v run tag @s add u.hear'];HALF=((0,range(SLOTS//2)),(1,range(SLOTS//2,SLOTS)))
    for h,ks in HALF:
        fn(f'slot/from{h}',*[when(f'cur=={k}',f'function ultra:slot/save{k}') for k in ks]);fn(f'slot/into{h}',*[when(f'slot=={k}',f'function ultra:slot/load{k}') for k in ks])
    fn('slot/keep',when(f'cur<{SLOTS//2}','return run function ultra:slot/from0'),'function ultra:slot/from1')
    fn('slot/to',when('cur==slot','return 0'),'function ultra:slot/keep',when(f'slot<{SLOTS//2}','function ultra:slot/into0'),when(f'slot>={SLOTS//2}','function ultra:slot/into1'),calc('cur=slot'),*heard)
    for k in K:fn(f'slot/to{k}','function ultra:slot/keep',f'function ultra:slot/load{k}',calc(f'cur={k}'),*heard)
    # who has left is only looked for when the number of players is another one, and once a second
    fn('slot/tick','execute store result score #in__ v if entity @a[tag=u.in]',when('in__!=live or every==7','function ultra:slot/count'),when('hel__==1 and every==7','execute unless entity @e[type=item_display,tag=u.heli] run scoreboard players set #hel__ v 0'),
        'execute as @a[gamemode=adventure,tag=!u.in] run function ultra:slot/enter',calc('live='+'+'.join(f'on__{k}' for k in K)),
        *each(lambda k:when(f'on__{k}==1',f'execute as @a[tag=u.in,scores={{u.pl={k}}},limit=1] at @s run function ultra:slot/turn{k}')))
    fn('slot/count',*each(lambda k:[f'execute store result score #q__{k} v if entity @a[tag=u.in,scores={{u.pl={k}}}]',when(f'on__{k}==1 and q__{k}==0',calc(f'on__{k}=0;slot={k}'),'function ultra:slot/to','function ultra:slot/free')]))
    fn('slot/enter',calc('q__=-1'),*[l for k in reversed(K) for l in when(f'on__{k}==0',calc(f'q__={k}'))],*each(lambda k:when(f'on__{k}==0',f'execute if score @s u.pl matches {k} run scoreboard players set #q__ v {k}')),
        when('q__<0','title @s actionbar "자리가 없습니다 (최대 '+str(SLOTS)+'명)"','return 0'),calc('slot=q__'),'scoreboard players operation @s u.pl = #slot v','tag @s add u.in',*each(lambda k:when(f'slot=={k}',calc(f'on__{k}=1;hd__{k}=0;ev__{k}=0;hq__{k}=0;bp__{k}=0;ck__{k}=-9'))),'function ultra:slot/to','tag @a[tag=u.hear] remove u.hear','tag @s add u.hear','function ultra:join')
    for k in K:
        fn(f'slot/turn{k}',calc(f'slot={k}'),when(f'cur!={k}',f'function ultra:slot/to{k}'),f'execute if score @s u.dc matches 1.. if entity @e[type=player,scores={{u.pl={k},u.dc=1..}}] run function ultra:died','execute if entity @s[tag=u.play,gamemode=!adventure] run function ultra:plain','execute if entity @s[tag=u.free] run function ultra:roam',
            'execute if entity @s[tag=!u.play,tag=!u.free,gamemode=adventure] run function ultra:join','execute if entity @s[tag=u.play] run function ultra:play',calc(';'.join(f'{a}__{k}={b}' for a,b in FIELDS.items())),when('st==1',calc(';'.join(f'{a}__{k}={b}' for a,b in WHEEL.items()))),when('ready!=1',calc(f'st__{k}=9;ck__{k}=-9')))
    # somebody has left: what only they needed goes, their cars and people pass to whoever is nearest
    mine='0-0-0-0-{}';own=['kill '+mine.format(x) for x in('1','4','6','7',*(f'{0x10+i:x}' for i in range(10)))]+['kill @e[type=item_display,tag=u.far0]','kill @e[type=item_display,tag=u.far1]']
    fn('slot/own',*own,'execute as @e[type=item_display,tag=u.mine] run kill @s','kill @e[type=item_display,tag=u.going]')
    fn('slot/free',calc('ready=0'),*each(lambda k:when(f'slot=={k}',calc(f'ck__{k}=-9;st__{k}=9'))),calc('live='+'+'.join(f'on__{k}' for k in K)),when('live==0',calc('world=0'),'return 0'),'function ultra:slot/own','function ultra:slot/leave',f'execute as {CAR} if score @s u.own = #slot v run function ultra:slot/pass',f'execute as {NPC} if score @s u.own = #slot v run function ultra:slot/pass','execute as @e[type=item_display,tag=u.heli] if score @s u.own = #slot v run function ultra:heli/gone')
    fn('slot/leave',*[l for n in('sq','pp','lo','ld') for l in when(f'{n}i>-90',calc(f'wi_={n}i;wj_={n}j'),f'function ultra:see/{n}_x',calc(f'{n}i=-99'))],'function ultra:cell/off','function ultra:cell/sweep','function ultra:force/off')
    fn('slot/pass','execute if entity @s[tag=u.pol] run return run function ultra:car/gone','execute if entity @s[tag=u.npc,scores={u.nj=3}] run return run function ultra:npc/gone','function ultra:slot/nearest')
    # who is nearest to @s? ex ez a place: nd how far the nearest player is, nj_ which
    fn('slot/near',calc('nd=99999999;nj_=slot'),*each(lambda k:when(f'on__{k}==1',calc(f'nq=max(abs(ex-px__{k}),abs(ez-pz__{k}))'),when('nq<nd',calc(f'nd=nq;nj_={k}')))))
    fn('slot/nearest',calc('ex=s.nx;ez=s.nz'),'function ultra:slot/near',calc('s.own=nj_'))
    # ------- what the others have done to this player since the last turn: hd health taken, hv the push, hk 1 when it was a car, bp the bump of another car, ev something loud at ex ey ez, hq more to answer for
    fn('slot/inbox',*each(lambda k:when(f'slot=={k}',calc(f't=hd__{k}+bp__{k}+ev__{k}+hq__{k}'))),when('t==0','return 0'),*each(lambda k:when(f'slot=={k}',calc(f'ih=hd__{k};ivx=hvx__{k};ivy=hvy__{k};ivz=hvz__{k};ik=hk__{k};ib=bp__{k};ibx=bpx__{k};ibz=bpz__{k};iev=ev__{k};evx=evx__{k};evy=evy__{k};evz=evz__{k};iq=hq__{k};hd__{k}=0;bp__{k}=0;ev__{k}=0;hq__{k}=0'))),
        when('iq>0',calc('t=max(heat,135);heat=min(heat+iq,t)')),when('ib==1 and st==1',calc('mvx+=ibx;mvz+=ibz;vv+=(ibx*hx+ibz*hz)//10000;mute=max(mute,6)')),when('iev>0','function ultra:slot/heard'),
        when('ih<=0 or dead==1','return 0'),when('ik==1','execute if score #safe v matches 1.. run return 0',calc('safe=60')),calc('hurt=ih;hut_=st'),when('ivy>0',calc('pvx=ivx;pvz=ivz;pvy=ivy')),'function ultra:game/hurt',when('ivy<=0 and st==0',calc('vx+=ivx;vz+=ivz')),when('ivy>0 and st!=1','execute unless score #st v matches 2 run function ultra:fall/go'))
    say=lambda s,v=1.,p=1.:sounds.play(s,props.EAR,v,p,'neutral').replace('@a[tag=u.hear]','@s')
    fn('slot/heard',calc('ex=evx;ey=evy;ez=evz'),'function ultra:ear',when('iev==1',say('bang',1.,1.17),say('crack'),say('tail',1.,1.4)),when('iev==2',say('bang',1.,.94),say('crack',1.,.8),say('tail',1.,1.2)),when('iev==4 or iev==7',calc('sx=evx;sy=evy;sz=evz;fxk=4'),when('iev==7',calc('fxk=3')),calc('t=max(abs(sx-x),abs(sz-z))'),when('t<1500000','function ultra:spark'),calc('fxk=0'),say('crash'),when('iev==4',say('shards'))),
        when('iev==3',calc('sx=evx;sy=evy;sz=evz;fxk=7;bmt=40;alarm=60'),'function ultra:spark',calc('fxk=0'),*[say(k,v) for k,v in sounds.BOOM]),
        # a shot: the flash and the way of the bullet are seen by whoever it was meant for
        when('iev==5 or iev==6',calc('sx=evx;sy=evy;sz=evz;fht=iev-5'),'function ultra:foe',say('bang'),say('crack'),say('tail',1.,1.3)))
    fn('slot/loud',*others(lambda k:calc(f'ev__{k}=evk;evx__{k}=sx;evy__{k}=sy;evz__{k}=sz')))      # evk at sx sy sz, for everybody else
    # ------- one player against the other. hurting somebody who is not wanted counts like hurting anybody else, see game/crime
    def give(k,h,x,z,y,car=0):return [calc(f'hd__{k}+={h};hvx__{k}={x};hvz__{k}={z};hvy__{k}={y};hk__{k}={car};regen=max(regen,130)'),when(f'ht__{k}<=0',calc('rph=max(rph,min(rph+4,45));rpc=max(rpc,45);wcr=1'))]
    hit=lambda:calc('hitm=max(now%256,1);hmt=10;fxk=1')
    # Whoever shoots sees the others where they were one to four ticks ago (the way there and back, and the gliding of the picture): the body is looked for all along that piece of its way. top: how high it reaches just now
    near=lambda k:calc(f'ax=(px__{k}-wx__{k}-rx)//10;az=(pz__{k}-wz__{k}-rz)//10;l2=(dx_*dx_+dz_*dz_)//10000;along=(ax*(dx_//10)+az*(dz_//10))//100*1000//max(l2//10,1);p0=(ax//4*dz_-az//4*dx_)//250;p1=p0-(wx__{k}*3//100*(dz_//10)-wz__{k}*3//100*(dx_//10))//10;off=min(abs(p0),abs(p1));hy=ry+dy_*(along//100)//100-py__{k}')+when('p0<0 and p1>0',calc('off=0'))+when('p0>0 and p1<0',calc('off=0'))+calc(f'top=18600-cr__{k}*42//100')+when(f'rl__{k}>0',calc('top=9500'))+calc('hhd=top-4800;hlg=top*37//100')+when(f'rl__{k}>0',calc('hhd=top;hlg=0'))
    fn('pvp/gun',calc('evk=2;sx=rx;sy=ry;sz=rz'),when('wpn==0',calc('evk=1')),'function ultra:slot/loud',*others(lambda k:when(f'dd__{k}==0 and st__{k}<4',near(k),when('along>0 and along<rt and off<26000 and hy>-15000 and hy<34000',when(f'ev__{k}!=6',calc(f'ev__{k}=5'))),when('along>0 and along<rt and off<3400 and hy>=0 and hy<top',calc(f'rt=along;tgt=6;tgk={k};hdm=1'),when('hy>hhd',calc('hdm=2')),when('gun==3 and hy<=hhd',when('hy<hlg or off>2300',calc('hdm=3')))))))
    # how much each weapon does to a player: guns.py; twice that to the head
    fn('pvp/shot',when('hdm<3',calc('dmg=pvd*hdm')),when('hdm==3',calc('dmg=25')),hit(),*each(lambda k:when(f'tgk=={k}',calc(f'ev__{k}=6'),give(k,'dmg','dx_*350//10000','dz_*350//10000',0))),S('entity.arrow.hit_player',.18,1.6))
    fn('pvp/blow',*others(lambda k:when(f'dd__{k}==0 and st__{k}!=1 and st__{k}<4',calc(f'ax=px__{k}-wx__{k}*2-x;az=pz__{k}-wz__{k}*2-z;f=(ax*hx+az*hz)//10000;sd=abs(ax*hz-az*hx)//10000;dy=abs(py__{k}-y)'),when('dy<14000 and f>=0 and f<=15500 and sd<6000',calc('pow=900;lift=0;dmg=9'),when('combo==4',calc('pow=2300;lift=1300;dmg=18')),
        hit(),calc(f'sx=px__{k}-hx*20//100;sz=pz__{k}-hz*20//100;sy=py__{k}+13000'),'function ultra:spark',S('entity.player.attack.strong',.8,.95),give(k,'dmg','hx*pow//10000','hz*pow//10000','lift')))))
    fn('pvp/boom',calc('evk=3'),'function ultra:slot/loud',*others(lambda k:when(f'dd__{k}==0 and st__{k}<4',calc(f'ax=px__{k}-sx;az=pz__{k}-sz;d=max(abs(ax),abs(az))+min(abs(ax),abs(az))*4//10;dy=abs(py__{k}-sy)'),when('d<85000 and dy<50000',calc('d=max(d,1);t=85000-d;q=8+t//1100;ox_=ax*(t//30)//d;oz_=az*(t//30)//d;p=1200+t//45'),give(k,'q','ox_','oz_','p')))))
    # at the wheel: over whoever stands in the way, and against the cars of the others
    fn('pvp/drive',*others(lambda k:[when(f'dd__{k}==0 and st__{k}!=1 and st__{k}<4',calc(f'px=px__{k}-mx;pz=pz__{k}-mz;dy=abs(py__{k}-my);f=abs(px*hx+pz*hz)//10000-hl-2000;t=abs(px*hz-pz*hx)//10000-hw-2000;av=abs(vv)'),when('f<0 and t<0 and dy<16000 and av>900',calc('q=min(10+av//160,60);vv=vv*94//100;fxk=3'),when('mute<=0',calc(f'mute=10;sx=px__{k};sy=py__{k}+8000;sz=pz__{k}'),'function ultra:spark',S('ultra:crash',.9),calc('evk=7'),'function ultra:slot/loud'),calc('p=1400+av//6;ox_=mvx*105//100;oz_=mvz*105//100'),give(k,'q','ox_','oz_','p',1))),
        when(f'st__{k}==1 and pa__{k}==0',calc(f'ax=abs(mx__{k}-mx);az=abs(mz__{k}-mz);dy=abs(my__{k}-my)'),when('ax<90000 and az<90000 and dy<25000',calc(f'qx_=mx__{k};qz_=mz__{k};ux_=hx__{k};uz_=hz__{k};bl_=hl__{k};bw_=hw__{k}'),'function ultra:veh/box','execute unless score #gox v matches 0 run scoreboard players set #gsum v 1','execute unless score #goz v matches 0 run scoreboard players set #gsum v 1',
            when('gsum==1',calc(f'gsum=0;t=(ux_*nx_+uz_*nz_)//10000*vv__{k}//10000;rel=max(t-vn,0);q=rel*50//100'),'function ultra:veh/push',calc(f'mvx+=nx_*q//10000;mvz+=nz_*q//10000;vv+=hn*q//10000;bp__{k}=1;bpx__{k}=-nx_*q//10000;bpz__{k}=-nz_*q//10000'),
                when('rel>1800 and mute<=0',calc('mute=10;fxk=4;sx=mx-nx_*hw//10000;sz=mz-nz_*hw//10000;sy=y+7000;evk=4'),'function ultra:spark','function ultra:slot/loud',S('ultra:crash',1.),S('ultra:shards',.6),when('rel>7000',calc('hurt=(rel-5000)//320;q=hurt'),give(k,'q',0,0,0),'function ultra:game/hurt')))))]))
    # ------- cars and people of the others, as far as they concern this player
    fn('car/other_',calc('ax=x-s.nx;az=z-s.nz;d=max(abs(ax),abs(az));dy=abs(y-s.ny)'),'execute if score #d v matches 130000.. run return 0',when('dy<25000',calc('ux_=(s.bx-s.ax)//4;uz_=(s.bz-s.az)//4;f=(ax*(ux_//10)+az*(uz_//10))//1000;sd=abs((ax*(uz_//10)-az*(ux_//10))//1000)'),'function ultra:car/near'))
    fn('car/others',calc('lqa=look_+w_+20000;lqb=-lqa'),*others(lambda k:when(f'st__{k}<4',calc(f'ex=px__{k}-s.nx;ez=pz__{k}-s.nz'),when('ex<lqa and ex>lqb and ez<lqa and ez>lqb',calc(f'sd=abs((ex*(uz_//10)-ez*(ux_//10))//1000);dy_=abs(py__{k}-s.ny);l=(ex*(ux_//10)+ez*(uz_//10))//1000'),when('l>0 and l<look_ and sd<w_ and dy_<25000',calc('goal=0;wall_=1'))))))
    fn('npc/other_',when('s.ns==7','return 0'),calc('t=(now+s.nk)%2'),when('t==1','return 0'),calc('ax=x-s.nx;az=z-s.nz;d_x=abs(ax);d_z=abs(az);d=max(d_x,d_z);d_x=min(d_x,d_z);d+=d_x*4//10'),when('d<30000 and dead==0','function ultra:npc/near'),when('wide_==1','function ultra:npc/wary'))
