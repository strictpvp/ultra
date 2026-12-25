"""Several players driven by the one who is there, far apart, in the test world only: what the server has to do for them. crowd.py N [count]; see load.sh
Places 1 to N-1 run as the same player, but at another spot of the town. count: every function also counts how often it runs (top.py)."""
import os,pathlib,re,sys
D=pathlib.Path(__file__).parent/'saves/U/datapacks';F=D/'ultra/data/ultra/function';N=int(sys.argv[1])
AT={k:p for k,p in enumerate([(0,0),(-600,-300),(500,350),(-450,250),(420,-260),(-200,-330),(150,330),(-250,60)]) if 0<k<N}
if os.environ.get('NEAR'):AT={k:(k*1.2-4.8,(3.5,5.5)[k%2]) for k in AT}      # all in one picture instead, before the first player at 0 0
t=F/'slot/tick.mcfunction';s=re.sub(r'@a\[tag=u\.in,scores=\{u\.pl=\d\}','@a[tag=u.in',t.read_text())
for k,(x,z) in AT.items():s,n=re.subn(rf'at @s run function ultra:slot/turn{k}$',f'at @s positioned {x} ~ {z} run function ultra:slot/turn{k}',s,flags=re.M);assert n==1
t.write_text(s);d=D/'ultra/data/bench/function';d.mkdir(parents=True,exist_ok=True);w=lambda n,o:(d/f'{n}.mcfunction').write_text('\n'.join(o)+'\n')
w('go',[f'forceload add {int(x)-110} {int(z)-110} {int(x)+110} {int(z)+110}' for x,z in AT.values()]+[f'scoreboard players set #on__{k} v 1' for k in AT]+[f'scoreboard players set #live v {N}']+[c for k in AT for c in(f'scoreboard players set #slot v {k}','function ultra:slot/to',f'function ultra:s{k}/join')])
w('apart',[c for k,(x,z) in AT.items() for c in(f'scoreboard players set #slot v {k}','function ultra:slot/to',*(f'scoreboard players set #{n} {o} {round(v*10000)}' for o in('v',f'p{k}') for n,v in(('x',x),('cx',x),('ax1',x),('z',z),('cz',z),('az1',z))))])
w('fresh',['kill @e[type=item_display,tag=u.npc]','kill @e[type=item_display,tag=u.car]'])      # everybody again, now round where the places really are
w('zero',['scoreboard players reset * cnt','scoreboard players set #on cnt 1'])
if len(sys.argv)>2:
    for ns,p in(('ultra',F),('map',D/'ultra_map/data/map/function')):
        for f in p.rglob('*.mcfunction'):
            n=ns+':'+str(f.relative_to(p))[:-11]
            if not n.startswith(('map:setup','map:views')):f.write_text(f'scoreboard players add #{n} cnt 1\n'+f.read_text())
    f=F/'load.mcfunction';f.write_text('scoreboard objectives add cnt dummy\n'+f.read_text())
