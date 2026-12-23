"""Pictures of the screen display: texts, digits and weapon outlines (coverage in one channel), and the map of the whole world."""
import math
from pathlib import Path
import numpy as np,cairo
import town
T=town.T;W=Path(__file__).parent/'city/work';FONT='Noto Sans CJK KR'
PROMPT=['우클릭   앉기','우클릭   음료 뽑기','우클릭   계산대 열기','우클릭   차에 타기','우클릭   오토바이 타기','우클릭   내리기','이동키   일어나기','Q   재장전','우클릭   물건 집기','음료를 마셔서 체력을 회복했습니다','병원에서 깨어났습니다','우클릭   보트 타기']
def atlas():
    """1024 x 1024. Rows: prompts (two columns, 512 x 36 each), digits, weapon names, outlines. Returns the picture and the widths of the prompts."""
    s=cairo.ImageSurface(cairo.FORMAT_A8,1024,1024);c=cairo.Context(s);wide=[]
    def text(t,x,y,h,bold=True,mid=False):
        c.select_font_face(FONT,cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL);c.set_font_size(h);w=c.text_extents(t).x_advance;c.move_to(x-(w/2 if mid else 0),y);c.show_text(t);return w
    for i,t in enumerate(PROMPT):wide.append(text(t,i%2*512+4,(i//2*36 if i<10 else 440+(i-10)//2*36)+27,24)+8)
    for i in range(10):text(str(i),i*40+20,232,46,mid=True)                                 # digits: 40 x 50 from y 192
    text('/',420,232,40,mid=True);text('km/h',500,230,30,mid=True)
    for i,t in enumerate(('기관단총','권총','맨손')):text(t,4+i*180,282,26)                    # names from y 254, 180 x 38
    text('쓰러졌습니다',700,280,54)
    def shape(x,y,k,parts):
        for p in parts:
            c.new_path();[c.line_to(x+a*k,y-b*k) for a,b in p];c.close_path();c.fill()
    box=lambda x0,y0,x1,y1:[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    shape(20,372,1,[box(60,20,150,44),box(150,28,196,36),box(130,22,172,42),box(0,22,14,46),box(14,34,60,40),[(74,20),(92,20),(86,-22),(68,-22)],[(112,20),(132,20),(140,-34),(122,-34)],box(80,44,120,50),box(150,44,156,54)])
    shape(260,372,1.25,[box(20,20,104,42),[(24,20),(52,20),(42,-26),(14,-26)],[(52,20),(70,20),(66,6),(52,6)],box(92,42,98,47),box(24,42,30,46)])
    shape(470,372,1.2,[[(20,-14),(24,34),(34,40),(44,36),(54,42),(66,37),(76,40),(86,34),(90,10),(80,-14)]])
    c.set_operator(cairo.OPERATOR_CLEAR);c.set_line_width(2.4)
    for x in(43,64.5,82):c.move_to(470+x*1.2,372-34*1.2);c.line_to(470+x*1.2,372-14*1.2);c.stroke()
    s.flush();a=np.ndarray((1024,s.get_stride()),np.uint8,s.get_data())[:,:1024].copy();return np.repeat(a[...,None],3,2),wide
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
