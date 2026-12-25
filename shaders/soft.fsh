#version 330
#extension GL_ARB_separate_shader_objects : require
// The 4 x 4 different rays round a place, brought together where they fell on the same surface.
#ifdef LITE
const vec2 RAYS=vec2(480.,270.);      // rays to the sun
#else
const vec2 RAYS=vec2(960.,540.);
#endif
uniform sampler2D InSampler;
layout(location=0) out vec4 fragColor;
void main(){
    ivec2 p=ivec2(gl_FragCoord.xy);vec4 c=texelFetch(InSampler,p,0);fragColor=c;if(c.a<.5)return;float z=(c.g*256.+c.b)*255./65535.,s=0.,q=0.;
    for(int i=0;i<16;i++){vec4 k=texelFetch(InSampler,clamp(p+ivec2(i%4-2,i/4-2),ivec2(0),ivec2(RAYS)-1),0);float w=k.a*max(0.,1.-abs((k.g*256.+k.b)*255./65535.-z)*160.)+1e-5*k.a;s+=k.r*w;q+=w;}
    fragColor.r=s/q;
}
