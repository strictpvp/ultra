#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#include <ultra:city.glsl>
// Shadows of loose things, sky and haze; the body comes from its own pass.
uniform sampler2D InSampler;
uniform sampler2D DepthSampler;
uniform sampler2D GridSampler;
uniform sampler2D VolSampler;
uniform sampler2D ProbeSampler;
uniform sampler2D BodySampler;
uniform sampler2D SunSampler;
layout(location=1) flat in mat4 inv;
layout(location=5) flat in vec4 feet;
layout(location=6) flat in vec4 eye;
layout(location=7) flat in vec4 misc;       // the eye in the town, thin arms + 2 x mode
layout(location=8) flat in vec4 blow;       // place of the last blow from the pivot, age in ticks
layout(location=0) out vec4 fragColor;
ivec2 org;
#include <ultra:props.glsl>
vec3 sky(vec3 d){
    vec3 c=skyBase(d);float t=GameTime*1200.,cover=0.,night=1.-DAY;
    if(night>.02){                              // stars turn with the hour, the moon stands across from the sun
        vec3 X=vec3(0.,.530,-.848),q=vec3(dot(d,DISC),dot(d,cross(X,DISC)),dot(d,X)),a=abs(q);vec2 u=a.x>a.y&&a.x>a.z?q.yz/a.x:a.y>a.z?q.xz/a.y+7.:q.xy/a.z+13.;u*=64.;vec2 i=floor(u),f=fract(u)-.5;
        float h=fract(sin(dot(i,vec2(127.1,311.7)))*43758.5453),g=fract(h*917.3);vec2 e=vec2(fract(h*57.1),fract(h*131.7))*.6-.3;c+=mix(vec3(.75,.85,1.),vec3(1.,.86,.70),g)*step(.86,h)*smoothstep(.11,.0,length(f-e))*(.15+1.3*g*g*g)*(.8+.2*sin(t*2.+h*900.))*night*smoothstep(.0,.25,d.y);
        float m=dot(d,-DISC),r=length(cross(d,-DISC))/.030;c+=vec3(.30,.40,.62)*(.10*pow(max(m,0.),60.)+.25*pow(max(m,0.),900.))*night;if(m>0.&&r<1.05){vec2 k=vec2(dot(d,cross(X,DISC)),dot(d,X))/.030;float z=noise(k*2.3+4.)*.6+noise(k*5.+9.)*.4;cover=smoothstep(1.03,.97,r);c=mix(c,vec3(.92,.94,1.)*(1.15-.55*smoothstep(.42,.62,z))*2.,cover*smoothstep(-.02,.10,-DISC.y));}
    }
    if(d.y>.015){
        vec2 p=d.xz/(d.y+.12);float n=fbm(p*1.15+vec2(t*.004,0.)),k=smoothstep(.50,.78,n)*.85;
        float j=smoothstep(.45,.85,n)*.8;vec3 l=mix(mix(vec3(.050,.062,.100),vec3(.018,.024,.046),j),mix(vec3(1.35,1.32,1.28),vec3(.70,.74,.84),j),DAY);l=mix(l,mix(vec3(1.7,.90,.55),vec3(.56,.42,.50),j)*smoothstep(-.18,.06,DISC.y)+l*.15,DUSK);
        c=mix(c,l*(.85+.7*DUSK*pow(max(dot(d,DISC),0.),5.)),clamp(k,0.,1.)*smoothstep(.015,.16,d.y)*.8);
    }
    return c+mix(vec3(1.,.62,.34),vec3(1.,.93,.80),smoothstep(.05,.4,DISC.y))*14.*smoothstep(.99965,.99985,dot(d,DISC));
}
float sunAt(ivec2 px,float dist){              // the four nearest rays that fell on the same surface
    vec2 g=(vec2(px)+.5)/ScreenSize*vec2(960.,540.)-.5;ivec2 i=ivec2(floor(g));g-=vec2(i);float z=log2(dist+1.)/12.,s=0.,q=0.;
    for(int k=0;k<4;k++){ivec2 o=ivec2(k&1,k>>1);vec4 c=texelFetch(SunSampler,clamp(i+o,ivec2(0),ivec2(959,539)),0);vec2 e=mix(1.-g,g,vec2(o));float w=c.a*(e.x*e.y+.01)*(max(0.,1.-abs((c.g*256.+c.b)*255./65535.-z)*160.)+1e-4);s+=c.r*w;q+=w;}
    return q>1e-9?s/q:1.;
}
vec3 at(vec2 uv,float d){vec4 p=inv*vec4(uv*2.-1.,d,1.);return p.xyz/p.w;}
void main(){
    vec2 texCoord=gl_FragCoord.xy/ScreenSize;org=ivec2(0);
    ivec2 px=ivec2(gl_FragCoord.xy);vec4 c=texelFetch(InSampler,px,0);
    if(eye.w<.5){fragColor=vec4(c.rgb,0.);return;}
    daylight();
    if(all(lessThan(px,DATA))){fragColor=vec4(0.,0.,0.,1.);return;}   // hidden numbers
    float depth=texelFetch(DepthSampler,px,0).r;bool pane=c.a<.036&&depth>1e-7;float keep=pane?c.a:1.;if(c.a<.036)c.a=1.;vec3 d=normalize(at(texCoord,.5)-eye.xyz),p=at(texCoord,depth);
    bool far=depth<=1e-7;float dist=far?1e4:length(p-eye.xyz);vec3 col;vec4 b=texelFetch(BodySampler,px,0);
    if(b.a>.5){col=dec(b.rgb);dist=min(dist,distance(eye.xyz,feet.xyz+vec3(0.,.9,0.)));far=true;}
    else if(far){if(d.y<0.){d.y=.0001;d=normalize(d);}col=sky(d);}
    else{col=dec(c.rgb);bool lit=c.a<.995&&lum(SUN_COL)>.002;vec2 pr=propShade(p+misc.xyz,gridMid(feet.xyz+misc.xyz),lit);float s=lit||pane?sunAt(px,dist):1.;col*=mix(c.a,1.,s*b.r*pr.x)*mix(.45,1.,b.g)*pr.y;
        if(pane&&s>.02){ivec2 q=clamp(px,ivec2(2),ivec2(ScreenSize)-3);vec3 u=at((vec2(q+ivec2(2,0))+.5)/ScreenSize,texelFetch(DepthSampler,q+ivec2(2,0),0).r)-at((vec2(q-ivec2(2,0))+.5)/ScreenSize,texelFetch(DepthSampler,q-ivec2(2,0),0).r),v=at((vec2(q+ivec2(0,2))+.5)/ScreenSize,texelFetch(DepthSampler,q+ivec2(0,2),0).r)-at((vec2(q-ivec2(0,2))+.5)/ScreenSize,texelFetch(DepthSampler,q-ivec2(0,2),0).r),n=cross(u,v);float l=length(n);if(l>1e-12){n/=l;if(dot(n,d)>0.)n=-n;col+=SUN_COL*min(ggx(n,-d,SUN,.10)*.8,6.)*s;}}}      // the sun in a pane
    if(!far){float h=1.-exp(-max(dist-14.,0.)*.00105);vec3 fd=normalize(vec3(d.x,max(d.y,.02),d.z));col=mix(col,skyBase(fd)*.92,h);}
    if(blow.w>=100.){                           // blue arcs that jump about
        vec3 q=blow.xyz-eye.xyz;float k=dot(q,d),a=blow.w-100.,j=floor(a*2.);
        if(k>0.&&k<dist+.6){vec3 e=q-d*k;vec3 R=normalize(cross(vec3(0.,1.,0.),d)),U=cross(d,R);vec2 p=vec2(dot(e,R),dot(e,U));float l=length(p),w=0.;
            for(int i=0;i<5;i++){float g=float(i)*1.2566+j*2.4,s=dot(p,vec2(cos(g),sin(g))),t=dot(p,vec2(-sin(g),cos(g)))+.05*sin(s*34.+j*3.+float(i))+.02*sin(s*91.+j*5.);w+=step(0.,s)*smoothstep(.014,.0,abs(t))*smoothstep(.46,.05,s);}
            col+=(vec3(.45,.70,1.)*w*3.+vec3(.20,.40,1.)*exp(-l*l*22.)*.55)*(1.-a/14.);}
    }else if(blow.w>=0.&&blow.w<14.){                 // dust and splinters where a blow lands
        vec3 q=blow.xyz-eye.xyz;float k=dot(q,d);
        if(k>0.&&dot(q,q)-k*k<4.){
            float a=blow.w/14.;vec3 lit=indoor(probe(blow.xyz+misc.xyz))+SUN_COL*.10;
            for(int i=0;i<12;i++){
                float h=float(i),u=fract(h*.618+.13),w=h*2.4;vec3 g=vec3(sin(w)*(1.-u*.5),u*1.2-.15,cos(w)*(1.-u*.5));bool chip=i%2==0;
                vec3 c=q+g*(chip?2.1*a:.80*(1.-(1.-a)*(1.-a)))-vec3(0.,chip?1.5*a*a:-.10*a,0.);float z=dot(c,d);if(z>dist+.1)continue;
                float r=sqrt(max(dot(c,c)-z*z,0.)),R=chip?.034*(1.-a*.7):.13+.34*a;
                float m=chip?smoothstep(R,R*.5,r):.62*(1.-a)*(1.-a)*exp(-r*r/(R*R)*2.2);col=mix(col,chip?lit*1.5:lit,clamp(m,0.,1.));
            }
            col+=vec3(1.,.8,.5)*1.6*max(0.,1.-blow.w/2.5)*exp(-(dot(q,q)-k*k)*90.)*step(k,dist+.35);
        }
    }
    if(b.a<.5&&b.b<.995){                       // through the sight of the long gun: coated glass, darker to the rim, and the red dot
        float w=min((1.-b.b)/.6,1.);col=col*mix(vec3(1.),vec3(.74,.93,.90),w)*(1.-.35*smoothstep(.5,1.,w))+skyBase(normalize(vec3(-d.x,.45,-d.z)))*vec3(.030,.018,.045)*(.6+w);if(b.b<.26)col=mix(col,vec3(3.4,.10,.05),1.-b.b/.25);
    }
    if(b.a>.5)keep=1.;fragColor=vec4(enc(col),keep);
}
