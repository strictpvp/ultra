#include <minecraft:globals.glsl>
#include <ultra:light.glsl>
#include <ultra:frame.glsl>
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
    vec4 h=fract(sin(vec4(dot(i,vec2(127.1,311.7)),dot(i+vec2(1,0),vec2(127.1,311.7)),dot(i+vec2(0,1),vec2(127.1,311.7)),dot(i+1.,vec2(127.1,311.7))))*43758.5453);
    return mix(mix(h.x,h.y,f.x),mix(h.z,h.w,f.x),f.y);}
#ifdef LITE
float fbm(vec2 p){return(.5*noise(p)+.25*noise(mat2(1.6,1.2,-1.2,1.6)*p))*1.25;}
#else
float fbm(vec2 p){float a=0.,w=.5;for(int i=0;i<4;i++){a+=w*noise(p);p=mat2(1.6,1.2,-1.2,1.6)*p;w*=.5;}return a;}
#endif
