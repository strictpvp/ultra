// Bends and turns shared by the player, the people and the preview (rig/rig.py).
vec4 qmul(vec4 a,vec4 b){return vec4(a.w*b.xyz+b.w*a.xyz+cross(a.xyz,b.xyz),a.w*b.w-dot(a.xyz,b.xyz));}
vec3 qrot(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
vec4 swing(vec2 t){float a=length(t);return a<1e-5?vec4(0.,0.,0.,1.):vec4(vec3(t.y,0.,-t.x)/a*sin(a*.5),cos(a*.5));}
vec4 spin(float a){return vec4(0.,sin(a*.5),0.,cos(a*.5));}
vec4 turn(vec3 t){return qmul(swing(t.xy),spin(t.z));}
vec3 arc(float l,float a,vec2 t){float h=length(t);if(h<1e-4)return vec3(0.,l+a,0.);float r=a/h;vec2 e=t/h*r*(1.-cos(h));return vec3(e.x,l+r*sin(h),e.y);}
