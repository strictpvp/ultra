#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#include <ultra:city.glsl>
#include <ultra:hit.glsl>
// The colour of the player's body, only where it is (alpha 1).
uniform sampler2D InSampler;
uniform sampler2D GridSampler;
uniform sampler2D VolSampler;
uniform sampler2D ProbeSampler;
uniform sampler2D HitSampler;
#ifndef LITE
uniform sampler2D FormSampler;
#endif
layout(location=1) flat in mat4 inv;
layout(location=5) flat in vec4 feet;
layout(location=6) flat in vec4 heart;      // the middle of the body from the feet, see body.vsh
vec4 eye;
layout(location=7) flat in vec4 misc;       // the eye in the town, thin arms + 2 x mode
layout(location=8) flat in uvec4 sunA;      // which parts of the body the town leaves in the sun: 4 x 8 places, see body.vsh
layout(location=0) flat in uvec4 sunB;
layout(location=0) out vec4 fragColor;
ivec2 org=ivec2(0);
#ifdef OTHER
ivec2 skinHere(ivec2 t){return blockAt(OTHER,ScreenSize)+skinOther(t);}
#else
ivec2 skinHere(ivec2 t){return skinAt(t);}
#endif
#include <ultra:props.glsl>
#ifdef LITE                                    // the light picture has no pass for the shape (form.fsh): only the way the surface faces is needed
bool slim;
#include <ultra:body.glsl>
vec3 toBody(vec3 v){float c=cos(feet.w),s=sin(feet.w);return vec3(v.x*c+v.z*s,v.y,-v.x*s+v.z*c);}
vec3 facing(int i,vec3 hp){                    // hp: the place from the feet in the frame of the body, skin pixels
    slim=(int(misc.w+.5)&1)>0;vec3 n=vec3(0.);load(i);vec4 Q=back(i);vec3 q=qrot(Q,hp-bA[i].xyz);for(int k=min(int(eye.w),0);k<4;k++){vec3 e=.06*(vec3((k+3>>1)&1,k>>1&1,k&1)*2.-1.);n+=e*near(q+e);}
    n=qrot(vec4(-Q.xyz,Q.w),normalize(n));float c=cos(feet.w),s=sin(feet.w);return vec3(n.x*c-n.z*s,n.y,n.x*s+n.z*c);
}
#endif
float sunHere(vec3 p){                      // p from the feet, metres
    vec3 X=normalize(vec3(SUN.z,0.,-SUN.x)),Y=cross(X,SUN);p-=heart.xyz;vec2 g=clamp(vec2(dot(p,X),dot(p,Y))/.3+vec2(1.5,3.5),vec2(0.),vec2(2.999,6.999)),f=fract(g);ivec2 i=ivec2(g);f=smoothstep(0.,1.,f);
    vec2 r;for(int k=0;k<2;k++){int y=i.y+k;uint u=y<4?sunA[y]:sunB[y-4];vec4 v=vec4(u&255u,u>>8&255u,u>>16&255u,u>>24)/255.;r[k]=mix(v[i.x],v[i.x+1],f.x);}return mix(r.x,r.y,f.y);
}
vec3 at(vec2 uv,float d){vec4 p=inv*vec4(uv*2.-1.,d,1.);return p.xyz/p.w;}
void main(){
    eye=vec4(inv[2].xyz/inv[2].w,heart.w);
    ivec2 px=ivec2(gl_FragCoord.xy),uv;float t;int i;if(!hitOpen(texelFetch(HitSampler,px,0),t,i,uv))discard;
    daylight();vec3 d=normalize(at(gl_FragCoord.xy/ScreenSize,.5)-eye.xyz),rel=eye.xyz+d*t*PX,world=misc.xyz+rel,v=-d;
#ifdef LITE
    vec3 N=facing(i,toBody(rel-feet.xyz)/PX);vec4 f=vec4(1.);float ao=1.;
#else
    vec4 f=texelFetch(FormSampler,px,0);vec3 N=unoct(f.xy);float ao=f.z;
#endif
    vec3 a=lin(texelFetch(InSampler,skinHere(uv),0).rgb),L=indoor(probe(world+N*.18));float nl=max(dot(N,SUN),0.),s=0.;vec2 pr=vec2(1.);
#if !defined(OTHER) && !defined(LITE)
    pr=propShade(world+N*.04,gridMid(feet.xyz+misc.xyz),nl>0.);
#endif

    if(nl>0.&&lum(SUN_COL)>.002)s=pr.x*f.w*sunHere(rel-feet.xyz);
    float low=smoothstep(0.,14.,(rel.y-feet.y)/PX),fr=p5(1.-max(dot(N,v),0.));
    vec3 c=a*L*mix(N.y>0.?1.08:.5,.86,1.-abs(N.y))*ao*mix(.72,1.,low)*1.08+skyBase(reflect(d,N))*(.018+.16*fr)*ao*clamp(lum(L)*2.2,0.,1.);
    c+=(a*nl+ggx(N,v,SUN,.62)*.55)*SUN_COL*s;
#ifdef OTHER
    ivec2 god_=blockAt(OTHER,ScreenSize);
#else
    ivec2 god_=ivec2(0);
#endif
    if((int(texelFetch(InSampler,god_+cellAt(63),0).g*255.+.5)&2)>0){float e=1.-max(dot(N,v),0.),k=.85+.15*sin(GameTime*24000.*.16);c=mix(c*vec3(1.35,1.05,.45),vec3(1.,.66,.16)*(.12+lum(c)*1.1),.38)+vec3(1.,.60,.10)*(.07+2.4*e*e*e)*k;}      // nobody can hurt this one (/trigger god): a golden shine, on oneself as well
    fragColor=vec4(enc(c),bodyFar(t*PX));
}
