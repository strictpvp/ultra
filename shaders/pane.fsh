#version 330
#extension GL_ARB_separate_shader_objects : require
// Glass is drawn on every other pixel; here both halves are put together: what shines on it plus what is behind it. The alpha of a glass pixel says how much comes through (0..8 of 255).
uniform sampler2D InSampler;
layout(location=0) out vec4 fragColor;
void main(){
    ivec2 p=ivec2(gl_FragCoord.xy);vec4 c=texelFetch(InSampler,p,0);const ivec2 D[4]=ivec2[4](ivec2(1,0),ivec2(-1,0),ivec2(0,1),ivec2(0,-1));
    vec4 g=vec4(0.),b=vec4(0.);float T=0.;bool me=c.a<.036,hole=c.a>.036&&c.a<.08;
    for(int i=0;i<4;i++){vec4 q=texelFetch(InSampler,p+D[i],0);if(q.a<.036){g+=vec4(q.rgb*q.rgb,1.);T+=q.a*31.875;}else if(q.a>.08)b+=vec4(q.rgb*q.rgb,1.);}
    if(hole){if(b.w>0.)c.rgb=sqrt(b.rgb/b.w);}      // broken: only what is behind it
    else if(me){if(b.w>0.)c.rgb=sqrt(c.rgb*c.rgb+b.rgb/b.w*c.a*31.875);}
    else if(g.w>2.5)c.rgb=sqrt(c.rgb*c.rgb*T/g.w+g.rgb/g.w);
    fragColor=vec4(c.rgb,1.);
}
