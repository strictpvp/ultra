#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
uniform sampler2D InSampler;
layout(location=0) in vec2 texCoord;
layout(location=0) out vec4 fragColor;
void main(){
    vec2 e=1.5/ScreenSize;vec3 s=vec3(0.);
    for(int i=0;i<4;i++){vec3 c=dec(textureLod(InSampler,texCoord+e*vec2(i%2*2-1,i/2*2-1),0.).rgb);s+=c*smoothstep(.9,2.4,lum(c))+c*.035;}
    vec4 r=mapRect(ScreenSize);vec2 q=texCoord*ScreenSize-r.xy;
    if(textureLod(InSampler,vec2(.5),0.).a>.5&&all(greaterThan(q,vec2(-4.)))&&all(lessThan(q,vec2(r.z+4.))))s=vec3(0.);
    fragColor=vec4(enc(s*.25),1.);
}
