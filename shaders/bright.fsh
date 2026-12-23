#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
uniform sampler2D InSampler;
layout(location=0) in vec2 texCoord;
layout(location=0) out vec4 fragColor;
void main(){
    vec2 e=1.5/ScreenSize,m=vec2(texCoord.x,max(texCoord.y,(float(DATA.y)+2.)/ScreenSize.y));vec3 s=vec3(0.);
    for(int i=0;i<4;i++){vec3 c=dec(textureLod(InSampler,m+e*vec2(i%2*2-1,i/2*2-1),0.).rgb);s+=c*smoothstep(.9,2.4,lum(c))+c*.035;}
    fragColor=vec4(enc(s*.25),1.);
}
