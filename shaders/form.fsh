#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:hit.glsl>
// The shape of the body where it is hit: normal (red, green), contact shade (blue), its own shadow (alpha).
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
vec3 at(vec2 uv,float d){vec4 p=inv*vec4(uv*2.-1.,d,1.);return p.xyz/p.w;}
void main(){
    float t;int i;ivec2 uv;if(!hitOpen(texelFetch(HitSampler,ivec2(gl_FragCoord.xy),0),t,i,uv))discard;
    slim=(int(misc.w+.5)&1)>0;daylight();vec3 hp=toBody(eye.xyz-feet.xyz)/PX+toBody(normalize(at(gl_FragCoord.xy/ScreenSize,.5)-eye.xyz))*t,n=vec3(0.);
    load(i);vec4 Q=back(i);vec3 q=qrot(Q,hp-bA[i].xyz);
    for(int k=min(int(eye.w),0);k<4;k++){vec3 e=.06*(vec3((k+3>>1)&1,k>>1&1,k&1)*2.-1.);n+=e*near(q+e);}n=qrot(vec4(-Q.xyz,Q.w),normalize(n));
    vec3 l=toBody(SUN);
#ifdef LITE
    fragColor=vec4(oct(toWorld(n)),1.,dot(n,l)>0.?1.:0.);return;
#endif
    float ao=1.-max(0.,3.2-body(hp+n*3.2,3.2))*.17;
    fragColor=vec4(oct(toWorld(n)),clamp(ao,.28,1.),dot(n,l)>0.&&lum(SUN_COL)>.002?bodySoft(hp+n*1.1,l,9.):0.);
}
