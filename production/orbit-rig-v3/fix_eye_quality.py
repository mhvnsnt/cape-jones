"""Eye quality fix Dec22: base head 450px, eyes ~90x12px; targeted sheet
3x NEAREST magnified source pixels = pixely. Approved proof/bank used
LANCZOS smooth. Fix: 4x hires clean base (LANCZOS + smooth AA eye whites
from approved blank mask, outline thickness preserved scaled, no pupil),
re-render targeted-16 + verdict A/B + pink sheets smooth LANCZOS."""
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import json, os
B=os.path.expanduser("~/workspace/cape-jones-rig"); S=4
head=Image.open(f"{B}/assets/banks/base-head-clean-nopupils.png").convert("RGBA")
blank=Image.open(f"{B}/assets/banks/eyes-default-blank.png").convert("RGBA")
hi=head.resize((head.width*S,head.height*S),Image.LANCZOS)
# smooth eye whites: mask = white interior of blank, upscaled LANCZOS (AA edge),
# eroded via blur+threshold midpoint; composite pure white only inside mask,
# outline ring (dark px in hi) preserved on top
mask=Image.new("L",blank.size,0)
for y in range(blank.height):
 for x in range(blank.width):
  p=blank.getpixel((x,y))
  if p[3]>128 and min(p[:3])>200: mask.putpixel((x,y),255)
mask=mask.resize(hi.size,Image.LANCZOS).filter(ImageFilter.GaussianBlur(2))
white=Image.new("RGBA",hi.size,(255,255,255,255))
hi=Image.composite(white,hi,mask.point(lambda v:255 if v>200 else 0))
# restore outline: dark pixels from LANCZOS hi (thickness preserved, AA)
src=head.resize(hi.size,Image.LANCZOS)
for y in range(hi.height):
 for x in range(hi.width):
  p=src.getpixel((x,y))
  if p[3]>128 and max(p[:3])<110: hi.putpixel((x,y),p)
hi.save(f"{B}/assets/banks/base-head-clean-nopupils-hires.png")
print("hires base",hi.size)
# blank stern mouth on hires (sampled interpolation, scaled coords)
def base_blank():
 im=hi.copy(); x0,y0,x1,y1=[v*S for v in (208,144,270,164)]
 for x in range(x0,x1+1):
  top=im.getpixel((x,y0-2*S)); bot=im.getpixel((x,y1+2*S))
  for y in range(y0,y1+1):
   t=(y-y0)/(y1-y0); im.putpixel((x,y),tuple(round(top[i]*(1-t)+bot[i]*t) for i in range(3))+(255,))
 return im
BASE=base_blank()
bank=json.load(open(f"{B}/assets/banks/bank.json")); labels=list(bank["mouths"])
try: font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",26)
except: font=ImageFont.load_default()
def card(i,lab):
 piece=Image.open(f"{B}/assets/banks/mouths-{lab}.png").convert("RGBA").resize(hi.size,Image.LANCZOS)
 im=BASE.copy(); im.alpha_composite(piece)
 crop=im.crop((150*S,40*S,330*S,222*S)).resize((540,546),Image.LANCZOS)
 c=Image.new("RGBA",(540,586),(18,18,24,255)); c.alpha_composite(crop,(0,40))
 ImageDraw.Draw(c).text((10,8),f"{i:03d} {lab}",font=font,fill=(255,255,0)); return c
def sheet(items,name,cols):
 r=(len(items)+cols-1)//cols; s=Image.new("RGBA",(544*cols,590*r),(10,10,14,255))
 for j,(i,lab) in enumerate(items): s.alpha_composite(card(i,lab),((j%cols)*544+2,(j//cols)*590+2))
 s.save(f"{B}/verdict/{name}"); print(name,s.size,len(items))
target=[33,34,47,48,54,55,59,84,85,86,88,90,92,93,94,135]
sheet([(i,labels[i-1]) for i in target],"mouths-targeted-16.png",4)
man=json.load(open(f"{B}/verdict/mouths/manifest.json"))
A=[(r["index"],r["label"]) for r in man if r["lip_color"]]; Bp=[(r["index"],r["label"]) for r in man if not r["lip_color"]]
for k in range(3): sheet(A[k*26:(k+1)*26],f"mouths-A-lipcolor-{k+1}.png",6)
for k in range(2): sheet(Bp[k*33:(k+1)*33],f"mouths-B-rest-{k+1}.png",6)
# zoom compare: old NEAREST vs new smooth eye crop
old=head.crop((180,78,296,115)).resize((696,222),Image.NEAREST)
new=hi.crop((180*S,78*S,296*S,115*S)).resize((696,222),Image.LANCZOS)
z=Image.new("RGBA",(696,520),(18,18,24,255)); d=ImageDraw.Draw(z)
z.alpha_composite(old,(0,40)); z.alpha_composite(new,(0,290))
d.text((8,10),"OLD targeted sheet eyes (3x NEAREST, pixely)",font=font,fill=(255,80,80))
d.text((8,262),"NEW hires base eyes (4x LANCZOS + AA whites, no pupil)",font=font,fill=(120,255,120))
z.save(f"{B}/proof/eye-quality-compare.png"); print("compare saved")
