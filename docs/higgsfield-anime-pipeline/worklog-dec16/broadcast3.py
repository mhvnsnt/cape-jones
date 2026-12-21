#!/usr/bin/env python3
import json, pathlib, time
from concurrent.futures import ThreadPoolExecutor
import broadcast2
BASE=pathlib.Path.home()/"workspace/higgsfield-anime-pipeline"
done=set()
for f in ["broadcast.log"]+[f"broadcast-{i}.log" for i in range(4)]:
    p=BASE/f
    if p.exists():
        for line in p.read_text().splitlines():
            try:
                r=json.loads(line)
                if "commit" in r or "skipped" in r: done.add(r["repo"])
            except: pass
lst=[x for x in json.loads((BASE/"broadcast-list.json").read_text()) if x[0] not in done]
print("remaining",len(lst),flush=True)
def work(item):
    repo,branch=item
    for attempt in range(4):
        try: return broadcast2.do(repo,branch)
        except Exception as e:
            if attempt==3: return {"repo":repo,"error":str(e)[:300]}
            time.sleep(5*(attempt+1))
results=[]
with ThreadPoolExecutor(max_workers=8) as ex:
    for res in ex.map(work,lst):
        print(json.dumps(res),flush=True); results.append(res)
(BASE/"broadcast-results-all.json").write_text(json.dumps(results,indent=1))
print("DONE ok",sum(1 for r in results if 'commit' in r),"skip",sum(1 for r in results if 'skipped' in r),"fail",sum(1 for r in results if 'error' in r),flush=True)
