#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#include <ultra:scene.glsl>
#include <ultra:bound.glsl>
uniform sampler2D SpotsSampler;                // see spots.fsh
layout(location=8) flat out uvec4 sunA;
layout(location=0) flat out uvec4 sunB;
void main(){                                // where the body is on the screen, and which parts of it the town leaves in the sun
    scene();toClip=inverse(inv);bool eyes=int(misc.w+.5)/2==2;uvec4 a=uvec4(0u),b=a;vec3 heart=vec3(0.);
    if(eye.w>.5){
        for(int i=0;i<8;i++)if(!(eyes&&i==1))ball(fromBody(middle(i)),BALLS[i]*PX+.01);
        daylight();heart=(fromBody(middle(1))+fromBody(middle(0))+fromBody(middle(6))+fromBody(middle(7)))*.25-feet.xyz;
        if(noSun)a=b=uvec4(0xffffffffu);
        else if(lum(SUN_COL)>.002)for(int y=0;y<8;y++){vec4 r;for(int x=0;x<4;x++)r[x]=texelFetch(SpotsSampler,ivec2(x,y),0).r;uvec4 h=uvec4(clamp(r,0.,1.)*255.+.5);uint u=h.x|h.y<<8|h.z<<16|h.w<<24;if(y<4)a[y]=u;else b[y-4]=u;}
    }
    sunA=a;sunB=b;cover();eye.xyz=heart;      // the middle of the body from the feet; body.fsh finds the eye in inv, so that no more than 31 vectors go out (NVIDIA)
}
