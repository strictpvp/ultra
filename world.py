"""The world on the server: ground heights, solids by zone, and the pieces that are summoned round the player and taken away behind.
Units 0.1 mm. A place is first moved into the frame of the baked town (ox, oy, oz are what a tile adds), outside that frame is the world itself."""
import re
import numpy as np
from mc import *
import mc,phys,town,fountain,multi,afar
T=town.T;U=lambda v:round(v*10000);X0,Z0=-12800000,-9600000;TILE=640000;SQ=160000
PN=town.PN;HULL=town.HULL;KIND=town.KIND;Y=-90                                       # displays stand this deep, with boxes that reach up to the real eye
BIG='{width:22f,height:130f'
near=lambda r2:[(i,j) for i in range(-10,11) for j in range(-10,11) if i*i+j*j<=r2]
W_=('sq','pp','lo','ld','ts','tr','th')
SEE,ROOM,LOOSE,LAND,PEOPLE=near(85),near(14),near(14),near(8),near(7)                                 # squares of 16 m; land and road pieces in tiles of 64 m
def display(tags,item,pos,rot=None,box=(22,540),tint=None,y=0,extra='',deep=Y,sight_=16,mark=True):
    """Summon command of a still display: pos is the place in the town, the entity itself stands far below it."""
    x,yy,z=pos;return f'summon item_display {x:.3f} {deep} {z:.3f} {{Tags:["ultra","{tags}"],width:{box[0]}f,height:{box[1]}f,view_range:{sight_}f,item:{{id:"minecraft:stone",count:1,components:{{"minecraft:item_model":"ultra:{item}"{MARK if mark else ""}}}}},transformation:{{translation:[0f,{yy-deep:.4f}f,0f],left_rotation:[0f,0f,0f,1f],scale:[1f,1f,1f],right_rotation:[0f,0f,0f,1f]}}{extra}}}'
