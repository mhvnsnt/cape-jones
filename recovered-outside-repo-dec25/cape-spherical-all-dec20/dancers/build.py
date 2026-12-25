#!/usr/bin/env python3
"""Velvet+Roxie+Sable spherical 8yaw x5pitch=40 cells each. NOT APPROVED.
Velvet: level row existing cast-8dir + generated pitch sheet (20 cells, eye-checked)
+ baked mirrors = 40/40. Roxie/Sable: generation BLOCKED by media safety check
Dec20 (again this lane); only approved front level cell real, 39/40 MISSING labeled,
never faked. Existing golden FLA parts/outfit rigs/Chowder copied in, not modified source."""
import os, json, hashlib, shutil, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
from skimage.morphology import skeletonize
from rtmlib import Wholebody
W=os.path.expanduser('~/workspace'); ROOT=f'{W}/cape-spherical-all-dec20/dancers'
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; H=1400
YAW=['front','3q-front-right','side-right','3q-back-right','back','3q-back-left','side-left','3q-front-left']
PITCH=[('+60-top-down',60),('+30-high',30),('0-level',0),('-30-low',-30),('-60-bottom-up',-60)]
NAMES=["nose","eye_L","eye_R","ear_L","ear_R","shoulder_L","shoulder_R","elbow_L","elbow_R","wrist_L","wrist_R","hip_L","hip_R","knee_L","knee_R","ankle_L","ankle_R","foot_bigtoe_L","foot_smalltoe_L","heel_L","foot_bigtoe_R","foot_smalltoe_R","heel_R"]
BONES=[("shoulder_L","shoulder_R"),("shoulder_L","elbow_L"),("elbow_L","wrist_L"),("shoulder_R","elbow_R"),("elbow_R","wrist_R"),("shoulder_L","hip_L"),("shoulder_R","hip_R"),("hip_L","hip_R"),("hip_L","knee_L"),("knee_L","ankle_L"),("hip_R","knee_R"),("knee_R","ankle_R"),("nose","shoulder_L"),("nose","shoulder_R"),("ankle_L","foot_bigtoe_L"),("ankle_R","foot_bigtoe_R")]
PAL={'outline':(0,200,255),'inner':(255,46,166),'shadow':(51,85,255),'highlight':(255,140,0),'medial':(0,200,90),'bone':(255,60,60),'joint':(255,220,0),'face':(120,255,60)}
det=Wholebody(to_openpose=False,mode="balanced",backend="onnxruntime",device="cpu")
def key_white(im):
    im=im.convert('RGB'); a=np.asarray(im).astype(int); white=a.min(2)>232
    lab,k=ndimage.label(white); border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    bg=np.isin(lab,list(border)); alpha=np.where(bg,0,255).astype(np.uint8)
    alpha=ndimage.binary_erosion(alpha>0,iterations=1).astype(np.uint8)*255
    # drop tiny stray components (sheet artifact square)
    lab2,k2=ndimage.label(alpha>0)
    if k2>1:
        sizes=ndimage.sum(alpha>0,lab2,range(1,k2+1)); keep=np.argmax(sizes)+1
        # keep components >=2% of largest (heels/hands attached normally; medallion etc)
        keepmask=np.isin(lab2,[i+1 for i,s in enumerate(sizes) if s>=0.02*sizes.max()])
        alpha=np.where(keepmask,alpha,0).astype(np.uint8)
    return Image.fromarray(np.dstack([np.asarray(im),alpha]),'RGBA')
def normalize(im):
    a=np.array(im); a[...,3]=np.where(a[...,3]>40,255,0); im=Image.fromarray(a,'RGBA')
    im=im.crop(im.split()[3].getbbox()); s=H/im.height
    im=im.resize((round(im.width*s),H),Image.LANCZOS)
    out=Image.new('RGBA',(im.width+16,H+16),(0,0,0,0)); out.alpha_composite(im,(8,8)); return out
