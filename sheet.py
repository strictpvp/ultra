"""One item sprite holding every mesh corner and every texture. Corner = 8 texels:
0,1 position (3x16 bit)  2 normal  3 tag 71,194 + face >> 16,kind | class<<3 | page<<5 | small<<7  4 light uv.x hi,lo uv.y hi  5 uv.y lo, material | colour hi<<5, tile v lo  6 tile u hi,lo, v hi  7 face hi,lo, corner | colour lo<<2
Kinds: 0 nothing, 1 mesh (0 street, 1 room, 2 open air, 3 draped over the land), 2 loose thing, 3 its numbers, 4 seen from afar (0 and 3 only when their square or tile is far, 1 always, 2 flats), 5 frame numbers (1 backdrop), 6 people, 7 = 255 index face.
Long meshes do not get a model each: index faces 0..1023 are shared, and the first face of the piece comes in as a constant tint."""
import numpy as np,struct,zlib
# The game puts a rim of one texel round every sprite: a wider sheet than 4094 would make its atlas 8192 wide, and half of it empty
W=4094;PER=255;MAIN=360570;BLOCK=1024;SPAN=36.;TILE=16.
def png(path,a):
    h,w,c=a.shape;raw=np.concatenate([np.zeros((h,1),np.uint8),a.reshape(h,w*c)],1).tobytes()
    ch=lambda k,d:struct.pack('>I',len(d))+k+d+struct.pack('>I',zlib.crc32(k+d))
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>2I5B',w,h,8,{3:2,4:6}[c],0,0,0))+ch(b'IDAT',zlib.compress(raw,4))+ch(b'IEND',b''))
def hl(x,lo,hi):
    v=np.clip(np.round((np.asarray(x,float)-lo)/(hi-lo)*65535),0,65535).astype(int);return v>>8,v&255
