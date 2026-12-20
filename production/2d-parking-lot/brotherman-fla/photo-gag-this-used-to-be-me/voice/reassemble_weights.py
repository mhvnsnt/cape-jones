#!/usr/bin/env python3
"""Reassemble BROTHERMAN approved Kokoro weights from chunks, sha256 verified."""
import hashlib, json, os, sys
here=os.path.dirname(os.path.abspath(__file__))
man=json.load(open(os.path.join(here,"weights-manifest.json")))
out=sys.argv[1] if len(sys.argv)>1 else os.path.join(here,"kokoro")
os.makedirs(out,exist_ok=True)
for f in man["files"]:
    data=b""
    for c in f["chunks"]:
        part=open(os.path.join(here,"weights-chunks",c["name"]),"rb").read()
        assert hashlib.sha256(part).hexdigest()==c["sha256"], c["name"]
        data+=part
    assert len(data)==f["bytes"] and hashlib.sha256(data).hexdigest()==f["sha256"], f["name"]
    open(os.path.join(out,f["name"]),"wb").write(data); print(f["name"],len(data),"OK")
