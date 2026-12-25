import subprocess,json,base64,hashlib,os,time
from concurrent.futures import ThreadPoolExecutor
REPO="mhvnsnt/cape-jones"; CH=32*1024*1024
FILES=[("t3_cfg.pt",1064892246),("s3gen.pt",1057165844),("ve.pt",5698626),("tokenizer.json",25470),("conds.pt",107374)]
ROOT=os.path.expanduser("~/workspace/cape-jerome-voice-v2-dec20")
TOKEN=subprocess.run(["gh","auth","token"],capture_output=True,text=True).stdout.strip()
os.makedirs(ROOT+"/chunk_state.d",exist_ok=True)
# seed from old state
old=json.load(open(ROOT+"/chunk_state.json")) if os.path.exists(ROOT+"/chunk_state.json") else {}
for k,v in old.items():
 if ".part-" in k: json.dump(v,open(f"{ROOT}/chunk_state.d/{k}.json","w"))
def job(args):
 name,size,i=args; key=f"{name}.part-{i:02d}"; sf=f"{ROOT}/chunk_state.d/{key}.json"
 if os.path.exists(sf): return key+" cached"
 start=i*CH; end=min(size,start+CH)-1; tmp=f"/tmp/chunk-{key}.bin"
 local=f"{ROOT}/weights/{name}"
 if size<CH and os.path.exists(local) and os.path.getsize(local)==size:
  data=open(local,"rb").read()
 else:
  for att in range(8):
   subprocess.run(["curl","-sL","-r",f"{start}-{end}","-o",tmp,f"https://huggingface.co/ResembleAI/chatterbox/resolve/main/{name}"])
   if os.path.exists(tmp) and os.path.getsize(tmp)==end-start+1: break
   time.sleep(8)
  data=open(tmp,"rb").read(); os.remove(tmp)
 assert len(data)==end-start+1,(key,len(data))
 payload=json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}).encode()
 import urllib.request
 sha=None
 for att in range(8):
  req=urllib.request.Request(f"https://api.github.com/repos/{REPO}/git/blobs",data=payload,method="POST",
   headers={"Authorization":"Bearer "+TOKEN,"Accept":"application/vnd.github+json","Content-Type":"application/json"})
  try:
   with urllib.request.urlopen(req,timeout=300) as resp: sha=json.loads(resp.read())["sha"]; break
  except Exception as e:
   print(key,"retry",str(e)[:150],flush=True); time.sleep(10)
 if not sha: raise SystemExit(key+" blob failed")
 json.dump({"blob":sha,"size":len(data),"sha256":hashlib.sha256(data).hexdigest()},open(sf,"w"))
 return f"{key} {sha[:10]}"
jobs=[(n,s,i) for n,s in FILES for i in range((s+CH-1)//CH)]
print(len(jobs),"chunks",flush=True)
with ThreadPoolExecutor(2) as ex:
 for res in ex.map(job,jobs): print(res,flush=True)
print("ALL CHUNKS UPLOADED",flush=True)
