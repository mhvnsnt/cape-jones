#!/usr/bin/env python3
import base64, hashlib, json, os
here=os.path.dirname(os.path.abspath(__file__))
m=json.load(open(os.path.join(here,"MANIFEST.json")))
out=b""
for p in m["parts"]:
    raw=base64.b64decode(open(os.path.join(here,p["path"])).read())
    assert hashlib.sha256(raw).hexdigest()==p["sha256"], p["path"]
    out+=raw
assert len(out)==m["bytes"] and hashlib.sha256(out).hexdigest()==m["sha256"]
dst=os.path.join(here,"..","leopard_king.glb")
open(dst,"wb").write(out); print("OK",dst,len(out),m["sha256"])
