import subprocess,json,pathlib,base64,urllib.request,concurrent.futures,time,os,hashlib
R=pathlib.Path.home()/"workspace/cape-pantera-round8"; REPO="mhvnsnt/cape-jones"
token=subprocess.check_output(["gh","auth","token"],text=True).strip()
def api(m,p,data=None):
 for a in range(6):
  try:
   req=urllib.request.Request(f"https://api.github.com/repos/{REPO}/{p}",method=m,data=json.dumps(data).encode() if data is not None else None,headers={"Authorization":f"Bearer {token}","Accept":"application/vnd.github+json","Content-Type":"application/json"})
   with urllib.request.urlopen(req,timeout=180) as r: return json.load(r)
  except Exception as e: print("retry",m,p,a,e,flush=True);time.sleep(3*(a+1))
 raise RuntimeError(p)
files=[
 ("cape/chunks/MANIFEST.json","3d-assets/cape-jones-tripo/cape-jones-tripo-rigged-round8.glb.chunks/MANIFEST.json"),
 ("cape/chunks/part00.b64","3d-assets/cape-jones-tripo/cape-jones-tripo-rigged-round8.glb.chunks/part00.b64"),
 ("cape/chunks/part01.b64","3d-assets/cape-jones-tripo/cape-jones-tripo-rigged-round8.glb.chunks/part01.b64"),
 ("cape/chunks/part02.b64","3d-assets/cape-jones-tripo/cape-jones-tripo-rigged-round8.glb.chunks/part02.b64"),
 ("cape/chunks/part03.b64","3d-assets/cape-jones-tripo/cape-jones-tripo-rigged-round8.glb.chunks/part03.b64"),
 ("cape/chunks/part04.b64","3d-assets/cape-jones-tripo/cape-jones-tripo-rigged-round8.glb.chunks/part04.b64"),
 ("cape/chunks/part05.b64","3d-assets/cape-jones-tripo/cape-jones-tripo-rigged-round8.glb.chunks/part05.b64"),
 ("cape/proof/cape-jones-round8-cape-proof.mp4","3d-assets/cape-jones-tripo/proof/cape-jones-round8-cape-proof.mp4"),
 ("cape/proof/contact_sheet.png","3d-assets/cape-jones-tripo/proof/round8-cape-contact-sheet.png"),
 ("cape/REPORT.md","3d-assets/cape-jones-tripo/ROUND8-CAPE.md"),
 ("cape/reports/metrics.json","3d-assets/cape-jones-tripo/round8-cape-metrics.json"),
 ("pantera/out/classic_V6_warpfix.glb","characters/pantera/show-rig/glb-round8/classic_V6_warpfix.glb"),
 ("pantera/out/snow_leopard_V6_warpfix.glb","characters/pantera/show-rig/glb-round8/snow_leopard_V6_warpfix.glb"),
 ("pantera/out/crimson_rage_V6_warpfix.glb","characters/pantera/show-rig/glb-round8/crimson_rage_V6_warpfix.glb"),
 ("pantera/out/bronze_V6_warpfix.glb","characters/pantera/show-rig/glb-round8/bronze_V6_warpfix.glb"),
 ("pantera/REPORT.md","characters/pantera/show-rig/ROUND8-2026-12-19.md"),
 ("pantera/warp_round8.json","characters/pantera/show-rig/glb-round8/warp_round8.json"),
 ("pantera/dense_scan.json","characters/pantera/show-rig/glb-round8/dense_scan.json"),
 ("scene/pantera-vs-cape-fight-round8.mp4","production/pantera-show/round8/pantera-vs-cape-fight-round8.mp4"),
 ("scene/pantera-swap-scene-round8.mp4","production/pantera-show/round8/pantera-swap-scene-round8.mp4"),
 ("scene/fight-contact-sheet.png","production/pantera-show/round8/fight-contact-sheet.png"),
 ("scene/swap-contact-sheet.png","production/pantera-show/round8/swap-contact-sheet.png"),
 ("scene/checks.json","production/pantera-show/round8/checks.json"),
 ("scene/REPORT.md","production/pantera-show/round8/REPORT.md"),
 ("scene/build_scenes.py","production/pantera-show/round8/build_scenes.py"),
]
entries={}
def blob(pair):
 src,dst=pair; data=(R/src).read_bytes(); print(src,len(data),hashlib.sha256(data).hexdigest()[:12],flush=True)
 b=api("POST","git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
 entries[dst]={"path":dst,"mode":"100644","type":"blob","sha":b["sha"]}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex: list(ex.map(blob,files))
for attempt in range(5):
 main=api("GET","git/ref/heads/main"); base=main["object"]["sha"]
 bc=api("GET",f"git/commits/{base}")
 tree=api("POST","git/trees",{"base_tree":bc["tree"]["sha"],"tree":list(entries.values())})
 msg="Round8: fix all round7 defects (cape re-solve, Pantera V6 warp, fight contact)\n\nCape attachment penetration <2% all 22 clips, edge p95 <1.6, collar float beaten, specks gone. Pantera V6 heavy/medium p95 1.115/1.124 (stale r7 table corrected, tail weights restored). Fight/swap contact measured, facing 14/14, Jones 2D/Pantera 3D."
 commit=api("POST","git/commits",{"message":msg,"tree":tree["sha"],"parents":[base]})
 try:
  api("PATCH","git/refs/heads/main",{"sha":commit["sha"],"force":False}); print("LANDED",commit["sha"][:10],"base",base[:10]); break
 except Exception as e: print("ref moved",e,flush=True)
