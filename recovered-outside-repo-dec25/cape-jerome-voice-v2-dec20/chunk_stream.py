import subprocess,json,base64,hashlib,os,time,sys
REPO="mhvnsnt/cape-jones"; BASE="production/characters/jerome/voice/weights-chunks"
CH=32*1024*1024
FILES=[("t3_cfg.pt",1064892246),("s3gen.pt",1057165844),("ve.pt",5698626),("tokenizer.json",25470),("conds.pt",107374)]
STATE=os.path.expanduser("~/workspace/cape-jerome-voice-v2-dec20/chunk_state.json")
state=json.load(open(STATE)) if os.path.exists(STATE) else {}
def gh(inp):
 for i in range(6):
  r=subprocess.run(["gh","api","-X","POST",f"repos/{REPO}/git/blobs","--input","-"],input=inp,capture_output=True,text=True)
  if not r.returncode: return json.loads(r.stdout)["sha"]
  print("blob retry",r.stderr[:200],flush=True); time.sleep(10)
 raise SystemExit("blob failed")
for name,size in FILES:
 n=(size+CH-1)//CH; h=hashlib.sha256()
 for i in range(n):
  key=f"{name}.part-{i:02d}"
  if key in state and "sha256_file" in state.get(name,{}): continue
  start=i*CH; end=min(size,start+CH)-1
  local=os.path.expanduser(f"~/workspace/cape-jerome-voice-v2-dec20/weights/{name}")
  if size<CH and os.path.exists(local) and os.path.getsize(local)==size:
   data=open(local,"rb").read()
  else:
   tmp="/tmp/chunk.bin"
   for att in range(6):
    r=subprocess.run(["curl","-sL","-r",f"{start}-{end}","-o",tmp,f"https://huggingface.co/ResembleAI/chatterbox/resolve/main/{name}"])
    if os.path.exists(tmp) and os.path.getsize(tmp)==end-start+1: break
    print("dl retry",key,os.path.getsize(tmp) if os.path.exists(tmp) else 0,flush=True); time.sleep(8)
   data=open(tmp,"rb").read(); os.remove(tmp)
  assert len(data)==end-start+1,(key,len(data))
  h.update(data)
  if key not in state:
   t=time.time(); sha=gh(json.dumps({"content":base64.b64encode(data).decode(),"encoding":"base64"}))
   state[key]={"blob":sha,"size":len(data),"sha256":hashlib.sha256(data).hexdigest()}
   json.dump(state,open(STATE,"w"),indent=1)
   print(key,len(data),sha[:10],f"{time.time()-t:.0f}s",flush=True)
  else: print(key,"already",flush=True)
  del data
 state[name]={"size":size,"sha256_file":h.hexdigest(),"chunks":[f"{name}.part-{i:02d}" for i in range(n)]}
 json.dump(state,open(STATE,"w"),indent=1); print(name,"FILE SHA",h.hexdigest(),flush=True)
print("ALL CHUNKS UPLOADED")
