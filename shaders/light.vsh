#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#define BLOW
#include <ultra:scene.glsl>
layout(location=17) flat out vec4 uDay0;layout(location=18) flat out vec4 uDay1;layout(location=19) flat out vec4 uDay2;layout(location=20) flat out vec2 uDay3;layout(location=23) flat out vec3 uSky[4];
#ifdef BUSY
uniform sampler2D CaseSampler;
layout(location=21) flat out uint cases;layout(location=22) flat out vec4 brass;
vec3 brassAt(int k,int i){return texelFetch(CaseSampler,ivec2(k,i),0).rgb;}
#endif
// The pass exists twice: with shots and blows (BUSY, see build.py) and without them. Only one of the two draws; the other one's triangle falls outside the picture.
void main(){
    scene();daylight();uDay0=vec4(SUN,DAY);uDay1=vec4(SUN_COL,DUSK);uDay2=vec4(SKYLIT,DISC.x);uDay3=DISC.yz;skies();uSky=SKY_;int kind=int(kinds.x+.5);bool busy=muzzle.w>-.5||foe.w>=0.&&foe.w<9.||blow.w>=0.&&blow.w<(kind==7?70.:kind==8?30.:kind==9?26.:14.);
#ifndef BUSY
    busy=!busy;
#endif
#ifdef BUSY
    cases=0u;brass=vec4(0.);vec3 lo=vec3(1e6),hi=-lo;
    if(busy)for(int i=0;i<32;i++)if(brassAt(6,i).r>0.){cases|=1u<<uint(i);vec3 p=vec3(real(brassAt(0,i)),real(brassAt(1,i)),real(brassAt(2,i)))-misc.xyz;lo=min(lo,p);hi=max(hi,p);}
    if(cases>0u)brass=vec4((lo+hi)*.5-vec3(0.,.6,0.),length(hi-lo)*.5+2.6);
#endif
    gl_Position=busy?vec4(vec2(at_())*2.-1.,0.,1.):vec4(2.,2.,0.,1.);
}
