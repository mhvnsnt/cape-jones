/* Local z-buffer rasterizer rebuild (round7 raster.so swept).
   tris: float N*9 (x,y,depth) screen space; cols: uint8 N*3; img: uint8 W*H*3 */
#include <stdlib.h>
#include <string.h>
#include <math.h>
void raster(const float* tris, const unsigned char* cols, int n,
            unsigned char* img, int W, int H){
    float* zb=(float*)malloc(sizeof(float)*W*H);
    for(int i=0;i<W*H;i++) zb[i]=1e30f;
    for(int t=0;t<n;t++){
        const float* p=tris+t*9;
        float x0=p[0],y0=p[1],z0=p[2],x1=p[3],y1=p[4],z1=p[5],x2=p[6],y2=p[7],z2=p[8];
        float minx=fminf(x0,fminf(x1,x2)),maxx=fmaxf(x0,fmaxf(x1,x2));
        float miny=fminf(y0,fminf(y1,y2)),maxy=fmaxf(y0,fmaxf(y1,y2));
        int ix0=(int)floorf(minx),ix1=(int)ceilf(maxx);
        int iy0=(int)floorf(miny),iy1=(int)ceilf(maxy);
        if(ix0<0)ix0=0; if(iy0<0)iy0=0; if(ix1>W-1)ix1=W-1; if(iy1>H-1)iy1=H-1;
        float den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2);
        if(fabsf(den)<1e-9f) continue;
        for(int y=iy0;y<=iy1;y++) for(int x=ix0;x<=ix1;x++){
            float px=x+0.5f,py=y+0.5f;
            float a=((y1-y2)*(px-x2)+(x2-x1)*(py-y2))/den;
            float b=((y2-y0)*(px-x2)+(x0-x2)*(py-y2))/den;
            float c=1-a-b;
            if(a<-0.001f||b<-0.001f||c<-0.001f) continue;
            float z=a*z0+b*z1+c*z2;
            int idx=y*W+x;
            if(z<zb[idx]){
                zb[idx]=z;
                img[idx*3]=cols[t*3]; img[idx*3+1]=cols[t*3+1]; img[idx*3+2]=cols[t*3+2];
            }
        }
    }
    free(zb);
}
