// ---- meshes stored in the item sheet, and the numbers written for the post effect ----
uniform sampler2D Sampler0;
vec3 uNormal;
vec3 uPos;           // place in the town
vec4 uUv;            // tile uv, light uv
ivec4 uKind;         // kind | class<<4 | page<<8 | mode<<12, sheet x, sheet y, material
vec4 uTint;
vec3 uCut;           // place in the rectangle, corner shade
vec4 uProbe;         // light of the lamps, share of the sky
vec4 uSide;          // left and right edge at the top and bottom
vec3 uSkin;          // normal in the frame of the rectangle
// Every place handed on costs the pixel shader registers, and so does every number it has to keep; with too many the driver works on 8 pixels at a
// time instead of 16. So the game's own places are used for the smooth ones (see send()), and what is the same all over a face goes as it is.
layout(location=7) out vec4 uSmooth;        // normal, first number of uSkin
layout(location=8) flat out ivec4 uFlat;    // kind (0: not ours), sheet x, sheet y, material
layout(location=9) flat out ivec4 uMore;    // class and the last of the sides, page, mode, the other sides
layout(location=10) flat out vec4 uData;    // camera, or the number of a cell
layout(location=11) flat out vec4 uTone;    // tint
layout(location=12) flat out vec4 uDay0;layout(location=13) flat out vec4 uDay1;layout(location=14) flat out vec4 uDay2;layout(location=15) flat out vec2 uDay3;      // daylight
//TEX
#ifndef OIT_ALPHA_ONLY
#define LITE (texelFetch(Sampler2,ivec2(0),0).g<.3)      // the light picture: the server takes the night vision away (logic.py, look/pick)
#else
#define LITE false
#endif
float near_;                  // where the far town begins
ivec2 sheet,at0;
#define TILEAT(q) texelFetch(Sampler0,sheet+TILEMAP+(q),0).rgb
#define LANDAT(q) texelFetch(Sampler0,sheet+LAND+(q),0).rgb
#include <ultra:tiles.glsl>
#include <ultra:camera.glsl>
vec3 tx(int i){return round(texelFetch(Sampler0,at0+ivec2(i,0),0).rgb*255.);}
ivec2 corner(int f,int c){int e=f-MAIN;ivec2 k=ivec2(c>=2?8:0,(c==1||c==2)?1:0);return e<0?ivec2((f%255)*16,(f/255)*2)+k:BLOCK+ivec2((e%64)*16,(e/64)*2)+k;}
vec4 probeAt(ivec3 c){return vec4(dec(texelFetch(Sampler0,sheet+slot(c.y)+c.xz,0).rgb),texelFetch(Sampler0,sheet+slot(10+c.y/3)+c.xz,0)[c.y%3]);}
vec4 probe(vec3 p){
    if(!source(p))return vec4(0.,0.,0.,1.);
    vec3 g=clamp((p-vec3(-144.,0.,-64.))*vec3(2.,1.,2.)-.5,vec3(0.),vec3(574.99,8.99,254.99));ivec3 i=ivec3(g);vec3 f=g-vec3(i);const ivec2 e=ivec2(0,1);
    return mix(mix(mix(probeAt(i),probeAt(i+e.yxx),f.x),mix(probeAt(i+e.xxy),probeAt(i+e.yxy),f.x),f.z),
               mix(mix(probeAt(i+e.xyx),probeAt(i+e.yyx),f.x),mix(probeAt(i+e.xyy),probeAt(i+1),f.x),f.z),f.y);
}
void gone(){gl_Position=vec4(2.,2.,2.,1.);}
#include <ultra:people.glsl>
#include <ultra:waves.glsl>
bool ultra(){
    at0=ivec2(UV0*vec2(textureSize(Sampler0,0)));
    uKind=ivec4(0);uNormal=Normal;uPos=Position;uUv=vec4(0.);uData=vec4(0.);uTint=vec4(1.);uCut=vec3(0.);uProbe=vec4(0.);uSide=vec4(0.,0.,1.,1.);
    vec3 tag=tx(3);
    if(tag.x!=71.||tag.y<194.||tag.y>201.)return false;
    vec3 id=tx(7);int face=(int(tag.y)-194)*65536+int(id.x)*256+int(id.y),cn=int(id.z)&3,tg=int(tag.z),shade=0;sheet=at0-corner(face,cn);ivec3 tint=ivec3(round(Color.rgb*255.));
    if(tg==255){face+=(tint.r&7)*65536+tint.g*256+tint.b;shade=tint.r>>3;at0=sheet+corner(face,cn);tg=int(tx(3).z);id=tx(7);}
    int kind=tg&7,cls=(tg>>3)&3;float rolled=0.;
    vec3 raw=vec3(CameraBlockPos)-CameraOffset;int mode=modeOf(raw.y);vec3 eye=raw+vec3(0.,mode==0?0.:liftOf(raw.y,mode)+landAt(raw.xz),0.),here=Position+raw;
    if(kind==0){uKind.x=8;gone();return true;}
    bool lite=LITE;float sent=max(FogRenderDistanceEnd-16.,48.),land_=min(RT,sent);near_=min(lite?NEARBY:FAR,sent);      // the game does not send what is further off than the view distance: there the far town takes over sooner

    int mat=int(tx(5).y)&31;
    if((mat==14||mat==22&&int(tx(4).x)>>5==1)&&kind==1&&cls!=3){               // a leaf or falling water seen from behind: its corners in the other order
        vec3 q[3];for(int i=0;i<3;i++){ivec2 f=sheet+corner(face,i==2?3:i);q[i]=(round(texelFetch(Sampler0,f,0).rgb*255.)*256.+round(texelFetch(Sampler0,f+ivec2(1,0),0).rgb*255.))/65535.*2.-1.;}
        vec3 e=(eye-here)/SPAN;if(cls==2){vec3 X=-normalize(Normal);e=vec3(e.x*X.z-e.z*X.x,e.y,e.x*X.x+e.z*X.z);}
        if(dot(cross(q[1]-q[0],q[2]-q[0]),e-q[0])<0.)at0=sheet+corner(face,3-cn);
    }
    vec3 a=tx(4),b=tx(5),t=tx(6);
    if(kind==1&&cls==0&&mode>0&&mat!=14){       // flat faces turned away from anywhere the camera can be: nothing more to work out
        ivec3 n=ivec3(tx(2));int k=(cn+2)&3;if(n==ivec3(round(texelFetch(Sampler0,sheet+corner(face,k)+ivec2(2,0),0).rgb*255.))&&n==ivec3(round(texelFetch(Sampler0,sheet+corner(face,k^1)+ivec2(2,0),0).rgb*255.))){
            vec3 N=(vec3(n)-128.)/127.,q=(tx(0)*256.+tx(1))/65535.*2.-1.;if(dot(q*SPAN+here-eye,N)>(mode==3?6.6:2.6)+.25){gone();return true;}
        }
    }
#ifdef GLINT                                  // the town, near and far, wears the mark of enchanted items: that gives it a pipeline of its own, without people, cars, the sea and the far blocks of flats
    if(kind!=1&&kind!=4||mat==19||mat==21||mat==22){gone();return true;}
#define kind (kind==4?4:1)
#endif
    uKind=ivec4(kind|cls<<4|((tg>>5)&3)<<8|(lite?mode|16:mode)<<12,sheet,mat);
    uUv=vec4((vec2(t.x*256.+t.y,t.z*256.+b.z)/65535.*2.-1.)*16.,vec2(a.x*256.+a.y,a.z*256.+b.x)/65535.);
    if(kind==3||kind==5){                       // frame data: small squares in the lowest rows of the picture
        if(mode==0||kind==3&&UV2.x==48&&ownerOf(UV2)==slotOf(raw.y)){gone();return true;}      // one's own shadow comes from the real body
        vec2 q=vec2(cn>=2?1.:0.,(cn==1||cn==2)?0.:1.);int cell=int(a.x);
        int block=kind==5&&cell!=17?blockOf(ownerOf(UV2),slotOf(raw.y)):0;vec2 px=vec2(cellAt(cell))+q;float z=.9999;vec3 c;
        if(kind==3){px=vec2(propCell(tint.b,cell))+q;c=cell<9?float24(here[cell%3]):vec3(0.,0.,a.y/255.);}
        else if(cls==1){px=q*vec2(block==0?DATA.x:448,DATA.y);z=.99;c=vec3(0.);}
        else if(cell<16){mat4 inv=inverse(lens(mode)*view(mode,eye));c=float24(inv[cell/4][cell%4]);}
        else if(cell==16)c=vec3(61.,203.,117.)/255.;
        else if(cell==17)c=vec3(1.);        // held in the hand: the game leaves it out while its display is hidden (F1)
        else if(cell<40)c=vec3(0.);
        else{int k=(cell-40)%4;float v=here[k%3];if(cell>=44)v-=round(v/128.)*128.;c=k<3?float24(v):Color.rgb;}
        px+=vec2(blockAt(block,ScreenSize));uData=vec4(c,1.);gl_Position=vec4(px/ScreenSize*2.-1.,z,1.);return true;
    }
    vec3 v=(tx(0)*256.+tx(1))/65535.*2.-1.,p;
    int co=(int(id.z)>>2)|((int(b.y)>>5)<<6);uTint=vec4(texelFetch(Sampler0,sheet+PALETTE+ivec2(co%64,co/64),0).rgb*2.,0.);
    if(kind==1){
        if(cls==0&&distance(floor((here.xz-ORG)*.0625)*16.+8.+ORG,eye.xz)>near_||cls==3&&distance(here.xz,eye.xz)>land_){gone();return true;}
        uNormal=(tx(2)-128.)/127.;p=v*(cls==3?LONG:SPAN);
        if(cls==0&&shade>0&&abs(uNormal.y)<.5&&(mat==3||mat==4||mat==10||mat==15))uTint.rgb*=SHADE[shade];
        if(cls==2){vec3 X=-normalize(Normal);p=vec3(p.x*X.z+p.z*X.x,p.y,-p.x*X.x+p.z*X.z);uNormal=vec3(uNormal.x*X.z+uNormal.z*X.x,uNormal.y,-uNormal.x*X.x+uNormal.z*X.z);}
        p+=here;if(mat==14)p+=vec3(sin(GameTime*7539.8+p.x*.9+p.y*.7),0.,cos(GameTime*6283.2+p.z*.8+p.y*.6))*.022*clamp((p.y-here.y-1.)*.4,0.,1.);if(cls<2&&(tg>>7)>0){uCut.x=1.;uProbe=probe(p+uNormal*.12);}
#ifndef GLINT
        if(mat==22){                            // the fountain: see fountain.py
            int part=int(uUv.z*8.);float T=GameTime*1200.;vec3 e=normalize(p-eye);
            if(part==2){vec3 q=normalize(uNormal);float s=uUv.y;p+=normalize(cross(e,q)+1e-5)*uUv.x*(uUv.w>.5?.020+.050*s:.016+.036*s);uUv=vec4(uUv.xy,2.,uUv.w);}
            else if(part==3){                   // on its way since it left; then it starts again, a little different
                float low=here.y+(uUv.w<.5?.36:1.38),seed=uUv.w,l=distance(p,eye);if(l>42.){gone();return true;}
                vec3 q=normalize(uNormal)*uUv.x;float t1=(q.y+sqrt(max(q.y*q.y+19.62*(p.y-low),0.)))/9.81+.03,c=T/t1+uUv.y,k=floor(c);vec3 j=fract(sin(vec3(k*12.9+seed*78.2,k*39.3+seed*11.1,k*7.7+seed*51.7))*43758.5453)-.5;q+=j*vec3(.5,.35,.5);float a=fract(c)*t1;
                p+=q*a-vec3(0.,4.905*a*a,0.);q.y-=9.81*a;vec3 D=normalize(q-e*dot(q,e)+vec3(0.,1e-3,0.)),R=normalize(cross(e,D));float w=(.0045+.006*fract(seed*91.7))*max(1.,l*.13),h=w+length(q)*.006;vec2 s=vec2(cn>=2?1.:-1.,cn==0||cn==3?1.:-1.);
                p+=R*s.x*w+D*s.y*h;if(p.y<low-.02)p.y=low-.02;uUv=vec4(s,3.,seed);
            }else uUv=vec4(uUv.xy,float(part),uUv.w);
        }
#endif
        if(cls==3){vec3 g=vec3(landAt(p.xz),landAt(p.xz+vec2(4.,0.)),landAt(p.xz+vec2(0.,4.)));p.y+=mat==13?g.x-dropAt(p.xz):g.x;if(uNormal.y>.5)uNormal=normalize(vec3(g.x-g.y,4.,g.x-g.z));}
    }else if(kind==4){
        if(mode>0&&ownerOf(UV2)!=slotOf(raw.y)){gone();return true;}      // everybody has a far town of their own
        p=v*vec3(1600.,288.,1600.);uNormal=(tx(2)-128.)/127.;
        if(cls==0){if(distance(vec2(a.xy)*16.+8.+ORG,eye.xz)<=near_){gone();return true;}if(b.x>0.&&abs(uNormal.y)<.5&&(mat==3||mat==4||mat==10||mat==15))uTint.rgb*=SHADE[int(b.x)];}
        if(cls==3&&distance(vec2(a.xy)*64.+32.+ORG,eye.xz)<=land_){gone();return true;}
#ifndef GLINT
        if(mat==19){                            // the sea: rings round the eye, close ones near by, out to the horizon
            float t=length(v.xz),r=3.*(exp(7.6*t)-1.),q=0.;vec2 w=eye.xz+v.xz/max(t,1e-6)*r;bool in_=all(lessThan(abs(w),vec2(1279.,959.)));float deep=in_?SEA-landAt(w)+dropAt(w):30.;
            float y=SEA+waves(w,r,deep,q);uUv=vec4(deep,q,r,0.);uNormal=vec3(0.,1.,0.);p=vec3(w.x,deep<-6.?SEA-60.:y,w.y);float end=.9*abs(ProjMat[3][2]/min(abs(ProjMat[2][2]),-1e-9)*-1.);if(r>end&&end>200.)p=eye+(p-eye)*end/r;
        }else if(mat==21){                      // grass: tufts on the open land in three rings round the eye, every half metre, metre and two metres, out to 62 m
            float R=floor(v.y*4.+.5),C=.5*exp2(R);vec2 g=floor(eye.xz/C)+floor(v.xz*32.+.01),h=vec2(fract(sin(dot(g,vec2(12.9898,78.233)))*43758.5453),fract(sin(dot(g,vec2(39.346,11.135)))*24634.6345)),w=(g+.1+.8*h)*C;vec3 s=vec3(w.x,0.,w.y);float l=distance(w,eye.xz),k=(1.-smoothstep(23.,28.,l/C))*(R<.5?1.:smoothstep(10.5,14.,l/C));
            if(k<=0.||abs(w.x)>1270.||abs(w.y)>950.||source(s)){gone();return true;}
            vec2 b=landBoth(w);float e=landAt(w+vec2(1.5,0.))-b.x,f=landAt(w+vec2(0.,1.5))-b.x,patch_=sin(w.x*.23+sin(w.y*.17)*2.)*sin(w.y*.21+1.3);if(b.y>.32||b.x<SEA+5.5||abs(e)+abs(f)>.75){gone();return true;}
            float a=h.x*6.28318,high=(.24+.20*h.y+.12*patch_)*k*(1.+.12*R),top=(cn==0||cn==3)?1.:0.,x=(cn>=2?.5:-.5),wide=R<.5?1.:C*1.7;vec2 X=vec2(cos(a),sin(a));if(dot(X,vec2(eye.z-w.y,w.x-eye.x))<0.)X=-X;vec2 wind=vec2(sin(GameTime*7539.8+w.x*.6+w.y*.3),sin(GameTime*6283.2+w.y*.7))*.05+vec2(.03,.02);
            p=vec3(w.x,b.x-b.y-.03,w.y)+vec3(X.x*x*wide+wind.x*top,high*top,X.y*x*wide+wind.y*top);uNormal=normalize(vec3(-e*.6,1.,-f*.6));uUv=vec4(x+.5,top,h.x*17.+h.y*5.+R*32.,patch_*.5+.5);uTint=vec4(1.);
        }else
#endif
        if(uNormal.y<-.99){vec2 e=normalize(p.xz-eye.xz+1e-4);p.xz+=vec2(-e.y,e.x)*(cn>=2?1.:-1.)*(uNormal.x*.5+.5)*8.;uNormal=vec3(-e.x*.5,.8,-e.y*.5);}
    }else if(kind==2){                          // loose thing: the model itself has the real corners
        vec3 s=tx(1);bool top=cn==0||cn==3;ivec2 other=at0+ivec2(1,top?1:-1);vec3 o=round(texelFetch(Sampler0,other,0).rgb*255.);
        uSide=(top?vec4(s.x,o.x,s.y,o.y):vec4(o.x,s.x,o.y,s.y))/255.;
        uTint=vec4(tx(0)/255.*2.,1.);bool boat=cls==0&&a.y>100.;if(uTint.r>1.95)uTint.rgb=PAINT[boat?tint.g&15:tint.g%12]*min(uTint.g,1.);
        else if(mat==18){                     // the blue and red lamps of the police: two short flashes in turn while they are on (paint 11)
            bool red=uTint.r>.925&&uTint.g<.06,blue=uTint.b>.9&&uTint.r<.06;if(red||blue){float q=fract(GameTime*24000./14.+(blue?.5:0.));uTint.rgb*=tint.g%12==11?(q<.14||q>.24&&q<.40?7.:.10):.35;}
        }
        uCut=vec3(cn>=2?1.:0.,top?1.:0.,a.x/255.);uSkin=(tx(2)-128.)/127.;
        p=here;vec3 N=normalize(Normal);
        if(cls>0){                              // wheels: the way they have rolled follows from where they are; the front ones steer
            vec2 e=vec2(a.z-128.,b.x-128.)/127.*.45;float y=atan(N.x,N.z)-a.y/256.*6.28318;vec2 Z=vec2(sin(y),cos(y)),c=p.xz-vec2(Z.y,-Z.x)*e.x-Z*e.y;const float R=.345;
            rolled=dot(c-6.28318*R*round(c/(6.28318*R)),Z)/R;
            if(cls==3){                         // the driver's door: tint.g carries when it began to open (1-8) or to close (11-18), or that it is open (10); tint.r then the way the car looks
                int k=tint.g/12;float t=0.;if(k==10)t=1.;else if(k>0){t=clamp((mod(GameTime*24000.-2.*float(k>10?k-11:k-1)+1.5,16.)-1.5)/12.,0.,1.);if(k>10)t=1.-t;t=t*t*(3.-2.*t);}
                if(k>0){e*=2./.45;y=float(tint.r)/256.*6.28318;Z=vec2(sin(y),cos(y));c=p.xz-vec2(Z.y,-Z.x)*e.x-Z*e.y;float s=-1.12*t,q=atan(N.x,N.z)+s,l=length(N.xz);y+=s;Z=vec2(sin(y),cos(y));p.xz=c+vec2(Z.y,-Z.x)*e.x+Z*e.y;if(l>1e-3)N.xz=vec2(sin(q),cos(q))*l;}
            }
            if(cls==1&&tint.r>0&&tint.g<12){float s=(128.-float(tint.r))/127.*.62,l=length(N.xz);y+=s;Z=vec2(sin(y),cos(y));p.xz=c+vec2(Z.y,-Z.x)*e.x+Z*e.y;y+=a.y/256.*6.28318;N.xz=vec2(sin(y),cos(y))*l;}
        }
        if(boat){float y=float(tint.r)/256.*6.28318;vec2 e=vec2(a.z-128.,b.x-128.)/127.*2.75,Z=vec2(sin(y),cos(y)),c=p.xz-vec2(Z.y,-Z.x)*e.x-Z*e.y;p.y+=afloat(p.xz,c,Z,distance(c,eye.xz),tint.b==200?float(tint.g>>4)/15.:.8);}      // every corner knows how far it is from the middle, and tint.r how the boat lies
        uNormal=N;uProbe=probe(p+N*.12);
    }else{if(!person(cls,mat,v,tint,here,mode,p)){gone();return true;}}
#undef kind
    mat4 V=mode==0?ModelViewMat:view(mode,eye);uPos=p;uData=vec4(eye-transpose(mat3(V))*V[3].xyz,rolled);gl_Position=lens(mode)*V*vec4(p-eye,1.);
    return true;
}
void send(){
    uFlat=ivec4(uKind.x&15,uKind.yzw);uMore=ivec4((uKind.x>>4)&3|int(uSide.w*255.+.5)<<8,(uKind.x>>8)&3,uKind.x>>12,int(uSide.x*255.+.5)|int(uSide.y*255.+.5)<<8|int(uSide.z*255.+.5)<<16);uTone=uTint;
#ifndef OIT_ALPHA_ONLY
    daylight();uDay0=vec4(SUN,DAY);uDay1=vec4(SUN_COL,DUSK);uDay2=vec4(SKYLIT,DISC.x);uDay3=DISC.yz;
    vertexColor=uUv;lightMapColor=uProbe;overlayColor=vec4(uPos,uCut.z);texCoord0=uCut.xy;sphericalVertexDistance=uSkin.y;cylindricalVertexDistance=uSkin.z;uSmooth=vec4(uNormal,uSkin.x);
#else
    vertexColor=vec4(1.);texCoord0=UV0;
#endif
}
