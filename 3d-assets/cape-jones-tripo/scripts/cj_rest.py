import sys; sys.path.insert(0,'/home/user/work/scripts')
from cj_common import *
reset(); arm,mesh=load(sys.argv[-2]); out=sys.argv[-1]
setup_render(720,960,24)
cam=camera((0,4.2,1.0),(0,0,0.9),50)
for name,loc in [('front',(0,4.2,1.0)),('side',(4.2,0,1.0)),('back',(0,-4.2,1.0)),('face',(0,1.2,1.55))]:
    aim(cam,loc,(0,0,1.5) if name=='face' else (0,0,0.88))
    still(f'{out}_{name}.png')