def measure(im):
    a=np.array(im); alpha=a[...,3]>16; ys,xs=np.where(alpha)
    bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
    white=np.full(a.shape[:2]+(3,),255,np.uint8); al=a[...,3:4]/255
    comp=(a[...,:3]*al+white*(1-al)).astype(np.uint8)
    kpts,scores=det(comp[...,::-1].copy()); lm={}
    if len(kpts):
        for i,n in enumerate(NAMES):
            x,y,v=float(kpts[0][i][0]),float(kpts[0][i][1]),float(scores[0][i])
            inbb=bbox[0]-20<=x<=bbox[2]+20 and bbox[1]-20<=y<=bbox[3]+20
            xi,yi=int(round(x)),int(round(y))
            near=bool(alpha[max(0,yi-15):yi+16,max(0,xi-15):xi+16].any()) if inbb else False
            lm[n]={'xy':[round(x,1),round(y,1)],'visibility':round(v,3),'valid':bool(inbb and near and v>=0.3)}
    # enclosed transparent holes inside silhouette (white-hole check): bg components not touching border, within bbox
    lab,k=ndimage.label(~alpha); border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    holes=[int((lab==i).sum()) for i in range(1,k+1) if i not in border]
    ba=a[...,3]
    return {'bbox':bbox,'figure_height_px':int(bbox[3]-bbox[1]+1),'border_alpha_max':int(max(ba[0].max(),ba[-1].max(),ba[:,0].max(),ba[:,-1].max())),
      'enclosed_transparent_holes_px':sorted(holes,reverse=True)[:8],'pose_found':bool(lm),'landmarks':lm,
      'valid_landmarks':sum(1 for v in lm.values() if v['valid'])}
def gp(char,name,im,m):
    a=np.array(im); alpha=a[...,3]>16; lum=a[...,:3].astype(float).mean(2)
    inkfill=alpha&(lum<70); ink=inkfill&~ndimage.binary_erosion(inkfill,iterations=2)
    shadow=alpha&(lum>=70)&(lum<140); hi=alpha&(lum>205)
    edge=np.array(im.split()[3].filter(ImageFilter.FIND_EDGES))>40
    full=np.zeros(im.size[::-1]+(4,),np.uint8)
    full[shadow]=PAL['shadow']+(110,); full[hi]=PAL['highlight']+(110,); full[ink]=PAL['inner']+(255,)
    sk=skeletonize(alpha[::2,::2]); ys,xs=np.where(sk); full[ys*2,xs*2]=PAL['medial']+(255,)
    full[edge]=PAL['outline']+(255,); full=Image.fromarray(full,'RGBA')
    skel=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(skel); lm=m['landmarks']
    for p,q in BONES:
        if p in lm and q in lm and lm[p]['valid'] and lm[q]['valid']:
            d.line([tuple(lm[p]['xy']),tuple(lm[q]['xy'])],fill=PAL['bone']+(255,),width=6)
    for n,v in lm.items():
        if v['valid']:
            x,y=v['xy']; c=PAL['face'] if n in NAMES[:5] else PAL['joint']
            d.ellipse([x-10,y-10,x+10,y+10],fill=c+(255,),outline=(0,0,0,255),width=3)
    for suf,ovs in [('skeleton',[skel]),('full-linework',[full]),('combined',[full,skel])]:
        bg=Image.new('RGBA',im.size,(255,255,255,255)); bg.alpha_composite(im)
        for ov in ovs: bg.alpha_composite(ov)
        dd=ImageDraw.Draw(bg); dd.text((12,10),f'GP {char} {name} {suf}',font=ImageFont.truetype(FONT,28),fill=(200,0,0))
        lx=12
        for kk,c in PAL.items():
            dd.rectangle([lx,im.height-34,lx+22,im.height-12],fill=c,outline=(0,0,0))
            dd.text((lx+26,im.height-32),kk,font=ImageFont.truetype(FONT,16),fill=(0,0,0)); lx+=30+11*len(kk)
        bg.convert('RGB').save(f'{ROOT}/{char}/gp/gp-{name}-{suf}.jpg',quality=88)

CHARS={
 'velvet':{'identity':'deep brown skin, huge dark afro curls covering eyes (eyes never visible), purple lips, yellow cheetah one-piece, gold hip medallion, pink platform heels',
   'chowder':'Velvet yellow cheetah, seed19 count300 rx7-16 ry5-11 x0.93 screen-space inside outfit fill behind linework, never baked/randomized',
   'golden':f'{W}/cape-velvet-golden-dec19','spec':'velvet-rig-spec.json'},
 'roxie':{'identity':'fair skin, long red hair blunt bangs covering eyes (eyes NEVER shown under bangs), red lips, orange tiger two-piece, gold pendant, pink platform heels, tallest',
   'chowder':'Roxie orange tiger, seed19 exact cold-open layer screen-space inside outfit fill behind linework, never baked/randomized',
   'golden':f'{W}/cape-dancers-golden-dec19/roxie','spec':'roxie-rig-spec.json'},
 'sable':{'identity':'warm brown skin, wavy brown shoulder hair, brown eyes, white snow-leopard two-piece black trim/harness straps silver rings, pink platform heels; only rig approved (front)',
   'chowder':'Sable white snow-leopard pale rosette, seed19 exact cold-open layer screen-space inside outfit fill behind linework, never baked/randomized',
   'golden':f'{W}/cape-dancers-golden-dec19/sable','spec':'sable-rig-spec.json'}}
