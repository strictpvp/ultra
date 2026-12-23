"""128 skins, 64 x 64 each, 32 in a row: the nine of the game (read from the installed game), staff, and passers-by in the soft-shaded style common on Korean servers. (255,0,255) is empty."""
import zlib,struct,zipfile
from pathlib import Path
import numpy as np
JAR=Path.home()/'.minecraft/versions/26.3/26.3.jar';NONE=(255,0,255);N=128;A=lambda *c:np.array(c,float)
def readpng(b):
    p=8;d=b'';pal=trn=None
    while p<len(b):
        n,k=struct.unpack('>I4s',b[p:p+8]);x=b[p+8:p+8+n];p+=12+n
        if k==b'IHDR':w,h,bit,ty=struct.unpack('>IIBB',x[:10])
        elif k==b'PLTE':pal=np.frombuffer(x,np.uint8).reshape(-1,3)
        elif k==b'tRNS':trn=np.frombuffer(x,np.uint8)
        elif k==b'IDAT':d+=x
    d=zlib.decompress(d);ch={0:1,2:3,3:1,4:2,6:4}[ty];st=(w*ch*bit+7)//8;bp=max(1,ch*bit//8);o=np.zeros((h,st),np.uint8);u=np.zeros(st,int)
    for y in range(h):
        f=d[y*(st+1)];r=np.frombuffer(d,np.uint8,st,y*(st+1)+1).astype(int).copy()
        for i in range(st):
            a=r[i-bp] if i>=bp else 0;b_=u[i];c=u[i-bp] if i>=bp else 0
            if f==1:r[i]+=a
            elif f==2:r[i]+=b_
            elif f==3:r[i]+=(a+b_)//2
            elif f==4:q=a+b_-c;e=(abs(q-a),abs(q-b_),abs(q-c));r[i]+=(a,b_,c)[e.index(min(e))]
            r[i]&=255
        o[y]=r;u=r
    if bit<8:o=np.unpackbits(o,axis=1).reshape(h,-1,bit);o=(o*(1<<np.arange(bit)[::-1])).sum(-1)[:,:w]
    if ty==3:q=pal[o];al=np.where(o<len(trn),np.r_[trn,np.zeros(256,np.uint8)][np.minimum(o,len(trn)+0)],255) if trn is not None else np.full(o.shape,255);return np.dstack([q,al]).astype(np.uint8)
    o=o.reshape(h,w,ch);return o if ch==4 else np.dstack([o[...,:3] if ch==3 else np.repeat(o[...,:1],3,2),np.full((h,w),255)]).astype(np.uint8)
def widen(a):
    """Arms three pixels wide put into the places of four-pixel arms (the inner column twice), so that every skin has one layout."""
    a=a.copy()
    for u,v in((40,16),(40,32),(32,48),(48,48)):
        q=a[v:v+16,u:u+14].copy();b=np.zeros((16,16,3),np.uint8);b[:]=NONE;w=[0,1,1,2]
        b[:4,4:8]=q[:4,4:7][:,w];b[:4,8:12]=q[:4,7:10][:,w];b[4:,:4]=q[4:,:4];b[4:,4:8]=q[4:,4:7][:,w];b[4:,8:12]=q[4:,7:11];b[4:,12:16]=q[4:,11:14][:,w];a[v:v+16,u:u+16]=b
    return a
def default():
    o=[]
    with zipfile.ZipFile(JAR) as j:
        for n in('steve','alex','ari','efe','kai','makena','noor','sunny','zuri'):
            slim=n in('alex','efe','makena','noor');a=readpng(j.read(f'assets/minecraft/textures/entity/player/{"slim" if slim else "wide"}/{n}.png'));c=a[...,:3].copy();c[a[...,3]<128]=NONE
            c[:16,:32][(c[:16,:32]==NONE).all(-1)]=0;o.append((widen(c) if slim else c,slim))
    return o
# ---- painting
SK=[A(252,222,200),A(246,210,184),A(238,196,166),A(226,180,146)];BLACK,DARK=A(38,34,40),A(66,48,42)
HAIR=dict(black=A(40,36,44),brown=A(92,64,50),choco=A(66,46,40),ash=A(142,132,128),blond=A(226,196,140),pink=A(238,170,184),mint=A(150,206,196),blue=A(92,116,168),lav=A(178,160,210),red=A(150,62,52),white=A(226,224,228),grey=A(150,148,150))
class Skin:
    def __init__(s,seed):s.a=np.zeros((64,64,3));s.a[:]=NONE;s.r=np.random.default_rng(seed)
    def box(s,o,w,h,d,f):
        """Six sides of a box; f(side, x, y, width) -> colour or None. Soft shade: lighter at the top, darker towards edges and the bottom."""
        u,v=o
        for side,x0,y0,sw,sh in(('top',d,0,w,d),('bottom',d+w,0,w,d),('right',0,d,d,h),('front',d,d,w,h),('left',d+w,d,d,h),('back',2*d+w,d,w,h)):
            for y in range(sh):
                for x in range(sw):
                    c=f(side,x,y,sw)
                    if c is None:continue
                    k=1.03 if side=='top' else .84 if side=='bottom' else 1.03-.10*y/max(sh-1,1)-(.045 if x in(0,sw-1) else 0)-(.03 if side in('left','right') else 0)
                    s.a[v+y0+y,u+x0+x]=np.clip(np.asarray(c,float)*k*(1+.012*(s.r.random()-.5)*2),1,254)
def fringe(style,x):
    """How far the hair comes down on the forehead in column x (0..7)."""
    return dict(full=[4,3,3,3,3,3,3,4],see=[4,3,2,3,2,3,3,4],comma=[4,2,1,1,2,3,4,4],side=[4,4,3,3,2,2,2,4],down=[4,4,3,4,3,4,3,4],up=[2,1,1,1,1,1,1,2],mid=[4,3,2,1,1,2,3,4],buzz=[1,1,1,1,1,1,1,1],perm=[3,2,3,2,2,3,2,3],none=[0]*8)[style][x]
