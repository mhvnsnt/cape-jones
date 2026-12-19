/* Wave 3 fast proof renderer: z-buffer software rasterizer.
 * Reads geometry baked by reskin_dojo_purple_lot.py (WAVE3_BAKE=1):
 *   stage.bin       static tris, bucket colour + emissive flag
 *   char_topo.bin   character tris (indices, uv, texid, flat colour)
 *   char_frames.bin per-frame skinned vertex positions
 *   tex_N.png       character textures (loaded via stb-free PPM: the bake
 *                   dir must contain tex_N.ppm; convert with ffmpeg)
 *   meta.json       floor_z / frames / fps (parsed loosely)
 * Writes PPM frames to <bake>/frames/f%04d.ppm at 1280x720.
 * Purple-lot night grade: indigo ambient, pink key, magenta rim,
 * violet fill, depth fog to deep purple, gradient night background.
 * Build: gcc -O3 -o rasterize_purple_lot rasterize_purple_lot.c -lm
 * Run:   ./rasterize_purple_lot /tmp/wave3bake
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

#define W 1280
#define H 720
static float zbuf[W * H];
static unsigned char img[W * H * 3];

typedef struct { float x, y, z; } V3;
static V3 vsub(V3 a, V3 b){ return (V3){a.x-b.x, a.y-b.y, a.z-b.z}; }
static V3 vcross(V3 a, V3 b){ return (V3){a.y*b.z-a.z*b.y, a.z*b.x-a.x*b.z, a.x*b.y-a.y*b.x}; }
static float vdot(V3 a, V3 b){ return a.x*b.x + a.y*b.y + a.z*b.z; }
static V3 vnorm(V3 a){ float l = sqrtf(vdot(a,a)); if(l<1e-9f) return (V3){0,0,1};
                       return (V3){a.x/l, a.y/l, a.z/l}; }

/* camera basis, set per frame */
static V3 cam_pos, cam_right, cam_up, cam_fwd;
static float focal; /* pixels */

typedef struct { int w, h; unsigned char *px; } Tex;
static Tex texs[16]; static int ntex = 0;

static void load_ppm(const char *path, Tex *t){
    FILE *f = fopen(path, "rb"); if(!f){ t->w=t->h=0; t->px=NULL; return; }
    char magic[3]; int maxv;
    if(fscanf(f, "%2s %d %d %d", magic, &t->w, &t->h, &maxv) != 4){ fclose(f); t->px=NULL; return; }
    fgetc(f);
    t->px = malloc((size_t)t->w * t->h * 3);
    if(fread(t->px, 1, (size_t)t->w*t->h*3, f) != (size_t)t->w*t->h*3) { /* keep partial */ }
    fclose(f);
}

/* shade one face colour by purple-lot lights */
static void shade(V3 n, V3 world, float base[3], float emissive, float out[3]){
    static const float amb[3]  = {0.16f, 0.07f, 0.34f};
    static const V3 key_dir    = {-0.45f, -0.62f, 0.64f};
    static const float key[3]  = {1.00f, 0.52f, 0.82f};
    static const V3 rim_dir    = {0.10f, 0.85f, 0.45f};
    static const float rim[3]  = {0.95f, 0.16f, 0.85f};
    static const V3 fill_dir   = {0.75f, -0.35f, 0.30f};
    static const float fill[3] = {0.30f, 0.16f, 0.80f};
    int hero = emissive < -0.5f;
    float kd = fmaxf(0, vdot(n, vnorm(key_dir))) * (hero ? 0.95f : 0.72f);
    float rd = powf(fmaxf(0, vdot(n, vnorm(rim_dir))), 1.5f) * 0.85f;
    float fd = fmaxf(0, vdot(n, vnorm(fill_dir))) * 0.45f;
    for(int i=0;i<3;i++){
        static const float hamb[3] = {0.34f, 0.29f, 0.44f};
        static const float hkey[3] = {1.00f, 0.86f, 0.96f};
        float light = hero ? hamb[i] + hkey[i]*kd + rim[i]*rd*0.7f + fill[i]*fd*0.5f
                           : amb[i] + key[i]*kd + rim[i]*rd + fill[i]*fd;
        out[i] = base[i] * light;
        if(emissive > 0.5f) out[i] += (i==0?0.85f:(i==1?0.18f:0.75f)) * 0.55f;
    }
    (void)world;
}

