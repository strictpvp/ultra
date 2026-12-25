#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#include <ultra:scene.glsl>
#include <ultra:bound.glsl>
uniform sampler2D SpotsSampler;                // see spots.fsh
layout(location=8) flat out float sunG;
void main(){                                // where the weapon in the hand is; empty hands cost nothing
    scene();toClip=inverse(inv);sunG=0.;
    if(eye.w>.5&&gO.w<7.5){int id=int(gO.w);vec3 h=GUNB[id];for(int i=0;i<3;i++)ball(fromBody(gO.xyz+qrot(gQ,GUNC[id]+vec3(0.,0.,h.z*.667*float(i-1)))),length(vec3(h.xy,h.z*.34))*PX);daylight();sunG=noSun?1.:texelFetch(SpotsSampler,ivec2(4,0),0).r;}
    cover();
}
