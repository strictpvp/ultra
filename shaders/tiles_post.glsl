// The same land, read from the picture that comes with the post effect.
uniform sampler2D LandSampler;
#define LANDAT(q) texelFetch(LandSampler,q,0).rgb
#define TILEAT(q) texelFetch(LandSampler,ivec2(321,0)+(q),0).rgb
#include <ultra:tiles.glsl>
vec3 trueEye(out int mode){vec3 r=vec3(CameraBlockPos)-CameraOffset;mode=modeOf(r.y);return r+vec3(0.,mode==0?0.:liftOf(r.y,mode)+landAt(r.xz),0.);}
