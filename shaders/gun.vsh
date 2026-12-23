#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#include <ultra:scene.glsl>
#include <ultra:bound.glsl>
#include <ultra:sun.glsl>
layout(location=8) flat out float sunG;
void main(){                                // where the weapon in the hand is; empty hands cost nothing
    scene();toClip=inverse(inv);sunG=0.;
    if(eye.w>.5&&gO.w<1.5){for(int i=0;i<3;i++)ball(fromBody(gO.xyz+qrot(gQ,gO.w<.5?vec3(0.,.4,-4.+6.*float(i)):vec3(0.,-.2,float(i)))),(gO.w<.5?4.9:2.9)*PX);daylight();sunG=sunRay(misc.xyz+fromBody(gO.xyz),SUN,170.,0);}
    cover();
}