static void fog(float col[3], float dist){
    static const float fogc[3] = {0.07f, 0.025f, 0.17f};
    float f = 1.0f - expf(-fmaxf(0, dist - 6.0f) * 0.055f);
    if(f > 0.82f) f = 0.82f;
    for(int i=0;i<3;i++) col[i] = col[i]*(1-f) + fogc[i]*f;
}

/* project world -> screen; returns depth (forward distance) */
static float project(V3 p, float *sx, float *sy){
    V3 d = vsub(p, cam_pos);
    float z = vdot(d, cam_fwd);
    float x = vdot(d, cam_right), y = vdot(d, cam_up);
    if(z < 0.05f) z = 0.05f;
    *sx = W*0.5f + focal * x / z;
    *sy = H*0.5f - focal * y / z;
    return z;
}

static void tri(V3 a, V3 b, V3 c, float base[3], float emissive,
                float uv[3][2], int texid);
static void tri_clip(V3 a, V3 b, V3 c, float base[3], float emissive,
                float uv[3][2], int texid){
    V3 pts[3] = {a,b,c};
    float dep[3];
    for(int i=0;i<3;i++) dep[i] = vdot(vsub(pts[i], cam_pos), cam_fwd);
    const float NEAR = 0.35f;
    if(dep[0]>=NEAR && dep[1]>=NEAR && dep[2]>=NEAR){ tri(a,b,c,base,emissive,uv,texid); return; }
    if(dep[0]<NEAR && dep[1]<NEAR && dep[2]<NEAR) return;
    /* Sutherland-Hodgman against dep>=NEAR */
    V3 poly[6]; float puv[6][2]; int n=0;
    for(int i=0;i<3;i++){
        int j=(i+1)%3;
        int in_i = dep[i]>=NEAR, in_j = dep[j]>=NEAR;
        if(in_i){ poly[n]=pts[i]; if(uv){puv[n][0]=uv[i][0];puv[n][1]=uv[i][1];} n++; }
        if(in_i != in_j){
            float t=(NEAR-dep[i])/(dep[j]-dep[i]);
            poly[n]=(V3){pts[i].x+(pts[j].x-pts[i].x)*t, pts[i].y+(pts[j].y-pts[i].y)*t,
                         pts[i].z+(pts[j].z-pts[i].z)*t};
            if(uv){ puv[n][0]=uv[i][0]+(uv[j][0]-uv[i][0])*t;
                    puv[n][1]=uv[i][1]+(uv[j][1]-uv[i][1])*t; }
            n++;
        }
    }
    for(int i=1;i+1<n;i++){
        float fuv[3][2] = {{puv[0][0],puv[0][1]},{puv[i][0],puv[i][1]},{puv[i+1][0],puv[i+1][1]}};
        tri(poly[0], poly[i], poly[i+1], base, emissive, uv?fuv:NULL, texid);
    }
}
static void tri(V3 a, V3 b, V3 c, float base[3], float emissive,
                float uv[3][2], int texid){
    V3 n = vnorm(vcross(vsub(b,a), vsub(c,a)));
    /* face the camera for double-sided stage geometry */
    V3 centroid = {(a.x+b.x+c.x)/3, (a.y+b.y+c.y)/3, (a.z+b.z+c.z)/3};
    if(vdot(n, vsub(cam_pos, centroid)) < 0){ n.x=-n.x; n.y=-n.y; n.z=-n.z; }
    float col[3]; shade(n, centroid, base, emissive, col);
    float sx[3], sy[3], dep[3];
    V3 pts[3] = {a,b,c};
    for(int i=0;i<3;i++) dep[i] = project(pts[i], &sx[i], &sy[i]);
    if(dep[0]<=0.06f && dep[1]<=0.06f && dep[2]<=0.06f) return;
    float minx = fminf(sx[0], fminf(sx[1], sx[2])), maxx = fmaxf(sx[0], fmaxf(sx[1], sx[2]));
    float miny = fminf(sy[0], fminf(sy[1], sy[2])), maxy = fmaxf(sy[0], fmaxf(sy[1], sy[2]));
    int x0 = (int)fmaxf(0, floorf(minx)), x1 = (int)fminf(W-1, ceilf(maxx));
    int y0 = (int)fmaxf(0, floorf(miny)), y1 = (int)fminf(H-1, ceilf(maxy));
    if(x1 < x0 || y1 < y0) return;
    float denom = (sy[1]-sy[2])*(sx[0]-sx[2]) + (sx[2]-sx[1])*(sy[0]-sy[2]);
    if(fabsf(denom) < 1e-9f) return;
    float dist = (dep[0]+dep[1]+dep[2])/3.0f;
    float fcol[3] = {col[0], col[1], col[2]}; fog(fcol, dist);
    Tex *t = (texid >= 0 && texid < ntex && texs[texid].px) ? &texs[texid] : NULL;
    for(int y=y0;y<=y1;y++){
        for(int x=x0;x<=x1;x++){
            float w0 = ((sy[1]-sy[2])*(x-sx[2]) + (sx[2]-sx[1])*(y-sy[2])) / denom;
            float w1 = ((sy[2]-sy[0])*(x-sx[2]) + (sx[0]-sx[2])*(y-sy[2])) / denom;
            float w2 = 1.0f - w0 - w1;
            if(w0 < 0 || w1 < 0 || w2 < 0) continue;
            float iz = w0/dep[0] + w1/dep[1] + w2/dep[2];
            float z = 1.0f / iz;
            int idx = y*W + x;
            if(z >= zbuf[idx]) continue;
            zbuf[idx] = z;
            float r=fcol[0], g=fcol[1], bl=fcol[2];
            if(t){
                float u = (w0*uv[0][0]/dep[0] + w1*uv[1][0]/dep[1] + w2*uv[2][0]/dep[2]) * z;
                float v = (w0*uv[0][1]/dep[0] + w1*uv[1][1]/dep[1] + w2*uv[2][1]/dep[2]) * z;
                u -= floorf(u); v -= floorf(v);
                int tx = (int)(u * (t->w-1)), ty = (int)((1.0f-v) * (t->h-1));
                unsigned char *p = t->px + ((size_t)ty*t->w + tx)*3;
                /* texture replaces flat base, keep the same lighting ratio */
                float lr = base[0]>0.01f ? fcol[0]/base[0] : 1.0f;
                float lg = base[1]>0.01f ? fcol[1]/base[1] : 1.0f;
                float lb = base[2]>0.01f ? fcol[2]/base[2] : 1.0f;
                r = p[0]/255.0f * lr; g = p[1]/255.0f * lg; bl = p[2]/255.0f * lb;
            }
            img[idx*3+0] = (unsigned char)(fminf(1,fmaxf(0,r))*255);
            img[idx*3+1] = (unsigned char)(fminf(1,fmaxf(0,g))*255);
            img[idx*3+2] = (unsigned char)(fminf(1,fmaxf(0,bl))*255);
        }
    }
}

