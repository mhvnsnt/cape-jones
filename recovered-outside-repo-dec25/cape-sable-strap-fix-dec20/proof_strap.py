import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
ROOT=os.path.dirname(os.path.abspath(__file__)); PROOF=f'{ROOT}/proof'
sys.path.insert(0,f'{ROOT}/wardrobe')
CROSS=dict(upper_arm_L=18,upper_arm_R=-18,forearm_L=-105,forearm_R=105,upper_torso=4,head=-3)
def job(spec):
    girl,cut,pattern=spec
    sys.path.insert(0,f'{ROOT}/wardrobe'); import wardrobe as wd
    mod=wd.RIGS[girl]; scale=mod.SPEC['scale']; d=mod.Pose().pelvis
    pelvis=(d[0]+(380-540)/scale,d[1]+(1090-1207)/scale)
    pose=mod.Pose(pelvis=pelvis,angles=dict(CROSS))
    img,om,spots,owner=wd.render_girl(girl,pose,cut,canvas=(760,1220),pattern=pattern,return_mask=True,return_owner=True)
    tag=f'{girl}-{cut}-{"on" if pattern else "off"}'
    Image.fromarray(np.clip(img,0,255).astype(np.uint8)).save(f'{PROOF}/{tag}.png')
    np.savez_compressed(f'{PROOF}/{tag}.npz',om=om,owner=owner,spots=spots)
    return tag
if __name__=='__main__':
    os.makedirs(PROOF,exist_ok=True)
    cuts=['detective-trench','spy-catsuit','disco-dress','evening-gown','varsity-cheer']
    jobs=[(g,c,True) for g in ('velvet','roxie','sable') for c in cuts]+[(g,'detective-trench',False) for g in ('velvet','roxie','sable')]
    from multiprocessing import Pool
    with Pool(4) as pool:
        for t in pool.imap_unordered(job,jobs): print('done',t,flush=True)
    gate={'owner':'Dec20 16:29 CST Sable straps over shoulders/neck + choker, pattern behind body good','girls':{}}
    for g in ('velvet','roxie','sable'):
        on=np.asarray(Image.open(f'{PROOF}/{g}-detective-trench-on.png')).astype(float)
        off=np.asarray(Image.open(f'{PROOF}/{g}-detective-trench-off.png')).astype(float)
        z=np.load(f'{PROOF}/{g}-detective-trench-on.npz'); om,owner=z['om'],z['owner']
        changed=(np.abs(on[...,:3]-off[...,:3]).max(axis=2)>8)&(on[...,3]>128)
        gate['girls'][g]=dict(pattern_changed_px=int(changed.sum()),
          changed_outside_visible_outfit=int((changed&~om).sum()),
          changed_on_body_hair_hand_ink=int((changed&(owner==2)).sum()),
          visible_outfit_px=int(om.sum()))
    gate['result']='PASS' if all(v['changed_outside_visible_outfit']==0 and v['changed_on_body_hair_hand_ink']==0 for v in gate['girls'].values()) else 'FAIL'
    json.dump(gate,open(f'{PROOF}/gate-strap.json','w'),indent=1); print(gate)
    # contact: trench row big + all cuts
    def cell(g,c,w=380,h=610):
        im=Image.open(f'{PROOF}/{g}-{c}-on.png').convert('RGBA')
        bg=Image.new('RGBA',im.size,(38,16,66,255)); bg.alpha_composite(im)
        return bg.convert('RGB').resize((w,h))
    sheet=Image.new('RGB',(380*3,610+30),(38,16,66)); d=ImageDraw.Draw(sheet)
    for i,g in enumerate(('velvet','roxie','sable')):
        sheet.paste(cell(g,'detective-trench'),(i*380,30)); d.text((i*380+10,8),f'{g} trench straps+choker',fill=(255,240,180))
    sheet.save(f'{PROOF}/trench-straps-fixed.jpg',quality=90)
    sheet2=Image.new('RGB',(300*5,30+480*3),(38,16,66)); d=ImageDraw.Draw(sheet2)
    for r,g in enumerate(('velvet','roxie','sable')):
        for i,c in enumerate(cuts):
            sheet2.paste(cell(g,c,300,480),(i*300,30+r*480))
            if r==0: d.text((i*300+8,8),c,fill=(255,240,180))
    sheet2.save(f'{PROOF}/all-outfits-corrected.jpg',quality=88)
    # Sable zoom neck/shoulders from trench render (top region)
    im=Image.open(f'{PROOF}/sable-detective-trench-on.png').convert('RGBA')
    bg=Image.new('RGBA',im.size,(38,16,66,255)); bg.alpha_composite(im)
    bg.crop((150,40,610,560)).resize((920,1040)).convert('RGB').save(f'{PROOF}/zoom-sable-straps-choker.jpg',quality=92)
    print('sheets done')
