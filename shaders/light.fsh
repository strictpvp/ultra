#version 330
#extension GL_ARB_separate_shader_objects : require
#define SKYFLAT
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
layout(location=9) flat in vec4 muzzle;     // see scene.glsl
layout(location=10) flat in vec4 aimed;
layout(location=11) flat in vec4 foe;
layout(location=12) flat in vec4 kinds;
layout(location=13) flat in vec4 port;
layout(location=14) flat in vec4 aside;
layout(location=17) flat in vec4 uDay0;layout(location=18) flat in vec4 uDay1;layout(location=19) flat in vec4 uDay2;layout(location=20) flat in vec2 uDay3;      // the hour, worked out once for all pixels
layout(location=23) flat in vec3 uSky[4];
layout(location=0) out vec4 fragColor;
ivec2 org;
#include <ultra:props.glsl>
uvec3 mixed(uvec3 v){v=v*1664525u+1013904223u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;v^=v>>16u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;return v;}
// Three nets of different width, turned against each other; in each a star stands anywhere in its square, and most squares are empty. More of them along the band of the galaxy.
vec3 stars(vec3 q){
    vec3 c=vec3(0.);float band=exp(-sq(dot(q,normalize(vec3(.35,.62,-.70)))*3.4));
    for(int k=0;k<3;k++){
        float a=1.1+2.3*float(k),s=sin(a),o=cos(a);vec3 p=vec3(q.x*o-q.y*s,(q.x*s+q.y*o)*.8+q.z*.6,q.z*.8-(q.x*s+q.y*o)*.6),b=abs(p);vec2 u=b.x>b.y&&b.x>b.z?p.yz/p.x:b.y>b.z?p.xz/p.y:p.xy/p.z;float side=b.x>b.y&&b.x>b.z?p.x:b.y>b.z?p.y:p.z;
        float n=k==0?17.:k==1?41.:97.;u*=n;ivec2 i=ivec2(floor(u));uvec3 h=mixed(uvec3(uint(i.x+4096),uint(i.y+4096),uint(k*7+(b.x>b.y&&b.x>b.z?0:b.y>b.z?1:2)+(side>0.?3:0))));vec3 r=vec3(h&0xffffu)/65535.,e=vec3(h>>16u)/65535.;
        float w=ScreenSize.y>0.?n*1.15/ScreenSize.y:.05;if(r.z>(k==2?.20+.45*band:.42))continue;vec2 f=fract(u)-mix(vec2(w*1.6),vec2(1.-w*1.6),r.xy);float m=e.x*e.x*e.x;m=(k==0?.55+2.4*m:k==1?.22+.9*m:.07+.30*m);
        c+=mix(vec3(.70,.82,1.),vec3(1.,.84,.66),e.y*e.y)*m*exp(-dot(f,f)/(w*w)*(k==0?.9:1.6))*(.86+.14*sin(GameTime*24000.*(.25+.3*e.z)+e.z*90.));
    }
    return c+vec3(.030,.034,.048)*band*(.4+.6*noise(q.xy*7.+q.z*5.));
}
vec3 sky(vec3 d){
    vec3 c=skyBase(d);float t=GameTime*1200.,cover=0.,night=1.-DAY;
    if(night>.02){                              // stars turn with the hour, the moon stands across from the sun
        vec3 X=vec3(0.,.530,-.848),q=vec3(dot(d,DISC),dot(d,cross(X,DISC)),dot(d,X));c+=stars(q)*night*smoothstep(.0,.25,d.y);
        float m=dot(d,-DISC),r=length(cross(d,-DISC))/.030;c+=vec3(.30,.40,.62)*(.10*pow(max(m,0.),60.)+.25*pow(max(m,0.),900.))*night;if(m>0.&&r<1.05){vec2 k=vec2(dot(d,cross(X,DISC)),dot(d,X))/.030;float z=noise(k*2.3+4.)*.6+noise(k*5.+9.)*.4;cover=smoothstep(1.03,.97,r);c=mix(c,vec3(.92,.94,1.)*(1.15-.55*smoothstep(.42,.62,z))*2.,cover*smoothstep(-.02,.10,-DISC.y));}
    }
    if(d.y>.015){
        vec2 p=d.xz/(d.y+.12);float n=fbm(p*1.15+vec2(t*.004,0.)),k=smoothstep(.50,.78,n)*.85;
        float j=smoothstep(.45,.85,n)*.8;vec3 l=mix(mix(vec3(.050,.062,.100),vec3(.018,.024,.046),j),mix(vec3(1.35,1.32,1.28),vec3(.70,.74,.84),j),DAY);l=mix(l,mix(vec3(1.7,.90,.55),vec3(.56,.42,.50),j)*smoothstep(-.18,.06,DISC.y)+l*.15,DUSK);
        c=mix(c,l*(.85+.7*DUSK*pow(max(dot(d,DISC),0.),5.)),clamp(k,0.,1.)*smoothstep(.015,.16,d.y)*.8);
    }
    return c+mix(vec3(1.,.62,.34),vec3(1.,.93,.80),smoothstep(.05,.4,DISC.y))*14.*smoothstep(.99965,.99985,dot(d,DISC));
}
#ifdef LITE
const vec2 RAYS=vec2(480.,270.);      // rays to the sun
#else
const vec2 RAYS=vec2(960.,540.);
#endif
float sunAt(ivec2 px,float dist){              // the four nearest rays that fell on the same surface
    vec2 g=(vec2(px)+.5)/ScreenSize*RAYS-.5;ivec2 i=ivec2(floor(g));g-=vec2(i);float z=log2(dist+1.)/12.,s=0.,q=0.;
    for(int k=0;k<4;k++){ivec2 o=ivec2(k&1,k>>1);vec4 c=texelFetch(SunSampler,clamp(i+o,ivec2(0),ivec2(RAYS)-1),0);vec2 e=mix(1.-g,g,vec2(o));float w=c.a*(e.x*e.y+.01)*(max(0.,1.-abs((c.g*256.+c.b)*255./65535.-z)*160.)+1e-4);s+=c.r*w;q+=w;}
    return q>1e-9?s/q:1.;
}
#ifdef BUSY
// --- shots and blows. d: the ray, dist: how far it goes
float h1(float n){return fract(sin(n*12.9898+4.1)*43758.5453);}
float passes(vec3 q,vec3 d,out float k){k=dot(q,d);return length(q-d*k);}     // how close the ray comes to a point, and where
float streak(vec3 a,vec3 b,vec3 d,out float k,out float u){                    // the same for a piece of a line
    vec3 e=b-a;float n=dot(e,e),m=dot(e,d),z=max(n-m*m,1e-6);u=clamp((dot(a,d)*m-dot(a,e))/z,0.,1.);vec3 p=a+e*u;k=dot(p,d);return length(p-d*k);
}
void flash(inout vec3 col,vec3 d,float dist,vec3 at_,vec3 way,float age,float size,float seed){       // burning powder: a star and a tongue along the barrel
    float k,u,on=clamp((3.-age)*.6,0.,1.);if(on<=0.)return;
    float r=streak(at_,at_+way*size*(1.1+.7*h1(seed)),d,k,u);if(k<0.||k>dist+4.)return;
    vec3 q=at_-d*dot(at_,d);vec3 R=normalize(cross(vec3(0.,1.,0.),d)),U=cross(d,R);vec2 p=vec2(dot(q,R),dot(q,U));float l=length(p),a=atan(p.y,p.x)+seed*2.4,w=pow(.5+.5*cos(a*5.+sin(a*2.+seed)*1.3),7.);
    col+=on*vec3(1.,.55,.20)*mix(.34,.16,DAY)*exp(-l*l/(size*size*5.))*smoothstep(.0,5.,k);if(k>dist+.35)return;                 // its glow is seen around whatever stands before it
    float s=size*(.30+.95*w)*(.8+.5*h1(seed+3.));
    col+=on*(vec3(1.,.83,.50)*9.*exp(-r*r/(size*size*.012)*(1.+2.2*u))+vec3(1.,.62,.24)*5.*exp(-l*l/(s*s*.10))+vec3(1.,.50,.18)*.55*exp(-l*l/(size*size*1.9)));
}
vec4 smoke(vec3 q,vec3 d,float dist,float R,float seed){                       // a puff: how much it hides, how deep the ray goes into it
    float k,r=passes(q,d,k);if(r>R||k<-R)return vec4(0.);float h=sqrt(R*R-r*r),a=max(k-h,0.),b=min(k+h,dist);if(b<=a)return vec4(0.);
    vec3 p=(d*k-q)/R;float n=noise(p.xy*2.6+seed*7.1+p.z*1.7)*.62+noise(p.yz*5.3-seed*3.7)*.38;return vec4(clamp((b-a)/(2.*R)*1.9-(1.-n)*.95,0.,1.),n,k,1.);
}
#ifdef BUSY
uniform sampler2D CaseSampler;                // see case.fsh
layout(location=21) flat in uint cases;      // which of its rows hold a cartridge, and a ball round all of them
layout(location=22) flat in vec4 brass;
vec3 brassAt(int k,int i){return texelFetch(CaseSampler,ivec2(k,i),0).rgb;}
#endif
//GUNSL
void bangs(inout vec3 col,vec3 d,float dist,ivec2 px){
    vec3 lit=indoor(probe(feet.xyz+vec3(0.,1.2,0.)+misc.xyz))+SUN_COL*.10,here=d*dist;float k,u;
    if(muzzle.w>-.5){
        vec3 m=muzzle.xyz-eye.xyz;float a=max(muzzle.w,0.);int md=int(misc.w+.5)/2;bool own=md==2||md==5;
        if(a<3.){vec3 e=here-m;col*=1.+vec3(1.,.72,.42)*clamp((3.-a)*.6,0.,1.)*mix(6.5,1.5,DAY)*exp(-dot(e,e)*.05)*(own?.13:1.);vec3 was=col;flash(col,d,dist,m,aimed.xyz,a,GUNF[int(kinds.y)]*(own?.55:1.),kinds.z);if(own)col=was+(col-was)*.16;}      // through one's own eyes the fire is an arm's length away: it must not hide what stands behind it
        if(a<3.&&blow.w>=0.&&blow.w<3.&&(kinds.x<4.||kinds.x>8.5)){                // the way of the bullet, for an instant
            vec3 t=blow.xyz-eye.xyz;float L=length(t-m),s=clamp(a*.5,0.,1.),r=streak(mix(m,t,max(s-min(9./L,.6),0.)),mix(m,t,min(s+.02,1.)),d,k,u);if(k>.05&&k<dist+.2){float w=.012+.0016*k;col+=vec3(1.,.74,.36)*3.4*exp(-r*r/(w*w))*u;}}
        for(int i=0;i<2;i++){float t=a+float(i)*3.;if(t>13.||i>0&&aimed.w<2.)continue;vec3 q=m+aimed.xyz*(.10+.10*float(i))+vec3(.0,.012,.0)*t;float R=.05+.020*t;vec4 s=smoke(q,d,dist,R,kinds.z+float(i)*5.);col=mix(col,lit*.75,s.x*.34*(1.-t/13.));}
    }
#ifdef BUSY
    if(brass.w>0.){                                                  // brass: thrown out to the right, it falls, rings on the ground once and lies where it fell
        if(passes(brass.xyz-eye.xyz,d,k)<brass.w&&k>-brass.w)for(int i=0;i<32;i++){
            if((cases>>uint(i)&1u)==0u)continue;
            vec3 c0=vec3(real(brassAt(0,i)),real(brassAt(1,i)),real(brassAt(2,i)))-misc.xyz-eye.xyz;if(passes(c0-vec3(0.,.6,0.),d,k)>2.6||k<-2.6)continue;
            vec3 id=round(brassAt(6,i)*255.);int sort_=int(id.b);float T=mod(GameTime*24000.-id.g+4.,256.)-4.-(sort_>0?6.:0.);if(T<0.||T>60.)continue;
            float t=T/20.,s=id.g,v=1.5+.8*h1(s),up=1.0+.6*h1(s+1.),low=real(brassAt(3,i))-misc.y-eye.y;vec3 w=normalize(vec3(real(brassAt(4,i)),0.,real(brassAt(5,i)))+vec3(h1(s+2.)-.5,0.,h1(s+3.)-.5)*.5);
            float h0=max(c0.y-low,0.),t1=(up+sqrt(up*up+19.6*max(h0,.02)))/9.8,y,go=t,sp=T*1.1;
            if(t<t1)y=h0+up*t-4.9*t*t;else{float q=t-t1,v2=1.25;y=max(v2*q-4.9*q*q,0.);go=t1+min(q,.3)*.45;sp=t1*22.+min(q,.3)*30.;}
            vec3 c=vec3(c0.x+w.x*v*go,low+y+.004,c0.z+w.z*v*go);float g=s*1.7+sp;vec3 x=normalize(vec3(cos(g),y>.001?sin(sp*.8)*.8:0.,sin(g)))*(sort_==1?.030:sort_==2?.036:.021);
            float r=streak(c-x,c+x,d,k,u),R=sort_==1?.0125:sort_==2?.0095:.0085,f=k/ScreenSize.y*1.1;if(k<.05||k>dist+.03||r>R+f)continue;
            float e=sqrt(max(1.-r*r/(R*R),0.));vec3 b=(sort_==1&&u>.28?vec3(.72,.05,.03):vec3(.86,.60,.24))*(lit*(.55+.9*e)+SUN_COL*.20*e+vec3(1.,.72,.42)*clamp((3.-muzzle.w)*.6,0.,1.)*step(0.,muzzle.w)*.8*e)+vec3(1.,.86,.55)*lit*pow(e,8.)*.8;col=mix(col,b,clamp((R+f-r)/(2.*f),0.,1.)*smoothstep(60.,50.,T));
        }
    }
#endif
    if(foe.w>=0.&&foe.w<9.){                                          // whoever shoots at the player: a flash there, and the bullets are seen coming
        vec3 s=foe.xyz-eye.xyz,t=feet.xyz+vec3(0.,1.15,0.)-eye.xyz,e=t-s;float L=length(e),z=float(int(GameTime*24000.-foe.w+.5)&255);e/=max(L,.1);vec3 side=normalize(cross(e,vec3(0.,1.,0.)));bool struck=fract(kinds.x)>.1;t+=side*(struck?(h1(z)-.5)*.30:(h1(z)<.5?-1.:1.)*(.50+.75*h1(z+2.)))+vec3(0.,(h1(z+1.)-.4)*(struck?.45:.9),0.);      // one that hits ends in the body, the others pass beside it
        s+=e*.55;
        flash(col,d,dist,s,e,foe.w,.42+.006*L,z);float hd=foe.w*3.4/max(L*.05,1.),r=streak(mix(s,t,clamp(hd-5./L,0.,1.25)),mix(s,t,clamp(hd,0.,1.25)),d,k,u);
        if(hd<1.6&&k>.05&&k<dist+.1){float w=.011+.0013*k;col+=vec3(1.,.66,.28)*(3.4*exp(-r*r/(w*w))+.5*exp(-r*r/(w*w*9.)))*(.25+.75*u);}
        r=streak(s,mix(s,t,clamp(hd,0.,1.2)),d,k,u);if(k>.3&&k<dist+.1){float w=.010+.0010*k;col=mix(col,vec3(lum(lit))*1.1+.02,.30*exp(-r*r/(w*w))*(1.-foe.w/9.));}
    }
    if(blow.w<0.)return;
    int kind=int(kinds.x+.5);vec3 q=blow.xyz-eye.xyz;k=dot(q,d);float off2=dot(q,q)-k*k;
    if(kind==5){                                                      // blue arcs that jump about
        float a=blow.w,j=floor(a*2.);if(a>14.)return;
        if(k>0.&&k<dist+.6){vec3 e=q-d*k;vec3 R=normalize(cross(vec3(0.,1.,0.),d)),U=cross(d,R);vec2 p=vec2(dot(e,R),dot(e,U));float l=length(p),w=0.;
            for(int i=0;i<5;i++){float g=float(i)*1.2566+j*2.4,s=dot(p,vec2(cos(g),sin(g))),t=dot(p,vec2(-sin(g),cos(g)))+.05*sin(s*34.+j*3.+float(i))+.02*sin(s*91.+j*5.);w+=step(0.,s)*smoothstep(.014,.0,abs(t))*smoothstep(.46,.05,s);}
            col+=(vec3(.45,.70,1.)*w*3.+vec3(.20,.40,1.)*exp(-l*l*22.)*.55)*(1.-a/14.);}
    }else if(kind==7){                                                // an explosion: light over the street, a ball of fire that turns into smoke, burning bits
        float a=blow.w;if(a>70.)return;vec3 e=here-q;float glow=exp(-a*.13)*smoothstep(-.5,.6,a);col*=1.+vec3(1.,.55,.22)*14.*glow/(1.+dot(e,e)*.030);
        col+=vec3(1.,.72,.42)*glow*2.2*exp(-off2*.05)*step(0.,k);if(off2>150.)return;
        for(int i=0;i<11;i++){
            float s=float(i),t=max(a-s*.35,0.),f=1.-exp(-t*.16),w=s*2.4,o=.35+.65*h1(s);if(a<s*.35)continue;vec3 c=q+vec3(sin(w)*o*2.1,.35+2.2*h1(s+7.)+t*.055*(1.+h1(s+2.)),cos(w)*o*2.1)*vec3(f,1.,f)*vec3(1.,.35+.65*f,1.);
            float R=(.5+1.55*f)*(.75+.5*h1(s+4.))+t*.014;vec4 v=smoke(c,d,dist,R,s+1.);if(v.x<=0.)continue;
            float hot=clamp(1.35-t/(13.+7.*h1(s+5.))-v.y*.55,0.,1.),fade=1.-smoothstep(38.,70.,a+s);vec3 b=mix(lit*.16+.004,vec3(1.,.33,.055)*5.,smoothstep(.02,.45,hot));b=mix(b,vec3(1.,.74,.36)*9.,smoothstep(.45,1.,hot));col=mix(col,b,smoothstep(0.,.95,v.x)*fade);
        }
        if(a<34.)for(int i=0;i<12;i++){float s=float(i)+20.,t=a/20.,v=5.+7.*h1(s),w=s*2.4;vec3 g=vec3(sin(w)*(.5+.5*h1(s+1.)),.55+.7*h1(s+2.),cos(w)*(.5+.5*h1(s+3.)))*v,c=q+g*t-vec3(0.,4.9*t*t,0.),h=q+g*(t-.05)-vec3(0.,4.9*(t-.05)*(t-.05),0.);float z,r=streak(h,c,d,z,u);if(z<.05||z>dist)continue;float n=.030+.0012*z;col+=vec3(1.,.50,.14)*4.*exp(-r*r/(n*n))*(1.-a/34.);}
    }else if(kind==9){                                                // a pane comes down: bits of glass that tumble and catch the light
        float a=blow.w,t=a/20.;if(a>26.||off2>9.)return;
        for(int i=0;i<22;i++){
            float s=float(i)+blow.x*3.;vec3 c=q+vec3((h1(s)-.5)*1.5,(h1(s+1.)-.5)*1.7,0.)+vec3(h1(s+2.)-.5,.5*h1(s+3.)-.1,(h1(s+4.)-.5)*2.4)*1.5*t-vec3(0.,4.9*t*t,0.);
            float g=s*2.1+a*(.5+h1(s+5.)),l=.025+.055*h1(s+6.);vec3 x=vec3(cos(g),sin(g)*.8,sin(g*.7+s))*l;float z,r=streak(c-x,c+x,d,z,u);if(z<.05||z>dist+.1)continue;
            float w=.010+.0010*z,m=smoothstep(w,w*.35,r);if(m<=0.)continue;float sh=pow(abs(sin(g*1.3+s)),6.);col=mix(col,col*.55+lit*vec3(.55,.72,.75)*(.6+.8*h1(s+7.)),m*.75);col+=(SUN_COL*.8+lit*2.)*sh*m;
        }
    }else if(kind==8){                                                // smoke of something that burns
        float a=blow.w;if(a>30.||off2>40.)return;
        for(int i=0;i<5;i++){float s=float(i),t=a+s*2.;vec3 c=q+vec3(h1(s)-.5,.25*s+t*.05,h1(s+1.)-.5)*1.3;vec4 v=smoke(c,d,dist,.5+t*.045,s+blow.x);col=mix(col,mix(lit*.14,vec3(1.,.4,.08)*3.,smoothstep(7.,0.,t)*step(.45,v.y)),v.x*.8*(1.-smoothstep(16.,30.,a+s)));}
    }else if(blow.w<14.&&k>0.&&off2<4.){                              // dust, splinters and sparks where a blow lands
        float a=blow.w/14.;
        for(int i=0;i<12;i++){
            float h=float(i),u_=fract(h*.618+.13),w=h*2.4;vec3 g=vec3(sin(w)*(1.-u_*.5),u_*1.2-.15,cos(w)*(1.-u_*.5));bool chip=i%2==0;
            vec3 c=q+g*(chip?2.1*a:.80*(1.-(1.-a)*(1.-a)))-vec3(0.,chip?1.5*a*a:-.10*a,0.);float z=dot(c,d);if(z>dist+.1)continue;
            float r=sqrt(max(dot(c,c)-z*z,0.)),R=chip?.034*(1.-a*.7):.13+.34*a;
            float m=chip?smoothstep(R,R*.5,r):.62*(1.-a)*(1.-a)*exp(-r*r/(R*R)*2.2);col=mix(col,chip?lit*1.5:lit,clamp(m,0.,1.));
        }
        if(kind!=1&&blow.w<8.)for(int i=0;i<9;i++){                   // sparks fly off stone and most of all off sheet metal
            if(kind==2&&i>4)break;float s=float(i)+blow.x*3.,t=blow.w/20.,v=2.5+4.*h1(s);vec3 g=normalize(vec3(h1(s+1.)-.5,h1(s+2.)*.9-.1,h1(s+3.)-.5))*v,c=q+g*t-vec3(0.,4.9*t*t,0.);float z,r=streak(q+g*max(t-.03,0.),c,d,z,u);if(z<.03||z>dist+.12)continue;float n=.0045+.0009*z;col+=vec3(1.,.70,.32)*3.5*exp(-r*r/(n*n))*(1.-blow.w/8.);
        }
        col+=vec3(1.,.8,.5)*1.6*max(0.,1.-blow.w/2.5)*exp(-off2*90.)*step(k,dist+.35);
    }
}
#endif
vec3 at(vec2 uv,float d){vec4 p=inv*vec4(uv*2.-1.,CLIP_Z(DepthSampler,d),1.);return p.xyz/p.w;}
// Window panes that were shot: up to 24 of them, each says where its middle and the ends of its half axes are, like the loose things. Some teeth stay in the frame.
bool holed(vec3 p){
    for(int i=205;i<229;i++){
        if(propKind(i)<0)continue;vec3 o=propPoint(i,0),q=p-o;if(abs(q.z)>.35)continue;vec2 h=vec2(length(propPoint(i,1)-o),length(propPoint(i,2)-o)),e=h-abs(q.xy);if(min(e.x,e.y)<0.)continue;
        float a=atan(q.y/h.y,q.x/h.x)*4.2+o.x,f=fract(a),n=floor(a),k=fract(sin(n*12.9898+4.1)*43758.5453);if(min(e.x,e.y)>.015+(.05+.34*k*k)*(1.-abs(2.*f-1.))*min(h.x,h.y))return true;
    }
    return false;
}
void main(){
    vec2 texCoord=gl_FragCoord.xy/ScreenSize;org=ivec2(0);
    ivec2 px=ivec2(gl_FragCoord.xy);if(eye.w<.5){fragColor=vec4(texelFetch(InSampler,px,0).rgb,0.);return;}
    SUN=uDay0.xyz;DAY=uDay0.w;SUN_COL=uDay1.xyz;DUSK=uDay1.w;SKYLIT=uDay2.xyz;DISC=vec3(uDay2.w,uDay3);SKY_=uSky;
    if(px.y<DATA.y){fragColor=vec4(0.,0.,0.,1.);return;}   // hidden numbers
    if(min(px.y,int(ScreenSize.y)-1-px.y)<DATA.y*3)for(int b=1;b<8;b++){ivec2 q=px-blockAt(b,ScreenSize);if(q.x>=0&&q.y>=0&&q.x<448&&q.y<DATA.y&&blockThere(InSampler,b,ScreenSize)){fragColor=vec4(0.,0.,0.,1.);return;}}
    // The loose things come first: their loop needs many registers, so nothing else is kept through it.
    float depth=texelFetch(DepthSampler,px,0).r;vec2 pr=vec2(1.);bool broken=depth>1e-7&&texelFetch(InSampler,px,0).a<.036&&holed(at(texCoord,depth)+misc.xyz);
#ifndef LITE                 // the light picture has them in the rays to the sun already, see sun.fsh
    if(depth>1e-7&&texelFetch(BodySampler,px,0).a<=.5){float a=texelFetch(InSampler,px,0).a;pr=propShade(at(texCoord,depth)+misc.xyz,gridMid(feet.xyz+misc.xyz),a<.995&&a>=.036&&lum(SUN_COL)>.002&&kinds.w<.5);}
#endif
    vec4 c=texelFetch(InSampler,px,0);bool pane=c.a<.036&&depth>1e-7;float keep=pane?c.a:1.;if(c.a<.036)c.a=1.;vec3 d=normalize(at(texCoord,.5)-eye.xyz),p=at(texCoord,depth);
    bool far=depth<=1e-7;float dist=far?1e4:length(p-eye.xyz);vec3 col;vec4 b=texelFetch(BodySampler,px,0);
    if(b.a>.5){col=dec(b.rgb);dist=min(dist,distance(eye.xyz,feet.xyz+vec3(0.,.9,0.)));far=true;}
    else if(far){if(d.y<0.){d.y=.0001;d=normalize(d);}col=sky(d);}
    else{col=dec(c.rgb);bool lit=c.a<.995&&lum(SUN_COL)>.002;float s=(lit||pane)&&kinds.w<.5?sunAt(px,dist):1.;col*=mix(c.a,1.,s*b.r*pr.x)*mix(.45,1.,b.g)*pr.y;
#ifndef LITE
        if(pane&&s>.02){ivec2 q=clamp(px,ivec2(2),ivec2(ScreenSize)-3);vec3 u=at((vec2(q+ivec2(2,0))+.5)/ScreenSize,texelFetch(DepthSampler,q+ivec2(2,0),0).r)-at((vec2(q-ivec2(2,0))+.5)/ScreenSize,texelFetch(DepthSampler,q-ivec2(2,0),0).r),v=at((vec2(q+ivec2(0,2))+.5)/ScreenSize,texelFetch(DepthSampler,q+ivec2(0,2),0).r)-at((vec2(q-ivec2(0,2))+.5)/ScreenSize,texelFetch(DepthSampler,q-ivec2(0,2),0).r),n=cross(u,v);float l=length(n);if(l>1e-12){n/=l;if(dot(n,d)>0.)n=-n;col+=SUN_COL*min(ggx(n,-d,SUN,.10)*.8,6.)*s;}}      // the sun in a pane
#endif
    }
    if(!far&&dist>14.){float h=1.-exp(-(dist-14.)*.00105);vec3 fd=normalize(vec3(d.x,max(d.y,.02),d.z));col=mix(col,skyBase(fd)*.92,h);}
#ifdef BUSY
    bangs(col,d,dist,px);
#endif
    if(b.a<.5&&b.b<.995){                       // through the sight of the long gun: coated glass, darker to the rim, and the red dot
        float w=min((1.-b.b)/.6,1.);col=col*mix(vec3(1.),vec3(.74,.93,.90),w)*(1.-.35*smoothstep(.5,1.,w))+skyBase(normalize(vec3(-d.x,.45,-d.z)))*vec3(.030,.018,.045)*(.6+w);if(b.b<.26)col=mix(col,vec3(3.4,.10,.05),1.-b.b/.25);
    }
    if(broken)keep=12./255.;
    if(b.a>.5)keep=1.;fragColor=vec4(enc(col),keep);
}
