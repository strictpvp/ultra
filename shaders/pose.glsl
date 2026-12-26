// Picks and blends the motions, then builds the frames of the eight body pieces. Same formulas as rig/rig.py.
//CLIPS
const int PX_=0,PY_=1,PZ_=2,PR=3,CH=6,HE=9,LS=12,LA=14,LE=17,RS=18,RA=20,RE=23,LL=24,LK=27,LF=28,RL=29,RK=32,RF=33,GP=34,GR=37;
float P[40],Q[40],R[40];
void clip(int c,float u,bool loops){
    float x=loops?fract(u)*float(FRAMES[c]):clamp(u,0.,1.)*float(FRAMES[c]-1);int i=int(x);float f=x-float(i);
    int a=FIRST[c]+min(i,FRAMES[c]-1),b=FIRST[c]+(loops?(i+1)%FRAMES[c]:min(i+1,FRAMES[c]-1));
    for(int k=0;k<40;k++){
        vec2 p=round(texelFetch(AnimSampler,ivec2(k,a),0).rg*255.),q=round(texelFetch(AnimSampler,ivec2(k,b),0).rg*255.);
        Q[k]=mix(p.x*256.+p.y,q.x*256.+q.y,f)/65535.*24.-12.;
    }
}
void add(float w){for(int k=0;k<40;k++)P[k]+=w*Q[k];}
void blend(float w){for(int k=0;k<40;k++)P[k]=mix(P[k],Q[k],w);}
vec3 three(int i){return vec3(P[i],P[i+1],P[i+2]);}
const vec4 FLIP=vec4(1.,0.,0.,0.);
vec4 look(vec4 q){return q.w<0.?-q:q;}
void place(int i,vec3 o,vec4 q,vec2 t,float t2,float tw){q=look(q);bA[i]=vec4(o,t.x);bQ[i]=vec4(q.xyz,t.y);if(i%2==0){bE[i/2].xy=vec2(t2,tw);}else{bE[i/2].zw=vec2(t2,tw);}}
float ease(float x){x=clamp(x,0.,1.);return x*x*(3.-2.*x);}
// Whole-body motions the game asks for: clip, ticks, 1 = goes round, 2 = backwards
// 17 swims, 18 floats; 9 thrown on the back, 14 forwards, 15 stiff; 11 gets up from the back, 16 from the belly; 13 rolls; 19 climbs a ledge; 20 on a bicycle, the feet go with the step phase, 21 on a scooter, 22 beside or behind a driver, 23 behind somebody on two wheels
float pedal;
const int SC[24]=int[24](0,14,15,16,17,18,19,20,21,22,23,24,14,36,37,38,39,41,42,44,BIKE_,BOARD_,RIDER_,PILLION_);const float ST[24]=float[24](1.,22.,60.,60.,44.,40.,64.,26.,10.,34.,70.,30.,16.,19.,34.,34.,34.,31.,62.,25.,1.,70.,90.,60.);const int SM[24]=int[24](0,0,1,1,0,0,0,0,0,0,1,0,2,0,0,0,0,1,1,0,1,1,1,1);
void state(int id,float t){if(id==1&&t>=ST[1])clip(13,(t-ST[1])/90.,true);else if(id==20)clip(SC[20],pedal,true);else clip(SC[id],SM[id]==2?1.-t/ST[id]:t/ST[id],SM[id]==1);if(id==13&&Q[PR+1]>3.1416)Q[PR+1]-=6.2832;}
void arms(float w){                          // Q holds a weapon pose: arms and gun come from it, the chest turns with it and the head stays with the view
    for(int k=LS;k<LL;k++)P[k]=mix(P[k],Q[k],w);for(int k=GP;k<40;k++)P[k]=Q[k];
    P[CH+2]=mix(P[CH+2],Q[CH+2]-P[PR+2],w);P[HE+2]=mix(P[HE+2],Q[HE+2]-Q[CH+2]*.92,w);P[HE]=mix(P[HE],Q[HE],w);P[HE+1]=mix(P[HE+1],Q[HE+1],w);P[CH]*=1.-w*.6;P[CH+1]*=1.-w*.5;
}
//GUNSV
int gunKind;                                 // 0 to 3 long, 4 to 6 short, 8 none
int gunIn(ivec3 w,int place){return place==0?(w.x>>4)&3:place==1?4+(w.x>>6):8;}
float slide(int id,float shot){               // how far the pump, the bolt or the slide is back, 0 to 1
    if(shot<0.||id>6)return 0.;return id==2?sin(3.14159*clamp((shot-3.)/9.,0.,1.)):id==3?sin(3.14159*clamp((shot-6.)/15.,0.,1.)):shot<5.?exp(-shot*.8):0.;
}
void pose(vec3 move,vec3 lean,vec3 fly,ivec2 act,ivec2 land,vec2 view,ivec3 what,ivec3 weapon,vec3 hold,float shot){
    if(what.x==11&&what.z>13)what.x=16;
    // move: heading, phase, speed m/s; lean: forward, side, crouch; fly: air, rise 0..1, skid; act/land: id, tick; view: yaw, pitch of the look relative to the body
    // what: motion, since, motion before; weapon: now | before<<2, since, reload since; hold: aim, armed; shot: ticks since the last shot
    float ticks=GameTime*24000.,s=move.z,ph=move.y,cr=clamp(lean.z,0.,1.),air=clamp(fly.x,0.,1.);
    for(int k=0;k<40;k++)P[k]=0.;pedal=ph;
    float go=ease(s/1.25),a=clamp((s-1.5)/2.2,0.,1.),b=clamp((s-3.7)/2.6,0.,1.),st=1.-cr;
    if(st>.002){
        if(go<.998){clip(0,ticks/84.,true);add(st*(1.-go));}
        if(go>.002){
            if(a<1.){clip(1,ph,true);add(st*go*(1.-a));}
            if(a>0.&&b<1.){clip(2,ph,true);add(st*go*a*(1.-b));}
            if(b>0.){clip(3,ph,true);add(st*go*b);}
        }
    }
    if(cr>.002){float g=ease(s/.7);if(g<1.){clip(4,ticks/70.,true);add(cr*(1.-g));}if(g>0.){clip(5,ph,true);add(cr*g);}}
    float sk=ease(fly.z)*(1.-air);if(sk>.002){clip(12,ticks/14.,true);blend(sk*.9);}
    float la=mod(ticks-float(land.y)+4.,256.)-4.;
    if(la>=0.&&la<13.){float w=clamp(float(land.x)/9.,.15,1.)*(1.-ease((la-5.)/8.))*(1.-.62*go);clip(7,la/13.,false);blend(w);}
    if(air>.002){clip(6,fly.y,false);blend(ease(air));}
    float aa=mod(ticks-float(act.y)+4.,256.)-4.;
    if(act.x>0&&act.x<5){
        float n=TIME[act.x-1];
        if(aa>=0.&&aa<n+7.){
            clip(7+act.x,aa/n,false);
            float w=ease((aa+.4)/1.4)*(1.-ease((aa-n)/7.)),l=w*(1.-.85*go);
            for(int k=0;k<40;k++)P[k]=mix(P[k],Q[k],k<6||k>=24&&k<34?l:w);
        }
    }
    // --- weapon: put the old one away, take the new one out, then low, aimed or reloading
    bool roll=what.x==13;float free_=what.x>0&&!roll?0.:1.,aim=clamp(hold.x,0.,1.);int now_=weapon.x&3,was=(weapon.x>>2)&3,id=gunIn(weapon,now_);gunKind=8;float sw=weapon.y>0?max(mod(ticks-float(weapon.y)+4.,256.)-4.,0.):99.;
    float kick=shot>=0.&&shot<6.?exp(-shot*(id==2||id==3?.5:.9))*GUNK[min(id,6)]:0.;
    if(free_>0.){
        if(sw<6.&&was<2){clip(was==0?28:32,0.,false);arms(1.);clip(was==0?30:34,0.,false);float k=ease(sw/6.);for(int j=LS;j<40;j++)if(j<LL||j>=GP)P[j]=mix(P[j],Q[j],k);gunKind=gunIn(weapon,was);}
        else if(now_<2){
            int lo=now_==0?28:32;clip(lo,0.,false);float run=roll?0.:smoothstep(4.2,6.,s)*(1.-aim);arms(1.-.25*run);gunKind=id;
            if(sw<14.){clip(lo+2,0.,false);float k=1.-ease((sw-6.)/8.);for(int j=LS;j<40;j++)if(j<LL||j>=GP)P[j]=mix(P[j],Q[j],k);}
            float re=weapon.z>0?mod(ticks-float(weapon.z)+4.,256.)-4.:-1.,L=GUNL[id];
            if(re>=0.&&re<L){clip(lo+3,re/L,false);float k=ease(re/4.)*(1.-ease((re-L+5.)/5.));for(int j=LS;j<40;j++)if(j<LL||j>=GP)P[j]=mix(P[j],Q[j],k);aim*=1.-k;}
            if(aim>.002){clip(lo+1,0.,false);for(int j=LS;j<40;j++)if(j<LL||j>=GP)P[j]=mix(P[j],Q[j],aim);P[CH+2]=mix(P[CH+2],Q[CH+2]-P[PR+2],aim);P[HE+2]=mix(P[HE+2],-Q[CH+2]*.92,aim);P[HE]=mix(P[HE],Q[HE],aim);P[HE+1]=mix(P[HE+1],Q[HE+1],aim);}
            P[GP+2]-=kick*.8;P[GR+1]-=kick*.10;P[LA+1]-=kick*.05;P[RA+1]-=kick*.05;P[CH+1]-=kick*.03;
        }else if(sw<14.){float k=ease((sw-6.)/8.);clip(was==0?30:34,0.,false);for(int j=LS;j<LL;j++)P[j]=mix(Q[j],P[j],was<2?k:1.);}
    }
    P[PR+1]+=lean.x*.55*(1.-air)+max(lean.x-.3,0.)*1.5*air;P[CH+1]+=lean.x*.35;P[PR]-=lean.y*.6;P[CH]-=lean.y*.25;P[HE]+=lean.y*.45;
    // The head follows the view as far as a neck goes, the chest helps a little.
    float y=clamp(view.x,-1.35,1.35)*smoothstep(3.1,2.2,abs(view.x))*(1.-aim*free_)*(gunKind<8?.55:1.);
    P[CH+2]+=y*.18;if(gunKind<8)P[HE+2]+=y*.5;else P[HE+2]=mix(P[HE+2],y*.62-P[PR+2]*.5-P[CH+2]*.5,.75);P[HE+1]+=clamp(view.y,-.7,.8)*mix(.42,.30,aim);P[CH+1]+=clamp(view.y,-.9,.9)*aim*free_*.72;
    bool armed=gunKind<8;                    // in a roll the arms keep hold of the gun
    if(what.x>0||what.z>0){                  // motions that take the whole body
        float t=mod(ticks-float(what.y)+4.,256.)-4.;if(t<0.)t=t<-3.9?200.:0.;for(int k=0;k<40;k++)R[k]=P[k];
        if(what.x>0){if(what.z>0&&t<5.){state(what.z,200.);blend(1.);for(int k=0;k<40;k++)R[k]=P[k];}state(what.x,t);for(int k=0;k<40;k++)if(!(roll&&armed&&(k>=LS&&k<LL||k>=GP)))P[k]=mix(R[k],Q[k],ease((t+.3)/(what.x>18?3.:what.x>16?9.:what.x>12&&what.x<16||what.x==9?2.5:5.)));if(what.x==4||what.x==5||what.x==7){float e=ease((t-ST[what.x]+6.)/6.);for(int k=0;k<40;k++)P[k]=mix(P[k],R[k],e);}}
        else if(t<6.){state(what.z,200.);for(int k=0;k<40;k++)if(!(what.z==13&&armed&&(k>=LS&&k<LL||k>=GP)))P[k]=mix(Q[k],P[k],ease(t/6.));}
        if(what.x==1||what.x==2||what.x==3||what.x>16){P[HE+2]+=clamp(view.x,-1.2,1.2)*.8*smoothstep(3.1,2.2,abs(view.x));P[HE+1]+=clamp(view.y,-.6,.6)*.4;}
    }
    // --- frames
    vec4 qp=turn(three(PR));vec3 p=vec3(P[PX_],P[PY_]+12.,P[PZ_]);
    if(what.x==3||what.x>19){vec4 l=vec4(0.,0.,sin(lean.y*.5),cos(lean.y*.5));qp=qmul(l,qp);p=qrot(l,p);}      // leans with the bike
    vec3 c=three(CH);place(0,p,qp,c.xy,0.,c.z);
    vec4 qc=qmul(qp,turn(c));vec3 n=p+qrot(qp,arc(2.,8.,c.xy)+qrot(swing(c.xy),vec3(0.,2.,0.)));
    place(1,n,qmul(qc,turn(three(HE))),vec2(0.),0.,0.);
    gO=vec4(n+qrot(qc,three(GP)),float(gunKind)+.95*slide(gunKind,shot));gQ=look(qmul(qc,turn(three(GR))));
    vec4 fc=qmul(qc,FLIP),fp=qmul(qp,FLIP);
    for(int k=0;k<2;k++){
        float g=k==0?1.:-1.;int i=k==0?LS:RS;
        vec4 q=qmul(fc,turn(three(i+2)));vec3 sh=n+qrot(qc,vec3(g*(slim?5.5:6.),-2.+P[i],P[i+1]));
        place(2+k,sh-qrot(q,vec3(0.,2.,0.)),q,vec2(0.,-P[i+5]),0.,0.);
        i=k==0?LL:RL;vec3 t=three(i),o=p+qrot(qp,vec3(g*2.,1.,0.));
        place(4+k,o,fp,t.xy,0.,t.z);
        vec4 r=turn(t);place(6+k,o+qrot(fp,arc(1.,3.4,t.xy)+qrot(r,vec3(0.,.4,0.))),qmul(fp,r),vec2(0.,P[i+3]),P[i+4],0.);
    }
}
// First person: the weapon and both arms hang on the camera. E: the eye, D: where it looks, in body space, skin pixels.
vec4 axes(vec3 X,vec3 Y,vec3 Z){
    float t=X.x+Y.y+Z.z;if(t>0.){float s=sqrt(t+1.)*2.;return vec4(Y.z-Z.y,Z.x-X.z,X.y-Y.x,.25*s*s)/s;}
    if(X.x>Y.y&&X.x>Z.z){float s=sqrt(1.+X.x-Y.y-Z.z)*2.;return vec4(.25*s*s,Y.x+X.y,Z.x+X.z,Y.z-Z.y)/s;}
    if(Y.y>Z.z){float s=sqrt(1.+Y.y-X.x-Z.z)*2.;return vec4(Y.x+X.y,.25*s*s,Z.y+Y.z,Z.x-X.z)/s;}
    float s=sqrt(1.+Z.z-X.x-Y.y)*2.;return vec4(Z.x+X.z,Z.y+Y.z,.25*s*s,X.y-Y.x)/s;
}
void limb(int i,vec3 hand,vec3 from){vec3 d=normalize(hand-from);place(i,hand-d*11.,normalize(vec4(cross(vec3(0.,1.,0.),d),1.+d.y)),vec2(0.),0.,0.);}
void holdUp(vec3 E,vec3 D,float head,float speed,ivec3 weapon,float aim,float shot){
    int now_=weapon.x&3,id=gunIn(weapon,now_);if(now_>1)return;
    float ticks=GameTime*24000.,sw=weapon.y>0?max(mod(ticks-float(weapon.y)+4.,256.)-4.,0.):99.,re=weapon.z>0?mod(ticks-float(weapon.z)+4.,256.)-4.:-1.,L=GUNL[id];
    float up=ease((sw-3.)/9.),run=smoothstep(4.2,6.,speed)*(1.-aim)*(shot<0.?1.:smoothstep(9.,22.,shot)),load=re>=0.&&re<L?ease(re/6.)*(1.-ease((re-L+7.)/7.)):0.,kick=shot>=0.&&shot<6.?exp(-shot*(id==2||id==3?.5:.9))*GUNK[id]:0.;aim=clamp(aim,0.,1.)*(1.-load)*up;
    if(id==3&&aim>.72){gunKind=8;gO=vec4(0.,-99.,0.,8.);gQ=vec4(0.,0.,0.,1.);for(int i=2;i<4;i++)place(i,vec3(0.,-99.,0.),vec4(0.,0.,0.,1.),vec2(0.),0.,0.);return;}      // the eye is at the telescope: nothing but the picture in it
    float w=ticks*.42,b=min(speed,5.)*.05*(1.-aim*.85);
    vec3 X=vec3(cos(head),0.,sin(head)),Y=cross(D,X);                                         // left and up; from the heading, which there is when one looks straight up or down as well
    vec3 o=now_==0?mix(vec3(-3.7,-4.7,6.6),vec3(0.,-GUNY[id],5.2),aim):mix(vec3(-3.2,-3.9,9.),vec3(0.,-GUNY[id],9.6),aim);
    o+=vec3(sin(w)*b,-abs(cos(w))*b,0.)+vec3(0.,-9.*(1.-up)-1.4*load-1.2*run,-kick*.9)+vec3(1.2*load,0.,0.);
    float pitch=-.75*(1.-up)+.30*load+kick*.05-.18*run,roll=-.55*load,yaw=.55*run+.10*load+.035*(1.-aim);
    vec4 q=qmul(axes(X,Y,D),qmul(spin(yaw),qmul(vec4(-sin(pitch*.5),0.,0.,cos(pitch*.5)),vec4(0.,0.,sin(roll*.5),cos(roll*.5)))));
    vec3 g=E+X*o.x+Y*o.y+D*o.z;float sl=slide(id,shot);gunKind=id;gO=vec4(g,float(id)+.95*sl);gQ=look(q);
    vec3 r=g+qrot(q,vec3(-.2,-1.5,-.3)),l=g+qrot(q,now_==0?vec3(.3,.1,5.6-(id==2?GS[2]*sl:0.)):vec3(.9,-1.7,.1));
    if(load>0.){float u=clamp(re/L,0.,1.),k=smoothstep(.12,.28,u)*(1.-smoothstep(.72,.88,u)),dn=smoothstep(.28,.42,u)*(1.-smoothstep(.48,.62,u));l=mix(l,g+qrot(q,now_==0?vec3(.2,-3.2,3.4):vec3(.2,-2.8,-.1)),k)-Y*dn*7.;}
    limb(3,r,E-X*5.8-Y*9.5-D*2.);limb(2,l,E+X*4.6-Y*10.-D*1.);
}
