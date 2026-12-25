import sys,json
sys.path.insert(0,'/home/hatch/workspace/cape-pantera-round7/pantera/tools')
sys.path.insert(0,'/home/hatch/workspace/cape-pantera-round7/tekken')
from warp import M,CLIPS
from glbkit import sample_clip
FILES={'classic_V4':'/home/hatch/workspace/cape-pantera-round6/pantera/out/classic_V4_thumb_wrist_fist.glb',
'classic_V5_current':'/home/hatch/workspace/cape-pantera-round7/pantera/out/classic_V5_king_skeleton.glb',
'classic_V6':'/home/hatch/workspace/cape-pantera-round8/pantera/out/classic_V6_warpfix.glb',
'snow_leopard_V6':'/home/hatch/workspace/cape-pantera-round8/pantera/out/snow_leopard_V6_warpfix.glb',
'crimson_rage_V5_current':'/home/hatch/workspace/cape-pantera-round7/pantera/out/crimson_rage_V5_king_skeleton.glb',
'crimson_rage_V6':'/home/hatch/workspace/cape-pantera-round8/pantera/out/crimson_rage_V6_warpfix.glb',
'bronze_V6':'/home/hatch/workspace/cape-pantera-round8/pantera/out/bronze_V6_warpfix.glb'}
out={}
for label,path in FILES.items():
 m=M(path);out[label]={c:m.worst(c) for c in CLIPS}
 out[label]['hand_fist_pose']=m.stretch(sample_clip(m.js,m.b,'hand_fist_pose',0.0))
 print(label,{c:(v['p95'],v['max'],v['frac_gt1.5']) for c,v in out[label].items()},flush=True)
json.dump(out,open('/home/hatch/workspace/cape-pantera-round8/pantera/warp_round8.json','w'),indent=1)
