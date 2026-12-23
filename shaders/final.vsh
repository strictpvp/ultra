#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
uniform sampler2D DataSampler;
uniform sampler2D CamSampler;
layout(location=0) out vec2 texCoord;
layout(location=1) flat out mat4 inv;
layout(location=5) flat out vec4 feet;      // in the town, heading
layout(location=6) flat out float ok;
layout(location=7) flat out vec2 shake;
layout(location=8) flat out ivec4 gun;      // weapon now, bullets in it, bullets left, line of text
layout(location=9) flat out vec4 stat;      // health 0..1, ticks since hurt, ticks since death or -1, aim
layout(location=10) flat out vec4 more;     // km/h or -1, ticks since the switch, ticks since the last shot, ticks since a hit
layout(location=11) flat out mat3 warp;     // from the picture that is shown to the one that was drawn
layout(location=14) flat out int stars;
layout(location=15) flat out float hud;      // 0 while the game hides its display (F1)
vec3 cell(int i){return texelFetch(DataSampler,cellAt(i),0).rgb;}
ivec3 word(int k){return ivec3(round(cell(43+4*k)*255.));}
float since(int stamp){return mod(GameTime*24000.-float(stamp)+4.,256.)-4.;}
void main(){
    vec2 uv=vec2((gl_VertexIndex<<1)&2,gl_VertexIndex&2);gl_Position=vec4(uv*2.-1.,0.,1.);texCoord=uv;
    for(int i=0;i<16;i++)inv[i/4][i%4]=real(cell(i));
    feet=vec4(real(cell(40)),real(cell(41)),real(cell(42)),real(cell(44)));
    ivec3 w3=word(3),w4=word(4),w5=word(5),w6=word(6),w7=word(7),w8=word(8);float ag=since(w4.b),sh=w7.r>0?since(w7.g):-1.;
    shake=w4.g>0&&ag>=0.&&ag<7.?vec2(sin(ag*3.9),cos(ag*4.7))*.0042*(w4.g>3?1.7:1.)*(1.-ag/7.)*(1.-ag/7.):vec2(0.);if(sh>=0.&&sh<4.)shake+=vec2(sin(sh*5.+float(w7.g)),cos(sh*4.))*.0016*(1.-sh/4.);
    gun=ivec4(w3.r&3,w6);stat=vec4(clamp(real(cell(72))/50.,0.,1.),w5.r>0?max(since(w5.r),0.):-1.,(w5.g&1)>0?max(since(w5.b),0.):-1.,clamp(real(cell(60)),0.,1.));
    more=vec4((w5.g&4)>0?real(cell(70))*4.:-1.,w3.g>0?since(w3.g):99.,sh,w8.g>0?since(w8.g):-1.);
    stars=w8.b;
    // soft turning, and the last bit of coming closer while aiming: the drawn picture is wide enough for both
    vec4 e4=inv*vec4(0.,0.,1.,0.),a0=inv*vec4(0.,0.,.5,1.),ax=inv*vec4(1.,0.,.5,1.),ay=inv*vec4(0.,1.,.5,1.);vec3 eye=e4.xyz/e4.w,F=normalize(a0.xyz/a0.w-eye),R=ax.xyz/ax.w-eye,U=ay.xyz/ay.w-eye;
    R=R/dot(R,F)-F;U=U/dot(U,F)-F;float tx=length(R),ty=length(U);R/=tx;U/=ty;
    int mode;trueEye(mode);float am=stat.w*stat.w*(3.-2.*stat.w),z=SPARE*(mode==4?max(mix(1.,ZOOM,am)/ZOOM,.94):mode==1?mix(1.,ZOOM,am):mode==2?mix(1.,1.22,am):1.);
    vec2 is=vec2(atan(-F.x,F.z),asin(clamp(F.y,-1.,1.))),lag=vec2(real(texelFetch(CamSampler,ivec2(0,0),0).rgb),real(texelFetch(CamSampler,ivec2(1,0),0).rgb))-is;lag.x=mod(lag.x+3.14159265,6.2831853)-3.14159265;if(length(lag)>.3)lag=vec2(0.);
    for(int i=0;i<9;i++){                   // it stays behind only as far as there is picture: all four corners have to lie inside, above the rows of numbers
        float yw=is.x+lag.x,pt=is.y+lag.y;vec3 Fs=vec3(-sin(yw)*cos(pt),sin(pt),cos(yw)*cos(pt)),Rs=vec3(-cos(yw),0.,-sin(yw)),Us=cross(Rs,Fs),X=Rs*tx/z,Y=Us*ty/z;
        warp=mat3(dot(X,R)/tx,dot(X,U)/ty,dot(X,F),dot(Y,R)/tx,dot(Y,U)/ty,dot(Y,F),dot(Fs,R)/tx,dot(Fs,U)/ty,dot(Fs,F));
        float far=0.;for(int k=0;k<4;k++){vec3 q=warp*vec3(vec2(k&1,k>>1)*2.-1.,1.);far=max(far,max(max(abs(q.x),q.y)/q.z,-q.y/q.z/(1.-2.*float(DATA.y+1)/ScreenSize.y)));}
        if(far<1.)break;lag*=i<7?.78:0.;
    }
    hud=mod(GameTime*24000.+1.-real(texelFetch(CamSampler,ivec2(3,0),0).rgb)+240.,240.)<2.5?1.:0.;
    ok=distance(cell(16)*255.,vec3(61.,203.,117.))<2.?1.:0.;
}
