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
vec3 at(vec2 uv,float d){vec4 p=inv*vec4(uv*2.-1.,CLIP_Z(DepthSampler,d),1.);return p.xyz/p.w;}
//GUNSR
// A weapon is a relief: for every place of its side view how thick it is to the left and to the right, how wide the hollow in the middle is, and how far a ray may go without a look. A second relief holds the parts that slide.
uniform sampler2D ReliefSampler;
uniform sampler2D ColourSampler;
uniform sampler2D NormalSampler;
bool solidAt(vec2 u,ivec2 at_,float ax,bool right,out float wall){vec4 v=textureLod(ReliefSampler,(u+vec2(at_))/vec2(textureSize(ReliefSampler,0)),0.)*2.;wall=right?v.g:v.r;return ax<wall&&ax>=v.b;}
float march(int l,vec3 o,vec3 d,float far,float k,ivec2 at_){      // k: texels per pixel of the skin, in the large or the small copy
    vec2 n=vec2(WN[l])*k/RES,h=n/k;vec3 a=vec3(-2.,WO[l].y-h.y,WO[l].x),b=vec3(2.,WO[l].y,WO[l].x+h.x),i=1./d,p=(a-o)*i,q=(b-o)*i;vec3 lo=min(p,q),hi=max(p,q);float t=max(max(lo.x,max(lo.y,lo.z)),0.)+.001,end=min(min(hi.x,min(hi.y,hi.z)),far),was=t,side=1./max(length(d.yz),1e-4),up=1./abs(d.x),least=.9/k;
    for(int j=0;j<72;j++){
        if(t>=end)return -1.;
        vec3 e=o+d*t;vec2 u=clamp(vec2(e.z-WO[l].x,WO[l].y-e.y)*k,vec2(.5),n-.5);float ax=abs(e.x),wall,f=texelFetch(ReliefSampler,ivec2(u)+at_,0).a;
        if(solidAt(u,at_,ax,e.x<0.,wall)){
            float s=was,r=t;for(int c=0;c<5;c++){float m=(s+r)*.5;e=o+d*m;u=clamp(vec2(e.z-WO[l].x,WO[l].y-e.y)*k,vec2(.5),n-.5);if(solidAt(u,at_,abs(e.x),e.x<0.,wall))r=m;else s=m;}
            return r;
        }
        was=t;float m=(f-.5)*4.;t+=max(f<.5?(f*8.163-.02)*side:ax>m+.01?min(.38*side,(ax-m)*up):ax>wall?min((ax-wall)*.6,.12):least,least);
    }
    return -1.;
}
// The glass in the sight of the first one: how much of it lies over what is seen through the tube (0 none), and the dot, which always stands where the barrel points.
const vec3 TUBE=vec3(0.,3.22,1.10);const float LENS=.4845,LONG_=.98;
vec2 lens(vec3 o,vec3 d){
    if(gO.w>=1.)return vec2(0.);vec4 k=vec4(-gQ.xyz,gQ.w);vec3 q=qrot(k,o-gO.xyz)-TUBE,e=qrot(k,d);if(abs(e.z)<.2)return vec2(0.);
    float a=(-LONG_-q.z)/e.z,b=(LONG_-q.z)/e.z;if(max(a,b)<0.)return vec2(0.);vec2 u=q.xy+e.xy*a,v=q.xy+e.xy*b;float r=max(length(u),length(v));if(r>LENS)return vec2(0.);
    float w=length(e.xy)/abs(e.z);return vec2(.35+.65*smoothstep(LENS*.72,LENS,r),e.z>0.?1.-smoothstep(.0040,.0066,w):0.);
}
vec4 pic(sampler2D s,vec2 u,ivec2 n,ivec2 at_,int side){return textureLod(s,(clamp(u,vec2(.5),vec2(n)-.5)+vec2(at_)+vec2(side,0))/vec2(textureSize(s,0)),0.);}
// q: the place from the feet, h: in the frame of the weapon, e: the ray there, l: which relief, near_: its large copy
vec3 shadeGun(vec3 q,vec3 h,vec3 e,int l,bool near_,vec3 rel,vec3 d){
    bool right=h.x<0.;int s=right?SIDE:0;vec2 u=vec2(h.z-WO[l].x,WO[l].y-h.y)*RES;ivec2 n=WN[l],f=n/4;vec4 v=pic(ReliefSampler,near_?u:u*.25,near_?n:f,near_?WP[l]:WF[l],0)*2.;
    // in the middle, where one looks on the top, the pictures of both sides run into each other
    float half_=.5-.5*smoothstep(0.,.2,abs(h.x));vec2 y=near_?u:u*.25;ivec2 z=near_?n:f,w_=near_?WP[l]:WF[l];vec4 c=mix(pic(ColourSampler,y,z,w_,s),pic(ColourSampler,y,z,w_,SIDE-s),half_),m=mix(pic(NormalSampler,y,z,w_,s),pic(NormalSampler,y,z,w_,SIDE-s),half_);bool glass=m.a>.8;
    // on the narrow side of a part there is nothing in the picture: it has the colour of what lies beside it, and faces away from it
    float cliff=clamp(((right?v.g:v.r)-abs(h.x)-.03)*20.,0.,1.);
    if(cliff>0.&&!glass){vec2 w=pic(NormalSampler,u*.25,f,WF[l],s).rg*2.-1.;float g=max(length(w),1e-3);y=u*.25+vec2(-w.x,w.y)/g*2.5;vec4 c2=mix(pic(ColourSampler,y,f,WF[l],s),pic(ColourSampler,y,f,WF[l],SIDE-s),half_),m2=pic(NormalSampler,y,f,WF[l],s);c=mix(c,c2,cliff);m=mix(m,vec4(w*.5+.5,1.,m2.a),cliff);}
    vec2 k=m.rg*2.-1.;float mid_=1.-(1.-smoothstep(0.,.17,abs(h.x)))*min(dot(k,k)*3.,1.);      // rounded tops: both sides meet in the middle without an edge
    vec3 N=vec3(sqrt(max(1.-dot(k,k),0.))*(right?-1.:1.)*(1.-cliff)*mid_,k.y,k.x);N/=max(length(N),1e-3);
    bool hollow=v.b>.03&&abs(h.x)<v.b+.03&&!glass;float back_=dot(N,e);if(back_>0.&&!hollow)N=normalize(N-e*back_);
    vec3 a=c.rgb*c.rgb*(hollow?.22:1.);float r=c.a,ao=hollow?.5:m.b,shine=m.a*(hollow?.2:1.);N=toWorld(qrot(gQ,N));vec3 o=misc.xyz+rel,L=indoor(probe(o+N*.1)),V=-d;
    float nl=max(dot(N,SUN),0.),t=0.;if(nl>0.&&lum(SUN_COL)>.002&&sunG>0.)t=bodySoft(q+toBody(N)*1.0,toBody(SUN),9.)*sunG*ao;
    float fr=p5(1.-max(dot(N,V),0.));vec3 sky=skyBase(reflect(d,N));sky=mix(sky,vec3(lum(sky)),.7)*(1.-.4*r);      // brushed metal mirrors all that is round it, not only the blue above
    return a*L*ao+sky*(shine+.25*fr*(1.-r))*clamp(lum(L)*2.2,0.,1.)*ao+(a*nl+ggx(N,V,SUN,r)*min(shine*5.,1.1))*SUN_COL*t;
}
void main(){
    int kindOf=int(misc.w+.5);slim=(kindOf&1)>0;int id=int(gO.w);if(id>6)discard;daylight();org=ivec2(0);ivec2 px=ivec2(gl_FragCoord.xy);
    float depth=texelFetch(DepthSampler,px,0).r;vec2 uv=gl_FragCoord.xy/ScreenSize;vec3 d=normalize(at(uv,.5)-eye.xyz),q0=eye.xyz-feet.xyz-vec3(0.,.9,0.);float lim=depth<=1e-7?1e5:length(at(uv,depth)-eye.xyz)/PX;
    float near_;int i_;ivec2 u_;bool behind=hitOpen(texelFetch(HitSampler,px,0),near_,i_,u_);if(behind)lim=min(lim,near_);      // the body is drawn already
#ifdef OTHER
    vec4 h_=texelFetch(HitSampler,px,0);if(!behind&&h_.r+h_.g>0.)lim=min(lim,near_);      // behind somebody else
#endif
    if(kindOf/2!=2&&kindOf/2!=5&&dot(q0,q0)<.4)discard;
    noHead=kindOf/2==2||kindOf/2==5;vec3 bo=toBody(eye.xyz-feet.xyz)/PX,bd=toBody(d);vec4 Q=vec4(-gQ.xyz,gQ.w);vec3 o=qrot(Q,bo-gO.xyz),e=qrot(Q,bd);e=mix(e,vec3(1e-5),lessThan(abs(e),vec3(1e-5)));
    vec3 i3=1./e,mid_=(GUNC[id]-o)*i3,wide=abs(i3)*GUNB[id];float t0=max(max(mid_.x-wide.x,max(mid_.y-wide.y,mid_.z-wide.z)),0.),t1=min(mid_.x+wide.x,min(mid_.y+wide.y,mid_.z+wide.z)),t=lim;int l=-1;
    if(t0<t1&&t0<lim){
        bool near_=t0*.0013<.055;float s=fract(gO.w)/.95*GS[id];vec3 os=o;
        for(int j=WL[id];j<WL[id+1];j++){vec3 a=o+vec3(0.,0.,j>WL[id]?s:0.);float r=march(j,a,e,t,near_?RES:RES*.25,near_?WP[j]:WF[j]);if(r>=0.){t=r;l=j;os=a;}}
        if(l>=0){fragColor=vec4(enc(shadeGun(bo+bd*t,os+e*t,e,l,near_,eye.xyz+d*t*PX,d)),bodyFar(t*PX));return;}
    }
    vec2 g=lens(bo,bd);if(g.x<=0.||behind)discard;fragColor=vec4(1.,1.,g.y>.1?.25-.25*g.y:1.-.6*g.x,0.);
}
