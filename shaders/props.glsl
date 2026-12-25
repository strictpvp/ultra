// Shadows and contact shade of the loose things. Needs InSampler, GridSampler, VolSampler, ProbeSampler and org.
const float GRID=.6;const int GN=64;
vec3 propPoint(int p,int a){int i=a*3;return vec3(real(texelFetch(InSampler,org+propCell(p,i),0).rgb),real(texelFetch(InSampler,org+propCell(p,i+1),0).rgb),real(texelFetch(InSampler,org+propCell(p,i+2),0).rgb));}
vec3 gridMid(vec3 f){return vec3(floor(f.x/GRID)*GRID,f.y,floor(f.z/GRID)*GRID);}      // the small map lies at the height of the feet
int propKind(int p){return int(round(texelFetch(InSampler,org+propCell(p,9),0).b*255.))-1;}
const int PROPN=200;
#ifndef GRIDPASS
float vol(int k,vec3 u){                        // u 0..1 in the box; metres to the nearest surface
    vec3 q=clamp(u*32.,vec3(.5),vec3(31.5));float z=q.z-.5;int i=min(int(z),30);int s=k*32+i;vec2 S=vec2(2048.,float(textureSize(VolSampler,0).y));
    float a=texture(VolSampler,(vec2(s%64,s/64)*32.+q.xy)/S).r,b=texture(VolSampler,(vec2((s+1)%64,(s+1)/64)*32.+q.xy)/S).r;return mix(a,b,z-float(i))*.25;
}
vec2 propShade(vec3 p,vec3 mid,bool sun){       // sun share, contact share
    vec2 r=vec2(1.);vec2 g=(p.xz-SUN.xz/SUN.y*(p.y-mid.y)-mid.xz)/GRID+float(GN)*.5;
    if(any(lessThan(g,vec2(0.)))||any(greaterThanEqual(g,vec2(GN))))return r;
    // Little is kept through the loop, so that the driver still works on 16 pixels at a time: four numbers in one, the ray in units of the box.
    uvec4 q4=uvec4(round(texelFetch(GridSampler,ivec2(g),0)*255.));uint ids=q4.x|q4.y<<8|q4.z<<16|q4.w<<24;float fade=smoothstep(.85,.98,max(abs(g.x-float(GN)*.5),abs(g.y-float(GN)*.5))/float(GN)*2.);
#ifdef LITE
    ids&=65535u;const int WALK=6;      // the two nearest ones
#else
    const int WALK=14;
#endif
    for(;ids!=0u;ids>>=8){
        int i=int(ids&255u)-1;if(i<0||i>=PROPN)break;
        int k=propKind(i);if(k<0)continue;vec3 L=LIM[k],o=propPoint(i,0),w=p-o;float R=RAD[k],along=dot(w,SUN),off=dot(w,w);if(off>(R+.17)*(R+.17)&&(!sun||along>R||off-along*along>(R+.12)*(R+.12)))continue;
        vec3 X=normalize(propPoint(i,1)-o),Y=normalize(propPoint(i,2)-o),Z=cross(X,Y),q=p-o;
        vec3 a=vec3(dot(q,X),dot(q,Y),dot(q,Z)),b=vec3(dot(SUN,X),dot(SUN,Y),dot(SUN,Z));vec3 out_=max(abs(a)-L,vec3(0.));float far=length(out_);
        if(far<.16){float h=vol(k,a/L*.5+.5)+far;r.y*=mix(.52,1.,smoothstep(0.,.17,h));}
        if(!sun||all(lessThan(abs(a),L-.03)))continue;
        b+=vec3(lessThan(abs(b),vec3(1e-4)))*1e-4;vec3 t0=(-L-a)/b,t1=(L-a)/b,lo=min(t0,t1),hi=max(t0,t1);float n=max(max(lo.x,max(lo.y,lo.z)),0.),f=min(hi.x,min(hi.y,hi.z));
        if(f<=n)continue;
        a=a/L*.5+.5;b=b/L*.5;float t=n+.01,s=1.;int N=min(WALK,textureSize(VolSampler,0).x);for(int e=0;e<N;e++){      // N is always WALK; written so that the driver does not unroll the loop
            float h=vol(k,a+b*t);s=min(s,(h-.012)/(.012+.035*t));if(s<=0.)break;t+=clamp(h*.8,.35/float(WALK),2.24/float(WALK));if(t>f)break;}
        s=clamp(s,0.,1.);r.x=min(r.x,s*s*(3.-2.*s));
    }
    return mix(r,vec2(1.),fade);
}
vec4 probe(vec3 p){
    if(!source(p))return vec4(0.,0.,0.,1.);
    vec3 g=clamp((p-vec3(-144.,0.,-64.))*vec3(2.,1.,2.),vec3(.5),vec3(575.5,9.5,255.5));float y=g.y-.5;int i=min(int(y),8);vec2 S=vec2(576.,2560.);
    vec4 a=texture(ProbeSampler,vec2(g.x,g.z+float(i)*256.)/S),b=texture(ProbeSampler,vec2(g.x,g.z+float(i+1)*256.)/S);a.rgb=dec(a.rgb);b.rgb=dec(b.rgb);return mix(a,b,y-float(i));
}
#endif
