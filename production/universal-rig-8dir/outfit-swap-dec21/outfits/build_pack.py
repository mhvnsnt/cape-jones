#!/usr/bin/env python3
"""Assemble Roxie/Sable(+Velvet) OTHER-outfit swap pack from held material only.
No new character art: renders use cape-dancers-outfit-rigs-dec20 renderer on its
held pieces; catsuit sheets use held 40-cell PNGs; pieces are byte copies."""
import json, os, shutil, glob, hashlib
from PIL import Image, ImageDraw, ImageFont
W=os.path.expanduser("~/workspace/"); OUT=W+"cape-outfit-swap-dec21/outfits/"
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(s): return ImageFont.truetype(FONT,s)
GIRLS=['roxie','sable','velvet']
CUTS=['cold-open','spy-catsuit','detective-trench','disco-dress','evening-gown','varsity-cheer']
CHOWDER={'roxie':'orange tiger, period34 width9, seed19','sable':'white snow-leopard pale rosette, step40 ring4.4-6.4 dot0.9-1.6, seed19','velvet':'yellow cheetah, step30 rx3.5-7, seed19'}
SLOTMAP={'upper_torso':'torso','lower_torso':'pelvis','thigh_L':'thigh_L','thigh_R':'thigh_R','calf_L':'shin_L','calf_R':'shin_R','_overlay':'cloth_remainder (pegged pelvis/lower_torso)','_overlay_upper':'cloth_remainder (pegged torso/upper_torso)'}
reg=json.load(open(W+'cape-dancers-outfit-rigs-dec20/pieces/outfit-rig-registry.json'))
ward=json.load(open(W+'cape-dancers-wardrobe-dec20/wardrobe-registry.json'))
manifest={'pack':'cape-outfit-swap-dec21','date':'2026-12-21','status':'NOT APPROVED pending owner verdict (all source packs); catsuit outfit-swap itself approved Dec20 16:55 per cape-roxie-sable-complete-dec20 gate, 40-cell pack NOT APPROVED',
 'hard_rules':['existing approved/held material only, no new character art','catsuit swap-only, never default','Chowder identity pattern screen-space inside outfit fill, behind shadow/linework, never over body/ink','clean alpha shaped pieces, border alpha 0, no square crops/band slices/segmentation','gate-failed Flow v1/v2 sheets (cape-flow-roxie-sable-dec21) NOT used'],
 'chowder_rule':'fill plate -> screen-space Unmoving Plaid identity pattern masked to fill only -> shadow+linework overlay -> body pieces in rig z-order',
 'slot_taxonomy_clean_fla':['head','torso','pelvis','upper_arm_L/R','forearm_L/R','hand_L/R','thigh_L/R','shin_L/R','foot_L/R','cloth_hair_remainder'],
 'characters':{}}
inventory=[]
DEFECTS={
 ('roxie','spy-catsuit'):'rig cut is sleeveless top + thigh-high legs, cold-open bottom visible at pelvis; NOT the full-coverage 40-cell catsuit',
 ('roxie','evening-gown'):'square chest-panel overlay edge visible',
 ('roxie','varsity-cheer'):'top reads as cold-open top over skirt, no varsity crop/stripe top',
 ('sable','spy-catsuit'):'BROKEN: purple vertical strip only over cold-open top/bottom, purple legs; no catsuit torso',
 ('sable','detective-trench'):'skirt/coat overlay only, cold-open top still showing, no lapels/buttons torso',
 ('sable','disco-dress'):'yellow skirt only, cold-open top with yellow dots (not snow-leopard), no sash bodice',
 ('sable','evening-gown'):'blue column overlay with square top edge, cold-open top peeking, no gown bodice',
 ('sable','varsity-cheer'):'blue skirt only over cold-open top, no varsity top',
 ('velvet','spy-catsuit'):'pelvis cutout shows cold-open bottom',
 ('sable','cold-open'):'default reference only, 1/40 approved front; other 39 default angles owed (browser pilot lane)',
 ('roxie','cold-open'):'default reference only, 1/40 approved front; other 39 default angles owed (browser pilot lane)'}
