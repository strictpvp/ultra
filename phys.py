"""Rigid bodies in scoreboards. One step per tick: gravity, contacts of the eight hull corners with floor and walls (they may
only close the gap that is left, so nothing sinks in), Coulomb friction, then move and turn.
Units: 0.1 mm and 0.1 mm/tick; turn rate 1e-5 rad/tick; quaternion 15000; rotation 10000; K = 100 / inertia per kilogram (m^-2)."""
from mc import *
S='px py pz qx qy qz qw vx vy vz wx wy wz'.split();C='a b c ia ib ic m'.split()
AX='xyz'
def rd(e,k):return f'(({e})+{k//2})//{k}'
def dv(ax):
    """Speed of the corner along one axis."""
    i=AX.index(ax);j,k=AX[(i+1)%3],AX[(i+2)%3];return f'v{ax}+(w{j}*r{k}-w{k}*r{j}+50000)//100000'
def push(ax,j):
    """Impulse j along an axis at the corner r: v and w change. r x e_i has -r_k... in the two other axes."""
    i=AX.index(ax);p,q=AX[(i+1)%3],AX[(i+2)%3]                                  # r x e_i = +r_q on p, -r_p on q
    k=lambda a,b:'k'+''.join(sorted(a+b))
    return f'v{ax}+={j};e1=r{q}*{j}//1000;e2=-r{p}*{j}//1000;'+';'.join(f'w{a}+=({k(a,p)}*e1+{k(a,q)}*e2+50)//100' for a in AX)
def den(ax,out):
    i=AX.index(ax);p,q=AX[(i+1)%3],AX[(i+2)%3];k=lambda a,b:'k'+''.join(sorted(a+b))
    return f'e1=r{q}//100;e2=-r{p}//100;{out}=1000+(e1*e1*{k(p,p)}+e2*e2*{k(q,q)}+2*e1*e2*{k(p,q)})//1000'
