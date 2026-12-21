import subprocess,json,base64,os,time,glob
os.chdir(os.path.expanduser("~/workspace/cape-gp-color-standard-dec20"))
REPO="mhvnsnt/cape-jones"; BASE="production/universal-rig-8dir/gp-color-standard-dec20"
def gh(args,inp=None):
 for i in range(6):
  r=subprocess.run(["gh","api"]+args,input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout) if r.stdout.strip() else {}
  if '404' in r.stderr: raise SystemExit(r.stderr[:500])
  print('retry',i,r.stderr[:200],flush=True); time.sleep(5)
 raise SystemExit(r.stderr[:2000])
def blob(data):
 if isinstance(data,str): data=data.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))["sha"]
files=["README.md","build.py","land.py","rig-swap-registry.json","proof/gate-gp-color.json"]+sorted(glob.glob("proof/*sheet.jpg"))+sorted(glob.glob("overlays/*/*.jpg"))
from concurrent.futures import ThreadPoolExecutor
def up(f): return {"path":f"{BASE}/{f}","mode":"100644","type":"blob","sha":blob(open(f,"rb").read())}
with ThreadPoolExecutor(8) as ex: tree=list(ex.map(up,files))
print("blobs",len(tree),flush=True)
def fetch(path,head):
 try:
  cur=gh([f"repos/{REPO}/contents/{path}?ref={head}"]); return base64.b64decode(cur["content"]).decode()
 except SystemExit: return ""
LAW="""
- GREASE PENCIL COLOR STANDARD (owner Dec20 20:22 CST): "grease pencil overlay" ALWAYS means computed measured method (DWPose landmarks, skeleton=landmark bones, full=ink+shadow masks+medial-axis, separate+combined, similarity normalization), never eyeballed/guessed, never beneath this standard. Color palette every character: outline cyan #00C8FF, inner linework magenta #FF2EA6, shadow blue #3355FF translucent, highlight orange #FF8C00 translucent, medial green #00C85A, bones red #FF3C3C, joints yellow #FFDC00, face lime #78FF3C, legend on sheet. Old Cape GP red/yellow/cyan kept inside it. Gumball/Foster level: peg hierarchy master>pelvis>spine>chest>neck>head, drawing substitution scroll [ ] per part (mouth A-G/X, eyes, brows, hands, outfits, direction) same peg/pivot/canonical scale, deformers, IK, draw-order keys, Foster nested-symbol reuse library walks/poses/hands. Registry production/universal-rig-8dir/gp-color-standard-dec20/rig-swap-registry.json NOT APPROVED pending verdict.
"""
for attempt in range(4):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 base_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
 t=list(tree)
 for path,marker,text in [
  ("AGENTS.md","GREASE PENCIL COLOR STANDARD",LAW),
  ("AGENT_COMMS.md","gp-color-standard-dec20","\n- GP color standard Dec20 20:22 CST: computed GP always, palette outline cyan/inner magenta/shadow blue/highlight orange/medial green/bones red/joints yellow/face lime, BROTHERMAN+Cape 8/8 sheets, cast neutral-alpha GP owed named, Gumball/Foster substitution-scroll evaluation+registry. Path production/universal-rig-8dir/gp-color-standard-dec20/ NOT APPROVED pending verdict.\n"),
  ("WHERE-IS-EVERYTHING.md","gp-color-standard-dec20","\n- GP color standard + Gumball/Foster swap registry: `production/universal-rig-8dir/gp-color-standard-dec20/`\n"),
  ("docs/GP-COLOR-STANDARD.md","Grease Pencil color standard","# Grease Pencil color standard\n"+open("README.md").read())]:
  content=fetch(path,head)
  if marker not in content: t.append({"path":path,"mode":"100644","type":"blob","sha":blob(content+text)})
 verbatim="# Verbatim Dec20 20:22 CST GP color standard\n\nOwner: how did you do that GP overlay, do that whenever I say grease pencil overlay for models/rigs, save repo document never beneath standard; Cape GP decent, this better, liked old Cape colors different lines/shading add to this; every character; full Gumball/Foster industry rigs swap facial expressions, evaluate rigs what they can do, scroll parts, setup, get ours that level.\n\nBuild: color palette outline cyan/inner magenta/shadow blue/highlight orange/medial green/bones red/joints yellow/face lime computed layers BROTHERMAN+Cape 8/8, cast neutral-alpha owed honest, Gumball/Foster evaluation (nested symbols, reuse library, peg hierarchy, drawing substitution scroll [ ], mouth A-G/X, deformers, IK), swap registry, law AGENTS+docs, NOT APPROVED pending verdict.\n"
 vpath="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-19-dec20-2022.md"
 if fetch(vpath,head): vpath="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-19b-dec20-2022.md"
 t.append({"path":vpath,"mode":"100644","type":"blob","sha":blob(verbatim)})
 newtree=gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps({"base_tree":base_tree,"tree":t}))
 msg="GP color standard: computed color-coded Grease Pencil palette BROTHERMAN/Cape 8-dir + Gumball/Foster substitution-scroll evaluation and swap registry, NOT APPROVED pending verdict"
 newcommit=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":msg,"tree":newtree["sha"],"parents":[head]}))
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":newcommit["sha"],"force":False}),capture_output=True,text=True)
 if not r.returncode:
  print("LANDED",newcommit["sha"]); break
 print("ref race retry",r.stderr[:200]); time.sleep(5)
else: raise SystemExit("landing failed")
chk=gh([f"repos/{REPO}/contents/{BASE}/README.md?ref=main"])
print("readback",chk["sha"],chk["size"])
