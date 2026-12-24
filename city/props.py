"""Everything that can be hit. Each prop is centred on its hull; hull = half sizes, mass in kg, kind picks the sound."""
from shapes import *
P={}
STEEL=(.42,.44,.47);BLACK=(.07,.07,.08);WHITE=(.92,.91,.88)
def prop(name,hull,mass,kind,f):
    m=Mesh();m.full=True
    with m.at((0,-hull[1],0)):f(m)                                             # modelled standing on y=0
    P[name]=dict(mesh=m,hull=hull,mass=mass,kind=kind)
def chair(seat,frame,back):
    def f(m):
        for x in(-.18,.18):
            m.bar((x,0,.18),(x*.94,.45,.17),.028,mat='plain',tint=frame);m.bar((x,0,-.20),(x*.94,.45,-.16),.028,tint=frame);m.bar((x*.94,.45,-.16),(x*.92,.86,-.21),.028,tint=frame,caps=True);m.bar((x*.96,.20,.17),(x*.96,.20,-.17),.018,tint=frame)
        m.box((-.21,.44,-.20),(.21,.475,.21),*seat);m.bar((-.17,.20,.0),(.17,.20,.0),.018,tint=frame)
        for y in back:m.box((-.19,y,-.215),(.19,y+.085,-.19),*seat)
    return f
prop('chair_wood',(.21,.43,.21),6,'wood',chair(('wood',(.86,.62,.42)),(.16,.11,.08),(.56,.68,.79)))
prop('chair_steel',(.21,.43,.21),5,'metal',chair(('plain',(.18,.42,.40)),(.13,.14,.15),(.60,.76)))
def stool(m):
    for i in range(4):
        a=np.pi/4+i*np.pi/2;m.bar((.15*np.sin(a)*1.25,0,.15*np.cos(a)*1.25),(.15*np.sin(a),.42,.15*np.cos(a)),.045,.02,tint=(.86,.16,.13))
    m.tube((0,.40,0),(0,.45,0),.165,.155,8,tint=(.90,.17,.14),caps='b');m.disc((0,.40,0),.16,8,tint=(.5,.08,.07),down=True)
prop('stool',(.18,.225,.18),2,'plastic',stool)
def table_round(m):
    m.tube((0,.70,0),(0,.735,0),.36,.36,12,'wood',(.92,.80,.66),caps='ab');m.tube((0,.03,0),(0,.70,0),.03,.03,6,tint=(.13,.13,.14));m.tube((0,0,0),(0,.035,0),.24,.10,8,tint=(.13,.13,.14),caps='b')
prop('table_round',(.33,.37,.33),14,'wood',table_round)
def table_sq(m):
    m.box((-.45,.70,-.35),(.45,.74,.35),'planks',(1.05,1.,.95))
    for x in(-.40,.40):
        for z in(-.30,.30):m.box((x-.025,0,z-.025),(x+.025,.70,z+.025),'plain',(.20,.20,.21),'xXzZ')
    m.box((-.40,.63,-.31),(.40,.70,-.29),'plain',(.20,.20,.21),'zZ');m.box((-.40,.63,.29),(.40,.70,.31),'plain',(.20,.20,.21),'zZ')
prop('table_sq',(.45,.37,.35),18,'wood',table_sq)
def frame_sign(pic,col):
    def f(m):
        for sg in(1,-1):
            a=rot((1,0,0),-sg*13)
            with m.at((0,0,sg*.20),a):
                m.box((-.29,0,-.012),(.29,.92,.012),'wood',col,'xXYyzZ')
                R=1 if sg>0 else -1;m.sign(pic,(0,.49,sg*.0135),(R,0,0),(0,1,0),.50,.75)
        m.bar((-.27,.30,-.13),(-.27,.30,.13),.015,tint=STEEL);m.bar((.27,.30,-.13),(.27,.30,.13),.015,tint=STEEL)
    return f
prop('sign_menu',(.29,.45,.20),7,'wood',frame_sign('menu',(.42,.28,.18)));prop('sign_sale',(.29,.45,.20),7,'wood',frame_sign('sale',(.5,.5,.52)))
def bin_(m):
    m.tube((0,0,0),(0,.80,0),.22,.25,10,'ribbed',(.36,.46,.42));m.tube((0,.80,0),(0,.90,0),.262,.20,10,tint=(.16,.18,.18),caps='b');m.disc((0,.004,0),.22,10,tint=BLACK,down=True);m.box((-.10,.815,.215),(.10,.87,.262),'plain',(.02,.02,.02),'Z')
prop('bin',(.24,.45,.24),12,'metal',bin_)
def cone(m):
    m.box((-.18,0,-.18),(.18,.03,.18),'plain',(.92,.30,.06),'xXYyzZ')
    for y0,y1,c in((.03,.22,(.95,.32,.06)),(.22,.36,WHITE),(.36,.48,(.95,.32,.06)),(.48,.58,WHITE),(.58,.70,(.95,.32,.06))):
        r=lambda y:.14-.115*y/.70;m.tube((0,y0,0),(0,y1,0),r(y0),r(y1),8,tint=c,caps='b' if y1==.70 else '')
prop('cone',(.17,.35,.17),2,'plastic',cone)
def crate(m):
    w,h,d=.30,.36,.22
    m.box((-w+.015,.02,-d+.015),(w-.015,.05,d-.015),'wood',(.5,.4,.32),'Yy');m.box((-w+.02,.05,-d+.02),(w-.02,h-.06,d-.02),'plain',(.10,.07,.05),'xXzZY')
    for y in(.0,.125,.25):
        m.box((-w,y,d-.015),(w,y+.10,d),'wood',(.62,.50,.40),'xXYyzZ');m.box((-w,y,-d),(w,y+.10,-d+.015),'wood',(.62,.50,.40),'xXYyzZ');m.box((-w,y,-d),(-w+.015,y+.10,d),'wood',(.62,.50,.40),'xXYyzZ');m.box((w-.015,y,-d),(w,y+.10,d),'wood',(.62,.50,.40),'xXYyzZ')
    r=np.random.default_rng(4)
    for i in range(4):
        for j in range(3):x,z=-.20+i*.133,-.13+j*.13;m.box((x-.045,h-.10,z-.045),(x+.045,h-.005+.02*r.random(),z+.045),'plain',[(.95,.42,.08),(.80,.12,.08),(.98,.72,.14)][int(r.integers(0,3))],'xXYzZ')
prop('crate',(.30,.18,.22),9,'wood',crate)
def carton(m):
    m.box((-.24,0,-.18),(.24,.32,.18),'plain',(.72,.52,.33));m.box((-.24,.3205,-.03),(.24,.321,.03),'plain',(.86,.74,.52),'Y');m.box((-.03,.18,.18),(.21,.28,.1805),'plain',(.90,.88,.82),'Z')
