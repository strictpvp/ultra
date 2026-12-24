#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#define BLOW
#include <ultra:scene.glsl>
layout(location=17) flat out vec4 uDay0;layout(location=18) flat out vec4 uDay1;layout(location=19) flat out vec4 uDay2;layout(location=20) flat out vec2 uDay3;
// The pass exists twice: with shots and blows (BUSY, see build.py) and without them. Only one of the two draws; the other one's triangle falls outside the picture.
void main(){
    scene();daylight();uDay0=vec4(SUN,DAY);uDay1=vec4(SUN_COL,DUSK);uDay2=vec4(SKYLIT,DISC.x);uDay3=DISC.yz;int kind=int(kinds.x+.5);bool busy=muzzle.w>-.5||foe.w>=0.&&foe.w<9.||blow.w>=0.&&blow.w<(kind==7?70.:kind==8?30.:kind==9?26.:14.);
#ifndef BUSY
    busy=!busy;
#endif
    gl_Position=busy?vec4(vec2(at_())*2.-1.,0.,1.):vec4(2.,2.,0.,1.);
}
