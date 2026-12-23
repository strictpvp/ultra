// The land and the town copies: which baked place a spot in the world shows, and how high the ground is.
//TILES
const vec2 ORG=vec2(-1280.,-960.);
bool source(inout vec3 p){               // world place -> baked place; false outside the districts
    ivec2 t=ivec2(floor((p.xz-ORG)/64.));if(t.x<0||t.y<0||t.x>39||t.y>29)return false;
    ivec3 m=ivec3(round(TILEAT(t)*255.));if(m.r==0)return false;
    int c=m.r-1;p-=vec3(ORG.x+float(t.x)*64.-SRCX[c%5],LEVEL[m.b],ORG.y+float(t.y)*64.+(c<5?64.:0.));return abs(p.x)<144.;
}
vec2 landNode(ivec2 q){vec3 c=round(LANDAT(q)*255.);return vec2((c.r*256.+c.g)/256.-32.,c.b/255.);}
vec2 landBoth(vec2 w){vec2 g=clamp((w-ORG)/8.,vec2(0.),vec2(319.99,239.99));ivec2 i=ivec2(g);g-=vec2(i);return mix(mix(landNode(i),landNode(i+ivec2(1,0)),g.x),mix(landNode(i+ivec2(0,1)),landNode(i+1),g.x),g.y);}
float landAt(vec2 w){return landBoth(w).x;}
float dropAt(vec2 w){return landBoth(w).y;}
