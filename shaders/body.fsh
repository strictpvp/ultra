#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#include <ultra:city.glsl>
// The player's body, only where it is (alpha 1).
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
layout(location=8) flat in uvec4 sunA;      // which parts of the body the town leaves in the sun: 4 x 8 places, see body.vsh
layout(location=0) flat in uvec4 sunB;
layout(location=31) flat in vec4 heart;
layout(location=0) out vec4 fragColor;
bool slim;
#include <ultra:body.glsl>
ivec2 org;vec3 mid;
#include <ultra:props.glsl>
vec4 skin(vec2 uv){vec3 c=texelFetch(InSampler,org+skinAt(ivec2(clamp(uv,0.,63.99))),0).rgb;return vec4(c,distance(c,vec3(1.,0.,1.))<.02?0.:1.);}
vec3 toBody(vec3 v){float c=cos(feet.w),s=sin(feet.w);return vec3(v.x*c+v.z*s,v.y,-v.x*s+v.z*c);}
vec3 toWorld(vec3 v){float c=cos(feet.w),s=sin(feet.w);return vec3(v.x*c-v.z*s,v.y,v.x*s+v.z*c);}
bool hit;vec3 hp;vec2 huv;                  // where the body is hit, in pixels, body space
float trace(vec3 o,vec3 d,float far){
    hit=false;vec4 k=texelFetch(ConeSampler,ivec2(gl_FragCoord.xy/ScreenSize*vec2(240.,135.)),0);if(k.a>.5)return -1.;
    if(k.a>.002&&fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))))>(k.a*28.-3.)/6.)return -1.;      // a wall behind the player pushes the camera against the back: then the body is let through, dot by dot
    k=round(k*255.);int bits=int(k.b);float from=k.r+k.g/256.,end=far;
    for(int i=0;i<8;i++){
        if((bits>>i&1)==0)continue;vec2 e=ballAt(i,o,d,0.,0.);float t=max(e.x,from),z=min(e.y,end);if(t>=z)continue;
        load(i);vec4 Q=back(i);vec3 a=qrot(Q,o-bA[i].xyz),b=qrot(Q,d);float g=i==1?.5:.28,r=9.;bool got=false;vec2 uv;
        for(int j=0;j<72;j++){
            r=near(a+b*t);
            if(r<.02){uv=skinUv(i,bm,false,0.);got=true;break;}
            if(r-g<.02){uv=skinUv(i,bm,true,g);if(skin(uv).a>.5){got=true;break;}t+=max(.10,min(r,.16));}
            else t+=(r-g)*.94+.008;
            if(t>z)break;
        }
        if(!got&&r<.06&&t<z){uv=skinUv(i,bm,false,0.);got=true;}      // along a side: out of steps, but on the body
        if(got){end=t;who=i;huv=uv;hit=true;}
    }
    if(hit)hp=o+d*end;return hit?end:-1.;
}
float sunHere(vec3 p){                      // p from the feet, metres
    vec3 X=normalize(vec3(SUN.z,0.,-SUN.x)),Y=cross(X,SUN);p-=heart.xyz;vec2 g=clamp(vec2(dot(p,X),dot(p,Y))/.3+vec2(1.5,3.5),vec2(0.),vec2(2.999,6.999)),f=fract(g);ivec2 i=ivec2(g);f=smoothstep(0.,1.,f);
    vec2 r;for(int k=0;k<2;k++){int y=i.y+k;uint u=y<4?sunA[y]:sunB[y-4];vec4 v=vec4(u&255u,u>>8&255u,u>>16&255u,u>>24)/255.;r[k]=mix(v[i.x],v[i.x+1],f.x);}return mix(r.x,r.y,f.y);
}
vec3 shadeBody(vec3 rel,vec3 d){
    load(who);vec4 Q=back(who);vec3 q=qrot(Q,hp-bA[who].xyz),n=vec3(0.);
    for(int i=min(int(eye.w),0);i<4;i++){vec3 e=.06*(vec3((i+3>>1)&1,i>>1&1,i&1)*2.-1.);n+=e*near(q+e);}n=qrot(vec4(-Q.xyz,Q.w),normalize(n));
    vec3 a=lin(skin(huv).rgb);
    vec3 N=toWorld(n),v=-d;float ao=1.;
    for(int i=1+min(int(eye.w),0);i<3;i++){float h=float(i)*2.;ao-=max(0.,h-body(hp+n*h,9.))*.17/float(i);}
    ao=clamp(ao,.28,1.);
    vec3 world=misc.xyz+rel;
    vec3 L=indoor(probe(world+N*.18));float nl=max(dot(N,SUN),0.),s=0.;vec2 pr=propShade(world+N*.04,mid,nl>0.);
    if(nl>0.&&lum(SUN_COL)>.002){s=pr.x;if(s>.01)s*=bodySoft(hp+n*1.1,toBody(SUN),9.);if(s>.01)s*=sunHere(rel-feet.xyz);}
    float low=smoothstep(0.,14.,hp.y),fr=p5(1.-max(dot(N,v),0.));
    vec3 c=a*L*mix(N.y>0.?1.08:.5,.86,1.-abs(N.y))*ao*mix(.72,1.,low)*1.08+skyBase(reflect(d,N))*(.018+.16*fr)*ao*clamp(lum(L)*2.2,0.,1.);
    return c+(a*nl+ggx(N,v,SUN,.62)*.55)*SUN_COL*s;
}
vec3 at(vec2 uv,float d){vec4 p=inv*vec4(uv*2.-1.,d,1.);return p.xyz/p.w;}
void main(){
    int kindOf=int(misc.w+.5);slim=(kindOf&1)>0;daylight();org=ivec2(0);ivec2 px=ivec2(gl_FragCoord.xy);
    float depth=texelFetch(DepthSampler,px,0).r;vec2 uv=gl_FragCoord.xy/ScreenSize;vec3 d=normalize(at(uv,.5)-eye.xyz);float dist=depth<=1e-7?1e4:length(at(uv,depth)-eye.xyz);
    noHead=kindOf/2==2||kindOf/2==5;vec3 bo=toBody(eye.xyz-feet.xyz)/PX,bd=toBody(d);float t=trace(bo,bd,dist/PX);if(!hit)discard;
    if(gO.w<1.5&&gunRay(bo,bd,t)>=0.)discard;           // the weapon in front of it is there already
    noHead=false;mid=gridMid(feet.xyz+misc.xyz);fragColor=vec4(enc(shadeBody(eye.xyz+d*t*PX,d)),1.);
}