# ---- gather cells ----
cells={c:{} for c in CHARS}  # (pitch,yaw)->(im,source)
for n in YAW:
    p=f'{W}/cape-cast-8dir-dec20/velvet-roxie/velvet/directions/velvet-{n}.png'
    cells['velvet'][('0-level',n)]=(Image.open(p).convert('RGBA'),'existing level row cast-8dir (front approved golden; 3Q/side/back generated eye-checked; left baked mirrors)')
sheet=Image.open(f'{ROOT}/velvet/refs/media-generation-animation-production-model-she-0-600ad78d-60a1-4c1c-9c40-cb1c0e6d0ecc.webp')
pitch_rows=['+60-top-down','+30-high','-30-low','-60-bottom-up']; yaw_cols=YAW[:5]
for j,pr in enumerate(pitch_rows):
    for i,yc in enumerate(yaw_cols):
        crop=sheet.crop((i*384,j*600,(i+1)*384,(j+1)*600))
        cells['velvet'][(pr,yc)]=(normalize(key_white(crop)),'generated pitch sheet identity-locked from approved front, eye-checked standalone sheet; pitch at every yaw incl 3Q/side')
    for src,dst in [('3q-front-right','3q-front-left'),('side-right','side-left'),('3q-back-right','3q-back-left')]:
        cells['velvet'][(pr,dst)]=(cells['velvet'][(pr,src)][0].transpose(Image.FLIP_LEFT_RIGHT),f'baked vertical-axis mirror of {src} pitch {pr}, never runtime negative scale')
cells['roxie'][('0-level','front')]=(Image.open(f'{W}/cape-cast-8dir-dec20/velvet-roxie/roxie/directions/roxie-front.png').convert('RGBA'),'approved golden front, unchanged')
cells['sable'][('0-level','front')]=(Image.open(f'{W}/cape-cast-8dir-dec20/sable-jerome/sable/directions/01-front.png').convert('RGBA'),'approved front rig assembly, unchanged')

outfit_reg=json.load(open(f'{W}/cape-dancers-outfit-rigs-dec20/pieces/outfit-rig-registry.json'))
master={'standard':'8 yaw x 5 pitch = 40 cells/character; master dial (yaw,pitch) swaps whole body+head+shoulders together; pitch rows at EVERY yaw incl three-quarter/side; opposite yaw baked mirror; arms-front layer law; Chowder screen-space separate layer inside outfit fill behind linework, never baked; clean shaped alpha border0; generated FLA pieces only, no procedural/square crop',
 'status':'NOT APPROVED pending owner verdict','characters':{}}
