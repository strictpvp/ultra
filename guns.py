"""The weapons: what they do and where things are on them. How they look: gunart.py, which makes city/work/guns.npz.
Skin pixels, grip at the origin, muzzle towards +z, y up, -x is the side the cases fly out."""
import json
from pathlib import Path
import numpy as np
# name, muzzle, where the cases come out, how high the eye is above the grip while aiming, how far the moving parts go, kick in the hands, size of the flash, ticks between cases (0 none), kind of case (0 brass, 1 red shell, 2 long brass)
MODEL=[('기관단총',(1.615,9.2),(-.42,1.65,1.3),3.22,0,1.,.30,2,0),('돌격소총',(1.444,12.),(-.36,1.8,1.5),2.57,1.1,1.35,.36,3,0),('산탄총',(1.88,11.35),(-.42,1.8,1.15),2.44,1.7,3.,.62,16,1),('저격총',(1.596,14.55),(-.36,1.75,1.05),3.05,1.5,5.2,.62,28,2),
       ('권총',(1.24,3.05),(-.28,1.4,.85),1.76,.8,1.6,.26,5,0),('리볼버',(1.64,5.3),(-.3,1.35,.3),2.37,0,2.8,.42,0,0),('기관권총',(1.25,4.05),(-.42,1.27,.95),2.26,.9,1.,.27,2,0)]
# rounds, ticks between shots, hurt, reload ticks, how far off (1/10000 of the way) aimed and from the hip, fires as long as the button is held, reach in 0.1 mm, bullets at once, hurt for another player
STAT=[(30,2,15,44,45,170,1,700000,1,10),(30,3,23,50,34,190,1,900000,1,13),(8,15,17,62,330,420,0,320000,7,6),(5,27,130,66,3,420,0,1500000,1,50),(12,5,26,36,60,180,0,700000,1,15),(6,8,58,54,40,220,0,800000,1,30),(25,2,12,34,95,240,1,500000,1,8)]
KICK=(38,75,420,900,130,380,45)                 # how far a shot throws the view up, 1/100 degree
LONG=4                                          # the first ones are held with both hands along the barrel
NOTE=['빠른 연사, 다루기 쉬움','강한 한 발, 반동 큼','가까이에서 한 방','조준경 확대. 머리 한 방, 몸통 절반, 팔다리 4분의 1','정확한 반자동','아주 강한 여섯 발','작고 빠른 연사']
ART=np.load(Path(__file__).parent/'city/work/guns.npz');RES,WIDTH=int(ART['res']),int(ART['width']);RELIEF=ART['relief'];AT=json.loads(str(ART['at']))      # weapon, layer (1 moves), z and y of the upper left corner, height and width, place, place of the small copy
def part(a):(h,w),(x,y)=a[4],a[5];return RELIEF[y:y+h,x:x+w]
def box(n):
    """Middle and half size of everything, with the way the moving parts go."""
    L=[a for a in AT if a[0]==n];s=MODEL[n][4];z0=min(a[2]-(s if a[1] else 0) for a in L);z1=max(a[2]+a[4][1]/RES for a in L);y1=max(a[3] for a in L);y0=min(a[3]-a[4][0]/RES for a in L);w=max(part(a)[...,:2].max() for a in L)/255*2+.02
    return (0,(y0+y1)/2,(z0+z1)/2),(w,(y1-y0)/2,(z1-z0)/2)
