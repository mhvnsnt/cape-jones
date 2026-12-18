"""Derive the walk pelvis from the owner's side pelvis piece (side-pack-new-20261101/side_pelvis_hip.png).

The side pelvis has an open hip socket (grey disc with an outline) for the thigh ball. In the
idle of record the arms cover it; in a walk the arms swing off and the empty socket reads as a
grey hole. The walk draws each thigh with its pivot on the socket centre, UNDER the pelvis, so the
pelvis has to read as a closed hip: this fills the socket with the piece's own two suit tones
(back-of-hip and under-hip shade, suit white on the side) and drops the socket ring, keeping the
piece's outer outline. The original piece is untouched; this writes a new file next to the copies.
Run from the repo root: python3 cape-jones-rig/side-walk-rig-20261218/tools/make_walk_pelvis.py
"""
from PIL import Image
import numpy as np
from scipy.ndimage import distance_transform_edt

SRC = 'side-pack-new-20261101/side_pelvis_hip.png'
OUT = 'cape-jones-rig/side-walk-rig-20261218/pieces/side_pelvis_hip_walk.png'
CX, CY, R = 77, 113, 57                 # socket centre / ring outer radius (piece px)
SHADE, WHITE = (158, 164, 178), (241, 255, 255)

a = np.array(Image.open(SRC).convert('RGBA')).astype(float)
alpha = a[..., 3] > 128
edge = distance_transform_edt(alpha)    # px to the nearest transparent pixel
h, w = alpha.shape
yy, xx = np.mgrid[0:h, 0:w]
inside = ((xx - CX) ** 2 + (yy - CY) ** 2 <= R * R) & (edge > 4.5)
# suit white on the side of the hip (an oval that joins the piece's own white above), the piece's
# own grey shade on the back and underneath, soft 6 px seam
t = np.clip((1 - np.sqrt(((xx - 96) / 60.0) ** 2 + ((yy - 82) / 44.0) ** 2)) * 60 / 6.0, 0, 1)[..., None]
fill = np.array(SHADE) * (1 - t) + np.array(WHITE) * t
a[..., :3] = np.where(inside[..., None], fill, a[..., :3])
Image.fromarray(a.astype(np.uint8)).save(OUT)
print('wrote', OUT)
