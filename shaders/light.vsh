#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
uniform sampler2D InSampler;
uniform sampler2D AnimSampler;
layout(location=1) flat out mat4 inv;
layout(location=5) flat out vec4 feet;      // from the pivot, w = heading
layout(location=6) flat out vec4 eye;       // from the pivot, w = 1 when the frame data is there
layout(location=7) flat out vec4 misc;
layout(location=8) flat out vec4 blow;
layout(location=9) flat out vec4 bA[8];
layout(location=17) flat out vec4 bQ[8];
layout(location=25) flat out vec4 bE[4];
layout(location=29) flat out vec4 gO;
layout(location=30) flat out vec4 gQ;
bool slim;
#include <ultra:pose.glsl>
ivec2 org;
vec3 sk(int x,int y){return texelFetch(InSampler,org+skinAt(ivec2(x,y)),0).rgb;}
vec3 cell(int i){return texelFetch(InSampler,org+cellAt(i),0).rgb;}
vec3 chan(int k){return vec3(real(cell(40+4*k)),real(cell(41+4*k)),real(cell(42+4*k)));}
ivec2 word(int k){vec3 c=round(cell(43+4*k)*255.);return ivec2(c.g+c.r*256.,c.b);}
void main(){
    vec2 uv=vec2((gl_VertexIndex<<1)&2,gl_VertexIndex&2);
    gl_Position=vec4(uv*2.-1.,0.,1.);
    org=ivec2(0);
    for(int i=0;i<16;i++)inv[i/4][i%4]=real(cell(i));
    vec4 e=inv*vec4(0.,0.,1.,0.);eye=vec4(e.xyz/e.w,distance(cell(16)*255.,vec3(61.,203.,117.))<2.?1.:0.);
    int arm=(word(5).x&255)>>3;slim=arm==2;           // what the player's profile says: 1 broad arms, 2 slim ones; without it, slim skins leave a strip beside the arm empty
    if(arm==0){slim=true;for(int i=0;i<12;i++)slim=slim&&max(max(sk(54,20+i).r,sk(54,20+i).g),sk(54,20+i).b)+max(max(sk(55,20+i).r,sk(55,20+i).g),sk(55,20+i).b)<.004||distance(sk(54,20),vec3(1.,0.,1.))<.02;}
    int mode;vec3 pivot=trueEye(mode),move=chan(1);
    vec4 a=inv*vec4(0.,0.,.5,1.);vec3 f=normalize(a.xyz/a.w-eye.xyz);
    feet=vec4(chan(0)-pivot,move.x);
    float d=atan(-f.x,f.z)-move.x;d=mod(d+3.14159265,6.2831853)-3.14159265;
    ivec3 w2=ivec3(round(cell(51)*255.)),w3=ivec3(round(cell(55)*255.)),w7=ivec3(round(cell(71)*255.));float shot=w7.r>0?mod(GameTime*24000.-float(w7.g)+4.,256.)-4.:-1.;
    pose(move,chan(2),chan(3),word(0),word(1),vec2(-d,-asin(f.y)),w2,w3,chan(5),shot);
    if(mode==2&&w2.x==0){float c=cos(feet.w),s=sin(feet.w);vec3 e=eye.xyz-feet.xyz;holdUp(vec3(e.x*c+e.z*s,e.y,-e.x*s+e.z*c)/PX,normalize(vec3(f.x*c+f.z*s,f.y,-f.x*s+f.z*c)),move.z,w3,chan(5).x,shot);}
    misc=vec4(pivot,(slim?1.:0.)+2.*float(mode));
    ivec2 b=word(4);blow=vec4(chan(4)+chan(0)-pivot,b.x>0?mod(GameTime*24000.-float(b.y)+4.,256.)-4.:-1.);if(b.x==5&&blow.w>=0.&&blow.w<14.)blow.w+=100.;   // 100 and more: the taser
}