def blocks(n,most=7):
    """The weapon as a few blocks, for its shadow: again and again the largest rectangle that is mostly full."""
    k=RES//4;L=[a for a in AT if a[0]==n];_,(_,cy,cz),(_,b,l)=0,*box(n);H=int(b*8)+2,int(l*8)+2;g=np.zeros(H)
    for a in L:
        p=part(a)[...,:2].max(-1)/127.5;j=round((cy+b-a[3])*4);i=round((a[2]-cz+l)*4);p=p[:p.shape[0]//k*k,:p.shape[1]//k*k];q=p.reshape(p.shape[0]//k,k,-1,k);m=np.where((q>0).mean((1,3))>.45,q.max((1,3)),0);w=g[j:j+m.shape[0],i:i+m.shape[1]];np.maximum(w,m[:w.shape[0],:w.shape[1]],out=w)
    left=g>0;o=[]
    for _ in range(most):
        S=np.pad(np.where(left,1.,np.where(g>0,.15,-1.6)).cumsum(0).cumsum(1),((1,0),(1,0)));best=(0,)
        for y0 in range(H[0]):
            for y1 in range(y0+1,min(H[0],y0+20)+1):
                c=S[y1]-S[y0];low=np.minimum.accumulate(c);v=c-low;e=int(v.argmax())
                if v[e]>best[0]:a=int(np.flatnonzero(c[:e+1]==low[e])[0]);best=(v[e],y0,y1,a,e)
        if best[0]<3:break
        _,y0,y1,a,e=best;q=g[y0:y1,a:e];o.append(((0,cy+b-(y0+y1)/8,cz-l+(a+e)/8),(float(np.median(q[q>0])),(y1-y0)/8,(e-a)/8)));left[y0:y1,a:e]=False
    return o
f=lambda v:f'{v:.3f}'.rstrip('0').rstrip('.')+('.' if float(f'{v:.3f}')==int(float(f'{v:.3f}')) else '')
v3=lambda a:'vec3(%s)'%','.join(f(x) for x in a)
def arr(t,n,l,s=f):return f'const {t} {n}[{len(l)}]={t}[{len(l)}]({",".join(map(s,l))});\n'
def tables():
    """For the vertex shaders (poses, muzzle), for the pixel shaders that need a rough shape, for the one that draws the weapon and for the light."""
    M=MODEL;B=[box(i) for i in range(len(M))];o=arr('vec3','GUNC',[b[0] for b in B],v3)+arr('vec3','GUNB',[b[1] for b in B],v3);A=[blocks(i) for i in range(len(M))];n=[len(a) for a in A];A=sum(A,[]);G=arr('float','GS',[m[4] for m in M]);iv=lambda q:f'ivec2({q[1]},{q[0]})';jv=lambda q:f'ivec2({q[0]},{q[1]})';c=[sum(a[0]==i for a in AT) for i in range(len(M))]
    return (o+G+arr('vec2','GUNM',[m[1] for m in M],lambda a:f'vec2({f(a[0])},{f(a[1])})')+arr('vec3','GUNP',[m[2] for m in M],v3)+arr('float','GUNY',[m[3] for m in M])+arr('float','GUNK',[m[5] for m in M])+arr('float','GUNL',[s[3] for s in STAT]),
        o+arr('vec3','GA',[a[0] for a in A],v3)+arr('vec3','GH',[a[1] for a in A],v3)+arr('int','G0',[sum(n[:i]) for i in range(len(n)+1)],str),
        G+f'const float RES={RES}.;const int SIDE={WIDTH};\n'+arr('int','WL',[sum(c[:i]) for i in range(len(c)+1)],str)+arr('vec2','WO',[a[2:4] for a in AT],lambda a:f'vec2({f(a[0])},{f(a[1])})')+arr('ivec2','WN',[a[4] for a in AT],iv)+arr('ivec2','WP',[a[5] for a in AT],jv)+arr('ivec2','WF',[a[6] for a in AT],jv),
        arr('float','GUNF',[m[6] for m in M])+arr('float','GUNG',[m[7] for m in M])+arr('int','GUNE',[m[8] for m in M],str))
def outline(c,n,x,y,w,h):
    """The side view for the display, muzzle to the right, inside a box."""
    import cairo
    L=[a for a in AT if a[0]==n];z0=min(a[2] for a in L);z1=max(a[2]+a[4][1]/RES for a in L);y1=max(a[3] for a in L);y0=min(a[3]-a[4][0]/RES for a in L);k=min(w/(z1-z0),h/(y1-y0))
    for a in L:
        m=(part(a)[...,:2].max(-1)>0).astype(np.uint8)*255;H,W=m.shape;st=cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8,W);b=np.zeros((H,st),np.uint8);b[:,:W]=m;q=cairo.ImageSurface.create_for_data(b,cairo.FORMAT_A8,W,H,st);p=cairo.SurfacePattern(q);p.set_filter(cairo.FILTER_BEST);c.save();c.translate(x+w/2+(a[2]-(z0+z1)/2)*k,y+h/2-(a[3]-(y0+y1)/2)*k);c.scale(k/RES,k/RES);c.mask(p);c.restore()
if __name__=='__main__':
    print([len(t) for t in tables()]);[print(m[0],box(i),len(blocks(i))) for i,m in enumerate(MODEL)]