int main(int argc, char **argv){
    const char *dir = argc > 1 ? argv[1] : "/tmp/wave3bake";
    char path[1024];
    /* meta: floor_z, frames */
    float floor_z = 0.0f; int frames = 240;
    snprintf(path, sizeof path, "%s/meta.json", dir);
    FILE *mf = fopen(path, "rb");
    if(mf){ char buf[4096]; size_t n = fread(buf,1,sizeof buf-1,mf); buf[n]=0; fclose(mf);
        char *p;
        if((p=strstr(buf,"\"floor_z\""))) floor_z = strtof(p+10, NULL);
        if((p=strstr(buf,"\"frames\""))) frames = (int)strtol(p+9, NULL, 10);
    }
    /* textures tex_0.ppm ... */
    for(int i=0;i<16;i++){
        snprintf(path, sizeof path, "%s/tex_%d.ppm", dir, i);
        load_ppm(path, &texs[i]);
        if(texs[i].px) ntex = i+1;
    }
    printf("floor_z=%.3f frames=%d textures=%d\n", floor_z, frames, ntex);
    /* stage */
    snprintf(path, sizeof path, "%s/stage.bin", dir);
    FILE *sf = fopen(path, "rb"); if(!sf){ perror("stage.bin"); return 1; }
    unsigned nstage; if(fread(&nstage,4,1,sf)!=1) return 1;
    float *stage = malloc((size_t)nstage * 13 * 4);
    if(fread(stage, 4, (size_t)nstage*13, sf) != (size_t)nstage*13) return 1;
    fclose(sf);
    /* character topology */
    snprintf(path, sizeof path, "%s/char_topo.bin", dir);
    FILE *tf = fopen(path, "rb"); if(!tf){ perror("char_topo.bin"); return 1; }
    unsigned ntri, nvert;
    if(fread(&ntri,4,1,tf)!=1 || fread(&nvert,4,1,tf)!=1) return 1;
    /* per tri: 3i + 6f uv + 1i texid + 3f flat = 52 bytes */
    unsigned char *topo = malloc((size_t)ntri * 52);
    if(fread(topo, 52, ntri, tf) != ntri) return 1;
    fclose(tf);
    snprintf(path, sizeof path, "%s/char_frames.bin", dir);
    FILE *cf = fopen(path, "rb"); if(!cf){ perror("char_frames.bin"); return 1; }
    float *verts = malloc((size_t)nvert * 3 * 4);
    printf("stage tris=%u char tris=%u verts=%u\n", nstage, ntri, nvert);
    focal = (H * 0.5f) / tanf(0.5f * 2.0f * atanf(12.0f/38.0f)); /* 38mm lens, 24mm sensor h */
    char cmd[1200]; snprintf(cmd, sizeof cmd, "mkdir -p %s/frames", dir); system(cmd);
    for(int f=0; f<frames; f++){
        if(fread(verts, 4, (size_t)nvert*3, cf) != (size_t)nvert*3){
            printf("char_frames ended at %d\n", f); break;
        }
        float t = frames > 1 ? (float)f/(frames-1) : 0;
        float ang = (-34.0f + 62.0f*t) * (float)M_PI/180.0f;
        float radius = 6.9f - 1.7f*t;
        cam_pos = (V3){radius*sinf(ang), -radius*cosf(ang), floor_z + 2.7f - 0.7f*t};
        V3 target = {0, 0, floor_z + 0.95f};
        cam_fwd = vnorm(vsub(target, cam_pos));
        cam_right = vnorm(vcross(cam_fwd, (V3){0,0,1}));
        cam_up = vcross(cam_right, cam_fwd);
        /* background: indigo top -> magenta horizon -> deep lot floor */
        for(int y=0;y<H;y++){
            float v = (float)y/(H-1);
            float r,g,b;
            if(v < 0.58f){ float k=v/0.58f; r=0.05f+0.20f*k; g=0.02f+0.05f*k; b=0.16f+0.24f*k; }
            else { float k=(v-0.58f)/0.42f; r=0.25f-0.16f*k; g=0.07f-0.04f*k; b=0.40f-0.22f*k; }
            for(int x=0;x<W;x++){
                int idx=y*W+x; zbuf[idx]=1e9f;
                img[idx*3]=(unsigned char)(r*255); img[idx*3+1]=(unsigned char)(g*255);
                img[idx*3+2]=(unsigned char)(b*255);
            }
        }
        for(unsigned i=0;i<nstage;i++){
            float *s = stage + (size_t)i*13;
            V3 a={s[0],s[1],s[2]}, b={s[3],s[4],s[5]}, c={s[6],s[7],s[8]};
            float base[3]={s[9]*0.20f+0.035f,s[10]*0.20f+0.012f,s[11]*0.20f+0.075f}; /* night dim + indigo */
            tri_clip(a,b,c,base,s[12],NULL,-1);
        }
        for(unsigned i=0;i<ntri;i++){
            unsigned char *tp = topo + (size_t)i*52;
            int ia,ib,ic,texid; float uv[3][2]; float flat[3];
            memcpy(&ia,tp,4); memcpy(&ib,tp+4,4); memcpy(&ic,tp+8,4);
            memcpy(uv,tp+12,24); memcpy(&texid,tp+36,4); memcpy(flat,tp+40,12);
            V3 a={verts[ia*3],verts[ia*3+1],verts[ia*3+2]};
            V3 b={verts[ib*3],verts[ib*3+1],verts[ib*3+2]};
            V3 c={verts[ic*3],verts[ic*3+1],verts[ic*3+2]};
            tri_clip(a,b,c,flat,-1,uv,texid); /* hero light */
        }
        /* contact shadow ellipse under him */
        for(int y=0;y<H;y++) for(int x=0;x<W;x++){
            float sx,sy; V3 ground={0,0,floor_z+0.01f};
            float dep = project(ground,&sx,&sy);
            float dx=(x-sx)/(0.45f*focal/dep), dy=(y-sy)/(0.15f*focal/dep);
            if(dx*dx+dy*dy < 1.0f){
                int idx=y*W+x;
                if(zbuf[idx] > dep-0.6f && zbuf[idx] < dep+1.2f){
                    img[idx*3]*=0.62f; img[idx*3+1]*=0.62f; img[idx*3+2]*=0.70f;
                }
            }
        }
        snprintf(path, sizeof path, "%s/frames/f%04d.ppm", dir, f);
        FILE *of=fopen(path,"wb");
        fprintf(of,"P6\n%d %d\n255\n",W,H);
        fwrite(img,1,(size_t)W*H*3,of); fclose(of);
        if(f%48==0) printf("frame %d\n", f);
    }
    fclose(cf);
    printf("DONE\n");
    return 0;
}
