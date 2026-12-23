/* Rays and distances against triangles for propdata.py. */
#include <math.h>
#define SUB(r,a,b) r[0]=a[0]-b[0];r[1]=a[1]-b[1];r[2]=a[2]-b[2]
#define DOT(a,b) (a[0]*b[0]+a[1]*b[1]+a[2]*b[2])
#define CROSS(r,a,b) r[0]=a[1]*b[2]-a[2]*b[1];r[1]=a[2]*b[0]-a[0]*b[2];r[2]=a[0]*b[1]-a[1]*b[0]
void occluded(int n,const double*o,const double*d,int m,const double*t,double far,unsigned char*hit){
    #pragma omp parallel for schedule(dynamic,256) num_threads(4)
    for(int i=0;i<n;i++){hit[i]=0;
        for(int j=0;j<m;j++){const double*O=o+3*i,*D=d+3*i,*a=t+9*j,*b=a+3,*c=a+6;double e1[3],e2[3],h[3],q[3],k[3];SUB(e1,b,a);SUB(e2,c,a);CROSS(h,D,e2);double det=DOT(e1,h);if(fabs(det)<=1e-12)continue;
            double f=1/det;SUB(q,O,a);double u=f*DOT(q,h);if(u<0||u>1)continue;CROSS(k,q,e1);double v=f*DOT(D,k);if(v<0||u+v>1)continue;double T=f*DOT(e2,k);if(T>1e-3&&T<far){hit[i]=1;break;}}}
}
static double edge(const double*p,const double*x,const double*y){double e[3],q[3];SUB(e,y,x);SUB(q,p,x);double l=DOT(e,e);if(l<1e-12)l=1e-12;double k=DOT(q,e)/l;k=k<0?0:k>1?1:k;double r=0;for(int i=0;i<3;i++){double v=q[i]-k*e[i];r+=v*v;}return sqrt(r);}
void dist(int n,const double*p,int m,const double*t,double*out){
    #pragma omp parallel for schedule(dynamic,256) num_threads(4)
    for(int i=0;i<n;i++){double best=9;const double*P=p+3*i;
        for(int j=0;j<m;j++){const double*a=t+9*j,*b=a+3,*c=a+6;double u[3],v[3],N[3],q[3],w[3];SUB(u,b,a);SUB(v,c,a);CROSS(N,u,v);double nn=DOT(N,N);if(nn<1e-14)continue;
            SUB(q,P,a);double pd=fabs(DOT(q,N))/sqrt(nn);if(pd>=best)continue;CROSS(w,u,q);double w2=DOT(w,N)/nn;CROSS(w,q,v);double w1=DOT(w,N)/nn;
            double d;if(w1>=0&&w2>=0&&w1+w2<=1)d=pd;else{d=edge(P,a,b);double e=edge(P,b,c);if(e<d)d=e;e=edge(P,c,a);if(e<d)d=e;}if(d<best)best=d;}
        out[i]=best;}
}
