#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#include <ultra:scene.glsl>
#include <ultra:bound.glsl>
void main(){                                // the body, its feet and the ground its shadow falls on
    scene();toClip=inverse(inv);daylight();float far=lum(SUN_COL)>.002&&!noSun?5.:0.;
    if(eye.w>.5){for(int i=0;i<8;i++){vec3 c=fromBody(middle(i));float r=BALLS[i]*PX+.07;ball(c,r);if(far>0.)for(int k=1;k<6;k++)ball(c-SUN*float(k),r+.5*(1.-abs(SUN.y)));}ball(feet.xyz,1.);}
    if(noSun)misc.w+=64.;cover();
}
