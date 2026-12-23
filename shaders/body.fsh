#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#include <ultra:city.glsl>
// The player's body and what it holds (alpha 1), elsewhere its shadow and contact shade (red, green).
uniform sampler2D InSampler;
uniform sampler2D DepthSampler;
uniform sampler2D GridSampler;
uniform sampler2D VolSampler;
uniform sampler2D ProbeSampler;
uniform sampler2D ConeSampler;
layout(location=1) flat in mat4 inv;
layout(location=5) flat in vec4 feet;
layout(location=6) flat in vec4 eye;
layout(location=7) flat in vec4 misc;       // the eye in the town, thin arms + 2 x mode
layout(location=8) flat in vec4 blow;       // place of the last blow from the pivot, age in ticks
layout(location=0) out vec4 fragColor;
bool slim;
#include <ultra:body.glsl>
ivec2 org;vec3 mid;
#include <ultra:props.glsl>
#include <ultra:sun.glsl>
vec4 skin(vec2 uv){vec3 c=texelFetch(InSampler,org+skinAt(ivec2(clamp(uv,0.,63.99))),0).rgb;return vec4(c,distance(c,vec3(1.,0.,1.))<.02?0.:1.);}
vec3 toBody(vec3 v){float c=cos(feet.w),s=sin(feet.w);return vec3(v.x*c+v.z*s,v.y,-v.x*s+v.z*c);}
vec3 toWorld(vec3 v){float c=cos(feet.w),s=sin(feet.w);return vec3(v.x*c-v.z*s,v.y,v.x*s+v.z*c);}
bool hit;vec3 hp,hn;vec2 huv;               // body hit in pixels, body space
float trace(vec3 o,vec3 d,float far){
    hit=false;if(far<=0.)return -1.;          // let through, also with the eye inside the body
    // bounding ball around the hips
    vec3 c=o-vec3(0.,17.,0.);float b=dot(c,d),q=b*b-dot(c,c)+27.*27.;if(q<0.)return -1.;
    vec4 k=texelFetch(ConeSampler,ivec2(gl_FragCoord.xy/ScreenSize*vec2(240.,135.)),0);if(k.a>.5)return -1.;
    k=round(k*255.);int bits=int(k.b);for(int i=0;i<8;i++)near_[i]=(bits>>i&1)>0;
    float t=k.r+k.g/256.,end=min(t+70.,far);
    float r=9.;aim(o,d);
    for(int i=0;i<72;i++){
        if(t>end)return -1.;
        vec3 p=o+d*t;r=along(t,30.);if(who<0){t+=20.;continue;}
        float g=who==1?.5:.28;
        if(r<.02){hp=p;huv=skinUv(who,where_,false,0.);if(who<4||who>5||true)hit=true;return t;}
        if(r-g<.02){vec2 uv=skinUv(who,where_,true,g);if(skin(uv).a>.5){hp=p;huv=uv;hit=true;return t;}t+=max(.10,min(r,.16));}
        else t+=(r-g)*.94+.008;
    }
    if(who>=0&&r<.5&&t<end){hp=o+d*t;huv=skinUv(who,where_,false,0.);hit=true;return t;}   // along a side: out of steps, but on the body
    return -1.;
}
vec3 shadeBody(vec3 rel,vec3 d){
    int w=who;vec2 e=vec2(.06,-.06);
    vec3 n=normalize(e.xyy*piece(w,hp+e.xyy)+e.yyx*piece(w,hp+e.yyx)+e.yxy*piece(w,hp+e.yxy)+e.xxx*piece(w,hp+e.xxx));
    vec3 a=lin(skin(huv).rgb);
    vec3 N=toWorld(n),v=-d;float ao=1.;
    for(int i=1;i<3;i++){float h=float(i)*2.;ao-=max(0.,h-body(hp+n*h,9.))*.17/float(i);}
    ao=clamp(ao,.28,1.);
    vec3 world=misc.xyz+rel;
    vec3 L=indoor(probe(world+N*.18));float nl=max(dot(N,SUN),0.),s=0.;vec2 pr=propShade(world+N*.04,mid,nl>0.);
    if(nl>0.&&lum(SUN_COL)>.002){s=pr.x;if(s>.01)s*=bodySoft(hp+n*1.1,toBody(SUN),9.);if(s>.01)s*=sunRay(world+N*.1,SUN,170.,0);}
    float low=smoothstep(0.,14.,hp.y),fr=p5(1.-max(dot(N,v),0.));
    vec3 c=a*L*mix(N.y>0.?1.08:.5,.86,1.-abs(N.y))*ao*mix(.72,1.,low)*1.08+skyBase(reflect(d,N))*(.018+.16*fr)*ao*clamp(lum(L)*2.2,0.,1.);
    return c+(a*nl+ggx(N,v,SUN,.62)*.55)*SUN_COL*s;
}
vec3 at(vec2 uv,float d){vec4 p=inv*vec4(uv*2.-1.,d,1.);return p.xyz/p.w;}
// The glass in the sight: how much of it lies over what is seen through the tube (0 none), and the dot, which always stands where the barrel points.
vec2 lens(vec3 o,vec3 d){
    if(gO.w>.5)return vec2(0.);vec4 k=vec4(-gQ.xyz,gQ.w);vec3 q=qrot(k,o-gO.xyz)-GA[12],e=qrot(k,d);if(abs(e.z)<.2)return vec2(0.);
    float a=(-GH[12].z-q.z)/e.z,b=(GH[12].z-q.z)/e.z;if(max(a,b)<0.)return vec2(0.);vec2 u=q.xy+e.xy*a,v=q.xy+e.xy*b;float r=max(length(u),length(v));if(r>LENS)return vec2(0.);
    float w=length(e.xy)/abs(e.z);return vec2(.35+.65*smoothstep(LENS*.72,LENS,r),e.z>0.?1.-smoothstep(.0028,.0052,w):0.);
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
    float nl=max(dot(N,SUN),0.),s=0.;if(nl>0.&&lum(SUN_COL)>.002){s=bodySoft(q+n*.8,toBody(SUN),9.);if(s>.01)s*=sunRay(w+N*.1,SUN,170.,0);}
    float fr=p5(1.-max(dot(N,v),0.));return a*L+skyBase(reflect(d,N))*(shine+.25*fr)*clamp(lum(L)*2.2,0.,1.)+(a*nl+ggx(N,v,SUN,r)*(m==0?1.1:.6))*SUN_COL*s;
}
void main(){
    int kindOf=int(misc.w+.5);slim=(kindOf&1)>0;bool eyes=kindOf/2==2;fragColor=vec4(1.,1.,1.,0.);if(eye.w<.5)return;daylight();
    vec2 texCoord=gl_FragCoord.xy/ScreenSize;org=ivec2(0);ivec2 px=ivec2(gl_FragCoord.xy);
    float depth=texelFetch(DepthSampler,px,0).r;vec3 d=normalize(at(texCoord,.5)-eye.xyz),p=at(texCoord,depth);bool far=depth<=1e-7;float dist=far?1e4:length(p-eye.xyz);
    mid=gridMid(feet.xyz+misc.xyz);noHead=eyes;vec3 bo=toBody(eye.xyz-feet.xyz)/PX,bd=toBody(d),q0=eye.xyz-feet.xyz-vec3(0.,.9,0.);float lim=far?1e5:dist/PX;
    // a wall behind the player pushes the camera against the back: then the body is let through, dot by dot
    if(!eyes&&dot(q0,q0)<4.){float nb=body(bo,14.);if(nb<9.&&fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))))>(nb-3.)/6.)lim=0.;}
    float t=trace(bo,bd,lim);whole();noHead=false;
    float tg=gO.w<1.5&&lim>0.?gunRay(bo,bd,hit?t:lim):-1.;
    if(tg>=0.){fragColor=vec4(enc(shadeGun(bo+bd*tg,eye.xyz+d*tg*PX,d)),1.);return;}
    if(hit){fragColor=vec4(enc(shadeBody(eye.xyz+d*t*PX,d)),1.);return;}
    if(gO.w<.5){vec2 g=lens(bo,bd);if(g.x>0.)fragColor.b=g.y>.1?.25-.25*g.y:1.-.6*g.x;}
    if(far)return;
    vec3 rel=p-feet.xyz,m=rel-vec3(0.,.9,0.);float k=dot(m,-SUN);vec3 q=m+SUN*k;               // distance from the shadow axis
    if(k>-1.3&&dot(q,q)<2.4&&k<5.&&texelFetch(InSampler,px,0).a<.995)fragColor.r=bodySoft(toBody(rel)/PX,toBody(SUN),7.);
    if(dot(rel,rel)<1.)fragColor.g=sqrt(clamp(body(toBody(rel)/PX,14.)/11.,0.,1.));
}
