import importlib.util, json, os, sys
import numpy as np
from PIL import Image, ImageDraw
ROOT=os.path.dirname(os.path.abspath(__file__)); PROOF=f'{ROOT}/proof'
sys.path.insert(0,f'{ROOT}/wardrobe'); import wardrobe as wd
spec=importlib.util.spec_from_file_location('wardrobe_orig',os.path.expanduser('~/workspace/cape-dancers-chowder-mask-dec20/wardrobe/wardrobe.py'))
orig=importlib.util.module_from_spec(spec); spec.loader.exec_module(orig)

# Gate 1: add-only vs exact original cut. Every upper overlay piece for
# every girl/cut must be pixel-identical to the original, except Sable
# trench where the ONLY diff is the added choker connector bbox.
gate={'owner':'Dec20 16:42 CST strap thickness/cut changed, only add connector, edit nothing else','pieces':{}}
for girl in ('velvet','roxie','sable'):
    for cut in ('detective-trench','spy-catsuit','evening-gown'):
        a=wd.upper_overlay_piece(wd.RIGS[girl],girl,cut)
        b=orig.upper_overlay_piece(orig.RIGS[girl],girl,cut)
        arr_a,fill_a,pad_a=a; arr_b,fill_b,pad_b=b
        same_shape=arr_a.shape==arr_b.shape
        diff=(np.abs(arr_a-arr_b).max(axis=2)>0) if same_shape else np.ones(arr_a.shape[:2],bool)
        ys,xs=np.where(diff)
        gate['pieces'][f'{girl}/{cut}']=dict(same_shape=bool(same_shape),pad_same=bool(pad_a==pad_b),
            diff_px=int(diff.sum()),fill_diff_px=int((fill_a!=fill_b).sum()) if same_shape else None,
            diff_bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if len(xs) else None)
others=[v for k,v in gate['pieces'].items() if k!='sable/detective-trench']
sable=gate['pieces']['sable/detective-trench']
gate['add_only_pass']=bool(all(v['diff_px']==0 and v['fill_diff_px']==0 for v in others)
    and sable['same_shape'] and sable['diff_px']>0
    and sable['diff_bbox'][3]-sable['diff_bbox'][1]<=24)  # choker band height only

# Gate 2: pattern mask law still holds, trench on vs off, arms crossed
CROSS=dict(upper_arm_L=18,upper_arm_R=-18,forearm_L=-105,forearm_R=105,upper_torso=4,head=-3)
def render(girl,pattern):
    mod=wd.RIGS[girl]; scale=mod.SPEC['scale']; d=mod.Pose().pelvis
    pelvis=(d[0]+(380-540)/scale,d[1]+(1090-1207)/scale)
    pose=mod.Pose(pelvis=pelvis,angles=dict(CROSS))
    return wd.render_girl(girl,pose,'detective-trench',canvas=(760,1220),pattern=pattern,return_mask=True,return_owner=True)
gate['mask']={}
imgs={}
for girl in ('velvet','roxie','sable'):
    img,om,spots,owner=render(girl,True); off,_,_,_=render(girl,False)
    imgs[girl]=img
    changed=(np.abs(img[...,:3]-off[...,:3]).max(axis=2)>8)&(img[...,3]>128)
    gate['mask'][girl]=dict(changed_outside_visible_outfit=int((changed&~om).sum()),
        changed_on_body_hair_hand_ink=int((changed&(owner==2)).sum()))
gate['result']='PASS' if gate['add_only_pass'] and all(
    v['changed_outside_visible_outfit']==0 and v['changed_on_body_hair_hand_ink']==0
    for v in gate['mask'].values()) else 'FAIL'
os.makedirs(PROOF,exist_ok=True)
json.dump(gate,open(f'{PROOF}/gate-strap-restore.json','w'),indent=1); print(json.dumps(gate,indent=1))

def cell(img,w=380,h=610):
    im=Image.fromarray(np.clip(img,0,255).astype(np.uint8)).convert('RGBA')
    bg=Image.new('RGBA',im.size,(38,16,66,255)); bg.alpha_composite(im)
    return bg.convert('RGB').resize((w,h)),bg
sheet=Image.new('RGB',(380*3,610+30),(38,16,66)); d=ImageDraw.Draw(sheet)
for i,g in enumerate(('velvet','roxie','sable')):
    c,_=cell(imgs[g]); sheet.paste(c,(i*380,30))
    d.text((i*380+10,8),f'{g} trench exact cut'+(' + choker only' if g=='sable' else ' unchanged'),fill=(255,240,180))
sheet.save(f'{PROOF}/trench-exact-cut-choker-only.jpg',quality=90)
_,bg=cell(imgs['sable'])
bg.crop((150,40,610,560)).resize((920,1040)).convert('RGB').save(f'{PROOF}/zoom-sable-exact-straps-choker.jpg',quality=92)
print('sheets done')
