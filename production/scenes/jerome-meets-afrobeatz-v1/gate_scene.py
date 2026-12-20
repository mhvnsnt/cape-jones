#!/usr/bin/env python3
"""Scene gates: no crop window (border alpha 0 all layers), chain gold every
AfroBeatz layer, clean alpha/face/hand standards from rig gates (v7/v15/v3)."""
import os,json
LANE=os.path.expanduser('~/workspace/cape-scene-jerome-meets-afrobeatz-dec20')
src=open(f'{LANE}/build_scene.py').read().split('\nif __name__')[0]
g={'__name__':'gate'}; exec(compile(src,'build_scene.py','exec'),g)
t=0.95
while t<g['T_END']:
    g['frame'](t); t+=0.5
gate=g['GATE']
afro=[x for x in gate if x['layer']=='afrobeatz']
out={'gate':'no crop window full-canvas alpha border 0 asserted; chain continuity gold>800 every AfroBeatz layer; clean alpha/face exact/hands full size wrist flush from rig gates',
 'layers_checked':len(gate),'by_layer':{n:sum(1 for x in gate if x['layer']==n) for n in ('jerome','brotherman','afrobeatz')},
 'border_alpha_max':max(x['border_alpha'] for x in gate),
 'afrobeatz_chain_gold_min':min(x['chain_gold_px'] for x in afro),
 'rig_gates':{'afrobeatz_v7':'face v5 approved exact, nose diff 0, eye/mouth covered 1.0, white fringe 0, junction bg 0, overlap 13.5-14, hand deviation 0% (proof/gate-v7.json)',
  'brotherman_v15':'wrist-centered sensed centroid, hand deviation 0%, junction bg 0 except trap_stress_R=1 head_turn_R=2 samples honest (gate-lock v4)',
  'jerome_v3':'wrist standard reference, border 0 margin>=316px over 69 frames incl extremes (proof/gate-v3-nocrop.json)'},
 'pass':all(x['border_alpha']==0 for x in gate) and all(x['chain_gold_px']>800 for x in afro),
 'status':'NOT APPROVED pending owner verdict'}
json.dump(out,open(f'{LANE}/gate-scene.json','w'),indent=1); print(json.dumps(out,indent=1))
