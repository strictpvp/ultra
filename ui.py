"""Pictures of the screen display: texts, digits, weapon outlines, the controls (coverage in one channel), and the map of the whole world."""
import math
from pathlib import Path
import numpy as np,cairo
import guns,town
T=town.T;W=Path(__file__).parent/'city/work';FONT='Noto Sans CJK KR'
PROMPT=['우클릭으로 앉기','우클릭으로 음료 뽑기','우클릭으로 계산대 열기','우클릭으로 차에 타기','우클릭으로 오토바이 타기','우클릭으로 내리기','이동키를 누르면 일어나기','Q를 눌러 재장전','우클릭으로 물건 집기','음료를 마셔서 체력을 회복했습니다','병원에서 깨어났습니다','우클릭으로 보트 타기','우클릭으로 자전거 타기','우클릭으로 킥보드 타기','그림자를 껐습니다','그림자를 켰습니다','우클릭으로 옆자리에 타기','우클릭으로 뒤에 타기',
    '무적을 껐습니다','무적을 켰습니다','이제 별이 생기지 않습니다','이제 별이 다시 생깁니다','별을 모두 지웠습니다','날기를 껐습니다','날기를 켰습니다: Space 위로, Shift 아래로','체력을 모두 채웠습니다','가벼운 화면을 켰습니다','원래 화면으로 돌아왔습니다']
HELP=[('걷기',[('W A S D','이동'),('Ctrl','달리기'),('Space','점프, 턱 짚고 오르기'),('Shift','웅크리기, 달리는 중에는 구르기'),('F','1인칭과 3인칭 전환')]),
      ('싸움',[('1 2 3','주 무기, 보조 무기, 맨손'),('좌클릭','발사, 주먹질'),('우클릭','조준, 타기, 앉기, 물건 쓰기'),('Q','재장전')]),
      ('탈것',[('W A S D','가속, 후진, 방향'),('Space','브레이크'),('Shift','내리기 (우클릭도 가능)'),('우클릭','친구가 운전하는 차에 같이 타기')]),
      ('명령어: 채팅에 /trigger 다음에',[(('god','무적'),('fly','날기')),(('heal','체력 채우기'),('weapon','무기 바꾸기')),(('wanted','별 켜고 끄기'),('clear','별 지우기')),(('shadow','그림자'),('lite','렉 걸리면: 가벼운 화면'))])]
def controls():
    """The controls, 860 x 984, twice as large as on a 1080p screen, in the two other channels of the same picture: white writing in the first, keys in the second with their letters cut out, what has the accent colour in both."""
    S=[cairo.ImageSurface(cairo.FORMAT_A8,1024,1024) for _ in 'ab'];C=[cairo.Context(s) for s in S]
    def text(cs,t,x,y,h,bold=False,mid=False):
        for c in cs:
            c.select_font_face(FONT,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL);c.set_font_size(h);w=c.text_extents(t).x_advance;c.move_to(x-(w/2 if mid else 0),y);c.show_text(t)
        return w
    def rect(c,x,y,w,h,r):
        c.new_path()
        for a,b,q in((x+w-r,y+r,-.5),(x+w-r,y+h-r,0),(x+r,y+h-r,.5),(x+r,y+r,1)):c.arc(a,b,r,q*math.pi,(q+.5)*math.pi)
        c.close_path()
    def key(t,x,y):                           # a key cap: a light face on a dimmer edge below
        c=C[1];c.set_font_size(24);c.select_font_face(FONT,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD);w=max(c.text_extents(t).x_advance+22,38);c.set_source_rgba(0,0,0,.45);rect(c,x,y+4,w,36,8);c.fill()
        c.set_operator(cairo.OPERATOR_SOURCE);c.set_source_rgba(0,0,0,.92);rect(c,x,y,w,35,8);c.fill();c.set_operator(cairo.OPERATOR_CLEAR);text([c],t,x+w/2,y+26.5,24,True,True);c.set_operator(cairo.OPERATOR_OVER);c.set_source_rgba(0,0,0,1);return w+6
    def mouse(right,x,y):                       # the button to press is filled
        for c in C[1:]:
            c.set_line_width(2.6);rect(c,x,y,26,38,12);c.stroke();c.move_to(x,y+16);c.line_to(x+26,y+16);c.move_to(x+13,y);c.line_to(x+13,y+16);c.stroke();c.save();rect(c,x,y,26,38,12);c.clip();c.rectangle(x+(13 if right else 0),y,13,16);c.fill();c.restore()
        return 36
    text(C[:1],'조작법',28,54,38,True);y=78
    for head,rows in HELP:
        w=text(C,head,28,y+30,23,True)
        C[0].set_source_rgba(0,0,0,.16);C[0].rectangle(28+w+16,y+21,804-w-16,2);C[0].fill();C[0].set_source_rgba(0,0,0,1);y+=44
        for r in rows:
            if isinstance(r[0],tuple):                  # commands, two beside each other
                for i,(k,t) in enumerate(r):text(C[:1],t,28+i*410+key(k,28+i*410,y)+8,y+27,26)
                y+=43;continue
            k,t=r;x=28
            if k[1:]=='클릭':x+=mouse(k[0]=='우',x,y)
            for q in k.split():x+=key(q,x,y)
            text(C[:1],t,284,y+27,26);y+=43
        y+=6
    out=[]
    for s in S:s.flush();out.append(np.ndarray((1024,s.get_stride()),np.uint8,s.get_data())[:,:1024].copy())
    print('controls',y) if __name__=='__main__' else None;return out
