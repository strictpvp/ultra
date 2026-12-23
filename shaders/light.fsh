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
layout(location=1) flat in mat4 inv;
layout(location=5) flat in vec4 feet;
layout(location=6) flat in vec4 eye;
layout(location=7) flat in vec4 misc;       // the eye in the town, thin arms + 2 x mode
layout(location=8) flat in vec4 blow;       // place of the last blow from the pivot, age in ticks
layout(location=0) out vec4 fragColor;
ivec2 org;
#include <ultra:props.glsl>
vec3 sky(vec3 d){
    vec3 c=skyBase(d);float t=GameTime*1200.;
    if(d.y>.015){
        vec2 p=d.xz/(d.y+.12);float n=fbm(p*1.15+vec2(t*.004,0.)),k=smoothstep(.50,.78,n)*.85;
        vec3 l=mix(vec3(1.7,1.0,.66),vec3(.60,.50,.58),smoothstep(.45,.85,n)*.8);
        c=mix(c,l*(.85+.7*pow(max(dot(d,SUN),0.),5.)),clamp(k,0.,1.)*smoothstep(.015,.16,d.y)*.8);
    }
    return c+vec3(1.,.86,.62)*14.*smoothstep(.99965,.99985,dot(d,SUN));
}
vec3 at(vec2 uv,float d){vec4 p=inv*vec4(uv*2.-1.,d,1.);return p.xyz/p.w;}
void main(){
    vec2 texCoord=gl_FragCoord.xy/ScreenSize;vec4 r=mapRect(ScreenSize);org=ivec2(r.xy);
    ivec2 px=ivec2(gl_FragCoord.xy);vec4 c=texelFetch(InSampler,px,0);
    if(eye.w<.5){fragColor=vec4(c.rgb,0.);return;}
    if(all(greaterThanEqual(px,org-1))&&all(lessThanEqual(px,org+ivec2(r.z)))){fragColor=vec4(0.,0.,0.,1.);return;}   // hidden numbers
    float depth=texelFetch(DepthSampler,px,0).r;bool pane=c.a<.036&&depth>1e-7;float keep=pane?c.a:1.;if(c.a<.036)c.a=1.;vec3 d=normalize(at(texCoord,.5)-eye.xyz),p=at(texCoord,depth);
    bool far=depth<=1e-7;float dist=far?1e4:length(p-eye.xyz);vec3 col;vec4 b=texelFetch(BodySampler,px,0);
    if(b.a>.5){col=dec(b.rgb);dist=min(dist,distance(eye.xyz,feet.xyz+vec3(0.,.9,0.)));far=true;}
    else if(far){if(d.y<0.){d.y=.0001;d=normalize(d);}col=sky(d);}
    else{col=dec(c.rgb);vec2 pr=propShade(p+misc.xyz,gridMid(feet.xz+misc.xz),c.a<.995);col*=mix(c.a,1.,b.r)*mix(.45,1.,b.g)*mix(c.a,1.,pr.x)*pr.y;}
    if(!far){float h=1.-exp(-max(dist-14.,0.)*.00105);vec3 fd=normalize(vec3(d.x,max(d.y,.02),d.z));col=mix(col,skyBase(fd)*.92,h);}
    if(blow.w>=100.){                           // blue arcs that jump about
        vec3 q=blow.xyz-eye.xyz;float k=dot(q,d),a=blow.w-100.,j=floor(a*2.);
        if(k>0.&&k<dist+.6){vec3 e=q-d*k;vec3 R=normalize(cross(vec3(0.,1.,0.),d)),U=cross(d,R);vec2 p=vec2(dot(e,R),dot(e,U));float l=length(p),w=0.;
            for(int i=0;i<5;i++){float g=float(i)*1.2566+j*2.4,s=dot(p,vec2(cos(g),sin(g))),t=dot(p,vec2(-sin(g),cos(g)))+.05*sin(s*34.+j*3.+float(i))+.02*sin(s*91.+j*5.);w+=step(0.,s)*smoothstep(.014,.0,abs(t))*smoothstep(.46,.05,s);}
            col+=(vec3(.45,.70,1.)*w*3.+vec3(.20,.40,1.)*exp(-l*l*22.)*.55)*(1.-a/14.);}
    }else if(blow.w>=0.&&blow.w<14.){                 // dust and splinters where a blow lands
        vec3 q=blow.xyz-eye.xyz;float k=dot(q,d);
        if(k>0.&&dot(q,q)-k*k<4.){
            float a=blow.w/14.;vec3 lit=probe(blow.xyz+misc.xyz).rgb*1.1+vec3(.30,.24,.18);
            for(int i=0;i<12;i++){
                float h=float(i),u=fract(h*.618+.13),w=h*2.4;vec3 g=vec3(sin(w)*(1.-u*.5),u*1.2-.15,cos(w)*(1.-u*.5));bool chip=i%2==0;
                vec3 c=q+g*(chip?2.1*a:.80*(1.-(1.-a)*(1.-a)))-vec3(0.,chip?1.5*a*a:-.10*a,0.);float z=dot(c,d);if(z>dist+.1)continue;
                float r=sqrt(max(dot(c,c)-z*z,0.)),R=chip?.034*(1.-a*.7):.13+.34*a;
                float m=chip?smoothstep(R,R*.5,r):.62*(1.-a)*(1.-a)*exp(-r*r/(R*R)*2.2);col=mix(col,chip?lit*1.5:lit,clamp(m,0.,1.));
            }
            col+=vec3(1.,.8,.5)*1.6*max(0.,1.-blow.w/2.5)*exp(-(dot(q,q)-k*k)*90.)*step(k,dist+.35);
        }
    }
    if(b.a>.5)keep=1.;fragColor=vec4(enc(col),keep);
}
