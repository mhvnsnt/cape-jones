import os,sys
LANE=os.path.expanduser('~/workspace/cape-scene-jerome-meets-afrobeatz-dec20')
src=open(f'{LANE}/build_scene.py').read().split(chr(10)+'if __name__')[0]
g={'__name__':'worker'}; exec(compile(src,'build_scene.py','exec'),g)
k,n=int(sys.argv[1]),int(sys.argv[2])
os.makedirs(f'{LANE}/frames',exist_ok=True)
for f in range(191):
 if f%n!=k: continue
 p=f'{LANE}/frames/f{f:04d}.png'
 if os.path.exists(p): continue
 g['frame']((f*2)/24).save(p); print(k,f,flush=True)
print('worker done',k)
