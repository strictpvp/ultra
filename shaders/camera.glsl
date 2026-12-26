// The player's real eye is only the pivot; everything is drawn through this one matrix. A small ball is pushed sideways and back
// through the distances to the walls, so the camera slides along them and never gets inside.
float wallAt(ivec3 c){return texelFetch(Sampler0,sheet+slot(14+c.y/3)+c.xz,0)[c.y%3];}
bool roofs_=false;                           // above the last of those layers another map: how high one stands there, and how far it is to anything higher
float roof(ivec2 c,float y){
    vec2 t=round(texelFetch(Sampler0,sheet+slot(13)+clamp(c,ivec2(0),ivec2(575,255)),0).gb*255.);float a=t.x*.16,h=y-a,d=floor(t.y*.5)*.02;
    bool cover=mod(t.y,2.)>.5;if(cover&&h>2.75)return h-2.65;
    if(h<.3||cover&&h>2.15)return -9.;
    return cover?min(min(h,d),2.4-h):h>3.3?h:min(h,d);
}
float wall(vec3 p){
    if(!source(p))return 2.55;
    if(roofs_){vec2 g=(p.xz+vec2(144.,64.))*2.-.5,f=fract(g);ivec2 i=ivec2(floor(g));
        vec4 v=vec4(roof(i,p.y),roof(i+ivec2(1,0),p.y),roof(i+ivec2(0,1),p.y),roof(i+1,p.y)),n=max(v.yxwz,v.zwxy)-.5;n=max(n,v.wzyx-.71);v=mix(v,n,lessThan(v,vec4(-8.)));    // a place inside a wall: the open one beside it, half a metre less
        return clamp(mix(mix(v.x,v.y,f.x),mix(v.z,v.w,f.x),f.y),0.,2.55);}
    vec3 g=clamp((p-vec3(-144.,0.,-64.))*2.-.5,vec3(0.),vec3(574.99,16.99,254.99));ivec3 i=ivec3(g);vec3 f=g-vec3(i);const ivec2 e=ivec2(0,1);
    return mix(mix(mix(wallAt(i),wallAt(i+e.yxx),f.x),mix(wallAt(i+e.xxy),wallAt(i+e.yxy),f.x),f.z),
               mix(mix(wallAt(i+e.xyx),wallAt(i+e.yyx),f.x),mix(wallAt(i+e.xyy),wallAt(i+1),f.x),f.z),f.y)*2.55;
}
float open(vec3 p){                         // one number instead of eight, a little too small: enough as long as the walls are far
    if(roofs_)return 0.;
    if(!source(p))return 2.1;
    return wallAt(ivec3(clamp((p-vec3(-144.,0.,-64.))*2.,vec3(0.),vec3(575.99,17.99,255.99))))*2.55-.45;
}
float sweep(vec3 o,vec3 d,float far,float r,int n){       // runs for every corner that is drawn, so it has to be cheap
    float t=0.;for(int i=0;i<n;i++){vec3 p=o+d*t;float h=open(p)-r;if(h<.35)h=wall(p)-r;if(h<.012)break;t+=h;if(t>=far)return far;}
    return t;
}
float floorAt(vec3 o){                      // the ground, or the bridge or pier one is on
    float h=landAt(o.xz);for(int i=0;i<DECKS;i++)if(o.y>DECKY[i]&&all(greaterThan(o.xz,DECK[i].xy))&&all(lessThan(o.xz,DECK[i].zw)))h=max(h,DECKY[i]);return h;
}
mat4 view(int mode,vec3 eye){       // eye: the pivot in the town
    mat3 V=mat3(ModelViewMat);vec3 c=vec3(0.);
    if(mode==1||mode==3||mode==4){
        vec3 back=transpose(V)*vec3(0.,0.,1.),right=transpose(V)*vec3(1.,0.,0.);bool car=mode==3;
        vec3 o=eye+vec3(0.,car?.55:.06,0.),q_=o;roofs_=source(q_)&&q_.y>9.4;float far=car?5.4:2.05-.25*back.y*back.y,s=car?0.:sweep(o,right,.76,.26,14);         // it keeps further from the wall beside it than from the one behind: along a wall the way back is free
        o+=right*s;float t=sweep(o,back,far,roofs_?.10:car?.24:.20,28),up=car?smoothstep(3.4,1.2,t):0.;if(up>0.)o.y+=min(up,sweep(o+back*t,vec3(0.,1.,0.),1.,.25,6));      // with a wall behind it looks over the roof, never from inside the car. The distances are half a metre apart, so with less room than this it gets into walls
        if(back.y<0.)t=min(t,max(0.,(o.y-floorAt(o)-.22)/-back.y));
        c=o+back*t-eye;
    }
    return mat4(vec4(V[0],0.),vec4(V[1],0.),vec4(V[2],0.),vec4(-(V*c),1.));
}
mat4 lens(int mode){mat4 P=ProjMat;if(mode>0){float k=(mode==4?ZOOM:mode==5?CLOSE:1.)/SPARE;P[0][0]*=k;P[1][1]*=k;}return P;}
