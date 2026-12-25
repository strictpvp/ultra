#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:hit.glsl>
// Where the body is hit: the way there, the piece and the place on the skin. Three short passes (trace, form, body) instead of one: a big one runs out of registers.
uniform sampler2D InSampler;
uniform sampler2D DepthSampler;
#ifdef OTHER
uniform sampler2D BodySampler;
#else
uniform sampler2D ConeSampler;
#endif
layout(location=1) flat in mat4 inv;
layout(location=5) flat in vec4 feet;
layout(location=6) flat in vec4 eye;
layout(location=7) flat in vec4 misc;       // the eye in the town, thin arms + 2 x mode
layout(location=0) out vec4 fragColor;
#ifdef LITE
const int STEPS=30;const float NEAR_=.05;
#else
const int STEPS=72;const float NEAR_=.02;
#endif
bool slim;
#include <ultra:body.glsl>
ivec2 org;
#ifdef OTHER
#define skinAt skinOther
#endif
vec4 skin(vec2 uv){vec3 c=texelFetch(InSampler,org+skinAt(ivec2(clamp(uv,0.,63.99))),0).rgb;return vec4(c,distance(c,vec3(1.,0.,1.))<.02?0.:1.);}
vec3 toBody(vec3 v){float c=cos(feet.w),s=sin(feet.w);return vec3(v.x*c+v.z*s,v.y,-v.x*s+v.z*c);}
vec3 toWorld(vec3 v){float c=cos(feet.w),s=sin(feet.w);return vec3(v.x*c-v.z*s,v.y,v.x*s+v.z*c);}
vec3 at(vec2 uv,float d){vec4 p=inv*vec4(uv*2.-1.,CLIP_Z(DepthSampler,d),1.);return p.xyz/p.w;}
bool hit;vec2 huv;vec4 k;
float trace(vec3 o,vec3 d,float far){
    hit=false;
#ifdef OTHER
    int bits=255;float from=0.,end=far;
#else
    if(k.a>.002&&fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))))>(k.a*28.-3.)/6.)return -1.;      // a wall behind the player pushes the camera against the back: then the body is let through, dot by dot
    k=round(k*255.);int bits=int(k.b);float from=k.r+k.g/256.,end=far;
#endif
    for(int i=0;i<8;i++){
        if((bits>>i&1)==0)continue;vec2 e=ballAt(i,o,d,0.,0.);float t=max(e.x,from),z=min(e.y,end);if(t>=z)continue;
        load(i);vec4 Q=back(i);vec3 a=qrot(Q,o-bA[i].xyz),b=qrot(Q,d);float g=i==1?.5:.28,r=9.;bool got=false;vec2 uv;
        for(int j=0;j<STEPS;j++){
            r=near(a+b*t);
            if(r<NEAR_){uv=skinUv(i,bm,false,0.);got=true;break;}
            if(r-g<NEAR_){uv=skinUv(i,bm,true,g);if(skin(uv).a>.5){got=true;break;}t+=max(.10,min(r,.16));}
            else t+=(r-g)*.94+.008;
            if(t>z)break;
        }
        if(!got&&r<.06+NEAR_*2.-.04&&t<z){uv=skinUv(i,bm,false,0.);got=true;}      // along a side: out of steps, but on the body
        if(got){end=t;who=i;huv=uv;hit=true;}
    }
    return hit?end:-1.;
}
void main(){
#ifndef OTHER
    k=texelFetch(ConeSampler,ivec2(gl_FragCoord.xy/ScreenSize*vec2(240.,135.)),0);if(k.a>.5){fragColor=vec4(0.);return;}      // nothing of the body near here
#endif
    int kindOf=int(misc.w+.5);slim=(kindOf&1)>0;org=ivec2(0);
#ifdef OTHER
    org=blockAt(OTHER,ScreenSize);
#endif
    ivec2 px=ivec2(gl_FragCoord.xy);fragColor=vec4(0.);
    float depth=texelFetch(DepthSampler,px,0).r;vec2 uv=gl_FragCoord.xy/ScreenSize;vec3 d=normalize(at(uv,.5)-eye.xyz);float dist=depth<=1e-7?1e4:length(at(uv,depth)-eye.xyz);
#ifdef OTHER
    float back=farOf(texelFetch(BodySampler,px,0).a);dist=min(dist,back);if(back<1e3){int a=int(clamp(back/PX,1.,511.9)*128.);fragColor.rg=vec2(a&255,a>>8)/255.;}      // behind the back of somebody else, also the gun
#endif
    noHead=kindOf/2==2||kindOf/2==5;float t=trace(toBody(eye.xyz-feet.xyz)/PX,toBody(d),dist/PX);if(hit)fragColor=hitPack(t,who,ivec2(clamp(huv,0.,63.99)));
}