prop('carton',(.24,.16,.18),4,'box',carton)
def bottles(m):
    m.box((-.22,0,-.16),(.22,.24,.16),'plain',(.90,.72,.08),'xXzZy');m.box((-.205,.02,-.145),(.205,.021,.145),'plain',(.4,.3,.03),'Y')
    for i in range(4):
        for j in range(3):x,z=-.15+i*.10,-.10+j*.10;m.tube((x,.05,z),(x,.25,z),.036,.034,6,tint=(.12,.30,.12));m.tube((x,.25,z),(x,.32,z),.026,.012,6,tint=(.12,.30,.12),caps='b')
prop('bottles',(.22,.16,.16),11,'glass',bottles)
def pot(m):
    m.tube((0,0,0),(0,.40,0),.15,.22,8,'stucco',(.80,.46,.32));m.disc((0,.37,0),.205,8,'plain',(.10,.07,.05));m.disc((0,.004,0),.15,8,'plain',(.3,.15,.1),down=True)
    for k in range(5):
        a=k*36.;R=rot((0,1,0),a)
        with m.at((0,.66,0),R):m.both([(-.36,.34,0),(-.36,-.30,0),(.36,-.30,0),(.36,.34,0)],'leaf',(1,1.02,.95),scale=1.7)
    with m.at((0,.72,0)):m.both([(-.34,.0,-.34),(-.34,0,.34),(.34,0,.34),(.34,0,-.34)],'leaf',(1.05,1.05,.95),scale=1.7)
prop('pot',(.22,.45,.22),16,'pot',pot)
def bench(m):
    for z in(-.16,-.02,.12):m.box((-.80,.42,z),(.80,.455,z+.11),'wood',(.66,.44,.30))
    for y in(.56,.72):m.box((-.80,y,-.235),(.80,y+.12,-.205),'wood',(.66,.44,.30))
    for x in(-.62,.62):
        m.box((x-.03,0,-.20),(x+.03,.05,.22),'plain',(.12,.13,.14),'xXYzZ');m.box((x-.025,.05,-.02),(x+.025,.42,.04),'plain',(.12,.13,.14),'xXzZ');m.box((x-.03,.385,-.17),(x+.03,.42,.24),'plain',(.12,.13,.14),'xXyzZ');m.bar((x,.40,-.17),(x,.86,-.25),.05,.025,tint=(.12,.13,.14))
prop('bench',(.80,.43,.24),32,'wood',bench)
def barrier(m):
    for x in(-.62,.62):
        for z in(-.22,.22):m.bar((x,0,z),(x,.95,z*.12),.04,tint=(.88,.86,.80),caps=True)
    for y in(.50,.76):
        n=8
        for i in range(n):m.box((-.72+i*1.44/n,y,-.02),(-.72+(i+1)*1.44/n,y+.17,.02),'plain',(.92,.32,.06) if i%2 else WHITE,'yYzZ'+('x' if i==0 else '')+('X' if i==n-1 else ''))
prop('barrier',(.72,.48,.20),13,'wood',barrier)
def vending(m):
    m.box((-.48,.06,-.36),(.48,1.86,.36),'plain',(.80,.13,.13),'xXYz');m.box((-.44,0,-.32),(.44,.06,.32),'plain',BLACK,'xXzZ');m.box((-.48,.06,.36),(.48,1.86,.361),'plain',(.80,.13,.13),'Z')
    m.quad([(-.42,1.60,.366),(-.42,.86,.366),(.22,.86,.366),(.22,1.60,.366)],'plain',(.10,.11,.13))
    for j,y in enumerate((1.36,1.12,.88)):
        for i in range(6):
            c=[(.85,.12,.10),(.10,.45,.75),(.95,.62,.10),(.16,.55,.28),(.92,.90,.86),(.35,.20,.12)][(i*2+j*3)%6];x=-.36+i*.105;m.box((x,y,.366),(x+.075,y+.17,.40),'plain',c,'ZYX');m.box((x+.02,y+.17,.37),(x+.055,y+.195,.395),'plain',(.8,.8,.8),'ZY')
        m.box((-.42,y-.03,.366),(.22,y-.005,.41),'plain',(.75,.76,.78),'ZY');m.sign('vend',(0,1.73,.368),(1,0,0),(0,1,0),.62,.20);m.box((.27,.92,.362),(.43,1.50,.372),'plain',(.14,.14,.16),'xXyYZ');m.box((.30,1.34,.372),(.40,1.44,.374),'glow',(.3,.9,.6),'Z');m.box((-.36,.26,.362),(.36,.46,.372),'plain',(.03,.03,.03),'xXyYZ')
prop('vending',(.48,.93,.36),190,'metal',vending)
def parasol(m):
    m.tube((0,0,0),(0,.07,0),.26,.24,10,'concrete',(.8,.8,.8),caps='b');m.tube((0,.07,0),(0,2.34,0),.022,.022,6,tint=WHITE);n=8;r=1.12
    for i in range(n):
        a,b=2*np.pi*i/n,2*np.pi*(i+1)/n;f=lambda g,q,y:(q*np.sin(g),y,q*np.cos(g));c=(.90,.86,.76) if i%2 else (.16,.36,.33)
        m.both([f(a,.03,2.38),f(a,r,2.02),f(b,r,2.02),f(b,.03,2.38)],'fabric',c);m.both([f(a,r,2.02),f(a,r,1.90),f(b,r,1.90),f(b,r,2.02)],'fabric',c)
prop('parasol',(.30,1.18,.30),17,'cloth',parasol)
def banner(m):
    m.box((-.20,0,-.18),(.20,.05,.18),'plain',(.15,.15,.16),'xXYzZ');m.tube((-.19,.05,0),(-.19,1.80,0),.012,.012,5,tint=STEEL);m.bar((-.19,1.78,0),(.20,1.78,0),.012,tint=STEEL)
    m.sign('banner',(.005,1.02,.006),(1,0,0),(0,1,0),.37,1.48);m.sign('banner',(.005,1.02,-.006),(-1,0,0),(0,1,0),.37,1.48)
def flag(m,n):
    banner(m);q=m.q[-2:];del m.q[-2:];m.sign(n,(.005,1.02,.006),(1,0,0),(0,1,0),.37,1.48);m.sign(n,(.005,1.02,-.006),(-1,0,0),(0,1,0),.37,1.48)
