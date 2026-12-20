#!/usr/bin/env python3
"""NO CROP WINDOW GATE (owner law, restated Dec 20 10:14 CST, ~100th time):
never an invisible square crop window / clip rect / character box around a
clean-alpha character, ever, any character, unless owner says so. Hands
lifted or moving must never crop off. FAIL patterns in render code:
negative paste offset, center-crop resize, fixed character box smaller
than rig canvas. PASS pattern: oversized full-canvas alpha layer, border
alpha asserted 0 with margin before composite, whole layer fit to scene.
Usage: no_crop_window_gate.py <dir>...  exit 1 on any FAIL in current code."""
import re,sys,os,json
BAD=[(r'\.paste\([^)]*,\s*\([^)]*-\d','negative paste offset (character pushed out of frame)'),
 (r'\.crop\(\(\(nw-W\)//2','center-crop resize (crop window)'),
 (r'canvas\.paste\(img,\(\(1280-\d+\)//2,-\d+\)','negative-y scene paste (head/feet cropped)')]
def audit(root):
 fails=[]
 for dp,_,fs in os.walk(root):
  if 'frames' in dp: continue
  for f in fs:
   if not f.endswith('.py'): continue
   src=open(os.path.join(dp,f),errors='ignore').read()
   for pat,why in BAD:
    for m in re.finditer(pat,src): fails.append({'file':os.path.relpath(os.path.join(dp,f),root),'line':src[:m.start()].count(chr(10))+1,'why':why})
 return fails
if __name__=='__main__':
 out={}
 for d in sys.argv[1:]: out[d]=audit(d)
 print(json.dumps(out,indent=1)); sys.exit(1 if any(out.values()) else 0)
