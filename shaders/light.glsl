// Shared sun, sky and colour encoding. The main target holds linear light as (c/RANGE)^(1/2.2);
// its alpha is the share of light that remains when the sun (at night: the moon) is blocked.
// daylight() has to be called first. The hour follows from the age of the world (0 sunrise, 6000 noon, 12000 sunset, 18000 midnight), so it
// moves with every frame; a clock of its own would have to be a registry entry, and the game warns of those each time a world is opened.
const float RANGE=4.;
const float SEA=-9.;
vec3 SUN,SUN_COL;                 // where the strongest light comes from and what it gives
vec3 DISC;                        // where the sun really is
vec3 SKYLIT;                      // what the whole open sky gives, with what the ground hands on
float DAY,DUSK;                   // 1 by day; 1 while the sun is low
vec3 enc(vec3 c){return pow(clamp(c/RANGE,0.,1.),vec3(1./2.2));}
vec3 dec(vec3 c){return pow(c,vec3(2.2))*RANGE;}
vec3 lin(vec3 c){return pow(c,vec3(2.2));}
float sq(float x){return x*x;}                                      // pow() of anything below zero is undefined: NaN on some cards
float p5(float x){x=clamp(x,0.,1.);return x*x*x*x*x;}        // pow() of a rounding error below zero is NaN
float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
const float DAWN=1500.;           // the hour of a new world, also in logic.py
float hour(){return mod(GameTime*24000.+DAWN,24000.);}
void daylight(){
    float a=hour()*.000261799388;DISC=vec3(cos(a),sin(a)*.848,sin(a)*.530);float e=DISC.y;
    DAY=smoothstep(-.10,.22,e);DUSK=smoothstep(-.20,.0,e)*smoothstep(.50,.06,e);
    SUN=e>0.?DISC:-DISC;SUN=normalize(vec3(SUN.x,max(SUN.y,.13),SUN.z));      // never quite flat: rays stay short
    SUN_COL=e>0.?mix(vec3(1.,.44,.17)*2.6,vec3(1.,.88,.72)*2.55,smoothstep(.04,.50,e))*smoothstep(.0,.14,e):vec3(.40,.56,1.)*.30*smoothstep(.0,.16,-e);
    SKYLIT=mix(vec3(.060,.080,.145),vec3(.62,.66,.78),DAY);SKYLIT=mix(SKYLIT,vec3(.44,.35,.42),DUSK*.62);
}
vec3 indoor(vec4 l){              // light of a place from the lamps (rgb) and the share of the sky it sees (a); the lamps in the open are off by day
    return l.rgb*mix(1.45,4.6*(1.-DAY),smoothstep(.12,.45,l.a))+SKYLIT*l.a;
}
vec3 ambient(vec3 n){return SKYLIT*mix(vec3(.80,.74,.72),n.y>0.?vec3(1.):vec3(.55,.46,.38),abs(n.y));}
vec3 SKY_[4];                    // the sky at this hour: low down (away from the sun, towards it), above that, on top
void skies(){                     // after daylight()
    float k=smoothstep(-.20,.06,DISC.y);
    vec3 n=vec3(.040,.054,.100);SKY_[0]=mix(mix(n,vec3(.66,.74,.88),DAY),mix(n,vec3(.46,.36,.50),k),DUSK);SKY_[1]=mix(mix(n,vec3(.90,.88,.86),DAY),mix(n,vec3(1.34,.70,.36),k),DUSK);
    n=vec3(.020,.032,.074);SKY_[2]=mix(mix(n,vec3(.36,.50,.80),DAY),mix(n,vec3(.40,.38,.56),k),DUSK);
    n=vec3(.006,.012,.036);SKY_[3]=mix(mix(n,vec3(.10,.23,.56),DAY),mix(n,vec3(.10,.17,.40),k),DUSK);
}
#ifdef SKYFLAT                    // the same with skies() done once for all pixels
vec3 skyBase(vec3 d){
    float y=max(d.y,0.),s=max(dot(d,DISC),0.),side=pow(clamp(dot(normalize(d.xz+1e-5),normalize(DISC.xz+1e-5))*.5+.5,0.,1.),1.6),s8=s*s,s64;s8*=s8;s8*=s8;s64=s8*s8;s64*=s64;s64*=s64;
    vec3 c=mix(mix(mix(SKY_[0],SKY_[1],side),SKY_[2],smoothstep(.0,.24,y)),SKY_[3],smoothstep(.10,.85,y));
    return c+vec3(1.,.55,.25)*((.55*s8+.9*s64)*DUSK*smoothstep(-.12,.03,DISC.y))+vec3(1.,.9,.7)*((.12*s8+.5*s64)*DAY*(1.-DUSK));
}
#else
vec3 skyBase(vec3 d){
    float y=max(d.y,0.),s=max(dot(d,DISC),0.),side=pow(clamp(dot(normalize(d.xz+1e-5),normalize(DISC.xz+1e-5))*.5+.5,0.,1.),1.6),s8=s*s,low=smoothstep(.0,.24,y),up=smoothstep(.10,.85,y),s64;s8*=s8;s8*=s8;s64=s8*s8;s64*=s64;s64*=s64;
    vec3 c=mix(mix(mix(vec3(.66,.74,.88),vec3(.90,.88,.86),side),vec3(.36,.50,.80),low),vec3(.10,.23,.56),up);                      // day
    vec3 k=mix(mix(mix(vec3(.46,.36,.50),vec3(1.34,.70,.36),side),vec3(.40,.38,.56),low),vec3(.10,.17,.40),up);                     // the sun is low
    vec3 n=mix(mix(vec3(.040,.054,.100),vec3(.020,.032,.074),low),vec3(.006,.012,.036),up);
    c=mix(n,c,DAY);c=mix(c,mix(n,k,smoothstep(-.20,.06,DISC.y)),DUSK);
    return c+vec3(1.,.55,.25)*(.55*s8+.9*s64)*DUSK*smoothstep(-.12,.03,DISC.y)+vec3(1.,.9,.7)*(.12*s8+.5*s64)*DAY*(1.-DUSK);
}
#endif
float ggx(vec3 n,vec3 v,vec3 l,float r){
    vec3 h=normalize(v+l);float a=r*r,a2=a*a;
    float nh=max(dot(n,h),0.),nv=max(dot(n,v),.001),nl=max(dot(n,l),0.),vh=max(dot(v,h),0.);
    float d=nh*nh*(a2-1.)+1.;float k=(r+1.)*(r+1.)/8.;
    float D=a2/(3.14159*d*d),G=1./((nv*(1.-k)+k)*(nl*(1.-k)+k));
    return D*G*.25*nl*(.04+.96*p5(1.-vh));
}
