#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#include <ultra:scene.glsl>
#include <ultra:bound.glsl>
#include <ultra:sun.glsl>
layout(location=8) flat out uvec4 sunA;
layout(location=0) flat out uvec4 sunB;
layout(location=31) flat out vec4 heart;
void main(){                                // where the body is on the screen, and which parts of it the town leaves in the sun
    scene();toClip=inverse(inv);bool eyes=int(misc.w+.5)/2==2;sunA=sunB=uvec4(0u);heart=vec4(0.);
    if(eye.w>.5){
        for(int i=0;i<8;i++)if(!(eyes&&i==1))ball(fromBody(middle(i)),BALLS[i]*PX+.01);
        daylight();heart=vec4((fromBody(middle(1))+fromBody(middle(0))+fromBody(middle(6))+fromBody(middle(7)))*.25-feet.xyz,0.);
        if(noSun)sunA=sunB=uvec4(0xffffffffu);
        else if(lum(SUN_COL)>.002&&gl_VertexIndex!=1){vec3 X=normalize(vec3(SUN.z,0.,-SUN.x)),Y=cross(X,SUN);
            for(int y=0;y<8;y++){vec4 r;for(int x=0;x<4;x++)r[x]=sunRay(misc.xyz+feet.xyz+heart.xyz+X*(float(x)-1.5)*.3+Y*(float(y)-3.5)*.3,SUN,170.,0);uvec4 h=uvec4(clamp(r,0.,1.)*255.+.5);uint u=h.x|h.y<<8|h.z<<16|h.w<<24;if(y<4)sunA[y]=u;else sunB[y-4]=u;}}
    }
    cover();
}
