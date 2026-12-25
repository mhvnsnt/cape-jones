import subprocess,json,base64,hashlib,os
R='mhvnsnt/cape-jones'
def gh(args,inp=None):
    r=subprocess.run(['gh','api']+args,input=inp,capture_output=True,text=True)
    if r.returncode: raise SystemExit(r.stderr+r.stdout)
    return json.loads(r.stdout) if r.stdout.strip() else {}
def get(path):
    d=gh([f'repos/{R}/contents/{path}']); return base64.b64decode(d['content'])
head=gh([f'repos/{R}/git/ref/heads/main'])['object']['sha']
tree=gh([f'repos/{R}/git/commits/{head}'])['tree']['sha']
print('head',head)
src=os.path.expanduser('~/workspace/cape-jerome-grill-clean-dec22')
files={
 'production/characters/jerome/grill-dec22/jerome-black-diamond-grill.png':open(f'{src}/jerome-black-diamond-grill.png','rb').read(),
 'production/characters/jerome/grill-dec22/jerome-grill-mouth-cleaner-v2-clean-alpha-outside-only.png':open(f'{src}/jerome-grill-mouth-cleaner-v2-clean-alpha-outside-only.png','rb').read(),
 'production/characters/jerome/grill-dec22/proof/jerome-grill-mouth-cleaner-v2-clean-alpha-outside-only-proof.jpg':open(f'{src}/jerome-grill-mouth-cleaner-v2-clean-alpha-outside-only-proof.jpg','rb').read(),
 'production/characters/jerome/grill-dec22/proof/jerome-grill-mouth-cleaner-approved-candidate-clean-alpha-proof.jpg':open(f'{src}/jerome-grill-mouth-cleaner-approved-candidate-clean-alpha-proof.jpg','rb').read(),
}
report=b"""# Jerome grills Dec 22 2026

- `jerome-black-diamond-grill.png`: owner Dec 22 23:37 CST save as black diamond grill; he likes it but likeness not close to the grill being replaced; grill color may change per episode when he wants, or characters may get different grills; this is Jerome's black diamond grill variant when he uses this one. NOT the likeness replacement.
- `jerome-grill-mouth-cleaner-v2-clean-alpha-outside-only.png`: cleaner v2, clean alpha outside only, teeth/diamond color inside preserved (alpha must not eat inside-teeth color). Old rig grill kept; replacement only on owner verdict.
- Approvals context Dec 22 23:33-23:37 CST: outfit swap proof approved; approval queue all approved except mouth grill exception; cleaner grill ordered, likeness/lip color must match replaced grill; v1 red glossy lips rejected likeness; v2 way better.
"""
files['production/characters/jerome/grill-dec22/REPORT-JEROME-GRILLS-DEC22.md']=report
verb=b"""# Jerome grill verbatim Dec 22 2026

Owner 23:34 CST: I approve all of these except for the mouth grill the rig mouth grill just you can keep that one but make a new cleaner one a new cleaner more used more approved put that in the name or a simplified version of that that lets all the ones know. And then make a cleaner generated art of that mouth of that grill. But you know a clean alpha. Instead of that circle crop square crop piece of crap and then let me see it and I'll decide if it replaces the old one.

Owner 23:35 CST: That's not clean, that doesn't look like the one that we're replacing it's not the right lip color it's not the right grill it needs to be close to the likeness of the one we're you know replacing.

Owner 23:36 CST: Alright way better. Now get a clean alpha that

Owner 23:37 CST: um you gotta redo it where it doesn't remove the color from the inside of the teeth only from the outside of the stuff do the redo the clean alpha where it doesn't do a alpha of the stuff inside the teeth.

Owner 23:37 CST: And then save this one as black diamond grill because I kind of like this one but it's not close to the likeness. If we change this we'll change his grill color sometimes per episode when I want to. Or we'll give characters different girls sometimes but this can be Jerome's black diamond grill when he uses this one.
"""
files['docs/verbatim-log/cape-jones-jerome-grill-dec22-2337.md']=verb
marker=b"\n\n## Jerome grills Dec 22 2026\nBlack diamond grill variant + cleaner v2 clean-alpha-outside-only landed production/characters/jerome/grill-dec22/; old grill kept, replacement pending owner verdict; grill color per episode/character variant.\n"
for p in ['docs/APPROVAL-REGISTRY.md','AGENT_COMMS.md','WHERE-IS-EVERYTHING.md']:
    files[p]=get(p)+marker
entries=[]
for path,data in files.items():
    b=gh([f'repos/{R}/git/blobs','-X','POST','--input','-'],json.dumps({'content':base64.b64encode(data).decode(),'encoding':'base64'}))
    entries.append({'path':path,'mode':'100644','type':'blob','sha':b['sha']})
    print(path,len(data),hashlib.sha256(data).hexdigest()[:12])
t=gh([f'repos/{R}/git/trees','-X','POST','--input','-'],json.dumps({'base_tree':tree,'tree':entries}))
c=gh([f'repos/{R}/git/commits','-X','POST','--input','-'],json.dumps({'message':'Jerome black diamond grill + cleaner v2 clean alpha outside only Dec22','tree':t['sha'],'parents':[head]}))
gh([f'repos/{R}/git/refs/heads/main','-X','PATCH','--input','-'],json.dumps({'sha':c['sha']}))
print('commit',c['sha'])
# verify
head2=gh([f'repos/{R}/git/ref/heads/main'])['object']['sha']; print('head2',head2)
for path,data in files.items():
    got=get(path); assert len(got)==len(data),path; print('verified',path,len(got))
