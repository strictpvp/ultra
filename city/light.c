/* Light that does not depend on the hour, for light.py: how much sky a place sees and what the lamps give it, both with what the
   walls hand on. Rays go against the faces of the town (two triangles each) through a tree of boxes. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct{float lo[3],hi[3];int a,n;}Node;                              /* n > 0: faces a..a+n; n = 0: children a, a+1 */
static Node*T;static int NT;static int*ID;static const float*Q;static const uint8_t*KIND;
static float*CEN;static int AX;
static int by(const void*a,const void*b){float x=CEN[*(const int*)a*3+AX],y=CEN[*(const int*)b*3+AX];return x<y?-1:x>y;}
static void grow(int k,int a,int n){
    Node*t=T+k;for(int i=0;i<3;i++){t->lo[i]=1e9f;t->hi[i]=-1e9f;}
    for(int f=a;f<a+n;f++)for(int c=0;c<4;c++)for(int i=0;i<3;i++){float v=Q[ID[f]*12+c*3+i];if(v<t->lo[i])t->lo[i]=v;if(v>t->hi[i])t->hi[i]=v;}
    if(n<=4){t->a=a;t->n=n;return;}
    float lo[3]={1e9f,1e9f,1e9f},hi[3]={-1e9f,-1e9f,-1e9f};for(int f=a;f<a+n;f++)for(int i=0;i<3;i++){float v=CEN[ID[f]*3+i];if(v<lo[i])lo[i]=v;if(v>hi[i])hi[i]=v;}
    AX=0;for(int i=1;i<3;i++)if(hi[i]-lo[i]>hi[AX]-lo[AX])AX=i;
    qsort(ID+a,n,sizeof(int),by);int m=n/2,c=NT;NT+=2;t->a=c;t->n=0;grow(c,a,m);grow(c+1,a+m,n-m);
}
void build(int n,const float*q,const uint8_t*kind){                          /* kind 0 solid, 1 leaf, 2 lets light through */
    Q=q;KIND=kind;free(T);free(ID);T=malloc(sizeof(Node)*(2*n+2));ID=malloc(sizeof(int)*n);CEN=malloc(sizeof(float)*3*n);int k=0;
    for(int f=0;f<n;f++){for(int i=0;i<3;i++)CEN[f*3+i]=(q[f*12+i]+q[f*12+3+i]+q[f*12+6+i]+q[f*12+9+i])*.25f;if(kind[f]!=2)ID[k++]=f;}
    NT=1;grow(0,0,k);free(CEN);
}
static inline uint32_t rnd(uint32_t*s){*s^=*s<<13;*s^=*s>>17;*s^=*s<<5;return *s;}
/* where chance begins for a point: from the place itself, not from its number, so that it gets the same light whatever else is worked out with it */
static inline uint32_t start(const float*p,const float*n,uint32_t k){for(int i=0;i<6;i++){int v=(int)lrintf((i<3?p[i]:n[i-3])*1e4f);k=(k^(uint32_t)v)*2654435761u;k^=k>>15;}return k?k:1;}
static inline float rf(uint32_t*s){return (rnd(s)>>8)*(1.f/16777216.f);}
static inline int tri(const float*a,const float*b,const float*c,const float*o,const float*d,float*t,float*u,float*v){
    float e[3],g[3],h[3],q[3],k[3];for(int i=0;i<3;i++){e[i]=b[i]-a[i];g[i]=c[i]-a[i];q[i]=o[i]-a[i];}
    h[0]=d[1]*g[2]-d[2]*g[1];h[1]=d[2]*g[0]-d[0]*g[2];h[2]=d[0]*g[1]-d[1]*g[0];float det=e[0]*h[0]+e[1]*h[1]+e[2]*h[2];if(fabsf(det)<1e-12f)return 0;
    float f=1.f/det,U=f*(q[0]*h[0]+q[1]*h[1]+q[2]*h[2]);if(U<0||U>1)return 0;k[0]=q[1]*e[2]-q[2]*e[1];k[1]=q[2]*e[0]-q[0]*e[2];k[2]=q[0]*e[1]-q[1]*e[0];
    float V=f*(d[0]*k[0]+d[1]*k[1]+d[2]*k[2]);if(V<0||U+V>1)return 0;float w=f*(g[0]*k[0]+g[1]*k[1]+g[2]*k[2]);if(w<1e-3f||w>=*t)return 0;*t=w;*u=U;*v=V;return 1;
}
/* nearest face, or any (then the answer is 0 at once); s, w: place on the face along 1->2 and 1->0 */
static int shoot(const float*o,const float*d,float far,int any,uint32_t*rs,float*T_,float*s,float*w){
    int st[64],n=0,best=-1;float t=far,inv[3];for(int i=0;i<3;i++)inv[i]=1.f/(fabsf(d[i])<1e-9f?1e-9f:d[i]);st[n++]=0;
    while(n){
        const Node*k=T+st[--n];float a=0,b=t;for(int i=0;i<3;i++){float x=(k->lo[i]-o[i])*inv[i],y=(k->hi[i]-o[i])*inv[i];if(x>y){float z=x;x=y;y=z;}if(x>a)a=x;if(y<b)b=y;}
        if(a>b)continue;
        if(!k->n){int c=k->a;const Node*l=T+c;int ax=0;float g=0;for(int i=0;i<3;i++){float m=fabsf(l[1].lo[i]-l[0].lo[i]);if(m>g){g=m;ax=i;}}int first=(l[0].lo[ax]<l[1].lo[ax])==(d[ax]>0)?0:1;st[n++]=c+1-first;st[n++]=c+first;continue;}
        for(int f=k->a;f<k->a+k->n;f++){int q=ID[f];const float*P=Q+q*12;float u,v,z=t;int h=0;
            if(tri(P+3,P+6,P,o,d,&z,&u,&v))h=1;else if(tri(P+9,P,P+6,o,d,&z,&u,&v)){h=1;u=1-u;v=1-v;}
            if(!h||KIND[q]==1&&rf(rs)<.45f)continue;
            if(any)return 0;
            t=z;best=q;*s=u;*w=v;}
    }
    *T_=t;return best;
}
/* one point: lamps seen directly */
static void lamps(const float*p,const float*n,int m,const float*L,const int*cell,const int*list,const int*dim,uint32_t*rs,float*out){
    out[0]=out[1]=out[2]=0;int cx=(int)floorf((p[0]+160)/8),cz=(int)floorf((p[2]+80)/8);if(cx<0||cz<0||cx>=dim[0]||cz>=dim[1])return;
    int c=cz*dim[0]+cx,b[10];float w[10];int k=0;
    for(int i=cell[c];i<cell[c+1];i++){const float*l=L+list[i]*10;float d[3]={l[0]-p[0],l[1]-p[1],l[2]-p[2]},r2=d[0]*d[0]+d[1]*d[1]+d[2]*d[2];if(r2>196||r2<1e-4f)continue;
        float r=sqrtf(r2),a=(d[0]*n[0]+d[1]*n[1]+d[2]*n[2])/r,e=-(d[0]*l[3]+d[1]*l[4]+d[2]*l[5])/r;if(a<=0||e<=0)continue;
        float g=a*e/(r2+.15f)*(1-r2/196),v=g*(l[6]+l[7]+l[8]);if(v<.004f)continue;
        int j;if(k<10)j=k++;else{j=9;if(v<=w[9])continue;}
        while(j>0&&w[j-1]<v){w[j]=w[j-1];b[j]=b[j-1];j--;}w[j]=v;b[j]=list[i];}
    for(int i=0;i<k;i++){const float*l=L+b[i]*10;float q=l[9],d[3]={l[0]-p[0]+(rf(rs)-.5f)*q,l[1]-p[1],l[2]-p[2]+(rf(rs)-.5f)*q},o[3],r=sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]),t,s,z;for(int j=0;j<3;j++){d[j]/=r;o[j]=p[j]+n[j]*.012f;}
        if(shoot(o,d,r-.12f,1,rs,&t,&s,&z)<0){float g=w[i]/(l[6]+l[7]+l[8]);for(int j=0;j<3;j++)out[j]+=g*l[6+j];}}
}
/* direct part for points (place, way): 3 lamp numbers each */
void direct(int n,const float*P,const float*N,int m,const float*L,const int*cell,const int*list,const int*dim,float*out){
    #pragma omp parallel for schedule(dynamic,2048)
    for(int i=0;i<n;i++){uint32_t s=start(P+3*i,N+3*i,77u);rnd(&s);lamps(P+3*i,N+3*i,m,L,cell,list,dim,&s,out+3*i);}
}
/* what comes from all round: map = light on the pages (size x size x 4: lamps, sky), uv = where a face lies on them, page < 0: not there */
void gather(int n,const float*P,const float*N,int rays,const float*map,int size,const float*uv,const int*page,const float*col,float*out){
    #pragma omp parallel for schedule(dynamic,2048)
    for(int i=0;i<n;i++){
        const float*p=P+3*i,*N_=N+3*i;uint32_t s=start(p,N_,13u);rnd(&s);rnd(&s);float a[4]={0,0,0,0},X[3],Y[3],o[3],r0=rf(&s),r1=rf(&s);
        float h[3]={0,0,0};h[fabsf(N_[1])>.9f?0:1]=1;X[0]=h[1]*N_[2]-h[2]*N_[1];X[1]=h[2]*N_[0]-h[0]*N_[2];X[2]=h[0]*N_[1]-h[1]*N_[0];float l=sqrtf(X[0]*X[0]+X[1]*X[1]+X[2]*X[2]);for(int j=0;j<3;j++){X[j]/=l;o[j]=p[j]+N_[j]*.012f;}
        Y[0]=N_[1]*X[2]-N_[2]*X[1];Y[1]=N_[2]*X[0]-N_[0]*X[2];Y[2]=N_[0]*X[1]-N_[1]*X[0];
        for(int k=0;k<rays;k++){
            float u=(k+r0)/rays,v=fmodf(k*.61803399f+r1,1.f)*6.2831853f,r=sqrtf(u),x=r*cosf(v),y=r*sinf(v),z=sqrtf(1-u),d[3],t,S,W;for(int j=0;j<3;j++)d[j]=X[j]*x+Y[j]*y+N_[j]*z;
            int f=shoot(o,d,300.f,0,&s,&t,&S,&W);
            if(f<0){a[3]+=d[1]>-.02f?1.f:.35f;continue;}
            if(page[f]<0){a[3]+=.06f*(o[1]+d[1]*t>-.2f);continue;}
            const float*q=uv+f*8;float U=q[2]+(q[4]-q[2])*S+(q[0]-q[2])*W,V=q[3]+(q[5]-q[3])*S+(q[1]-q[3])*W;int ix=(int)(U*size),iy=(int)(V*size);ix=ix<0?0:ix>=size?size-1:ix;iy=iy<0?0:iy>=size?size-1:iy;
            const float*g=map+(((size_t)page[f]*size+iy)*size+ix)*4,*c=col+f*3;for(int j=0;j<3;j++)a[j]+=g[j]*c[j];a[3]+=g[3]*(c[0]+c[1]+c[2])*.3333f;
        }
        for(int j=0;j<4;j++)out[4*i+j]=a[j]/rays;
    }
}
/* which points lie inside a piece of furniture or right behind one: nearly all they see are backs of faces (nm: their ways) or something closer than 12 cm */
void buried(int n,const float*P,const float*N,const float*nm,uint8_t*out){
    #pragma omp parallel for schedule(dynamic,2048)
    for(int i=0;i<n;i++){
        const float*p=P+3*i,*N_=N+3*i;uint32_t s=start(p,N_,91u);rnd(&s);int bad=0;const int R=20;
        for(int k=0;k<R;k++){float d[3],o[3],l=0,t,S,W;for(int j=0;j<3;j++){d[j]=rf(&s)*2-1;l+=d[j]*d[j];}l=sqrtf(l)+1e-6f;float m=0;for(int j=0;j<3;j++){d[j]=d[j]/l+N_[j]*1.05f;m+=d[j]*d[j];}m=sqrtf(m);for(int j=0;j<3;j++){d[j]/=m;o[j]=p[j]+N_[j]*.012f;}
            int f=shoot(o,d,300.f,0,&s,&t,&S,&W);if(f<0)continue;const float*g=nm+f*3;bad+=t<.12f||d[0]*g[0]+d[1]*g[1]+d[2]*g[2]>0;}
        out[i]=bad>=R*7/10;
    }
}
/* columns of the town: bytes of a nx x nz x ny grid that a face touches; points lie a little behind the face */
void columns(int n,const float*q,const float*nm,float step,float ystep,int nx,int nz,int ny,float z0,uint8_t*g){
    #pragma omp parallel for schedule(dynamic,512)
    for(int f=0;f<n;f++){const float*P=q+f*12,*N=nm+f*3;float a=0,b=0;for(int i=0;i<3;i++){float x=P[6+i]-P[3+i],y=P[i]-P[3+i];a+=x*x;b+=y*y;}
        a=sqrtf(a);b=sqrtf(b);if(a<.07f||b<.07f)continue;int A=(int)(a/.06f)+1,B=(int)(b/.06f)+1;float in=fabsf(N[1])>.7f?.02f:.09f;
        for(int i=0;i<A;i++)for(int j=0;j<B;j++){float s=(i+.5f)/A,t=(j+.5f)/B,p[3];for(int k=0;k<3;k++)p[k]=(P[3+k]*(1-s)+P[6+k]*s)*(1-t)+(P[k]*(1-s)+P[9+k]*s)*t-N[k]*in;
            int x=(int)floorf((p[0]+144)/step),z=(int)floorf((p[2]-z0)/step),y=(int)floorf(p[1]/ystep);if(x<0||z<0||x>=nx||z>=nz||y>=ny)continue;if(y<0)y=0;g[((size_t)z*nx+x)*ny+y]=1;}}
}
/* is the way free? for tools/suntest.py */
void rays(int n,const float*P,const float*D,float far,uint8_t*out){
    #pragma omp parallel for schedule(dynamic,1024)
    for(int i=0;i<n;i++){uint32_t s=(uint32_t)i*2654435761u+5u;float t,a,b;rnd(&s);out[i]=shoot(P+3*i,D+3*i,far,1,&s,&t,&a,&b)<0;}
}
