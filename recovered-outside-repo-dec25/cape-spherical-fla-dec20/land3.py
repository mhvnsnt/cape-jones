import subprocess,json,base64,os,time,glob,hashlib
os.chdir(os.path.expanduser("~/workspace/cape-spherical-fla-dec20"))
REPO="mhvnsnt/cape-jones"
def gh(a,inp=None):
 for i in range(8):
  r=subprocess.run(["gh","api"]+a,input=inp,capture_output=True,text=True)
  if not r.returncode:return json.loads(r.stdout) if r.stdout.strip() else {}
  print("retry",r.stderr[:200],flush=True);time.sleep(6)
 raise SystemExit(r.stderr[:1000])
def blob_up(d):
 if isinstance(d,str):d=d.encode()
 return gh(["-X","POST",f"repos/{REPO}/git/blobs","--input","-"],json.dumps({"content":base64.b64encode(d).decode(),"encoding":"base64"}))["sha"]
def sha_of(f):
 d=open(f,'rb').read();return hashlib.sha1(b'blob '+str(len(d)).encode()+b'\0'+d).hexdigest()
def mktree(entries,base=None):
 body={"tree":entries}
 if base:body["base_tree"]=base
 return gh(["-X","POST",f"repos/{REPO}/git/trees","--input","-"],json.dumps(body))["sha"]
def bent(path,sha):return{"path":path,"mode":"100644","type":"blob","sha":sha}
def tent(path,sha):return{"path":path,"mode":"040000","type":"tree","sha":sha}
chars=["brotherman","cape-jones","velvet","roxie","sable","afrobeatz","jerome","pantera-2d"]
char_trees={"brotherman":"71b10e2b601e4d16a1210587bb28c3b013791b10","cape-jones":"d8966e6152593c58b977dc7eaff124d6afb161eb","velvet":"b626efa7e89b3cf20deddf5ca456232bbedcc83c","roxie":"94ceb9b813d1d63e3ed988f06ead2fa0fba29a0a","sable":"00590a949bc1bd1a165d0ce0c3c7c4a0a14e224d","afrobeatz":"f3f0155629c0f901875dde004cd11852a5dd286b","jerome":"e435309472c03477be65e294000476752fe1f324","pantera-2d":"d94e3897b3f2dfdc8cce5f6979ae02eb7db6ea1d"}
for c in []:
 pieces=sorted(glob.glob(f"{c}/pieces/*.png"))
 # chunk pieces tree into <=300-entry subtrees merged via base_tree chaining
 pt=None
 for i in range(0,len(pieces),300):
  pt=mktree([bent(os.path.basename(f),sha_of(f)) for f in pieces[i:i+300]],base=pt)
 proof=sorted(glob.glob(f"{c}/proof/*.jpg")+glob.glob(f"{c}/proof/*.png"))
 entries=[tent("pieces",pt),bent("fla-registry.json",sha_of(f"{c}/fla-registry.json"))]
 if proof:
  prt=mktree([bent(os.path.basename(f),sha_of(f)) for f in proof]);entries.append(tent("proof",prt))
 char_trees[c]=mktree(entries);print(c,"tree",char_trees[c],len(pieces),flush=True)
root_files=["README.md","VERBATIM.md","extract_fla.py","land.py","spherical-fla-index.json"]
base_tree="8a29059ae0b458d749df617e231c2423579e9a6f"
print("base tree",base_tree,flush=True)
def fetch(p,h):
 r=subprocess.run(["gh","api",f"repos/{REPO}/contents/{p}?ref={h}"],capture_output=True,text=True)
 return base64.b64decode(json.loads(r.stdout)["content"]).decode() if not r.returncode else ""
def dir_sha(path,head):
 # sha of directory tree via parent listing
 parent="/".join(path.split("/")[:-1]);name=path.split("/")[-1]
 lst=gh([f"repos/{REPO}/contents/{parent}?ref={head}"]) if parent else gh([f"repos/{REPO}/contents?ref={head}"])
 for e in lst:
  if e["name"]==name:return e["sha"]
 raise SystemExit("dir not found "+path)
summary=open("SUMMARY.txt").read().strip()
for attempt in range(8):
 head=gh([f"repos/{REPO}/git/ref/heads/main"])["object"]["sha"]
 head_tree=gh([f"repos/{REPO}/git/commits/{head}"])["tree"]["sha"]
 uni=mktree([tent("spherical-fla-pieces-dec20",base_tree)],base=dir_sha("production/universal-rig-8dir",head))
 prod=mktree([tent("universal-rig-8dir",uni)],base=dir_sha("production",head))
 t=[tent("production",prod)]
 for path,marker,text in [
  ("AGENTS.md","SPHERICAL FLA PIECES ALL CHARACTERS",f"\n- SPHERICAL FLA PIECES ALL CHARACTERS (owner Dec20 20:50 CST): separate clean-alpha FLA pieces 15 parts/cell from all 40 spherical cells (8 yaw x 5 pitch) every character, DWPose+bone-distance anatomical shaped segmentation, underlap/pivots/z arms-front/exact reassembly gate/border0, no bands/square/procedural, Giga study-only method. {summary} Path production/universal-rig-8dir/spherical-fla-pieces-dec20/ NOT APPROVED pending verdict.\n"),
  ("AGENT_COMMS.md","spherical-fla-pieces-dec20",f"\n- Spherical FLA pieces Dec20 20:50 CST: {summary} Path production/universal-rig-8dir/spherical-fla-pieces-dec20/ NOT APPROVED.\n"),
  ("WHERE-IS-EVERYTHING.md","spherical-fla-pieces-dec20",f"\n- Spherical FLA pieces all characters 40 cells x15 parts clean alpha: `production/universal-rig-8dir/spherical-fla-pieces-dec20/` {summary}\n")]:
  c=fetch(path,head)
  if marker not in c:t.append(bent(path,blob_up(c+text)))
 vp="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-21-dec20-2050.md"
 if fetch(vp,head):vp="docs/verbatim-log/cape-jones-spawn-games-and-repos-part-21b-dec20-2050.md"
 # docs tree nesting
 docs_entries=[bent(vp.split("/")[-1],blob_up(open("VERBATIM.md").read()))]
 vtree=mktree(docs_entries,base=dir_sha("docs/verbatim-log",head))
 dtree=mktree([tent("verbatim-log",vtree)],base=dir_sha("docs",head))
 t.append(tent("docs",dtree))
 nt=mktree(t,base=head_tree)
 nc=gh(["-X","POST",f"repos/{REPO}/git/commits","--input","-"],json.dumps({"message":"Spherical FLA pieces all characters 40 cells x15 clean-alpha parts + registries/proof, NOT APPROVED pending verdict","tree":nt,"parents":[head]}))
 r=subprocess.run(["gh","api","-X","PATCH",f"repos/{REPO}/git/refs/heads/main","--input","-"],input=json.dumps({"sha":nc["sha"],"force":False}),capture_output=True,text=True)
 if not r.returncode:print("LANDED",nc["sha"]);break
 print("attempt done race",r.stderr[:200]);time.sleep(6)
else:raise SystemExit("land failed")
chk=gh([f"repos/{REPO}/contents/production/universal-rig-8dir/spherical-fla-pieces-dec20/spherical-fla-index.json?ref=main"]);print("readback",chk["sha"],chk["size"])
