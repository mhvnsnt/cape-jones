import os,json,subprocess
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.expanduser("~/workspace/cape-brotherman-belt-angles-dec20")
def font(s):
 p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
 return ImageFont.truetype(p,s)
# rest assembly from gated build manifest places
man=json.load(open(f"{ROOT}/builds/rest/build-manifest.json"))
canvas=Image.new("RGBA",(1450,1980),(0,0,0,0))
for e in sorted(man["pieces"],key=lambda e:e["z"]):
 im=Image.open(f"{ROOT}/builds/rest/{e['path']}").convert("RGBA")
 canvas.alpha_composite(im,tuple(e["place"]))
def crop(im):
 bbox=im.split()[3].getbbox(); return im.crop(bbox)
rest=crop(canvas); mirror=rest.transpose(Image.FLIP_LEFT_RIGHT)
mirror.save(f"{ROOT}/pieces/side-left-rest-baked-mirror.png")
rest.save(f"{ROOT}/pieces/side-right-rest-belt-fixed.png")
DIR8=os.path.expanduser("~/workspace/cape-universal-8dir-v2-dec20/pieces/directions")
labels=["01 FRONT","02 3Q FRONT RIGHT","03 SIDE RIGHT BELT FIXED","04 3Q BACK RIGHT","05 BACK","06 3Q BACK LEFT","07 SIDE LEFT OTHER DIRECTION","08 3Q FRONT LEFT"]
files=["01-front.png","02-3q-front-right.png",None,"04-3q-back-right.png","05-back.png","06-3q-back-left.png",None,"08-3q-front-left.png"]
imgs=[]
for i,f in enumerate(files):
 imgs.append(rest if i==2 else mirror if i==6 else crop(Image.open(f"{DIR8}/{f}").convert("RGBA")))
sheet=Image.new("RGB",(4*460,2*760),(24,18,48)); d=ImageDraw.Draw(sheet)
for i,im in enumerate(imgs):
 t=im.copy(); t.thumbnail((440,700)); x=(i%4)*460; y=(i//4)*760
 sheet.paste(t,(x+(460-t.width)//2,y+46),t); d.text((x+12,y+10),labels[i],fill=(255,255,0),font=font(24))
sheet.save(f"{ROOT}/proof/brotherman-all-angles-belt-fixed.jpg",quality=92)
bs=Image.new("RGB",(2*560,820),(24,18,48)); db=ImageDraw.Draw(bs)
for i,(im,lab) in enumerate([(mirror,"SIDE LEFT - OTHER DIRECTION"),(imgs[4],"BACK")]):
 t=im.copy(); t.thumbnail((540,760)); bs.paste(t,(i*560+(560-t.width)//2,46),t); db.text((i*560+14,10),lab,fill=(255,255,0),font=font(26))
bs.save(f"{ROOT}/proof/brotherman-other-direction-back.jpg",quality=92)
# belt zoom centered on belt front plate (waist joint 690,910 + plate offset)
region=canvas.crop((690-40,910-150,690+300,910+190)).resize((680,680),Image.LANCZOS)
bg=Image.new("RGB",(680,740),(24,18,48)); bg.paste(region,(0,50),region)
ImageDraw.Draw(bg).text((12,10),"BELT FRONT FULL - SIDE",fill=(255,255,0),font=font(30))
bg.save(f"{ROOT}/proof/belt-front-zoom.jpg",quality=92)
# turntable redo with cropped figures
tdir="/tmp/belt-turnframes2"; os.makedirs(tdir,exist_ok=True); n=0
for i,im in enumerate(imgs):
 for _ in range(6):
  bgf=Image.new("RGBA",(720,1280),(24,18,48,255)); t=im.copy(); t.thumbnail((700,1180))
  bgf.alpha_composite(t,((720-t.width)//2,70))
  ImageDraw.Draw(bgf).text((24,20),labels[i],fill=(255,255,0),font=font(30))
  bgf.convert("RGB").save(f"{tdir}/f{n:03d}.png"); n+=1
subprocess.run(["ffmpeg","-y","-framerate","8","-i",f"{tdir}/f%03d.png","-c:v","libx264","-pix_fmt","yuv420p","-crf","16",f"{ROOT}/renders/brotherman-all-angles-turntable.mp4"],check=True,capture_output=True)
print("sheet fixed",rest.size,mirror.size)
