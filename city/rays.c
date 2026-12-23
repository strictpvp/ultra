/* Rays and distances against triangles for propdata.py and lining.py. */
#include <math.h>
#include <stdlib.h>
#define SUB(r,a,b) r[0]=a[0]-b[0];r[1]=a[1]-b[1];r[2]=a[2]-b[2]
#define DOT(a,b) (a[0]*b[0]+a[1]*b[1]+a[2]*b[2])
#define CROSS(r,a,b) r[0]=a[1]*b[2]-a[2]*b[1];r[1]=a[2]*b[0]-a[0]*b[2];r[2]=a[0]*b[1]-a[1]*b[0]
void occluded(int n,const double*o,const double*d,int m,const double*t,double far,unsigned char*hit){
    #pragma omp parallel for schedule(dynamic,256)
    for(int i=0;i<n;i++){hit[i]=0;
        for(int j=0;j<m;j++){const double*O=o+3*i,*D=d+3*i,*a=t+9*j,*b=a+3,*c=a+6;double e1[3],e2[3],h[3],q[3],k[3];SUB(e1,b,a);SUB(e2,c,a);CROSS(h,D,e2);double det=DOT(e1,h);if(fabs(det)<=1e-12)continue;
            double f=1/det;SUB(q,O,a);double u=f*DOT(q,h);if(u<0||u>1)continue;CROSS(k,q,e1);double v=f*DOT(D,k);if(v<0||u+v>1)continue;double T=f*DOT(e2,k);if(T>1e-3&&T<far){hit[i]=1;break;}}}
}
/* First triangle on each ray (-1 none) and how far it is, through a tree of boxes; triangles with skip[j] are glass. Backs count as lying a little deeper, so that a face hides its own twin. */
typedef struct{float lo[3],hi[3];int a,n;}Box;                 /* n>0: leaf with triangles a.. ; else children a, a+1 */
static Box*B;static int*O_,nb;static float*C;
static int cmpax;static int cmp(const void*p,const void*q){float a=C[3**(const int*)p+cmpax],b=C[3**(const int*)q+cmpax];return(a>b)-(a<b);}
static void build(int k,int a,int n,const double*t){
    Box*b=B+k;float cl[3]={1e30,1e30,1e30},ch[3]={-1e30,-1e30,-1e30};for(int i=0;i<3;i++){b->lo[i]=1e30;b->hi[i]=-1e30;}
    for(int j=a;j<a+n;j++)for(int i=0;i<3;i++){for(int v=0;v<3;v++){float x=t[9*O_[j]+3*v+i];if(x-1e-4f<b->lo[i])b->lo[i]=x-1e-4f;if(x+1e-4f>b->hi[i])b->hi[i]=x+1e-4f;}float c=C[3*O_[j]+i];if(c<cl[i])cl[i]=c;if(c>ch[i])ch[i]=c;}
    if(n<=4){b->a=a;b->n=n;return;}
    int x=0;for(int i=1;i<3;i++)if(ch[i]-cl[i]>ch[x]-cl[x])x=i;cmpax=x;qsort(O_+a,n,sizeof(int),cmp);int h=n/2,c=nb;nb+=2;b->a=c;b->n=0;build(c,a,h,t);build(c+1,a+h,n-h,t);
}
void tree(int m,const double*t,const unsigned char*skip){
    int u_=0;free(O_);free(C);free(B);O_=malloc(sizeof(int)*(m+1));C=malloc(sizeof(float)*3*(m+1));B=malloc(sizeof(Box)*(2*m+3));for(int j=0;j<m;j++)if(!skip[j]){O_[u_++]=j;for(int i=0;i<3;i++)C[3*j+i]=(t[9*j+i]+t[9*j+3+i]+t[9*j+6+i])/3;}
    nb=1;build(0,0,u_,t);
}
void first(int n,const double*o,const double*d,const double*t,int*who,double*far){             /* after tree() with the same triangles */
    #pragma omp parallel for schedule(dynamic,256)
    for(int i=0;i<n;i++){who[i]=-1;far[i]=1e9;const double*O=o+3*i,*D=d+3*i;double I[3];for(int k=0;k<3;k++)I[k]=1/(fabs(D[k])<1e-12?1e-12:D[k]);int st[96],s=0;st[s++]=0;
        while(s){Box*b=B+st[--s];double a=0,z=far[i];for(int k=0;k<3;k++){double p=(b->lo[k]-O[k])*I[k],q=(b->hi[k]-O[k])*I[k];if(p>q){double w=p;p=q;q=w;}if(p>a)a=p;if(q<z)z=q;}if(a>z)continue;
            if(!b->n){const Box*p=B+b->a,*q=p+1;double w=0;for(int k=0;k<3;k++)w+=((double)p->lo[k]+p->hi[k]-q->lo[k]-q->hi[k])*D[k];int f=w>0;st[s++]=b->a+!f;st[s++]=b->a+f;continue;}      /* the nearer half first */
            for(int g=b->a;g<b->a+b->n;g++){int j=O_[g];const double*v0=t+9*j,*v1=v0+3,*v2=v0+6;double e1[3],e2[3],h[3],q[3],k[3];SUB(e1,v1,v0);SUB(e2,v2,v0);CROSS(h,D,e2);double det=DOT(e1,h);if(fabs(det)<=1e-12)continue;
                double f=1/det;SUB(q,O,v0);double u=f*DOT(q,h);if(u<0||u>1)continue;CROSS(k,q,e1);double v=f*DOT(D,k);if(v<0||u+v>1)continue;double T=f*DOT(e2,k)+(det<0?2.5e-3:0);if(T>1e-4&&T<far[i]-1e-6){far[i]=T;who[i]=j;}}}}
}
static double edge(const double*p,const double*x,const double*y){double e[3],q[3];SUB(e,y,x);SUB(q,p,x);double l=DOT(e,e);if(l<1e-12)l=1e-12;double k=DOT(q,e)/l;k=k<0?0:k>1?1:k;double r=0;for(int i=0;i<3;i++){double v=q[i]-k*e[i];r+=v*v;}return sqrt(r);}
void dist(int n,const double*p,int m,const double*t,double*out){
    #pragma omp parallel for schedule(dynamic,256)
    for(int i=0;i<n;i++){double best=9;const double*P=p+3*i;
        for(int j=0;j<m;j++){const double*a=t+9*j,*b=a+3,*c=a+6;double u[3],v[3],N[3],q[3],w[3];SUB(u,b,a);SUB(v,c,a);CROSS(N,u,v);double nn=DOT(N,N);if(nn<1e-14)continue;
            SUB(q,P,a);double pd=fabs(DOT(q,N))/sqrt(nn);if(pd>=best)continue;CROSS(w,u,q);double w2=DOT(w,N)/nn;CROSS(w,q,v);double w1=DOT(w,N)/nn;
            double d;if(w1>=0&&w2>=0&&w1+w2<=1)d=pd;else{d=edge(P,a,b);double e=edge(P,b,c);if(e<d)d=e;e=edge(P,c,a);if(e<d)d=e;}if(d<best)best=d;}
        out[i]=best;}
}
/* Is a point inside one of the boxes (x0 z0 x1 z1 y0 y1)? first[c]..first[c+1] in list: the boxes that touch square c of 2 m; nx by nz squares from x0, z0. */
void inside(int n,const double*p,const double*b,const int*first,const int*list,int x0,int z0,int nx,int nz,unsigned char*out){
    #pragma omp parallel for schedule(static)
    for(int i=0;i<n;i++){const double*q=p+3*i;int x=(int)floor(q[0]/2)-x0,z=(int)floor(q[2]/2)-z0;out[i]=0;if(x<0||z<0||x>=nx||z>=nz)continue;
        for(int k=first[x*nz+z];k<first[x*nz+z+1];k++){const double*c=b+6*list[k];if(q[0]>c[0]-.12&&q[0]<c[2]+.12&&q[2]>c[1]-.12&&q[2]<c[3]+.12&&q[1]>c[4]&&q[1]<c[5]){out[i]=1;break;}}}
}
