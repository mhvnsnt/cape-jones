#!/usr/bin/env python3
"""Reassemble Chatterbox weights from 95MiB chunks in weights-chunks/ (manifest.json).
Usage: python3 reassemble_weights.py [outdir]  # default ./chatterbox-weights
Verifies sha256 per file. No re-download ever needed."""
import json,hashlib,pathlib,sys
here=pathlib.Path(__file__).parent; out=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else here/"chatterbox-weights")
out.mkdir(parents=True,exist_ok=True)
man=json.loads((here/"weights-chunks"/"manifest.json").read_text())
for f in man["files"]:
    data=b"".join((here/"weights-chunks"/c).read_bytes() for c in f["chunks"])
    assert hashlib.sha256(data).hexdigest()==f["sha256"], f["name"]
    (out/f["name"]).write_bytes(data); print(f["name"],len(data),"OK")
print("weights ready:",out)
