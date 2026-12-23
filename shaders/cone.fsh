#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
// How far a bundle of rays can go before one of them may touch the body: the big picture starts from there.
layout(location=1) flat in mat4 inv;
layout(location=5) flat in vec4 feet;
layout(location=6) flat in vec4 eye;
layout(location=7) flat in vec4 misc;
layout(location=0) out vec4 fragColor;
bool slim;
#include <ultra:body.glsl>
const vec2 CONE=vec2(240.,135.);
vec3 toBody(vec3 v){float c=cos(feet.w),s=sin(feet.w);return vec3(v.x*c+v.z*s,v.y,-v.x*s+v.z*c);}
vec3 ray(vec2 uv){vec4 p=inv*vec4(uv*2.-1.,.5,1.);return normalize(p.xyz/p.w-eye.xyz);}
void main(){
    int kindOf=int(misc.w+.5);slim=(kindOf&1)>0;fragColor=vec4(1.);if(eye.w<.5)return;
    vec2 uv=gl_FragCoord.xy/CONE;vec3 d=ray(uv),o=toBody(eye.xyz-feet.xyz)/PX;float wide=distance(d,ray(uv+.56/CONE))*1.05;d=toBody(d);noHead=kindOf/2==2;
    vec2 e=vec2(1e9,-1e9);int bits=0;bool chest=noHead&&piece(0,o)<4.5;                     // bent forward the eye is inside the collar
    for(int i=0;i<8;i++){
        if(i==1&&noHead||i==0&&chest){near_[i]=false;continue;}
        vec4 Q=vec4(bQ[i].xyz,sqrt(max(0.,1.-dot(bQ[i].xyz,bQ[i].xyz))));vec3 c=o-bA[i].xyz-qrot(Q,vec3(0.,MID[i],0.));
        float b=dot(c,d),R=BALL[i]+wide*(max(-b,0.)+BALL[i])+.1,q=b*b-dot(c,c)+R*R;near_[i]=q>0.;if(q>0.){q=sqrt(q);near_[i]=q-b>0.;if(near_[i]){e=vec2(min(e.x,-b-q),max(e.y,q-b));bits|=1<<i;}}
    }
    if(e.x>e.y)return;
    float t=max(e.x,0.);bool stop=false;aim(o,d);
    for(int i=0;i<40;i++){if(t>e.y)break;float r=along(t,30.)-.52-wide*t;if(who<0){t+=20.;continue;}if(r<.05){stop=true;break;}t+=r*.95/(1.+wide);}
    if(t>e.y&&!stop)return;
    float k=floor(clamp(t-.02,0.,255.)*256.);fragColor=vec4(floor(k/256.),mod(k,256.),float(bits),0.)/255.;
}
