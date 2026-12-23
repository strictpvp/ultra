// Distance to the body: square limbs swept along arcs. Everything in skin pixels around the feet.
layout(location=9) flat in vec4 bA[8];      // origin, bend x
layout(location=17) flat in vec4 bQ[8];     // rotation (w >= 0), bend z
layout(location=25) flat in vec4 bE[4];     // second bend, twist (two pieces each)
layout(location=29) flat in vec4 gO;          // gun: grip, kind (0 long, 1 pistol, 2 none)
layout(location=30) flat in vec4 gQ;
const float LL0[8]=float[8](2.,8.,4.,4.,1.,1.,0.,0.);const float LA0[8]=float[8](8.,0.,4.4,4.4,3.4,3.4,4.4,4.4);
const float LL1[8]=float[8](2.,0.,3.6,3.6,.4,.4,1.1,1.1);const float LA1[8]=float[8](0.,0.,0.,0.,0.,0.,2.,2.);const float LL2[8]=float[8](0.,0.,0.,0.,0.,0.,.7,.7);
const float FULL[8]=float[8](12.,8.,12.,12.,4.8,4.8,8.2,8.2);
const float ROUND=.32;
vec3 qrot(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
vec2 halfs(int i){return i==0?vec2(4.,2.):i==1?vec2(4.):i<4&&slim?vec2(1.5,2.):vec2(2.);}
float best;vec3 bm;                         // box coordinates of the nearest section: across, along, through
void sect(int i,float n,float b,float s,vec2 e,float tw){
    vec2 q=e*n+vec2(-e.y,e.x)*b;
    float a=tw*clamp(s/FULL[i],0.,1.);q=vec2(cos(a)*q.x-sin(a)*q.y,sin(a)*q.x+cos(a)*q.y);
    vec2 h=halfs(i);float L=FULL[i]*.5;
    vec3 d=abs(vec3(q.x,s-L,q.y))-vec3(h.x,L,h.y)+ROUND;
    float v=length(max(d,0.))+min(max(d.x,max(d.y,d.z)),0.)-ROUND;
    if(v<best){best=v;bm=vec3(q.x,s,q.y);}
}
float piece(int i,vec3 p){                  // p relative to the feet; leaves bm
    vec4 Q=vec4(bQ[i].xyz,sqrt(max(0.,1.-dot(bQ[i].xyz,bQ[i].xyz))));
    vec3 q=qrot(vec4(-Q.xyz,Q.w),p-bA[i].xyz);best=1e9;
    vec2 t=vec2(bA[i].w,bQ[i].w);float h=length(t);vec2 e=h>1e-4?t/h:vec2(0.,1.);
    vec4 E=bE[i/2];float t2=i%2==0?E.x:E.z,tw=i%2==0?E.y:E.w;
    float n=dot(q.xz,e),b=dot(q.xz,vec2(-e.y,e.x)),y=q.y;
    if(LA0[i]==0.||h<.002&&abs(t2)<.002){sect(i,n,b,y,e,tw);return best;}
    float l=LL0[i],A=LA0[i],s0=l;
    if(y<l||h<.002)sect(i,n,b,min(y,h<.002?l+A:l),e,tw);
    if(h>=.002){
        float R=A/h;vec2 v=vec2(R-n,y-l);float w=atan(v.y,v.x);
        if(w>0.&&w<h)sect(i,R-length(v),b,l+w*R,e,tw);
        v=vec2(n-R*(1.-cos(h)),y-l-R*sin(h));n=cos(h)*v.x-sin(h)*v.y;y=sin(h)*v.x+cos(h)*v.y;
    }else y-=l+A;
    s0+=A;
    if(LA1[i]==0.){if(y>0.)sect(i,n,b,s0+y,e,tw);return best;}
    l=LL1[i];if(y>0.&&y<l)sect(i,n,b,s0+y,e,tw);
    // second bend, in the same plane
    float g=t2*(e.y<0.?-1.:1.);A=LA1[i];
    if(abs(g)<.002){if(y>=l)sect(i,n,b,s0+y,e,tw);return best;}
    float k=sign(g),R=A/abs(g);n*=k;vec2 v=vec2(R-n,y-l);float w=atan(v.y,v.x);g=abs(g);
    if(w>0.&&w<g)sect(i,k*(R-length(v)),b,s0+l+w*R,e,tw);
    v=vec2(n-R*(1.-cos(g)),y-l-R*sin(g));n=cos(g)*v.x-sin(g)*v.y;y=sin(g)*v.x+cos(g)*v.y;
    if(y>0.)sect(i,k*n,b,s0+l+A+y,e,tw);
    return best;
}
int who;vec3 where_;bool noHead=false;
bool near_[8]=bool[8](true,true,true,true,true,true,true,true);
const float MID[8]=float[8](6.,4.,6.,6.,2.4,2.4,4.,4.);const float BALL[8]=float[8](9.4,8.,9.9,9.9,6.4,6.4,8.6,8.6);
vec2 span(vec3 o,vec3 d){                   // stretch of a ray that can meet the body; pieces it misses are switched off
    vec2 s=vec2(1e9,-1e9);
    for(int i=0;i<8;i++){
        if(i==1&&noHead){near_[i]=false;continue;}
        vec4 Q=vec4(bQ[i].xyz,sqrt(max(0.,1.-dot(bQ[i].xyz,bQ[i].xyz))));vec3 c=o-bA[i].xyz-qrot(Q,vec3(0.,MID[i],0.));
        float b=dot(c,d),q=b*b-dot(c,c)+BALL[i]*BALL[i];near_[i]=q>0.;if(q>0.){q=sqrt(q);near_[i]=q-b>0.;if(near_[i])s=vec2(min(s.x,-b-q),max(s.y,q-b));}
    }
    return s;
}
void whole(){for(int i=0;i<8;i++)near_[i]=true;}
float body(vec3 p,float lim){               // nearest piece; far pieces are skipped by their bounding ball
    float d=lim;who=-1;
    for(int i=0;i<8;i++){
        if(!near_[i]||length(p-bA[i].xyz)-FULL[i]-(i==1?6.:4.7)>d)continue;
        float v=piece(i,p);if(v<d){d=v;who=i;where_=bm;}
    }
    return d;
}
float bodySoft(vec3 p,vec3 l,float k){      // light that gets past the body, p in pixels
    vec2 e=span(p,l);if(e.x>e.y){whole();return 1.;}
    float t=max(1.2,e.x-6.),r=1.;
    for(int i=0;i<10;i++){float d=body(p+l*t,9.);r=min(r,k*d/t+.0);if(r<.01)break;t+=clamp(d,.9,7.);if(t>min(46.,e.y+8.))break;}
    whole();return smoothstep(0.,1.,r);
}
// --- skin
const ivec2 BASE[8]=ivec2[8](ivec2(16,16),ivec2(0,0),ivec2(32,48),ivec2(40,16),ivec2(16,48),ivec2(0,16),ivec2(16,48),ivec2(0,16));
const ivec2 OVER[8]=ivec2[8](ivec2(16,32),ivec2(32,0),ivec2(48,48),ivec2(40,32),ivec2(0,48),ivec2(0,32),ivec2(0,48),ivec2(0,32));
vec2 skinUv(int i,vec3 m,bool over,float grow){
    vec2 h=halfs(i);float x=m.x,z,t,H=i==1?8.:12.;
    if(i<2){z=m.z;t=H-m.y;}else{z=-m.z;t=i<4?m.y:i<6?m.y-1.:m.y+3.8;}
    vec3 k=vec3(abs(x)-h.x,abs(t-H*.5)-H*.5,abs(z)-h.y);
    float W=2.*h.x,D=2.*h.y,e=.002;vec2 uv;
    x=clamp(x,-h.x+e,h.x-e);z=clamp(z,-h.y+e,h.y-e);t=clamp(t,e,H-e);
    bool cap=(i<4||(i>5&&t>6.)||(i<6&&i>3&&t<6.))&&k.y>max(k.x,k.z);
    if(cap)uv=t<H*.5?vec2(D+x+h.x,z+h.y):vec2(D+W+x+h.x,z+h.y);
    else if(k.z>k.x)uv=z>0.?vec2(D+x+h.x,D+t):vec2(2.*D+W+h.x-x,D+t);
    else uv=x<0.?vec2(z+h.y,D+t):vec2(D+W+h.y-z,D+t);
    return uv+vec2(over?OVER[i]:BASE[i]);
}

// --- guns, in pixels: grip at the origin, muzzle towards +z
const int GB0=17,GB1=9;
const vec3 GA[26]=vec3[26](vec3(0.00,1.86,1.10),vec3(0.00,1.02,0.90),vec3(0.00,1.62,5.75),vec3(0.00,1.62,8.40),vec3(0.00,1.62,10.00),vec3(0.00,-1.10,-0.22),vec3(0.00,-0.30,2.95),vec3(0.00,-1.95,3.32),vec3(0.00,2.42,2.70),vec3(0.00,1.60,-2.70),vec3(0.00,1.20,-4.55),vec3(0.00,1.02,-5.85),vec3(0.00,3.22,1.10),vec3(0.00,2.68,1.10),vec3(0.00,0.52,5.90),vec3(0.00,0.28,1.35),vec3(0.00,0.62,2.12),vec3(0.00,1.22,0.78),vec3(0.00,0.72,0.62),vec3(0.00,-0.85,-0.42),vec3(0.00,-1.96,-0.66),vec3(0.00,0.06,0.75),vec3(0.00,0.32,1.27),vec3(0.00,1.24,2.70),vec3(0.00,1.60,-0.95),vec3(0.00,1.60,2.45));
const vec3 GH[26]=vec3[26](vec3(0.44,0.44,3.10),vec3(0.38,0.52,1.90),vec3(0.50,0.52,1.75),vec3(0.17,0.17,1.50),vec3(0.30,0.30,0.62),vec3(0.35,1.20,0.50),vec3(0.29,1.00,0.62),vec3(0.29,0.92,0.60),vec3(0.23,0.13,4.40),vec3(0.22,0.22,1.30),vec3(0.32,0.80,1.15),vec3(0.37,1.22,0.22),vec3(0.47,0.47,0.80),vec3(0.27,0.24,0.50),vec3(0.25,0.78,0.30),vec3(0.10,0.08,0.80),vec3(0.10,0.34,0.08),vec3(0.33,0.31,1.92),vec3(0.29,0.26,1.66),vec3(0.31,1.05,0.52),vec3(0.34,0.11,0.58),vec3(0.09,0.07,0.56),vec3(0.09,0.28,0.07),vec3(0.15,0.15,0.10),vec3(0.20,0.10,0.10),vec3(0.06,0.10,0.10));
const float GT[26]=float[26](0.00,0.00,0.00,0.00,0.00,-0.28,0.08,0.26,0.00,0.00,0.00,0.00,0.00,0.00,-0.10,0.00,0.00,0.00,0.00,-0.20,-0.20,0.00,0.00,0.00,0.00,0.00);
const int GK[26]=int[26](0,2,4,1,1,6,2,2,0,1,4,6,9,0,2,0,0,0,2,6,2,2,2,1,0,0);            // round | material<<1: steel, black plastic, sand, rubber, sight
int gPart;vec3 gLoc;                          // the piece that is nearest, the place in it
float gunAt(vec3 p){                          // p relative to the feet, pixels
    vec3 q=qrot(vec4(-gQ.xyz,gQ.w),p-gO.xyz);bool big=gO.w<.5;vec3 w=abs(q-(big?vec3(0.,.5,2.3):vec3(0.,-.2,.8)))-(big?vec3(.55,3.5,8.45):vec3(.4,2.05,2.1));float d=length(max(w,0.));if(d>.5)return d;
    d=1e9;for(int i=big?0:GB0;i<(big?GB0:GB0+GB1);i++){
        vec3 e=q-GA[i],h=GH[i];float a=GT[i],v;if(a!=0.){float c=cos(a),s=sin(a);e.yz=vec2(c*e.y-s*e.z,s*e.y+c*e.z);}
        if((GK[i]&1)==1){vec2 k=vec2(length(e.xy)-h.x,abs(e.z)-h.z);v=length(max(k,0.))+min(max(k.x,k.y),0.);}
        else{vec3 k=abs(e)-h+.09;v=length(max(k,0.))+min(max(k.x,max(k.y,k.z)),0.)-.09;}
        if(v<d){d=v;gPart=i;gLoc=e;}}
    return d;
}
