#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#include <ultra:sun.glsl>
// 4 x 8 places round the middle of the body, across the way to the sun, and in the column beside them the weapon: one ray each, all at the same time.
layout(location=6) flat in vec4 eye;
layout(location=7) flat in vec4 misc;
layout(location=8) flat in vec3 grip;
layout(location=31) flat in vec4 heart;
layout(location=0) out vec4 fragColor;
void main(){
    fragColor=vec4(1.);if(heart.w<.5)return;daylight();vec2 g=floor(gl_FragCoord.xy);if(g.x>4.5||g.x>3.5&&g.y>.5)return;
    vec3 X=normalize(vec3(SUN.z,0.,-SUN.x)),Y=cross(X,SUN),p=g.x>3.5?grip:heart.xyz+X*(g.x-1.5)*.3+Y*(g.y-3.5)*.3;fragColor=vec4(sunRay(misc.xyz+p,SUN,170.,0));
}
