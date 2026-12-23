// Waves of the sea: height at a place, for the corners (item_v) and the slopes of the pixels (item_f). They run towards the land, get smaller with little water under them and far away; the speeds fit into a day of GameTime.
const vec4 WAVE[5]=vec4[5](vec4(.26,.97,.273,313.),vec4(-.62,.78,.483,416.),vec4(.83,.56,.838,548.),vec4(-.10,-.99,1.496,731.),vec4(.97,-.24,2.6,964.));   // way, 2 pi / length, rounds a day
const float HIGH[5]=float[5](.32,.21,.11,.055,.024);
//LAKES
float calm(vec2 w){float c=1.;for(int i=0;i<4;i++)c=min(c,smoothstep(LAKE[i].z-10.,LAKE[i].z+12.,distance(w,LAKE[i].xy))*.78+.22);return c;}      // small waves on the lakes
float wavesK(vec2 w,float far,float k,out float crest){
    float y=0.;k*=calm(w);crest=0.;
    for(int i=0;i<4;i++){float f=dot(w,WAVE[i].xy)*WAVE[i].z-GameTime*6.283185*WAVE[i].w+1.7*sin(dot(w,WAVE[(i+2)%5].yx)*.031+float(i)),s=sin(f)*.5+.5;s=s*s*2.-.75;float a=HIGH[i]*exp(-far*(.0012+.004*float(i)))*k;y+=s*a;crest+=s*a;}
    return y;
}
float waves(vec2 w,float far,float deep,out float crest){return wavesK(w,far,smoothstep(-.6,3.,deep)*.85+.15,crest);}
vec2 slopes(vec2 w,float far,float deep){
    vec2 g=vec2(0.);float k=(smoothstep(-.6,3.,deep)*.85+.15)*(calm(w)*.7+.3);
    for(int i=0;i<5;i++){float f=dot(w,WAVE[i].xy)*WAVE[i].z-GameTime*6.283185*WAVE[i].w+1.7*sin(dot(w,WAVE[(i+2)%5].yx)*.031+float(i));g+=WAVE[i].xy*WAVE[i].z*(sin(f)+1.)*cos(f)*HIGH[i]*exp(-far*(.0006+.003*float(i)))*k;}
    return g;
}
