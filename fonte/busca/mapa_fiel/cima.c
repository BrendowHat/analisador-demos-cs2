// raster de cima: guarda por pixel o triângulo mais alto que ainda fica abaixo do teto permitido ali
#include <math.h>
#include <string.h>
void cima(const float*P,const unsigned*I,long nt,int W,float x0,float y0,float s,const float*teto,const float*piso,float*Z,int*id,float*B){
 for(long t=0;t<nt;t++){const float*a=P+3*I[3*t],*b=P+3*I[3*t+1],*c=P+3*I[3*t+2];
  float ax=(a[0]-x0)/s,ay=(y0-a[1])/s,bx=(b[0]-x0)/s,by=(y0-b[1])/s,cx=(c[0]-x0)/s,cy=(y0-c[1])/s;float A=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax);
  /* y virado: face para cima tem A negativo */ if(A>-1e-4f)continue;
  int i0=ceilf(fmaxf(0,fminf(ax,fminf(bx,cx))-.5f)),i1=floorf(fminf(W-1,fmaxf(ax,fmaxf(bx,cx))-.5f)),j0=ceilf(fmaxf(0,fminf(ay,fminf(by,cy))-.5f)),j1=floorf(fminf(W-1,fmaxf(ay,fmaxf(by,cy))-.5f));
  for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){float px=i+.5f,py=j+.5f;float u=((cx-bx)*(py-by)-(cy-by)*(px-bx))/A,v=((ax-cx)*(py-cy)-(ay-cy)*(px-cx))/A,w=1-u-v;if(u<-1e-4f||v<-1e-4f||w<-1e-4f)continue;
   float z=u*a[2]+v*b[2]+w*c[2];long k=(long)j*W+i;if(z>teto[k]||z<piso[k]||z<=Z[k])continue;Z[k]=z;id[k]=t;B[2*k]=u;B[2*k+1]=v;}}
}