prop('banner',(.20,.90,.18),6,'cloth',banner)
def rack(m):                                                                    # record or book crate on legs
    m.box((-.42,.42,-.28),(.42,.45,.28),'wood',(.60,.44,.32));[m.box((x-.02,0,z-.02),(x+.02,.42,z+.02),'wood',(.5,.38,.28),'xXzZ') for x in(-.38,.38) for z in(-.24,.24)]
    m.box((-.42,.45,-.28),(.42,.70,-.265),'wood',(.60,.44,.32));m.box((-.42,.45,.265),(.42,.62,.28),'wood',(.60,.44,.32));m.box((-.42,.45,-.28),(-.405,.66,.28),'wood',(.60,.44,.32));m.box((.405,.45,-.28),(.42,.66,.28),'wood',(.60,.44,.32))
    r=np.random.default_rng(8)
    for i in range(13):
        c=[(.85,.25,.2),(.95,.75,.2),(.2,.45,.6),(.9,.88,.8),(.15,.15,.2),(.4,.62,.4),(.8,.5,.6)][int(r.integers(0,7))];x=-.37+i*.057;m.box((x,.45,-.24),(x+.03,.74+.04*r.random(),.22),'plain',c,'xXYzZ')
prop('rack',(.42,.37,.28),20,'wood',rack)
def buckets(m):
    m.tube((0,0,0),(0,.32,0),.13,.17,8,tint=(.55,.60,.62),caps='');m.disc((0,.29,0),.165,8,tint=(.08,.16,.06));r=np.random.default_rng(5)
    for i in range(9):
        a=i*2.4;q=.03+.012*i;c=[(.95,.35,.45),(.98,.82,.25),(.96,.92,.88),(.72,.40,.80)][i%4];x,z=q*np.sin(a),q*np.cos(a);h=.50+.10*r.random();m.bar((x,.28,z),(x*1.5,h,z*1.5),.012,tint=(.25,.45,.15))
        with m.at((x*1.5,h,z*1.5),rot((0,1,0),a*57)):m.box((-.04,-.02,-.04),(.04,.045,.04),'plain',c,'xXYzZ')
prop('flowers',(.17,.28,.17),5,'metal',buckets)
def wheel(m,z,r,w):
    """Of a two-wheeler: tyre, and on both sides the square on which the shader draws the rim."""
    n=16;g=[2*np.pi*(i+.5)/n for i in range(n+1)];p=lambda a,q,x:(x,r+q*np.cos(a),z+q*np.sin(a));c=(.05,.05,.055);o=m.grp;m.grp=11+(z>0)
    for a,b in zip(g,g[1:]):
        for x0,q0,x1,q1,nx in((-w,r*.94,w*0,r,-.35),(0,r,w,r*.94,.35)):
            f=lambda k,e:unit((e,np.cos(k),np.sin(k)));m.quad([p(b,q0,x0),p(b,q1,x1),p(a,q1,x1),p(a,q0,x0)],'plain',c,N=[f(b,-.7 if x0<0 else 0),f(b,0 if x0<0 else .7),f(a,0 if x0<0 else .7),f(a,-.7 if x0<0 else 0)])
        for s in(1,-1):P_=[p(a,r*.94,s*w),p(a,r*.70,s*w*.8),p(b,r*.70,s*w*.8),p(b,r*.94,s*w)];m.quad(P_ if s<0 else P_[::-1],'plain',c)
    R=r*.72
    for s in(1,-1):q=[(1,1),(1,-1),(-1,-1),(-1,1)] if s>0 else [(-1,1),(-1,-1),(1,-1),(1,1)];m.quad([(s*w*.55,r+v*R,z+u*R) for u,v in q],'rim',(1,1,1),uv=q)
    m.grp=o
def scooter(m):
    red=(.16,.34,.52)
    for z in(-.60,.58):wheel(m,z,.24,.05)
    m.box((-.14,.26,-.30),(.14,.36,.36),'plain',(.12,.12,.13));m.box((-.15,.36,-.72),(.15,.70,-.10),'plain',red);m.box((-.14,.70,-.70),(.14,.78,-.02),'plain',(.08,.06,.05));m.bar((0,.36,.36),(0,.96,.50),.30,.09,tint=red,caps=True);m.box((-.14,.40,.46),(.14,.52,.80),'plain',red);m.bar((-.28,1.0,.46),(.28,1.0,.46),.035,tint=BLACK,up=(0,0,1),caps=True);m.box((-.09,.86,.51),(.09,1.0,.60),'plain',red);m.box((-.06,.88,.60),(.06,.97,.605),'glow',(1,.95,.8),'Z');m.box((-.10,.55,-.735),(.10,.62,-.72),'glow',(.9,.05,.03),'z');m.box((-.17,.80,-.98),(.17,1.10,-.62),'plain',(.90,.88,.84))
prop('scooter',(.17,.55,.84),88,'metal',scooter)
prop('banner2',(.20,.90,.18),6,'cloth',lambda m:flag(m,'banner2'));prop('banner3',(.20,.90,.18),6,'cloth',lambda m:flag(m,'banner3'))
RED=(.80,.12,.10);GREY=(.30,.31,.33);CHR=(.78,.79,.81)
def base5(m,c=BLACK,r=.27):
    for i in range(5):a=i*1.2566;m.bar((0,.09,0),(r*np.sin(a),.05,r*np.cos(a)),.045,.03,tint=c);m.box((r*np.sin(a)-.022,0,r*np.cos(a)-.022),(r*np.sin(a)+.022,.05,r*np.cos(a)+.022),'plain',(.03,.03,.03))
    m.tube((0,.07,0),(0,.42,0),.03,.025,6,tint=CHR)
def chair_game(m):
    base5(m);c=(.10,.10,.12);e=(.80,.10,.12);m.box((-.24,.42,-.24),(.24,.52,.25),'fabric',c);m.box((-.27,.44,-.22),(-.22,.55,.24),'fabric',e);m.box((.22,.44,-.22),(.27,.55,.24),'fabric',e)
    with m.at((0,.52,-.22),rot((1,0,0),-9)):m.box((-.21,0,-.05),(.21,.62,.04),'fabric',c);m.box((-.27,.06,-.045),(-.20,.52,.07),'fabric',e);m.box((.20,.06,-.045),(.27,.52,.07),'fabric',e);m.box((-.14,.60,-.045),(.14,.78,.045),'fabric',c);m.box((-.12,.05,.04),(.12,.18,.075),'fabric',e)
    for x in(-.29,.29):m.box((x-.025,.46,-.02),(x+.025,.68,.03),'plain',BLACK);m.box((x-.04,.68,-.14),(x+.04,.71,.16),'plain',BLACK)
prop('chair_game',(.29,.63,.29),15,'plastic',chair_game)
def chair_office(m):
    base5(m);c=(.16,.20,.28);m.box((-.23,.42,-.22),(.23,.50,.24),'fabric',c);m.bar((0,.45,-.20),(0,.72,-.27),.05,.03,tint=BLACK)
    with m.at((0,.62,-.25),rot((1,0,0),-7)):m.box((-.21,0,-.03),(.21,.42,.03),'fabric',c)
