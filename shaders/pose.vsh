#version 330
#extension GL_ARB_separate_shader_objects : require
#define POSE
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#include <ultra:scene.glsl>
layout(location=30) flat out int row;
#ifndef OTHER
void main(){scene();row=0;gl_Position=vec4(vec2(at_())*2.-1.,0.,1.);}
#else
void main(){scene();row=OTHER;gl_Position=eye.w>.5?vec4(vec2(at_())*2.-1.,0.,1.):vec4(2.,2.,0.,1.);}
#endif
