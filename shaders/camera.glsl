// The player's real eye is only the pivot; everything is drawn through this one matrix. A small ball is pushed sideways and back
// through the distances to the walls, so the camera slides along them and never gets inside.
float wallAt(ivec3 c){return texelFetch(Sampler0,sheet+slot(14+c.y/3)+c.xz,0)[c.y%3];}
float wall(vec3 p){
    if(!source(p))return 2.55;
    vec3 g=clamp((p-vec3(-144.,0.,-64.))*2.-.5,vec3(0.),vec3(574.99,16.99,254.99));ivec3 i=ivec3(g);vec3 f=g-vec3(i);const ivec2 e=ivec2(0,1);
    return mix(mix(mix(wallAt(i),wallAt(i+e.yxx),f.x),mix(wallAt(i+e.xxy),wallAt(i+e.yxy),f.x),f.z),
               mix(mix(wallAt(i+e.xyx),wallAt(i+e.yyx),f.x),mix(wallAt(i+e.xyy),wallAt(i+1),f.x),f.z),f.y)*2.55;
}
float open(vec3 p){                         // one number instead of eight, a little too small: enough as long as the walls are far
    if(!source(p))return 2.1;
    return wallAt(ivec3(clamp((p-vec3(-144.,0.,-64.))*2.,vec3(0.),vec3(575.99,17.99,255.99))))*2.55-.45;
}
float sweep(vec3 o,vec3 d,float far,float r,int n){       // runs for every corner that is drawn, so it has to be cheap
    float t=0.;for(int i=0;i<n;i++){vec3 p=o+d*t;float h=open(p)-r;if(h<.35)h=wall(p)-r;if(h<.012)break;t+=h;if(t>=far)return far;}
    return t;
}
mat4 view(int mode,vec3 eye){       // eye: the pivot in the town
    mat3 V=mat3(ModelViewMat);vec3 c=vec3(0.);
    if(mode==1||mode>2){
        vec3 back=transpose(V)*vec3(0.,0.,1.),right=transpose(V)*vec3(1.,0.,0.);bool car=mode==3;
        vec3 o=eye+vec3(0.,car?.55:.06,0.);float far=car?5.4:2.05-.25*back.y*back.y,s=car?0.:sweep(o,right,.46,.16,5);
        o+=right*s;float t=sweep(o,back,far,.16,12);if(car)o.y+=1.0*smoothstep(3.4,1.2,t);      // with a wall behind it looks over the roof, never from inside the car
        if(back.y<0.)t=min(t,max(0.,(o.y-landAt(o.xz)-.22)/-back.y));
        c=o+back*t-eye;
    }
    return mat4(vec4(V[0],0.),vec4(V[1],0.),vec4(V[2],0.),vec4(-(V*c),1.));
}
mat4 lens(int mode){mat4 P=ProjMat;if(mode>0){float k=(mode==4?ZOOM:1.)/SPARE;P[0][0]*=k;P[1][1]*=k;}return P;}