def atlas():
    """1024 x 1024. Rows: prompts (two columns, 512 x 36 each), digits, the rest of the prompts, outlines, weapon names; the controls in the other two channels. Returns the picture and the widths of the prompts."""
    s=cairo.ImageSurface(cairo.FORMAT_A8,1024,1024);c=cairo.Context(s);wide=[]
    def text(t,x,y,h,bold=True,mid=False):
        c.select_font_face(FONT,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL);c.set_font_size(h);w=c.text_extents(t).x_advance;c.move_to(x-(w/2 if mid else 0),y);c.show_text(t);return w
    for i,t in enumerate(PROMPT):wide.append(text(t,i%2*512+4,(i//2*36 if i<10 else 440+(i-10)//2*36 if i<16 else 292+(i-16)//2*36 if i<24 else 788+(i-24)//2*36)+27,24)+8)
    for i in range(10):text(str(i),i*40+20,232,46,mid=True)                                 # digits: 40 x 50 from y 192
    text('/',420,232,40,mid=True);text('km/h',500,230,30,mid=True)
    text('사망',852-54,280,54)
    def shape(x,y,k,parts):
        for p in parts:
            c.new_path();[c.line_to(x+a*k,y-b*k) for a,b in p];c.close_path();c.fill()
    box=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for i,m in enumerate(guns.MODEL):guns.outline(c,i,i%4*252+4,i//4*96+554,240,88);text(m[0],i*146+4,768,24)      # weapons from y 552, four beside each other, 252 x 96; their names from y 744, 146 x 32
    shape(820,712,1.2,[[(20,-14),(24,34),(34,40),(44,36),(54,42),(66,37),(76,40),(86,34),(90,10),(80,-14)]])
    c.set_operator(cairo.OPERATOR_CLEAR);c.set_line_width(2.4)
    for x in(43,64.5,82):c.move_to(820+x*1.2,712-34*1.2);c.line_to(820+x*1.2,712-14*1.2);c.stroke()
    s.flush();a=np.ndarray((1024,s.get_stride()),np.uint8,s.get_data())[:,:1024].copy();ink,cap=controls();return np.stack([a,ink,cap],2),wide
def world():
    """The map outside the town, two pixels per metre, in the colours of the town map."""
    H=T.H;x=T.X0+(np.arange(5120)+.5)/2;s=cairo.ImageSurface(cairo.FORMAT_RGB24,5120,3840);b=np.ndarray((3840,s.get_stride()//4,4),np.uint8,s.get_data())
    for a in range(0,3840,128):                                                # in strips: all at once would need several gigabytes
        r=np.arange(max(a-1,0),min(a+129,3840));X,Z=np.meshgrid(x,T.Z0+(r+.5)/2);h=T.bil(H,X,Z);k=np.s_[a-r[0]:a-r[0]+128];g=[(2*v)[k] for v in np.gradient(h)];h=h[k];l=np.clip(1+(-g[1]*.5-g[0]*.7)*.55,.6,1.35);n=T.noise(X[k],Z[k],1/70.,31,3)
        c=np.empty((*h.shape,3));c[:]=(58,82,62);c=c*(1+.10*n[...,None]);k=T.ss(45,95,h)[...,None];c=c*(1-k)+np.array((104,106,110))*k;c=c*l[...,None];k=T.ss(4.6,3.0,h-T.SEA)[...,None];c=c*(1-k)+np.array((186,170,130))*k;k=T.ss(.5,-.1,h-T.SEA)[...,None];d=np.clip(1+(h-T.SEA)/26,.55,1)[...,None];c=c*(1-k)+np.array((52,104,138))*d*k;b[a:a+128,:5120,:3]=np.clip(c,0,255)[...,::-1]
    s.mark_dirty();q=cairo.Context(s);q.scale(2,2);q.translate(-T.X0,-T.Z0)
    def line(P,w,col):
        q.set_source_rgb(*col);q.set_line_width(w);q.set_line_join(cairo.LINE_JOIN_ROUND);q.new_path();[q.line_to(*p) for p in P.p];P.closed and q.close_path();q.stroke()
    U=town.U
    for n_,x_,y_,z_,t_ in town.PUT:
        if n_[:4]=='tree':q.set_source_rgba(.30,.52,.32,.8);q.arc(x_,z_,2.4,0,7);q.fill()
    for b_ in U['box']:
        if b_[5]-b_[4]>20:q.set_source_rgb(.52,.57,.64);q.rectangle(b_[0],b_[1],b_[2]-b_[0],b_[3]-b_[1]);q.fill()
    a=T.PADS[0];q.set_source_rgb(.36,.42,.48);q.rectangle(a[0],T.RZ,a[2]-a[0],a[3]-T.RZ);q.fill();[(q.rectangle(b[0],b[1],b[2]-b[0],b[3]-b[1]),q.fill()) for b in T.STATIONS]
    for P in[P for _,P in T.ROAD]+T.AROUND:line(P,14,(.20,.24,.28));line(P,11,(.40,.46,.54))
    line(T.RING,31,(.20,.24,.28));line(T.RING,27,(.62,.53,.36));line(T.RING,1.6,(.25,.27,.3))
    for x0,z0,x1,z1,_ in T.RECT:q.set_source_rgb(.23,.27,.32);q.rectangle(x0,z0,x1-x0,z1-z0);q.fill()
    s.flush();return b[:,:5120,2::-1].copy()
if __name__=='__main__':
    import sheet;t=Path('/tmp');a,w=atlas();sheet.png(t/'ui.png',a);m=world();sheet.png(t/'world.png',m[::2,::2]);print(w)
