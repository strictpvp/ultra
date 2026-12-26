// Which pieces of the town can be seen from where. Rays against the source town, laid out through the table of tiles.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
typedef struct{float lo[3],hi[3];int a,n;}Node;            // n>0: faces a..a+n, else children a, a+1
static int NQ;static const float*P;static int*idx;static Node*nd;static int nn;static float*cb;
static void build(int k,int a,int n){
    Node*q=nd+k;for(int c=0;c<3;c++){q->lo[c]=1e9;q->hi[c]=-1e9;}float l[3]={1e9,1e9,1e9},h[3]={-1e9,-1e9,-1e9};
    for(int i=a;i<a+n;i++){const float*p=P+12*idx[i];for(int v=0;v<4;v++)for(int c=0;c<3;c++){float x=p[3*v+c];if(x<q->lo[c])q->lo[c]=x;if(x>q->hi[c])q->hi[c]=x;}for(int c=0;c<3;c++){float x=cb[3*idx[i]+c];if(x<l[c])l[c]=x;if(x>h[c])h[c]=x;}}
    for(int c=0;c<3;c++){q->lo[c]-=1e-4f;q->hi[c]+=1e-4f;}
    if(n<=4){q->a=a;q->n=n;return;}
    // binned surface area
    int bc=-1,bs=0;float best=1e30;
    for(int c=0;c<3;c++){float w=h[c]-l[c];if(w<1e-5)continue;int cnt[16]={0};float bl[16][3],bh[16][3];for(int b=0;b<16;b++)for(int d=0;d<3;d++){bl[b][d]=1e9;bh[b][d]=-1e9;}
        for(int i=a;i<a+n;i++){int b=(int)((cb[3*idx[i]+c]-l[c])/w*15.999f);cnt[b]++;const float*p=P+12*idx[i];for(int v=0;v<4;v++)for(int d=0;d<3;d++){float x=p[3*v+d];if(x<bl[b][d])bl[b][d]=x;if(x>bh[b][d])bh[b][d]=x;}}
        for(int s=1;s<16;s++){float A[2]={0,0};int m[2]={0,0};for(int side=0;side<2;side++){float u[3]={1e9,1e9,1e9},o[3]={-1e9,-1e9,-1e9};for(int b=side?s:0;b<(side?16:s);b++)if(cnt[b]){m[side]+=cnt[b];for(int d=0;d<3;d++){if(bl[b][d]<u[d])u[d]=bl[b][d];if(bh[b][d]>o[d])o[d]=bh[b][d];}}if(m[side]){float x=o[0]-u[0],y=o[1]-u[1],z=o[2]-u[2];A[side]=x*y+y*z+z*x;}}
            if(m[0]&&m[1]){float v=A[0]*m[0]+A[1]*m[1];if(v<best){best=v;bc=c;bs=s;}}}}
    int m=a;
    if(bc<0)m=a+n/2;else{float w=h[bc]-l[bc];int i=a,j=a+n-1;while(i<=j){int b=(int)((cb[3*idx[i]+bc]-l[bc])/w*15.999f);if(b<bs)i++;else{int t=idx[i];idx[i]=idx[j];idx[j]=t;j--;}}m=i;}
    int c=nn;nn+=2;q->a=c;q->n=0;build(c,a,m-a);build(c+1,m,a+n-m);
}
void init(int n,const float*p){NQ=n;P=p;idx=malloc(4*n);nd=malloc(sizeof(Node)*2*n+64);cb=malloc(12*n);for(int i=0;i<n;i++){idx[i]=i;for(int c=0;c<3;c++)cb[3*i+c]=(p[12*i+c]+p[12*i+3+c]+p[12*i+6+c]+p[12*i+9+c])*.25f;}nn=1;build(0,0,n);}
static inline float quad(const float*p,const float*o,const float*d,float far){       // two triangles
    for(int k=0;k<2;k++){const float*a=p,*b=p+3*(k+1),*c=p+3*(k+2);float e[3],f[3],h[3],s[3],q[3];for(int i=0;i<3;i++){e[i]=b[i]-a[i];f[i]=c[i]-a[i];s[i]=o[i]-a[i];}
        h[0]=d[1]*f[2]-d[2]*f[1];h[1]=d[2]*f[0]-d[0]*f[2];h[2]=d[0]*f[1]-d[1]*f[0];float D=e[0]*h[0]+e[1]*h[1]+e[2]*h[2];if(fabsf(D)<1e-9f)continue;D=1/D;
        float u=D*(s[0]*h[0]+s[1]*h[1]+s[2]*h[2]);if(u<-1e-4f||u>1.0001f)continue;q[0]=s[1]*e[2]-s[2]*e[1];q[1]=s[2]*e[0]-s[0]*e[2];q[2]=s[0]*e[1]-s[1]*e[0];
        float v=D*(d[0]*q[0]+d[1]*q[1]+d[2]*q[2]);if(v<-1e-4f||u+v>1.0002f)continue;float t=D*(f[0]*q[0]+f[1]*q[1]+f[2]*q[2]);if(t>1e-4f&&t<far)return t;}
    return -1;
}
// shop glass (2) turns into a painted room 42 m away, so nothing behind it counts from there on
// the frame of one tile: nearest face with t in (from,to) that is not see-through; see-through ones on the way are written down
static int trace(const float*o,const float*d,float from,float*to,const uint8_t*clear,int*through,float*tt,int*nt){
    int st[64],sp=0,hit=-1;st[sp++]=0;float inv[3];for(int c=0;c<3;c++)inv[c]=1/(fabsf(d[c])<1e-9f?1e-9f:d[c]);
    while(sp){Node*q=nd+st[--sp];float a=from,b=*to;for(int c=0;c<3;c++){float x=(q->lo[c]-o[c])*inv[c],y=(q->hi[c]-o[c])*inv[c];if(x>y){float t=x;x=y;y=t;}if(x>a)a=x;if(y<b)b=y;}if(a>b)continue;
        if(q->n){for(int i=q->a;i<q->a+q->n;i++){int f=idx[i];float t=quad(P+12*f,o,d,*to);if(t<from)continue;if(clear[f]==1||clear[f]==2&&t<44.f){if(*nt<24){through[*nt]=f;tt[(*nt)++]=t;}}else{*to=t;hit=f;}}}
        else{int k=q->a;float m=(nd[k].lo[0]+nd[k].hi[0]-nd[k+1].lo[0]-nd[k+1].hi[0])*d[0]+(nd[k].lo[2]+nd[k].hi[2]-nd[k+1].lo[2]-nd[k+1].hi[2])*d[2];if(m>0){st[sp++]=k;st[sp++]=k+1;}else{st[sp++]=k+1;st[sp++]=k;}}}
    return hit;
}
static inline uint32_t rnd(uint32_t*s){*s^=*s<<13;*s^=*s>>17;*s^=*s<<5;return *s;}
static inline float uf(uint32_t*s){return (rnd(s)>>8)*(1.f/16777216.f);}
typedef struct{int nx,nz;float x0,z0;const int*strip;const float*shift;const int*owner;const int*piece;const float*N;const uint8_t*clear;const int*inst;int npiece;const float*lim;const int*tm;int nf;}Town;      // nf: how many numbers there are in seen, or faces with tm
// lim[piece]: from how far it is worth showing
// inst[tile*npiece+piece] = number of that piece in the world or -1; owner[face] strip; a ray in world space marks what it meets
// with tm (number of a tile among those near by, or -1) single faces are marked in place of pieces: seen[tm*nf+face]
static inline int here(const Town*w,int t,int f){return w->tm?w->tm[t]<0||w->owner[f]<0?-1:w->tm[t]*w->nf+f:w->inst[t*w->npiece+w->piece[f]];}
static int ray(const Town*w,const float*o,const float*d,float len,uint8_t*seen,int want,int*back){
    float t=0;float x=o[0],z=o[2];int i=(int)floorf((x-w->x0)/64),j=(int)floorf((z-w->z0)/64);*back=0;
    float ix=1/(fabsf(d[0])<1e-9f?1e-9f:d[0]),iz=1/(fabsf(d[2])<1e-9f?1e-9f:d[2]);
    while(t<len){
        float bx=(w->x0+64*(i+(d[0]>0))-o[0])*ix,bz=(w->z0+64*(j+(d[2]>0))-o[2])*iz;float e=bx<bz?bx:bz;if(fabsf(d[0])<1e-9f)e=bz;if(fabsf(d[2])<1e-9f)e=bx;if(e>len)e=len;
        if(i>=0&&j>=0&&i<w->nx&&j<w->nz&&w->strip[i*w->nz+j]>=0){
            int k=i*w->nz+j;float q[3]={o[0]-w->shift[3*k],o[1]-w->shift[3*k+1],o[2]-w->shift[3*k+2]};float from=t-.02f,hitT;int th[24],nt=0;float tt[24];
            for(int again=0;again<4;again++){
                hitT=e+.02f;nt=0;int f=trace(q,d,from<1e-4f?1e-4f:from,&hitT,w->clear,th,tt,&nt);int g=-1;
                #define WHERE(F,G) {G=-1;int s=w->owner[F];if(s==w->strip[k]||s<0)G=here(w,k,F);else for(int a=-1;a<2&&G<0;a++)for(int b=-1;b<2;b++){int m=(i+a)*w->nz+j+b;if(i+a<0||j+b<0||i+a>=w->nx||j+b>=w->nz||w->strip[m]!=s)continue;if(fabsf(w->shift[3*m]-w->shift[3*k])+fabsf(w->shift[3*m+2]-w->shift[3*k+2])<.1f){G=here(w,m,F);break;}}}
                for(int n=0;n<nt;n++)if(tt[n]<=hitT){int u;WHERE(th[n],u);if(u>=0&&tt[n]<w->lim[w->piece[th[n]]])seen[u]=1;}
                if(f<0)break;
                WHERE(f,g);
                if(g>=0){if(hitT<w->lim[w->piece[f]])seen[g]=1;const float*nn_=w->N+3*f;*back=nn_[0]*d[0]+nn_[1]*d[1]+nn_[2]*d[2]>0;return g;}
                from=hitT+.01f;                       // a face that is not there in this place
            }
        }
        t=e+1e-3f;if(bx<bz)i+=d[0]>0?1:-1;else j+=d[2]>0?1:-1;
    }
    return -1;
}
// points of view in the cell that are not inside something
static int views(const Town*w,float cx,float cz,float half,float y0,float y1,int points,float reach,float*v,uint8_t*own,uint32_t*s){
    int nv=0;
    for(int tr=0;tr<points*6&&nv<points;tr++){
        float o[3]={cx+(uf(s)*2-1)*half,y0+uf(s)*(y1-y0),cz+(uf(s)*2-1)*half};int bad=0,b;
        for(int k=0;k<24;k++){float a=uf(s)*6.2831853f,y=uf(s)*1.6f-.8f,r=sqrtf(1-y*y);float d[3]={r*cosf(a),y,r*sinf(a)};ray(w,o,d,reach,own,-1,&b);bad+=b;}
        if(bad<=5)memcpy(v+3*nv++,o,12);
    }
    return nv;
}
// a ray from one of them at a place on a face, unless the face looks away or lies too far off
static void aimed(const Town*w,const float*o,int f,const float*sh,float reach,uint8_t*seen,uint32_t*s){
    const float*p=P+12*f,*n=w->N+3*f;float a=uf(s),b=uf(s),g[3],l=0;for(int i=0;i<3;i++){g[i]=(p[i]*(1-a)+p[3+i]*a)*(1-b)+(p[9+i]*(1-a)+p[6+i]*a)*b+sh[i]-o[i];l+=g[i]*g[i];}
    l=sqrtf(l);if(l<1e-3f||l>reach||l>w->lim[w->piece[f]]||n[0]*g[0]+n[1]*g[1]+n[2]*g[2]>0)return;for(int i=0;i<3;i++)g[i]/=l;int bk;ray(w,o,g,l+.05f,seen,-1,&bk);
}
// which of these faces (tile, face) can be seen from the cell; twice: at first few rays, then more at those whose group (numbers below ng) has shown up
int faces(const Town*w,float cx,float cz,float half,float y0,float y1,int points,int n,const int*tile,const int*face,const int*group,int ng,int few,int more,float reach,uint8_t*seen,uint32_t seed){
    float*v=malloc(12*points);uint32_t s=seed*2654435761u+12345u;if(!s)s=1;int most=0;for(int k=0;k<w->nx*w->nz;k++)if(w->tm[k]>=most)most=w->tm[k]+1;uint8_t*own=calloc((size_t)most*w->nf+1,1),*got=calloc(ng,1);int nv=views(w,cx,cz,half,y0,y1,points,reach,v,own,&s);
    if(nv)for(int turn=0;turn<2;turn++)for(int c=0;c<n;c++){long id=(long)w->tm[tile[c]]*w->nf+face[c];if(turn&&!got[group[c]])continue;
        for(int k=0;k<(turn?more:few)&&!seen[id];k++)aimed(w,v+3*(rnd(&s)%nv),face[c],w->shift+3*tile[c],reach,seen,&s);
        if(seen[id])got[group[c]]=1;}
    free(v);free(own);free(got);return nv;
}
// one cell: valid points of view, rays in all directions, then rays at the pieces near by; returns the number of valid points
int cell(const Town*w,float cx,float cz,float half,float y0,float y1,int points,int rays,int nc,const int*cand,const int*cf0,const int*cfn,const float*cshift,const int*faces,int aim,float reach,uint8_t*seen,uint32_t seed,int nb,const float*box,uint8_t*seenb,const int*grp,int ng,int few){
    float*v=malloc(12*points);uint32_t s=seed*2654435761u+12345u;if(!s)s=1;uint8_t*own=calloc(w->nf+1,1);int nv=views(w,cx,cz,half,y0,y1,points,reach,v,own,&s),b;
    for(int m=0;m<nv;m++)for(int k=0;k<rays;k++){float a=uf(&s)*6.2831853f,y=uf(&s);y=(y*2-1);y=y*fabsf(y)*.95f;float r=sqrtf(1-y*y);float d[3]={r*cosf(a),y,r*sinf(a)};ray(w,v+3*m,d,reach,seen,-1,&b);}
    // Most rays at what stands close by: a wall in a narrow lane is seen only from the few points in that lane. A few for everything at first; the rest only at those with something of the same part in sight: whoever sees nothing of a room need not look for each of its cups.
    if(nv){uint8_t*got=calloc(ng,1);for(int turn=0;turn<2;turn++)for(int c=0;c<nc;c++){if(seen[cand[c]]){got[grp[c]]=1;continue;}if(turn&&!got[grp[c]])continue;
        const float*q=P+12*faces[cf0[c]];int m=hypotf(q[0]+cshift[3*c]-cx,q[2]+cshift[3*c+2]-cz)<34.f?aim*3/2:80+8*cfn[c]<aim?80+8*cfn[c]:aim,e=few<m?few:m;
        for(int k=turn?e:0;k<(turn?m:e)&&!seen[cand[c]];k++)aimed(w,v+3*(rnd(&s)%nv),faces[cf0[c]+rnd(&s)%cfn[c]],cshift+3*c,reach,seen,&s);if(seen[cand[c]])got[grp[c]]=1;}
        free(got);}
    // loose things: a box x0 y0 z0 x1 y1 z1 and how far it is shown
    for(int c=0;c<nb;c++){const float*q=box+7*c;seenb[c]=!nv;
        for(int k=0;k<60&&!seenb[c];k++){const float*o=v+3*(rnd(&s)%nv);float g[3],l=0;for(int i=0;i<3;i++){g[i]=q[i]+uf(&s)*(q[3+i]-q[i])-o[i];l+=g[i]*g[i];}l=sqrtf(l);if(l>q[6])continue;if(l<.6f){seenb[c]=1;break;}for(int i=0;i<3;i++)g[i]/=l;int bk;if(ray(w,o,g,l-.12f,own,-1,&bk)<0)seenb[c]=1;}}
    free(v);free(own);return nv;
}
// what has changed: which of these faces (corners in the world, seen from both sides, from how far) can be seen from the cell
int open_(const Town*w,float cx,float cz,float half,float y0,float y1,int points,float reach,int n,const float*q,const float*far_,int tries,uint8_t*out,uint32_t seed){
    float*v=malloc(12*points);uint32_t s=seed*2654435761u+12345u;if(!s)s=1;uint8_t*own=calloc(w->nf+1,1);int nv=views(w,cx,cz,half,y0,y1,points,reach,v,own,&s),bk;
    if(nv)for(int f=0;f<n;f++)for(int k=0;k<tries&&!out[f];k++){
        const float*p=q+12*f,*o=v+3*(rnd(&s)%nv);float a=uf(&s),b=uf(&s),g[3],l=0;for(int i=0;i<3;i++){g[i]=(p[i]*(1-a)+p[3+i]*a)*(1-b)+(p[9+i]*(1-a)+p[6+i]*a)*b-o[i];l+=g[i]*g[i];}
        l=sqrtf(l);if(l>far_[f])continue;if(l<.05f){out[f]=1;break;}for(int i=0;i<3;i++)g[i]/=l;if(ray(w,o,g,l-.03f,own,-1,&bk)<0)out[f]=1;}
    free(v);free(own);return nv;
}
