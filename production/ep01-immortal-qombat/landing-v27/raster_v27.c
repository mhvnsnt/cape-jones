/* V27 smooth rasterizer: per-vertex color, perspective-correct interp,
   z-buffer. Input tris: 3 verts x (sx, sy, cz, r, g, b) float32.
   Muse Fringe Dec 27 2026. */
#include <stdlib.h>
#include <string.h>
#include <math.h>
void raster_vc(const float *tris, int n, unsigned char *img, int W, int H) {
    float *zbuf = (float *)malloc(sizeof(float) * W * H);
    for (int i = 0; i < W * H; i++) zbuf[i] = 1e30f;
    for (int t = 0; t < n; t++) {
        const float *v = tris + t * 18;
        float x0=v[0],y0=v[1],z0=v[2], x1=v[6],y1=v[7],z1=v[8], x2=v[12],y2=v[13],z2=v[14];
        float minx=fminf(x0,fminf(x1,x2)), maxx=fmaxf(x0,fmaxf(x1,x2));
        float miny=fminf(y0,fminf(y1,y2)), maxy=fmaxf(y0,fmaxf(y1,y2));
        int ix0=(int)floorf(minx), ix1=(int)ceilf(maxx);
        int iy0=(int)floorf(miny), iy1=(int)ceilf(maxy);
        if (ix0<0) ix0=0; if (iy0<0) iy0=0; if (ix1>W-1) ix1=W-1; if (iy1>H-1) iy1=H-1;
        float den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2);
        if (fabsf(den)<1e-9f) continue;
        float iz0=1.0f/z0, iz1=1.0f/z1, iz2=1.0f/z2;
        for (int y=iy0;y<=iy1;y++) {
            for (int x=ix0;x<=ix1;x++) {
                float px=x+0.5f, py=y+0.5f;
                float w0=((y1-y2)*(px-x2)+(x2-x1)*(py-y2))/den;
                float w1=((y2-y0)*(px-x2)+(x0-x2)*(py-y2))/den;
                float w2=1.0f-w0-w1;
                if (w0<-0.001f||w1<-0.001f||w2<-0.001f) continue;
                float iz=w0*iz0+w1*iz1+w2*iz2;
                if (iz<=0) continue;
                float z=1.0f/iz;
                int idx=y*W+x;
                if (z>=zbuf[idx]) continue;
                zbuf[idx]=z;
                for (int c=0;c<3;c++) {
                    float col=(w0*v[3+c]*iz0+w1*v[9+c]*iz1+w2*v[15+c]*iz2)/iz;
                    if (col<0) col=0; if (col>255) col=255;
                    img[idx*3+c]=(unsigned char)col;
                }
            }
        }
    }
    free(zbuf);
}
