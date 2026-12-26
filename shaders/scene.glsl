// What every pass has to know about the camera, the player and the last events, from the numbers in the lowest rows of the picture.
// The pose of the body is long work for one vertex, so one pass does it (POSE, see pose.vsh) and leaves its numbers in a small picture, four bytes each, a row for every player; the others read them. Nobody there: all of them 0.
uniform sampler2D InSampler;
#ifdef POSE
uniform sampler2D AnimSampler;
mat4 inv;vec4 feet,eye,misc,blow,bA[8],bQ[8],bE[4],gO,gQ;
layout(location=0) flat out vec4 POSED[30];
#else
uniform sampler2D PoseSampler;
#ifndef OTHER
#define ROW 0
#else
#define ROW OTHER
#endif
layout(location=1) flat out mat4 inv;
layout(location=5) flat out vec4 feet;      // from the pivot, w = heading
layout(location=6) flat out vec4 eye;       // from the pivot, w = 1 when the frame data is there
layout(location=7) flat out vec4 misc;
#ifdef BLOW
layout(location=8) flat out vec4 blow;      // place of the last blow from the pivot, age in ticks
layout(location=9) flat out vec4 muzzle;    // end of the barrel from the pivot, ticks since the last shot or -1
layout(location=10) flat out vec4 aimed;    // where the barrel points, shots in a row
layout(location=11) flat out vec4 foe;      // who shot at the player, from the pivot, ticks since then or -1
layout(location=12) flat out vec4 kinds;    // kind of the last blow, weapon in the hand, stamp of the shot, how much of what falls is worth drawing
layout(location=13) flat out vec4 port;     // where the cartridges come out; w: height of the ground there
layout(location=14) flat out vec4 aside;    // the way they fly
vec4 bA[8],bQ[8],bE[4],gO,gQ;
#else
vec4 blow;
layout(location=9) flat out vec4 bA[8];
layout(location=17) flat out vec4 bQ[8];
layout(location=25) flat out vec4 bE[4];
layout(location=29) flat out vec4 gO;
layout(location=30) flat out vec4 gQ;
#endif
#endif
ivec2 at_(){return ivec2((gl_VertexIndex<<1)&2,gl_VertexIndex&2);}
bool slim,noSun=false;
#include <ultra:joint.glsl>
#ifdef POSE
#include <ultra:pose.glsl>
#else
//GUNSV
#endif
#include <ultra:waves.glsl>
ivec2 org;
#ifdef OTHER
vec3 sk(int x,int y){return texelFetch(InSampler,org+skinOther(ivec2(x,y)),0).rgb;}
#else
vec3 sk(int x,int y){return texelFetch(InSampler,org+skinAt(ivec2(x,y)),0).rgb;}
#endif
vec3 cell(int i){return texelFetch(InSampler,org+cellAt(i),0).rgb;}
vec3 chan(int k){return vec3(real(cell(40+4*k)),real(cell(41+4*k)),real(cell(42+4*k)));}
ivec2 word(int k){vec3 c=round(cell(43+4*k)*255.);return ivec2(c.g+c.r*256.,c.b);}
#ifdef POSE
void scene(){
    for(int i=0;i<8;i++)bA[i]=bQ[i]=vec4(0.);for(int i=0;i<4;i++)bE[i]=vec4(0.);gO=vec4(0.,0.,0.,8.);gQ=vec4(0.,0.,0.,1.);
    org=ivec2(0);
    for(int i=0;i<16;i++)inv[i/4][i%4]=real(cell(i));
    vec4 e=inv*vec4(0.,0.,1.,0.);eye=vec4(e.xyz/e.w,distance(cell(16)*255.,vec3(61.,203.,117.))<2.?1.:0.);
#ifdef OTHER
    org=blockAt(OTHER,ScreenSize);if(eye.w<.5||distance(cell(16)*255.,vec3(61.,203.,117.))>=2.){eye.w=0.;for(int i=0;i<30;i++)POSED[i]=vec4(0.);return;}      // nobody there
#endif
    int flags=word(5).x&255,arm=(flags>>3)&3;slim=arm==2;           // what the player's profile says: 1 broad arms, 2 slim ones; without it, slim skins leave a strip beside the arm empty
    if(arm==0){slim=true;for(int i=0;i<12;i++)slim=slim&&max(max(sk(54,20+i).r,sk(54,20+i).g),sk(54,20+i).b)+max(max(sk(55,20+i).r,sk(55,20+i).g),sk(55,20+i).b)<.004||distance(sk(54,20),vec3(1.,0.,1.))<.02;}
    noSun=(round(texelFetch(InSampler,cellAt(63),0).g*255.)>31.5);
    int mode;vec3 pivot=trueEye(mode),move=chan(1);
    vec4 a=inv*vec4(0.,0.,.5,1.);vec3 f=normalize(a.xyz/a.w-eye.xyz);
#ifdef OTHER
    mode=1;f=normalize(chan(9)+vec3(0.,1e-5,0.));      // where the other one looks
#endif
    feet=vec4(chan(0)-pivot,move.x);
#ifdef OTHER
    float d=length(f.xz)<.03?0.:atan(-f.x,f.z)-move.x;
#else
    float d=headingOf(inv)-move.x;
#endif
    d=mod(d+3.14159265,6.2831853)-3.14159265;
    ivec3 w2=ivec3(round(cell(51)*255.)),w3=ivec3(round(cell(55)*255.)),w7=ivec3(round(cell(71)*255.));float shot=w7.r>0?mod(GameTime*24000.-float(w7.g)+4.,256.)-4.:-1.;
    pose(move,chan(2),chan(3),word(0),word(1),vec2(-d,-asin(clamp(f.y,-1.,1.))),w2,w3,chan(5),shot);
    if((mode==2||mode==5)&&(w2.x==0||w2.x==13)){float c=cos(feet.w),s=sin(feet.w);vec3 e=eye.xyz-feet.xyz;holdUp(vec3(e.x*c+e.z*s,e.y,-e.x*s+e.z*c)/PX,normalize(vec3(f.x*c+f.z*s,f.y,-f.x*s+f.z*c)),d,move.z,w3,chan(5).x,shot);}
    misc=vec4(pivot,(slim?1.:0.)+2.*float(mode));
    float wk=max(-chan(3).z,0.);if(wk>.001){vec2 w=chan(0).xz,Z=vec2(-sin(move.x),cos(move.x));float q,far=distance(w,pivot.xz+eye.xz);feet.y+=w2.x==17||w2.x==18?wavesK(w,far,wk,q):afloat(w,w+Z*(w2.x==22?1.44:.10),Z,far,wk);}       // in the water, in a boat: up and down with the waves
    for(int i=0;i<4;i++){POSED[i]=inv[i];POSED[23+i]=bE[i];}POSED[4]=feet;POSED[5]=eye;POSED[6]=misc;for(int i=0;i<8;i++){POSED[7+i]=bA[i];POSED[15+i]=bQ[i];}POSED[27]=gO;POSED[28]=gQ;POSED[29]=vec4(noSun?1.:0.,shot,0.,0.);
}
#else
vec4 posed(int i){vec4 r;for(int k=0;k<4;k++){uvec4 c=uvec4(round(texelFetch(PoseSampler,ivec2(i*4+k,ROW),0)*255.));r[k]=uintBitsToFloat(c.r|c.g<<8|c.b<<16|c.a<<24);}return r;}
void scene(){
    org=ivec2(0);inv=mat4(posed(0),posed(1),posed(2),posed(3));for(int i=0;i<4;i++)bE[i]=posed(23+i);      // what goes out is never written with an index that changes (vectors, matrices): NVIDIA refuses that
    feet=posed(4);eye=posed(5);misc=posed(6);for(int i=0;i<8;i++){bA[i]=posed(7+i);bQ[i]=posed(15+i);}gO=posed(27);gQ=posed(28);vec4 e=posed(29);noSun=e.x>.5;slim=(int(misc.w+.5)&1)>0;
#ifdef BLOW
    float shot=e.y;ivec3 w7=ivec3(round(cell(71)*255.));vec3 pivot=misc.xyz;
    ivec3 b=ivec3(round(cell(59)*255.));bool struck=b.y>127;b.y&=127;blow=vec4(chan(4)+chan(0)-pivot,b.y>0?mod(GameTime*24000.-float(b.z)+4.,256.)-4.:-1.);
    muzzle=vec4(0.,0.,0.,gO.w<7.5&&shot<66.?shot:-1.);aimed=vec4(0.,0.,1.,float(w7.b));foe=vec4(vec3(chan(7).xy,chan(8).y)+chan(0)-pivot,b.x>0?mod(GameTime*24000.-float(b.x)+4.,256.)-4.:-1.);kinds=vec4(float(b.y)+(struck?.25:0.),floor(gO.w),float(w7.g),noSun?1.:0.);port=vec4(0.);aside=vec4(0.);
    if(muzzle.w>-.5){
        int id=int(gO.w);float c=cos(feet.w),s=sin(feet.w);mat3 W=mat3(vec3(c,0.,s),vec3(0.,1.,0.),vec3(-s,0.,c));
        muzzle.xyz=feet.xyz+W*(gO.xyz+qrot(gQ,vec3(0.,GUNM[id])))*PX;aimed.xyz=W*qrot(gQ,vec3(0.,0.,1.));
        port=vec4(feet.xyz+W*(gO.xyz+qrot(gQ,GUNP[id]))*PX,feet.y+.012);aside=vec4(W*qrot(gQ,normalize(vec3(-1.,.75,-.12))),1.);
    }
#endif
}
#endif
