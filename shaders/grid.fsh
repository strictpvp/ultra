#version 330
#extension GL_ARB_separate_shader_objects : require
#define GRIDPASS
#include <ultra:post.glsl>
#include <ultra:city.glsl>
// Which loose things can shade a spot: a small map of the ground, looked at along the sun.
uniform sampler2D InSampler;
layout(location=0) out vec4 fragColor;
ivec2 org;
#include <ultra:props.glsl>
void main(){
    org=ivec2(mapRect(ScreenSize).xy);
    daylight();
    vec3 mid=gridMid(vec3(real(texelFetch(InSampler,org+cellAt(40),0).rgb),real(texelFetch(InSampler,org+cellAt(41),0).rgb),real(texelFetch(InSampler,org+cellAt(42),0).rgb)));vec2 w=mid.xz+(floor(gl_FragCoord.xy)+.5-float(GN)*.5)*GRID;
    vec4 best=vec4(9.),id=vec4(0.);
    for(int i=0;i<PROPN;i++){
        vec3 o=propPoint(i,0);vec2 e=o.xz-SUN.xz/SUN.y*(o.y-mid.y)-w;int kd=propKind(i);if(kd<0)continue;float r=RAD[kd]+.30;if(dot(e,e)*SUN.y*SUN.y>r*r)continue;
        float a=dot(e,SUN.xz),q=(dot(e,e)-a*a)/(r*r);if(q>=1.)continue;
        float v=float(i+1)/255.;
        if(q<best.x){best=vec4(q,best.xyz);id=vec4(v,id.xyz);}else if(q<best.y){best=vec4(best.x,q,best.yz);id=vec4(id.x,v,id.yz);}else if(q<best.z){best=vec4(best.xy,q,best.z);id=vec4(id.xy,v,id.z);}else if(q<best.w){best.w=q;id.w=v;}
    }
    fragColor=id;
}
