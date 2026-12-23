// The part of the picture that can hold something, from balls in the world: one triangle over the rectangle round them. Nothing in it: no pixels at all.
vec2 lo_=vec2(1e9),hi_=vec2(-1e9);mat4 toClip;
void ball(vec3 c,float r){                  // c from the pivot, metres
    vec4 q=toClip*vec4(c,1.);vec2 k=vec2(length(vec3(toClip[0].x,toClip[1].x,toClip[2].x)),length(vec3(toClip[0].y,toClip[1].y,toClip[2].y)))*r;
    if(q.w<-r)return;if(q.w<r*1.2+.03){lo_=vec2(-1.);hi_=vec2(1.);return;}
    vec2 a=q.xy-k,b=q.xy+k,n=vec2(q.w-r,q.w+r);lo_=min(lo_,min(a/n.x,a/n.y));hi_=max(hi_,max(b/n.x,b/n.y));
}
void cover(){
    vec2 a=max(lo_,vec2(-1.)),b=min(hi_,vec2(1.));if(any(lessThanEqual(b,a))){gl_Position=vec4(2.,2.,2.,1.);return;}
    bvec2 back=lessThan(a+b,vec2(0.));vec2 t=vec2(at_());if(back.x!=back.y)t=t.yx;gl_Position=vec4(mix(a+(b-a)*t,b-(b-a)*t,back),0.,1.);      // the half of the triangle beside the rectangle points to the nearer edge of the picture, where most of it is cut off
}
vec3 fromBody(vec3 v){float c=cos(feet.w),s=sin(feet.w);return feet.xyz+vec3(v.x*c-v.z*s,v.y,v.x*s+v.z*c)*PX;}
const float MIDS[8]=float[8](6.,4.,6.,6.,2.4,2.4,4.,4.);const float BALLS[8]=float[8](9.4,8.,9.9,9.9,6.4,6.4,8.6,8.6);
vec3 middle(int i){return bA[i].xyz+qrot(vec4(bQ[i].xyz,sqrt(max(0.,1.-dot(bQ[i].xyz,bQ[i].xyz)))),vec3(0.,MIDS[i],0.));}
