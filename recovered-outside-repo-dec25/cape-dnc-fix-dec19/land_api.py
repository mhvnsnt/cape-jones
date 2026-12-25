import base64, json, subprocess, sys, urllib.request
tok = subprocess.check_output(['gh','auth','token']).decode().strip()
def api(method, path, body=None):
    req = urllib.request.Request('https://api.github.com/repos/mhvnsnt/cape-jones'+path,
        method=method, data=json.dumps(body).encode() if body else None,
        headers={'Authorization':'Bearer '+tok,'Accept':'application/vnd.github+json'})
    with urllib.request.urlopen(req, timeout=120) as r: return json.load(r)
files = {
 'production/animation/banks/proof-dnc/pantera_dnc_bank_proof_v2.glb':'pantera_dnc_bank_proof_v2.glb',
 'production/animation/banks/proof-dnc/dnc_bank_on_pantera_proof_v2.mp4':'dnc_bank_on_pantera_proof_v2.mp4',
 'production/animation/banks/proof-dnc/dnc_source_exact_retarget.py':'dnc_source_exact_retarget.py',
 'production/animation/banks/proof-dnc/gate_results.json':'gate_results.json',
 'production/animation/banks/proof-dnc/stills_sheet_v2.png':'stills_sheet_v2.png',
 'docs/CORRECT-FIRST-TIME-SOURCE-EXACT-GATE.md':'CORRECT-FIRST-TIME-SOURCE-EXACT-GATE.md',
}
for attempt in range(3):
    ref = api('GET','/git/ref/heads/main'); head = ref['object']['sha']
    commit = api('GET','/git/commits/'+head); base_tree = commit['tree']['sha']
    tree = []
    for dest, src in files.items():
        raw = open(src,'rb').read()
        blob = api('POST','/git/blobs',{'content':base64.b64encode(raw).decode(),'encoding':'base64'})
        tree.append({'path':dest,'mode':'100644','type':'blob','sha':blob['sha']})
        print(dest, len(raw), blob['sha'][:10])
    t = api('POST','/git/trees',{'base_tree':base_tree,'tree':tree})
    c = api('POST','/git/commits',{'message':'dnc Pantera source-exact fix: facing conversion, arms down, correct-first-time gate\n\nOld proof arms up: no facing conversion (source +Z, Pantera -Z) + Blender bone-frame bake. Retarget in pure glTF space, direction gate 0.0deg excess, hand-below 589/589. Gate doc docs/CORRECT-FIRST-TIME-SOURCE-EXACT-GATE.md.','tree':t['sha'],'parents':[head]})
    try:
        api('PATCH','/git/refs/heads/main',{'sha':c['sha'],'force':False})
        print('LANDED', c['sha']); break
    except Exception as e:
        print('ref moved, retry', e)
else: sys.exit('land failed')
# verify
ref = api('GET','/git/ref/heads/main'); print('main', ref['object']['sha'])
for dest in files:
    info = api('GET','/contents/'+dest+'?ref=main'); print('verify', dest, info['size'])
