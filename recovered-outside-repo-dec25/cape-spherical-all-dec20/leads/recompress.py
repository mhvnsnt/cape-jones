import os
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
files=[]
for d in ["cells","pieces","library"]:
    for r,_,fs in os.walk(d):
        for f in fs:
            if f.endswith(".png"): files.append(os.path.join(r,f))
def job(p):
    if os.path.getsize(p)<400000: return p
    im=Image.open(p); im.load()
    tmp=p+".tmp.png"; im.save(tmp,compress_level=6)
    if os.path.getsize(tmp)<os.path.getsize(p): os.replace(tmp,p)
    else: os.remove(tmp)
    return p
with ProcessPoolExecutor(max_workers=8) as ex:
    for i,_ in enumerate(ex.map(job,files,chunksize=4)):
        if i%50==0: print(i,"/",len(files),flush=True)
print("done",len(files))
