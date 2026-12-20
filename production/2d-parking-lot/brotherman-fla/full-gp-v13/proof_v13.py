import json, numpy as np, rig13
from PIL import Image, ImageDraw
# poses sheet
names=list(rig13.POSES)[:12]; tiles=[]
for n in names:
 im,J=rig13.render(rig13.POSES[n]); t=im.resize((480,600)); d=ImageDraw.Draw(t); d.text((8,8),n,fill=(255,255,255)); tiles.append(t)
sheet=Image.new('RGB',(1920,1800),(24,18,48))
for i,t in enumerate(tiles): sheet.paste(t,((i%4)*480,(i//4)*600))
sheet.save('proof/poses-v13.jpg',quality=88)
# zoom straps
tiles=[]
for n in ['flex','idle','shrug_tilt','trap_stress']:
 im,J=rig13.render(rig13.POSES[n]); t=im.crop((260,170,700,540)); d=ImageDraw.Draw(t); d.text((8,8),n+' straps',fill=(255,255,255)); tiles.append(t)
z=Image.new('RGB',(880,740),(24,18,48))
for i,t in enumerate(tiles): z.paste(t,((i%2)*440,(i//2)*370))
z.save('proof/zoom-straps-v13.jpg',quality=90)
# hip sweep
tiles=[]; pop={}
for a in [-40,-25,-12,0,12,25,40]:
 im,J=rig13.render({'thigh_R':a,'thigh_L':-a})
 arr=np.array(im).astype(int)
 # pants magenta/blue in hip band lateral outside pelvis span x 300..660 canvas(960w: pelvis 294..665)
 band=arr[520:660,:,:]
 pants=((band[:,:,0]>140)&(band[:,:,2]>120)&(band[:,:,1]<170))|((band[:,:,2]>150)&(band[:,:,0]<110))
 pop[str(a)]=int(pants[:,:294].sum()+pants[:,666:].sum())
 t=im.crop((300,470,660,920)).resize((270,338)); d=ImageDraw.Draw(t); d.text((8,8),f'thigh {a}',fill=(255,255,255)); tiles.append(t)
hs=Image.new('RGB',(270*7,338),(24,18,48))
for i,t in enumerate(tiles): hs.paste(t,(270*i,0))
hs.save('proof/hip-sweep-v13.jpg',quality=90)
# torso audit
a=np.array(Image.open('pieces/torso.png')).astype(int); yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]
strap=np.zeros(a.shape[:2],bool); strap[55:145,78:110]=True; strap[55:145,280:316]=True
teal=(a[:,:,2]>a[:,:,0]+12)&(a[:,:,1]>a[:,:,0]+8)&(a[:,:,3]>40)
gate={
 'teal_on_skin_lateral_top':int((teal&~strap&(yy<145)&((xx<78)|(xx>316))).sum()),
 'flat_exact_skin_top':int(((np.abs(a[:,:,:3]-[232,160,110]).sum(axis=2)==0)&(a[:,:,3]>40)&(yy<150)).sum()),
 'strap_teal_px':int((teal&strap).sum()),
 'hip_pants_outside_pelvis_sweep':pop,
 'fix':json.load(open('proof/fix-v13-report.json')),
}
gate['hip_pop_delta_vs_rest']=max(pop.values())-pop['0']
gate['PASS']=gate['teal_on_skin_lateral_top']==0 and gate['flat_exact_skin_top']==0 and gate['hip_pop_delta_vs_rest']==0
json.dump(gate,open('proof/gate-v13.json','w'),indent=1); print(gate)
