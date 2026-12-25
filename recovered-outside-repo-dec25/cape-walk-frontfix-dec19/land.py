import subprocess,json,hashlib,pathlib,base64,concurrent.futures,time,sys
ROOT=pathlib.Path.home()/"workspace/cape-walk-frontfix-dec19"; REPO="mhvnsnt/cape-jones"
def api(method,path,data=None):
 for a in range(6):
  cmd=["gh","api","-X",method,f"repos/{REPO}/{path}"]
  inp=None
  if data is not None:
   cmd+=["--input","-"]; inp=json.dumps(data).encode()
  r=subprocess.run(cmd,input=inp,capture_output=True)
  if r.returncode==0: return json.loads(r.stdout)
  print("retry",method,path,a,r.stderr.decode()[:200],flush=True); time.sleep(3*(a+1))
 raise RuntimeError(path)
glb=(ROOT/"cape-jones-spawn-walkmasc-capecloth-frontfix.glb").read_bytes(); sha=hashlib.sha256(glb).hexdigest()
D="spawn/quality/walkmasc-capecloth-frontfix"
chunks=[(f"{D}/cape-jones-spawn-walkmasc-capecloth-frontfix.glb.chunks/part{i//8000000:02d}.b64",base64.b64encode(glb[i:i+8000000])) for i in range(0,len(glb),8000000)]
manifest={"file":"cape-jones-spawn-walkmasc-capecloth-frontfix.glb","bytes":len(glb),"sha256":sha,"chunks":[c[0].split('/')[-1] for c in chunks],"default_clips":{"idle":"idle_default_masc","walk":"walk_default_masc"},"campy_option":"campy_hunched_walk option only","walk_speed_mps":1.12,"frontfix":"arm abduction sign corrected outward; front width gate PASS vs r7"}
reassemble="import base64,hashlib,pathlib\nhere=pathlib.Path(__file__).parent\ndata=b''.join(base64.b64decode(p.read_bytes()) for p in sorted((here/'cape-jones-spawn-walkmasc-capecloth-frontfix.glb.chunks').glob('part*.b64')))\nout=here/'cape-jones-spawn-walkmasc-capecloth-frontfix.glb';out.write_bytes(data);print(len(data),hashlib.sha256(data).hexdigest())\n"
files=[(f"{D}/REPORT.md",ROOT/"REPORT.md"),(f"{D}/dojo-walk-frontfix-proof.mp4",ROOT/"dojo-walk-frontfix-proof.mp4"),(f"{D}/dojo-walk-frontfix-contact.png",ROOT/"dojo-walk-frontfix-contact.png"),(f"{D}/gate_front.json",ROOT/"gate_front.json"),(f"{D}/gate_masc_results.json",ROOT/"gate_masc_results.json"),(f"{D}/cape_gate_walkidle.json",ROOT/"cape_gate_walkidle.json"),(f"{D}/build_frontfix.py",ROOT/"build_frontfix.py"),(f"{D}/gate_front.py",ROOT/"gate_front.py")]
items=[(p,pathlib.Path(f).read_bytes()) for p,f in files]+chunks+[(f"{D}/manifest.json",json.dumps(manifest,indent=1).encode()),(f"{D}/reassemble.py",reassemble.encode())]
entries={}
def blob(it):
 p,data=it; b=api("POST","git/blobs",{"content":base64.b64encode(data).decode(),"encoding":"base64"})
 entries[p]={"path":p,"mode":"100644","type":"blob","sha":b["sha"]}; print("blob",p,len(data),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex: list(ex.map(blob,items))
for a in range(5):
 base=api("GET","git/ref/heads/main")["object"]["sha"]; bc=api("GET",f"git/commits/{base}")
 tree=api("POST","git/trees",{"base_tree":bc["tree"]["sha"],"tree":list(entries.values())})
 msg="Front vice-grip crush fix: arm abduction sign outward\n\nOwner Dec19 14:58: front walk arms/waist crushed inward, side good. Root cause build_masc abduction Rz sign inward, cancelling base 8deg hang: ua abd mean 1.4deg min -1.0, waist silhouette 13% narrower than r7. Sign corrected outward, abd delta 5/4deg, elbow reduced. Walk ua abd 13.4deg min 11.5, elbow/wrist widths 1.026/1.033x r7, idle 1.043/1.058x, front gate PASS, floor gate PASS, cape re-baked walk/idle pen 0.028/0.42%. Front+side dojo proof, GLB chunks+manifest."
 commit=api("POST","git/commits",{"message":msg,"tree":tree["sha"],"parents":[base]})
 try:
  api("PATCH","git/refs/heads/main",{"sha":commit["sha"],"force":False}); print("LANDED",commit["sha"][:10],"base",base[:10],"files",len(entries)); break
 except Exception as e: print("moved",e)
# verify readback
head=api("GET","git/ref/heads/main")["object"]["sha"]
tr=api("GET",f"git/trees/{head}?recursive=1")
paths={e["path"] for e in tr["tree"]}
missing=[p for p in entries if p not in paths]
print("VERIFY head",head[:10],"missing",missing)
