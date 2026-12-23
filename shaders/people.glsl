// People on the street: a skinned box body. The bones of every motion are ready in the sheet; the colour of the item says which motion, since when, which skin.
#include <ultra:joint.glsl>
//PEOPLE
const float BL0[9]=float[9](2.,8.,4.,4.,1.,1.,0.,0.,9.);const float BA0[9]=float[9](8.,0.,4.4,4.4,3.4,3.4,4.4,4.4,0.);const float BL1[9]=float[9](2.,0.,3.6,3.6,.4,.4,1.1,1.1,0.);
const float BA1[9]=float[9](0.,0.,0.,0.,0.,0.,2.,2.,0.);const float BF[9]=float[9](12.,8.,12.,12.,4.8,4.8,8.2,8.2,9.);
struct Bone{vec3 o;vec4 q;vec2 t;float t2,tw;};
Bone bone(int f,int i){
    ivec2 at=sheet+BONES+ivec2(f%32*63+i*7,f/32);float v[10];vec3 c[7];for(int k=0;k<7;k++)c[k]=round(texelFetch(Sampler0,at+ivec2(k,0),0).rgb*255.);
    for(int k=0;k<10;k++){int a=k*2,b=a+1;v[k]=(c[a/3][a%3]*256.+c[b/3][b%3])/65535.*2.-1.;}
    vec3 q=vec3(v[3],v[4],v[5]);return Bone(vec3(v[0],v[1],v[2])*64.,vec4(q,sqrt(max(0.,1.-dot(q,q)))),vec2(v[6],v[7])*4.,v[8]*4.,v[9]*4.);
}
Bone mixBone(Bone a,Bone b,float k){vec4 q=dot(a.q,b.q)<0.?-b.q:b.q;return Bone(mix(a.o,b.o,k),normalize(mix(a.q,q,k)),mix(a.t,b.t,k),mix(a.t2,b.t2,k),mix(a.tw,b.tw,k));}
Bone frameOf(int c,float ticks,float since,int i){
    float n=float(NF[c]),x=NLOOP[c]==1?fract(ticks/NT[c])*n:clamp(since/NT[c],0.,1.)*(n-1.);int f=int(x),g=NLOOP[c]==1?(f+1)%NF[c]:min(f+1,NF[c]-1);
    return mixBone(bone(N0[c]+min(f,NF[c]-1),i),bone(N0[c]+g,i),x-floor(x));
}
bool person(int cls,int piece,vec3 v,ivec3 tint,vec3 here,int mode,out vec3 p){
    p=here;int skin=tint.b&127;bool gun=(tint.b&128)>0;float size=.95+.012*float((skin*37)%8);
    if(piece==8&&!gun)return false;
    float ticks=GameTime*24000.+float(skin)*7.,since=mod(GameTime*24000.-float(tint.g)+4.,256.)-4.;if(since>200.||since<0.)since=since<0.?0.:200.;
    int now_=tint.r&15;if(now_==10&&(tint.r>>4)==9)now_=16;if(now_==13&&(tint.r>>4)==15){now_=17;since=200.;}
    Bone b=frameOf(now_,ticks,since,piece);
    if(since<5.)b=mixBone(frameOf(tint.r>>4,ticks,200.,piece),b,smoothstep(0.,5.,since));
    vec3 m=v*36.,n=(tx(2)-128.)/127.;if((piece==2||piece==3)&&(SLIM[skin>>5]>>uint(skin&31)&1u)==1u)m.x=m.x*.75+(piece==2?-.5:.5);float s=m.y,l=BL0[piece],A=BA0[piece];                     // m: across, along, through, in pixels
    float w=b.tw*clamp(s/BF[piece],0.,1.),cw=cos(w),sw=sin(w);m=vec3(m.x*cw+m.z*sw,0.,-m.x*sw+m.z*cw);n=vec3(n.x*cw+n.z*sw,n.y,-n.x*sw+n.z*cw);
    vec3 q;vec4 M=vec4(0.,0.,0.,1.);
    if(s<=l||A==0.)q=vec3(0.,s,0.);
    else if(s<=l+A){float u=(s-l)/A;q=arc(l,A*u,b.t*u);M=swing(b.t*u);}
    else{
        M=swing(b.t);q=arc(l,A,b.t);float r=s-l-A,l1=BL1[piece],A1=BA1[piece];
        if(r<=l1||A1==0.)q+=qrot(M,vec3(0.,r,0.));
        else{float u=min((r-l1)/A1,1.);vec2 e=vec2(0.,b.t2*u);q+=qrot(M,arc(l1,A1*u,e)+qrot(swing(e),vec3(0.,max(0.,r-l1-A1),0.)));M=qmul(M,swing(e));}
    }
    p=b.o+qrot(b.q,q+qrot(M,m));n=qrot(b.q,qrot(M,n));
    vec3 X=-normalize(Normal);X=normalize(vec3(X.x,0.,X.z)+vec3(0.,0.,1e-6));float k=PX*size;
    p=vec3(p.x*X.z+p.z*X.x,p.y,-p.x*X.x+p.z*X.z)*k+here;uNormal=vec3(n.x*X.z+n.z*X.x,n.y,-n.x*X.x+n.z*X.z);
    bool law=skin==LAW[0]||skin==LAW[1];uTint=vec4(piece==8?(law?vec3(uTint.r>.2?.95:.10,uTint.r>.2?.62:.10,uTint.r>.2?.03:.11):uTint.rgb):vec3(1.),1.);uKind.w=piece==8?0:20+skin;uUv.xy=(uUv.xy+16.)*2.;uCut=vec3(0.,0.,mix(.62,1.,smoothstep(0.,14.,p.y-here.y>0.?(p.y-here.y)/k:0.)));
    uProbe=probe(here+vec3(0.,.9,0.)+uNormal*.35);return true;
}
