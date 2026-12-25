import sys,re,collections,json,csv,os
sys.path.insert(0,"/home/hatch/workspace/cape-tekken-bankB-dec19/tools")
from t7_anim64 import mota_anims
out={}
for name,p in [("kin_King","/home/hatch/workspace/cape-tekken-bankB-dec19/proof/kinrotsm.arc"),
               ("dnc","/home/hatch/workspace/cape-tekken-bankB-dec19/src/dncrotsm.arc"),
               ("common","/home/hatch/workspace/cape-tekken-bankB-dec19/src/common.arc")]:
 d=open(p,'rb').read(); blocks=[m.start() for m in re.finditer(b'MOTA',d)]; bl=[]
 for m0 in blocks:
  try: offs=mota_anims(d,m0)
  except Exception: offs=[]
  c=collections.Counter()
  for o in offs:
   oo=m0+o; t=d[oo+1] if d[oo]==0 else d[oo]; c[hex(t)]+=1
  bl.append({"clips":len(offs),"formats":dict(c)})
 out[name]={"path":p,"bytes":len(d),"mota_blocks":bl}
# named walk/step rows in the only held move table (dnc)
rows=list(csv.reader(open("/home/hatch/workspace/cape-tekken-bankB-dec19/stage/out/dnc-move-table.csv")))
hdr=rows[0]; walk=[r for r in rows[1:] if re.search(r'walk|WALK',r[1]+r[2])]
out["dnc_named_walk_rows"]={"count":len(walk),"formats":dict(collections.Counter(r[7] for r in walk)),
 "examples":[r[1:9] for r in walk[:12]]}
out["exe_sampler_present"]=os.path.exists("/home/hatch/workspace/cape-tekken-bankB-dec19/tools/exe_re/emulate_sampler.py")
out["kin_decoded_clip_held"]={"file":"cape-tekken-bankB-dec19/proof/kin_stance_wh.json",
 "clip":"kinrotsm block0 clip132 nakg_kg2kam(DVD) 0xC8 King kamae stance (fighting stance, not walk/idle)"}
out["verdict"]=("No usable male walk clip in held banks: every named walk clip in the held move table is "
 "0x64 compressed; the 0x64->pose path (t7_anim64_to_c8.py) requires the game exe sampler "
 "(tools/exe_re/emulate_sampler.py + TekkenGame-Win64-Shipping.exe), neither held in this workspace; "
 "per TEKKEN-SHOW-WAVES.md 0x64 clips pose crumpled without it and no guessed rotation ships. "
 "Only decoded King clip held is the 0xC8 kamae fighting stance. Parametric masculine rebuild used, labelled.")
json.dump(out,open("/home/hatch/workspace/cape-walk-cape-fix-dec19/laneA/tekken_audit.json","w"),indent=1)
print(json.dumps(out,indent=1))
