#!/usr/bin/env python3
"""Bare-hand remote piece for the CJ-PL-04 glove gag (owner 2026-12-18).

The owner wants the gag done as a HAND-PIECE SWAP on Jones's own rig: the
gloved remote hand comes off at the wrist and a bare hand holding the same
remote goes on, same layer, same pivot, same angle. No full-screen insert.

Made from the rig's own remote hand (v2/rig-parts/remote_small.png): the
glove's white areas (large bright, low-colour regions, found as connected
components so the remote's grey buttons stay grey) are re-shaded to the
locked skin #E5B28C (BOARD-LIST palette), shade kept from the glove's own
grey values. The ink lines, the remote and its red button are untouched.
The outer white sticker halo becomes the rig's 3 px ink edge (clean_edge).

Usage: python3 make_bare_remote_hand.py  -> parts/hand_bare_remote.png
"""
import os
import sys
from collections import deque

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render_clean_rig_cut as R  # noqa: E402

SKIN = np.array([229, 178, 140.0])       # #E5B28C
SHADE = np.array([178, 120, 88.0])


def components(mask, min_area):
    h, w = mask.shape
    seen = np.zeros_like(mask)
    keep = np.zeros_like(mask)
    for y in range(h):
        for x in range(w):
            if mask[y, x] and not seen[y, x]:
                q, comp = deque([(y, x)]), []
                seen[y, x] = True
                while q:
                    cy, cx = q.popleft()
                    comp.append((cy, cx))
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            q.append((ny, nx))
                if len(comp) >= min_area:
                    for cy, cx in comp:
                        keep[cy, cx] = True
    return keep


def main():
    src = Image.open(os.path.join(R.V2P, "remote_small.png")).convert("RGBA")
    a = np.array(src).astype(float)
    rgb = a[..., :3]
    lum = rgb.mean(-1)
    sat = rgb.max(-1) - rgb.min(-1)
    bright = (a[..., 3] > 0) & (lum > 120) & (sat < 40)
    glove = components(bright, 300)
    t = np.clip((lum - 140) / 110.0, 0, 1)[..., None]
    skin = SHADE + (SKIN - SHADE) * t
    out = a.copy()
    out[..., :3][glove] = skin[glove]
    out = R.clean_edge(out.astype(np.uint8))
    os.makedirs(os.path.join(HERE, "parts"), exist_ok=True)
    dst = os.path.join(HERE, "parts", "hand_bare_remote.png")
    Image.fromarray(out).save(dst)
    print(dst, int(glove.sum()), "glove px re-shaded")


if __name__ == "__main__":
    main()