for girl in GIRLS:
 manifest['characters'][girl]={'chowder_identity':CHOWDER[girl],'outfits':{}}
 for cut in CUTS:
  src=f"{W}cape-dancers-outfit-rigs-dec20/pieces/{girl}/{cut}"
  dst=f"{OUT}{girl}/{cut}/pieces"; os.makedirs(dst,exist_ok=True)
  pieces=[]
  for f in sorted(glob.glob(src+'/*.png')):
   shutil.copy2(f,dst+'/'); name=os.path.basename(f)
   stem=name[:-4]; base,layer=stem.rsplit('-',1) if not stem.endswith('shadow-linework') else (stem[:-len('-shadow-linework')],'shadow-linework')
   info=reg[girl][cut].get(base,{})
   pieces.append({'file':f"{girl}/{cut}/pieces/{name}",'piece':base,'layer':layer,'cell_angle':'front rig pose (only angle held)','slot_rig':info.get('slot',base),'slot_clean_fla':SLOTMAP.get(base,base),'pivot':info.get('pivot'),'parent':info.get('parent'),'z':info.get('z'),'source':f"cape-dancers-outfit-rigs-dec20/pieces/{girl}/{cut}/{name}"})
  entry={'kind':'default-reference' if cut=='cold-open' else 'other-outfit rig cut','approval':'NOT APPROVED pending owner verdict' if cut!='cold-open' else ('Velvet default 40/40' if girl=='velvet' else 'default front 1/40 approved; 39 angles owed'),
   'angles_cells_held':['front rig pose'],'angles_owed':'39/40 spherical cells (all except level-front rig pose); pose bank via rig transforms only, no angle art held',
   'colourway_own':ward['cuts'].get(cut,{}).get('colors',{}).get(girl),'colourway_matching':ward['cuts'].get(cut,{}).get('matching',{}).get(girl),
   'chowder_mask':f"{CHOWDER[girl]}; mask = <piece>-mask.png fill only, screen-space, behind shadow-linework",
   'defects':DEFECTS.get((girl,cut),'front pose reads complete in held contact; no angle proof'),
   'pieces':pieces,'source_dir':f"cape-dancers-outfit-rigs-dec20/pieces/{girl}/{cut}/"}
  manifest['characters'][girl]['outfits'][cut]=entry
  json.dump(entry,open(f"{OUT}{girl}/{cut}/registry.json",'w'),indent=1)
  inventory.append({'character':girl,'outfit':cut,'source':entry['source_dir'],'angles_cells':entry['angles_cells_held'],'pieces_copied':len(pieces),'approval':entry['approval'],'defects':entry['defects']})
 # Tip Jar / outfits-system same-silhouette recolors (superseded by wardrobe cuts)
 for cut in ['spy-catsuit','detective-trench','disco-dress']:
  name=cut+'-tipjar-recolor'; src=f"{W}cape-dancers-outfits-dec20/pieces/{girl}/{cut}"
  dst=f"{OUT}{girl}/{name}/pieces"; os.makedirs(dst,exist_ok=True); pieces=[]
  for f in sorted(glob.glob(src+'/*.png')):
   shutil.copy2(f,dst+'/'); b=os.path.basename(f)[:-4]
   pieces.append({'file':f"{girl}/{name}/pieces/{os.path.basename(f)}",'piece':b,'layer':'recolored torso piece (pattern baked by outfits system, not separated)','cell_angle':'front rig pose','slot_rig':b,'slot_clean_fla':SLOTMAP.get(b,b),'source':f"cape-dancers-outfits-dec20/pieces/{girl}/{cut}/{os.path.basename(f)}"})
  entry={'kind':'Tip Jar side-story recolor, same silhouette as cold-open (superseded by wardrobe cut)','approval':'NOT APPROVED pending owner verdict','angles_cells_held':['front rig pose + Tip Jar scene pose renders'],'angles_owed':'39/40 spherical cells','chowder_mask':CHOWDER[girl]+'; outfits-system texture layer, identity default, alt stars/plaid/dots named in source registry (Velvet renders held only)','defects':'silhouette identical to default by design (gate silhouette_identical=true); not a distinct cut','pieces':pieces,'source_dir':f"cape-dancers-outfits-dec20/pieces/{girl}/{cut}/",'scene':'cape-dancers-outfits-dec20/proof/velvet-roxie-sable-tip-jar-case.mp4 (The Case of the Missing Tip Jar)'}
  manifest['characters'][girl]['outfits'][name]=entry
  json.dump(entry,open(f"{OUT}{girl}/{name}/registry.json",'w'),indent=1)
  inventory.append({'character':girl,'outfit':name,'source':entry['source_dir'],'angles_cells':entry['angles_cells_held'],'pieces_copied':len(pieces),'approval':entry['approval'],'defects':entry['defects']})
