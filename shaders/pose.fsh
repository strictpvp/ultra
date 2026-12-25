#version 330
#extension GL_ARB_separate_shader_objects : require
// The numbers of scene.glsl, one for each pixel, all their bits in the four colours.
layout(location=0) flat in vec4 POSED[30];
layout(location=30) flat in int row;
layout(location=0) out vec4 fragColor;
void main(){if(int(gl_FragCoord.y)!=row)discard;int i=int(gl_FragCoord.x);uint u=floatBitsToUint(POSED[i/4][i%4]);fragColor=vec4(u&255u,u>>8&255u,u>>16&255u,u>>24)/255.;}
