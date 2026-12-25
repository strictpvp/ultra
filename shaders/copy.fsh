#version 330
#extension GL_ARB_separate_shader_objects : require
#include <minecraft:globals.glsl>
#include <ultra:light.glsl>
#include <ultra:frame.glsl>
uniform sampler2D InSampler;
layout(location=0) out vec4 fragColor;
void main(){
    ivec2 p=ivec2(gl_FragCoord.xy);if(p.y==15){fragColor=vec4(p.x>0&&p.x<8&&blockThere(InSampler,p.x,ScreenSize)?1.:0.);return;}      // which of the others are there: see blockThere
    fragColor=vec4(texelFetch(InSampler,p,0).rgb,1.);
}
