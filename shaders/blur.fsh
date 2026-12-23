#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
layout(std140) uniform Blur{vec2 Direction;};
uniform sampler2D InSampler;
layout(location=0) in vec2 texCoord;
layout(location=0) out vec4 fragColor;
void main(){
    vec3 s=vec3(0.);float w=0.;
    for(int i=-9;i<=9;i++){float k=exp(-float(i*i)/32.);s+=k*dec(textureLod(InSampler,texCoord+Direction*float(i)/vec2(320.,180.),0.).rgb);w+=k;}
    fragColor=vec4(enc(s/w),1.);
}
