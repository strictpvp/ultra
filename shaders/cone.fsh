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
    vec2 uv=gl_FragCoord.xy/CONE;vec3 d=ray(uv),o=toBody(eye.xyz-feet.xyz)/PX;float wide=distance(d,ray(uv+.56/CONE))*1.05;d=toBody(d);noHead=kindOf/2==2||kindOf/2==5;
    int bits=0;float first=1e9;if(noHead){load(0);if(near(qrot(back(0),o-bA[0].xyz))<4.5)mask_-=1;}                     // bent forward the eye is inside the collar
    for(int i=0;i<8;i++){
        if(!on_(i))continue;vec2 e=ballAt(i,o,d,.1,wide);if(e.x>e.y)continue;
        load(i);vec4 Q=back(i);vec3 a=qrot(Q,o-bA[i].xyz),b=qrot(Q,d);float t=e.x;
        for(int j=0;j<26;j++){float r=near(a+b*t)-.52-wide*t;if(r<.05)break;t+=r*.95/(1.+wide);if(t>e.y)break;}
        if(t<=e.y){bits|=1<<i;first=min(first,t);}
    }
    if(bits==0)return;vec3 q0=o-vec3(0.,16.,0.);float nb=9.;if(!noHead&&dot(q0,q0)*PX*PX<4.)nb=body(o,14.);
    float k=floor(clamp(first-.02,0.,255.)*256.);fragColor=vec4(floor(k/256.),mod(k,256.),float(bits),nb<9.?max(nb/28.,.004)*255.:0.)/255.;
}
