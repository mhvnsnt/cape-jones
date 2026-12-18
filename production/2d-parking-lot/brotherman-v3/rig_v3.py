#!/usr/bin/env python3
"""BROTHERMAN Rig Jones 3 runtime: load rig_v3.json + parts/, pose it, draw it.

A pose is {piece: local rotation in degrees} plus root offset/scale. Children
INHERIT the parent's rotation (forearm local stays 0 when only the arm moves;
AGENTS.md section 9). Every piece pivots at its measured anatomical joint.
Face swaps (eyes, mouth) are drawn on the Head piece by face_v3.py and handed
in as replacement images for "Head", so the Head stays ONE plane in ONE slot.
"""
import json, os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))


def mat_rot(deg, c):
    t = np.radians(deg)
    co, si = np.cos(t), np.sin(t)
    # rotate about c (y axis points down, positive = clockwise on screen)
    return np.array([[co, -si, c[0] - co * c[0] + si * c[1]],
                     [si, co, c[1] - si * c[0] - co * c[1]],
                     [0, 0, 1.0]])


class Rig:
    def __init__(self, path=os.path.join(HERE, "rig_v3.json")):
        self.spec = json.load(open(path))
        base = os.path.dirname(path)
        self.img = {k: Image.open(os.path.join(base, v["file"])).convert("RGBA")
                    for k, v in self.spec["pieces"].items()}
        self.order = sorted(self.spec["pieces"], key=lambda k: self.spec["pieces"][k]["z"])

    _swap_img = {}

    def world(self, pose):
        P = self.spec["pieces"]
        W = {}

        def get(k):
            if k in W:
                return W[k]
            p = P[k]
            m = mat_rot(pose.get(k, 0.0), p["pivot"])
            W[k] = (get(p["parent"]) @ m) if p["parent"] else m
            return W[k]
        for k in P:
            get(k)
        return W

    def joint_world(self, pose, piece, pt=None):
        """World position of a piece's pivot (or any point) for audits."""
        W = self.world(pose)
        p = self.spec["pieces"][piece]
        q = pt if pt is not None else p["pivot"]
        v = W[p["parent"]] @ np.array([q[0], q[1], 1.0]) if (pt is None and p["parent"]) else W[piece] @ np.array([q[0], q[1], 1.0])
        return v[:2]

    def draw(self, canvas, pose, at=(0, 0), scale=1.0, swaps=None, flip=False, tint=None, only=None):
        """Composite onto RGBA `canvas`. `at` = where the waist pivot lands."""
        swaps = swaps or {}
        W = self.world(pose)
        wx, wy = self.spec["joints"]["waist"]
        Cw = self.spec["canvas"][0]
        S = np.array([[scale * (-1 if flip else 1), 0, at[0] - scale * (-1 if flip else 1) * wx],
                      [0, scale, at[1] - scale * wy], [0, 0, 1.0]])
        for k in self.order:
            if only is not None and k not in only:
                continue
            p = self.spec["pieces"][k]
            im = swaps.get(k, self.img[k])
            ox, oy = p["offset"]
            if isinstance(im, tuple):          # (image, offset): a drawn variant of a swap piece
                im, (ox, oy) = im
            if isinstance(im, str):            # named swap drawing (rig_v3.json "swaps")
                sw = self.spec["swaps"][im]
                if im not in self._swap_img:
                    self._swap_img[im] = Image.open(os.path.join(HERE, sw["file"])).convert("RGBA")
                im, (ox, oy) = self._swap_img[im], sw["offset"]
            T = np.array([[1, 0, ox], [0, 1, oy], [0, 0, 1.0]])
            A = S @ W[k] @ T
            # bounding box of the piece in output
            h, w = im.size[1], im.size[0]
            corners = A @ np.array([[0, w, 0, w], [0, 0, h, h], [1, 1, 1, 1.0]])
            x0, y0 = np.floor(corners[:2].min(1)).astype(int) - 2
            x1, y1 = np.ceil(corners[:2].max(1)).astype(int) + 2
            x0, y0 = max(x0, 0), max(y0, 0)
            x1, y1 = min(x1, canvas.size[0]), min(y1, canvas.size[1])
            if x1 <= x0 or y1 <= y0:
                continue
            inv = np.linalg.inv(A) @ np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1.0]])
            coeffs = (inv[0, 0], inv[0, 1], inv[0, 2], inv[1, 0], inv[1, 1], inv[1, 2])
            # premultiplied resample keeps edges free of dark/white fringes
            pm = np.array(im).astype(np.float32)
            pm[..., :3] *= pm[..., 3:4] / 255.0
            pmi = Image.fromarray(pm.astype(np.uint8), "RGBA")
            layer = pmi.transform((x1 - x0, y1 - y0), Image.AFFINE, coeffs, resample=Image.BICUBIC)
            la = np.array(layer).astype(np.float32)
            a = la[..., 3:4] / 255.0
            rgb = np.where(a > 0, la[..., :3] / np.maximum(a, 1e-6), 0)
            if tint is not None:
                rgb = rgb * tint[0] + tint[1]
            out = np.concatenate([np.clip(rgb, 0, 255), la[..., 3:4]], -1).astype(np.uint8)
            canvas.alpha_composite(Image.fromarray(out, "RGBA"), (int(x0), int(y0)))
        return canvas


REST = {}


def seg_angle(a, b):
    """Screen angle of segment a->b in degrees, measured clockwise on screen
    from straight down: 0 = down, +90 = pointing screen-left, -90 = screen-right."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    return float(np.degrees(np.arctan2(-dx, dy)))


CHAINS = {
    "R": [("UpperArmR", "shoulder_R", "elbow_R"), ("ForearmR", "elbow_R", "wrist_R")],
    "L": [("UpperArmL", "shoulder_L", "elbow_L"), ("ForearmL", "elbow_L", "wrist_L")],
    "lR": [("ThighR", "hip_R", "knee_R"), ("ShinR", "knee_R", "ankle_R")],
    "lL": [("ThighL", "hip_L", "knee_L"), ("ShinL", "knee_L", "ankle_L")],
}


def aim(rig, targets, base=None):
    """targets: {piece: world angle (deg, clockwise from straight down)} for
    limb segments. Returns a pose with LOCAL rotations so each segment points
    that way; children inherit the parent's rotation (local = target - parent)."""
    J = rig.spec["joints"]
    pose = dict(base or {})
    rest = {}
    for ch in CHAINS.values():
        for piece, a, b in ch:
            rest[piece] = seg_angle(J[a], J[b])
    for ch in CHAINS.values():
        parent_world = pose.get("Pelvis", 0.0)
        if ch[0][0].startswith("Upper"):
            parent_world = pose.get("Pelvis", 0.0) + pose.get("Torso", 0.0)
        for piece, a, b in ch:
            if piece in targets:
                # rotation needed: world target vs rest direction
                world_rot = targets[piece] - rest[piece]  # clockwise on screen = +
                pose[piece] = world_rot - parent_world
            parent_world = parent_world + pose.get(piece, 0.0)
    return pose