# Catsuit 40-cell FLA (Roxie/Sable only; Velvet 40 is default, referenced not copied)
for girl in ['roxie','sable']:
 fla=json.load(open(W+f'cape-clean-alpha-dec20/{girl}/fla-registry.json'))
 dstbase=f"{OUT}{girl}/spy-catsuit-40cell/pieces"; copied=[]; cells=[]
 for cell in fla['cells']:
  lvl=cell['cell'].startswith(('cell17','cell18','cell19','cell20','cell21','cell22','cell23','cell24'))
  cpieces=[]
  for p in cell['pieces']:
   rec={'piece':p['part'],'slot_clean_fla':p['part'],'cell_angle':cell['cell'],'pivot_cell':p.get('pivot_cell'),'pivot_piece':p.get('pivot_piece'),'offset':p.get('offset'),'z':p.get('z'),'border_alpha_max_source':p.get('border_alpha_max'),
        'source':(f"cape-clean-alpha-dec20/{girl}/pieces/{p['file']}" if 'file' in p else 'OWED: '+p.get('status','missing')),'giga_source_dir':f"cape-clean-fla-giga-dec20/pieces/{girl}/{cell['cell']}/"}
   if lvl and 'file' in p:
    d=os.path.join(dstbase,cell['cell']); os.makedirs(d,exist_ok=True)
    shutil.copy2(W+f"cape-clean-alpha-dec20/{girl}/pieces/{p['file']}",d+'/')
    rec['file']=f"{girl}/spy-catsuit-40cell/pieces/{cell['cell']}/{p['file']}"; copied.append(rec)
   cpieces.append(rec)
  cells.append({'cell':cell['cell'],'status':cell.get('status'),'coverage':cell.get('silhouette_coverage'),'piece_count':len(cpieces),'pieces':cpieces,'copied_into_pack':lvl})
 entry={'kind':'full-coverage spy catsuit, swap-only NEVER default','approval':'outfit swap approved Dec20 16:55; 40-cell pack + clean-alpha/giga FLA NOT APPROVED pending owner verdict',
  'angles_cells_held':'40/40 cells (8 yaw x 5 pitch) in source; level row cell17-24 pieces copied into pack, other 32 cells referenced by source path',
  'angles_owed':'0 cells; owed: artist-cleaned exploded-sheet FLA caps, Chowder pattern baked in source cells (screen-space separation owed)',
  'chowder_mask':CHOWDER[girl]+' baked in held cells; swap rule = screen-space inside outfit fill behind linework when separated',
  'defects':('Sable cell17 level-front is APPROVED cold-open default (thin straps+choker), catsuit alt at cape-roxie-sable-complete-dec20/sable/refs/pitch+0_front-catsuit-alt.png; giga cell17 only 6 pieces. Generated identity close not identical; +60 side-right slightly 3q; catsuit legs above ankle on -60 row' if girl=='sable' else 'Roxie giga cell17 15 pieces (hand_L missing), clean-alpha owed 1 piece total; pitch separation subtle +30/-30; -60 heels oversized; proportions fuller than approved front'),
  'pieces_copied_level_row':len(copied),'cells':cells,
  'source_dirs':[f"cape-roxie-sable-complete-dec20/{girl}/cells/ (40 cells)",f"cape-clean-alpha-dec20/{girl}/pieces/ ({sum(len(c['pieces']) for c in cells)} pieces)",f"cape-clean-fla-giga-dec20/pieces/{girl}/ (40 cell dirs)"]}
 manifest['characters'][girl]['outfits']['spy-catsuit-40cell']=entry
 os.makedirs(f"{OUT}{girl}/spy-catsuit-40cell",exist_ok=True)
 json.dump(entry,open(f"{OUT}{girl}/spy-catsuit-40cell/registry.json",'w'),indent=1)
 inventory.append({'character':girl,'outfit':'spy-catsuit-40cell','source':'; '.join(entry['source_dirs']),'angles_cells':['40/40 source, level row copied'],'pieces_copied':len(copied),'approval':entry['approval'],'defects':entry['defects']})
manifest['inventory']=inventory
json.dump(manifest,open(OUT+'outfit-swap-manifest.json','w'),indent=1)
json.dump(inventory,open(OUT+'inventory.json','w'),indent=1)
print('inventory entries',len(inventory),'pieces copied',sum(i['pieces_copied'] for i in inventory))
