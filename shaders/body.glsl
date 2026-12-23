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
vec3 bm;                                    // box coordinates of the nearest section: across, along, through
vec4 back(int i){return vec4(-bQ[i].xyz,sqrt(max(0.,1.-dot(bQ[i].xyz,bQ[i].xyz))));}
// One piece at a time: load() works out everything that is the same for the whole ray, near() is the distance in its frame.
int pi_;vec2 pe,ph;float ph_,pl_,pa_,pr_,pc_,ps_,pl2,pa2,pg_,pk_,pr2,pc2,ps2,ptw,pf_;bool pb1,pb2;
void load(int i){
    vec2 t=vec2(bA[i].w,bQ[i].w);ph_=length(t);pe=ph_>1e-4?t/ph_:vec2(0.,1.);vec4 E=bE[i/2];float t2=i%2==0?E.x:E.z;ptw=i%2==0?E.y:E.w;
    pi_=i;ph=halfs(i);pf_=FULL[i];pl_=LL0[i];pa_=LA0[i];pb1=pa_>0.&&ph_>=.002;pr_=pa_/max(ph_,.002);pc_=cos(ph_);ps_=sin(ph_);
    pl2=LL1[i];pa2=LA1[i];pg_=t2*(pe.y<0.?-1.:1.);pk_=pg_<0.?-1.:1.;pg_=abs(pg_);pb2=pa2>0.&&pg_>=.002;pr2=pa2/max(pg_,.002);pc2=cos(pg_);ps2=sin(pg_);
}
float cm_,cn_,cs_;
void cand(float n,float s){float m=abs(n)+max(0.,max(-s,s-pf_));if(m<cm_){cm_=m;cn_=n;cs_=s;}}      // the sections differ only in these two: the one closest to the middle line counts
float near(vec3 q){
    float n=dot(q.xz,pe),b=dot(q.xz,vec2(-pe.y,pe.x)),y=q.y;
    if(!pb1&&!pb2){cn_=n;cs_=y;}
    else{
        cm_=1e9;float s0=pl_;
        if(pb1){
            if(y<pl_)cand(n,y);vec2 v=vec2(pr_-n,y-pl_);float w=atan(v.y,v.x);if(w>0.&&w<ph_)cand(pr_-length(v),pl_+w*pr_);
            v=vec2(n-pr_*(1.-pc_),y-pl_-pr_*ps_);n=pc_*v.x-ps_*v.y;y=ps_*v.x+pc_*v.y;
        }else{y-=pl_+pa_;if(y<=0.)cand(n,pl_+pa_+y);}
        s0+=pa_;
        if(!pb2){if(y>0.)cand(n,s0+y);}
        else{
            if(y>0.&&y<pl2)cand(n,s0+y);n*=pk_;vec2 v=vec2(pr2-n,y-pl2);float w=atan(v.y,v.x);if(w>0.&&w<pg_)cand(pk_*(pr2-length(v)),s0+pl2+w*pr2);
            v=vec2(n-pr2*(1.-pc2),y-pl2-pr2*ps2);n=pc2*v.x-ps2*v.y;y=ps2*v.x+pc2*v.y;if(y>0.)cand(pk_*n,s0+pl2+pa2+y);
        }
        if(cm_>1e8){cn_=n;cs_=s0+y;}
    }
    vec2 u=pe*cn_+vec2(-pe.y,pe.x)*b;if(abs(ptw)>.002){float a=ptw*clamp(cs_/pf_,0.,1.),c=cos(a),g=sin(a);u=vec2(c*u.x-g*u.y,g*u.x+c*u.y);}
    float L=pf_*.5;vec3 d=abs(vec3(u.x,cs_-L,u.y))-vec3(ph.x,L,ph.y)+ROUND;bm=vec3(u.x,cs_,u.y);
    return length(max(d,0.))+min(max(d.x,max(d.y,d.z)),0.)-ROUND;
}
int who;vec3 where_;bool noHead=false;int mask_=255;      // mask_: pieces that count at all
const float MID[8]=float[8](6.,4.,6.,6.,2.4,2.4,4.,4.);const float BALL[8]=float[8](9.4,8.,9.9,9.9,6.4,6.4,8.6,8.6);
vec2 ballAt(int i,vec3 o,vec3 d,float more,float wide){      // stretch of a ray in the ball round a piece, x>y when it passes by; the ball grows by more and, for a bundle of rays, with the way
    vec3 c=o-bA[i].xyz-qrot(vec4(bQ[i].xyz,sqrt(max(0.,1.-dot(bQ[i].xyz,bQ[i].xyz)))),vec3(0.,MID[i],0.));float b=dot(c,d),R=BALL[i]+more+wide*(max(-b,0.)+BALL[i]),q=b*b-dot(c,c)+R*R;
    if(q<=0.)return vec2(1.,-1.);q=sqrt(q);return vec2(max(-b-q,0.),q-b);
}
bool on_(int i){return (mask_>>i&1)>0&&!(i==1&&noHead);}
float body(vec3 p,float lim){               // nearest piece; far pieces are skipped by their bounding ball
    float d=lim;who=-1;
    for(int i=0;i<8;i++){
        if(!on_(i)||length(p-bA[i].xyz)-FULL[i]-(i==1?6.:4.7)>d)continue;
        load(i);float v=near(qrot(back(i),p-bA[i].xyz));if(v<d){d=v;who=i;where_=bm;}
    }
    return d;
}
float bodySoft(vec3 p,vec3 l,float k){      // light that gets past the body, p in pixels
    float r=1.;
    for(int i=0;i<8;i++){
        if(!on_(i))continue;vec2 e=ballAt(i,p,l,1.5,0.);float t=max(1.2,e.x-1.);if(t>e.y||t>46.)continue;
        load(i);vec4 Q=back(i);vec3 o=qrot(Q,p-bA[i].xyz),d=qrot(Q,l);
        for(int j=0;j<9;j++){float v=near(o+d*t);r=min(r,k*v/t);if(r<.01)return 0.;t+=clamp(v,.9,7.);if(t>e.y)break;}
    }
    return smoothstep(0.,1.,r);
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
const vec3 GH[26]=vec3[26](vec3(0.44,0.44,3.10),vec3(0.38,0.52,1.90),vec3(0.50,0.52,1.75),vec3(0.17,0.17,1.50),vec3(0.30,0.30,0.62),vec3(0.35,1.20,0.50),vec3(0.29,1.00,0.62),vec3(0.29,0.92,0.60),vec3(0.23,0.13,4.40),vec3(0.22,0.22,1.30),vec3(0.32,0.80,1.15),vec3(0.37,1.22,0.22),vec3(0.57,0.57,0.80),vec3(0.27,0.24,0.50),vec3(0.25,0.78,0.30),vec3(0.10,0.08,0.80),vec3(0.10,0.34,0.08),vec3(0.33,0.31,1.92),vec3(0.29,0.26,1.66),vec3(0.31,1.05,0.52),vec3(0.34,0.11,0.58),vec3(0.09,0.07,0.56),vec3(0.09,0.28,0.07),vec3(0.15,0.15,0.10),vec3(0.20,0.10,0.10),vec3(0.06,0.10,0.10));
const float GT[26]=float[26](0.00,0.00,0.00,0.00,0.00,-0.28,0.08,0.26,0.00,0.00,0.00,0.00,0.00,0.00,-0.10,0.00,0.00,0.00,0.00,-0.20,-0.20,0.00,0.00,0.00,0.00,0.00);
const int GK[26]=int[26](0,2,4,1,1,6,2,2,0,1,4,6,9,0,2,0,0,0,2,6,2,2,2,1,0,0);            // round | material<<1: steel, black plastic, sand, rubber, sight
const float LENS=.485;                         // the sight is a tube with this free radius
int gPart;vec3 gLoc;                          // the piece that is nearest, the place in it
float gunPiece(int i,vec3 e){               // e from the middle of the piece, in its frame
    vec3 h=GH[i];float v;
    if((GK[i]&1)==1){vec2 k=vec2(length(e.xy)-h.x,abs(e.z)-h.z);v=length(max(k,0.))+min(max(k.x,k.y),0.);if(i==12)v=max(v,LENS-length(e.xy));}
    else{vec3 k=abs(e)-h+.09;v=length(max(k,0.))+min(max(k.x,max(k.y,k.z)),0.)-.09;}
    return v;
}
vec3 lean(int i,vec3 e){float a=GT[i];if(a!=0.){float c=cos(a),s=sin(a);e.yz=vec2(c*e.y-s*e.z,s*e.y+c*e.z);}return e;}
vec2 slab(vec3 o,vec3 k,vec3 h){vec3 a=-o*k,b=abs(k)*h,n=a-b,f=a+b;return vec2(max(n.x,max(n.y,n.z)),min(f.x,min(f.y,f.z)));}
float gunRay(vec3 o,vec3 d,float far){      // first place on the gun: only the pieces whose box the ray crosses are looked at
    vec4 Q=vec4(-gQ.xyz,gQ.w);o=qrot(Q,o-gO.xyz);d=qrot(Q,d);d=mix(d,vec3(1e-6),lessThan(abs(d),vec3(1e-6)));bool big=gO.w<.5;vec2 s=slab(o-(big?vec3(0.,.5,2.3):vec3(0.,-.2,.8)),1./d,(big?vec3(.6,3.5,8.45):vec3(.4,2.05,2.1))+.05);
    if(s.x>s.y||s.y<0.||s.x>far)return -1.;
    float r=far;bool hit=false;
    for(int i=big?0:GB0;i<(big?GB0:GB0+GB1);i++){
        vec3 e=lean(i,o-GA[i]),k=lean(i,d);k=mix(k,vec3(1e-6),lessThan(abs(k),vec3(1e-6)));vec2 w=slab(e,1./k,GH[i]+.012);float t=max(w.x,0.),z=min(w.y,r);if(t>=z)continue;
        for(int j=0;j<24;j++){float v=gunPiece(i,e+k*t);if(v<.012){r=t;hit=true;break;}t+=v;if(t>z)break;}
    }
    return hit?r:-1.;
}
float gunAt(vec3 p){                          // p relative to the feet, pixels
    vec3 q=qrot(vec4(-gQ.xyz,gQ.w),p-gO.xyz);bool big=gO.w<.5;vec3 w=abs(q-(big?vec3(0.,.5,2.3):vec3(0.,-.2,.8)))-(big?vec3(.6,3.5,8.45):vec3(.4,2.05,2.1));float d=length(max(w,0.));if(d>.5)return d;
    d=1e9;for(int i=big?0:GB0;i<(big?GB0:GB0+GB1);i++){
        vec3 e=lean(i,q-GA[i]);float v=gunPiece(i,e);
        if(v<d){d=v;gPart=i;gLoc=e;}}
    return d;
}
