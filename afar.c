// Which parts of the far town can be seen from where. The near town hides them (sight.c), and further out they hide each other: they are loaded once more, as a town of their own, into a second copy of this library.
#include "sight.c"
static const float*FROM;                       // from what distance on each of them is surely there
void surely(const float*from){FROM=from;}
int blocked(const float*o,const float*d,float to){
    int st[64],sp=0;st[sp++]=0;float inv[3];for(int c=0;c<3;c++)inv[c]=1/(fabsf(d[c])<1e-9f?1e-9f:d[c]);
    while(sp){Node*q=nd+st[--sp];float a=0,b=to;for(int c=0;c<3;c++){float x=(q->lo[c]-o[c])*inv[c],y=(q->hi[c]-o[c])*inv[c];if(x>y){float t=x;x=y;y=t;}if(x>a)a=x;if(y<b)b=y;}if(a>b)continue;
        if(q->n){for(int i=q->a;i<q->a+q->n;i++){float t=quad(P+12*idx[i],o,d,to);if(t>FROM[idx[i]])return 1;}}else{st[sp++]=q->a;st[sp++]=q->a+1;}}
    return 0;
}
// nearest face that a ray meets from its front, further off than *t, and where
int meets(const float*o,const float*d,const float*M,const uint8_t*there,float*t){
    int st[64],sp=0,who=-1;float best=1e9f,inv[3];st[sp++]=0;for(int c=0;c<3;c++)inv[c]=1/(fabsf(d[c])<1e-9f?1e-9f:d[c]);
    while(sp){Node*q=nd+st[--sp];float a=*t,b=best;for(int c=0;c<3;c++){float x=(q->lo[c]-o[c])*inv[c],y=(q->hi[c]-o[c])*inv[c];if(x>y){float z=x;x=y;y=z;}if(x>a)a=x;if(y<b)b=y;}if(a>b)continue;
        if(q->n){for(int i=q->a;i<q->a+q->n;i++){int f=idx[i];if(!there[f]||M[3*f]*d[0]+M[3*f+1]*d[1]+M[3*f+2]*d[2]>=0)continue;float x=quad(P+12*f,o,d,best);if(x>*t+1e-3f&&x<best){best=x;who=f;}}}else{st[sp++]=q->a;st[sp++]=q->a+1;}}
    *t=best;return who;
}
float sure(int f){return FROM[f];}
typedef int(*Hit)(const float*,const float*,float);typedef int(*Meet)(const float*,const float*,const float*,const uint8_t*,float*);typedef float(*Sure)(int);
// One square. seen[group]=1 for whatever one of the rays meets, or if there is no place to look from.
// near: how far the near town surely reaches; first, count, face: the faces of a group; sum: their sizes added up; Q corners, M normals, wide: half the width of what turns to the eye, else 0; there: groups that can be drawn at all
// looks: how many rays go all round; OM, othere, og: normal, whether it can be there and group of every face of the far town as it was loaded
// then np single points T (x y z), each of the group tg: the sea and the grass
int horizon(const Town*w,Hit hit,float cx,float cz,float half,float y0,float y1,float near,int points,int tries,int ng,const int*first,const int*count,const int*face,const float*sum,const float*Q,const float*M,const float*wide,const uint8_t*there,uint8_t*seen,int np,const float*T,const int*tg,int looks,Meet meets_,Sure sure_,const float*OM,const uint8_t*othere,const int*og,uint32_t seed){
    float*v=malloc(12*points);uint32_t s=seed*2654435761u+12345u;if(!s)s=1;uint8_t*mark=calloc(w->nf+1,1);int nv=views(w,cx,cz,half,y0,y1,points,near,v,mark,&s),bk;
    #define FREE(L) (ray(w,o,d,L-.5f<near?L-.5f:near,mark,-1,&bk)<0&&!hit(o,d,L-.5f))
    for(int g=0;g<ng;g++){
        if(!nv){seen[g]=there[g];continue;}
        if(!there[g])continue;const float*S=sum+first[g];int n=count[g];float all=S[n-1];
        for(int k=0;k<tries;k++){
            float u=uf(&s)*all;int a=0,b=n-1;while(a<b){int m=(a+b)/2;if(S[m]<u)a=m+1;else b=m;}int f=face[first[g]+a];const float*o=v+3*(rnd(&s)%nv),*p=Q+12*f;float x=uf(&s),y=uf(&s),d[3],l=0;
            for(int i=0;i<3;i++)d[i]=(p[i]*(1-x)+p[3+i]*x)*(1-y)+(p[9+i]*(1-x)+p[6+i]*x)*y-o[i];
            if(wide[f]>0){float h=hypotf(d[0],d[2])+1e-6f,t=(uf(&s)*2-1)*wide[f]/h,e=d[0];d[0]-=d[2]*t;d[2]+=e*t;}else if(M[3*f]*d[0]+M[3*f+1]*d[1]+M[3*f+2]*d[2]>0)continue;
            for(int i=0;i<3;i++)l+=d[i]*d[i];l=sqrtf(l);if(l<1){seen[g]=1;break;}for(int i=0;i<3;i++)d[i]/=l;if(FREE(l)){seen[g]=1;break;}
        }
    }
    for(int k=0;k<np;k++){int g=tg[k];if(seen[g])continue;if(!nv){seen[g]=1;continue;}const float*o=v+3*(rnd(&s)%nv);float d[3],l=0;for(int i=0;i<3;i++){d[i]=T[3*k+i]-o[i];l+=d[i]*d[i];}l=sqrtf(l);if(l<1){seen[g]=1;continue;}for(int i=0;i<3;i++)d[i]/=l;if(FREE(l))seen[g]=1;}
    // and the way a picture is made: rays all round, most of them near the horizon. What may not be there yet is seen and does not hide what is behind it
    if(nv)for(int k=0;k<looks;k++){const float*o=v+3*(rnd(&s)%nv);float a=uf(&s)*6.2831853f,e=uf(&s)*2-1;e*=fabsf(e)*.95f;float c=sqrtf(1-e*e),d[3]={cosf(a)*c,e,sinf(a)*c},t=0;
        for(int again=0;again<6;again++){int f=meets_(o,d,OM,othere,&t);if(f<0)break;if(ray(w,o,d,t-.5f<near?t-.5f:near,mark,-1,&bk)>=0)break;if(og[f]>=0)seen[og[f]]=1;if(t>sure_(f))break;}}
    free(v);free(mark);return nv;
}