def person(seed,sex,hair,cut,length,outfit,c1,c2,c3,extra='',eye=None,tone=None,shoe=None):
    """length: short, bob, long, twin, pony, bun, perm. extra: words from mask, glasses, phones, beret, cap, visor, cat, bear, dino, scarf, pack, blush, beard, helmet, hat, badge."""
    s=Skin(seed);r=s.r;sk=SK[r.integers(3) if tone is None else tone];H=HAIR[hair];E=A(*(eye or [(70,48,40),(58,60,84),(96,64,44),(64,84,78)][seed%4]));X=extra.split();H2=H*.80;hi=np.clip(H*1.22+8,0,255);c1,c2,c3=A(*c1),A(*c2),A(*c3);shoe=A(*(shoe or [(238,238,240),(44,42,46),(110,80,60),(226,222,212)][seed%4]))
    lon=length in('bob','long','twin','pony');back={'short':6,'bob':8,'long':8,'twin':8,'pony':7,'bun':6,'perm':7}[length]
    strand=lambda x,y:H*(1.05 if (x*3+y+seed)%5==0 else .92 if (x*2+y*3+seed)%7==0 else 1.)
    def head(d,x,y,w):
        if d=='top':return hi if 2<=x<=4 and y in(3,4) else strand(x,y)
        if d=='bottom':return sk*.92
        if d=='back':return (hi*.97 if y==2 and 1<x<6 else strand(x,y)) if y<back else sk*.95
        if d in('left','right'):
            q=x if d=='left' else 7-x                                                      # 0 = beside the face
            side=8 if length in('bob','long','twin') else 5 if length!='short' else 4
            if q>=2 and y<max(side,back-1 if q>4 else side) or y<fringe(cut,7 if d=='left' else 0)+(cut!='buzz') and q<2 and (y<3 or q>0 or lon):return hi*.96 if y==2 else strand(x,y)
            return sk*.93 if q==3 and y in(4,5) else sk
        f=fringe(cut,x)
        if y<f:return (hi if y==1 and 1<x<6 else H2 if y==f-1 and x%2 else strand(x,y))
        if y==f and f>1:base=sk*.93
        else:base=sk
        if x in(1,2,5,6) and y in(4,5):                                                    # as in the game's own skins: white outside, pupil inside
            outer=x in(1,6);tall=(seed*7//3)%3!=0
            if y==4:return A(250,250,252) if outer else E*.55
            if tall:return A(238,236,242) if outer else E*1.15+14
            return sk*.97
        if y==3 and x in(1,2,5,6) and sex=='m' and f<3:return H*.7+sk*.3
        if y==6 and x in(1,6) and ('blush' in X or sex=='f'):return sk*A(1.,.86,.86)
        if y==6 and x in(3,4) and 'mask' not in X:return sk*A(.93,.72,.70)
        if 'beard' in X and y>=6 and not(y==6 and x in(3,4)):return H*.45+sk*.55
        return base
    def hat(d,x,y,w):
        q=x if d=='left' else 7-x
        if 'mask' in X and y>=6 and (d=='front' or d in('left','right') and q<3 and (y==6 or q<1)):return c3 if 'cmask' in X else A(34,34,38) if seed%2 else A(240,242,246)
        if 'glasses' in X:
            g=[A(64,56,60),A(150,112,70),A(120,116,124)][seed%3]
            if d=='front' and y==4 and x in(0,3,4,7):return g
            if d in('left','right') and y==4 and q<4:return g
        if d=='front' and x in(0,7) and y>2 and length in('long','bob','twin') and not(set(X)&{'cat','bear','dino','helmet'}):return H*(1.06 if y%3 else .96)
        for k,(cc,ear) in dict(cat=(c1,c2),bear=(c1,c2),dino=(c1,c2)).items():
            if k in X:                                                                    # hood with ears or spikes
                if d=='top':return ear if (y in(2,3) and x in(1,6) and k!='dino') else (c2 if k=='dino' and x in(3,4) and y%2 else cc)
                if d=='back':return c2 if k=='dino' and x in(3,4) and y%3!=2 else cc*(.96 if y%4==3 else 1)
                if d in('left','right'):return cc if q>0 or y<1 else cc*.9
                if d=='front':return cc if y==0 or x in(0,7) and y<7 else (A(40,40,44) if k=='dino' and y==1 and x in(1,6) else ear if y==1 and x in(1,6) else None)
                return None
        if 'helmet' in X:
            if d=='bottom':return None
            if d=='front':return c1 if y<2 or y>6 or x in(0,7) else A(60,74,90)*(1.3 if y==3 and x<4 else 1) if y<4 else None
            return c1*(1. if (x+y)%8 else .9) if not(d=='back' and y==3) else c2
        if 'cap' in X or 'hat' in X:
            k=c3 if 'cap' in X else c2
            if d=='top':return k*(1.06 if x in(3,4) else 1)
            if y<3 and d!='bottom':return (c1 if d=='front' and y==1 and x in(3,4) else k*(.86 if y==2 else 1))
            if d=='front' and y==3:return k*.62
        if 'beret' in X:
            if d=='top':return c3*(1.1 if x in(3,4) and y in(3,4) else 1)
            if y<(2 if d!='left' else 3) and d!='bottom':return c3*(.86 if y==1 else 1)
        if 'visor' in X and d!='bottom':
            if d in('front','left','right') and y in(2,3) and (d=='front' or q<5):return c3*(1 if y==2 else .7)
        if 'phones' in X:
            if d=='top' and y in(3,4):return A(44,44,50)
            if d in('left','right') and (x in(3,4) and y<3 or 2<=x<=5 and 3<=y<=5):return c3 if 3<=x<=4 and y==4 else A(50,50,56)
        if length=='perm' and d!='bottom' and (d!='front' or y<fringe(cut,x)) and (d in('top','front') or y<7 and (d=='back' or q>1)):return H*(1.18 if (x+y)%2 else .9)
        if length=='bun' and (d=='top' and 2<=x<=5 and 3<=y<=6 or d=='back' and 2<=x<=5 and y<2):return hi if (x+y)%3==0 else H*1.06
        if length in('twin','pony') and d=='back' and y>0 and (length=='pony' and 2<x<6 or length=='twin' and x in(0,1,6,7)):return H*(1.10 if x%2 else .98) if y!=2 else c3
        if length=='twin' and d in('left','right') and q>4:return H*(1.08 if x%2 else .96) if y!=2 else c3
        if length=='long' and d in('left','right') and (q>0 and y>1 and (q>1 or y>3)):return H*(1.07 if (x+seed)%3==0 else .97)
        if length in('long','bob') and d=='back' and y>1:return H*(1.06 if x%3==0 else .97)
        if 'cap' in X or 'hat' in X or 'beret' in X or 'visor' in X:
            return H*1.04 if d in('left','right','back') and cut!='buzz' and 3<=y<back-1 and (d=='back' or q>3) and (y<back-2 or x%2) else None
        if cut in('none','buzz'):return None
        j=(x*5+seed)%3
        if d=='top':return H*(1.16 if x in(2,3,4) and y in(4,5) else 1.09 if (x+y*2+seed)%3==0 else 1.02)
        if d=='front':
            f=fringe(cut,x)
            return H*(1.12 if y==1 and 1<x<6 else 1.03 if (x+seed)%2 else .97) if y<f-(j==0) or x in(0,7) and y<=f else None
        if d in('left','right') and (y<(5 if q>4 else 3 if q>1 else 2+(j>0))-(j==1) or q>4 and lon):return H*(1.08 if y==2 else 1.02 if (x+y)%2 else .96)
        if d=='back' and y<back-(j==0):return H*(1.10 if y==2 and 1<x<6 else 1.02 if (x+y+seed)%3 else .95)
    skirt=outfit in('uniform_f','dress','hanbok_f','knit_skirt','sailor','tee_skirt');slv=dict(tee=4,tee_skirt=4,overall=4,dress=4,jersey=5,apron=5,ajumma=6).get(outfit,10);W=A(248,248,248);JEAN=A(92,116,150)
    def torso(d,x,y,w):
        fr=d=='front';bk=d=='back';mid=fr and x in(3,4)
        if d=='top':return c1
        if d=='bottom':return c3
        if outfit=='hood':
            if fr and x in(2,5) and 0<y<4+(x==5):return W
            if fr and 7<=y<=9 and 1<=x<=6:return c1*(.80 if y==7 or x in(1,6) else .92)
            if fr and y in(4,5) and 2<=x<=5 and seed%3==0:return c2
            return c1*(.86 if y>=11 else 1)
        if outfit=='sweat':
            if y==0 and fr and 2<=x<=5:return c1*.82
            if fr and y in(3,4) and 2<=x<=5:return c2 if (x+y*(seed%2+1))%3 else c1*.7
            if y>=11:return c1*.82
            return c2 if seed%4==0 and y>7 else c1
        if outfit in('uniform_m','uniform_f','suit','cardigan','knit_skirt'):
            shirt=W if outfit!='suit' or seed%2 else c2
            if fr:
                v=[4,5,5,4][(x-2)] if 2<=x<=5 else 0
                if mid and y<(9 if outfit in('cardigan','knit_skirt') else 6):
                    if outfit=='uniform_f':return c2 if y in(0,1) or y==2 and x==3 else shirt
                    if outfit in('uniform_m','suit') :return c2*(1.18 if y%2 and outfit=='uniform_m' else 1)
                    return shirt
                if x in(2,5) and y<3:return shirt*.97 if y<2 else c1*.8
                if x in(2,5) and y<6:return c1*.82
                if y==3 and x==6 and 'uniform' in outfit:return A(230,200,104)
                if y in(7,9) and x==4:return A(226,196,110) if 'uniform' in outfit else c1*.6
            return c1*(.90 if y==8 and fr and x in(1,6) else 1)
        if outfit=='sailor':
            if fr and (y==0 and x in(2,3,4,5) or y==1 and x in(3,4)):return sk
            if y<3 or fr and y==3 and x in(3,4):return (c2 if mid and y>1 else W if y==2 and (d!='front' or x in(1,6)) else c1)
            return W
        if outfit=='padding':
            if fr and mid and x==3:return c1*1.7+20
            if fr and y==3 and x==6:return W
            return c1*(1.20 if y%3==0 else .92 if y%3==2 else 1.05)
        if outfit=='track':
            if fr and x==3 and y<11:return W*.92
            if y in(4,5) and (fr or bk) :return c2 if y==4 else c1
            if fr and y==2 and x==6:return W
            return c1
        if outfit in('dress','ajumma'):
            if fr and y==0 and x in(2,3,4,5):return sk
            if (x*3+y*5+seed)%7==0:return c2
            if (x*3+y*5+seed)%7==3 and outfit=='ajumma':return A(250,214,110)
            return c1*(.8 if y==7 and outfit=='dress' else 1)
        if outfit in('hanbok_f','hanbok_m'):
            top=5 if outfit=='hanbok_f' else 9
            if y<top:
                if fr and (x-2==y or x==5-y and y<2):return W
                if fr and x==4 and 2<=y or fr and y==3 and x in(4,5):return c3
                return c1
            return c2*(.90 if x%2 else 1)
        if outfit=='hike':
            if fr and x==4 and y<11:return c2*.7
            if 'pack' in X and fr and x in(1,6):return A(52,54,60)
            if bk and 'pack' in X:return c3*(.85 if y%4==3 else 1)
            return c1 if y>3 else c2
        if outfit in('denim','leather','trench'):
            if mid and y<(12 if outfit!='trench' else 5):return c2*(.96 if x==3 else 1)
            if outfit=='trench' and y in(7,):return c1*.66 if not mid else A(200,170,110)
            if fr and x in(2,5) and y<4:return c1*.80
            if fr and y in(4,) and x in(1,6):return c1*.78
            return c1*(.94 if outfit=='denim' and (x+y)%3==0 else 1)
        if outfit=='overall':
            if (fr and 2<=x<=5 and y>3) or y>6:return c2*(.88 if fr and y==5 and x in(3,4) else 1)
            if x in(1,6) and (fr or bk):return c2 if y!=4 else A(232,206,120)
            return c1 if y%2 else W
        if outfit in('tee','tee_skirt'):
            if fr and y==0 and 2<=x<=5:return sk if x in(3,4) else c1*.86
            if fr and 3<=y<=6 and 2<=x<=5:return [c2,c2*.8,W][(x*2+y+seed)%3] if seed%2 else c1 if (x+y)%2 else c2
            return c1 if y<10 or seed%2 else c3
        if outfit=='shirt':return c1*(.88 if fr and x==4 else 1) if not(fr and y==0 and mid) else sk
        if outfit=='jersey':
            if fr and x==3:return c2
            if (fr or bk) and 3<=y<=6 and x in(2,5,4):return c2
            return c1*(.93 if x%2 else 1)
        if outfit=='vest':
            if fr and mid and y<9:return W if y<3 else c1*.9
            if y in(4,8):return c2
            return c1
        if outfit=='apron':
            if fr and (y>2 and 1<=x<=6 or y<=2 and x in(2,5)):return c1*(.86 if y==7 and 2<x<6 else 1) if not(y==4 and x==5) else W
            if bk and (x in(2,5) and y<6 or y==6):return c1
            return c2
        if outfit=='gown':
            if mid and y<7:return c2 if y>1 else sk
            if fr and y==4 and x in(5,6):return c2*.8
            return W
        if outfit=='chef':return A(250,250,250) if not(fr and x in(2,5) and y%3==1) else A(90,90,96)
        if outfit=='police':
            if mid and y<6:return A(28,32,44)
            if fr and y==3 and x==5:return A(236,204,90)
            if y==10:return A(26,26,30) if not mid else A(214,190,120)
            return c1
        if outfit=='camo':return [c1,c2,c3,c1*.8][(x*5+y*3+(x*y)%4+(d=='back')*2)%4]
        if outfit=='onesie':return c2 if fr and 2<=x<=5 and y>2 else c1
        return c1
    def jacket(d,x,y,w):
        """Second layer: open coats, hoods, pockets, collars, hems, bags."""
        fr=d=='front';bk=d=='back';side=d in('left','right');wall=fr or bk or side
        if 'scarf' in X and wall and y<2+(fr and x==5)*4:return c3*(.88 if (x+y)%2 else 1.06)
        if length=='long' and bk and y<5+(x*3+seed)%2 and 0<x<7:return H*(1.05 if x%2 else .95)
        if length=='long' and fr and (x in(0,7) and y<6 or x in(1,6) and y<4+seed%2):return H*(1.05 if (x+y)%3 else .95)
        if 'pack' in X:
            if bk and 1<=y<=10 and 0<x<7:return c3*(.74 if y in(1,6) or x in(1,6) else 1.08 if y==8 and x in(3,4) else 1)
            if fr and x in(1,6) and y<8:return c3*(.85 if y%3==2 else 1)
        if 'lanyard' in X and fr:
            if y<5 and x in(2+(y>2),5-(y>2)):return c3
            if y in(5,6) and x in(3,4):return W if y==5 or x==3 else A(120,150,200)
        if outfit=='hood':
            if bk and y<5 and (0<x<7 and y<4 or 1<x<6):return c1*(.78 if y==4 or x in(1,6) else 1.02)
            if side and y<1 or fr and y==0 and x in(0,1,6,7) or fr and y==1 and x in(1,6):return c1*.92
            if fr and x in(2,5) and 1<=y<4+(x==5):return W
            if fr and 7<=y<=9 and (1<=x<=6 and y>7 or 2<=x<=5):return c1*(.84 if y==7 or x in(1,6) else .96)
            if wall and y==11:return c1*.84
        if outfit=='sweat':
            if wall and y>=11 or wall and y==0 and (not fr or x in(0,1,6,7)):return c1*.84
            if fr and y in(3,4) and 2<=x<=5 and (x+y*(seed%2+1))%3:return c2
        if outfit in('padding','denim','leather','trench','cardigan','suit','uniform_m','uniform_f','hike','gown') and wall and not(fr and x in(3,4)) and y<11+(outfit in('padding','trench','gown')):
            if fr and x in(2,5):return c1*(.80 if y%5==4 else 1.10) if y<(4 if outfit in('denim','leather') else 6) and not outfit in('padding','hike') else torso(d,x,y,w)
            return torso(d,x,y,w)*(1.04 if y==0 else .90 if y in(7,8) and fr and x in(0,1,6,7) and y==8 else 1)
        if outfit=='padding' and fr and y>1:return torso(d,x,y,w)
        if outfit in('uniform_m','uniform_f','suit') and fr and x in(3,4) and y<(6 if outfit!='uniform_f' else 2):return c2*(1.12 if y==0 else 1)
        if outfit=='sailor' and (wall and y<2 and not(fr and 2<=x<=5) or fr and y==2 and x in(2,5) or fr and y==3 and x in(3,4)):return c2 if y==3 or fr and y==2 else c1
        if outfit=='track' and wall and (y==0 or y==11):return c1*.82 if y else W
        if outfit=='apron' and (fr and y>2 and 1<=x<=6 or fr and y<=2 and x in(2,5) or bk and (y==6 or x in(2,5) and y<6)):return torso(d,x,y,w)*(1.06 if y==7 and 1<x<6 else 1)
        if outfit in('vest','police') and wall and y<10 and not(fr and x in(3,4) and y<2):return torso(d,x,y,w)
        if outfit=='overall' and (fr and 2<=x<=5 and y>3 or x in(1,6) and (fr or bk) or wall and y>8):return torso(d,x,y,w)
        if outfit in('tee','shirt','jersey','ajumma','tee_skirt','chef','camo'):
            if wall and y in(9,10) and not(outfit=='tee_skirt' and y==10):return torso(d,x,y,w)*(.86 if y==10 else 1)
            if outfit in('shirt','jersey','ajumma') and wall and y==0 and not(fr and x in(3,4)) or outfit=='shirt' and fr and y==1 and x in(2,5):return c1*1.06
            if outfit=='shirt' and fr and x==5 and y in(3,4):return c1*.93
            if outfit=='tee' and fr and 3<=y<=6 and 2<=x<=5 and seed%2:return torso(d,x,y,w)
        if outfit=='knit_skirt' and wall and y<10 and not(fr and x in(3,4)):return torso(d,x,y,w)
        if outfit=='dress' and wall and y in(6,7):return c2 if y==7 else c1*1.05
        if skirt and y>=10 and wall:return legs(d,x%4,0,4)
    def arm(d,x,y,w):
        if outfit in('uniform_m','uniform_f','suit','cardigan','knit_skirt') and y==9:return W
        if d=='bottom' or y>=(slv if slv<10 else 10):return sk
        base=c1
        if outfit=='overall':base=c1 if y%2 else W
        if outfit=='apron':base=c2
        if outfit in('sailor',):base=W if y<8 else c1
        if outfit in('gown','chef'):base=W
        if outfit=='vest':base=W
        if outfit=='padding':base=c1*(1.20 if y%3==0 else .92 if y%3==2 else 1.05)
        if outfit=='track' and (d in('left','right') and x in(1,2)):base=W
        if outfit=='hike' and y<4:base=c2
        if outfit=='jersey' and y>=4:base=c2
        if outfit=='sweat' and seed%4==0 and y>6:base=c2
        if outfit=='camo':base=[c1,c2,c3,c1*.8][(x*5+y*3)%4]
        if outfit in('dress','ajumma') and (x*3+y*5+seed)%7==0:base=c2
        if outfit=='hanbok_f' and y in(1,3,5) and seed%2:base=[c2,A(250,214,110),A(120,180,220)][y//2]
        return base*(.84 if y==slv-1 and d!='top' else 1)
    def sleeve(d,x,y,w):
        if d=='bottom':return None
        if d=='top':return arm(d,x,y,w)*1.03 if outfit not in('dress',) else None
        e=slv if slv<10 else 10
        if outfit in('padding','trench','leather','denim','gown','cardigan','suit','uniform_m','uniform_f','knit_skirt','hike'):return arm(d,x,y,w)*(.84 if y==8 else 1) if y<9 else None
        if outfit in('hood','sweat','track','shirt','sailor','chef','camo','police'):return arm(d,x,y,w)*(.86 if y==e-1 else 1.05 if y<2 else 1) if y<2 or e-3<y<e else None
        return arm(d,x,y,w)*(.88 if y==e-1 else 1) if y<e and (y<1 or y>e-3) else None
    def legs(d,x,y,w):
        if d=='top':return c3
        if d=='bottom':return shoe*.6
        if skirt:
            L=dict(uniform_f=4,dress=5,hanbok_f=10,knit_skirt=4,sailor=4,tee_skirt=4)[outfit];k=c2 if outfit=='hanbok_f' else c1 if outfit=='dress' else c3
            if y<L:return k*((.86 if x%2 else 1.04) if not(outfit=='uniform_f' and y==2) else 1.2)
            if y>=11 or y==10 and seed%2:return shoe
            if outfit=='hanbok_f' or y>=(8 if seed%3 else 6):return W if seed%2 or outfit=='hanbok_f' else A(44,42,48)
            return sk
        if y>=10:return shoe*(1 if y==10 else .9 if x%3 else .75)
        if outfit=='padding' and y<6 and False:return c1
        base=c3
        if outfit=='track':base=c1 if not(d in('left','right') and x in(1,2)) else W
        if outfit=='overall':base=c2
        if outfit=='camo':base=[c1,c2,c3,c1*.8][(x*5+y*3+2)%4]
        if outfit=='ajumma' and (x*5+y*3+seed)%6==0:base=c2
        if outfit=='onesie':base=c1
        if 'jean' in X:base=JEAN*(1.10 if d=='front' and y in(4,5) and x in(1,2) else 1)
        if 'short' in X and y>4:return sk if y<8 else W
        return base*(.92 if y==9 else 1)
    def pants(d,x,y,w):
        if d=='bottom':return shoe*.5
        if d=='top':return None
        if y==11:return A(244,244,242) if sum(shoe)<620 and seed%2 else shoe*.72                # sole
        if y==10 and d=='front':return shoe*1.08
        if outfit in('padding','trench','gown') and y<(6 if outfit!='gown' else 4):return torso('back',x%2+1,y,8)*(1 if outfit=='padding' else .97)
        if skirt:
            L=dict(uniform_f=4,dress=5,knit_skirt=4,sailor=4,tee_skirt=4).get(outfit,4)
            if y<=L:return legs(d,x,min(y,L-1),w)*(1.04 if y<L else .86)
            return None if y!=(8 if seed%3 else 6) else legs(d,x,y,w)*1.03
        if 'short' in X:return legs(d,x,y,w)*(.9 if y==4 else 1) if 2<y<5 else None
        if y in(8,9):return legs(d,x,8,w)*(.86 if y==9 else 1)                               # hem over the shoe
        if y in(1,2,3) and d in('left','right') and x in(1,2) and outfit in('hike','camo','track','overall') :return legs(d,x,y,w)*(.88 if y==3 else 1.05)
    s.box((0,0),8,8,8,head);s.box((32,0),8,8,8,hat);s.box((16,16),8,12,4,torso);s.box((16,32),8,12,4,jacket)
    for o in((40,16),(32,48)):s.box(o,4,12,4,arm)
    for o in((40,32),(48,48)):s.box(o,4,12,4,sleeve)
    for o in((0,16),(16,48)):s.box(o,4,12,4,legs)
    for o in((0,32),(0,48)):s.box(o,4,12,4,pants)
    return s.a.astype(np.uint8),sex=='f'
P_=dict(cream=(246,238,222),white=(246,246,248),black=(46,46,52),grey=(150,152,160),char=(78,80,90),navy=(48,60,96),sky=(158,196,228),blue=(74,112,176),mint=(168,220,204),green=(86,130,98),forest=(54,86,70),pink=(248,190,202),rose=(226,120,142),red=(202,64,62),wine=(126,44,60),orange=(240,146,76),mus=(232,184,84),yellow=(250,220,120),lav=(196,180,228),purple=(118,92,164),beige=(222,202,172),camel=(190,146,100),brown=(118,86,66),khaki=(134,132,96))
def cast():
    """The painted people: sixteen in working clothes first, then passers-by."""
    p=P_;o=[];add=lambda *a,**k:o.append(person(200+len(o),*a,**k))
    # staff: convenience shop, mart, cafe, kitchen, clinic, police, garage, gym, hair, bank ...
    add('m','black','comma','short','vest',p['forest'],p['yellow'],p['char'],'badge');add('f','choco','see','pony','vest',p['purple'],p['yellow'],p['char'],'blush');add('m','black','down','short','apron',p['red'],p['white'],p['black']);add('f','brown','see','bun','apron',p['forest'],p['cream'],p['black'],'blush')
    add('m','brown','side','short','apron',p['brown'],p['black'],p['black'],'glasses');add('f','black','full','bob','apron',p['navy'],p['white'],p['char']);add('m','black','up','short','chef',p['white'],p['white'],p['black'],'hat');add('f','black','side','pony','gown',p['white'],p['sky'],p['char'],'glasses')
    add('m','black','side','short','gown',p['white'],p['mint'],p['navy'],'mask');add('m','black','buzz','short','police',(66,96,150),p['black'],(36,40,56),'cap');add('m','choco','up','short','overall',p['grey'],p['navy'],p['navy'],'cap');add('m','black','up','short','track',p['black'],p['red'],p['black'])
    add('f','ash','mid','long','cardigan',p['black'],p['white'],p['black']);add('f','black','side','bob','suit',p['navy'],p['rose'],p['navy']);add('m','black','comma','short','suit',p['char'],p['blue'],p['char'],'glasses');add('f','choco','perm','perm','ajumma',p['rose'],p['white'],p['purple'],'visor',shoe=(236,120,150))
    add('f','black','side','pony','police',(66,96,150),p['black'],(36,40,56),'cap')
    # hoods and sweatshirts
    for q in(('m','black','down','short','hood','black','white','char','mask'),('f','brown','see','long','hood','lav','white','char','blush'),('m','brown','comma','short','hood','cream','brown','black','jean'),('f','black','full','bob','hood','pink','white','grey','phones blush'),('m','ash','down','short','hood','navy','sky','char','phones'),
             ('f','pink','see','twin','hood','white','pink','black','blush'),('m','black','perm','perm','hood','green','cream','khaki','glasses'),('m','blond','mid','short','hood','grey','black','black',''),('m','black','comma','short','sweat','cream','navy','navy','jean'),('f','choco','see','long','sweat','mint','white','char','short blush'),
             ('m','brown','side','short','sweat','navy','white','beige','glasses'),('f','ash','full','bob','sweat','rose','cream','grey','beret blush'),('m','black','up','short','sweat','grey','red','black','cap'),('m','blue','down','short','sweat','black','lav','char','mask'),('f','brown','side','bun','sweat','yellow','orange','grey','jean blush'),
             # everyday
             ('f','brown','see','long','denim','blue','white','black','blush'),('m','black','down','short','tee','mint','white','black','pack'),('f','black','full','bob','cardigan','camel','cream','brown','blush'),('m','ash','comma','short','shirt','black','black','black',''),('f','blond','see','twin','sweat','sky','white','white','blush'),
             # school
             ('m','black','down','short','uniform_m','navy','wine','grey',''),('f','black','see','long','uniform_f','navy','red','char','blush'),('m','brown','comma','short','uniform_m','char','blue','char','glasses'),('f','choco','full','bob','uniform_f','wine','navy','grey','blush'),('m','black','up','short','uniform_m','forest','yellow','grey','pack'),
             ('f','brown','see','pony','uniform_f','beige','brown','brown','blush'),('f','black','full','twin','sailor','navy','red','navy','blush'),('m','black','perm','perm','cardigan','navy','white','grey',''),
             # winter
             ('m','black','down','short','padding','black','white','char','mask'),('f','brown','see','long','padding','white','grey','black','blush'),('m','choco','side','short','padding','navy','white','black','cap'),('f','black','full','bob','padding','beige','white','char','scarf'),('m','grey','side','short','padding','forest','white','black','glasses'),
             ('f','ash','mid','long','trench','beige','white','black','scarf'),('m','black','comma','short','trench','camel','black','black',''),('m','brown','mid','short','trench','char','cream','black','glasses scarf'),
             # sport, street
             ('m','black','up','short','track','navy','white','navy',''),('f','brown','see','pony','track','black','pink','black','blush'),('m','red','down','short','track','red','white','red','cap'),('m','black','comma','short','denim','blue','white','black',''),('f','blond','mid','long','denim','sky','white','white','blush'),
             ('m','black','mid','short','leather','black','white','black',''),('f','lav','see','bob','leather','black','lav','black','beret'),('m','black','buzz','short','leather','brown','grey','char','beard'),('m','white','down','short','leather','black','grey','black','mask'),('m','brown','comma','short','tee','white','blue','char','jean'),
             ('f','choco','see','long','tee_skirt','cream','rose','black','blush'),('m','black','perm','perm','tee','black','yellow','khaki','short'),('f','mint','full','twin','tee_skirt','black','mint','black','phones'),('m','black','down','short','jersey','white','navy','grey','cap'),('f','black','side','pony','jersey','white','red','char','cap jean blush'),
             # neat
             ('m','black','side','short','suit','black','wine','black',''),('m','grey','side','short','suit','char','navy','char','glasses'),('f','black','mid','long','suit','cream','white','cream',''),('m','brown','comma','short','shirt','sky','white','beige',''),('m','black','comma','short','cardigan','beige','white','brown','glasses'),
             ('f','brown','see','bun','cardigan','lav','white','grey','jean blush'),('f','black','see','long','knit_skirt','rose','white','brown','blush'),('f','choco','full','bob','knit_skirt','green','white','beige','beret'),('f','brown','side','long','dress','white','rose','white','blush'),('f','black','see','bun','dress','navy','white','navy',''),
             ('f','pink','full','long','dress','lav','white','lav','blush'),('f','brown','see','twin','overall','rose','blue','blue','blush'),('m','brown','down','short','overall','green','navy','navy',''),
             # older people, riders, soldier
             ('f','grey','perm','perm','ajumma','purple','pink','navy','visor'),('m','grey','up','short','hike','red','char','char','cap pack'),('f','choco','perm','perm','hike','pink','purple','black','visor pack'),('m','white','none','short','hike','blue','orange','khaki','cap'),('f','black','mid','bun','cardigan','wine','white','black','jean'),('f','black','mid','long','trench','black','white','black','blush'),
             ('m','black','side','short','tee','navy','white','beige','short glasses'),('m','black','up','short','hood','orange','white','black','cap'),('m','black','buzz','short','camo','khaki','forest','brown','cap'),
             # more school, office, street
             ('m','choco','see','short','uniform_m','grey','navy','navy','blush'),('f','brown','mid','long','uniform_f','grey','rose','navy','glasses'),('m','black','full','short','track','blue','white','blue','glasses'),('f','black','see','bob','track','wine','white','wine','blush'),('f','black','see','pony','track','green','white','green','pack'),
             ('m','black','comma','short','shirt','white','white','navy','lanyard'),('f','brown','mid','long','shirt','sky','white','char','lanyard'),('m','brown','up','short','shirt','pink','white','black','glasses lanyard'),('f','choco','side','bob','suit','beige','white','beige','lanyard'),('m','black','see','short','trench','navy','grey','char','scarf'),
             ('m','lav','comma','short','hood','lav','purple','black',''),('f','red','see','long','hood','black','red','black','blush'),('m','mint','down','short','hood','white','mint','char','phones'),('f','blue','full','twin','hood','sky','blue','white','blush'),('m','red','mid','short','leather','wine','black','black',''),
             ('f','white','see','long','leather','white','pink','white','blush'),('m','pink','comma','short','cardigan','pink','white','white',''),('f','black','full','long','cardigan','mint','cream','blue','glasses blush'),('m','choco','down','short','sweat','beige','brown','brown','scarf'),('f','blond','full','bob','sweat','wine','cream','black','beret blush'),
             ('f','black','full','bob','shirt','white','white','black','glasses jean blush'),('m','brown','see','short','padding','camel','white','char','scarf'),('m','black','down','short','jersey','red','white','white','cap'),('m','blond','up','short','jersey','navy','yellow','white',''),('m','choco','perm','perm','overall','cream','brown','brown','glasses'),
             ('m','grey','side','short','hike','forest','beige','brown','beard cap'),('f','brown','see','pony','tee','rose','white','grey','jean pack'),('f','ash','side','bun','padding','lav','white','char','scarf blush'),('m','black','comma','short','padding','red','white','black','phones'),('f','lav','mid','long','knit_skirt','cream','lav','lav','beret blush')):
        add(*q[:5],p[q[5]],p[q[6]],p[q[7]],q[8])
    return o
def extra():
    """Skins put into skins_extra/ by hand (64 x 64 or old 64 x 32 PNG); they take the places of painted passers-by."""
    o=[]
    for f in sorted((Path(__file__).parent/'skins_extra').glob('*.png')):
        a=readpng(f.read_bytes())
        if a.shape[1]!=64 or a.shape[0] not in(32,64):print('skipped, not 64 x 64:',f.name);continue
        if a.shape[0]==32:                                                                 # old layout: the left limbs are the right ones mirrored
            b=np.zeros((64,64,4),np.uint8);b[:32]=a
            for (u,v),(p,q) in(((0,16),(16,48)),((40,16),(32,48))):
                for x,y,w,h,t in((4,0,4,4,4),(8,0,4,4,8),(0,4,4,12,8),(4,4,4,12,4),(8,4,4,12,0),(12,4,4,12,12)):b[q+y:q+y+h,p+t:p+t+w]=a[v+y:v+y+h,u+x:u+x+w][:,::-1]
            a=b
        slim=bool((a[20:32,54:56,3]<128).all());c=a[...,:3].copy();c[a[...,3]<128]=NONE;m=np.zeros((64,64),bool);m[:16,:32]=1;m[16:32,:56]=1;m[48:,16:48]=1;c[m&(c==NONE).all(-1)]=0
        if slim:c[20:32,54:56]=NONE;c=widen(c)
        o.append((c,slim))
    return o
STAFF=9+17
def sheet():
    """Picture of all skins and which of them have slim arms."""
    L=default()+cast();E=extra()[:N-STAFF];L[N-len(E):N]=E;print('skins',len(L),'of them from skins_extra',len(E));L=L[:N];assert len(L)==N;im=np.zeros((256,2048,3),np.uint8)
    for i,(a,_) in enumerate(L):im[i//32*64:i//32*64+64,i%32*64:i%32*64+64]=a
    return im,[int(s) for _,s in L]
POLICE=[18,25];STREET=[i for i in range(9)]+list(range(26,N))
ROLE=dict(shop=[9,10,11,12],cafe=[12,13],cook=[15,11],doctor=[16,17],repair=[19],coach=[20],hair=[21],office=[22,23],market=[24])
def look(im,k=5):
    """Everybody from the front, both layers, for a quick look."""
    o=np.full((8*36,16*20,3),200,np.uint8)
    for i in range(N):
        a=im[i//32*64:i//32*64+64,i%32*64:i%32*64+64];c=np.full((32,16,3),200,np.uint8)
        for(x,y,w,h),(u,v),(p,q) in(((4,0,8,8),(8,8),(40,8)),((4,8,8,12),(20,20),(20,36)),((0,8,4,12),(44,20),(44,36)),((12,8,4,12),(36,52),(52,52)),((4,20,4,12),(4,20),(4,36)),((8,20,4,12),(20,52),(4,52))):
            for uu,vv in((u,v),(p,q)):t=a[vv:vv+h,uu:uu+w];m=~(t==NONE).all(-1);c[y:y+h,x:x+w][m]=t[m]
        y,x=i//16*36+2,i%16*20+2;o[y:y+32,x:x+16]=c
    return o.repeat(k,0).repeat(k,1)
def solid(im,path,ids=None,cols=16,k=5.2):
    """Bodies seen from the front left and from behind, with the second layer standing off as in the game."""
    import cairo;ids=list(range(N)) if ids is None else ids;R=-(-len(ids)//cols);cw,ch=int(24*k),int(40*k);S=cairo.ImageSurface(cairo.FORMAT_RGB24,cw*cols,ch*R);c=cairo.Context(S);c.set_source_rgb(.72,.76,.80);c.paint();c.set_antialias(cairo.ANTIALIAS_NONE)
    P=[((0,28,0),(8,8,8),(0,0),(32,0),.5),((0,18,0),(8,12,4),(16,16),(16,32),.28),((-6,18,0),(4,12,4),(40,16),(40,32),.27),((6,18,0),(4,12,4),(32,48),(48,48),.27),((-2,6,0),(4,12,4),(0,16),(0,32),.26),((2,6,0),(4,12,4),(16,48),(0,48),.26)]
    for n,i in enumerate(ids):
        a=im[i//32*64:i//32*64+64,i%32*64:i%32*64+64];q=[];th=np.radians(-32 if (n%2==0 or len(ids)>64) else 148);ct,st=np.cos(th),np.sin(th);ph=np.radians(14);cp,sp=np.cos(ph),np.sin(ph)
        def pr(p):x,y,z=p;x,z=x*ct+z*st,-x*st+z*ct;return x,y*cp-z*sp,y*sp+z*cp
        for (cx,cy,cz),(w,h,d),b,o,g in P:
            for (u,v),e in((b,0),(o,g)):
                for nm,u0,v0,sw,sh,f,nn in(('front',d,d,w,h,lambda x,y:(x-w/2,h/2-y,d/2),(0,0,1)),('back',2*d+w,d,w,h,lambda x,y:(w/2-x,h/2-y,-d/2),(0,0,-1)),('right',0,d,d,h,lambda x,y:(-w/2,h/2-y,x-d/2),(-1,0,0)),('left',d+w,d,d,h,lambda x,y:(w/2,h/2-y,d/2-x),(1,0,0)),('top',d,0,w,d,lambda x,y:(x-w/2,h/2,y-d/2),(0,1,0))):
                    if pr(nn)[2]<=0 and not e:continue
                    lum_=dict(front=1.,back=.92,right=.82,left=.80,top=1.08)[nm]
                    for y in range(sh):
                        for x in range(sw):
                            t=a[v+v0+y,u+u0+x]
                            if tuple(t)==NONE:continue
                            z=[pr([m+s_*(1+2*e/l) for m,s_,l in zip((cx,cy,cz),f(x+dx,y+dy),(w,h,d))]) for dx,dy in((0,0),(1,0),(1,1),(0,1))];q.append((sum(p[2] for p in z)/4+(.02 if e else 0),z,np.clip(t/255*lum_,0,1)))
        q.sort(key=lambda t:t[0]);ox,oy=(n%cols+.5)*cw,(n//cols+1)*ch-4*k
        for _,z,t in q:c.set_source_rgb(*t);[c.line_to(ox+p[0]*k,oy-p[1]*k) for p in z];c.close_path();c.fill_preserve();c.set_line_width(.7);c.stroke()
    S.write_to_png(str(path))
if __name__=='__main__':
    import importlib;S=importlib.import_module("sheet");im,slim=sheet();S.png(Path('/tmp/people.png'),look(im));T=Path('/tmp');solid(im,T/'people3d.png');solid(im,T/'near.png',[i for i in(27,28,34,42,48,55,60,97) for _ in(0,1)],8,11);print(sum(slim),'slim')
