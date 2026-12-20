"""v10 owner Dec19 20:47-20:48: belt black fill restored from concept,
blue/teal spot under chin removed from neck piece."""
import numpy as np, json
from PIL import Image
rep={}
# neck: shirt-teal pixels -> skin shade (sampled neck skin)
im=Image.open("pieces/neck.png").convert("RGBA"); a=np.array(im)
teal=(a[:,:,1]>110)&(a[:,:,2]>110)&(a[:,:,0]<130)&(a[:,:,3]>40)
rep["torso_chin_teal_note"]=int(teal.sum())
a[teal]=[214,138,88,255]
Image.fromarray(a).save("pieces/neck.png")
# pelvis belt: concept = black strap + black buckle interior, gold frame/plates.
# Belt band local y 50..155. Light-blue/teal + grey smear inside band -> black.
# Gold (R>150,G>110,B<130) and ink preserved; pants below band untouched.
im=Image.open("pieces/pelvis.png").convert("RGBA"); a=np.array(im).astype(int)
band=np.zeros(a.shape[:2],bool); band[74:156,:]=True
blueish=band&(a[:,:,3]>40)&(a[:,:,2]>a[:,:,0]+25)&(a[:,:,1]>90)
grey=band&(a[:,:,3]>40)&(np.abs(a[:,:,0]-a[:,:,1])<22)&(np.abs(a[:,:,1]-a[:,:,2])<22)&(a[:,:,0]>55)&(a[:,:,0]<165)
# only grey inside buckle interior x 120..255
buck=np.zeros(a.shape[:2],bool); buck[60:150,120:256]=True
grey&=buck
rep["belt_blue_to_black"]=int(blueish.sum()); rep["belt_grey_to_black"]=int(grey.sum())
a[blueish|grey]=[16,14,17,255]
Image.fromarray(a.astype(np.uint8)).save("pieces/pelvis.png")
# verify counts
a=np.array(Image.open("pieces/pelvis.png")).astype(int)
band2=a[74:156]
rep["belt_band_blue_remaining"]=int(((band2[:,:,2]>band2[:,:,0]+25)&(band2[:,:,1]>90)&(band2[:,:,3]>40)).sum())
rep["belt_band_black"]=int(((band2[:,:,:3]<45).all(axis=2)&(band2[:,:,3]>40)).sum())
n=np.array(Image.open("pieces/neck.png"))
rep["neck_teal_remaining"]=int(((n[:,:,1]>110)&(n[:,:,2]>110)&(n[:,:,0]<130)&(n[:,:,3]>40)).sum())
json.dump(rep,open("proof/fix-v10-report.json","w"),indent=1)
print(rep)
