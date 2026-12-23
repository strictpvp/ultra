// What the trace pass leaves for each pixel: the way to the body in 1/128 skin pixels, the piece, the place on the skin; 0 nothing there.
vec4 hitPack(float t,int i,ivec2 uv){int a=int(clamp(t,0.,511.9)*128.),b=uv.x|uv.y<<6|i<<12|1<<15;return vec4(a&255,a>>8,b&255,b>>8)/255.;}
bool hitOpen(vec4 c,out float t,out int i,out ivec2 uv){ivec4 k=ivec4(round(c*255.));int b=k.b|k.a<<8;t=(float(k.r|k.g<<8)+.5)/128.;uv=ivec2(b&63,b>>6&63);i=b>>12&7;return b>>15>0;}
// How far a drawn body is from the eye (metres), kept in the alpha of its colour: more than half says that somebody is there. So several bodies cover each other.
float bodyFar(float t){return .51+.49*clamp(log(max(t,.3)/.3)/5.3,0.,1.);}
float farOf(float a){return a>.505?.3*exp((a-.51)/.49*5.3):1e4;}
// A direction in two numbers from 0 to 1, and back.
vec2 oct(vec3 n){n/=abs(n.x)+abs(n.y)+abs(n.z);vec2 v=n.y<0.?(1.-abs(n.zx))*mix(vec2(-1.),vec2(1.),greaterThanEqual(n.xz,vec2(0.))):n.xz;return v*.5+.5;}
vec3 unoct(vec2 v){v=v*2.-1.;vec3 n=vec3(v.x,1.-abs(v.x)-abs(v.y),v.y);if(n.y<0.)n.xz=(1.-abs(n.zx))*mix(vec2(-1.),vec2(1.),greaterThanEqual(n.xz,vec2(0.)));return normalize(n);}
