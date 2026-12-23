"""Pictures drawn with cairo: shop boards, posters, screens, product labels, the leaf spray and the map icons."""
import cairo,math
import numpy as np
F='Noto Sans CJK KR'
def surface(w,h,bg=None):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h);c=cairo.Context(s);c.set_antialias(cairo.ANTIALIAS_BEST)
    if bg:c.set_source_rgb(*bg);c.paint()
    return s,c
def array(s):
    s.flush();h,w=s.get_height(),s.get_width();a=np.ndarray((h,s.get_stride()//4,4),np.uint8,s.get_data())[:,:w];return a[...,[2,1,0,3]].copy()
def rgb(c):return tuple(v/255 for v in c)
def text(c,t,x,y,size,col,align=.5,face=' Black',width=None,a=1.):
    c.select_font_face(F+face,0,0);c.set_font_size(size);e=c.text_extents(t)
    if width and e.width>width:size*=width/e.width;c.set_font_size(size);e=c.text_extents(t)
    f=c.font_extents();c.set_source_rgba(*rgb(col),a);c.move_to(x-e.width*align-e.x_bearing,y-(e.y_bearing+e.height/2));c.show_text(t);return e.width
def rr(c,x,y,w,h,r):
    c.new_sub_path();c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
def tone(c,k):return tuple(max(0,min(255,v*k)) for v in c)
# ---- icons, drawn in a unit square, white on nothing
def icon(c,k,x,y,s,col=(255,255,255)):
    c.save();c.translate(x,y);c.scale(s,s);c.set_source_rgb(*rgb(col));c.set_line_width(.09);c.set_line_cap(1);c.set_line_join(1)
    P=lambda *p:(c.move_to(*p[0]),[c.line_to(*q) for q in p[1:]])
    if k=='shop':P((.12,.2),(.26,.2),(.38,.62),(.78,.62),(.88,.32),(.31,.32));c.stroke();[(c.arc(a,.78,.07,0,7),c.fill()) for a in(.44,.72)]
    elif k=='cup':rr(c,.2,.3,.46,.42,.1);c.fill();c.arc(.68,.48,.11,-1.5,1.5);c.stroke();[(P((a,.12),(a,.2)),c.stroke()) for a in(.33,.52)]
    elif k=='food':c.arc(.5,.48,.33,0,math.pi);c.close_path();c.fill();P((.36,.36),(.62,.08));P((.5,.36),(.78,.12));c.stroke()
    elif k=='game':rr(c,.1,.32,.8,.4,.18);c.fill();c.set_source_rgb(.1,.1,.15);P((.24,.52),(.40,.52));P((.32,.44),(.32,.60));c.stroke();c.arc(.68,.46,.05,0,7);c.fill();c.arc(.76,.58,.05,0,7);c.fill()
    elif k=='home':P((.12,.5),(.5,.14),(.88,.5));c.close_path();c.fill();c.rectangle(.24,.46,.52,.4);c.fill();c.set_source_rgb(.1,.1,.15);c.rectangle(.42,.6,.16,.26);c.fill()
    elif k=='med':c.rectangle(.38,.12,.24,.76);c.rectangle(.12,.38,.76,.24);c.fill()
    elif k=='bank':P((.1,.38),(.5,.12),(.9,.38));c.close_path();c.fill();[(c.rectangle(a,.44,.1,.28),c.fill()) for a in(.2,.45,.7)];c.rectangle(.12,.76,.76,.1);c.fill()
    elif k=='star':[c.line_to(.5+(.42 if i%2==0 else .18)*math.sin(i*math.pi/5),.52-(.42 if i%2==0 else .18)*math.cos(i*math.pi/5)) for i in range(10)];c.close_path();c.fill()
    elif k=='tool':c.set_line_width(.17);P((.3,.72),(.62,.38));c.stroke();c.arc(.7,.3,.17,.2,4.6);c.stroke()
    elif k=='note':P((.36,.74),(.36,.2),(.76,.12),(.76,.64));c.stroke();c.arc(.28,.76,.11,0,7);c.fill();c.arc(.68,.66,.11,0,7);c.fill()
    elif k=='gym':c.rectangle(.3,.45,.4,.1);[c.rectangle(a,.28,.12,.44) for a in(.18,.7)];[c.rectangle(a,.38,.08,.24) for a in(.08,.84)];c.fill()
    elif k=='tree':c.arc(.5,.38,.28,0,7);c.fill();c.rectangle(.45,.6,.1,.3);c.fill()
    elif k=='wear':P((.34,.16),(.12,.32),(.22,.48),(.30,.42),(.30,.86),(.70,.86),(.70,.42),(.78,.48),(.88,.32),(.66,.16));c.close_path();c.fill()
    elif k=='book':c.rectangle(.14,.2,.32,.58);c.rectangle(.54,.2,.32,.58);c.fill();P((.5,.2),(.5,.84));c.stroke()
    elif k=='bed':c.rectangle(.1,.48,.8,.2);c.rectangle(.1,.26,.08,.54);c.rectangle(.82,.6,.08,.2);c.fill();rr(c,.22,.34,.24,.14,.05);c.fill()
    elif k=='cut':[(c.arc(a,.74,.1,0,7),c.stroke()) for a in(.32,.68)];P((.36,.64),(.68,.14));P((.64,.64),(.32,.14));c.stroke()
    c.restore()
ICONS=['shop','cup','food','game','home','med','bank','star','tool','note','gym','tree','wear','book','bed','cut']
# ---- lettering: glyph outlines pulled into different shapes, so the boards do not share one typeface
def word(c,t,x,y,h,face=' Black',sx=1.,skew=0.,jit=0.,gap=0.,align=0.,width=None,seed=1):
    """Adds the outline of t with letters h high, centred on y. Returns its width."""
    c.select_font_face(F+face,0,0);c.set_font_size(100);r=np.random.default_rng(seed);k=h/92.
    adv=[c.text_extents(q).x_advance*sx*k+gap*h for q in t];W=sum(adv)-gap*h
    if width and W>width:q=width/W;sx*=q;gap*=q;adv=[a*q for a in adv];W=width
    x-=W*align
    for q,a in zip(t,adv):
        c.save();c.translate(x,y);c.rotate(jit*(r.random()-.5)*.35);z=1+jit*(r.random()-.5)*.5;c.transform(cairo.Matrix(k*sx*z,0,-skew*k,k*z,0,h*jit*(r.random()-.5)*.25));c.move_to(0,37);c.text_path(q);c.restore();x+=a
    return W
def ink(c,col,edge=None,ew=0,a=1.):
    if edge:c.set_line_join(1);c.set_line_width(ew*2);c.set_source_rgba(*rgb(edge),a);c.stroke_preserve()
    c.set_source_rgba(*rgb(col),a);c.fill()
def grime(a,seed,k=1.):
    """Dust, rain streaks and faded patches on a finished picture."""
    r=np.random.default_rng(seed);h,w=a.shape[:2];v=np.interp(np.arange(w),np.linspace(0,w,max(4,w//9)),r.random(max(4,w//9)))**3;d=np.linspace(0,1,h)[:,None]**.6*v[None]*.34*k
    n=np.kron(r.random((h//8+1,w//8+1)),np.ones((8,8)))[:h,:w];n=(n+np.roll(n,4,0)+np.roll(n,4,1)+np.roll(n,(4,4),(0,1)))/4;d=np.clip(d+(n-.5)*.10*k,0,.6);e=np.minimum(np.arange(h),np.arange(h)[::-1])[:,None];d=np.maximum(d,np.clip(.28-e*.09,0,1)*k*.8)
    p=a[...,:3].astype(float);p=p*(1-d[...,None])+np.array((92,84,72))*d[...,None];a=a.copy();a[...,:3]=np.clip(p*(1+.03*r.normal(size=(h,w,1))*k),0,255);return a
def flex(c,w,h,t,bg,fg,edge,left='',tel='',sx=1.,skew=0.,bg2=None,face=' Black'):
    """Printed cloth: letters as large as they fit, a second block of colour, the number of the shop."""
    c.set_source_rgb(*rgb(bg));c.paint();x=w*.02
    if left:
        L=left.split('/');lw=h*(1.35 if len(L)>1 else 1.1)
        if bg2:c.set_source_rgb(*rgb(bg2));c.rectangle(0,0,lw+h*.25,h);c.fill()
        for i,l in enumerate(L):word(c,l,lw*.5+h*.12,h*(i+.5)/len(L)*.92+h*.04,h*.74/len(L),' Bold' if 0 else ' Black',align=.5,width=lw);ink(c,(255,255,255) if bg2 else fg)
        x=lw+h*.42
    tw=h*2.15 if tel else 0;word(c,t,(x+w-tw)/2,h*.5,h*.80,face,sx,skew,align=.5,width=w-tw-x-h*.25);ink(c,fg,edge,h*.055 if edge else 0)
    if tel:word(c,tel,w-h*.15,h*.70,h*.34,align=1.,sx=.9,width=tw-h*.1);ink(c,fg,edge,h*.02 if edge else 0);word(c,'전화' if tel[0]=='0' else '취급',w-h*.15,h*.30,h*.26,' Medium',align=1.);ink(c,fg)
def panel(c,w,h,base,seams=0,brush=False):
    g=cairo.LinearGradient(0,0,0,h);[g.add_color_stop_rgb(p,*rgb(tone(base,k))) for p,k in((0,1.12),(.5,1.),(1,.82))];c.set_source(g);c.paint();r=np.random.default_rng(w+seams)
    if brush:
        for y in range(0,h):c.set_source_rgba(*((1,1,1) if r.random()<.5 else (0,0,0)),.05*r.random());c.rectangle(0,y,w,1);c.fill()
    for i in range(1,seams+1):x=w*i/(seams+1);c.set_source_rgba(0,0,0,.45);c.rectangle(x,0,1.4,h);c.fill();c.set_source_rgba(1,1,1,.22);c.rectangle(x+1.4,0,1,h);c.fill()
def channel(c,w,h,t,base,fg,sidec,sub='',align=.5,size=.70,sx=1.,face=' Black',seams=3,brush=False,first=None,gap=.10,glow=None):
    """Raised letters standing off a metal sheet, with their thickness and shadow."""
    panel(c,w,h,base,seams,brush);x=w*(.5 if align==.5 else .05);sw=0
    if sub and align==.5:x=w*.42
    a=dict(face=face,sx=sx,gap=gap,align=align,width=w*(.62 if sub else .88));H=h*size
    word(c,t,x+h*.07,h*.5+h*.09,H,**a);ink(c,(0,0,0),(0,0,0),h*.03,.30)
    if glow:
        for q,al in((.16,.10),(.09,.16),(.04,.3)):word(c,t,x,h*.5,H,**a);c.set_line_width(h*q*2);c.set_line_join(1);c.set_source_rgba(*rgb(glow),al);c.stroke()
    for i in range(6,0,-1):word(c,t,x+h*.009*i,h*.5+h*.011*i,H,**a);ink(c,sidec,sidec,h*.012)
    W=word(c,t,x,h*.5,H,**a);ink(c,fg,tone(fg,.86),h*.008)
    if first:n,k=first;c.save();c.rectangle(0,0,x-W*align+W*n/len(t),h);c.clip();word(c,t,x,h*.5,H,**a);ink(c,k);c.restore()
    if sub:word(c,sub,(x+W*(1-align)+w*.965)/2,h*.54,h*.27,' Medium',align=.5,width=w-(x+W*(1-align))-h*.5);ink(c,fg)
def planks(c,w,h,base,n=3,seed=1):
    r=np.random.default_rng(seed)
    for i in range(n):
        k=.85+.3*r.random();c.set_source_rgb(*rgb(tone(base,k)));c.rectangle(0,h*i/n,w,h/n+1);c.fill()
        for _ in range(26):y=h*(i+r.random())/n;x=w*r.random();c.set_source_rgba(0,0,0,.05+.12*r.random());c.set_line_width(.6+r.random());c.move_to(x,y);c.curve_to(x+50,y+3*r.normal(),x+120,y+3*r.normal(),x+100+160*r.random(),y);c.stroke()
        c.set_source_rgba(0,0,0,.55);c.rectangle(0,h*i/n,w,1.6);c.fill()
def carved(c,w,h,t,base,fg,sub='',face=' Black',sx=.92,jit=.35,seed=4):
    planks(c,w,h,base,3,seed);a=dict(sx=sx,jit=jit,align=.5,seed=seed,gap=.08,face=face,width=w*(.66 if sub else .86));x=w*(.42 if sub else .5);word(c,t,x+2.4,h*.5+2.6,h*.76,**a);ink(c,(0,0,0),a=.55);W=word(c,t,x,h*.5,h*.76,**a);ink(c,fg)
    if sub:word(c,sub,(x+W/2+w*.97)/2,h*.56,h*.28,' Bold' if 0 else ' Medium',jit=.2,align=.5,width=w*.97-x-W/2-h*.3);ink(c,fg)
def store_band(c,w,h,t,cols,fg,base=(250,250,248),sx=1.05,skew=.12,mark=''):
    """Lit front of a small chain: white field, coloured bands from end to end."""
    panel(c,w,h,base,2);n=len(cols)
    for i,k in enumerate(cols):c.set_source_rgb(*rgb(k));c.rectangle(0,h*(.70+.30*i/n),w,h*.30/n+1);c.fill();c.rectangle(0,0,w,h*.07) if i==0 else None;c.fill()
    W=word(c,t,w*.5,h*.38,h*.56,' Black',sx,skew,align=.5,width=w*.6);ink(c,fg)
    if mark:
        for x in(w*.10,w*.90):word(c,mark,x,h*.38,h*.40,' Black',.86,align=.5);ink(c,cols[0])
def neon(c,w,h,t,base,col,sub='',subc=None,face=' DemiLight',sx=1.):
    panel(c,w,h,base,0)
    for j in range(8):c.set_source_rgba(1,1,1,.03);c.rectangle(0,h*j/8,w,1);c.fill()
    def tube(t,x,y,H,k,f,al,lim):
        for lw,a in((h*.13,.10),(h*.075,.20),(h*.036,.9)):word(c,t,x,y,H,f,sx,align=al,width=lim,gap=.06);c.set_line_width(lw);c.set_line_join(1);c.set_source_rgba(*rgb(k),a);c.stroke()
        W=word(c,t,x,y,H,f,sx,align=al,width=lim,gap=.06);c.set_line_width(h*.013);c.set_source_rgba(1,1,1,.9);c.stroke();return W
    tube(t,w*(.40 if sub else .5),h*.5,h*.62,col,face,.5,w*(.62 if sub else .86))
    if sub:tube(sub,w*.86,h*.54,h*.27,subc or col,' DemiLight',.5,w*.22)
def printed(c,w,h,t,bg,fg,small,bar=None,sx=.96,face=' Black',mid=None):
    """Plain clinic or office board: name on the left, two lines of what they do on the right."""
    c.set_source_rgb(*rgb(bg));c.paint()
    if bar:c.set_source_rgb(*rgb(bar));c.rectangle(0,0,h*.22,h);c.rectangle(0,h*.93,w,h*.07);c.fill()
    W=word(c,t,h*.5,h*.49,h*.66,face,sx,width=w*.60);ink(c,fg);L=small.split('/');x=h*.5+W+h*.35
    for i,l in enumerate(L):word(c,l,x,h*(.5+(i-(len(L)-1)/2)*.38),h*.27,' Medium',width=w-x-h*.2);ink(c,mid or tone(fg,.8))
B_=lambda f,*a,**k:(f,a,k)
BOARD={
 'mart':B_(store_band,'오늘참 24',((236,98,30),(30,120,70)),(30,92,58),mark='24'),'mart2':B_(store_band,'두리두리편의점',((88,44,140),(240,190,40)),(88,44,140),sx=.95,skew=0,mark='D2'),'mart3':B_(flex,'골목끝 슈퍼',(248,246,238),(196,28,30),None,'담배/음료','',bg2=(20,96,60)),
 'cafe':B_(channel,'커피 두리번',(38,36,35),(246,240,228),(150,140,126),face=' Medium',size=.56,seams=2,gap=.18),'cafe2':B_(carved,'온실다방',(108,74,46),(250,238,206),'쌍화차 냉커피'),'cafe3':B_(channel,'DORAN',(226,222,212),(28,48,44),(12,22,20),sub='espresso bar',size=.60,sx=1.25,align=0,seams=1,face=' Medium',gap=.22),
 'bunsik':B_(flex,'쌍둥이네 떡볶이',(214,36,30),(255,236,70),(90,8,8),'순대/튀김','000-2415',bg2=(28,28,30)),'bunsik2':B_(flex,'말순김밥',(255,212,40),(206,24,28),(255,255,255),'라면/돈까스','000-7730',bg2=(206,24,28),sx=1.08),'noodle':B_(carved,'달구지 손칼국수',(92,58,34),(252,240,214),'바지락 만두',jit=.45,seed=9),
 'bbq':B_(channel,'장작골 숯불갈비',(30,26,24),(255,120,34),(120,34,8),size=.72,glow=(255,90,20),sub='단체석 완비'),'chicken':B_(flex,'바삭대장치킨',(248,182,24),(60,22,14),(255,246,220),'배달/포장','000-9292',bg2=(196,28,24),skew=.14),'chicken2':B_(flex,'솥뚜껑 통닭',(252,250,240),(200,24,26),(255,226,90),'한마리/9900','000-5188',bg2=(200,24,26),sx=1.12),
 'bakery':B_(channel,'빵굽는 모퉁이',(240,232,216),(112,66,34),(70,40,20),size=.54,face=' Medium',gap=.14,seams=0),'bar':B_(neon,'골목맥주',(22,30,26),(255,190,60),'생맥 3500',(255,90,70),face=' Medium'),'fish':B_(flex,'갯바람 횟집',(18,84,156),(255,255,255),(8,34,84),'활어/조개','000-3377',bg2=(222,40,34),skew=.10),
 'pc':B_(channel,'타임아웃 PC',(20,20,24),(60,214,255),(6,70,110),size=.70,sx=1.1,glow=(40,160,255),sub='24시간 2층까지'),'pc2':B_(channel,'점프업피씨방',(232,232,236),(230,30,90),(110,6,40),size=.70,first=(3,(38,60,190)),sub='시간당 1000'),'arcade':B_(neon,'동전오락실',(24,18,40),(255,70,160),'인형뽑기',(90,230,255),face=' Bold' if 0 else ' Medium'),
 'sing':B_(neon,'쿵짝 노래연습장',(18,16,34),(190,110,255),'최신곡 입고',(255,220,90),face=' Medium'),'gym':B_(channel,'무쇠헬스',(34,36,40),(250,250,250),(120,122,128),size=.76,sx=1.15,brush=True,first=(2,(232,40,30)),sub='남녀 샤워장 완비'),'book':B_(carved,'헌책 사고팝니다',(74,62,44),(244,232,200),jit=.25,sx=.86,seed=13),
 'record':B_(channel,'판가게',(196,52,40),(250,240,214),(90,16,12),sub='LP 카세트 매입',size=.70,gap=.3,align=0),'toy':B_(flex,'딱지문구',(60,170,226),(255,255,255),(20,70,160),'완구/학용품','복사 팩스',bg2=(250,120,30),sx=1.12),'cloth':B_(channel,'damda',(244,242,236),(30,30,30),(110,110,108),size=.52,face=' Medium',gap=.10,seams=0,sx=1.1),
 'cloth2':B_(flex,'옷나라 보세창고',(240,72,130),(255,255,255),(130,8,60),'전품목/5천원~','',bg2=(30,30,34)),'phone':B_(flex,'폰 바꾸는 집',(255,255,255),(226,16,40),None,'액정/수리','당일개통',bg2=(226,16,40),skew=.12),'flower':B_(carved,'들꽃화원',(214,206,186),(50,92,54),'화환 화분 배달',seed=21,jit=.3),
 'phar':B_(printed,'새싹온약국',(250,250,246),(16,122,66),'처방조제/건강상담',bar=(16,140,76),sx=1.05),'phar2':B_(channel,'큰길약국',(16,120,74),(255,255,255),(8,60,36),size=.74,sub='처방전 접수',gap=.16),'clinic':B_(printed,'바른숨의원',(250,250,250),(20,76,146),'내과 소아청소년과/건강검진 예방접종',bar=(20,86,160)),
 'dental':B_(channel,'하얀니 치과의원',(238,242,244),(20,120,150),(8,62,82),size=.60,sub='임플란트 교정',seams=4),'vet':B_(printed,'발바닥 동물병원',(255,206,60),(70,42,20),'진료 미용 호텔/야간진료',mid=(120,60,20)),'hair':B_(channel,'싹둑헤어',(28,28,30),(236,232,226),(120,116,110),size=.62,face=' Medium',gap=.2,sub='컷 펌 염색'),
 'laundry':B_(flex,'뽀송 셀프빨래방',(40,130,206),(255,255,255),(10,60,130),'24시/무인','',bg2=(12,54,120),sx=.98),'bank':B_(channel,'한울림은행',(20,58,128),(255,255,255),(8,24,66),size=.62,align=0,sub='HANULLIM BANK',seams=5),'police':B_(printed,'사거리지구대',(246,248,250),(22,44,110),'경찰/신고 112',bar=(22,60,150),sx=1.05),
 'garage':B_(flex,'한방 카센타',(250,250,246),(20,20,24),None,'타이어/밧데리','000-8204',bg2=(222,30,26),sx=1.1),'hard':B_(flex,'못과망치 철물',(22,92,52),(255,240,60),None,'열쇠/전기','공구 페인트',bg2=(196,30,26)),'study':B_(printed,'올타수학',(250,206,30),(24,28,60),'초등 중등 고등/내신 수능 전문',bar=(24,28,60),sx=1.15),
 'hotel':B_(channel,'HOTEL MARAIN',(44,38,34),(240,206,140),(120,86,40),size=.54,sx=1.2,face=' Medium',gap=.26,glow=(255,190,90),brush=True),'photo':B_(channel,'찰나네컷',(250,190,204),(255,255,255),(220,90,120),size=.70,sub='무인 셀프사진',seams=0),'estate':B_(printed,'길목 공인중개사',(28,92,66),(255,255,255),'아파트 상가 토지/매매 전세 월세',mid=(255,226,90)),
 'apt':B_(channel,'다온솔아파트',(206,202,194),(52,56,64),(96,96,96),size=.58,sub='101동',seams=5,gap=.2),'apt2':B_(channel,'새참빌라',(120,74,54),(246,226,180),(90,50,30),size=.60,sub='가동',seams=0,gap=.25,face=' Medium')}
SMALL={'u1':B_(printed,'곱셈수학',(255,255,255),(210,24,30),'초중고/전문'),'u2':B_(flex,'호랑이태권도',(20,40,120),(255,255,255),(200,20,24)),'u3':B_(printed,'건반피아노',(250,246,236),(40,36,60),'성인반/모집'),'u4':B_(carved,'본초한의원',(80,52,34),(250,236,200)),'u5':B_(printed,'세무회계 온결',(26,54,104),(255,255,255),'기장/신고'),'u6':B_(flex,'큐대당구장',(12,96,58),(255,238,60),(4,44,26)),
 'u7':B_(channel,'집중스터디카페',(40,42,46),(255,255,255),(120,120,120),size=.58,seams=1),'u8':B_(channel,'손끝네일',(250,214,220),(150,40,80),(90,16,44),size=.6,seams=0,face=' Medium'),'u9':B_(channel,'곧은필라테스',(236,232,224),(80,70,110),(40,34,60),size=.54,seams=0,face=' Medium'),'u10':B_(flex,'주사위보드게임',(255,206,30),(30,30,34),(255,255,255)),'u11':B_(printed,'말문영어',(20,120,200),(255,255,255),'원어민/회화'),
 'u12':B_(printed,'법무사사무소',(248,248,244),(30,34,50),'등기/개인회생'),'u13':B_(channel,'숨요가',(206,214,196),(60,80,54),(30,44,26),size=.6,seams=0,face=' Medium',gap=.4),'u14':B_(flex,'임대 문의',(255,226,20),(210,16,20),None,'','000-4100'),'u15':B_(flex,'만화카페',(255,255,255),(230,60,20),(255,220,40)),'u16':B_(printed,'스핀탁구장',(236,60,36),(255,255,255),'레슨/회원제')}
def draw(q,w,h,seed,k=1.):s,c=surface(w,h);f,a,o=q;f(c,w,h,*a,**o);return grime(array(s),seed,k)
def board(n,w,h):i=list(BOARD).index(n);return draw(BOARD[n],w,h,i,.55+.6*((i*7)%5)/4)
def small(n,w,h):i=list(SMALL).index(n);return draw(SMALL[n],w,h,60+i,.8)
def blade(n,w,h):
    """Upright board: the colours of the shop, letters one under the other, now and then a block with what they sell."""
    f,a,o=BOARD[n];i=list(BOARD).index(n);t=a[0].replace(' ','');bg,fg=(a[3] if len(a)>3 and f is store_band else (250,250,248),a[2]) if f is store_band else (a[1],a[2]);s,c=surface(w,h);panel(c,w,h,bg,0);lat=t.isascii();y0=h*.03
    if f is store_band:
        for q,k in enumerate(a[1]):c.set_source_rgb(*rgb(k));c.rectangle(0,h*(.86+.07*q),w,h*.08);c.fill()
        y1=h*.85
    elif i%3==0 and f is not carved:
        k=o.get('bg2') or tone(fg,.8);k=k if sum(abs(u-v) for u,v in zip(k,bg))>150 else (30,30,34);c.set_source_rgb(*rgb(k));c.rectangle(0,h*.86,w,h*.14);c.fill();word(c,['1층','2층','P','영업중'][i%4],w/2,h*.93,h*.075,align=.5,width=w*.86);ink(c,(255,255,255));y1=h*.85
    else:y1=h*.97
    if f in(neon,):c.set_source_rgb(*rgb(fg));c.set_line_width(2);c.rectangle(3,3,w-6,h-6);c.stroke()
    if lat:c.save();c.translate(w/2,(y0+y1)/2);c.rotate(math.pi/2);word(c,t,0,0,w*.62,sx=1.1,align=.5,width=(y1-y0)*.94);ink(c,fg);c.restore()
    else:
        t=t[:7];z=min(w*.80,(y1-y0)/len(t)*.94);[(word(c,q,w/2,y0+(y1-y0)*(j+.5)/len(t),z,align=.5,sx=min(1.3,w*.84/z)),ink(c,fg)) for j,q in enumerate(t)]
    return grime(array(s),100+i,.8)
# ---- posters, menus, screens, labels
def misc():
    M={}
    def go(n,w,h,bg,f):s,c=surface(w,h,rgb(bg));f(c,w,h);M[n]=array(s)
    def lines(L,fg,head=None):
        def f(c,w,h):
            y=h*.12
            for i,l in enumerate(L):
                k=i==0;a,_,b=l.partition('|');text(c,a,w*.08 if b or not k else w/2,y,h*(.095 if k else .062),head if k and head else fg,0 if b or not k else .5,face=' Black' if k else ' Medium',width=w*(.60 if b else .84));b and text(c,b,w*.92,y,h*.062,fg,1,face=' Medium');y+=h*(.15 if k else .105)
        return f
    go('menu',192,256,(34,38,36),lines(['오늘의 커피','아메리카노|3.0','라떼|3.8','바닐라라떼|4.2','콜드브루|4.0','크루아상|3.5','치즈케이크|5.0'],(240,236,222),(255,206,120)))
    go('menu2',192,256,(250,244,226),lines(['메뉴','떡볶이|4,000','순대|4,500','모둠튀김|5,000','라볶이|5,500','김밥|3,000','어묵|1,000'],(70,40,30),(206,52,36)))
    go('menu3',192,256,(40,24,18),lines(['안주 · 식사','후라이드|18,000','양념|19,000','갈비 1인|16,000','삼겹살|14,000','냉면|8,000','생맥주|4,500'],(255,236,200),(255,170,60)))
    go('price',192,256,(250,250,250),lines(['요금표','컷|15,000','펌|60,000','세탁 30분|4,000','건조 10분|500','1시간|1,000','5시간|4,500'],(40,44,50),(30,110,170)))
    go('open',128,80,(250,248,240),lambda c,w,h:(text(c,'OPEN',w/2,h*.36,h*.46,(200,50,40)),text(c,'영업중',w/2,h*.76,h*.26,(60,60,60))))
    def sale(c,w,h):
        c.set_source_rgb(.8,.1,.1);c.arc(w/2,h*.36,w*.40,0,7);c.fill();text(c,'1+1',w/2,h*.36,w*.40,(255,240,80));text(c,'행사중',w/2,h*.80,w*.26,(200,30,30))
    go('sale',160,240,(250,214,40),sale)
    def vend(c,w,h):
        g=cairo.LinearGradient(0,0,w,h);g.add_color_stop_rgb(0,.85,.12,.14);g.add_color_stop_rgb(1,.5,.04,.10);c.set_source(g);c.paint();text(c,'찬음료 따뜻한음료',w*.5,h*.5,h*.46,(255,255,255),width=w*.84)
    go('vend',256,80,(196,40,44),vend)
    for n,L,bg,fg in(('banner','떡볶이',(214,56,36),(255,238,190)),('banner2','신메뉴',(28,96,84),(255,244,200)),('banner3','세일중',(240,196,40),(170,24,40))):go(n,72,288,bg,lambda c,w,h,L=L,fg=fg:([text(c,x,w/2,h*(.20+.25*i),w*.72,fg) for i,x in enumerate(L)],c.set_source_rgba(*rgb(fg),.5),c.rectangle(6,6,w-12,h-12),c.set_line_width(3),c.stroke()))
    def p1(c,w,h):
        for i,k in enumerate(((255,190,90),(250,140,80),(220,80,90),(120,50,100))):c.set_source_rgb(*rgb(k));c.rectangle(0,h*(.1+.14*i),w,h);c.fill()
        c.set_source_rgb(1,.95,.8);c.arc(w*.68,h*.26,w*.14,0,7);c.fill();c.set_source_rgb(.12,.08,.2);c.move_to(0,h*.72);[c.line_to(w*i/12,h*(.66+.06*math.sin(i*2.3))) for i in range(13)];c.line_to(w,h);c.line_to(0,h);c.fill();text(c,'여름밤',w/2,h*.78,w*.24,(255,248,230));text(c,'음악회 7.21',w/2,h*.90,w*.12,(255,220,180))
    go('poster1',192,288,(240,120,80),p1)
    def p2(c,w,h):
        for i in range(7):c.set_source_rgba(1,.8,.4,.10);c.move_to(w/2,h*.62);c.line_to(w*(i/6-.2),0);c.line_to(w*(i/6+.02),0);c.close_path();c.fill()
        c.set_source_rgb(.98,.8,.43);c.arc(w/2,h*.40,w*.20,0,7);c.set_line_width(w*.05);c.stroke();[(c.arc(w/2+w*.10*math.cos(a),h*.40+w*.10*math.sin(a),w*.032,0,7),c.fill()) for a in(0,1.57,3.14,4.71)];text(c,'NOVA',w/2,h*.70,w*.26,(250,206,110));text(c,'FILM WEEK',w/2,h*.82,w*.13,(255,255,255))
    go('poster2',192,288,(24,36,80),p2)
    def p3(c,w,h):
        for i in range(5):c.set_source_rgb(*rgb([(255,120,130),(255,190,110),(120,210,190),(110,150,240),(190,120,230)][i]));c.arc(w*(.2+.15*i),h*(.32+.08*(i%2)),w*.16,0,7);c.fill()
        text(c,'동네',w/2,h*.62,w*.28,(40,40,50));text(c,'플리마켓',w/2,h*.76,w*.20,(40,40,50));text(c,'매주 토요일',w/2,h*.89,w*.10,(120,110,110))
    go('poster3',192,288,(250,246,236),p3)
    def p4(c,w,h):
        c.set_source_rgb(.10,.12,.14);c.paint();c.set_source_rgb(.84,1,.24);c.set_line_width(w*.06);c.move_to(w*.1,h*.5);[c.line_to(w*(.1+.1*i),h*(.5-[0,0,.18,-.16,.24,-.06,0,0,0][i])) for i in range(9)];c.stroke();text(c,'오늘도',w/2,h*.72,w*.18,(255,255,255));text(c,'한 세트 더',w/2,h*.85,w*.16,(214,255,60))
    go('poster4',192,288,(24,26,30),p4)
    go('park',96,144,(40,84,170),lambda c,w,h:(text(c,'P',w/2,h*.38,w*.84,(255,255,255)),text(c,'주차금지',w/2,h*.84,w*.2,(255,255,255))))
    go('street',256,56,(28,110,90),lambda c,w,h:(text(c,'모퉁이로',w*.34,h/2,h*.52,(255,255,255)),text(c,'Motungi-ro',w*.74,h/2,h*.26,(255,255,255),face=' Medium')))
    go('street2',256,56,(30,70,140),lambda c,w,h:(text(c,'새참길',w*.32,h/2,h*.52,(255,255,255)),text(c,'Saecham-gil',w*.74,h/2,h*.26,(255,255,255),face=' Medium')))
    def road(rows):
        def f(c,w,h):
            c.set_source_rgb(1,1,1);c.set_line_width(4);c.rectangle(6,6,w-12,h-12);c.stroke()
            for i,(t,e,arrow) in enumerate(rows):
                x=w*(i+.5)/len(rows);z=min(h*.24,w/len(rows)*.80/max(len(t),3)*1.05);text(c,t,x,h*.26,z,(255,255,255));text(c,e,x,h*.46,h*.085,(255,255,255),face=' Medium');c.save();c.translate(x,h*.74);c.rotate(arrow);c.set_line_width(h*.055);c.move_to(0,h*.15);c.line_to(0,-h*.05);c.stroke();c.move_to(-h*.09,-h*.03);c.line_to(0,-h*.17);c.line_to(h*.09,-h*.03);c.close_path();c.fill();c.restore()
        return f
    go('road1',384,144,(14,106,72),road([('모퉁이동','Motungi-dong',0),('새참마을','Saecham',0)]));go('road2',384,144,(14,106,72),road([('시내','Downtown',-1.5708),('순환도로','Ring Road',0)]));go('road3',384,144,(24,74,156),road([('느티나무 쉼터','Rest area',.7854)]))
    go('stop',96,96,(110,110,112),lambda c,w,h:(c.set_source_rgb(.82,.08,.08),[c.line_to(w/2+w*.49*math.sin(math.pi*(2*i+1)/8),h/2+h*.49*math.cos(math.pi*(2*i+1)/8)) for i in range(8)],c.close_path(),c.fill(),text(c,'정지',w/2,h/2,w*.34,(255,255,255))))
    go('plate',128,32,(244,244,240),lambda c,w,h:text(c,'26 미 0721',w/2,h/2,h*.72,(24,26,30),width=w*.86));go('taxi',96,32,(250,200,40),lambda c,w,h:text(c,'TAXI',w/2,h/2,h*.76,(24,24,28)))
    # game and television pictures
    def scr(k):
        def f(c,w,h):
            r=np.random.default_rng(k);g=cairo.LinearGradient(0,0,0,h);A,B=[((.25,.55,.9),(.85,.92,1)),((.08,.05,.22),(.7,.2,.5)),((.95,.55,.25),(.98,.85,.5)),((.02,.05,.10),(.05,.25,.30)),((.35,.75,.45),(.85,.95,.7)),((.1,.1,.14),(.25,.25,.32))][k];g.add_color_stop_rgb(0,*A);g.add_color_stop_rgb(1,*B);c.set_source(g);c.paint()
            if k in(0,2,4):
                for q in range(3):
                    c.set_source_rgb(*(np.array(A)*(.75-.2*q)));c.move_to(0,h);x=0
                    while x<=w:c.line_to(x,h*(.45+.15*q)+h*.12*math.sin(x*.05*(q+1)+q*2+k));x+=6
                    c.line_to(w,h);c.fill()
            if k==1:
                for q in range(9):c.set_source_rgb(.05,.03,.12);a=q*w/8.;b=h*(.3+.35*r.random());c.rectangle(a-8,b,w*.11,h);c.fill();c.set_source_rgb(1,.8,.4);[(c.rectangle(a-4+5*i,b+6+8*j,2.5,3.5),c.fill()) for i in range(3) for j in range(6) if r.random()<.5]
            if k==3:
                c.set_source_rgb(.2,.9,.8);c.set_line_width(1);[(c.move_to(w/2,h*.45),c.line_to(w*i/8*3-w,h),c.stroke()) for i in range(9)];[(c.move_to(0,h*(.45+.55*(i/7)**2)),c.line_to(w,h*(.45+.55*(i/7)**2)),c.stroke()) for i in range(1,8)];c.set_source_rgb(1,.3,.6);c.move_to(w*.5,h*.55);c.line_to(w*.42,h*.8);c.line_to(w*.58,h*.8);c.fill()
            if k==5:
                for i in range(6):text(c,['그 골목에서','너와 걷던 그 밤','♪ ♪ ♪'][i] if i<3 else '',w/2,h*(.3+.24*i),h*.14,(255,255,255) if i!=1 else (120,220,255))
            if k in(0,2,4):
                c.set_source_rgb(*[(.9,.2,.2),(0,0,0),(.2,.3,.8),(0,0,0),(.9,.5,.1)][k]);rr(c,w*.46,h*.52,w*.07,h*.2,3);c.fill();c.set_source_rgb(.95,.8,.65);c.arc(w*.495,h*.48,h*.06,0,7);c.fill()
            if k<5:c.set_source_rgba(0,0,0,.45);rr(c,w*.03,h*.05,w*.28,h*.09,3);c.fill();c.set_source_rgb(.3,.95,.4);rr(c,w*.04,h*.065,w*.2,h*.05,2);c.fill();c.set_source_rgba(0,0,0,.45);c.arc(w*.90,h*.18,h*.11,0,7);c.fill();text(c,'%d'%(k*370+1240),w*.5,h*.1,h*.10,(255,255,255))
        return f
    for k in range(6):go(f'scr{k}',160,96,(0,0,0),scr(k))
    go('pos',96,64,(236,240,244),lambda c,w,h:([(c.set_source_rgb(*rgb([(80,150,230),(240,150,60),(90,190,120),(220,90,90)][(i+j)%4])),rr(c,4+i*18,6+j*18,15,14,2),c.fill()) for i in range(3) for j in range(3)],text(c,'12,500',w*.80,h*.22,h*.16,(20,20,20),width=w*.34),c.set_source_rgb(.2,.6,.3),rr(c,w*.62,h*.66,w*.34,h*.24,3),c.fill()))
    go('key',96,32,(26,27,31),lambda c,w,h:[(c.set_source_rgb(*rgb((70,74,84) if (i*7+j*3)%11 else (120,90,220))),c.rectangle(2+i*6.2,2+j*6,5,4.6),c.fill()) for i in range(15) for j in range(5)])
    # printed fronts of goods: bags, packets, cartons, cans, boxes, each painted in its own way
    LB=[('감자바삭','오리지널',(244,190,26),(206,24,22),'bag','chip'),('톡톡새우','매콤한맛',(226,40,34),(255,232,90),'bag','ring'),('초코뿔','진한초코',(94,44,24),(255,214,130),'bag','cone'),('양파고리','달콤',(120,184,54),(255,255,255),'bag','ring'),
        ('왕얼큰','매운라면',(206,20,24),(255,226,40),'pack','bowl'),('통우동','가쓰오맛',(24,70,150),(255,255,255),'pack','bowl'),('춘장면','짜장라면',(40,30,28),(255,196,40),'pack','bowl2'),('골빔면','비빔라면',(16,140,96),(255,240,90),'pack','bowl3'),
        ('초원우유','1등급 900ml',(250,252,255),(18,92,190),'milk','splash'),('딸기듬뿍','딸기우유',(252,170,188),(206,24,60),'milk','berry'),('검은콩두유','고소한',(236,218,180),(84,50,30),'milk','bean'),('아침귤','100% 과즙',(252,152,24),(255,255,255),'milk','citrus'),
        ('쿨라','COLA',(188,14,24),(255,255,255),'can','wave'),('사이톡','라임',(18,150,80),(255,255,255),'can','bub'),('깨움커피','라떼',(74,46,30),(244,214,160),'can','bean'),('탄산수','플레인',(196,226,240),(16,70,140),'can','bub'),
        ('아침콘','시리얼',(250,206,40),(200,28,30),'box','bowl4'),('버터링샌','비스킷',(206,146,76),(110,40,14),'box','cook'),('순한결','3겹 휴지',(226,240,250),(40,110,190),'box','roll'),('하양세제','찌든때',(24,96,206),(255,240,60),'box','splash'),
        ('비타하루','비타민C',(255,255,255),(236,110,10),'box','citrus'),('콜드쉼','종합감기약',(242,248,250),(16,130,100),'box','pill'),('과일캔디','4가지맛',(240,90,160),(255,255,255),'bag','candy'),('햇논쌀','10kg',(246,240,220),(40,110,60),'bag','rice')]
    def art_(c,k,x,y,s,r):
        ball=lambda x,y,q,k,e=.72:(c.save(),c.translate(x,y),c.scale(1,e),c.set_source(shine(k,q)),c.arc(0,0,q,0,7),c.fill(),c.restore())
        def shine(k,q):g=cairo.RadialGradient(-q*.3,-q*.4,q*.05,0,0,q);g.add_color_stop_rgb(0,*np.clip(np.array(rgb(k))*1.35+.08,0,1));g.add_color_stop_rgb(.7,*rgb(k));g.add_color_stop_rgb(1,*rgb(tone(k,.62)));return g
        if k in('chip','ring','cone','cook','candy','berry','bean','citrus','pill','rice'):
            n=dict(citrus=4,berry=6,cook=5,pill=7,rice=60).get(k,9)
            for i in range(n):
                u,v=x+s*(r.random()-.5)*1.7,y+s*(r.random()-.35)*.8;q=s*(.26+.12*r.random())
                if k=='chip':ball(u,v,q*1.2,(250,196,80),.6)
                elif k=='ring':c.set_line_width(q*.55);c.set_source_rgb(*rgb((236,150,60)));c.arc(u,v,q*.8,0,7);c.stroke();c.set_line_width(q*.18);c.set_source_rgba(1,.95,.7,.8);c.arc(u,v,q*.92,3.4,5.4);c.stroke()
                elif k=='cone':c.save();c.translate(u,v);c.rotate(r.random()*6);c.set_source(shine((120,64,30),q));c.move_to(-q*.6,q*.6);c.line_to(0,-q*1.1);c.line_to(q*.6,q*.6);c.close_path();c.fill();c.restore()
                elif k=='cook':ball(u,v,q*1.25,(222,164,86),.9);[(c.set_source_rgb(.5,.28,.10),c.arc(u+q*.6*math.cos(a),v+q*.5*math.sin(a),q*.07,0,7),c.fill()) for a in range(6)]
                elif k=='candy':ball(u,v,q*.8,[(250,220,60),(90,200,120),(250,120,60),(170,110,240)][i%4],.9)
                elif k=='berry':ball(u,v,q,(220,26,48),1.1);c.set_source_rgb(.2,.6,.2);c.arc(u,v-q,q*.35,0,7);c.fill()
                elif k=='bean':ball(u,v,q*.62,(70,44,28),.7)
                elif k=='citrus':ball(u,v,q*1.5,(255,150,20),1.);c.set_source_rgb(1,.86,.5);c.arc(u,v,q*1.1,0,7);c.fill();c.set_source_rgb(1,.6,.1);[(c.move_to(u,v),c.arc(u,v,q*.98,a+.08,a+.66),c.close_path(),c.fill()) for a in np.arange(0,6.2,.785)]
                elif k=='pill':c.save();c.translate(u,v);c.rotate(r.random()*3);c.set_line_cap(1);c.set_line_width(q*.55);c.set_source_rgb(.95,.95,.95);c.move_to(-q*.5,0);c.line_to(q*.5,0);c.stroke();c.set_source_rgb(.1,.62,.5);c.move_to(0,0);c.line_to(q*.5,0);c.stroke();c.restore()
                else:c.save();c.translate(u,v);c.rotate(r.random()*3);c.scale(1,.42);c.set_source_rgb(.99,.98,.93);c.arc(0,0,s*.09,0,7);c.fill();c.restore()
        elif k.startswith('bowl'):
            f=dict(bowl=(214,70,20),bowl2=(50,28,18),bowl3=(206,40,20),bowl4=(250,250,250))[k];ball(x,y,s*1.05,(245,240,230),.62);ball(x,y-s*.06,s*.90,f,.55);c.set_line_width(s*.06);c.set_source_rgb(*rgb((250,214,120) if k!='bowl4' else (236,170,60)))
            for i in range(11):q=s*(.2+.6*r.random());a=6.3*r.random();c.save();c.translate(x,y-s*.08);c.scale(1,.5);c.arc(0,0,q,a,a+1.6);c.restore();c.stroke()
            ball(x-s*.30,y-s*.16,s*.22,(255,250,240),.8);ball(x-s*.30,y-s*.16,s*.11,(250,170,30),.8);[(c.set_source_rgb(.25,.62,.22),c.arc(x+s*(.1+.5*r.random()),y-s*.2*r.random(),s*.05,0,7),c.fill()) for _ in range(6)]
        elif k=='splash':c.set_source_rgb(1,1,1);c.move_to(x-s*1.6,y+s);[c.curve_to(x+s*(a-.25),y-s*b,x+s*(a-.1),y-s*b,x+s*a,y+s*(.1 if q%2 else -.1)) for q,(a,b) in enumerate(((-1.,.2),(-.5,.9),(0.,.3),(.6,1.1),(1.6,.2)))];c.line_to(x+s*1.6,y+s);c.fill()
        elif k=='roll':[(ball(x+d*s,y,s*.5,(250,250,250),1.1),c.set_source_rgb(.75,.70,.62),c.arc(x+d*s,y,s*.15,0,7),c.fill()) for d in(-.5,.5)]
        elif k=='wave':c.set_source_rgb(1,1,1);c.move_to(x-s*1.7,y);c.curve_to(x-s*.5,y-s*1.1,x+s*.3,y+s*.9,x+s*1.7,y-s*.3);c.line_to(x+s*1.7,y);c.curve_to(x+s*.3,y+s*1.2,x-s*.5,y-s*.7,x-s*1.7,y+s*.35);c.fill()
        elif k=='bub':[(c.set_source_rgba(1,1,1,.25+.5*r.random()),c.arc(x+s*2.4*(r.random()-.5),y+s*2*(r.random()-.5),s*.05+s*.14*r.random(),0,7),c.fill()) for _ in range(22)]
    for i,(t,sub,bg,fg,kind,pic) in enumerate(LB):
        def f(c,w,h,t=t,sub=sub,bg=bg,fg=fg,kind=kind,pic=pic,i=i):
            r=np.random.default_rng(i+5);g=cairo.LinearGradient(0,0,0,h);g.add_color_stop_rgb(0,*rgb(tone(bg,1.06)));g.add_color_stop_rgb(1,*rgb(tone(bg,.74)));c.set_source(g);c.paint();dark=sum(bg)>620
            if kind=='bag':
                c.set_source_rgba(1,1,1,.20);[(c.move_to(w/2,h*.62),c.arc(w/2,h*.62,h,a,a+.16),c.close_path(),c.fill()) for a in np.arange(0,6.3,.35)];art_(c,pic,w/2,h*.74,w*.36,r);c.save();c.translate(w/2,h*.34);c.rotate(-.10);word(c,t,1.5,2,h*.27,sx=1.05,align=.5,width=w*.90);ink(c,(0,0,0),(0,0,0),4,.35);word(c,t,0,0,h*.27,sx=1.05,align=.5,width=w*.90);ink(c,fg,(255,255,255) if sum(fg)<500 else tone(bg,.35),3.2);c.restore();word(c,sub,w/2,h*.53,h*.085,align=.5);ink(c,(255,255,255) if not dark else fg)
                c.set_source_rgba(1,1,1,.35);[(c.rectangle(x,0,1.4,h*.07),c.rectangle(x,h*.94,1.4,h*.06),c.fill()) for x in range(0,w,4)]
            elif kind=='pack':
                c.set_source_rgb(*rgb(tone(fg,1.)));c.move_to(0,h*.50);c.curve_to(w*.3,h*.40,w*.7,h*.62,w,h*.48);c.line_to(w,h*.54);c.curve_to(w*.7,h*.68,w*.3,h*.46,0,h*.56);c.fill();art_(c,pic,w/2,h*.77,w*.37,r);word(c,t,w/2,h*.25,h*.30,sx=1.0,skew=.12,align=.5,width=w*.88);ink(c,fg,tone(bg,.35),2.6);word(c,sub,w*.94,h*.45,h*.08,align=1.);ink(c,(255,255,255))
            elif kind=='milk':
                c.set_source_rgb(*rgb(fg));c.move_to(0,0);c.line_to(w,0);c.line_to(w,h*.17);c.curve_to(w*.6,h*.26,w*.4,h*.10,0,h*.20);c.fill();art_(c,pic,w/2,h*.76,w*.36,r);word(c,t,w/2,h*.38,h*.20,sx=.95,align=.5,width=w*.88);ink(c,fg if sum(fg)<560 else (255,255,255),(255,255,255) if sum(fg)<560 else tone(bg,.55),2);word(c,sub,w/2,h*.54,h*.085,' Medium',align=.5);ink(c,(50,50,60))
            elif kind=='can':
                art_(c,pic,w/2,h*.66,w*.34,r);c.save();c.translate(w/2,h*.40);c.rotate(-.18);word(c,t,0,0,h*.26,sx=1.05,skew=.2,align=.5,width=w*.9);ink(c,fg,tone(bg,.4) if not dark else (255,255,255),2.4);c.restore();word(c,sub,w/2,h*.86,h*.085,align=.5);ink(c,fg)
                g=cairo.LinearGradient(0,0,w,0);[g.add_color_stop_rgba(p,*k) for p,k in((0,(0,0,0,.45)),(.25,(1,1,1,.30)),(.42,(1,1,1,0)),(.75,(0,0,0,.05)),(1,(0,0,0,.5)))];c.set_source(g);c.paint();c.set_source_rgb(.8,.81,.83);c.rectangle(0,0,w,h*.045);c.rectangle(0,h*.965,w,h*.04);c.fill()
            else:
                c.set_source_rgb(*rgb(fg));c.rectangle(0,0,w,h*.10);c.fill();art_(c,pic,w/2,h*.72,w*.34,r);word(c,t,w*.07,h*.28,h*.23,sx=.98,width=w*.86);ink(c,fg,(255,255,255) if sum(bg)<560 else None,2.2);word(c,sub,w*.07,h*.45,h*.09,' Medium');ink(c,(40,40,50) if sum(bg)>430 else (255,255,255));c.set_source_rgba(1,1,1,.9);c.rectangle(w*.62,h*.90,w*.32,h*.075);c.fill();c.set_source_rgb(.1,.1,.1);[(c.rectangle(w*.64+q*1.7,h*.905,.9 if q%3 else 1.3,h*.055),c.fill()) for q in range(14)]
        go(f'l{i}',88,118,bg,f)
    return M
LABELS=24
def leaf(N,seed=3):
    """A spray of leaves on twigs; transparent where there is nothing. Returns colour and cover."""
    s,c=surface(N,N);r=np.random.default_rng(seed)
    def one(x,y,a,l,k):
        c.save();c.translate(x,y);c.rotate(a);w=l*.30;g=cairo.LinearGradient(0,-w,0,w);b=np.array([(.30,.44,.12),(.36,.52,.16),(.44,.60,.20),(.24,.38,.10)][int(r.integers(0,4))])*k
        g.add_color_stop_rgb(0,*np.clip(b*1.18,0,1));g.add_color_stop_rgb(.48,*np.clip(b*1.05,0,1));g.add_color_stop_rgb(.52,*(b*.78));g.add_color_stop_rgb(1,*(b*.92));c.set_source(g);c.move_to(0,0);c.curve_to(l*.25,-w*1.25,l*.70,-w*.95,l,0);c.curve_to(l*.70,w*.95,l*.25,w*1.25,0,0);c.fill()
        c.set_source_rgba(*np.clip(b*1.5,0,1),.75);c.set_line_width(max(1.,l*.022));c.move_to(0,0);c.line_to(l*.93,0);c.stroke();c.set_line_width(max(.7,l*.012))
        for q in(.25,.42,.59,.75):
            for sg in(1,-1):c.move_to(l*q,0);c.line_to(l*(q+.14),sg*w*.62*(1-abs(q-.45)));c.stroke()
        c.restore()
    def twig(x,y,a,l,d,k):
        n=9;px,py=x,y;pts=[]
        for i in range(n):a+=(r.random()-.5)*.34;px+=l/n*math.cos(a);py+=l/n*math.sin(a);pts.append((px,py,a))
        c.set_source_rgb(.24*k,.17*k,.10*k);c.set_line_width(N*.007*(.5+.5*d));c.move_to(x,y);[c.line_to(q[0],q[1]) for q in pts];c.stroke()
        for i,(X,Y,b) in enumerate(pts):
            if d>0 and i in(1,3,5,7):twig(X,Y,b+(1 if i%4==1 else -1)*(.60+.4*r.random()),l*.52,d-1,k)
            for sg in(1,-1):
                if r.random()<.86:one(X,Y,b+sg*(.55+.6*r.random()),N*(.056+.030*r.random()),k*(.78+.38*r.random()))
        one(px,py,a,N*.075,k*1.05)
    for k,z in((.50,1),(.74,2),(1.,3)):
        for i in range(5):a=i*1.257+z*.6+r.random()*.6;twig(N/2+N*.06*math.cos(a+2),N/2+N*.06*math.sin(a+2),a,N*(.34+.08*r.random()),1,k)
    a=array(s).astype(float);m=a[...,3:]/255;return np.where(m>.02,a[...,:3]/np.maximum(m,.02),0)/255,m[...,0]
def icons(z=48):
    out=np.zeros((z,z*len(ICONS),4),np.uint8);C=[(38,150,96),(150,96,52),(222,84,44),(130,70,220),(70,110,170),(220,60,70),(30,90,190),(40,60,150),(190,110,30),(210,60,150),(90,140,20),(50,150,60),(190,90,110),(120,80,50),(60,70,110),(120,100,140)]
    for i,k in enumerate(ICONS):s,c=surface(z,z);c.set_source_rgb(1,1,1);c.arc(z/2,z/2,z*.47,0,7);c.fill();c.set_source_rgb(*rgb(C[i]));c.arc(z/2,z/2,z*.41,0,7);c.fill();icon(c,k,z*.22,z*.22,z*.56);out[:,i*z:i*z+z]=array(s)
    return out
