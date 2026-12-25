import subprocess,json,hashlib,pathlib,base64,urllib.request,concurrent.futures,time
ROOT=pathlib.Path.home()/"workspace/cape-walk-cape-fix-dec19"; REPO="mhvnsnt/cape-jones"
token=subprocess.check_output(["gh","auth","token"],text=True).strip()
def api(m,p,data=None):
 for a in range(6):
  try:
   req=urllib.request.Request(f"https://api.github.com/repos/{REPO}/{p}",method=m,data=json.dumps(data).encode() if data else None,headers={"Authorization":f"Bearer {token}","Accept":"application/vnd.github+json"})
   with urllib.request.urlopen(req,timeout=180) as r: return json.load(r)
  except Exception as e: print("retry",m,p,a,e,flush=True); time.sleep(3*(a+1))
 raise RuntimeError(p)
glb=(ROOT/"out/cape-jones-spawn-walkmasc-capecloth.glb").read_bytes(); sha=hashlib.sha256(glb).hexdigest()
D="spawn/quality/walkmasc-capecloth"
chunks=[(f"{D}/cape-jones-spawn-walkmasc-capecloth.glb.chunks/part{i//8000000:02d}.b64",base64.b64encode(glb[i:i+8000000])) for i in range(0,len(glb),8000000)]
manifest={"file":"cape-jones-spawn-walkmasc-capecloth.glb","bytes":len(glb),"sha256":sha,"chunks":[c[0].split('/')[-1] for c in chunks],"default_clips":{"idle":"idle_default_masc","walk":"walk_default_masc"},"campy_option":"campy_hunched_walk option only","walk_speed_mps":1.12}
reassemble="import base64,hashlib,pathlib\nhere=pathlib.Path(__file__).parent\ndata=b''.join(base64.b64decode(p.read_bytes()) for p in sorted((here/'cape-jones-spawn-walkmasc-capecloth.glb.chunks').glob('part*.b64')))\nout=here/'cape-jones-spawn-walkmasc-capecloth.glb';out.write_bytes(data);print(len(data),hashlib.sha256(data).hexdigest())\n"
files=[(f"{D}/REPORT.md",ROOT/"REPORT.md"),(f"{D}/dojo-walk-masc-capecloth-proof.mp4",ROOT/"out/dojo-walk-masc-capecloth-proof.mp4"),(f"{D}/dojo-walk-masc-contact.png",ROOT/"out/dojo-walk-masc-contact.png"),(f"{D}/gate_results.json",ROOT/"laneA/gate_results.json"),(f"{D}/audit_current.json",ROOT/"laneA/audit_current.json"),(f"{D}/tekken_audit.json",ROOT/"laneA/tekken_audit.json"),(f"{D}/cape_gate.json",ROOT/"out/cape_gate.json"),(f"{D}/collider-spec.json",ROOT/"out/collider-spec.json"),(f"{D}/build_masc.py",ROOT/"laneA/build_masc.py"),(f"{D}/gate_masc.py",ROOT/"laneA/gate_masc.py"),(f"{D}/cape_cloth.py",ROOT/"laneB/cape_cloth.py"),(f"{D}/apply_cape_cloth.py",ROOT/"laneB/apply_cape_cloth.py"),(f"{D}/cape-cloth-runtime.js",ROOT/"laneB/cape-cloth-runtime.js")]
items=[(p,pathlib.Path(f).read_bytes()) for p,f in files]+chunks+[(f"{D}/manifest.json",json.dumps(manifest,indent=1).encode()),(f"{D}/reassemble.py",reassemble.encode())]
entries={}
def blob(it):
 p,data=it; b=api("POST","git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
 entries[p]={"path":p,"mode":"100644","type":"blob","sha":b["sha"]}; print("blob",p,len(data),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex: list(ex.map(blob,items))
for a in range(5):
 base=api("GET","git/ref/heads/main")["object"]["sha"]; bc=api("GET",f"git/commits/{base}")
 tree=api("POST","git/trees",{"base_tree":bc["tree"]["sha"],"tree":list(entries.values())})
 msg="Masculine default walk, floor tracking, cape bone colliders\n\nOwner Dec19 13:28: old walk was CMU mocap 02_01, feminine, heel-standing from wrong-signed foot IK. New walk_default_masc/idle_default_masc wide stance low roll arm swing, heel-strike/flat/toe-off sole gate PASS, campy hunched option only. Cape XPBD cloth vs 20 measured bone colliders baked, penetration walk 5.52->0.029% idle 22.8->0.42%. Dojo proof, gates, collider spec, runtime JS, GLB chunks+manifest."
 commit=api("POST","git/commits",{"message":msg,"tree":tree["sha"],"parents":[base]})
 try: api("PATCH","git/refs/heads/main",{"sha":commit["sha"],"force":False}); print("LANDED",commit["sha"][:10],"base",base[:10],"files",len(entries)); break
 except Exception as e: print("moved",e)