prop('chair_office',(.25,.52,.27),10,'plastic',chair_office)
def chair_hair(m):
    m.tube((0,0,0),(0,.05,0),.29,.27,12,tint=CHR,caps='b');m.tube((0,.05,0),(0,.40,0),.06,.05,8,tint=CHR);c=(.36,.10,.10);m.box((-.27,.40,-.26),(.27,.54,.26),'fabric',c);m.box((-.27,.54,-.30),(.27,.98,-.20),'fabric',c)
    for x in(-.30,.30):m.box((x-.04,.54,-.24),(x+.04,.70,.20),'fabric',(.12,.11,.11))
    m.box((-.16,.14,.24),(.16,.17,.40),'plain',CHR);m.bar((0,.40,.20),(0,.15,.32),.05,tint=CHR)
prop('chair_hair',(.32,.49,.32),34,'metal',chair_hair)
def stool_bar(m):
    m.tube((0,0,0),(0,.03,0),.20,.18,10,tint=CHR,caps='b');m.tube((0,.03,0),(0,.70,0),.025,.025,6,tint=CHR);m.tube((0,.70,0),(0,.78,0),.17,.17,10,'fabric',(.42,.16,.10),caps='ab');m.tube((0,.24,0),(0,.26,0),.13,.13,8,tint=CHR,caps='ab')
prop('stool_bar',(.18,.39,.18),6,'metal',stool_bar)
def desk(m):
    m.box((-.45,.70,-.27),(.45,.73,.27),'wood',(.98,.92,.84));m.box((-.42,.56,-.25),(.42,.70,.20),'plain',GREY)
    for x in(-.41,.41):
        m.box((x-.018,0,-.23),(x+.018,.56,-.19),'plain',GREY);m.box((x-.018,0,.17),(x+.018,.56,.21),'plain',GREY)
    m.box((-.30,.73,-.12),(-.06,.755,.16),'plain',(.90,.90,.86));m.box((.10,.73,-.10),(.26,.77,.12),'plain',(.20,.42,.70))
prop('desk',(.45,.385,.27),13,'wood',desk)
def ball(r,c1,c2):
    def f(m):
        n=8;L=[(-90,0)]+[(a,1) for a in(-54,-18,18,54)]+[(90,0)];y=lambda a:r+r*np.sin(np.radians(a));q=lambda a:max(r*np.cos(np.radians(a)),.004)
        for i in range(5):m.tube((0,y(L[i][0]),0),(0,y(L[i+1][0]),0),q(L[i][0]),q(L[i+1][0]),n,tint=c1 if i%2==0 else c2)
    return f
prop('ball',(.12,.12,.12),.6,'cloth',ball(.12,(.85,.36,.08),(.92,.44,.12)));prop('ball_gym',(.30,.30,.30),1.2,'cloth',ball(.30,(.20,.48,.72),(.26,.56,.80)))
def basket(c,h):
    def f(m):
        for x0,z0,x1,z1 in((-.22,-.15,.22,-.13),(-.22,.13,.22,.15),(-.22,-.15,-.20,.15),(.20,-.15,.22,.15)):m.box((x0,0,z0),(x1,h,z1),'ribbed',c)
        m.box((-.22,0,-.15),(.22,.015,.15),'plain',tuple(.7*v for v in c));m.bar((-.20,h,-.13),(.20,h+.02,-.13),.02,tint=BLACK);m.bar((-.20,h,.13),(.20,h+.02,.13),.02,tint=BLACK)
    return f
prop('basket',(.22,.13,.15),1.5,'plastic',basket((.85,.14,.12),.24));prop('basket_l',(.22,.19,.15),2,'plastic',basket((.30,.58,.80),.36))
def books_(m):
    y=0
    for i,(w,d,h,c) in enumerate(((.15,.11,.05,(.55,.12,.10)),(.14,.10,.04,(.85,.82,.74)),(.15,.10,.06,(.12,.26,.42)),(.12,.09,.04,(.75,.62,.36)),(.13,.10,.05,(.16,.34,.22)),(.11,.08,.05,(.28,.16,.30)))):
        with m.at((0,y,0),rot((0,1,0),(i*37)%22-10)):m.box((-w,0,-d),(w,h,d),'plain',c);m.box((-w+.012,.008,-d-.001),(w+.001,h-.008,d-.012),'plain',(.92,.90,.82),'Xz')
        y+=h
prop('books',(.14,.145,.10),5,'box',books_)
def tire(m):
    n=14
    for r0,r1,y0,y1,c in((.24,.31,0,.05,(.05,.05,.055)),(.31,.31,.05,.15,(.045,.045,.05)),(.31,.24,.15,.20,(.05,.05,.055))):m.tube((0,y0,0),(0,y1,0),r0,r1,n,tint=c)
    m.disc((0,.17,0),.25,n,tint=(.06,.06,.065));m.disc((0,.03,0),.25,n,tint=(.06,.06,.065),down=True);m.disc((0,.172,0),.16,10,tint=(.02,.02,.02))
prop('tire',(.29,.10,.29),9,'cloth',tire)
def drum(m):
    m.tube((0,0,0),(0,.86,0),.28,.28,12,'ribbed',(.16,.34,.62),caps='ab');[m.tube((0,y,0),(0,y+.03,0),.292,.292,12,tint=(.14,.28,.52)) for y in(.27,.56)]
prop('drum',(.27,.43,.27),30,'metal',drum)
prop('toolbox',(.22,.14,.12),8,'metal',lambda m:(m.box((-.22,0,-.12),(.22,.20,.12),'plain',(.78,.14,.10)),m.box((-.20,.20,-.09),(.20,.24,.09),'plain',(.60,.10,.08)),m.bar((-.09,.26,0),(.09,.26,0),.03,tint=BLACK,caps=True),m.box((-.03,.13,.12),(.03,.19,.128),'plain',CHR,'XxYyZ')))
def post(m):
    m.tube((0,0,0),(0,.04,0),.17,.15,10,tint=CHR,caps='b');m.tube((0,.04,0),(0,.95,0),.028,.028,7,tint=CHR);m.tube((0,.92,0),(0,.99,0),.045,.035,7,tint=CHR,caps='ab');m.box((.03,.84,-.022),(.28,.89,-.016),'fabric',(.55,.08,.10))
prop('post',(.16,.49,.16),8,'metal',post)
def suitcase(m):
    c=(.72,.30,.20);m.box((-.20,.05,-.12),(.20,.62,.12),'plain',c);[m.box((x-.01,.06,-.125),(x+.01,.61,.125),'plain',tuple(.8*v for v in c),'zZxXyY') for x in(-.10,0,.10)];[m.box((x-.02,0,z-.02),(x+.02,.05,z+.02),'plain',BLACK) for x in(-.16,.16) for z in(-.09,.09)];[m.bar((x,.62,-.06),(x,.92,-.06),.015,tint=CHR) for x in(-.08,.08)];m.bar((-.10,.92,-.06),(.10,.92,-.06),.03,tint=BLACK,caps=True)
