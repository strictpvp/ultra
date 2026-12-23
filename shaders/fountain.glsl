// The fountain: still water with rings, the curtain round the bowl, jets, drops. u: two numbers of the part, part, seed. The fourth number of the answer is how much of what is behind shows (0..1), below 0: nothing here.
const float WET=.36,LAND_R=1.97;                // height of the water, where the jets come down
vec4 fountain(vec3 p,vec3 n,vec3 d,float dist,vec4 u){
    float T=GameTime*1200.;int part=int(u.z+.5);vec3 lit=SKYLIT*.9+SUN_COL*.30;
    #define SKY_(v) mix(skyBase(v),vec3(dot(skyBase(v),vec3(.3,.55,.15))),.45)   // the mirror image is paler than the sky: the water has no blue of its own
    if(part==0){
        vec2 q=u.xy;float r=length(q),near=exp(-dist*.03);bool bowl=u.w>.6;vec2 g=vec2(0.),e=q/max(r,1e-3);float foam=0.;
        if(!bowl){                              // all twelve jets do the same, so only the nearest one has to be worked out
            const float K=.5235988;float a=atan(q.x,q.y),m=a-round(a/K)*K;vec2 c=vec2(sin(m),cos(m))*r-vec2(0.,LAND_R);float l=length(c),w=sin(l*26.-T*15.+n2(q*3.)*1.5)*exp(-l*2.6)*smoothstep(.0,.12,l);
            vec2 k=c/max(l,1e-3)*w;float s=sin(a-m),o=cos(a-m);g+=vec2(k.x*o+k.y*s,-k.x*s+k.y*o)*.34;
            float x=r-1.31;g+=e*sin(abs(x)*30.-T*17.+n2(q*5.))*exp(-abs(x)*3.2)*sign(x)*.26;
            foam=exp(-l*l*26.)+exp(-x*x*34.)*.95;
        }else{g+=e*sin(r*24.-T*14.)*.22;foam=smoothstep(.62,.30,r)*.8;}
        for(int i=0;i<3;i++){float w=5.*exp2(float(i)*.9),v=float(i)*2.1+.3;vec2 f=vec2(cos(v),sin(v));g+=f*cos(dot(q,f)*w+T*(2.6+float(i))+n2(q*w*.3+float(i)*5.)*5.)*.055;}
        g*=near;vec3 m=normalize(vec3(-g.x,1.,-g.y));float nv=max(dot(-d,m),.03),fr=.02+.98*p5(1.-nv);vec3 k=reflect(d,m);k.y=abs(k.y);
        // the ground of the basin, seen through the bent surface: small tiles and the net of light the waves throw on them
        vec3 t=refract(d,m,.75);float deep=bowl?.10:.30;vec2 b=q+t.xz/max(-t.y,.2)*deep,id=floor(b*9.),h=abs(fract(b*9.)-.5);float line=smoothstep(.40,.47,max(h.x,h.y))*near,z=h21(id);
        vec3 tile=bowl?vec3(.46,.45,.42):mix(mix(vec3(.25,.26,.24),vec3(.40,.40,.36),z),vec3(.17,.175,.165),line*.6);
        float c1=n2(b*5.+vec2(T*.7,-T*.5)),c2=n2(b*6.3-vec2(T*.6,T*.4)),net=pow(clamp(1.-abs(c1-c2)*3.4,0.,1.),4.)*near;
        vec3 body=tile*(SKYLIT*.75+SUN_COL*(.26+.75*net))*exp(-vec3(.55,.28,.34)*deep*2./max(-t.y,.35));
        vec3 c=mix(body,SKY_(k),fr);float s=max(dot(k,SUN),0.);c+=SUN_COL*(pow(s,260.)*2.6+pow(s,30.)*.05);
        float a1=n2(q*13.+vec2(T*1.7,-T*1.1)),a2=n2(q*29.-vec2(T*2.3,T*1.9));foam=clamp(foam*1.35*smoothstep(.25,.75,a1*.55+a2*.5+foam*.25),0.,1.);
        return vec4(mix(c,lit*.92,foam*.85),0.);
    }
    if(part==1){                                // threads that run down, wider holes further below
        float a=u.x,t=u.y,fall=t*2.2-T*1.9,x=a*9.;float s=n2(vec2(x*2.+n2(vec2(x*.6,fall*.7))*1.4,fall*.9)),f=n2(vec2(x*7.,fall*2.6)),k=s*.65+f*.35;
        if(k<mix(.05,.40,t*t))return vec4(0.,0.,0.,-1.);
        float bend=(n2(vec2(x*2.+.25,fall*.9))-s)*2.6;vec3 m=normalize(n+normalize(vec3(n.z,0.,-n.x)+1e-4)*bend);if(dot(m,d)>0.)m=reflect(m,d);
        float fr=.03+.97*p5(1.-max(dot(-d,m),.05));vec3 r=reflect(d,m);r.y=abs(r.y);float white=smoothstep(.42,.80,k+t*.22);
        vec3 c=SKY_(r)*(fr+.10)+lit*(.10+.62*white)+SUN_COL*pow(max(dot(r,SUN),0.),60.)*1.2;return vec4(c,(1.-white)*.72*(1.-fr));
    }
    if(part==2){                                // a rope of water that frays the longer it flies
        float t=u.y,x=u.x,s=u.w*40.,run=t*6.-T*5.,w=n2(vec2(run*1.3,s))-.5,wide=mix(.80,.98,t),k=n2(vec2(x*2.2+s,run*3.)),f=n2(vec2(x*5.+s,run*7.));x+=w*t*.7;
        if(abs(x)>wide*(.72+.4*k)||k*.6+f*.4<t*t*.50+abs(x)*.12)return vec4(0.,0.,0.,-1.);
        float white=clamp(.22+t*.75+f*.35-(1.-abs(x))*.25,0.,1.),edge=x*x;vec3 r=reflect(d,normalize(vec3(-d.x,.15+x*.5,-d.z)+vec3(d.z,0.,-d.x)*x*.9));r.y=abs(r.y);
        vec3 c=mix(SKY_(r)*(.25+.6*edge)+lit*.12,lit*.86,white)+SUN_COL*pow(max(dot(r,SUN),0.),40.)*1.3;return vec4(c,(1.-white)*.62*(1.-edge));
    }
    float r=dot(u.xy,u.xy);if(r>1.)return vec4(0.,0.,0.,-1.);
    vec3 r2=reflect(d,normalize(vec3(-d.x+d.z*u.x*.8,u.y*.7+.1,-d.z-d.x*u.x*.8)));r2.y=abs(r2.y);return vec4(mix(SKY_(r2)*.7,lit*.95,.55)+SUN_COL*smoothstep(.93,1.,dot(r2,SUN))*1.6,0.);
}
