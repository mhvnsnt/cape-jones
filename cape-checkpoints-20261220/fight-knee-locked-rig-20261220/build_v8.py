import re
src=open('/home/hatch/workspace/fight-fix-correct-20261220/build_fight_correct.py').read()
src=src.split('import sys,json')[0]
src=src.replace('OUT="/home/hatch/workspace/fight-fix-correct-20261220"','OUT="/home/hatch/workspace/fight-knee-locked-rig-20261220"')
src=src.replace('cape-jones-vs-pantera-fight-v4-rig-rebuilt-20261220.mp4','cape-jones-vs-pantera-fight-v8-knee-locked-rig-20261220.mp4')
# far leg lower: stance 18/14 -> 0 (shin vertical under knee, foot flat toe to Pantera, joint locked)
src=src.replace('-22,14,18,10','-22,14,0,10').replace('-26,18,14,12','-26,18,0,12')
open('/tmp/build_v8_run.py','w').write(src)
