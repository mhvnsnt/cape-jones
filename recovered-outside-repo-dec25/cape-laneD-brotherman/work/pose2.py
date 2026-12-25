import sys; sys.path.insert(0,'dl/v3')
from rig_v3 import Rig, aim
import face_v3 as F
from PIL import Image, ImageDraw
r=Rig('dl/v3/rig_v3.json'); J=r.spec['joints']
FLEXSW={"UpperArmL":"UpperArmL_flex","ForearmL":"ForearmL_flex","UpperArmR":"UpperArmR_flex","ForearmR":"ForearmR_flex"}
head_off=tuple(r.spec['pieces']['Head']['offset'])
laugh_head=F.apply(r.img['Head'],head_off,"A","closed")
cases=[
 ('flex swaps',aim(r,{"UpperArmL":-82,"ForearmL":165,"UpperArmR":82,"ForearmR":-165}),FLEXSW),
 ('laugh open',aim(r,{"UpperArmL":-48,"ForearmL":-150,"UpperArmR":48,"ForearmR":150},{"Head":-6,"Torso":-2}),
   {"HandL":"HandL_open","HandR":"HandR_open","Head":laugh_head}),
 ('grab reach',aim(r,{"UpperArmL":-58,"ForearmL":-128,"UpperArmR":58,"ForearmR":128},{"Head":4,"Torso":3}),
   {"HandL":"HandL_grab","HandR":"HandR_grab"}),
 ('open rest-ish',aim(r,{"UpperArmL":-20,"ForearmL":18,"UpperArmR":20,"ForearmR":-18}),
   {"HandL":"HandL_open","HandR":"HandR_open"}),
]
sheet=Image.new('RGB',(2400,1250),(24,26,48)); d=ImageDraw.Draw(sheet)
for i,(name,pose,sw) in enumerate(cases):
 c=Image.new('RGBA',(1600,2240),(0,0,0,0)); r.draw(c,pose,at=(800,1010),swaps=sw)
 c.thumbnail((590,1180)); sheet.paste(c,(i*600+5,40),c); d.text((i*600+10,10),name,fill=(255,255,255))
sheet.save('work/pose-swaps.png'); print('ok')