prop('suitcase',(.20,.40,.12),9,'plastic',suitcase)
def ice(m):
    m.box((-.30,0,-.20),(.30,.22,.20),'plain',(.92,.94,.96));m.box((-.27,.222,-.17),(.27,.223,.17),'plain',(.75,.86,.95),'Y')
    for i in range(6):
        x=-.20+.08*i;m.tube((x-.03,.25,-.13),(x,.25,.02),.012,.04,5,tint=(.60,.64,.68),caps='ab');m.tube((x,.25,.02),(x+.02,.25,.13),.04,.012,5,tint=(.60,.64,.68),caps='ab')
prop('crate_ice',(.30,.14,.20),12,'box',ice)
prop('bucket',(.16,.16,.16),2,'plastic',lambda m:(m.tube((0,0,0),(0,.30,0),.12,.16,9,tint=(.12,.38,.72),caps='a'),m.disc((0,.05,0),.12,9,tint=(.07,.22,.42)),m.bar((-.16,.29,0),(-.10,.40,0),.012,tint=CHR),m.bar((.16,.29,0),(.10,.40,0),.012,tint=CHR),m.bar((-.10,.40,0),(.10,.40,0),.02,tint=BLACK)))
prop('gas',(.18,.45,.18),24,'metal',lambda m:(m.tube((0,.03,0),(0,.70,0),.18,.18,10,tint=(.42,.46,.48)),m.tube((0,.70,0),(0,.80,0),.18,.08,10,tint=(.42,.46,.48)),m.tube((0,0,0),(0,.03,0),.15,.17,10,tint=(.3,.33,.35),caps='a'),m.tube((0,.80,0),(0,.90,0),.09,.09,8,tint=(.80,.70,.12),caps='b')))
def gacha(m):
    c=(.90,.16,.20);m.box((-.20,0,-.20),(.20,.52,.20),'plain',c);m.box((-.20,1.0,-.20),(.20,1.10,.20),'plain',c);m.box((-.17,.52,-.17),(.17,1.0,.17),'plain',(.72,.84,.90));m.box((-.12,.10,.20),(.12,.24,.215),'plain',(.05,.05,.05));m.tube((0,.38,.20),(0,.38,.23),.06,.05,8,tint=CHR,caps='b')
    r=np.random.default_rng(6)
    for i in range(12):x,y=-.12+.08*(i%4),.58+.09*(i//4);m.box((x-.03,y,.172),(x+.03,y+.06,.19),'plain',[(.95,.8,.2),(.3,.6,.9),(.95,.5,.65),(.4,.8,.5)][int(r.integers(0,4))])
prop('gacha',(.20,.55,.20),22,'plastic',gacha)
def ladder(m):
    for s in(1,-1):
        for x in(-.20,.20):m.bar((x,0,s*.28),(x*.8,1.5,s*.03),.045,.02,tint=CHR,caps=True)
    for i in range(5):y=.25+i*.27;m.box((-.19+.006*i,y-.012,.28-.25*y/1.5-.035),(.19-.006*i,y+.012,.28-.25*y/1.5+.035),'plain',(.70,.71,.73))
    m.box((-.18,1.48,-.07),(.18,1.52,.07),'plain',(.85,.20,.12))
prop('ladder',(.20,.76,.26),7,'metal',ladder)
def kick(m):
    m.box((-.07,.09,-.42),(.07,.13,.34),'plain',(.10,.10,.11));[m.tube((-.025,.09,z),(.025,.09,z),.09,.09,10,tint=(.05,.05,.055),caps='ab') for z in(-.46,.46)];m.bar((0,.12,.36),(0,1.05,.27),.045,tint=(.20,.72,.55),caps=True);m.bar((-.22,1.05,.27),(.22,1.05,.27),.03,tint=BLACK,up=(0,0,1),caps=True)
prop('kick',(.10,.52,.45),14,'metal',kick)
def bag(m):
    m.tube((0,0,0),(0,.16,0),.17,.23,7,'fabric',(.30,.32,.34),caps='a');m.tube((0,.16,0),(0,.36,0),.23,.15,7,'fabric',(.30,.32,.34));m.tube((0,.36,0),(0,.45,0),.15,.03,7,'fabric',(.27,.29,.31));m.tube((0,.45,0),(0,.54,0),.03,.07,6,'fabric',(.27,.29,.31),caps='b')
prop('bag',(.20,.22,.20),4,'cloth',bag)
def bike(m):
    c=(.15,.45,.50)
    for z in(-.52,.52):
        n=14
        for i in range(n):a,b=2*np.pi*i/n,2*np.pi*(i+1)/n;m.bar((0,.33+.31*np.cos(a),z+.31*np.sin(a)),(0,.33+.31*np.cos(b),z+.31*np.sin(b)),.032,tint=(.05,.05,.055),up=(1,0,0))
        for i in range(4):a=np.pi*i/4;m.bar((0,.33+.30*np.cos(a),z+.30*np.sin(a)),(0,.33-.30*np.cos(a),z-.30*np.sin(a)),.007,tint=CHR,up=(1,0,0))
    P=dict(bb=(0,.30,-.08),st=(0,.78,-.22),hd=(0,.80,.34),rr=(0,.33,-.52),fr=(0,.33,.52),hb=(0,.96,.31))
    for a,b in(('bb','st'),('bb','hd'),('st','hd'),('bb','rr'),('st','rr'),('hb','fr')):m.bar(P[a],P[b],.034,tint=c,caps=True)
    m.box((-.06,.80,-.34),(.06,.86,-.12),'plain',BLACK);m.box((-.08,.70,-.84),(.08,.735,-.36),'plain',BLACK);[m.bar((x,.70,-.76),(x*.5,.33,-.53),.014,tint=CHR) for x in(-.07,.07)];m.bar((-.26,.98,.26),(.26,.98,.26),.028,tint=BLACK,up=(0,0,1),caps=True);m.box((-.14,.74,.44),(.14,.92,.66),'ribbed',(.60,.44,.30));m.tube((-.02,.30,-.08),(.02,.30,-.08),.08,.08,8,tint=GREY,caps='ab')
prop('bike',(.12,.49,.83),13,'metal',bike)
prop('mailbox',(.24,.62,.20),40,'metal',lambda m:(m.box((-.20,0,-.16),(.20,.30,.16),'plain',(.55,.08,.07)),m.box((-.24,.30,-.20),(.24,1.05,.20),'plain',(.82,.12,.10)),m.box((-.24,1.05,-.16),(.24,1.18,.16),'plain',(.82,.12,.10)),m.box((-.16,.86,.20),(.16,.91,.21),'plain',BLACK),m.box((-.12,.55,.20),(.12,.75,.205),'plain',WHITE)))
def lantern(m):
    m.box((-.17,.0,-.14),(.17,.05,.14),'plain',BLACK);m.box((-.17,.05,-.14),(.17,.55,.14),'plain',(.95,.80,.50));m.box((-.17,.55,-.14),(.17,.60,.14),'plain',BLACK);[m.box((a-.012,.05,-.145),(a+.012,.55,.145),'plain',BLACK,'zZxXyY') for a in(-.16,.16)];m.sign('open',(0,.30,.147),(1,0,0),(0,1,0),.26,.17)
prop('lantern',(.17,.30,.14),5,'wood',lantern)
# ---- things to drive: the front looks to +z. The colour (1.99,1,0) is swapped for the paint of each one
import cars
PAINT=(1.99,1.,0.)
def drive(name,mass,f,k=None):
    """Made by cars.py, turned to look along +z."""
    def g(m):
        with m.at((0,0,0),rot((0,1,0),-90)):f(m)
    prop(name,cars.HULL_[k or name],mass,'car',g);P[name]['mesh'].full=False
for n,k,b in(('sedan','sedan',None),('hatch','hatch',None),('suv','suv',None),('van','van',None),('taxi','sedan','taxi'),('police','suv','police')):drive(n,900,lambda m,k=k,b=b:(setattr(m,'full',False),cars.car(m,k,PAINT,b),cars.lined(m,k)),k)
drive('truck',1500,lambda m:(setattr(m,'full',False),cars.truck(m,PAINT),cars.lined(m,'truck')))
BIG=1.8                                                          # models end 3 m from the middle: these two are made smaller by this and shown larger
prop('heli',(.95/BIG,1.33/BIG,4.6/BIG),1500,'metal',lambda m:(setattr(m,'full',False),m.at((0,0,0),rot((0,1,0),-90)/BIG),cars.heli(m),m.M.pop()))
prop('rotor',(4.3/BIG,.08/BIG,4.3/BIG),50,'metal',lambda m:(setattr(m,'full',False),m.at((0,0,0),np.eye(3)/BIG),cars.rotor(m),m.M.pop()))
def moto(m):
    k=(.09,.09,.10);wheel(m,.70,.31,.055);wheel(m,-.66,.31,.075)
    for x in(-.10,.10):m.bar((x,.31,.70),(x,.92,.44),.05,tint=CHR,caps=True);m.bar((x,.31,-.66),(x*.9,.44,-.12),.055,tint=k)
    m.box((-.055,.63,.52),(.055,.655,.92),'plain',PAINT)
    # engine with fins, exhaust, frame
    m.box((-.14,.24,-.18),(.14,.52,.22),'plain',(.28,.29,.31))
    for i in range(5):m.box((-.165,.50+i*.035,-.02),(.165,.52+i*.035,.20),'plain',(.50,.51,.53))
    m.tube((.17,.40,.05),(.17,.40,.05001+.0),.09,.09,8,tint=CHR,caps='b') if 0 else m.tube((.13,.38,.02),(.19,.38,.02),.10,.09,9,tint=CHR,caps='b');m.tube((-.13,.38,.02),(-.19,.38,.02),.10,.09,9,tint=CHR,caps='b')
    m.bar((.12,.50,.22),(.15,.26,.26),.05,tint=(.60,.55,.48));m.bar((.15,.26,.27),(.17,.30,-.40),.05,tint=(.60,.55,.48));m.tube((.18,.30,-.36),(.21,.42,-.92),.055,.065,8,tint=(.70,.71,.73),caps='ab')
    m.bar((0,.86,.42),(0,.36,.24),.06,tint=k);m.bar((0,.84,.38),(0,.66,-.40),.07,tint=k)
    # tank from three rings, seat, tail
    ring=lambda z,w,y0,y1:[(-w*.55,y1,z),(-w,(y0+y1)/2+.02,z),(-w*.75,y0,z),(w*.75,y0,z),(w,(y0+y1)/2+.02,z),(w*.55,y1,z)];L=[ring(.40,.08,.80,.90),ring(.28,.17,.72,.98),ring(.02,.18,.70,.96),ring(-.14,.11,.72,.82)]
    for a,b in zip(L,L[1:]):
        for i in range(6):j=(i+1)%6;m.quad([a[i],a[j],b[j],b[i]][::-1],'plain',PAINT)
    m.box((-.13,.72,-.52),(.13,.80,-.10),'fabric',k);m.box((-.11,.78,-.86),(.11,.88,-.50),'fabric',k);m.box((-.085,.66,-.94),(.085,.78,-.40),'plain',PAINT);m.box((-.07,.72,-.965),(.07,.77,-.94),'glow',(.9,.04,.03));m.bar((0,.66,-.88),(0,.44,-1.0),.14,.02,tint=k);m.box((-.09,.44,-1.02),(.09,.54,-1.01),'plain',WHITE)
    m.tube((0,.86,.50),(0,.86,.60),.075,.10,10,tint=k,caps='a');m.tube((0,.86,.60),(0,.86,.605),.085,.085,10,'glow',(1.,.95,.82),caps='b');m.box((-.07,.96,.42),(.07,1.04,.48),'plain',k);m.box((-.055,.97,.415),(.055,1.03,.42),'glow',(.10,.35,.40))
    for s in(-1,1):m.bar((0,.95,.42),(s*.24,1.03,.36),.028,tint=CHR,up=(0,0,1));m.bar((s*.22,1.03,.365),(s*.36,1.02,.28),.040,tint=k,up=(0,0,1),caps=True);m.bar((s*.20,1.03,.37),(s*.27,1.20,.36),.014,tint=k);m.box((s*.29-.06,1.17,.34),(s*.29+.06,1.24,.36),'plain',k);m.bar((s*.10,.40,-.10),(s*.24,.36,-.10),.03,tint=k,up=(0,0,1),caps=True);m.box((s*.17-.025,.80,.46),(s*.17+.025,.84,.50),'glow',(1.,.42,.05))
prop('moto',(.18,.60,.98),180,'metal',moto)
def boat(m):
    # open motor boat, bow to +z. Each section: place, half width and height of the edge, of the chine, height of the keel. The water stands .45 above its foot
    L=[(-2.35,.94,.98,.80,.30,.12),(-1.2,1.00,1.00,.84,.27,.04),(.2,1.00,1.03,.78,.29,.02),(1.2,.86,1.08,.58,.38,.08),(2.0,.52,1.15,.28,.58,.28),(2.55,.10,1.22,.05,.92,.72)];W=(.93,.94,.93)
    for (z0,w0,y0,c0,h0,k0),(z1,w1,y1,c1,h1,k1) in zip(L,L[1:]):
        for s in(1,-1):
            q=lambda P:m.quad(P[::-1] if s>0 else P,'plain',W)
            e=lambda w,c,y,h,t:(s*(c+(w-c)*t),h+(y-h)*t);(a,ya),(b,yb)=e(w0,c0,y0,h0,.62),e(w1,c1,y1,h1,.62);P=[(s*w0,y0,z0),(a,ya,z0),(b,yb,z1),(s*w1,y1,z1)];m.quad(P[::-1] if s>0 else P,'plain',PAINT)
            q([(a,ya,z0),(s*c0,h0,z0),(s*c1,h1,z1),(b,yb,z1)]);q([(s*c0,h0,z0),(0,k0,z0),(0,k1,z1),(s*c1,h1,z1)])
            i0,i1=max(w0-.11,.0),max(w1-.11,.0);q([(s*i0,y0+.02,z0),(s*w0,y0,z0),(s*w1,y1,z1),(s*i1,y1+.02,z1)])
            if z1<=1.2:a,b=[c+(w-c)*(.62-h)/(y-h)-.04 for w,y,c,h in((w0,y0,c0,h0),(w1,y1,c1,h1))];P=[(s*i0,y0+.02,z0),(s*min(a,i0),.62,z0),(s*min(b,i1),.62,z1),(s*i1,y1+.02,z1)];m.quad(P if s>0 else P[::-1],'plain',(.80,.80,.78))
        if z1<=1.2:a,b=[c+(w-c)*(.62-h)/(y-h)-.03 for w,y,c,h in((w0,y0,c0,h0),(w1,y1,c1,h1))];m.quad([(-a,.62,z0),(-b,.62,z1),(b,.62,z1),(a,.62,z0)],'planks',(.86,.70,.52))
        else:m.quad([(-w0+.11,y0+.02,z0),(-w1+.11 if w1>.11 else 0,y1+.02,z1),(w1-.11 if w1>.11 else 0,y1+.02,z1),(w0-.11,y0+.02,z0)],'plain',W)
    z,w,y,c,h,k=L[0];m.quad([(w,y,z),(c,h,z),(-c,h,z),(-w,y,z)],'plain',W);m.quad([(c,h,z),(0,k,z),(0,k+.001,z),(-c,h,z)],'plain',W);m.box((-w+.11,.62,z),(w-.11,y,z+.10),'plain',(.80,.80,.78),'ZY')
    z,w,y,c,h,k=L[-1];m.quad([(-w,y,z),(-c,h,z),(c,h,z),(w,y,z)],'plain',W);m.quad([(-c,h,z),(0,k,z),(0,k+.001,z),(c,h,z)],'plain',W)
    m.quad([(.74,1.10,1.2),(.64,.62,1.2),(-.64,.62,1.2),(-.74,1.10,1.2)],'plain',(.80,.80,.78))
    # dashboard, wheel, windscreen, seats, bench, rail, motor
    k=(.10,.10,.11);m.box((-.62,.90,.62),(.62,1.16,.98),'plain',(.24,.25,.27),'xXYz');m.box((-.20,1.02,.612),(.20,1.12,.619),'glow',(.10,.34,.40),'z')
    with m.at((0,1.17,.50),rot((1,0,0),-62)):
        for i in range(10):a,b=i*np.pi/5,(i+1)*np.pi/5;m.bar((.17*np.cos(a),0,.17*np.sin(a)),(.17*np.cos(b),0,.17*np.sin(b)),.026,tint=k)
        m.bar((-.16,0,0),(.16,0,0),.022,tint=k);m.bar((0,0,0),(0,-.16,0),.04,tint=k)
    m.both([(-.66,1.50,.72),(-.76,1.12,.98),(.76,1.12,.98),(.66,1.50,.72)],'glass',(.4,.4,.4));m.bar((-.66,1.50,.72),(.66,1.50,.72),.022,tint=CHR,up=(0,0,1))
    for s in(-1,1):m.bar((s*.76,1.10,.98),(s*.66,1.50,.72),.022,tint=CHR);m.both([(s*.66,1.50,.72),(s*.76,1.12,.98),(s*.84,1.08,.45),(s*.84,1.10,.44)],'glass',(.4,.4,.4));m.bar((s*.44,1.18,1.9),(s*.44,1.36,1.8),.022,tint=CHR);m.bar((s*.44,1.36,1.8),(s*.70,1.30,1.1),.022,tint=CHR);m.bar((s*.70,1.30,1.1),(s*.76,1.09,1.1),.022,tint=CHR)
    m.bar((-.44,1.36,1.8),(.44,1.36,1.8),.022,tint=CHR,up=(0,0,1))
    m.box((-.27,.62,-.36),(.27,.95,.12),'fabric',(.90,.88,.84),'xXYzZ');m.box((-.27,.95,-.40),(.27,1.42,-.29),'fabric',(.90,.88,.84));m.box((-.72,.62,-1.75),(.72,.92,-1.28),'fabric',(.90,.88,.84),'xXYzZ');m.box((-.72,.92,-1.80),(.72,1.26,-1.70),'fabric',(.90,.88,.84))
    m.box((-.17,.80,-2.70),(.17,1.34,-2.28),'plain',k);m.box((-.175,1.20,-2.71),(.175,1.27,-2.27),'plain',PAINT);m.box((-.06,.02,-2.62),(.06,.80,-2.42),'plain',(.26,.27,.29),'xXzZY');m.box((-.10,.12,-2.74),(.10,.15,-2.40),'plain',(.26,.27,.29))
prop('boat',(.98,.70,2.60),620,'plastic',boat)
def pump(m):
    w=(.94,.94,.92);r_=(.86,.22,.10)
    m.box((-.32,0,-.5),(.32,1.79,.5),'plain',w,'xXzZY');m.box((-.33,1.39,-.51),(.33,1.69,.51),'plain',r_,'xXzZ');m.box((-.34,0,-.52),(.34,.12,.52),'plain',(.30,.31,.33),'xXzZY')
    for s in(-1,1):
        m.box((min(s*.325,s*.335),.94,-.3),(max(s*.325,s*.335),1.29,.3),'glow',(.16,.34,.30),'xX')
        for z,c in((-.18,(.12,.42,.22)),(.0,(.88,.70,.10)),(.18,(.10,.10,.11))):m.box((min(s*.32,s*.40),.62,z-.05),(max(s*.32,s*.40),.86,z+.05),'plain',c);m.bar((s*.37,.62,z),(s*.44,.24,z+.10),.026,tint=(.05,.05,.05));m.bar((s*.44,.24,z+.10),(s*.33,.16,z+.02),.026,tint=(.05,.05,.05))
prop('pump',(.36,.895,.52),320,'metal',pump)
# ---- weapons: held with the grip at the origin, muzzle to +z. An invented short rifle and pistol
def held(name,f,hull=(.05,.12,.35)):
    m=Mesh();m.full=True;f(m);P[name]=dict(mesh=m,hull=hull,mass=3,kind='metal')
G1,G2,G3=(.075,.078,.085),(.13,.135,.145),(.30,.31,.33);TAN=(.46,.37,.25)
def smg(m):
    m.box((-.021,.030,-.13),(.021,.098,.20),'plain',G2);m.box((-.018,.098,-.11),(.018,.112,.19),'plain',G1)                       # receiver, rail
    for i in range(9):m.box((-.0185,.112,-.10+i*.032),(.0185,.119,-.084+i*.032),'plain',G1)
    m.box((-.024,.022,.20),(.024,.100,.42),'plain',TAN)                                                                             # handguard with slots
    for i in range(4):
        for s in(-1,1):m.box((min(s*.0245,s*.0255),.052,.225+i*.048),(max(s*.0245,s*.0255),.072,.255+i*.048),'plain',G1)
    m.tube((0,.064,.42),(0,.064,.53),.011,.011,8,tint=G1);m.tube((0,.064,.52),(0,.064,.60),.018,.018,8,tint=G1,caps='ab');m.tube((0,.064,.6005),(0,.064,.601),.008,.008,6,tint=(.01,.01,.01),caps='b')
    with m.at((0,.03,-.02),rot((1,0,0),16)):m.box((-.017,-.125,-.026),(.017,.01,.022),'plain',G1);[m.box((-.0178,-.10+i*.026,-.024),(.0178,-.09+i*.026,.020),'plain',G2) for i in range(4)]
    m.box((-.004,.002,.035),(.004,.008,.10),'plain',G1);m.box((-.004,.002,.095),(.004,.034,.101),'plain',G1);m.box((-.004,.004,.055),(.004,.030,.062),'plain',G3)     # trigger guard
    for i in range(5):                                                                                                              # curved magazine
        with m.at((0,.030-i*.040,.135+.0045*i*i),rot((1,0,0),-6*i)):m.box((-.0125,-.043,-.028),(.0125,.002,.028),'plain',G2 if i<4 else G1);m.box((-.0132,-.030,-.022),(.0132,-.022,.022),'plain',G1)
    m.bar((0,.075,-.13),(0,.075,-.29),.020,tint=G1);m.box((-.016,-.030,-.36),(.016,.095,-.29),'plain',TAN);m.box((-.017,-.034,-.372),(.017,.099,-.36),'plain',G1);m.bar((0,.030,-.13),(0,.0,-.30),.014,tint=G1)
    m.box((-.026,.119,.00),(.026,.129,.085),'plain',G1);m.tube((0,.152,-.005),(0,.152,.090),.027,.027,10,tint=G1)
    m.quad([(-.018,.170,.0905),(-.018,.134,.0905),(.018,.134,.0905),(.018,.170,.0905)],'glass',(.4,.4,.4));m.tube((0,.152,-.0055),(0,.152,-.005),.021,.021,8,'plain',(.05,.12,.16),caps='a')
    m.box((.021,.070,.02),(.0225,.090,.10),'plain',G3);m.box((.021,.076,-.075),(.040,.086,-.060),'plain',G3);m.box((-.010,.112,.385),(.010,.150,.395),'plain',G1);m.box((-.022,-.045,.33),(-.0,.022,.36),'plain',G1) if 0 else m.box((-.012,-.060,.315),(.012,.022,.345),'plain',G1)
held('gun_smg',smg)
def pistol(m):
    m.box((-.013,.052,-.055),(.013,.088,.135),'plain',G3);m.box((-.0125,.034,-.045),(.0125,.052,.130),'plain',G1)
    for i in range(6):
        for s in(-1,1):m.box((min(s*.013,s*.0142),.056,-.050+i*.008),(max(s*.013,s*.0142),.084,-.046+i*.008),'plain',G1)
    m.box((.013,.066,.015),(.0136,.084,.055),'plain',(.55,.56,.58));m.tube((0,.070,.134),(0,.070,.146),.0085,.0085,8,tint=G1,caps='b');m.tube((0,.070,.1461),(0,.070,.1465),.005,.005,6,tint=(.01,.01,.01),caps='b')
    with m.at((0,.040,-.022),rot((1,0,0),13)):m.box((-.0145,-.105,-.024),(.0145,.0,.022),'plain',G1);m.box((-.0152,-.090,-.018),(.0152,-.020,.016),'fabric',G2);m.box((-.0155,-.114,-.026),(.0155,-.105,.025),'plain',G1)
    m.box((-.0035,.006,.020),(.0035,.011,.066),'plain',G1);m.box((-.0035,.006,.062),(.0035,.036,.067),'plain',G1);m.box((-.003,.010,.034),(.003,.034,.040),'plain',G3);m.box((-.002,.088,.118),(.002,.094,.126),'plain',(.9,.9,.9));m.box((-.009,.088,-.050),(-.003,.095,-.044),'plain',G1);m.box((.003,.088,-.050),(.009,.095,-.044),'plain',G1)
held('gun_pistol',pistol,(.03,.08,.10))
def can_(m):
    m.tube((0,-.055,0),(0,.05,0),.033,.033,10,tint=(.78,.05,.07));m.tube((0,.05,0),(0,.060,0),.033,.027,10,tint=CHR);m.disc((0,.0585,0),.027,10,tint=(.62,.63,.65));m.tube((0,-.06,0),(0,-.055,0),.027,.033,10,tint=CHR,caps='a');m.box((-.008,.059,-.004),(.008,.061,.016),'plain',CHR,'Y');m.tube((0,-.018,0),(0,.012,0),.0334,.0334,10,tint=(.95,.94,.92))
prop('can',(.033,.06,.033),.4,'metal',lambda m:m.at((0,.06,0)).__enter__() and can_(m) or m.__exit__())
def drawer(m):
    m.box((-.156,-.032,-.14),(.156,-.026,.15),'plain',(.10,.10,.11));m.box((-.158,-.032,.15),(.158,.034,.168),'plain',(.16,.16,.17));m.box((-.03,.004,.168),(.03,.014,.172),'plain',CHR)
    for x in(-.156,-.095,-.035,.03,.09,.150):m.box((x,-.026,-.14),(x+.006,.018,.15),'plain',(.14,.14,.15))
    m.box((-.156,-.026,.02),(.156,.010,.026),'plain',(.14,.14,.15));m.box((-.156,-.026,-.14),(.156,.018,-.134),'plain',(.14,.14,.15))
    for i,c in enumerate(((.30,.52,.36),(.72,.50,.22),(.36,.42,.66),(.78,.72,.52),(.52,.40,.32))):m.box((-.145+i*.0615,-.024,-.125),(-.100+i*.0615,-.004,.010),'plain',c)
    for i in range(10):x,z=-.130+.0615*(i%5),.055+.05*(i//5);m.tube((x,-.024,z),(x,-.012,z),.016,.016,6,tint=[(.80,.62,.20),(.75,.76,.78)][i%2],caps='b')
held('drawer',drawer,(.16,.035,.17))
if __name__=='__main__':print({n:len(p['mesh'].q) for n,p in P.items()},sum(len(p['mesh'].q) for p in P.values()))