def xz(v):return f'{v+(.0002 if round(v,3)%1==0 else 0):.4f}'      # whole numbers lose their .0 inside a macro and then mean the middle of a block
def ints(a):return '[I;'+','.join(map(str,a))+']'
def arrays():
    """Commands that load the ground: road level, how far the grass lies under it, and which 2 m cells are paved."""
    q=lambda a:np.round(np.clip(np.round((a+32)*256),0,65535)*10000/256-320000).astype(int);h=q(T.H);d=np.round(np.clip(np.round(T.DROP*255),0,255)/255*10000).astype(int)
    gx,gz=np.meshgrid(T.X0+2*np.arange(1280)+1,T.Z0+2*np.arange(960)+1);m=np.zeros(gx.shape,bool)
    for P,w in[(T.RING,14.8)]+[(P,7.) for _,P in T.ROAD]+[(P,7.) for P in T.AROUND]:
        for p in P.p[::2]:i,j=int((p[0]-T.X0)//2),int((p[1]-T.Z0)//2);k=int(w//2)+3;s=(slice(max(j-k,0),j+k),slice(max(i-k,0),i+k));m[s]|=np.hypot(gx[s]-p[0],gz[s]-p[1])<np.hypot(w,4.)*.99
    a=T.PADS[0]
    for b in[(a[0],T.RZ,a[2],a[3])]+T.STATIONS:m|=(gx>b[0])&(gx<b[2])&(gz>b[1])&(gz<b[3])
    for x0,z0,x1,z1,_ in T.RECT:m|=(gx>x0-T.OFFSET)&(gx<x1+T.OFFSET)&(gz>z0-T.OFFSET)&(gz<z1+T.OFFSET)
    b=(m.reshape(960,80,16)*(1<<np.arange(16))).sum(-1);o=['data modify storage ultra:land h set value []','data modify storage ultra:land d set value []','data modify storage ultra:land r set value []']
    return o+[f'data modify storage ultra:land {n} append value {ints(r)}' for n,a in(('h',h),('d',d),('r',b)) for r in a]
def pieces():
    """Middle of every piece and how wide the box is that the game checks before it leaves it out (the camera hangs up to 5.5 m behind the eye)."""
    n=len(sight.OWN);lo=np.full((n,3),1e9);hi=-lo;np.minimum.at(lo,sight.PIECE,town.P0.min(1));np.maximum.at(hi,sight.PIECE,town.P0.max(1));mid=(lo+hi)/2;mid[:,1]=town.CEN[sight.OWN,1];out=sight.OWN<144;c=town.CEN[sight.OWN[out]]
    mid[out]=np.stack([np.clip(mid[out,0],c[:,0]-7.5,c[:,0]+7.5),mid[out,1],np.clip(mid[out,2],c[:,2]-7.5,c[:,2]+7.5)],1)      # always inside its square: the shader tells the square from it, and near and far take turns by squares
    return mid,np.ceil(2*np.maximum(hi-mid,mid-lo)[:,[0,2]].max(1)+11.5)
MARK=',"minecraft:enchantment_glint_override":true'       # the lighter pipeline of the town, see GLINT in item_v.glsl
VIEWS={}                                                                        # filled in by pack.py
def fars(fn,V):
    """V: afar.lists(). Two numbers for every square: what goes round with the eye, then the blocks of the far town with the parts of them that can be seen (block*1024 + bits)."""
    n=len(afar.BLOCK);far=10**6;c=lambda k:round(k*100);way=[(round(far*np.cos(t)),round(far*np.sin(t))) for t in(np.arange(afar.WAYS)+.5)*2*np.pi/afar.WAYS]
    L=[f'[I;{c(m[0])},{c(m[2])},{c(w)},{int(l)}]' for m,w,l in afar.BLOCK]+[f'[I;{c(x/100)},{c(z/100)},{far*5//4},0]' for x,z in way]
    full=lambda lite:[(1<<len(afar.RINGS)-1),*[i*1024+(1<<len(q))-1 for i,q in enumerate(afar.PARTS)],*[(n+k)*1024+(1<<len(afar.SEA))-1 for k in range(afar.WAYS)]]
    key=lambda k,b:'cuvw'[b]+(f't{k-10**6}' if k>=10**6 else str(k))
    fn('fars','data modify storage ultra:see f set value {}','data modify storage ultra:see g set value {}',f'data modify storage ultra:see fb set value [{",".join(L)}]',f'data modify storage ultra:see fa set value {ints(full(0))}','data modify storage ultra:see fl set value ['+','.join('['+','.join(f'{m>>i&1}b' for i in range(afar.BITS))+']' for m in range(1<<afar.BITS))+']',
       *[f'data modify storage ultra:see {"fg"[l]}.{key(k,b)} set value {ints([r&(9 if l else 15),*(q[:,0]*1024+q[:,1]).tolist()])}' for (k,b,l),(r,q) in V.items()])      # the light picture has the first ring of grass only
def far(fn):
    # Drawn at the right place whatever the entity does; the entity only tells the game in which direction the block lies. Drawing it closer and smaller by the same factor covers the same part of the view.
    # What is added last is drawn last, and what is hidden behind the houses then costs little: so a second set is put there with every new square, and the first one goes a moment later, when the new one is on screen.
    HERE='0-0-0-0-6';num=lambda k,v,t='int 1':f'execute store result storage ultra:g {k} {t} run scoreboard players get #{v} v'
    for b in(0,1):
        one=lambda i,m,w,more,at='~ ~ ~':f'$summon item_display {at} {{UUID:[I;0,0,{(7+b)<<16},{i}],Tags:["ultra","u.far{b}"],width:{w}f,height:900f,view_range:16f,brightness:{{block:3,sky:11}},item:{{id:"minecraft:stone",count:1,components:{{"minecraft:item_model":"ultra:{m}",{more}"minecraft:custom_model_data":{{flags:$(f)}}}}}}}}'
        fn(f'far/ring{b}',one(4095,'round','400',''));fn(f'far/put{b}',one('$(i)','far$(i)','$(w)','"minecraft:enchantment_glint_override":$(q),','$(x) ~ $(z)'))
    fn('far/new',calc('fk=1;fp_=1;fsid=0'),'kill @e[type=item_display,tag=u.far0]','kill @e[type=item_display,tag=u.far1]')
    fn('far/last',when('fk>0',calc('fp_=1'),'return 0'),calc('fp_=0'),when('celk==-2','return 0'),calc('fk=3;fsid=1-fsid;cx_=x//100;cz_=z//100;fcx=cx_;fcz=cz_'),'data modify storage ultra:g f set value [I;]',
       when('celk>=0',calc(f'kt_=celk//480*30+celk%120//4;cx_=celk//120*{SQ//100}+{SQ//200+X0//100};cz_=celk%120*{SQ//100}+{SQ//200+Z0//100}'),num('k','celk'),num('t','kt_'),'data modify storage ultra:g v set value "f"',when('lite==1','data modify storage ultra:g v set value "g"'),'data modify storage ultra:g b set value "c"',*[when(f'celb=={i+1}',f'data modify storage ultra:g b set value "{c}"') for i,c in enumerate('uvw')],'function ultra:far/find with storage ultra:g'),
       'execute unless data storage ultra:g f[0] run data modify storage ultra:g f set from storage ultra:see fa',f'execute at {HERE} run function ultra:far/set')
    fn('far/find','$data modify storage ultra:g f set from storage ultra:see $(v).$(b)$(k)','execute unless data storage ultra:g f[0] run function ultra:far/tile with storage ultra:g');fn('far/tile','$data modify storage ultra:g f set from storage ultra:see $(v).$(b)t$(t)')
    put=lambda n:[when(f'fsid=={b}',f'function ultra:far/{n}{b} with storage ultra:g c') for b in(0,1)]
    fn('far/set','execute store result score #m_ v run data get storage ultra:g f[0]','data remove storage ultra:g f[0]','data modify storage ultra:g c set value {}',when('m_>0',num('m','m_'),'function ultra:far/bits with storage ultra:g',put('ring')),'function ultra:far/next')
    fn('far/bits','$data modify storage ultra:g c.f set from storage ultra:see fl[$(m)]');fn('far/what','$data modify storage ultra:g o set from storage ultra:see fb[$(i)]','$data modify storage ultra:g c.f set from storage ultra:see fl[$(m)]','$data modify storage ultra:g c.i set value $(i)')
    # Its middle, drawn in to 80 m from the middle of the square; as wide as it looks from there, and wider by what the player can be off the middle and the camera behind the player
    fn('far/next','execute unless data storage ultra:g f[0] run return 0','execute store result score #i_ v run data get storage ultra:g f[0]','data remove storage ultra:g f[0]',calc('m_=i_%1024;i_=i_//1024'),num('i','i_'),num('m','m_'),'function ultra:far/what with storage ultra:g',*[f'execute store result score #{v} v run data get storage ultra:g o[{i}]' for i,v in enumerate(('dx','dz','w_','q_'))],
       calc('dx-=cx_;dz-=cz_;d=max(abs(dx),abs(dz));kf_=1000'),when('d>8000',calc('kf_=8000000//d')),calc('dx=cx_+dx*kf_//1000;dz=cz_+dz*kf_//1000;w_=w_*(kf_+1)//1000+1800-kf_*4//10'),num('c.x','dx','double 0.01'),num('c.z','dz','double 0.01'),num('c.w','w_','float 0.01'),'data modify storage ultra:g c.q set value false',when('q_==1','data modify storage ultra:g c.q set value true'),put('put'),'function ultra:far/next')
    fn('far/go',when('fk>0',calc('fk-=1'),when('fk==0',when('fsid==0','kill @e[type=item_display,tag=u.far1]'),when('fsid==1','kill @e[type=item_display,tag=u.far0]'),when('fp_==1','function ultra:far/last'))))
def functions(fn):
    # --- ground: in #gx #gz, out #gh (road level) and #gl (surface to stand on), #pave
    fn('ground',calc(f'u_=clamp(gx-({X0}),0,25599000);w_=clamp(gz-({Z0}),0,19199000);i_=u_//80000;j_=w_//80000;u_%=80000;w_%=80000;i2=i_+1;j2=j_+1;a_=(gx-({X0}))//20000;b_=clamp((gz-({Z0}))//20000,0,959);k_=clamp(a_//16,0,79);a_%=16'),
       [f'execute store result storage ultra:g {n} int 1 run scoreboard players get #{s} v' for n,s in zip('ijIJkbm',('i_','j_','i2','j2','k_','b_','a_'))],'function ultra:ground_ with storage ultra:g',
       calc('t=h0+(h1-h0)//8*(u_//100)//100;s_=h2+(h3-h2)//8*(u_//100)//100;gh=t+(s_-t)//8*(w_//100)//100;t=d0+(d1-d0)*(u_//100)//800;s_=d2+(d3-d2)*(u_//100)//800;gl=gh-t-(s_-t)*(w_//100)//800'),
       *[l for k in(8,4,2,1) for l in(when(f'a_>={k}',calc(f'pave=pave//{1<<k}')),calc(f'a_%={k}') if k>1 else [])],calc('pave%=2'),when('pave==1',calc('gl=gh')))
    fn('ground_',*[f'$execute store result score #{n}{q} v run data get storage ultra:land {n}[$({b})][$({a})]' for n in'hd' for q,(a,b) in enumerate((('i','j'),('I','j'),('i','J'),('I','J')))],'$execute store result score #pave v run data get storage ultra:land r[$(b)][$(k)]')
    # the same for whoever needs only gh: the camera
    fn('ground/h',calc(f'u_=clamp(gx-({X0}),0,25599000);w_=clamp(gz-({Z0}),0,19199000);i_=u_//80000;j_=w_//80000;u_%=80000;w_%=80000;i2=i_+1;j2=j_+1'),[f'execute store result storage ultra:g {n} int 1 run scoreboard players get #{s} v' for n,s in zip('ijIJ',('i_','j_','i2','j2'))],'function ultra:ground/h_ with storage ultra:g',calc('t=h0+(h1-h0)//8*(u_//100)//100;s_=h2+(h3-h2)//8*(u_//100)//100;gh=t+(s_-t)//8*(w_//100)//100'))
    fn('ground/h_',*[f'$execute store result score #h{q} v run data get storage ultra:land h[$({b})][$({a})]' for q,(a,b) in enumerate((('i','j'),('I','j'),('i','J'),('I','J')))])
    # --- which tile, which zone: in #gx #gz, out ox oy oz, town 1/0, bx bz (place in the frame), and the solids are run through
    fn('frame',f'execute unless score #gx v matches {X0}..{-X0-1} run return run function ultra:open',f'execute unless score #gz v matches {Z0}..{-Z0-1} run return run function ultra:open',calc(f'tn=(gx-({X0}))//{TILE}*30+(gz-({Z0}))//{TILE};ox=0;oy=0;oz=0;town=0'),'execute store result storage ultra:g t int 1 run scoreboard players get #tn v','function ultra:tile_ with storage ultra:g')
    fn('open',calc('tn=-1;ox=0;oy=0;oz=0;town=0'),'data modify storage ultra:g t set value -1')             # out at sea
    fn('tile_','$function ultra:tile/$(t)')
    for (i,j),(k,s,lv,sh) in T.TILES.items():d=town.shift((i,j));fn(f'tile/{i*30+j}',calc(f'ox={U(d[0])};oy={U(lv)};oz={U(d[2])};town=1'))
    # solids: #by feet in the frame, #rr radius, #who 0 walker, 1 loose body, 2 line of sight
    fn('solids','function ultra:frame',calc('bx=gx-ox;bz=gz-oz'),when('town==1',calc(f'zn=(bx+1440000)//{SQ}*8+(bz+640000)//{SQ}'),'execute store result storage ultra:g z int 1 run scoreboard players get #zn v','function ultra:zone_ with storage ultra:g'),
       calc('bx=gx;bz=gz;by+=oy;oy=0;ox=0;oz=0'),'function ultra:outer_ with storage ultra:g')
    fn('zone_','$function ultra:z/$(z)');fn('outer_','$function ultra:o/$(t)')
    M=1.15;n=0
    def zone(name,B,x0,z0,w,first):
        l=[];up=[]                                                                # what hangs high is asked for only by those who are up there, and by lines of sight
        for i,b in B:
            if b[0]<x0+w+M and b[2]>x0-M and b[1]<z0+w+M and b[3]>z0-M:(up if w==16 and b[4]>5.5 else l).append(f'execute if score #bx v matches {U(b[0]-M)}..{U(b[2]+M)} if score #bz v matches {U(b[1]-M)}..{U(b[3]+M)} run function ultra:b/{first+i}')
        if up:fn(name+'_',up);l+=[f'execute if score #who v matches ..1 if score #by v matches 36500.. run function ultra:{name}_',f'execute if score #who v matches 2 run function ultra:{name}_']
        if l:fn(name,l)
        return len(l)
    panes,PANE=town.panes();I=list(enumerate(town.BOXES));O=list(enumerate(town.OUTER));k=0
    for a in range(18):
        for b in range(8):k=max(k,zone(f'z/{a*8+b}',I,-144+16*a,-64+16*b,16,0))
    x=np.array([(b[0],b[1],b[2],b[3]) for _,b in O])
    for a in range(40):
        for b in range(30):
            x0,z0=T.X0+64*a,T.Z0+64*b;q=np.nonzero((x[:,0]<x0+64+M)&(x[:,2]>x0-M)&(x[:,1]<z0+64+M)&(x[:,3]>z0-M))[0]
            if len(q):k=max(k,zone(f'o/{a*30+b}',[O[i] for i in q],x0,z0,64,len(I)))
    # those outside the city are seldom looked at: their six numbers stand in one command, that is a third of the memory
    for i,b in O:fn(f'b/{len(I)+i}','data modify storage ultra:g bx set value [I;'+','.join(str(U(b[j])) for j in(0,2,1,3,4,5))+']','function ultra:box_')
    fn('box_',*[f'execute store result score #k{j} v run data get storage ultra:g bx[{j}]' for j in range(6)],'function ultra:box')
    for i,b in I:
        if i not in PANE:fn(f'b/{i}','data modify storage ultra:g bx set value [I;'+','.join(str(U(b[j])) for j in(0,2,1,3,4,5))+']','function ultra:box_');continue      # two commands instead of seven, for ten thousand boxes
        fn(f'b/{i}',[f'scoreboard players set #k{j} v {U(v)}' for j,v in enumerate((b[0],b[2],b[1],b[3],b[4],b[5]))],*([f'execute if score #who v matches 2 run return run function ultra:gl/{i}'] if i in PANE else []),'function ultra:box')
    for i,l in PANE.items():fn(f'gl/{i}',calc(f'pzz={U(panes[l[0]][4])}'),'function ultra:ray/glass',*[when(f'bx_i>={U(x0)} and bx_i<={U(x1)} and by_i>={U(y0)} and by_i<={U(y1)}',calc(f'pno={j}')) for j in l for x0,x1,y0,y1,_ in[panes[j]]],'function ultra:ray/pane')
    for j,(x0,x1,y0,y1,z) in enumerate(panes):fn(f'glass/p{j}',calc(f'pcx={U((x0+x1)/2)};pcy={U((y0+y1)/2)};pcz={U(z)};phw={U((x1-x0)/2)};phh={U((y1-y0)/2)}'))
    fn('box','execute if score #who v matches 0 run return run function ultra:push','execute if score #who v matches 2 run return run function ultra:ray/box','function ultra:phys/near')
    print('solids',len(I)+len(O),'most in a zone',k)
    # a walker: stands on what is low enough, is pushed out of the rest by the shortest way
    fn('push',calc('t=k5-4000'),'execute if score #by v >= #t v run return run function ultra:stand',calc('t=k4-18000'),'execute if score #by v < #t v if score #flg v matches 1 run return run function ultra:over','execute if score #by v < #t v run return 0',*[l for i,c in enumerate(('bx-k0+rr','k1+rr-bx','bz-k2+rr','k3+rr-bz')) for l in(calc(f'p{i}={c}'),f'execute if score #p{i} v matches ..0 run return 0')],calc('m=min(p0,p1,p2,p3)'),calc('hits+=1;t=k5+oy;lt=max(lt,t)'),
       'execute if score #m v = #p0 v run return run scoreboard players operation #bx v -= #p0 v','execute if score #m v = #p1 v run return run scoreboard players operation #bx v += #p1 v','execute if score #m v = #p2 v run return run scoreboard players operation #bz v -= #p2 v','scoreboard players operation #bz v += #p3 v')
    # something overhead: whoever flies goes no higher than ceil_
    fn('over',calc('p0=bx-k0+rr;p1=k1+rr-bx;p2=bz-k2+rr;p3=k3+rr-bz;m=min(p0,p1,p2,p3)'),when('m>0',calc('t+=oy-50;ceil_=min(ceil_,t)')))
    fn('stand',calc('t=k5+oy;p0=bx-k0+1300;p1=k1+1300-bx;p2=bz-k2+1300;p3=k3+1300-bz;m=min(p0,p1,p2,p3)'),when('m>0 and t>gl',calc('gl=t')))
    # the whole step for one walker: in gx gz gy rr, out the same and gl gh
    fn('walls',calc('ceil_=99999999;by=gy;hits=0;who=0;lt=-9999999'),'function ultra:frame',when('town==1','function ultra:ground/h'),when('town==0','function ultra:ground'),calc('bx=gx-ox;bz=gz-oz;by=gy-oy'),when('town==1',calc(f'gl=oy;zn=(bx+1440000)//{SQ}*8+(bz+640000)//{SQ}'),'execute store result storage ultra:g z int 1 run scoreboard players get #zn v','function ultra:zone_ with storage ultra:g',calc('gx=bx+ox;gz=bz+oz')),
       calc('bx=gx;bz=gz;by=gy;ox=0;oy=0;oz=0'),'function ultra:outer_ with storage ultra:g',calc('gx=bx;gz=bz'))
    # --- pieces of the world round the player
    sq={};pp={};lo={};ld={};ts={};tr={};th={}
    at=lambda D,x,z,c,w=16:D.setdefault(int((x-T.X0)//w)*(2560//w*3//4)+int((z-T.Z0)//w),[]).append(c)
    # the town: every piece in every place has a number and a fixed identity; lists say which ones a square of 16 m can see
    _,L=sight.world();shade={i*30+j:v[3] for (i,j),v in T.TILES.items()};MID,WIDE=pieces()
    who=lambda c,n:f'0-0-0-0-{c}{n:08x}'
    E=[];H=[];U4=lambda v:round(v*10000)
    for n,(ti,q,dx,dy,dz) in enumerate(L):
        part=sight.OWN[q];p=MID[q]+(dx,dy,dz);inner=145<=part<len(town.C['cen']);sh=0 if inner or ti<0 else shade[ti];k=int((p[0]-T.X0)//16)*120+int((p[2]-T.Z0)//16)
        far_=inner and sight.SMALL[q]                                                         # goods: gone beyond 34 m from the eye
        E.append(f'{{u:"{who(9,n)}",n:{n},x:{xz(p[0])}d,z:{xz(p[2])}d,y:{-36 if far_ else Y},t:{p[1]-(-36 if far_ else Y):.4f}d,w:{int(WIDE[q])},s:16d,m:"c{q}_{sh}",k:"{"r" if inner else "o"}{k}"}}');at(tr if inner else ts,p[0],p[2],n)
    for n,x,y,z,t in town.PUT:h=np.radians(-t)/2;at(sq,x,z,display('u.sq','i_'+n,(x,y,z),box=(40 if n[:4] in('gant','stat','ligh') else 22,540)).replace('left_rotation:[0f,0f,0f,1f]',f'left_rotation:[0f,{np.sin(np.radians(t)/2):.5f}f,0f,{np.cos(np.radians(t)/2):.5f}f]'))
    for t,(k,s,_,_) in T.TILES.items():
        if (k,s)==town.intile(*fountain.AT):x,y,z=town.shift(t)+(fountain.AT[0],0,fountain.AT[1]);at(sq,x,z,display('u.sq','fountain',(x,y,z),box=(24,540),mark=False))
    roads={k for k in np.unique(((town.U['w_P'].mean(1)[:,0]-T.X0)//64).astype(int)*30+((town.U['w_P'].mean(1)[:,2]-T.Z0)//64).astype(int)).tolist()}
    for i in range(40):
        for j in range(30):
            c=(T.X0+64*i+32,0,T.Z0+64*j+32);at(ld,c[0],c[2],display('u.ld','land',c,box=(80,600)),64)
            if i*30+j in roads:at(ld,c[0],c[2],display('u.ld',f'r{i*30+j}',c,box=(100,600)),64)
    kinds={};num=0
    for (ti,tj),n,p,x,y,z,t in town.THINGS:
        k=kinds.setdefault((n,p,round(t)%360),len(kinds));i=num;num+=1;c=f'scoreboard players set #py v {round((y+HULL[n][1])*10000)}',
        H.append('{}' if (ti,tj) not in T.TILES else f'{{u:"{who(8,i)}",n:{i},x:{xz(x)}d,z:{xz(z)}d,y:{U4(y+HULL[n][1])},k:{k},t:{int((x-T.X0)//16)*120+int((z-T.Z0)//16)}}}')
        if (ti,tj) in T.TILES:at(th,x,z,i+100000)
        else:at(lo,x,z,c[0]);at(lo,x,z,f'execute positioned {x:.3f} {mc.LOW} {z:.3f} summon item_display run function ultra:new/{k}')
    # things that are made while the game runs: a can, and cars somebody has left
    for n,ps in [('can',(0,))]+[(n,game.PAINTS(n)) for n in game.VN]:
        for p in ps:k=kinds.setdefault((n,p,0),len(kinds));fn(f'spawn/{n}{p if n!="can" else ""}',f'function ultra:new/{k}')
    for x,y,z,h,job,sk in game.crowd():
        k=int((x-T.X0)//16)*120+int((z-T.Z0)//16);at(pp,x,z,f'function ultra:npc/at_ {{sx:{U(x)},sy:{U(y)},sz:{U(z)},sh:{round(h*100)},job:{job},kk_:{sk},t:"m{k}"}}')
    fn('npc/at_','$function ultra:npc/at {sx:$(sx),sy:$(sy),sz:$(sz),sh:$(sh),job:$(job),kk_:$(kk_),t:"$(t)"}')
    for D,n,p in((sq,'sq','q'),(pp,'pp','m'),(lo,'lo','p'),(ld,'ld','l')):
        for k,l in D.items():fn(f'{n}/{k}',[c.replace('{Tags:["ultra",',f'{{Tags:["ultra","{p}{k}",') for c in l],[f'tag @e[type=item_display,tag=u.new] add {p}{k}','tag @e[type=item_display,tag=u.new] add u.own',f'tag @e[type=item_display,tag=u.new] remove u.new'] if n=='lo' else [],f'scoreboard players set #{k}_ r.{n} 1')
    fars(fn,VIEWS);V=sight.lists();print('pieces',len(L),'things',num,'kinds',len(kinds),'views',len(V),'longest',max(len(a)+len(b) for a,b in V.values()))
    chunk=lambda n,A:[f'data modify storage ultra:see {n} set value []',*[f'data modify storage ultra:see {n} append value [{",".join(A[q:q+500])}]' for q in range(0,len(A),500)]]
    fn('views','data modify storage ultra:see p set value {}',chunk('i',E),chunk('h',H),*[f'data modify storage ultra:see p.{x}{"cuvw"[b]}{k} set value {ints(l)}' for (k,b),v in V.items() for x,l in zip(('','x'),sight.apart(k,*v)) if len(l) or not x],*[f'data modify storage ultra:see p.{n}{k} set value {ints(l)}' for n,D in(('ts',ts),('tr',tr),('th',th)) for k,l in D.items()])
    # another square, or up the stairs: what is on the new list and there already stays, the rest is put there or taken away
    fn('cell',when('celr>0',calc('celr-=1'),when('celr==0',calc('celk=-2;cela+=1'))),calc(f'k_=(x-({X0}))//{SQ}*120+(z-({Z0}))//{SQ};b_=0;t=y-floor'),when('k_!=celx',calc('celx=k_;gx=x;gz=z'),'function ultra:frame',calc('cely=oy'),when('town==0',calc('cely=-900000000')),when('tn==-1',calc('cely=-1000000000'))),when('cely==-1000000000',calc('k_=-1')),when('cely>-900000000',calc('t=y-cely'),when('t>26000',calc('b_=1'))),when('k_>=0 and t>90000',calc('b_=2')),when('k_>=0 and t>260000',calc('b_=3')),when('k_==-1 and celk==-1',calc('t=max(abs(x//100-fcx),abs(z//100-fcz))'),when('t>1600','function ultra:far/last')),when('k_==celk and b_==celb','return 0'),when('celk!=-2',calc('cela=0;celr=0')),calc('celk=k_;celb=b_;celm=0'),
       'function ultra:cell/off','execute store result storage ultra:g k int 1 run scoreboard players get #k_ v','data modify storage ultra:g b set value "c"',*[when(f'b_=={i+1}',f'data modify storage ultra:g b set value "{c}"') for i,c in enumerate('uvw')],'data modify storage ultra:g a set value [I;]','function ultra:cell_ with storage ultra:g',when('lite==0','function ultra:cell_x with storage ultra:g'),'function ultra:cell/next',
       'function ultra:cell/sweep',when('celm==1 and cela<8',calc('celr=10')),'function ultra:far/last')
    # what this player can see carries their mark (u.w0 to u.w7); what nobody has marked goes
    none=''.join(f',tag=!u.w{k}' for k in range(multi.SLOTS));fn('cell/off','tag @e[type=item_display,tag=u.w] remove u.w');fn('cell/sweep',f'kill @e[type=item_display,tag=u.tw{none}]',f'execute as @e[type=item_display,tag=u.prop,tag=!u.own{none}] run function ultra:cell/left')
    fn('cell_','$data modify storage ultra:g a set from storage ultra:see p.$(b)$(k)');fn('cell_x','$data modify storage ultra:g a append from storage ultra:see p.x$(b)$(k)[]')
    num=lambda k,v:f'execute store result storage ultra:g {k} int 1 run scoreboard players get #{v} v'
    fn('cell/next','execute unless data storage ultra:g a[0] run return 0','execute store result score #i_ v run data get storage ultra:g a[0]','data remove storage ultra:g a[0]','data modify storage ultra:g l set value "i"',calc('af_=0'),when('i_>=200000',calc('af_=1;i_-=100000')),when('i_>=100000',calc('i_-=100000'),'data modify storage ultra:g l set value "h"'),
       calc('q_=i_//500;i_=i_%500'),num('q','q_'),num('i','i_'),'function ultra:cell/get with storage ultra:g','scoreboard players set #ok_ v 0','execute store success score #ok_ v run function ultra:cell/has with storage ultra:g e','execute if score #ok_ v matches 0 run function ultra:cell/new with storage ultra:g','function ultra:cell/next')
    fn('cell/get','$data modify storage ultra:g e set from storage ultra:see $(l)[$(q)][$(i)]');fn('cell/has','$return run execute as $(u) if entity @s[tag=ultra] run function ultra:cell/keep');fn('cell/keep','execute if entity @s[tag=u.prop] run function ultra:cell/model','tag @s add u.w','return 1')
    # what is far from everybody who sees it gets its simpler model, and the full one again in good time
    fn('cell/model',when('af_==0','execute if entity @s[tag=u.afar] run function ultra:cell/fine','return 0'),f'execute unless entity @s[tag=!u.afar{none}] run return 0',calc('d=max(abs(x-s.px),abs(z-s.pz))'),when('d>=280000','function ultra:cell/plain'))      # not when somebody has pushed it to the player
    fn('cell/fine','tag @s remove u.afar',*[f'execute if score @s u.kind matches {PN.index(n)} run data modify entity @s item.components."minecraft:item_model" set value "ultra:p_{n}"' for n in sight.PLAIN]);fn('cell/plain',*[f'execute if score @s u.kind matches {PN.index(n)} run return run function ultra:cell/plain_ {{n:"{n}_"}}' for n in sight.PLAIN]);fn('cell/plain_','tag @s add u.afar','$data modify entity @s item.components."minecraft:item_model" set value "ultra:p_$(n)"')
    fn('cell/car',calc('d=max(abs(x-s.nx),abs(z-s.nz))'),'execute if entity @s[tag=u.afar] if score #d v matches ..520000 run return run function ultra:cell/fine','execute if entity @s[tag=!u.afar] if score #d v matches 580000.. run function ultra:cell/plain');fn('cell/new','$function ultra:cell/$(l) with storage ultra:g e')
    fn('cell/i','$summon item_display $(x) $(y) $(z) {UUID:[I;0,0,9,$(n)],Tags:["ultra","u.tw","$(k)"],width:$(w)f,height:540f,view_range:$(s)f,item:{id:"minecraft:stone",count:1,components:{"minecraft:item_model":"ultra:$(m)"'+MARK+'}},transformation:{translation:[0f,$(t)f,0f],left_rotation:[0f,0f,0f,1f],scale:[1f,1f,1f],right_rotation:[0f,0f,0f,1f]}}','$execute as $(u) run function ultra:cell/keep')
    fn('cell/h','$execute if score $(n) u.taken matches 1 run return 0','$scoreboard players set #py v $(y)',f'$summon item_display $(x) {mc.LOW} $(z) {{UUID:[I;0,0,8,$(n)]}}','$execute as $(u) at @s run function ultra:new/$(k)','$scoreboard players set $(u) u.taken $(n)','$tag $(u) remove u.new','$tag $(u) add t$(t)','$execute as $(u) run function ultra:cell/keep','$execute unless entity $(u) run scoreboard players set #celm v 1')      # right after a jump the land is not ready: the thing is there but cannot be found yet. It stays empty until a later try
    fn('puts_','data modify storage ultra:g a set value [I;]','function ultra:puts__ with storage ultra:g','function ultra:cell/next');fn('puts__','$data modify storage ultra:g a set from storage ultra:see p.$(n)$(k)')
    # a thing somebody has moved stays while the player is near it
    fn('cell/left',calc('d=abs(s.px-s.hx)+abs(s.pz-s.hz);t=max(abs(s.px-x),abs(s.pz-z))'),when('live>1',calc('ex=s.px;ez=s.pz'),'function ultra:slot/near',calc('t=min(t,nd)')),when('d>3000 and t<450000','return 0'),when('s.on==1 and t<450000','return 0'),'execute unless score @s u.taken matches 0.. if score #t v matches ..700000 run return 0','function ultra:prop/gone')
    W=dict(sq=(SEE,120,'u.sq','q'),pp=(PEOPLE,120,'u.pp','m'),lo=(LOOSE,120,'u.own','p'),ld=(LAND,30,'u.ld','l'),ts=(SEE,120,'u.tw','o'),tr=(ROOM,120,'u.tr','r'),th=(LOOSE,120,'u.prop,tag=!u.own','t'))
    # how many players have a square of these rings in reach: the first one puts it there, the last one takes it away
    fn('put_','$scoreboard players add #$(k) r.$(n) 1','$execute if score #$(k) r.$(n) matches 1 run function ultra:$(n)/$(k)');less=['$scoreboard players remove #$(k) r.$(n) 1','$execute unless score #$(k)_ r.$(n) matches 1 run return 0','$execute if score #$(k) r.$(n) matches 1.. run return 0']      # #k_: there is something in this square
    fn('del_',less,'$execute as @e[type=item_display,tag=$(p)$(k),tag=u.npc] run function ultra:npc/gone','$kill @e[type=item_display,tag=$(p)$(k)]');
    # what never moves is only looked for in its square: going through all there is, for every square of a row, was most of what a step into the next square cost
    for n,rows,size in(('sq',120,SQ),('ld',30,TILE)):fn(f'del{n}_',less,calc(f'q_=k_//{rows};i_=k_%{rows};q_=q_*{size//10000}+{X0//10000-1};i_=i_*{size//10000}+{Z0//10000-1}'),num('x','q_'),num('z','i_'),f'function ultra:del{n}__ with storage ultra:g');fn(f'del{n}__',f'$kill @e[type=item_display,tag=$(p)$(k),x=$(x),y={Y-1},z=$(z),dx={size//10000+1},dy=2,dz={size//10000+1}]')
    fn('delp_',less,'$execute as @e[type=item_display,tag=$(p)$(k)] run function ultra:prop/gone');fn('delw_','$execute as @e[type=item_display,tag=$(p)$(k)] run tag @s remove u.w')
    for n,(S,rows,tag,p) in W.items():
        # round vi_ vj_ (wi_ wj_ for what was there before), which the caller sets: with numbers of a player these long lists would be written once for each of the eight
        base=lambda a='vi_',b='vj_':calc(f'kb_={a}*{rows}+{b}')
        one=lambda i,j,f:[calc(f'k_=kb_+{i*rows+j}'),'execute store result storage ultra:g k int 1 run scoreboard players get #k_ v',f'function ultra:{f} with storage ultra:g']
        free=n in('ts','tr','th');head=f'data merge storage ultra:g {{n:"{n}",p:"{p}"}}';kill='delw_' if free else dict(lo='delp_',pp='del_').get(n,f'del{n}_');put='puts_' if free else 'put_';end=['function ultra:cell/sweep'] if free else []
        fn(f'see/{n}',head,base(),[one(i,j,put) for i,j in S],when('wi_>-90',f'function ultra:see/{n}_x'),end);fn(f'see/{n}_x',head,base('wi_','wj_'),[one(i,j,kill) for i,j in S])
        for a,b,m in((1,0,'e'),(-1,0,'w'),(0,1,'s'),(0,-1,'n')):fn(f'see/{n}_{m}',head,base(),[one(i-a,j-b,kill) for i,j in S if (i-a,j-b) not in S],[one(i,j,put) for i,j in S if (i+a,j+b) not in S],end)
    ring=lambda N:[l for n in N for S,rows,tag,p in[W[n]] for l in(calc(f'wi_={n}i;wj_={n}j;a_=(x-({X0}))//{SQ if rows==120 else TILE};b_=(z-({Z0}))//{SQ if rows==120 else TILE};d_=a_-{n}i;e_=b_-{n}j;t=max(abs(d_),abs(e_));f_=d_+e_*3;{n}i=a_'),
        when('t>1',calc(f'{n}j=b_;f_=0;vi_=a_;vj_=b_'),f'function ultra:see/{n}'),when('f_!=0',f'function ultra:look_{n}'))]
    # the rings only change with the square of 16 m
    fn('look',calc(f'a_=(x-({X0}))//{SQ};b_=(z-({Z0}))//{SQ}'),'scoreboard players set #lkn v 0','execute store success score #lkn v if score #a_ v = #lka v if score #b_ v = #lkb v if score #ready v = #lkr v',when('lkn==0',calc('lka=a_;lkb=b_;lkr=ready'),'function ultra:force','function ultra:look_all'),when('flk==1','function ultra:force/drop','function ultra:force/add'),when('flk>1',calc('flk-=1')),when('live>1',calc('t=(now+slot*5)%40'),when('t==8','function ultra:force/add')),when('ready==1','function ultra:cell'),calc('t=(now+slot*3)%10'),when('t==4','execute as @e[type=item_display,tag=u.car,scores={u.own=SLOT}] run function ultra:cell/car'))
    # The town round every player stays loaded and awake, 12 chunks each way, whatever view and simulation distance somebody has set: without that the game sends no news of what is further off than the simulation distance (people without a body, cars that stand still), and what is put into land that is not loaded is lost
    # A command that wants land waits until it is there, so after a jump it grows by a ring every fourth tick (flr): the game has begun with what lies round a ring by itself
    box=lambda do,x0,x1,z0,z1:[calc(f'flu=({x0})*16;flw=({x1})*16;flv=({z0})*16;flt=({z1})*16'),*[num(n,v) for n,v in(('x','flu'),('z','flv'),('u','flw'),('w','flt'))],f'function ultra:force/{do} with storage ultra:g']
    area=lambda do,x,z:[box(do,f'{x}+{a}',f'{x}+{b}',z+'-12',z+'+12') for a,b in((-12,-3),(-2,7),(8,12))];cx,cz=X0//160000,Z0//160000;home='forceload add -16 -16 15 15'
    fn('force/on','$forceload add $(x) $(z) $(u) $(w)');fn('force/no','$forceload remove $(x) $(z) $(u) $(w)');fn('force/add',when('flr==12',area('on','flx','flz')))
    fn('force',calc(f'flox=flx;floz=flz;flx=lka+{cx};flz=lkb+{cz};flp=flx-flox;flq=flz-floz;t=max(abs(flp),abs(flq))'),when('t==0','return 0'),when('t>10','function ultra:force/drop',when('flox>-9000',calc('flax=flox;flaz=floz;flk=60')),calc('flr=3'),box('on','flx-3','flx+3','flz-3','flz+3'),'return 0'),
       when('flp>0',box('on','flox+flr+1','flx+flr','flz-flr','flz+flr'),box('no','flox-flr','flx-flr-1','floz-flr','floz+flr')),when('flp<0',box('on','flx-flr','flox-flr-1','flz-flr','flz+flr'),box('no','flx+flr+1','flox+flr','floz-flr','floz+flr')),
       when('flq>0',box('on','flx-flr','flx+flr','floz+flr+1','flz+flr'),box('no','flox-flr','flox+flr','floz-flr','flz-flr-1')),when('flq<0',box('on','flx-flr','flx+flr','flz-flr','floz-flr-1'),box('no','flox-flr','flox+flr','flz+flr+1','floz+flr')),home)
    fn('force/grow',calc('t=now%4'),when('t!=0 or flx<-9000','return 0'),calc('flr+=1'),box('on','flx-flr','flx+flr','flz-flr','flz-flr'),box('on','flx-flr','flx+flr','flz+flr','flz+flr'),box('on','flx-flr','flx-flr','flz-flr','flz+flr'),box('on','flx+flr','flx+flr','flz-flr','flz+flr'))
    # after a jump the old place stays for a while, until the cars and people there have gone
    fn('force/drop',when('flk>0',calc('flk=0'),area('no','flax','flaz'),home))
    fn('force/off','function ultra:force/drop',when('flx>-9000',area('no','flx','flz')),calc('flx=-9999;flr=12'),home)
    fn('look_all',ring(('sq','pp','lo','ld')),when('ready==2',ring(('ts','tr','th'))))
    for n in W:fn('look_'+n,calc(f'vi_={n}i;vj_={n}j'),when('d_==1',f'function ultra:see/{n}_e'),when('d_==-1',f'function ultra:see/{n}_w'),calc(f'{n}j=b_;vj_=b_'),when('e_==1',f'function ultra:see/{n}_s'),when('e_==-1',f'function ultra:see/{n}_n'))
    props(fn,kinds)
import props as P_,game,sight
P_.USE.update(game.USE)
props=P_.functions
