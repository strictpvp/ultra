#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
// Where the cartridges were thrown out, so that they stay there while the player walks on: a row for every second tick, kept from picture to picture. Place in the town (3), height of the ground, way it flies (2), and whether there is one, stamp of the shot, kind of case.
uniform sampler2D CaseSampler;
layout(location=7) flat in vec4 misc;
layout(location=9) flat in vec4 muzzle;
layout(location=12) flat in vec4 kinds;
layout(location=13) flat in vec4 port;
layout(location=14) flat in vec4 aside;
layout(location=0) out vec4 fragColor;
//GUNSL
vec3 put(float v){return abs(v)<1e-9?vec3(0.):float24(v);}
void main(){
    ivec2 p=ivec2(gl_FragCoord.xy);vec3 was=round(texelFetch(CaseSampler,ivec2(6,p.y),0).rgb*255.);
    float age=mod(GameTime*24000.-was.g+4.,256.)-4.;bool there=was.r>.5&&age<68.;
    fragColor=vec4(there?texelFetch(CaseSampler,p,0).rgb:vec3(0.),1.);
    if(aside.w<.5)return;
    int id=int(kinds.y),kind=GUNE[id];float a=muzzle.w-(kind>0?6.:0.);
    if(GUNG[id]<=0.||a<0.||a>5.||p.y!=(int(kinds.z+.5)/2)%32||there&&abs(was.g-kinds.z)<.5)return;
    vec3 o=port.xyz+misc.xyz;vec2 w=normalize(aside.xz+vec2(1e-5,0.));
    fragColor.rgb=p.x<3?put(o[p.x]):p.x==3?put(port.w+misc.y):p.x<6?put(w[p.x-4]):p.x==6?vec3(1.,kinds.z,float(kind))/255.:vec3(0.);
}