for char,cfg in CHARS.items():
    base=f'{ROOT}/{char}'
    for d in ['cells','fla','expressions','hands','poses','outfits','gp','proof']: os.makedirs(f'{base}/{d}',exist_ok=True)
    # FLA golden parts + expressions + hands (existing generated pieces, copied)
    parts=f"{cfg['golden']}/parts"
    for f in sorted(os.listdir(parts)):
        shutil.copy(f'{parts}/{f}',f'{base}/fla/{f}')
        if f.startswith(('mouth_','eye_')): shutil.copy(f'{parts}/{f}',f'{base}/expressions/{f}')
        if f.startswith('hand_'):
            shutil.copy(f'{parts}/{f}',f'{base}/hands/{f}')
            # baked mirror = opposite hand (labeled; dorsal/palm/side views not in existing library)
            Image.open(f'{parts}/{f}').convert('RGBA').transpose(Image.FLIP_LEFT_RIGHT).save(f"{base}/hands/{f[:-4]}-opposite-baked-mirror.png")
    shutil.copy(f"{cfg['golden']}/{cfg['spec']}",f'{base}/fla/rig-spec.json')
    # outfits approved Dec20 16:55 copied + registry excerpt + chowder layer separate
    src_out=f'{W}/cape-dancers-outfit-rigs-dec20/pieces/{char}'
    if os.path.isdir(src_out): shutil.copytree(src_out,f'{base}/outfits/pieces',dirs_exist_ok=True)
    shutil.copy(f'{W}/cape-dancers-chowder-exact-dec20/proof/cold-open-exact-pattern-layer.png',f'{base}/outfits/chowder-exact-pattern-layer-separate.png')
    json.dump({'character':char,'chowder_layer':cfg['chowder'],'layer_order':['outfit fill','Chowder screen-space pattern masked to fill only','shadow+linework overlay','body pieces rig z (arms front top layer)'],
      'swap_rule':'same pivot/scale/z per slot for every outfit (approved outfit rigs Dec20 16:55)','registry':outfit_reg.get(char,{})},
      open(f'{base}/outfits/outfit-swap-registry.json','w'),indent=1)
    # poses: existing all-three dance reference + neutral cells (honest: no isolated per-char dance library held)
    shutil.copy(f'{W}/cape-dancers-golden-dec19/dance/dance-contact-sheet.png',f'{base}/poses/dance-contact-sheet-all-three-reference.png')
    json.dump({'character':char,'neutral':'spherical cells/ (40-cell dial)','dance_reference':'poses/dance-contact-sheet-all-three-reference.png (existing all-three dance, not isolated per-character library)',
      'owed':'isolated per-character pose/dance FLA library at each yaw/pitch; hand dorsal/palm/side views both hands (existing hand_* front pieces + baked opposite mirrors in hands/); expression head swaps per yaw/pitch (existing mouth/eye front swaps in expressions/; Roxie eyes never shown under bangs)'},
      open(f'{base}/poses/pose-library-registry.json','w'),indent=1)
    # cells + measure + GP
    records=[]; present=0
    for pr,pdeg in PITCH:
        for yi,yc in enumerate(YAW):
            key=(pr,yc); name=f'pitch{pdeg:+d}_{yc}'
            if key in cells[char]:
                im,src=cells[char][key]; im.save(f'{base}/cells/{name}.png')
                m=measure(im); gp(char,name,im,m); present+=1
                records.append({'cell':name,'yaw':yc,'yaw_index':yi,'pitch_deg':pdeg,'present':True,'source':src,
                  'file':f'cells/{name}.png','gp':[f'gp/gp-{name}-{s}.jpg' for s in ['skeleton','full-linework','combined']],
                  'sha256':hashlib.sha256(open(f'{base}/cells/{name}.png','rb').read()).hexdigest()[:16],
                  'size':list(im.size),**{k:m[k] for k in ['figure_height_px','border_alpha_max','enclosed_transparent_holes_px','pose_found','valid_landmarks','bbox']},
                  'landmarks':{k:v['xy'] for k,v in m['landmarks'].items() if v['valid']}})
            else:
                records.append({'cell':name,'yaw':yc,'yaw_index':yi,'pitch_deg':pdeg,'present':False,
                  'missing_reason':'media generation blocked by safety check Dec20 (this lane + prior cast lane); not retried/rewritten per tool instruction; no procedural/mirror-of-front fake made'})
    gate={'character':char,'status':'NOT APPROVED pending owner verdict','identity':cfg['identity'],
      'cells_total':40,'cells_present':present,'cells_missing':40-present,
      'count_explicit':f'{present}/40 present, {40-present}/40 missing',
      'per_pitch_present':{pr:sum(1 for r in records if r['pitch_deg']==pd and r['present']) for pr,pd in PITCH},
      'per_yaw_present':{yc:sum(1 for r in records if r['yaw']==yc and r['present']) for yc in YAW},
      'border_alpha_all_zero':all(r.get('border_alpha_max',0)==0 for r in records if r['present']),
      'pose_found_count':sum(1 for r in records if r.get('pose_found')),
      'cells':records}
    json.dump(gate,open(f'{base}/proof/gate.json','w'),indent=1)
    # 40-cell chart 8x5 + GP chart
    CW,CH=300,470
    for kind in ['chart','gp-chart']:
        sh=Image.new('RGB',(CW*8,CH*5),(24,18,44)); d=ImageDraw.Draw(sh)
        for ri,(pr,pd) in enumerate(PITCH):
            for yi,yc in enumerate(YAW):
                x,y=yi*CW,ri*CH; rec=[r for r in records if r['pitch_deg']==pd and r['yaw']==yc][0]
                if rec['present']:
                    p=f"{base}/cells/{rec['cell']}.png" if kind=='chart' else f"{base}/gp/gp-{rec['cell']}-combined.jpg"
                    im=Image.open(p).convert('RGBA'); im.thumbnail((CW-16,CH-52))
                    sh.paste(im,(x+(CW-im.width)//2,y+4),im)
                else:
                    d.rectangle([x+16,y+40,x+CW-16,y+CH-90],outline=(255,80,80),width=4)
                    d.text((x+52,y+CH//2-30),'MISSING',font=ImageFont.truetype(FONT,36),fill=(255,80,80))
                    d.text((x+30,y+CH//2+16),'generation blocked',font=ImageFont.truetype(FONT,20),fill=(255,160,160))
                d.text((x+8,y+CH-42),f"{pd:+d} {yc}",font=ImageFont.truetype(FONT,19),fill=(255,255,255))
        sh.save(f'{base}/proof/{char}-spherical-40cell-{kind}.jpg',quality=90)
    # expression/hand sheet
    libs=sorted(os.listdir(f'{base}/expressions'))+sorted(os.listdir(f'{base}/hands'))
    cols=6; rows=math.ceil(len(libs)/cols); TW,TH=260,300
    sh=Image.new('RGB',(TW*cols,TH*rows),(24,18,44)); d=ImageDraw.Draw(sh)
    for i,f in enumerate(libs):
        sub='expressions' if f in os.listdir(f'{base}/expressions') else 'hands'
        im=Image.open(f'{base}/{sub}/{f}').convert('RGBA'); im.thumbnail((TW-20,TH-52))
        x,y=(i%cols)*TW,(i//cols)*TH; sh.paste(im,(x+(TW-im.width)//2,y+4),im)
        d.text((x+8,y+TH-42),f[:30],font=ImageFont.truetype(FONT,17),fill=(255,255,255))
    sh.save(f'{base}/proof/{char}-expressions-hands-sheet.jpg',quality=90)
    master['characters'][char]={'identity':cfg['identity'],'chowder':cfg['chowder'],'cells_present':present,'cells_missing':40-present,
      'yaw_dial':{str(i):n for i,n in enumerate(YAW)},'pitch_dial':{str(i):f'{pd:+d}' for i,(pr,pd) in enumerate(PITCH)},
      'gate':f'{char}/proof/gate.json','chart':f'{char}/proof/{char}-spherical-40cell-chart.jpg',
      'fla':'fla/ existing golden generated pieces + rig-spec.json; pitch-cell piece cutting owed (whole-cell symbols in cells/, no procedural cut)',
      'expressions':'expressions/ mouth'+(' (eyes never shown under bangs)' if char=='roxie' else '/eye')+' front swaps; per-angle head swaps owed',
      'hands':'hands/ existing hand_* + baked opposite mirrors; dorsal/palm/side both-hand views owed',
      'outfits':'outfits/ approved rig pieces + outfit-swap-registry.json same pivot/scale/z, Chowder layer separate'}
    print(char,present,'/40',flush=True)
json.dump(master,open(f'{ROOT}/master-dial-registry.json','w'),indent=1)
# proof video: velvet yaw tour at each pitch + pitch sweeps; roxie/sable front + missing chart
frames=[]
def frame(im,label):
    c=Image.new('RGB',(720,960),(24,18,44)); t=im.copy().convert('RGBA'); t.thumbnail((680,860))
    c.paste(t,((720-t.width)//2,10),t); d=ImageDraw.Draw(c)
    d.text((16,900),label,font=ImageFont.truetype(FONT,30),fill=(255,255,255)); return c
for pr,pd in PITCH:
    for yc in YAW:
        frames.append(frame(Image.open(f'{ROOT}/velvet/cells/pitch{pd:+d}_{yc}.png'),f'Velvet {pd:+d} {yc}'))
for char in ['roxie','sable']:
    frames.append(frame(Image.open(f'{ROOT}/{char}/cells/pitch+0_front.png'),f'{char} level front ONLY 1/40'))
    ch=Image.open(f'{ROOT}/{char}/proof/{char}-spherical-40cell-chart.jpg'); ch.thumbnail((720,880))
    c=Image.new('RGB',(720,960),(24,18,44)); c.paste(ch,((720-ch.width)//2,10))
    ImageDraw.Draw(c).text((16,900),f'{char} 39/40 MISSING blocked',font=ImageFont.truetype(FONT,30),fill=(255,120,120)); frames.append(c)
os.makedirs(f'{ROOT}/proof/frames',exist_ok=True)
for i,f in enumerate(frames): f.save(f'{ROOT}/proof/frames/{i:03d}.png')
subprocess.run(['ffmpeg','-y','-framerate','2','-i',f'{ROOT}/proof/frames/%03d.png','-c:v','libx264','-pix_fmt','yuv420p',f'{ROOT}/proof/dancers-spherical-proof.mp4'],capture_output=True)
print('video frames',len(frames))
