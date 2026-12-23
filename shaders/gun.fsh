#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#include <ultra:city.glsl>
#include <ultra:hit.glsl>
// The weapon in the hand (alpha 1) and the glass of its sight (blue), only where they are.
uniform sampler2D InSampler;
uniform sampler2D DepthSampler;
uniform sampler2D GridSampler;
uniform sampler2D VolSampler;
uniform sampler2D ProbeSampler;
uniform sampler2D HitSampler;
layout(location=1) flat in mat4 inv;
layout(location=5) flat in vec4 feet;
layout(location=6) flat in vec4 eye;
layout(location=7) flat in vec4 misc;       // the eye in the town, thin arms + 2 x mode
layout(location=8) flat in float sunG;      // whether the town leaves it in the sun
layout(location=0) out vec4 fragColor;
bool slim;
#include <ultra:body.glsl>
ivec2 org;vec3 mid;
#include <ultra:props.glsl>
vec3 toBody(vec3 v){float c=cos(feet.w),s=sin(feet.w);return vec3(v.x*c+v.z*s,v.y,-v.x*s+v.z*c);}
vec3 toWorld(vec3 v){float c=cos(feet.w),s=sin(feet.w);return vec3(v.x*c-v.z*s,v.y,v.x*s+v.z*c);}
vec3 at(vec2 uv,float d){vec4 p=inv*vec4(uv*2.-1.,d,1.);return p.xyz/p.w;}
// The glass in the sight: how much of it lies over what is seen through the tube (0 none), and the dot, which always stands where the barrel points.
vec2 lens(vec3 o,vec3 d){
    if(gO.w>.5)return vec2(0.);vec4 k=vec4(-gQ.xyz,gQ.w);vec3 q=qrot(k,o-gO.xyz)-GA[12],e=qrot(k,d);if(abs(e.z)<.2)return vec2(0.);
    float a=(-GH[12].z-q.z)/e.z,b=(GH[12].z-q.z)/e.z;if(max(a,b)<0.)return vec2(0.);vec2 u=q.xy+e.xy*a,v=q.xy+e.xy*b;float r=max(length(u),length(v));if(r>LENS)return vec2(0.);
    float w=length(e.xy)/abs(e.z);return vec2(.35+.65*smoothstep(LENS*.72,LENS,r),e.z>0.?1.-smoothstep(.0040,.0066,w):0.);
}
vec3 shadeGun(vec3 q,vec3 rel,vec3 d){
    vec2 e=vec2(.03,-.03);gunAt(q);int k=gPart;vec3 n=normalize(e.xyy*gunAt(q+e.xyy)+e.yyx*gunAt(q+e.yyx)+e.yxy*gunAt(q+e.yxy)+e.xxx*gunAt(q+e.xxx)),N=toWorld(n),v=-d,w=misc.xyz+rel;vec3 L=indoor(probe(w+N*.1));
    gunAt(q);vec3 l=gLoc,h=GH[k];int m=GK[k]>>1;bool side=abs(l.x)>h.x-.12;const vec3 COL[5]=vec3[5](vec3(.050,.053,.060),vec3(.022,.023,.026),vec3(.205,.155,.092),vec3(.016,.016,.018),vec3(.030,.032,.036));const float RO[5]=float[5](.30,.52,.55,.72,.36);
    vec3 a=COL[m];float r=RO[m],shine=m==0?.16:m==4?.12:.035;
    vec3 f=smoothstep(h-.20,h-.03,abs(l));float edge=(GK[k]&1)==1?smoothstep(h.z-.10,h.z,abs(l.z)):max(f.x*f.y,max(f.y*f.z,f.x*f.z));a=mix(a,a*2.1+.012,edge*(m==3?.25:.8));                            // worn edges
    if(k==2&&side){vec2 u=vec2(abs(fract(l.z*1.15)-.5)/1.15,l.y);float g=length(vec2(max(u.x-.20,0.),u.y))-.13;a*=mix(.10,1.,smoothstep(-.02,.03,g));}                                                    // openings of the hand guard
    if(k==8)a*=fract(l.z*1.75)<.45?.30:1.35;                                                                                                                                                              // rail
    if(k==0&&side){vec2 u=abs(vec2(l.z-.55,l.y+.02))-vec2(.72,.20);float g=max(u.x,u.y);if(g<0.){a=vec3(.17,.165,.16);r=.22;shine=.4;}else if(g<.05)a*=.25;if(abs(l.z+1.6)<.03||abs(l.y+.36)<.02)a*=.3;}         // the bolt behind its opening, seams
    if(k==1&&side){float g=min(length(vec2(l.z+.8,l.y-.1)),length(vec2(l.z-1.1,l.y-.15)));if(g<.10)a=vec3(.12);else if(g<.14)a*=.3;}
    if((k==6||k==7)&&side)a*=abs(fract(l.y*1.5)-.5)<.12?.45:1.;
    if(k==5||k==19){float g=fract(sin(dot(floor(l.yz*9.)+floor(l.x*9.),vec2(12.99,78.23)))*43758.5);a*=.7+.7*g;}
    if(k==4)a*=abs(fract(l.z*2.4)-.5)<.16&&abs(l.y)<.2?.12:1.;
    if(k==17&&side){if(l.z<-.95&&l.z>-1.75||l.z>1.25&&l.z<1.75)a*=fract((l.z+l.y*.18)*6.)<.45?.25:1.2;vec2 u=abs(vec2(l.z-.25,l.y-.10))-vec2(.42,.15);if(max(u.x,u.y)<0.){a=vec3(.20,.195,.19);r=.22;shine=.4;}}
    if(k==25)a=vec3(.75);
    float nl=max(dot(N,SUN),0.),s=0.;if(nl>0.&&lum(SUN_COL)>.002){s=bodySoft(q+n*.8,toBody(SUN),9.);s*=sunG;}
    float fr=p5(1.-max(dot(N,v),0.));return a*L+skyBase(reflect(d,N))*(shine+.25*fr)*clamp(lum(L)*2.2,0.,1.)+(a*nl+ggx(N,v,SUN,r)*(m==0?1.1:.6))*SUN_COL*s;
}
void main(){
    int kindOf=int(misc.w+.5);slim=(kindOf&1)>0;daylight();org=ivec2(0);ivec2 px=ivec2(gl_FragCoord.xy);
    float depth=texelFetch(DepthSampler,px,0).r;vec2 uv=gl_FragCoord.xy/ScreenSize;vec3 d=normalize(at(uv,.5)-eye.xyz),q0=eye.xyz-feet.xyz-vec3(0.,.9,0.);float lim=depth<=1e-7?1e5:length(at(uv,depth)-eye.xyz)/PX;
    float near_;int i_;ivec2 u_;bool behind=hitOpen(texelFetch(HitSampler,px,0),near_,i_,u_);if(behind)lim=min(lim,near_);      // the body is drawn already
#ifdef OTHER
    vec4 h_=texelFetch(HitSampler,px,0);if(!behind&&h_.r+h_.g>0.)lim=min(lim,near_);      // behind somebody else
#endif
    if(kindOf/2!=2&&kindOf/2!=5&&dot(q0,q0)<.4)discard;
    noHead=kindOf/2==2||kindOf/2==5;vec3 bo=toBody(eye.xyz-feet.xyz)/PX,bd=toBody(d);float t=gunRay(bo,bd,lim);
    if(t>=0.){fragColor=vec4(enc(shadeGun(bo+bd*t,eye.xyz+d*t*PX,d)),bodyFar(t*PX));return;}
    vec2 g=lens(bo,bd);if(g.x<=0.||behind)discard;fragColor=vec4(1.,1.,g.y>.1?.25-.25*g.y:1.-.6*g.x,0.);
}
