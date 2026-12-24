#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#include <ultra:scene.glsl>
void main(){scene();gl_Position=noSun?vec4(2.,2.,0.,1.):vec4(vec2(at_())*2.-1.,0.,1.);}      // /trigger shadow: no pixel, no ray
