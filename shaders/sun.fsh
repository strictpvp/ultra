#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#include <ultra:sun.glsl>
#ifdef LITE
#include <ultra:city.glsl>
#endif
// One ray to the sun for every second pixel both ways, each a little different within a square of 4 x 4; soft.fsh brings the squares together.
// Red: free or not. Green, blue: how far away the surface is. Alpha: whether the sun can matter here at all.
#ifdef LITE
const vec2 RAYS=vec2(480.,270.);      // rays to the sun
#else
const vec2 RAYS=vec2(960.,540.);
#endif
uniform sampler2D InSampler;
uniform sampler2D DepthSampler;
layout(location=1) flat in mat4 inv;
layout(location=5) flat in vec4 feet;
layout(location=6) flat in vec4 eye;
layout(location=7) flat in vec4 misc;
layout(location=0) out vec4 fragColor;
#ifdef LITE
uniform sampler2D GridSampler;
uniform sampler2D VolSampler;
uniform sampler2D ProbeSampler;
ivec2 org=ivec2(0);
#include <ultra:props.glsl>
#endif
vec3 at(ivec2 p){vec4 v=inv*vec4((vec2(p)+.5)/ScreenSize*2.-1.,CLIP_Z(DepthSampler,texelFetch(DepthSampler,p,0).r),1.);return v.xyz/v.w;}
void main(){
    fragColor=vec4(1.,0.,0.,0.);if(eye.w<.5)return;daylight();if(lum(SUN_COL)<.002)return;
    ivec2 g=ivec2(gl_FragCoord.xy),px=ivec2(gl_FragCoord.xy/RAYS*ScreenSize);px.x+=(px.x+px.y+g.x+g.y)&1;      // both halves of the pixels of a pane
    px=clamp(px,ivec2(2),ivec2(ScreenSize)-3);float depth=texelFetch(DepthSampler,px,0).r;if(depth<=1e-7||texelFetch(InSampler,px,0).a>.995)return;
    vec3 p=at(px),a=at(px+ivec2(2,0))-p,b=p-at(px-ivec2(2,0)),c=at(px+ivec2(0,2))-p,e=p-at(px-ivec2(0,2));if(dot(b,b)<dot(a,a))a=b;if(dot(e,e)<dot(c,c))c=e;
    vec3 v=p-eye.xyz,n=cross(a,c);float dist=length(v),l=length(n);n=l>1e-12?n/l:vec3(0.,1.,0.);if(dot(n,v)>0.)n=-n;
    int i=(g.x&3)+(g.y&3)*4;const int BAYER[16]=int[16](0,8,2,10,12,4,14,6,3,11,1,9,15,7,13,5);float r=(float(BAYER[i])+.5)/16.,h=6.2831853*fract(r*7.+.37*float(i&3)),w=sqrt(r);
    vec3 X=normalize(vec3(SUN.z,0.,-SUN.x)),Y=cross(X,SUN);vec2 j=vec2(cos(h),sin(h))*w;
    vec3 o=p+misc.xyz+n*(.17+dist*.0012),d=normalize(SUN+(X*j.x+Y*j.y)*.011);o+=(X*j.x+Y*j.y)*.075;
    float s=sunRay(o,d,170.,dist>70.?1:0);if(s>0.)s*=hills(o,d,r);
#ifdef LITE
    if(s>0.)s*=propShade(p+misc.xyz,gridMid(feet.xyz+misc.xyz),true).x;
#endif
    float z=clamp(log2(dist+1.)/12.,0.,1.)*65535.;fragColor=vec4(s,floor(z/256.)/255.,mod(z,256.)/255.,1.);
}
