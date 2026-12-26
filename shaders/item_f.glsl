// what send() in item_v.glsl hands on; the smooth numbers come in the places of the game
layout(location=7) in vec4 uSmooth;
layout(location=8) flat in ivec4 uFlat;
layout(location=9) flat in ivec4 uMore;
layout(location=10) flat in vec4 uData;
layout(location=11) flat in vec4 uTint;
layout(location=12) flat in vec4 uDay0;layout(location=13) flat in vec4 uDay1;layout(location=14) flat in vec4 uDay2;layout(location=15) flat in vec2 uDay3;
#define uNormal uSmooth.xyz
#define uPos overlayColor.xyz
#define uUv vertexColor
#define uProbe lightMapColor
#define uCut vec3(texCoord0,overlayColor.w)
#define uSkin vec3(uSmooth.w,sphericalVertexDistance,cylindricalVertexDistance)
#define uSide (vec4(uMore.w&255,uMore.w>>8&255,uMore.w>>16,uMore.x>>8)/255.)
//TEX
#ifdef GLINT
const bool TOWN=true;
#else
const bool TOWN=false;
#endif
#ifndef OIT_ALPHA_ONLY
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec3 bil(ivec2 o,ivec2 size,vec2 t,bool wrap){
    t-=.5;ivec2 i=ivec2(floor(t));vec2 f=t-vec2(i);ivec2 a=i,b=i+1;
    if(wrap){a&=size-1;b&=size-1;}else{a=clamp(a,ivec2(0),size-1);b=clamp(b,ivec2(0),size-1);}
    return mix(mix(texelFetch(Sampler0,o+a,0).rgb,texelFetch(Sampler0,o+ivec2(b.x,a.y),0).rgb,f.x),mix(texelFetch(Sampler0,o+ivec2(a.x,b.y),0).rgb,texelFetch(Sampler0,o+b,0).rgb,f.x),f.y);
}
float level(vec2 t){vec2 x=dFdx(t),y=dFdy(t);float a=dot(x,x),b=dot(y,y),hi=max(a,b),lo=max(min(a,b),hi*.02);return max(0.,.25*(log2(hi)*.9+log2(lo)*1.1));}
vec3 sign_(int i,vec2 t,ivec2 o){            // the copies of half and quarter size are averaged here; as a loop, so that not everything is fetched at once
    bool one=i==0||i>2;int n=one?1:4;float e=one?0.:float(i)*.5;ivec2 s=one?ivec2(2048)>>i:ivec2(2048);if(i<3)s.x-=2;if(one)t/=exp2(float(i));o+=SIGN[one?i:0];vec3 c=vec3(0.);
    for(int k=0;k<n;k++)c+=bil(o,s,t+e*vec2((k&1)*2-1,(k&2)-1),false);return c/float(n);
}
#ifdef GLINT
vec4 soft(vec2 t){return textureLod(GlintSampler,t*SOFTLY,0.);}      // smoothed by the chip itself: the materials with their smaller copies, and the light, see pack.py
#endif
vec3 paint(int m,vec2 uv,ivec2 o){
    if(m==16){
        vec2 t=uv*128.;float l=clamp(level(t),0.,4.);int i=int(l);float f=l-float(i);
        vec3 a=sign_(i,t,o);return f<.05?a:mix(a,sign_(min(i+1,4),t,o),f);
    }
    vec2 t=vec2(uv.x,-uv.y)/SIZE[m]*512.;float l=clamp(level(t),0.,7.);int i=int(l);float f=clamp((l-float(i)-.40)*5.,0.,1.);if(uMore.z>15)f=round(f);ivec2 c=ivec2(m%4,m/4);
    if(f>=1.){i=min(i+1,7);f=0.;}                // only the smaller copy counts
    int s=512>>i;
#ifdef GLINT
    vec3 a=soft(vec2(SOFT[i]+c*(s+2)+1)+mod(t/exp2(float(i)),float(s))).rgb;if(f<=0.)return a;
    i=min(i+1,7);s=512>>i;return mix(a,soft(vec2(SOFT[i]+c*(s+2)+1)+mod(t/exp2(float(i)),float(s))).rgb,f);
#else
    vec3 a=bil(o+MIP[i]+c*s,ivec2(s),t/exp2(float(i)),true);if(f<=0.)return a;
    int j=min(i+1,7);s=512>>j;vec3 b=bil(o+MIP[j]+c*s,ivec2(s),t/exp2(float(j)),true);return mix(a,b,f);
#endif
}
vec3 around(vec3 r){                            // what a mirror sees: houses low, sky above
    vec3 s=skyBase(vec3(r.x,max(r.y,.02),r.z));float k=smoothstep(.62,.40,r.y);
    vec3 b=(SKYLIT+SUN_COL*.12)*mix(vec3(.24,.21,.19),vec3(.50,.42,.34),clamp(dot(r.xz,SUN.xz)*-.9+.2,0.,1.));return mix(s,b*(.75+.5*smoothstep(0.,.5,r.y)),k);
}
vec3 inside(vec3 p,vec3 n,vec3 d){              // a room behind the glass
    vec3 T=normalize(cross(vec3(0.,1.,0.),n));float dn=max(-dot(d,n),.05);bool up=p.y>3.6;
    float wide=up?3.1:7.4;vec3 q=vec3(dot(p,T)/wide,up?(p.y-3.6)/3.2:p.y/3.4,0.),v=vec3(dot(d,T)/wide,d.y/(up?3.2:3.4),dn/3.6);
    vec2 id=floor(q.xy)+floor(dot(p,n)*.5)*7.;q.xy=fract(q.xy);float r=h21(id+3.7);
    float cur=smoothstep(.0,.01,abs(q.x-.5)-(.22+.2*h21(id+9.1)));if(up&&r<.75&&cur>.5){float w=.8+.2*sin(dot(p,T)*42.);return mix(vec3(.50,.46,.40),vec3(.42,.50,.52),h21(id))*w*.34;}
    vec3 wall=mix(vec3(.62,.54,.44),vec3(.44,.50,.52),r);float dim=up?mix(.10,.55,step(.62,h21(id+5.))):.30;      // little is kept for the shelves below
    vec3 k=vec3(v.x>0.?1.-q.x:-q.x,v.y>0.?1.-q.y:-q.y,1.)/(v+vec3(1e-5));float t=min(k.x,min(k.y,k.z));vec3 h=q+v*t;bool back=t==k.z,flat_=t==k.y;dim*=1.-.55*h.z;
    if(back){
        if(up)return dim*(abs(h.x-.6)<.13&&abs(h.y-.55)<.14?vec3(.10,.12,.13):wall);
        if(h.y>=.62)return dim*wall;
        float s=fract(h.y*5.);vec2 g=floor(h.xy*vec2(52.,5.))+id;vec3 c=mix(wall,vec3(.24,.16,.11),step(.5,s+.38));
        if(s<.62&&h21(g)<.8)c=mix(vec3(.5,.16,.10),vec3(.16,.30,.36),h21(g+2.))*(.5+h21(g-id+4.));return dim*c;
    }
    if(flat_)return dim*(v.y>0.?vec3(.72,.70,.66)+(!up&&abs(fract(h.x*3.)-.5)<.16&&fract(h.z*3.)<.3?vec3(4.,3.7,3.):vec3(0.)):vec3(.26,.19,.14));
    return dim*.8*wall;
}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+1.),f.x),f.y);}
#include <ultra:waves.glsl>
vec4 water(vec3 p,vec3 d,float dist,vec4 u){     // u: depth, height of the wave, distance; the fourth number of the answer is how much of the ground shows
    float t=GameTime*1200.,far=u.z,k=exp(-far*.012);vec2 q=p.xz;float deep=max(u.x+u.y,0.);vec2 g=slopes(q,far,u.x);
    for(int i=0;i<4;i++){float w=2.1*exp2(float(i)*.8),r=float(i)*1.7+.4;vec2 e=vec2(cos(r),sin(r));float f=dot(q,e)*w+t*(1.5+.7*float(i))+n2(q*w*.22+float(i)*7.)*5.;g+=e*cos(f)*.085*exp2(-.45*float(i))*mix(exp(-far*.004),k,float(i)/3.);}
    vec3 n=normalize(vec3(-g.x,1.,-g.y));float nv=max(dot(-d,n),.02),fr=.02+.98*p5(1.-nv);fr*=mix(1.,.72,smoothstep(60.,600.,far));vec3 r=reflect(d,n);r.y=abs(r.y);
    vec3 deepc=vec3(.006,.040,.060),shoal=vec3(.045,.200,.200);float murk=exp(-deep*.42);
    vec3 body=mix(deepc,shoal,murk*.85+.25*clamp(u.y*1.6,0.,1.))*(1.+.35*n2(q*.013))*(SKYLIT*1.1+SUN_COL*.10);body+=vec3(.02,.13,.11)*SUN_COL*.4*pow(clamp(dot(d,SUN)*.5+.5,0.,1.),3.)*clamp(u.y*1.8+.15,0.,1.);      // light through the crests
    vec3 c=mix(body,skyBase(r),fr);float s=max(dot(r,SUN),0.);c+=SUN_COL*(pow(s,mix(90.,420.,k))*mix(1.1,3.2,k)+pow(s,22.)*.05);
    float a=n2(q*1.7+vec2(t*.25,-t*.18)),b=n2(q*4.3-vec2(t*.3,t*.2)),lace=smoothstep(.42,.78,a*.6+b*.5),run=sin(u.x*2.6+t*.85+n2(q*.12)*5.);
    float foam=smoothstep(1.7,.1,u.x)*(.25+.75*smoothstep(.1,.95,run))*mix(lace,1.,smoothstep(.45,.0,deep))+smoothstep(.34,.62,u.y+.10*a)*lace*.8*exp(-far*.006);foam=clamp(foam,0.,1.)*exp(-far*.0025);
    c=mix(c,vec3(.80,.84,.86)*(ambient(vec3(0.,1.,0.))*.9+SUN_COL*max(dot(n,SUN),0.)*.42),foam*.9);
    return vec4(c,(1.-fr)*(1.-foam)*exp(-deep*.95)*smoothstep(150.,80.,far));
}
#ifndef GLINT
#include <ultra:fountain.glsl>
#endif
vec4 result(vec3 c,float a){
    if(uMore.z==0){c=c*.80;c=clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.);return vec4(pow(c,vec3(1./2.2)),1.);}   // ordinary view: no post effect follows
    return vec4(enc(c),max(a,.05));
}
vec4 ultraColour(){
#ifdef GLINT
    int kind=uFlat.x==4?4:1;                    // the town, near and far
#else
    int kind=uFlat.x;
#endif
    int cls=uMore.x&3,page=uMore.y,m=uFlat.w;if(kind==3||kind==5||kind>6)return uData;
    ivec2 o=uFlat.yz;SUN=uDay0.xyz;DAY=uDay0.w;SUN_COL=uDay1.xyz;DUSK=uDay1.w;SKYLIT=uDay2.xyz;DISC=vec3(uDay2.w,uDay3);
    // The painting comes first, while little else has to be kept: with too many values at hand the driver works on 8 pixels at a time instead of 16.
    if(!TOWN&&m==19){
        if(uUv.x<-1.4)discard;
        vec3 d=uPos-uData.xyz;float dist=length(d);vec4 w=water(uPos,d/dist,dist,uUv);ivec2 q=ivec2(gl_FragCoord.xy);int lv=uMore.z>0&&uUv.x<4.5&&uUv.z<150.?max(int(w.a*8.+.5),1):0;if(lv>0){if(((q.x+q.y)&1)==1)discard;return vec4(enc(w.rgb*(1.-float(lv)/8.*.8)),float(lv)/255.);}
        return result(w.rgb,1.);
    }
#ifndef GLINT
    if(m==22&&kind==1){
        vec3 d=uPos-uData.xyz;float dist=length(d);vec4 w=fountain(uPos,normalize(uNormal),d/dist,dist,uUv);if(w.a<0.)discard;ivec2 q=ivec2(gl_FragCoord.xy);int lv=uMore.z>0?int(w.a*8.+.5):0;
        if(lv>0){if(((q.x+q.y)&1)==1)discard;return vec4(enc(w.rgb),float(lv)/255.);}return result(w.rgb,1.);
    }
#endif
    if(kind==2&&(uCut.x<mix(uSide.y,uSide.x,uCut.y)-.0005||uCut.x>mix(uSide.w,uSide.z,uCut.y)+.0005))discard;
    vec3 base;bool people=kind==6,open_=kind==4||kind==1&&cls>=2;
    if(people&&m>=20){vec4 k=texelFetch(Sampler0,o+slot(21+(m-20)/32)+ivec2(clamp(uUv.xy,0.,63.99))+ivec2((m-20)%8,(m-20)%32/8)*64,0);if(distance(k.rgb,vec3(1.,0.,1.))<.02)discard;base=lin(k.rgb);}
    else if(m<17){base=paint(m,uUv.xy,o);if(m==14){if(base.b<(kind==4?.42:.5))discard;base.b=base.r*.42;}base=lin(base);}
    else base=vec3(1.);
    vec3 n=normalize(uNormal),d=uPos-uData.xyz,sun,ind;float share=1.,dist=length(d);d/=dist;
    if(kind==2){
        vec3 px=dFdx(uPos),py=dFdy(uPos);                // the kind is the same all over a face, so the neighbours are here as well
        vec2 qx=vec2(dFdx(uCut.x),dFdy(uCut.x)),qy=vec2(dFdx(uCut.y),dFdy(uCut.y));float D=qx.x*qy.y-qx.y*qy.x;
        if(abs(D)>1e-12){vec3 t=(px*qy.y-py*qy.x)/D;float l=length(t);if(l>1e-9){t/=l;vec3 s=normalize(uSkin);n=normalize(n*max(s.z,.05)+t*s.x+cross(n,t)*s.y);}}
    }
    float rim=0.;
    if(!TOWN&&m==21){                           // blades, wider at the foot
        float x=uUv.x*17.,v=uUv.y,s=uUv.z,j=0.,far_=min(floor(s/32.),1.);bool on=false;
        for(int i=0;i<3;i++){float y=x+float(i)*.37,id=floor(y)+float(i)*31.,r=h21(vec2(id,s)),z=h21(vec2(s,id+4.)),high=(.45+.55*r)*(1.-.62*pow(abs(uUv.x*2.-1.),3.));if(v<high&&abs(fract(y)-.5-(z-.5)*.9*v*v)<(.30+.14*far_)*(1.-v/high*(1.-.35*far_))+.02){on=true;j=r;break;}}
        if(!on)discard;
        float b=n2(uPos.xz*.09)*.6+n2(uPos.xz*.37)*.4;base=mix(vec3(.125,.185,.050)*(.72+.6*b),vec3(.215,.235,.080)*(.7+.5*b),smoothstep(.45,.75,n2(uPos.xz*.021+9.))*.55)*mix(.80,1.25+.45*j,v);        // the colour of the ground it grows from, see m==13
    }
    if(!TOWN&&m==20){                           // a rim: twin spokes, hub, lip; brake disc and caliper behind them stand still
        vec2 q=uUv.xy;float r=length(q),e=fwidth(q.x)+fwidth(q.y);if(r>1.)discard;const float K=1.256637;
        float g=mod(atan(q.x,q.y)-uData.w,K)-K*.5,s=abs(g)*r,at=.075+.085*r,wd=.045+.022*r,sp=smoothstep(e,-e,abs(s-at)-wd)*step(.12,r),hub=smoothstep(e,-e,r-.25),lip=smoothstep(-e,e,r-.89),k=max(max(sp,hub),lip);
        vec3 back=r>.24&&r<.70?vec3(.15,.15,.155)*(.8+.2*sin(r*90.)):vec3(.012);if(q.x<-.22&&q.x>-.72&&abs(q.y)<.30&&r<.74)back=vec3(.30,.03,.02);
        vec2 qx=vec2(dFdx(q.x),dFdy(q.x)),qy=vec2(dFdx(q.y),dFdy(q.y));vec3 px=dFdx(uPos),py=dFdy(uPos);float D=qx.x*qy.y-qx.y*qy.x;
        if(abs(D)>1e-12){vec3 X=normalize((px*qy.y-py*qy.x)/D),Y=normalize((py*qx.x-px*qx.y)/D);float th=atan(q.x,q.y);vec3 ta=X*cos(th)-Y*sin(th),ra=X*sin(th)+Y*cos(th);
            n=normalize(n+ta*sp*(1.-hub)*clamp((s-at)/wd,-1.,1.)*sign(g)*.7-ra*lip*.6+ra*hub*r*1.6);}
        base=mix(back,vec3(.56,.57,.60)*(length(vec2(mod(atan(q.x,q.y)-uData.w,K)-K*.5,(r-.135)*4.))<.22?.25:1.),k);rim=k;
    }
    base*=uTint.rgb;if(m==14&&dot(n,d)>0.)n=-n;
    bool tower=!TOWN&&kind==4&&cls==2;                 // blocks of flats: windows and balconies in the shader
    if(open_){
        if(m==13){                              // meadow, sand, rock
            float slope=1.-n.y,b=n2(uPos.xz*.09)*.6+n2(uPos.xz*.37)*.4,h=uPos.y+b*2.5;
            vec3 far=vec3(.125,.185,.050)*(.72+.6*b);float near=exp(-dist*.045),fine;{vec2 q=mod(uPos.xz,41.);fine=n2(q*17.)*.4+n2(q*mat2(29.,8.,-6.,37.))*.6;}base=mix(far,mix(base,far,.6)*mix(1.,.45+1.05*fine,near),exp(-dist*.02));base=mix(base,vec3(.215,.235,.080)*(.7+.5*b),smoothstep(.45,.75,n2(uPos.xz*.021+9.))*.55);
            float st=n2(vec2(uPos.y*1.1+n2(uPos.xz*.06)*6.,uPos.x*.05+uPos.z*.04)),cr=n2(uPos.xz*.7+uPos.y*.9)*.6+n2(uPos.xz*2.3-uPos.y*2.)*.4;base=mix(base,mix(vec3(.17,.155,.135),vec3(.30,.265,.215),st)*(.45+.95*cr),smoothstep(.16,.32,slope+b*.07+(cr-.5)*.08));base=mix(vec3(.62,.50,.34)*(.85+.25*b),base,smoothstep(SEA+3.,SEA+5.2,h));base=mix(base*.45,base,smoothstep(SEA-.1,SEA+.45,uPos.y))*mix(vec3(.12,.42,.50),vec3(1.),exp(min(uPos.y-SEA,0.)*.55));
        }
        if(m==21)n=normalize(uNormal);
        float nl=max(dot(n,SUN),0.);sun=vec3(m==14?.30+.6*nl:m==21?nl*(.86+.20*uUv.y)+.10*uUv.y:nl);ind=SKYLIT*(m==14?.62:mix(n.y>0.?1.:.42,.72,1.-abs(n.y)));
        if(kind==1&&cls==2)ind*=mix(.62,1.,clamp(uNormal.y*.5+.75,0.,1.));
    }else if(kind==1){
#ifdef GLINT
        if(uCut.x<=.5){vec4 k=soft(vec2(1026*page+1,2059)+clamp(uUv.zw,0.,1.)*1024.);share=k.a;ind=indoor(vec4(dec(k.rgb),share))*mix(.94,1.,clamp(n.y*.5+.5,0.,1.));sun=vec3(max(dot(n,SUN),0.));}
#else
        if(uCut.x<=.5){vec2 t=uUv.zw*1024.;share=uMore.z>15?texelFetch(Sampler0,o+LSKY+ivec2(clamp(t,vec2(0.),vec2(1023.))),0)[page]:bil(o+LSKY,ivec2(1024),t,false)[page];ind=indoor(vec4(dec(bil(o+LIND[page],ivec2(1024),t,false)),share))*mix(.94,1.,clamp(n.y*.5+.5,0.,1.));sun=vec3(max(dot(n,SUN),0.));}
#endif
        else{share=uProbe.a;ind=indoor(uProbe)*mix(n.y>0.?1.:.5,.8,1.-abs(n.y));sun=vec3(max(dot(n,SUN),0.));if(m==14)sun=sun*.65+.35;}
    }else{
        share=uProbe.a;sun=vec3(max(dot(n,SUN),0.));float ao=people?uCut.z:uCut.z*uCut.z;ind=indoor(uProbe)*mix(n.y>0.?1.:.42,.78,1.-abs(n.y))*mix(.3,1.,ao);
        if(m==14)sun=sun*.65+.35;
    }
    if(m==18){return result(uTint.rgb*3.4,1.);}
    sun*=smoothstep(.004,.03,share);                  // where nothing of the sky is seen neither sun nor moon colours the walls
    if(uMore.z==0)sun*=smoothstep(.12,.45,share);      // ordinary view: no rays, so rooms are kept dark this way
    if(TOWN&&uMore.z>15&&m<17&&m!=13){vec3 l=base*ind,c=l+base*sun*SUN_COL;return vec4(enc(c),clamp(lum(l)/max(lum(c),1e-4),.05,1.));}      // the light picture: only paint and light, no gloss and no mirrors. So late because every place that paints a second time costs the 16 pixels at a time
    vec3 amb=base*ind,dir=base*sun*SUN_COL,mirror=vec3(0.),v=-d;float lightness=clamp(lum(ind)*2.6,0.,1.);int lv=0;
    if(tower){
        vec2 w=vec2(dot(uPos,normalize(cross(vec3(0.,1.,0.),n+1e-4))),uPos.y)/vec2(2.6,3.0),f=abs(fract(w)-.5);vec2 id=floor(w);float e=max(fwidth(w.x),fwidth(w.y)),g=abs(n.y)>.5||m==10?0.:smoothstep(.34+e,.34-e,max(f.x,f.y*1.12))*(m==3?step(.5,fract(id.x*.5+.25)):1.);
        float rail=smoothstep(.06+e,.06,abs(fract(w.y)-.20))*step(.01,g);base=mix(base*.62,vec3(.45),rail*.5);g*=1.-rail;
        amb=mix(base*(ambient(n)+max(dot(n,SUN),0.)*SUN_COL),vec3(.045,.054,.0675)+step(mix(.55,.92,DAY),h21(id))*vec3(.6,.42,.22)*mix(1.6,.6,DAY),g);mirror=vec3(.33*g);dir=vec3(0.);
    }else if(m==17){
        bool shop=uTint.r>.9&&uTint.b<.95,room=uTint.r>.9&&abs(n.y)<.05&&uMore.z<16;vec3 in_=room?inside(uPos,n,d):vec3(.018,.02,.024);float fr=.05+.95*p5(1.-max(dot(n,v),0.));      // the room first, while little else is kept
        ivec2 q=ivec2(gl_FragCoord.xy);float T=kind==2?.74:shop?.86*(1.-smoothstep(36.,43.,dist)):0.;T*=1.-fr*.75;lv=int(T*8.+.5);bool post=uMore.z>0;
        if(lv>0&&((q.x+q.y)&1)==1&&(post||lv>2))discard;                  // the other half of the pixels shows what is behind; pane.fsh puts them together
        T=float(lv)/8.;
        amb=in_*(room?mix(1.25,.75,DAY):lightness)*(1.-T);mirror=vec3((fr*.9+.03)*(.35+.65*lightness));dir=post?vec3(0.):SUN_COL*ggx(n,v,SUN,.10)*.8;      // the sun in it is added by light.fsh, which knows the shadows
    }else if(!people){
        float rough=ROUGH[min(m,16)],fr=.04+.55*(1.-rough)*p5(1.-max(dot(n,v),0.));bool car=kind==2&&uTint.a>.5&&m==0;if(car)rough=.30;if(rim>0.)rough=mix(.8,.28,rim);
        vec3 f0=METAL[min(m,16)]>0?base*.35:vec3(1.);
        mirror=(f0*(1.-rough)*(METAL[min(m,16)]>0?.6:fr*1.6)+base*rim*.55)*lightness;
        if(uMore.z<16||car)dir+=SUN_COL*ggx(n,v,SUN,max(rough,n.y>.9&&!car?.46:.2))*.9;
    }else dir+=SUN_COL*ggx(n,v,SUN,.6)*.5;
    if(!people){if(uMore.z<16)amb+=around(reflect(d,n))*mirror;else amb+=SKYLIT*mirror;}      // more than 15: the light picture
    if(lv>0&&uMore.z>0)return vec4(enc(amb+dir),float(lv)/255.);
    vec3 c=amb+dir;
    if(uMore.z==0){float h=1.-exp(-max(dist-6.,0.)*.0016);c=mix(c,skyBase(vec3(d.x,max(d.y,.02),d.z))*.92,h);}
    return result(c,clamp(lum(amb)/max(lum(c),1e-4),0.,1.));
}
#endif
