#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
// Antialiasing, exposure, grade, the map and the rest of the display.
uniform sampler2D InSampler;
#ifndef LITE
uniform sampler2D BloomSampler;
#endif
uniform sampler2D TownSampler;
uniform sampler2D WorldSampler;
uniform sampler2D UiSampler;
layout(location=0) in vec2 texCoord;
layout(location=1) flat in mat4 inv;
layout(location=5) flat in vec4 feet;
layout(location=6) flat in float ok;
layout(location=0) out vec4 fragColor;
layout(location=7) flat in vec2 shake;
layout(location=8) flat in ivec4 gun;
layout(location=9) flat in vec4 stat;
layout(location=10) flat in vec4 more;
layout(location=11) flat in mat3 warp;
layout(location=14) flat in int stars;
layout(location=15) flat in float hud;
layout(location=17) flat in ivec4 kit;
layout(location=18) flat in vec2 rows;
layout(location=16) flat in vec2 hit;
vec2 mid_;                                  // set once for all samples: the place
#ifdef LITE
// No pass of its own for the glass (pane.fsh) here: only where the four pixels round the place are not all ordinary ones it is worked out.
int four;                                   // 4, but the driver must not know: with the loops written out it works on 8 pixels at a time instead of 16
vec4 lit_(ivec2 p){return texelFetch(InSampler,clamp(p,ivec2(0,int(rows.x)),ivec2(ScreenSize)-1),0);}
vec3 whole(ivec2 p){
    vec4 c=lit_(p),g=vec4(0.),b=vec4(0.);float T=0.;
    for(int i=0;i<four;i++){vec4 q=lit_(p+ivec2(i<2?1-2*i:0,i<2?0:5-2*i));if(q.a<.036){g+=vec4(q.rgb*q.rgb,1.);T+=q.a*31.875;}else if(q.a>.08)b+=vec4(q.rgb*q.rgb,1.);}
    if(c.a>.036&&c.a<.08){if(b.w>0.)c.rgb=sqrt(b.rgb/b.w);}else if(c.a<.036){if(b.w>0.)c.rgb=sqrt(c.rgb*c.rgb+b.rgb/b.w*c.a*31.875);}else if(g.w>2.5)c.rgb=sqrt(c.rgb*c.rgb*T/g.w+g.rgb/g.w);
    return c.rgb;
}
vec3 clean(){
    vec2 q=clamp(mid_,vec2(.5,rows.x),vec2(ScreenSize.x-.5,rows.y));vec4 c=textureLod(InSampler,q/ScreenSize,0.);if(c.a>.998)return c.rgb;
    q-=.5;ivec2 i=ivec2(floor(q));q-=vec2(i);vec3 r=vec3(0.);for(int k=0;k<four;k++){ivec2 o=ivec2(k&1,k>>1);vec2 w=mix(1.-q,q,vec2(o));r+=whole(i+o)*w.x*w.y;}return r;
}
#endif
vec3 S(vec2 o){return textureLod(InSampler,clamp(mid_+o,vec2(.5,rows.x),vec2(ScreenSize.x-.5,rows.y))/ScreenSize,0.).rgb;}
vec3 fxaa(){
    vec3 m=S(vec2(0.));vec3 k=vec3(.3,.59,.11);
    float a=dot(S(vec2(-1,-1)),k),b=dot(S(vec2(1,-1)),k),c=dot(S(vec2(-1,1)),k),d=dot(S(vec2(1,1)),k),e=dot(m,k);
    float lo=min(e,min(min(a,b),min(c,d))),hi=max(e,max(max(a,b),max(c,d)));
    vec3 near_=(S(vec2(-1,0))+S(vec2(1,0))+S(vec2(0,-1))+S(vec2(0,1)))*.25,sharp=max(m+clamp((m-near_)*.45,-.05,.05),0.);
    if(hi-lo<max(.03,hi*.10))return sharp;
    vec2 g=vec2(-((a+b)-(c+d)),(a+c)-(b+d));
    g=clamp(g/(min(abs(g.x),abs(g.y))+max((a+b+c+d)*.03125,.0078)),-8.,8.);
    vec3 A=.5*(S(g*(1./3.-.5))+S(g*(2./3.-.5))),B=A*.5+.25*(S(g*-.5)+S(g*.5));
    float l=dot(B,k);return l<lo||l>hi?A:B;
}
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
vec3 grade(vec3 c){
    c=aces(c*.80);
    float l=lum(c);c=mix(vec3(l),c,1.10);
    c=mix(c,c*vec3(.93,1.0,1.10),(1.-smoothstep(0.,.45,l))*.55);
    c=mix(c,c*vec3(1.05,1.,.93),smoothstep(.4,1.,l)*.6);
    return pow(max(c,vec3(0.)),vec3(1./2.2));
}
vec3 ground(vec2 p,float px){                 // the drawn map; px: metres per pixel
    vec3 q=vec3(p.x,0.,p.y);if(source(q)){vec2 t=(q.xz+vec2(144.,64.))/vec2(288.,128.);float e=.22;vec3 c=vec3(0.);for(int i=0;i<4;i++)c+=textureLod(TownSampler,t+(vec2(i%2,i/2)-.5)*px*.5/vec2(288.,128.),0.).rgb;return c*.25;}
    vec2 t=(p+vec2(1280.,960.))/vec2(2560.,1920.);vec3 c=vec3(0.);for(int i=0;i<4;i++)c+=textureLod(WorldSampler,t+(vec2(i%2,i/2)-.5)*px*.5/vec2(2560.,1920.),0.).rgb;return c*.25;
}
float ui(vec2 p){if(any(lessThan(p,vec2(.5)))||any(greaterThan(p,vec2(1023.5))))return 0.;return textureLod(UiSampler,p/1024.,0.).r;}
float label(vec2 p,vec2 at,float k,vec4 src){  // p in pixels from the top left, src: rectangle in the picture
    vec2 q=(p-at)/k;if(any(lessThan(q,vec2(0.)))||any(greaterThan(q,src.zw)))return 0.;return ui(src.xy+q);
}
float number(vec2 p,vec2 at,float k,int n){    // right aligned
    float a=0.;for(int i=0;i<4;i++){at.x-=k*30.;a=max(a,label(p,at,k,vec4(float(n%10)*40.+5.,192.,30.,50.)));n/=10;if(n==0)break;}return a;
}
float boxAt(vec2 p,vec2 a,vec2 b,float r){vec2 q=abs(p-(a+b)*.5)-(b-a)*.5+r;return clamp(.5-(length(max(q,0.))+min(max(q.x,q.y),0.)-r),0.,1.);}
const float WIDE[28]=float[28](//WIDE
);
void over(inout vec3 c,vec3 k,float a){c=mix(c,k,clamp(a,0.,1.));}
float seg(vec2 p,vec2 a,vec2 b){p-=a;b-=a;return length(p-b*clamp(dot(p,b)/dot(b,b),0.,1.));}
vec4 row(int i){return vec4(float(i%2)*512.,(i<10?float(i/2)*36.:i<16?440.+float((i-10)/2)*36.:i<24?292.+float((i-16)/2)*36.:788.+float((i-24)/2)*36.),WIDE[i],36.);}
void ink(inout vec3 c,vec2 p,vec2 at,float k,vec4 src,vec3 col,float a,float U){        // with a soft shadow, so that it reads on snow and at night
    vec2 q=(p-at)/k;if(any(lessThan(q,vec2(-4.)))||any(greaterThan(q,src.zw+8.)))return;
    over(c,vec3(0.),max(label(p,at+vec2(1.6)*U,k,src),label(p,at+vec2(.4,1.)*U,k,src)*.7)*.55*a);over(c,col,label(p,at,k,src)*a);
}
float digits(inout vec3 c,vec2 p,vec2 at,float k,int n,vec3 col,float a,float U,bool left){   // returns the width; left: at is the left end
    int m=n,w=1;while(m>9){m/=10;w++;}float W=float(w)*k*30.;if(left)at.x+=W;for(int i=0;i<w;i++){at.x-=k*30.;ink(c,p,at,k,vec4(float(n%10)*40.+5.,192.,30.,50.),col,a,U);n/=10;}return W;
}
float star(vec2 p,float r){float a=atan(p.x,-p.y),s=6.2831853/5.;a=mod(a+s*.5,s)-s*.5;vec2 q=length(p)*vec2(cos(a),abs(sin(a)));vec2 A=vec2(r,0.),B=r*.45*vec2(cos(s*.5),sin(s*.5)),e=B-A;return (q.x-A.x)*e.y-(q.y-A.y)*e.x>0.?1.:-1.;}
vec4 gunPic(int m){return vec4(float(m%4)*252.+4.,float(m/4)*96.+552.,240.,92.);}      // weapon outlines, 7: the fist
void main(){
    if(ok<.5){fragColor=vec4(0.,0.,0.,1.);return;}
    float yaw=feet.w;vec2 v=texCoord-.5;
    vec4 r=mapRect(ScreenSize);vec3 wp=warp*vec3(texCoord*2.-1.,1.);vec2 uv=wp.xy/wp.z*.5+.5;uv=(uv-.5)*(1.-2.*max(abs(shake.x),abs(shake.y)))+.5+shake;uv=clamp(uv,0.,1.);mid_=uv*ScreenSize;
    vec2 q=(texCoord*ScreenSize-r.xy)/r.z;
#ifdef LITE
    four=ok<9.?4:5;vec3 c=grade(dec(clean()));
#else
    vec3 c=grade(dec(fxaa())+dec(textureLod(BloomSampler,uv,0.).rgb)*.42);
#endif
    c*=1.-.32*dot(v,v);
    c+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233))+GameTime*977.)*43758.5)-.5)*.010;
    vec2 m=q-.5,P=vec2(texCoord.x,1.-texCoord.y)*ScreenSize;float U=r.z/254.,low=ScreenSize.y-r.y;             // P from the top left, U: size of the display
    if(stat.y>=0.&&stat.y<16.)over(c,vec3(.55,.02,.02),(1.-stat.y/16.)*(.10+1.3*dot(v,v)));
    if(stat.x<.25&&stat.z<0.)over(c,vec3(.36,.02,.02),(.25-stat.x)*3.*dot(v,v));
    if(stat.z>=0.){float k=clamp(stat.z/30.,0.,1.);c=mix(c,vec3(lum(c))*.55,k);ink(c,P,ScreenSize*vec2(.5,.40)-vec2(160.,40.)*U,U,vec4(692.,220.,320.,80.),vec3(1.),k,U);over(c,vec3(0.),clamp((stat.z-72.)/16.,0.,1.));}
    if(hud<.5){fragColor=vec4(c,1.);return;}
    if(all(lessThan(abs(m),vec2(.5+9.*U/r.z)))){
        vec4 a4=inv*vec4(0.,0.,.5,1.),e4=inv*vec4(0.,0.,1.,0.);vec3 fw=a4.xyz/a4.w-e4.xyz/e4.w;vec2 F=normalize(fw.xz+1e-6),R=vec2(-F.y,F.x);
        float zoom=more.x>=0.?170.:92.,e=1./r.z;vec2 o=vec2(m.x,m.y+.14);const float RD=.055;
        vec2 w=abs(m)-.5+RD;float edge=length(max(w,0.))+min(max(w.x,w.y),0.)-RD;
        over(c,vec3(0.),.42*(1.-smoothstep(0.,8.*U*e,edge)));                                   // a soft shadow round it, and the street behind the corners
        if(edge<e){
        vec3 k=ground(feet.xz+(R*o.x+F*o.y)*zoom,zoom*e);
        vec2 b=vec2(-sin(yaw),cos(yaw)),h=vec2(dot(b,R),dot(b,F)),s=vec2(dot(o,vec2(h.y,-h.x)),dot(o,h));
        float cone=smoothstep(.17,.03,length(o))*smoothstep(.55,.80,o.y/max(length(o),1e-4))*.34;k=mix(k,vec3(1.),cone);
        float tri=max(abs(s.x)*1.9+s.y*.95-.034,-s.y-.029+max(0.,.021-abs(s.x)*1.1));
        k=mix(k,vec3(.04,.06,.09),smoothstep(.022,-.004,tri)*.75);k=mix(k,vec3(1.),smoothstep(e,-e,tri));
        vec2 N=vec2(dot(vec2(0.,-1.),R),dot(vec2(0.,-1.),F)),z=m-clamp(N*.44/max(abs(N.x),abs(N.y)),-.432,.432);
        k=mix(k,vec3(.05,.07,.10),smoothstep(.036+e,.036-e,length(z))*.88);
        float nn=min(min(seg(z,vec2(-.010,-.014),vec2(-.010,.014)),seg(z,vec2(.010,-.014),vec2(.010,.014))),seg(z,vec2(-.010,.014),vec2(.010,-.014)));
        k=mix(k,vec3(1.),smoothstep(.0040+e,.0040-e*.2,nn));
        k*=1.-.22*smoothstep(-.06,0.,edge);k=mix(k,vec3(1.),smoothstep(-2.2*e-e*.5,-2.2*e+e*.5,edge)*.80);
        c=mix(c,k,smoothstep(e*.5,-e*.5,edge));}
    }
    if(P.x<r.x+r.z+12.*U&&P.y>low){              // health: a slim bar under the map
        vec2 h0=vec2(r.x,low+9.*U),h1=h0+vec2(r.z,8.*U);float hp=stat.x;
        over(c,vec3(0.),boxAt(P,h0-1.5*U,h1+1.5*U,5.5*U)*.50);over(c,vec3(1.),boxAt(P,h0,h1,4.*U)*.14);
        vec3 hc=mix(vec3(.93,.23,.20),vec3(.42,.83,.47),smoothstep(.20,.45,hp));if(hp<.25)hc*=.75+.25*sin(GameTime*24000.*.55);
        float f=boxAt(P,h0,vec2(max(mix(h0.x,h1.x,hp),h0.x+8.*U),h1.y),4.*U);over(c,mix(hc*1.12,hc*.86,(P.y-h0.y)/(h1.y-h0.y)),f);if(stat.y>=0.&&stat.y<10.)over(c,vec3(1.),f*(1.-stat.y/10.)*.6);
    }
    if(stat.z<0.&&stars!=0&&P.y<62.*U&&P.x>ScreenSize.x-220.*U)for(int i=0;i<5;i++){          // how badly the police want one
        vec2 s=P-vec2(ScreenSize.x-(30.+34.*float(i))*U,34.*U);if(max(abs(s.x),abs(s.y))>18.*U)continue;bool on=i<stars;float a=0.,o=0.;for(int j=0;j<4;j++){vec2 t=s+(vec2(j%2,j/2)-.5)*.5;a+=step(star(t,13.*U),0.);o+=step(star(t-vec2(0.,1.2*U),15.5*U),0.);}
        over(c,vec3(0.),o*.25*(on?.55:.35));over(c,on?vec3(1.):vec3(.75),a*.25*(on?1.:.22));
    }
    if(stat.z<0.&&more.x<0.&&P.x>ScreenSize.x-260.*U){
        float sh=more.y<44.?1.-smoothstep(34.,42.,more.y):0.;
        if(sh>0.)for(int i=0;i<3;i++){                      // the three weapons, for a moment after changing
            bool on=gun.x==i;float w=176.*U,hgt=62.*U,y=ScreenSize.y-(330.-float(i)*70.)*U;vec2 a=vec2(ScreenSize.x-w-22.*U+(1.-sh)*30.*U,y-hgt*.5),b=a+vec2(w,hgt);
            over(c,on?vec3(.95,.96,.98):vec3(.03,.04,.05),boxAt(P,a,b,9.*U)*(on?.94:.46)*sh);int id=i==2?7:kit[i];vec4 src=gunPic(id);float k=.46*U;vec2 at=vec2(a.x+w*.60-src.z*k*.5,a.y+(i<2?3.:9.)*U);vec3 col=on?vec3(.06,.07,.09):vec3(1.);
            over(c,col,label(P,at,k,src)*(on?1.:.72)*sh);over(c,col,label(P,vec2(a.x+12.*U,a.y+18.*U),.52*U,vec4(float(i+1)*40.+5.,192.,30.,50.))*(on?.55:.5)*sh);if(i<2)over(c,col,label(P,vec2(a.x+w*.60-48.*k,a.y+44.*U),k,vec4(float(id)*146.+4.,744.,110.,32.))*(on?.85:.65)*sh);
        }
        if(gun.x<2){                                        // bullets in the magazine / its size
            vec2 a=vec2(ScreenSize.x-24.*U,ScreenSize.y-r.y-46.*U);float ks=.56*U,w=(gun.z>9?60.:30.)*ks;bool load=gun.y==0;
            digits(c,P,a+vec2(0.,20.5*U),ks,gun.z,vec3(1.),.72,U,false);ink(c,P,a+vec2(-w-20.*U,20.*U),ks,vec4(404.,192.,32.,50.),vec3(1.),.5,U);
            digits(c,P,a+vec2(-w-24.*U,0.),1.02*U,gun.y,load?vec3(1.,.36,.30):gun.y*4<=gun.z?vec3(1.,.80,.36):vec3(1.),1.,U,false);
            vec4 src=gunPic(kit[gun.x]);ink(c,P,a+vec2(-src.z*.52*U+2.*U,-52.*U),.52*U,src,vec3(1.),.94*(1.-sh),U);
        }
    }
    if(more.x>=0.&&P.x>ScreenSize.x-330.*U&&P.y>ScreenSize.y-r.y-80.*U){
        vec2 a=vec2(ScreenSize.x-24.*U,ScreenSize.y-r.y-58.*U);digits(c,P,a+vec2(-66.*U,0.),1.15*U,int(more.x+.5),vec3(1.),1.,U,false);ink(c,P,a+vec2(-64.*U,20.*U),.70*U,vec4(455.,196.,90.,48.),vec3(1.),.75,U);
        vec2 h0=a+vec2(-176.*U,66.*U),h1=h0+vec2(176.*U,5.*U);over(c,vec3(0.),boxAt(P,h0-U,h1+U,3.5*U)*.45);float f=clamp(more.x/200.,0.,1.);over(c,mix(vec3(1.),vec3(1.,.45,.30),smoothstep(.6,1.,(P.x-h0.x)/(h1.x-h0.x))),boxAt(P,h0,h1,2.5*U)*(P.x<mix(h0.x,h1.x,f)?.95:.18));
    }
    if(gun.w>0&&abs(P.y-ScreenSize.y*.83)<60.*U){int i=gun.w-1;float w=WIDE[i]*.74*U;vec2 a=vec2(ScreenSize.x*.5-w*.5,ScreenSize.y*.81);over(c,vec3(.03,.04,.05),boxAt(P,a-vec2(20.,8.)*U,a+vec2(w,27.*U)+vec2(20.,6.)*U,20.*U)*.60);over(c,vec3(1.),label(P,a,.74*U,row(i))*.96);}
    if(kit.z>0&&stat.z<0.&&P.x>ScreenSize.x-456.*U&&P.y<580.*U){      // the controls, for half a minute after joining: see ui.py
        vec2 a=vec2(ScreenSize.x-452.*U,(stars!=0?72.:20.)*U),q=(P-a)/U;float in_=boxAt(P,a,a+vec2(430.,502.)*U,14.*U);const vec3 GOLD=vec3(1.,.80,.36);
        over(c,vec3(.022,.027,.036),in_*.80);vec2 t=textureLod(UiSampler,clamp(q*2.,vec2(.5),vec2(859.5,1003.5))/1024.,0.).gb*in_;float g=min(t.x,t.y);
        over(c,vec3(.86,.89,.93),t.y);over(c,vec3(1.),t.x*.96);over(c,GOLD,g*1.2);
        digits(c,P,a+vec2(406.,11.)*U,.42*U,kit.z,GOLD,1.,U,false);
        over(c,vec3(1.),boxAt(P,a+vec2(14.,40.)*U,a+vec2(416.,42.)*U,U)*.14);over(c,GOLD,boxAt(P,a+vec2(14.,40.)*U,a+vec2(14.+402.*min(float(kit.z)/30.,1.),42.)*U,U));
    }
    if(kit.w>0){                                // through the telescope: a round picture, fine lines with marks, darker towards the rim
        vec2 d=P-ScreenSize*.5;float R=ScreenSize.y*.46,l=length(d),t=max(.75,.8*U);vec2 g=abs(d);
        c=mix(c,c*vec3(.86,.96,.93),.8)*(1.-.75*smoothstep(R*.72,R,l));c+=vec3(.05,.10,.14)*exp(-pow((l-R*.965)/(R*.02),2.))*(.4+.6*smoothstep(.2,-1.,d.y/R));
        float h=max(step(g.x,t)*step(R*.014,g.y),step(g.y,t)*step(R*.014,g.x));h=max(h,max(step(g.x,t*3.4)*step(R*.52,g.y),step(g.y,t*3.4)*step(R*.52,g.x)));
        float m1=abs(fract(g.x/(R*.10)+.5)-.5)*R*.10,m2=abs(fract(g.y/(R*.10)+.5)-.5)*R*.10;h=max(h,max(step(m1,t)*step(g.y,R*.014)*step(g.x,R*.52),step(m2,t)*step(g.x,R*.014)*step(g.y,R*.52)));over(c,vec3(0.),h*.92);over(c,vec3(1.,.10,.06),smoothstep(R*.007+1.,R*.007,l));
        over(c,vec3(0.),smoothstep(R-1.,R+1.,l));if(more.w>=0.&&more.w<8.){float x=abs(g.x-g.y);over(c,vec3(1.,.30,.24),step(x,t*2.)*step(R*.03,g.x)*step(g.x,R*.06)*(1.-more.w/8.));}
    }
    if(gun.x<2&&kit.w==0&&more.x<0.&&stat.z<0.&&all(lessThan(abs(P-ScreenSize*.5),vec2(90.*U)))){          // cross hairs open up while walking and shooting
        vec2 d=P-floor(ScreenSize*.5);float g=mix(13.,7.,stat.w)*U+(more.z>=0.?max(0.,5.-more.z)*1.8*U:0.),l=mix(11.,9.5,stat.w)*U,t=max(1.,1.45*U);vec2 a=abs(d);
        float k=max(step(a.x,t)*step(g,a.y)*step(a.y,g+l),step(a.y,t)*step(g,a.x)*step(a.x,g+l)),o=max(step(a.x,t+1.)*step(g-1.,a.y)*step(a.y,g+l+1.),step(a.y,t+1.)*step(g-1.,a.x)*step(a.x,g+l+1.));float dt=length(d);k=max(k,smoothstep(2.6*U,1.8*U,dt));o=max(o,smoothstep(4.*U,2.4*U,dt));
        over(c,vec3(0.),o*.40);over(c,vec3(1.),k*.95);if(more.w>=0.&&more.w<8.){float x=abs(a.x-a.y);over(c,vec3(1.,.30,.24),step(x,t*1.6)*step(g*.75,a.x)*step(a.x,g*.75+l*1.1)*(1.-more.w/8.));}
    }
    if(hit.y>=0.&&stat.z<0.){                  // a red bow round the middle on the side the shots come from
        vec4 a4=inv*vec4(0.,0.,.5,1.),e4=inv*vec4(0.,0.,1.,0.);vec3 f=a4.xyz/a4.w-e4.xyz/e4.w;vec2 d=P-ScreenSize*.5;float l=length(d);
        if(abs(l-104.*U)<16.*U){float a=mod(atan(d.x,-d.y)+(hit.x-atan(f.x,f.z))+3.14159265,6.2831853)-3.14159265;float w=(1.-smoothstep(.16,.42,abs(a)))*smoothstep(9.*U*(1.-abs(a)),5.*U*(1.-abs(a)),abs(l-104.*U));over(c,vec3(.95,.14,.10),w*.85*(1.-smoothstep(5.,22.,hit.y)));}
    }
    fragColor=vec4(c,1.);
}
