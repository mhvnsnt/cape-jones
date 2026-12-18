#!/usr/bin/env python3
"""Set B 3/4 head, round 4: parts/head_Q_clean.png has the far side of the
cowl hanging straight down past the jaw, so on a body it read lopsided (one
side of the hood dropping lower than the other). This wraps that far side
of the cowl in under the jaw toward the chin, the way the round 1 3/4 head
is drawn, and inks the new edge. Writes parts/head_Q_wrap.png (same canvas).

Usage: python3 make_head_q_wrap.py
"""
import os

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "parts", "head_Q_clean.png")
OUT = os.path.join(HERE, "parts", "head_Q_wrap.png")
Y0 = 96          # wrap starts under the mask (cheekbone height)
X_END = 138      # far cowl edge at the bottom row: just outside the chin
INK = (14, 12, 16)


def main():
    im = Image.open(SRC).convert("RGBA")
    a = np.array(im)
    h = a.shape[0]
    al = a[..., 3] > 40
    keep = np.ones(al.shape, bool)
    for y in range(Y0, h):
        xs = np.nonzero(al[y])[0]
        if not len(xs):
            continue
        t = (y - Y0) / float(h - 1 - Y0)
        e = t * t * (3 - 2 * t)
        xl = xs.min() + (X_END - xs.min()) * e
        keep[y, :int(round(xl))] = False
    a[~keep, 3] = 0
    # ink the new far edge, 2 px, on the cut rows only
    solid = a[..., 3] > 40
    edge = solid & ~ndimage.binary_erosion(solid, iterations=2)
    cut = np.zeros_like(edge)
    cut[Y0:] = True
    cut &= ndimage.binary_dilation(~keep, iterations=3)
    m = edge & cut
    a[m, :3] = INK
    Image.fromarray(a).save(OUT, optimize=True)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
