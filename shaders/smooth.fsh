#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
// The camera on screen follows the mouse softly: yaw, pitch and the time of the last picture are kept from frame to frame in three texels; the fourth remembers when the hand was last drawn, which the game leaves out together with its display.
uniform sampler2D CamSampler;
uniform sampler2D DataSampler;
layout(location=0) out vec4 fragColor;
vec3 cell(int i){return texelFetch(DataSampler,cellAt(i),0).rgb;}
vec3 put(float v){float e=floor(log2(max(abs(v),1e-9)));if(abs(v)<1e-9)return vec3(0.);return float24(v);}
void main(){
    int i=int(gl_FragCoord.x);mat4 inv;for(int k=0;k<16;k++)inv[k/4][k%4]=real(cell(k));
    vec4 e=inv*vec4(0.,0.,1.,0.),a=inv*vec4(0.,0.,.5,1.);vec3 f=normalize(a.xyz/a.w-e.xyz/e.w);vec2 to=vec2(atan(-f.x,f.z),asin(clamp(f.y,-1.,1.)));
    float now=mod(GameTime*24000.,240.)+1.;vec2 s=vec2(real(texelFetch(CamSampler,ivec2(0,0),0).rgb),real(texelFetch(CamSampler,ivec2(1,0),0).rgb));float was=real(texelFetch(CamSampler,ivec2(2,0),0).rgb),dt=mod(now-was,240.);
    vec2 d=to-s;d.x=mod(d.x+3.14159265,6.2831853)-3.14159265;float aim=clamp(real(cell(60)),0.,1.);
    if(was<.5||dt>6.||any(isnan(s)))d=vec2(0.);
    d*=exp(-dt/mix(1.9,.55,aim));const vec2 LIM=vec2(.034,.026);d=LIM*tanh(d/LIM);                       // how far it stays behind
    s=to-d;s.x=mod(s.x+3.14159265,6.2831853)-3.14159265;
    fragColor=vec4(i==0?put(s.x):i==1?put(s.y):i==2?put(now):put(cell(17).g>.5?now:real(texelFetch(CamSampler,ivec2(3,0),0).rgb)),1.);
}
