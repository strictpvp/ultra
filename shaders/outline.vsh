#version 330
#extension GL_ARB_separate_shader_objects : require
#include <ultra:post.glsl>
#include <ultra:tiles_post.glsl>
#include <ultra:scene.glsl>
#include <ultra:bound.glsl>
void main(){                                // where the body is on the screen
    scene();toClip=inverse(inv);bool eyes=int(misc.w+.5)/2==2;if(eye.w>.5)for(int i=0;i<8;i++)if(!(eyes&&i==1))ball(fromBody(middle(i)),BALLS[i]*PX+.01);
    cover();
}
