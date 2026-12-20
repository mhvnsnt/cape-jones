# Shared Cape Jones layout (canvas 720x960), pieces from sliced/, originals untouched
# name: (file, cx, cy, scale)  cx,cy = center in canvas px
LAYOUT = [
 ("cape_back","Cape_Back_Main.png",360,470,0.95),
 ("leg_back","Leg_Back_CLEAN.png",300,720,0.62),
 ("leg_front","Leg_Front_CLEAN.png",425,720,0.62),
 ("arm_back","Arm_Back.png",215,470,0.62),
 ("torso","Torso_Chest.png",360,400,0.85),
 ("pelvis","Pelvis.png",360,545,0.9),
 ("belt","Belt_Overlay.png",360,530,0.9),
 ("arm_front","Arm_Front.png",505,470,0.62),
 ("neck","Neck.png",360,265,0.8),
 ("head","Head_Profile.png",360,175,0.85),
 ("cape_collar","Cape_Collar.png",360,285,0.8),
]
CANVAS=(720,960); FPS=12; FRAMES=24
# movement: bounce y = -18*sin, arm_front rotate wave, cape sway rotate, head bob