def functions(fn,ns='ultra',mu=55,boxes=(),kerb=None):
    T=lambda n:f'function {ns}:phys/{n}'
    fn('phys/load',[f'scoreboard players operation #{n} v = @s u.{n}' for n in S+C])
    fn('phys/save',[f'scoreboard players operation @s u.{n} = #{n} v' for n in S])
    fn('phys/rot',calc('''r00=10000-(qy*qy+qz*qz)//11250;r11=10000-(qx*qx+qz*qz)//11250;r22=10000-(qx*qx+qy*qy)//11250
r01=(qx*qy-qz*qw)//11250;r10=(qx*qy+qz*qw)//11250;r02=(qx*qz+qy*qw)//11250;r20=(qx*qz-qy*qw)//11250;r12=(qy*qz-qx*qw)//11250;r21=(qy*qz+qx*qw)//11250'''),
       calc(';'.join(f'{n}{x}=r{i}{j}*{n}//10000' for j,n in enumerate('abc') for i,x in enumerate(AX))))
    kk=[f'k{AX[i]}{AX[j]}=(r{i}0*r{j}0//10000*ia+r{i}1*r{j}1//10000*ib+r{i}2*r{j}2//10000*ic)//10000' for i in range(3) for j in range(i,3)]
    fn('phys/frame',T('rot'),calc(';'.join(kk)))
    fn('phys/step',T('load'),calc('vy-=500;fl=0;hasx=0;hasz=0'),[f'execute unless score #pz v matches {-kerb[0]}..{kerb[0]} run scoreboard players set #fl v {kerb[1]}'] if kerb else [],T('ground'),T('frame'),calc('touch=0;deep=0;air=py-fl-(abs(r10)*a+abs(r11)*b+abs(r12)*c)//10000'),when('hasx!=0',calc('air=0')),when('hasz!=0',calc('air=0')),when('air<5000',T('solve')),calc('touch=touch//2'),
       # move; a little drag so things come to rest
       calc(f'px+=vx;py+=vy;pz+=vz;py+=clamp((-100-deep)*40//100,0,400);vx={rd("vx*995",1000)};vz={rd("vz*995",1000)};wx=clamp({rd("wx*985",1000)},-48000,48000);wy=clamp({rd("wy*985",1000)},-48000,48000);wz=clamp({rd("wz*985",1000)},-48000,48000)'),
       when('touch>=2',T('level')),
       when('touch>=3',calc(f'vx={rd("vx*96",100)};vz={rd("vz*96",100)};wx={rd("wx*90",100)};wy={rd("wy*92",100)};wz={rd("wz*90",100)}')),
       calc('''d0=-qx*wx//200000-qy*wy//200000-qz*wz//200000;d1=(qw*wx+100000)//200000+(wy*qz-wz*qy+100000)//200000;d2=(qw*wy+100000)//200000+(wz*qx-wx*qz+100000)//200000;d3=(qw*wz+100000)//200000+(wx*qy-wy*qx+100000)//200000
qw+=d0;qx+=d1;qy+=d2;qz+=d3;n=(225000000-(qw*qw+qx*qx+qy*qy+qz*qz))//2'''),calc('n=clamp(n//1500,-1500,1500);'+';'.join(f'q{a}+=(q{a}*n+75000)//150000' for a in 'wxyz')),calc('n=(225000000-(qw*qw+qx*qx+qy*qy+qz*qz))//2'),calc('n=clamp(n//1500,-1500,1500);'+';'.join(f'q{a}+=(q{a}*n+75000)//150000' for a in 'wxyz')),
       calc('still=max(abs(vx),abs(vy),abs(vz));turn_=max(abs(wx),abs(wy),abs(wz))'),
       when('touch>=2 and still<110 and turn_<1300',calc('s.rest+=1')),when('still>=110',calc('s.rest=0')),when('turn_>=1300',calc('s.rest=0')),when('touch<2',calc('s.rest=0')),
       when('still<700 and touch>=1',calc('s.old+=1')),when('still>=700',calc('s.old=0')),when('s.old>=50',calc('s.rest=8')),when('s.rest>=8',calc('s.old=0'),calc('vx=0;vy=0;vz=0;wx=0;wy=0;wz=0;s.on=0;py+=clamp(-60-deep,0,500)')),when('py<-60000',calc('s.on=0')),T('save'))
    # nearly flat on a side and slow: ease onto that side, so the rest pose is clean and calm
    fn('phys/level',calc('t=max(abs(wx),abs(wy),abs(wz));i=abs(r10);j=abs(r11);k=abs(r12);n=max(i,j,k)'),'execute if score #t v matches 7000.. run return 0','execute if score #n v matches ..9500 run return 0',
       when('n==i',calc('ex=r00;ez=r20;ey=r10')),when('n==j',calc('ex=r01;ez=r21;ey=r11')),when('n==k',calc('ex=r02;ez=r22;ey=r12')),when('ey<0',calc('ex=-ex;ez=-ez')),
       calc('wx=wx*6//10-ez*25//10;wz=wz*6//10+ex*25//10;t=max(abs(ex),abs(ez))'),when('t<250 and deep>-160 and vy<160 and vy>-160',calc('vy=0;vx=vx*8//10;vz=vz*8//10')))
    fn('phys/solve',T('sweep'),T('sweepb'))
    corners=[(i,j,k) for i in(-1,1) for j in(-1,1) for k in(-1,1)]
    sw=[];sb=[]
    for n,(i,j,k) in enumerate(corners):
        one=[];sg=lambda s,v:('+' if s>0 else '-')+v
        one+=calc(';'.join(f'r{x}={"-" if i<0 else ""}a{x}{sg(j,"b"+x)}{sg(k,"c"+x)}' for x in AX))
        one+=calc('gap=py+ry-fl')+when('gap<5000',T('floor'))+when('hasx!=0',T('wallx'))+when('hasz!=0',T('wallz'))
        sw+=one;sb=one+sb
    fn('phys/sweep',sw);fn('phys/sweepb',sb)
    # friction along the floor: both directions in one impulse
    def rubs(mu):return calc(f'u=-({dv("x")});h=-({dv("z")});e1=rx//100;e2=ry//100;e3=rz//100;jx=1000+(kyy*e3*e3+kzz*e2*e2-2*kyz*e2*e3)//1000;jz=1000+(kyy*e1*e1+kxx*e2*e2-2*kxy*e1*e2)//1000;jx=u*1000//jx;jz=h*1000//jz;h=jn*{mu}//100;jx=clamp(jx,-h,h);jz=clamp(jz,-h,h);vx+=jx;vz+=jz;e1=ry*jz//1000;e2=(rz*jx-rx*jz)//1000;e3=-ry*jx//1000;wx+=(kxx*e1+kxy*e2+kxz*e3+50)//100;wy+=(kxy*e1+kyy*e2+kyz*e3+50)//100;wz+=(kxz*e1+kyz*e2+kzz*e3+50)//100')
    def rub(ax,n):return calc(f'u=-({dv(ax)});{den(ax,"f")};j=u*1000//f;h=jn*{mu}//100;j=clamp(j,-h,h);{push(ax,"j")}')
    fn('phys/floor',calc('t=0-gap'),when('gap<0',calc('t=clamp((-100-gap)*20//100,0,500)')),calc(f'u={dv("y")}'),when('gap<0 and u<-900',calc('t=max(t,-u*28//100)')),when('gap<40',calc('touch+=1;deep=min(deep,gap)')),
       'execute if score #u v >= #t v run return 0',when('u<-900 and gap<900',calc('s.hit=max(s.hit,-u)')),calc(f'{den("y","f")};jn=(t-u)*1000//f;{push("y","jn")}'),T('rub'))
    fn('phys/rub',rubs(mu))
    for ax,o in(('x',('y','z')),('z',('y','x'))):
        fn(f'phys/wall{ax}',calc(f'gap=(p{ax}+r{ax}-at{ax})*has{ax}'),'execute if score #gap v matches 6000.. run return 0',calc('t=0-gap'),when('gap<0',calc('t=clamp((-100-gap)*20//100,0,500)')),calc(f'u=({dv(ax)})*has{ax}'),
           'execute if score #u v >= #t v run return 0',when('u<-900 and gap<900',calc('s.hit=max(s.hit,-u)')),calc(f't=max(t,-u*15//100);{den(ax,"f")};jn=(t-u)*1000//f;jw=jn*has{ax};{push(ax,"jw")}'),*[rub(x,'jn') for x in o])
    # what the hull stands on and next to
    g=[];U=lambda x:round(x*10000);M=9000
    for i,(a,b,c,d,lo,hi) in enumerate(boxes):
        g.append(f'execute if score #px v matches {U(a)-M}..{U(c)+M} if score #pz v matches {U(b)-M}..{U(d)+M} if score #py v matches {U(lo)-3000}.. run {T(f"box{i}")}')
        fn(f'phys/box{i}',f'execute if score #py v matches {U(hi)}.. run return run execute if score #px v matches {U(a)}..{U(c)} if score #pz v matches {U(b)}..{U(d)} if score #fl v matches ..{U(hi)} run scoreboard players set #fl v {U(hi)}',
           calc(f's0={U(a)}-px;s1=px-{U(c)};s2={U(b)}-pz;s3=pz-{U(d)};mx=max(s0,s1,s2,s3)'),
           when('mx==s0','return run '+T(f'b{i}_0')),when('mx==s1','return run '+T(f'b{i}_1')),when('mx==s2','return run '+T(f'b{i}_2')),T(f'b{i}_3'))
        for k,(ax,sg,at) in enumerate((('x',-1,a),('x',1,c),('z',-1,b),('z',1,d))):fn(f'phys/b{i}_{k}',calc(f'has{ax}={sg};at{ax}={U(at)}'))
    if len(g)<12:fn('phys/ground',g)
    else:                                                                       # only the boxes of this stretch of the street
        W=8;top=[];first=int(min(b[0] for b in boxes)-.9)//W-1;last=int(max(b[2] for b in boxes)+.9)//W+1
        for n in range(first,last+1):
            near=[l for l,(a,b,c,d,lo,hi) in zip(g,boxes) if a-.9<(n+1)*W and c+.9>n*W];top.append(f'execute if score #px v matches {U(n*W)}..{U((n+1)*W)-1} run {T(f"zone{n-first}")}');fn(f'phys/zone{n-first}',near)
        fn('phys/ground',top)
def body(half,mass):
    """Scores of a new body from its half sizes in metres. Contacts allow 1 cm of overlap, so the hull is 1 cm larger."""
    a,b,c=half;I=[max((p*p+q*q)/3,.012) for p,q in((b,c),(a,c),(a,b))]
    return dict(a=round(a*1e4)+100,b=round(b*1e4)+100,c=round(c*1e4)+100,ia=round(100/I[0]),ib=round(100/I[1]),ic=round(100/I[2]),m=round(mass*10))
