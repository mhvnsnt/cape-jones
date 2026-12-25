import sys; sys.path.insert(0,'dl/v3')
from rig_v3 import Rig, aim, seg_angle
from PIL import Image, ImageDraw
r=Rig('dl/v3/rig_v3.json'); J=r.spec['joints']
for k in [('shoulder_L','elbow_L'),('elbow_L','wrist_L'),('shoulder_R','elbow_R'),('elbow_R','wrist_R')]:
 print(k, round(seg_angle(J[k[0]],J[k[1]]),1))
poses={
 'rest':{},
 'flex_now':aim(r,{"UpperArmL":-82,"ForearmL":165,"UpperArmR":82,"ForearmR":-165}),
 'open_now':aim(r,{"UpperArmL":-55,"ForearmL":-125,"UpperArmR":55,"ForearmR":125}),
 'grab_now':aim(r,{"UpperArmL":-70,"ForearmL":-95,"UpperArmR":70,"ForearmR":95}),
}
sheet=Image.new('RGB',(2400,1250),(24,26,48)); d=ImageDraw.Draw(sheet)
for i,(name,pose) in enumerate(poses.items()):
 c=Image.new('RGBA',(1500,2240),(0,0,0,0)); r.draw(c,pose,at=(750,1010))
 c.thumbnail((590,1180)); sheet.paste(c,(i*600+5,40),c); d.text((i*600+10,10),name,fill=(255,255,255))
 print(name,{k:round(v,1) for k,v in pose.items()})
sheet.save('work/pose-now.png')
