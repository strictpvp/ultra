#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#include <ultra:city.glsl>
// Shadow (red) and contact shade (green) of the body on what is round it.
uniform sampler2D InSampler;
uniform sampler2D DepthSampler;
uniform sampler2D HitSampler;
layout(location=1) flat in mat4 inv;
layout(location=5) flat in vec4 feet;
layout(location=6) flat in vec4 eye;
layout(location=7) flat in vec4 misc;       // the eye in the town, thin arms + 2 x mode
layout(location=0) out vec4 fragColor;
bool slim;
#include <ultra:body.glsl>
vec3 toBody(vec3 v){float c=cos(feet.w),s=sin(feet.w);return vec3(v.x*c+v.z*s,v.y,-v.x*s+v.z*c);}
vec3 toWorld(vec3 v){float c=cos(feet.w),s=sin(feet.w);return vec3(v.x*c-v.z*s,v.y,v.x*s+v.z*c);}
vec3 at(vec2 uv,float d){vec4 p=inv*vec4(uv*2.-1.,CLIP_Z(DepthSampler,d),1.);return p.xyz/p.w;}
void main(){
    slim=(int(misc.w+.5)&1)>0;bool noSun=misc.w>63.;ivec2 px=ivec2(gl_FragCoord.xy);float depth=texelFetch(DepthSampler,px,0).r;if(depth<=1e-7||texelFetch(HitSampler,px,0).a>=.5)discard;daylight();      // nothing behind the body itself
    vec3 rel=at(gl_FragCoord.xy/ScreenSize,depth)-feet.xyz,m=rel-vec3(0.,.9,0.);float k=dot(m,-SUN);vec3 q=m+SUN*k;               // distance from the shadow axis
    bool shade=k>-1.3&&dot(q,q)<1.7&&k<5.&&!noSun,touch=dot(rel,rel)<1.;if(!shade&&!touch)discard;fragColor=vec4(1.,1.,1.,0.);
#ifdef LITE                                    // a pill instead of the limbs: how close the way to the sun comes to a line from the ankles to the head
    if(shade&&texelFetch(InSampler,px,0).a<.995){float y=clamp((q.y)/max(1.-SUN.y*SUN.y,.05),-.72,.66);vec3 e=q-(vec3(0.,y,0.)-SUN*(y*SUN.y));fragColor.r=smoothstep(.16,.34,length(e));}
#else
    if(shade&&texelFetch(InSampler,px,0).a<.995)fragColor.r=bodySoft(toBody(rel)/PX,toBody(SUN),7.);
#endif
#ifndef LITE
    if(touch)fragColor.g=sqrt(clamp(body(toBody(rel)/PX,14.)/11.,0.,1.));
#endif
}
