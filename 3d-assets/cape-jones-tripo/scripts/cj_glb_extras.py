# Write each clip's facts (speed, frames, mocap source) into the GLB's animation extras + a sidecar JSON.
import bpy,sys,json,struct
blend,glb,side=sys.argv[-3],sys.argv[-2],sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=blend)
info={a.name:{'cj_speed_mps':round(float(a.get('cj_speed_mps',0)),3),'frames':int(a.get('cj_frames',0)),'fps':30,'loop':True,
      'source':str(a.get('cj_source','')),'jaw':str(a.get('cj_jaw',''))} for a in bpy.data.actions}
b=open(glb,'rb').read(); l=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+l]); rest=b[20+l:]
for a in j['animations']:
    if a['name'] in info: a['extras']=info[a['name']]
j.setdefault('asset',{})['extras']={'credit':'The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.',
  'blink':'CapeJones_Eyes morph targets blink_L, blink_R','jaw':'Jaw bone, rotate about local X, negative opens (-6 half, -12 wide)'}
js=json.dumps(j,separators=(',',':')).encode(); js+=b' '*((4-len(js)%4)%4)
out=struct.pack('<III',0x46546C67,2,12+8+len(js)+len(rest))+struct.pack('<II',len(js),0x4E4F534A)+js+rest
open(glb,'wb').write(out); json.dump(info,open(side,'w'),indent=1); print(json.dumps(info))
