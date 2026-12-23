// Is the way to the sun free? A ray through the columns of the town (NearSampler) and of the land outside (FarSampler), see shade.py.
// It walks over the coarse pictures as long as it passes above everything in them, and looks closer only where it might hit.
uniform sampler2D NearSampler;
uniform sampler2D FarSampler;
const float CELL[4]=float[4](.125,.5,2.,8.);
const ivec2 PART[4]=ivec2[4](ivec2(0),ivec2(0,1024),ivec2(576,1024),ivec2(720,1024));
float sunRay(vec3 o,vec3 d,float far,int fine){              // 1 free, 0 blocked; o in the world
    vec2 inv=1./(d.xz+vec2(lessThan(abs(d.xz),vec2(1e-5)))*1e-5);float t=0.,base=0.;int lv=2;ivec2 tile=ivec2(-9);bool town=false;vec2 at=vec2(0.);
    for(int i=0;i<72;i++){
        vec3 p=o+d*t;ivec2 n=ivec2(floor((p.xz-ORG)*.015625));
        if(n!=tile){                                         // another square of 64 m: a copy of a district, or open land
            tile=n;town=false;if(any(lessThan(n,ivec2(0)))||n.x>39||n.y>29)return 1.;
            ivec3 m=ivec3(round(TILEAT(n)*255.));if(m.r>0){town=true;int c=m.r-1;at=vec2(SRCX[c%5]+144.,c<5?0.:64.);base=LEVEL[m.b];}
        }
        vec2 w=ORG+vec2(n)*64.,q=p.xz-w,k;float y,te,s,u;vec3 c;bool in_=town&&at.x+q.x>=0.&&at.x+q.x<288.;int l=lv;
        if(in_){
            s=CELL[l];u=CELL[min(l+1,3)];k=floor(q/s);c=round(texelFetch(NearSampler,PART[l]+ivec2((at+k*s)/s+.01),0).rgb*255.);y=p.y-base;if(y>43.)return 1.;
            vec2 e=((k+step(vec2(0.),d.xz))*s-q)*inv;te=max(min(e.x,e.y),0.)+.0012;c*=1./6.;
        }else{
            l=min(l,2);s=l==0?1.:l==1?4.:8.;u=l==0?4.:8.;ivec2 g=n*64+ivec2(floor(q));c=round(texelFetch(FarSampler,l==0?g:l==1?ivec2(2560,0)+g/4:ivec2(2560,480)+g/8,0).rgb*255.);k=floor(q/s);
            vec2 e=((k+step(vec2(0.),d.xz))*s-q)*inv;te=max(min(e.x,e.y),0.)+.002;
            y=c.r+c.b<.5?0.:p.y-landNode(g/8).x+16.;c*=.25;
        }
        bool hit=c.r>0.&&y<c.r||y+d.y*te>c.g&&y<c.b;
        if(!hit){t+=te;if(t>far)return 1.;lv=l;if(floor((k+.5)*s/u)!=floor((q+d.xz*te)/u))lv=min(l+1,3);}      // up again only when the larger square is left as well
        else if(l<=(in_?fine:0))return 0.;
        else lv=l-1;
    }
    return 0.;
}
float hills(vec3 o,vec3 d,float r){                          // the hills themselves, only while the light is low
    if(d.y>.42)return 1.;float s=1.,t=26.*(1.+r*.5);
    for(int i=0;i<8;i++){vec3 p=o+d*t;ivec2 g=ivec2((p.xz-ORG)*.125);if(p.y>168.||any(lessThan(g,ivec2(0)))||g.x>319||g.y>239)break;s=min(s,1.-smoothstep(1.5,4.+t*.02,landNode(g).x-p.y));if(s<=0.)break;t*=1.55;}
    return s;
}
