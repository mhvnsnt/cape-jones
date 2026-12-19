/* Purple-lot night grade fix: CPU rasterizer v2.
 * Reads bake from reskin_dojo_purple_lot.py MODE=bake:
 *   stage.bin 15f/tri (pos, base, emissive), char_topo.bin, char_frames.bin,
 *   tex_N.ppm, meta.json. Writes PPM frames 1280x720.
 * Grade: dark indigo ambient, violet moon key, magenta lot points with
 * falloff, warm candle back-light, neutral-warm hero key on Cape only,
 * purple rim, deep fog, feathered contact shadow only (no giant blob),
 * filmic soft-clip so white suit / candles never blow out.
 * Env: ONLY_FRAME=n renders one frame; AZ0/AZ1/R0/R1/H0/H1 camera arc.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define W 1280
#define H 720
static float zbuf[W*H];
static unsigned char img[W*H*3];
typedef struct{float x,y,z;}V3;
static V3 vsub(V3 a,V3 b){return(V3){a.x-b.x,a.y-b.y,a.z-b.z};}
static V3 vcross(V3 a,V3 b){return(V3){a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
static float vdot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static V3 vnorm(V3 a){float l=sqrtf(vdot(a,a));if(l<1e-9f)return(V3){0,0,1};return(V3){a.x/l,a.y/l,a.z/l};}
static V3 cam_pos,cam_right,cam_up,cam_fwd; static float focal;
typedef struct{int w,h;unsigned char*px;}Tex;
static Tex texs[16]; static int ntex=0;
static void load_ppm(const char*path,Tex*t){
 FILE*f=fopen(path,"rb"); if(!f){t->w=t->h=0;t->px=NULL;return;}
 char magic[3];int maxv;
 if(fscanf(f,"%2s %d %d %d",magic,&t->w,&t->h,&maxv)!=4){fclose(f);t->px=NULL;return;}
 fgetc(f); t->px=malloc((size_t)t->w*t->h*3);
 if(fread(t->px,1,(size_t)t->w*t->h*3,f)!=(size_t)t->w*t->h*3){}
 fclose(f);
}
/* lights (world, Blender Z-up; camera at -Y, back wall +Y) */
static void shade_stage(V3 n,V3 c,float base[3],float em[3],float out[3]){
 static const float amb[3]={0.11f,0.075f,0.26f};
 static const float moon[3]={0.42f,0.34f,0.92f};
 float md=fmaxf(0,vdot(n,vnorm((V3){-0.40f,0.45f,0.80f})))*0.80f;
 /* magenta lot points L/R + warm candle back, distance falloff */
 struct{float x,y,z,r,g,b,i;} pts[3]={
  {-6.5f,2.5f,2.6f,1.0f,0.16f,0.72f,13.0f},
  { 6.5f,3.5f,2.4f,0.72f,0.14f,1.0f,10.0f},
  { 0.0f,9.0f,2.2f,1.0f,0.42f,0.14f,13.0f}};
 float acc[3]={amb[0]+moon[0]*md,amb[1]+moon[1]*md,amb[2]+moon[2]*md};
 for(int k=0;k<3;k++){
  V3 d={pts[k].x-c.x,pts[k].y-c.y,pts[k].z-c.z};
  float dist=sqrtf(vdot(d,d))+1e-4f;
  float att=pts[k].i/(1.0f+dist*dist*0.85f);
  float dif=fmaxf(0,vdot(n,(V3){d.x/dist,d.y/dist,d.z/dist}))*att;
  acc[0]+=pts[k].r*dif; acc[1]+=pts[k].g*dif; acc[2]+=pts[k].b*dif;
 }
 for(int i=0;i<3;i++) out[i]=base[i]*acc[i]*1.60f+em[i]*0.26f;
}
static void shade_hero(V3 n,float out_light[3]){
 /* neutral-warm key front-top-left: white suit reads, skin/cowl keep colour */
 static const float amb[3]={0.30f,0.27f,0.40f};
 static const float key[3]={1.02f,0.90f,0.80f};
 static const float rim[3]={0.62f,0.24f,1.00f};
 static const float fill[3]={0.30f,0.20f,0.72f};
 float kd=fmaxf(0,vdot(n,vnorm((V3){-0.35f,-0.72f,0.60f})));
 float rd=powf(fmaxf(0,vdot(n,vnorm((V3){0.15f,0.88f,0.45f}))),1.4f);
 float fd=fmaxf(0,vdot(n,vnorm((V3){0.78f,-0.30f,0.35f})));
 for(int i=0;i<3;i++)
  out_light[i]=amb[i]+key[i]*kd*0.92f+rim[i]*rd*0.62f+fill[i]*fd*0.38f;
}
static void fog(float col[3],float dist){
 static const float fogc[3]={0.020f,0.010f,0.055f};
 float f=1.0f-expf(-fmaxf(0,dist-7.0f)*0.070f); if(f>0.85f)f=0.85f;
 for(int i=0;i<3;i++)col[i]=col[i]*(1-f)+fogc[i]*f;
}
static float project(V3 p,float*sx,float*sy){
 V3 d=vsub(p,cam_pos); float z=vdot(d,cam_fwd);
 float x=vdot(d,cam_right),y=vdot(d,cam_up);
 if(z<0.05f)z=0.05f;
 *sx=W*0.5f+focal*x/z; *sy=H*0.5f-focal*y/z; return z;
}
static void tri(V3 a,V3 b,V3 c,float base[3],float em[3],float uv[3][2],int texid,int hero);
static void tri_clip(V3 a,V3 b,V3 c,float base[3],float em[3],float uv[3][2],int texid,int hero){
 V3 pts[3]={a,b,c}; float dep[3];
 for(int i=0;i<3;i++)dep[i]=vdot(vsub(pts[i],cam_pos),cam_fwd);
 const float NEAR=0.35f;
 if(dep[0]>=NEAR&&dep[1]>=NEAR&&dep[2]>=NEAR){tri(a,b,c,base,em,uv,texid,hero);return;}
 if(dep[0]<NEAR&&dep[1]<NEAR&&dep[2]<NEAR)return;
 V3 poly[6];float puv[6][2];int n=0;
 for(int i=0;i<3;i++){int j=(i+1)%3;int ii=dep[i]>=NEAR,ij=dep[j]>=NEAR;
  if(ii){poly[n]=pts[i];if(uv){puv[n][0]=uv[i][0];puv[n][1]=uv[i][1];}n++;}
  if(ii!=ij){float t=(NEAR-dep[i])/(dep[j]-dep[i]);
   poly[n]=(V3){pts[i].x+(pts[j].x-pts[i].x)*t,pts[i].y+(pts[j].y-pts[i].y)*t,pts[i].z+(pts[j].z-pts[i].z)*t};
   if(uv){puv[n][0]=uv[i][0]+(uv[j][0]-uv[i][0])*t;puv[n][1]=uv[i][1]+(uv[j][1]-uv[i][1])*t;}n++;}}
 for(int i=1;i+1<n;i++){
  float fuv[3][2]={{puv[0][0],puv[0][1]},{puv[i][0],puv[i][1]},{puv[i+1][0],puv[i+1][1]}};
  tri(poly[0],poly[i],poly[i+1],base,em,uv?fuv:NULL,texid,hero);}
}
static unsigned char tonemap(float x){
 float y=1.0f-expf(-fmaxf(0,x)*1.30f);          /* filmic soft clip */
 y=powf(y,0.82f);
 return (unsigned char)(fminf(1,y)*255);
}
static void tri(V3 a,V3 b,V3 c,float base[3],float em[3],float uv[3][2],int texid,int hero){
 V3 n=vnorm(vcross(vsub(b,a),vsub(c,a)));
 V3 cen={(a.x+b.x+c.x)/3,(a.y+b.y+c.y)/3,(a.z+b.z+c.z)/3};
 if(vdot(n,vsub(cam_pos,cen))<0){n.x=-n.x;n.y=-n.y;n.z=-n.z;}
 float col[3],light[3];
 if(hero){shade_hero(n,light);for(int i=0;i<3;i++)col[i]=base[i]*light[i];}
 else shade_stage(n,cen,base,em,col);
 float sx[3],sy[3],dep[3]; V3 pts[3]={a,b,c};
 for(int i=0;i<3;i++)dep[i]=project(pts[i],&sx[i],&sy[i]);
 float minx=fminf(sx[0],fminf(sx[1],sx[2])),maxx=fmaxf(sx[0],fmaxf(sx[1],sx[2]));
 float miny=fminf(sy[0],fminf(sy[1],sy[2])),maxy=fmaxf(sy[0],fmaxf(sy[1],sy[2]));
 int x0=(int)fmaxf(0,floorf(minx)),x1=(int)fminf(W-1,ceilf(maxx));
 int y0=(int)fmaxf(0,floorf(miny)),y1=(int)fminf(H-1,ceilf(maxy));
 if(x1<x0||y1<y0)return;
 float denom=(sy[1]-sy[2])*(sx[0]-sx[2])+(sx[2]-sx[1])*(sy[0]-sy[2]);
 if(fabsf(denom)<1e-9f)return;
 float dist=(dep[0]+dep[1]+dep[2])/3.0f;
 if(!hero)fog(col,dist);
 Tex*t=(texid>=0&&texid<ntex&&texs[texid].px)?&texs[texid]:NULL;
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
  float w0=((sy[1]-sy[2])*(x-sx[2])+(sx[2]-sx[1])*(y-sy[2]))/denom;
  float w1=((sy[2]-sy[0])*(x-sx[2])+(sx[0]-sx[2])*(y-sy[2]))/denom;
  float w2=1.0f-w0-w1;
  if(w0<0||w1<0||w2<0)continue;
  float z=1.0f/(w0/dep[0]+w1/dep[1]+w2/dep[2]);
  int idx=y*W+x; if(z>=zbuf[idx])continue; zbuf[idx]=z;
  float r=col[0],g=col[1],bl=col[2];
  if(t){
   float u=(w0*uv[0][0]/dep[0]+w1*uv[1][0]/dep[1]+w2*uv[2][0]/dep[2])*z;
   float v=(w0*uv[0][1]/dep[0]+w1*uv[1][1]/dep[1]+w2*uv[2][1]/dep[2])*z;
   u-=floorf(u);v-=floorf(v);
   int tx=(int)(u*(t->w-1)),ty=(int)((1.0f-v)*(t->h-1));
   unsigned char*p=t->px+((size_t)ty*t->w+tx)*3;
   r=powf(p[0]/255.0f,1.6f)*light[0];
   g=powf(p[1]/255.0f,1.6f)*light[1];
   bl=powf(p[2]/255.0f,1.6f)*light[2];
  }
  img[idx*3]=tonemap(r);img[idx*3+1]=tonemap(g);img[idx*3+2]=tonemap(bl);
 }
}
static float envf(const char*k,float d){const char*v=getenv(k);return v?strtof(v,NULL):d;}
int main(int argc,char**argv){
 const char*dir=argc>1?argv[1]:"bake"; char path[1024];
 float floor_z=0;int frames=192;
 snprintf(path,sizeof path,"%s/meta.json",dir);
 FILE*mf=fopen(path,"rb");
 if(mf){char buf[4096];size_t nn=fread(buf,1,sizeof buf-1,mf);buf[nn]=0;fclose(mf);char*p;
  if((p=strstr(buf,"\"floor_z\"")))floor_z=strtof(p+10,NULL);
  if((p=strstr(buf,"\"frames\"")))frames=(int)strtol(p+9,NULL,10);}
 for(int i=0;i<16;i++){snprintf(path,sizeof path,"%s/tex_%d.ppm",dir,i);load_ppm(path,&texs[i]);if(texs[i].px)ntex=i+1;}
 snprintf(path,sizeof path,"%s/stage.bin",dir);
 FILE*sf=fopen(path,"rb");if(!sf){perror("stage.bin");return 1;}
 unsigned nstage;if(fread(&nstage,4,1,sf)!=1)return 1;
 float*stage=malloc((size_t)nstage*15*4);
 if(fread(stage,4,(size_t)nstage*15,sf)!=(size_t)nstage*15)return 1;fclose(sf);
 snprintf(path,sizeof path,"%s/char_topo.bin",dir);
 FILE*tf=fopen(path,"rb");if(!tf){perror("char_topo.bin");return 1;}
 unsigned ntri,nvert;
 if(fread(&ntri,4,1,tf)!=1||fread(&nvert,4,1,tf)!=1)return 1;
 unsigned char*topo=malloc((size_t)ntri*52);
 if(fread(topo,52,ntri,tf)!=ntri)return 1;fclose(tf);
 snprintf(path,sizeof path,"%s/char_frames.bin",dir);
 FILE*cf=fopen(path,"rb");if(!cf){perror("char_frames.bin");return 1;}
 float*verts=malloc((size_t)nvert*3*4);
 printf("floor_z=%.3f frames=%d stage=%u char=%u verts=%u tex=%d\n",floor_z,frames,nstage,ntri,nvert,ntex);
 focal=(H*0.5f)/tanf(atanf(12.0f/42.0f)); /* 42mm lens */
 char cmd[1200];snprintf(cmd,sizeof cmd,"mkdir -p %s/frames",dir);system(cmd);
 int only=(int)envf("ONLY_FRAME",-1);
 float az0=envf("AZ0",-26),az1=envf("AZ1",24),r0=envf("R0",5.9f),r1=envf("R1",4.9f);
 float h0=envf("H0",2.05f),h1=envf("H1",1.75f);
 for(int f=0;f<frames;f++){
  if(fread(verts,4,(size_t)nvert*3,cf)!=(size_t)nvert*3){printf("frames ended %d\n",f);break;}
  if(only>=0&&f!=only)continue;
  float t=frames>1?(float)f/(frames-1):0;
  float ang=(az0+(az1-az0)*t)*(float)M_PI/180.0f;
  float radius=r0+(r1-r0)*t;
  cam_pos=(V3){radius*sinf(ang),-radius*cosf(ang),floor_z+h0+(h1-h0)*t};
  V3 target={0,0,floor_z+0.95f};
  cam_fwd=vnorm(vsub(target,cam_pos));
  cam_right=vnorm(vcross(cam_fwd,(V3){0,0,1}));
  cam_up=vcross(cam_right,cam_fwd);
  for(int y=0;y<H;y++){
   float v=(float)y/(H-1);float r,g,b;
   if(v<0.55f){float k=v/0.55f;r=0.012f+0.045f*k;g=0.006f+0.014f*k;b=0.045f+0.075f*k;}
   else{float k=(v-0.55f)/0.45f;r=0.057f-0.037f*k;g=0.020f-0.012f*k;b=0.120f-0.070f*k;}
   for(int x=0;x<W;x++){int idx=y*W+x;zbuf[idx]=1e9f;
    img[idx*3]=tonemap(r);img[idx*3+1]=tonemap(g);img[idx*3+2]=tonemap(b);}
  }
  for(unsigned i=0;i<nstage;i++){
   float*s=stage+(size_t)i*15;
   V3 a={s[0],s[1],s[2]},b={s[3],s[4],s[5]},c={s[6],s[7],s[8]};
   float base[3]={s[9],s[10],s[11]};float em[3]={s[12],s[13],s[14]};
   tri_clip(a,b,c,base,em,NULL,-1,0);
  }
  /* feathered contact shadow: darkens floor only, under feet, soft edge */
  {
   float sx,sy;V3 ground={0,0,floor_z+0.02f};
   float dep=project(ground,&sx,&sy);
   float rx=0.52f*focal/dep,ry=0.17f*focal/dep;
   int x0=(int)fmaxf(0,sx-rx),x1=(int)fminf(W-1,sx+rx);
   int y0=(int)fmaxf(0,sy-ry),y1=(int)fminf(H-1,sy+ry);
   for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
    float dx=(x-sx)/rx,dy=(y-sy)/ry;float d2=dx*dx+dy*dy;
    if(d2>=1.0f)continue;
    int idx=y*W+x;
    if(zbuf[idx]<dep-0.55f||zbuf[idx]>dep+1.4f)continue;
    float k=0.42f*(1.0f-d2)*(1.0f-d2);
    img[idx*3]*=(1-k);img[idx*3+1]*=(1-k);img[idx*3+2]*=(1-k*0.85f);
   }
  }
  for(unsigned i=0;i<ntri;i++){
   unsigned char*tp=topo+(size_t)i*52;
   int ia,ib,ic,texid;float uv[3][2];float flat[3];
   memcpy(&ia,tp,4);memcpy(&ib,tp+4,4);memcpy(&ic,tp+8,4);
   memcpy(uv,tp+12,24);memcpy(&texid,tp+36,4);memcpy(flat,tp+40,12);
   V3 a={verts[ia*3],verts[ia*3+1],verts[ia*3+2]};
   V3 b={verts[ib*3],verts[ib*3+1],verts[ib*3+2]};
   V3 c={verts[ic*3],verts[ic*3+1],verts[ic*3+2]};
   float em[3]={0,0,0};
   tri_clip(a,b,c,flat,em,uv,texid,1);
  }
  snprintf(path,sizeof path,"%s/frames/f%04d.ppm",dir,f);
  FILE*of=fopen(path,"wb");fprintf(of,"P6\n%d %d\n255\n",W,H);
  fwrite(img,1,(size_t)W*H*3,of);fclose(of);
  if(f%48==0)printf("frame %d\n",f);
 }
 fclose(cf);printf("DONE\n");return 0;
}
