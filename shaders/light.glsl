// Shared sun, sky and colour encoding. The main target holds linear light as (c/RANGE)^(1/2.2);
// its alpha is the share of light that remains when the sun is blocked by the character.
const vec3 SUN=normalize(vec3(.66,.44,.40));
const vec3 SUN_COL=vec3(1.,.80,.60)*3.1;
const float RANGE=4.;
const float FILL=1.45;           // extra light from the sky and the walls
const vec3 OPEN=vec3(.40,.43,.52);// light of the open sky, before FILL
const float SEA=-9.;
vec3 enc(vec3 c){return pow(clamp(c/RANGE,0.,1.),vec3(1./2.2));}
vec3 dec(vec3 c){return pow(c,vec3(2.2))*RANGE;}
vec3 lin(vec3 c){return pow(c,vec3(2.2));}
float p5(float x){x=clamp(x,0.,1.);return x*x*x*x*x;}        // pow() of a rounding error below zero is NaN
float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
vec3 ambient(vec3 n){
    vec3 up=vec3(.50,.56,.74),side=vec3(.62,.50,.50),down=vec3(.40,.30,.22);
    vec3 a=mix(side,n.y>0.?up:down,abs(n.y));
    return a*.62+vec3(.30,.17,.08)*max(0.,dot(n,normalize(vec3(SUN.x,0.,SUN.z))))*.5;
}
vec3 skyBase(vec3 d){
    float y=max(d.y,0.),s=max(dot(d,SUN),0.);
    float side=clamp(dot(normalize(d.xz+1e-5),normalize(SUN.xz))*.5+.5,0.,1.);
    vec3 zen=vec3(.115,.235,.50),mid=vec3(.42,.46,.62);
    vec3 hor=mix(vec3(.62,.46,.50),vec3(1.28,.80,.52),pow(side,1.6));
    vec3 c=mix(hor,mid,smoothstep(0.,.24,y));
    c=mix(c,zen,smoothstep(.10,.85,y));
    return c+vec3(1.,.55,.25)*(.55*pow(s,8.)+.9*pow(s,64.));
}
float ggx(vec3 n,vec3 v,vec3 l,float r){
    vec3 h=normalize(v+l);float a=r*r,a2=a*a;
    float nh=max(dot(n,h),0.),nv=max(dot(n,v),.001),nl=max(dot(n,l),0.),vh=max(dot(v,h),0.);
    float d=nh*nh*(a2-1.)+1.;float k=(r+1.)*(r+1.)/8.;
    float D=a2/(3.14159*d*d),G=1./((nv*(1.-k)+k)*(nl*(1.-k)+k));
    return D*G*.25*nl*(.04+.96*p5(1.-vh));
}