class Sheet:
    def __init__(s,faces):
        s.rows=-(-min(faces,MAIN)//PER);s.top=s.rows*2;s.room=min(faces,MAIN+BLOCK*BLOCK//32);s.data=np.zeros((s.top+BLOCK,W,4),np.uint8);s.data[...,3]=255;s.n=0;s.tex=[];s.quads(255,np.zeros((1024,4,3)),np.zeros((1024,4,3)))
    def quads(s,kind,P,N,L=None,T=None,M=0,C=0,raw=None,span=SPAN,l8=None):
        """P,N (faces,4,3), L light uv 0..1, T tile uv in metres (+-TILE), M material, C colour number, raw (faces,4,6) bytes in place of the position, l8 (faces,4,3) three bytes in place of the light uv. Returns face ids."""
        f=len(P);i=s.n+np.arange(f)
        for a in range(0,f,65536):s._put(slice(a,min(f,a+65536)),i,kind,P,N,L,T,M,C,raw,span,l8)
        s.n+=f;assert s.n<=s.room,('mesh rows full',s.n);return i
    def _put(s,q,i,kind,P,N,L,T,M,C,raw,span,l8):
        g=lambda a:a[q] if np.ndim(a) and len(a)==len(i) else a;i,kind,P,N,L,T,M,C,raw,l8=[g(v) for v in(i,kind,P,N,L,T,M,C,raw,l8)];f=len(P);I=i[:,None]*np.ones((1,4),int);c=np.arange(4)[None]*np.ones((f,1),int);z=np.zeros((f,4,2))
        x,y=s.spot(I);x=x+np.where(c>=2,8,0);y=y+np.where((c==1)|(c==2),1,0)
        ph,pl=hl(P,-span,span);n=np.clip(np.round(np.asarray(N,float)*127+128),0,255).astype(int)
        lh,ll=hl(z if L is None else L,0,1);th,tl=hl(z if T is None else T,-TILE,TILE);one=np.ones((f,4),int)
        if l8 is not None:lh,ll=np.stack([l8[...,0],l8[...,3] if l8.shape[-1]>3 else l8[...,0]*0],-1),l8[...,1:3]
        M=np.broadcast_to(np.asarray(M),(f,))[:,None]*one;K=np.broadcast_to(np.asarray(kind),(f,))[:,None]*one
        C=np.broadcast_to(np.asarray(C),(f,))[:,None]*one;M=M+((C>>6)<<5);c=c+((C&63)<<2)
        if raw is not None:ph,pl=raw[...,:3],raw[...,3:]
        for j,t in enumerate([ph,pl,n,np.stack([one*71,194+(I>>16),K],-1),np.stack([lh[...,0],ll[...,0],lh[...,1]],-1),np.stack([ll[...,1],M,tl[...,1]],-1),np.stack([th[...,0],tl[...,0],th[...,1]],-1),np.stack([I>>8&255,I&255,c],-1)]):s.data[y,x+j,:3]=t
    def spot(s,i,at=None):
        """Where a face lies: 255 to a pair of rows; those past MAIN in a block of their own (at: its place in the finished sheet), 64 to a pair of rows."""
        i=np.asarray(i);e=i-MAIN;b=(0,s.top) if at is None else at;k=BLOCK//16;return np.where(e<0,i%PER*16,b[0]+e%k*16),np.where(e<0,i//PER*2,b[1]+e//k*2)
    def pad(s):
        """Empty faces, so that the last index model of a piece finds nothing to draw."""
        k=-s.n%4;k and s.quads(0,np.zeros((k,4,3)),np.zeros((k,4,3)))
    def image(s,a):s.tex.append(np.asarray(a));return len(s.tex)-1
    def finish(s,most=7960):
        """Places the pictures in the given order, each on the lowest free stretch. Leaves the sheet in s.a and returns the corners."""
        s.tex.append(s.data[s.top:,:BLOCK,:3]);l=len(s.tex);order=[*range(l-2),l-1,l-2];at={}                 # the block fills the gap before the band at the bottom
        sky=np.full(-(-W//32),s.top)
        for i in order:
            h,w=s.tex[i].shape[:2];k=-(-w//32);t=[sky[a:a+k].max() for a in range(len(sky)-k+1) if a*32+w<=W];a=int(np.argmin(t));at[i]=(a*32,int(t[a]));sky[a:a+k]=t[a]+h
        H=-(-int(sky.max())//8)*8;assert H<=most,('sheet too tall',int(sky.max()),'faces',s.n);out=np.zeros((H,W,4),np.uint8);out[...,3]=255;out[:s.top]=s.data[:s.top]
        for i,(x,y) in at.items():a=s.tex[i];out[y:y+a.shape[0],x:x+a.shape[1],:a.shape[2]]=a
        s.H=H;s.a=out;s.block=at[l-1];return at
    def speck(s,i,tint=0):
        X,Y=[int(q) for q in s.spot(i,s.block)];u=lambda x:x/W*16;v=lambda y:y/s.H*16;return {'from':[7.9999,7.9999,8],'to':[8.0001,8.0001,8],'shade':False,'faces':{'south':{'uv':[u(X+.5),v(Y+.5),u(X+8.5),v(Y+1.5)],'texture':'#m','tintindex':tint}}}
    def model(s,ids,shape=None,tint=None):
        """shape: (centre, rotation in degrees x y z, width, height) per face in metres, stored at half size; without it the face is a speck in the middle."""
        tint=[0]*len(ids) if tint is None else tint;e=[s.speck(int(i),t) for i,t in zip(ids,tint)]
        for q,g in zip(e,shape or []):
            c,a,w,h=g;o=[round(8+8*float(v),5) for v in c];w,h=max(w,4e-4)*4,max(h,4e-4)*4
            q.update({'from':[round(o[0]-w,5),round(o[1]-h,5),o[2]],'to':[round(o[0]+w,5),round(o[1]+h,5),o[2]],'rotation':dict(origin=o,**{k:round(float(v),4) for k,v in zip('xyz',a)})})
        return dict(textures=dict(m='ultra:item/sheet',particle='ultra:item/sheet'),elements=e)
STEP=(1024,256,64,16,4)
def pieces(first,n):
    """Item model showing faces first .. first+n through the shared index models."""
    o=[];i=0
    for k in STEP:
        while n-i>=k or k==4 and n>i:o.append(dict(type='minecraft:model',model=f'ultra:item/q{k}',tints=[dict(type='minecraft:constant',value=int(first+i))]));i+=k
    return dict(type='minecraft:composite',models=o)
