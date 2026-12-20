import json, numpy as np
from PIL import Image
# Blue clavicle lines baked in torso piece top (teal arcs across chest skin
# above tank neckline + side ticks). Recolor teal in skin zone to skin shade,
# preserving ink and tank straps/body.
im=Image.open('pieces/torso.png').convert('RGBA'); a=np.array(im).astype(int)
teal=(a[:,:,1]>85)&(a[:,:,2]>85)&(a[:,:,0]<170)&(a[:,:,2]>a[:,:,0]+35)&(a[:,:,3]>40)
zone=np.zeros(teal.shape,bool)
zone[:118,92:298]=True      # clavicle skin between straps, above neckline
zone[40:100,:52]=True; zone[40:100,338:]=True  # side ticks outside straps
hit=teal&zone
a[hit]=[232,160,110,255]
Image.fromarray(a.astype(np.uint8)).save('pieces/torso.png')
# also girdle mesh source teal already excluded; neck piece check
rep={"clavicle_teal_to_skin":int(hit.sum()),"clavicle_teal_remaining_zone":int((teal&zone&~hit).sum())}
json.dump(rep,open('proof/fix-v11-report.json','w'),indent=1); print(rep)
