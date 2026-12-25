#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#include <ultra:scene.glsl>
#include <ultra:bound.glsl>
layout(location=31) flat out vec4 heart;    // the middle of the body from the pivot; w: 0 all in the sun
layout(location=8) flat out vec3 grip;      // the weapon
void main(){                                // which parts of the body and of the weapon the town leaves in the sun: see spots.fsh
    scene();daylight();heart=vec4((fromBody(middle(1))+fromBody(middle(0))+fromBody(middle(6))+fromBody(middle(7)))*.25,noSun?0.:1.);grip=fromBody(gO.xyz);
    gl_Position=eye.w>.5&&(noSun||lum(SUN_COL)>.002)?vec4(vec2(at_())*2.-1.,0.,1.):vec4(2.,2.,0.,1.);
}
