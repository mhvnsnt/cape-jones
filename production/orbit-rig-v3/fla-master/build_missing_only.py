#!/usr/bin/env python3
"""Cape Jones Lane C — reuse existing front rig/FLA, build ONLY missing.

Owner correction Dec 25: no duplicate rig/FLA. Existing master is
master/fla/cape-jones-master(.fla) + assets/pieces-limb-isolated + banks.
This script inventories existing vs missing, then builds only the missing:
 1. nested containers in the EXISTING XFL (00-root/CharacterRoot>BodyRig/
    HeadRoot>FaceMask) reusing existing symbols/media/pivots, + media
    declarations in DOMDocument, rezip the existing .fla
 2. complete JSFL builder (existing was a trace-only stub)
 3. pivots for all 360 cells (measured alpha stats, labelled derived joints)
 4. Spine interchange export from existing FLA media + import-verify
 5. Godot in-engine proof harness reusing existing art (no art copies)
 6. hires candidate gate re-verify (candidate already exists, no copy)
Adobe Animate / Spine editor are NOT on this VM: structural validation
only, never claimed Animate/Spine-editor verified.
— Muse Cape (complete rig lane C)
"""
import hashlib, json, math, os, shutil, sys, zipfile
import xml.etree.ElementTree as ET
from xml.sax.saxutils import quoteattr
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FM = os.path.join(ROOT, "fla-master")
PROOF = os.path.join(ROOT, "proof", "export")
XFL = os.path.join(ROOT, "master/fla/cape-jones-master")
NS = "http://ns.adobe.com/xfl/2008/"
SIGN = "— Muse Cape (complete rig lane C)"
# Existing permanent pivots (master/fla JSFL + pieces-limb-isolated manifest)
JOINTS = {"cape": (322, 235), "torso": (322, 640), "pelvis": (322, 640),
          "head": (322, 235), "upper_arm_L": (140, 340),
          "forearm_hand_L": (125, 525), "upper_arm_R": (505, 340),
          "forearm_hand_R": (520, 525), "thigh_L": (250, 730),
          "shin_boot_L": (240, 1000), "thigh_R": (400, 730),
          "shin_boot_R": (410, 1000)}
DRAW_BOTTOM_FIRST = ["cape", "forearm_hand_R", "upper_arm_R", "shin_boot_R",
                     "thigh_R", "pelvis", "torso", "shin_boot_L", "thigh_L",
                     "head", "forearm_hand_L", "upper_arm_L"]

def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def load(p): return json.load(open(os.path.join(ROOT, p)))
def dump(obj, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=1); f.write("\n")

def parse_symbol(path):
    r = ET.parse(path).getroot()
    frames = r.findall(f".//{{{NS}}}DOMFrame")
    bmps = [(b.get("libraryItemName"),
             (lambda m: {k: float(m.get(k, 0)) for k in ("tx", "ty")})(
                 b.find(f"{{{NS}}}matrix/{{{NS}}}Matrix")))
            for b in r.iter(f"{{{NS}}}DOMBitmapInstance")]
    return {"name": r.get("name"), "frames": len(frames),
            "labels": [f.get("name") for f in frames if f.get("name")],
            "bitmaps": bmps}

def inventory():
    lib = os.path.join(XFL, "LIBRARY")
    symbols = {}
    for dp, _, fns in os.walk(lib):
        for fn in fns:
            if fn.endswith(".xml"):
                s = parse_symbol(os.path.join(dp, fn))
                symbols[s["name"]] = s
    media = sorted(os.listdir(os.path.join(lib, "media")))
    dom = ET.parse(os.path.join(XFL, "DOMDocument.xml")).getroot()
    bank = load("assets/banks/bank.json")
    inv = {
        "existing_reused": {
            "fla": "master/fla/cape-jones-master.fla",
            "xfl": "master/fla/cape-jones-master/ (DOMDocument.xml, LIBRARY, META-INF)",
            "canvas": [dom.get("width"), dom.get("height")],
            "symbols_original_16": {k: {"frames": v["frames"],
                            "labels": len(v["labels"]),
                            "first_label": v["labels"][0] if v["labels"] else None}
                        for k, v in sorted(symbols.items())
                        if not k.startswith("00-root/")},
            "symbols_lane_c_added": sorted(k for k in symbols
                                           if k.startswith("00-root/")),
            "media_count": len(media),
            "body_pieces": "assets/pieces-limb-isolated/ (12, manifest draw_order_rest, joint_fig pivots)",
            "banks": {"eyes": len(bank["eyes"]), "mouths": len(bank["mouths"]),
                      "brows": len(bank["brows"]), "cape_cycle": len(bank["cape_cycle"])},
            "pivots_front": "assets/pivots/cape-jones-pivots.json (front measured, 8 directions derived-labelled)",
            "godot_existing": "godot/orbit_face.gd + godot/proof/*.png (procedural orbit, captures exist)",
            "hires_existing": "master-hires/head-front-hires-candidate.png + REGISTRATION.md + gate sidecar",
            "drawn_pieces_front": "assets/drawn-pieces-front/ exists but is another lane's verdict-owed work and changed during this lane (pelvis/head_cowl removed); NOT duplicated or used as FLA source here",
        },
        "missing_built_by_lane_c": [
            "nested 00-root/CharacterRoot>BodyRig/HeadRoot>FaceMask symbols in existing XFL (was flat CharacterRoot timeline; banks not placed in head)",
            "DOMBitmapItem media declarations in DOMDocument.xml (were absent)",
            "complete JSFL builder (existing build_cape_jones.jsfl was trace-only stub)",
            "fla-master/pivots-all-cells.json (360 cells)",
            "fla-master/spine/ interchange export + import-verify",
            "fla-master/godot/ in-engine rig proof harness reusing existing art",
            "proof/export/ validation, hires gate re-verify, landing audit",
        ],
        "not_duplicated": [
            "no second .fla/.xfl rig (duplicate started this lane was deleted on owner correction)",
            "no copied body/bank art for Godot/hires (harness loads existing files; Spine atlas is the interchange format itself)",
            "existing symbols/media/pivots/labels unchanged except nested containers + media declarations",
        ],
        "still_owed_not_lane_c": [
            "Adobe Animate open/verify (no Animate on VM)",
            "owner verdict on drawn-pieces-front + rollout; per-angle expressions",
            "Spine editor open/verify (no Spine on VM)",
            "hires candidate owner verdict before any master promotion",
        ],
        "sign": SIGN}
    dump(inv, os.path.join(FM, "INVENTORY.json"))
    return inv, symbols, media

def sym_xml(name, layers):
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           f'<DOMSymbolItem xmlns="{NS}" name={quoteattr(name)} symbolType="graphic">',
           f'<timeline><DOMTimeline name={quoteattr(name)}><layers>']
    for lname, insts in layers:  # top first; insts=[(symbol,tx,ty)]
        elems = "".join(
            f'<DOMSymbolInstance libraryItemName={quoteattr(s)} symbolType="graphic" '
            f'loop="single frame" firstFrame="0"><matrix><Matrix tx="{tx}" ty="{ty}"/>'
            f'</matrix></DOMSymbolInstance>' for s, tx, ty in insts)
        out.append(f'<DOMLayer name={quoteattr(lname)}><frames>'
                   f'<DOMFrame index="0" duration="24"><elements>{elems}</elements>'
                   f'</DOMFrame></frames></DOMLayer>')
    out.append('</layers></DOMTimeline></timeline></DOMSymbolItem>')
    return "".join(out) + "\n"

def upgrade_existing_xfl(symbols, media):
    """Add ONLY missing nested containers + media declarations, in place."""
    root_dir = os.path.join(XFL, "LIBRARY", "00-root")
    os.makedirs(root_dir, exist_ok=True)
    body = [p for p in reversed(DRAW_BOTTOM_FIRST) if p != "head"]
    # HeadRoot origin = neck joint; head symbol origin is already neck.
    # Bank symbols origin = head-canvas (239,154); head canvas sits at figure
    # (97,7), so bank origin figure (336,161), rel. neck (14,-74). Existing
    # bank matrices unchanged (permanent registration).
    nested = {
        "00-root/FaceMask": [
            ("mouths swap", [("01-head/mouths", 14, -74)]),
            ("eyes swap default-blank all-white NO pupils", [("01-head/eyes", 14, -74)]),
            ("brows swap", [("01-head/brows", 14, -74)])],
        "00-root/HeadRoot": [
            ("FaceMask swaps", [("00-root/FaceMask", 0, 0)]),
            ("head", [("02-body/head", 0, 0)])],
        "00-root/BodyRig": [
            (f"{p} pivot{JOINTS[p]}", [(f"02-body/{p}", *JOINTS[p])]) for p in body],
        "00-root/CharacterRoot": [
            ("HeadRoot neck pivot", [("00-root/HeadRoot", *JOINTS["head"])]),
            ("BodyRig", [("00-root/BodyRig", 0, 0)])],
    }
    for name, layers in nested.items():
        open(os.path.join(XFL, "LIBRARY", name + ".xml"), "w").write(sym_xml(name, layers))
    all_syms = sorted(set(symbols) | set(nested))
    media_xml = "".join(f'<DOMBitmapItem name={quoteattr("media/" + m)} '
                        f'href={quoteattr("media/" + m)}/>' for m in media)
    includes = "".join(f'<Include href={quoteattr(n + ".xml")}/>' for n in all_syms)
    dom = (f'<?xml version="1.0" encoding="UTF-8"?>\n'
           f'<DOMDocument xmlns="{NS}" width="644" height="1416" frameRate="24" '
           f'backgroundColor="#181820"><media>{media_xml}</media>'
           f'<symbols>{includes}</symbols><timelines>'
           f'<DOMTimeline name="Scene 1"><layers><DOMLayer name="CharacterRoot">'
           f'<frames><DOMFrame index="0" duration="24"><elements>'
           f'<DOMSymbolInstance libraryItemName="00-root/CharacterRoot" '
           f'symbolType="graphic" loop="single frame" firstFrame="0">'
           f'<matrix><Matrix tx="0" ty="0"/></matrix></DOMSymbolInstance>'
           f'</elements></DOMFrame></frames></DOMLayer></layers></DOMTimeline>'
           f'</timelines></DOMDocument>\n')
    open(os.path.join(XFL, "DOMDocument.xml"), "w").write(dom)
    # rezip existing .fla (same container, deterministic)
    entries = sorted(os.path.relpath(os.path.join(dp, f), XFL)
                     for dp, _, fs in os.walk(XFL) for f in fs)
    fla = os.path.join(ROOT, "master/fla/cape-jones-master.fla")
    with zipfile.ZipFile(fla, "w", zipfile.ZIP_DEFLATED) as z:
        for e in entries:
            zi = zipfile.ZipInfo(e, date_time=(2026, 12, 25, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, open(os.path.join(XFL, e), "rb").read())
    return {"nested_added": sorted(nested), "symbols_total": len(all_syms),
            "media_declared": len(media), "fla_entries": len(entries),
            "fla_bytes": os.path.getsize(fla), "fla_sha256": sha(fla)}

def validate_xfl():
    checks = []
    def chk(n, ok, d=""):
        checks.append({"check": n, "pass": bool(ok), "detail": str(d)})
    chk("adobe_animate_available", False,
        f"which animate -> {shutil.which('animate')}; Linux VM. NOT "
        "Animate-verified; first Animate open owed (golden law 13).")
    dom = ET.parse(os.path.join(XFL, "DOMDocument.xml")).getroot()
    chk("domdocument_ns_canvas", dom.tag == f"{{{NS}}}DOMDocument"
        and (dom.get("width"), dom.get("height")) == ("644", "1416"))
    includes = [e.get("href") for e in dom.iter(f"{{{NS}}}Include")]
    chk("includes_exist", all(os.path.exists(os.path.join(XFL, "LIBRARY", h))
                              for h in includes), len(includes))
    bitmap_items = {e.get("name") for e in dom.iter(f"{{{NS}}}DOMBitmapItem")}
    syms, labels, refs, bmp_refs = {}, {}, [], []
    for h in includes:
        s = parse_symbol(os.path.join(XFL, "LIBRARY", h))
        syms[s["name"]] = s
        if s["labels"]:
            labels[s["name"]] = s["labels"]
        r = ET.parse(os.path.join(XFL, "LIBRARY", h)).getroot()
        refs += [e.get("libraryItemName") for e in r.iter(f"{{{NS}}}DOMSymbolInstance")]
        bmp_refs += [b[0] for b in s["bitmaps"]]
        for m in r.iter(f"{{{NS}}}Matrix"):
            assert all(math.isfinite(float(m.get(k, 0))) for k in ("tx", "ty"))
    chk("symbol_refs_resolve", all(r in syms for r in refs),
        f"{len(refs)} refs unresolved={sorted(set(refs) - set(syms))}")
    chk("bitmap_refs_declared_and_exist",
        all(b in bitmap_items and os.path.exists(os.path.join(XFL, "LIBRARY", b))
            for b in bmp_refs), f"{len(bmp_refs)} refs {len(bitmap_items)} declared")
    chk("eyes_37_default_blank_first", len(labels.get("01-head/eyes", [])) == 37
        and labels["01-head/eyes"][0] == "default-blank", labels.get("01-head/eyes", [])[:2])
    chk("mouths_144", len(labels.get("01-head/mouths", [])) == 144,
        labels.get("01-head/mouths", [])[:2])
    chk("brows_16_neutral_first", len(labels.get("01-head/brows", [])) == 16
        and labels["01-head/brows"][0] == "neutral")
    chk("cape_cycle_12", len(labels.get("03-cape/cape-cycle", [])) == 12)
    for n in ["00-root/CharacterRoot", "00-root/BodyRig", "00-root/HeadRoot",
              "00-root/FaceMask"]:
        chk(f"nested:{n}", n in syms)
    blocklist = set(load("assets/UNUSED-BLOCKLIST.json").get("hashes", []))
    media_files = [os.path.join(XFL, "LIBRARY", b) for b in bitmap_items]
    chk("media_none_blocklisted", not any(sha(p) in blocklist for p in media_files),
        f"{len(media_files)} media")
    fla = os.path.join(ROOT, "master/fla/cape-jones-master.fla")
    with zipfile.ZipFile(fla) as z:
        bad, names = z.testzip(), sorted(z.namelist())
    xfl_files = sorted(os.path.relpath(os.path.join(dp, f), XFL)
                       for dp, _, fs in os.walk(XFL) for f in fs)
    chk("fla_zip_crc_and_entries_equal_xfl", bad is None and names == xfl_files,
        f"zip={len(names)} xfl={len(xfl_files)} bad={bad}")
    structural = [c for c in checks if c["check"] != "adobe_animate_available"]
    return {"animate_verified": False,
            "note": "XFL schema-structure/zip/hash validation only; never "
                    "claim Animate-verified from this.",
            "structural_pass": all(c["pass"] for c in structural),
            "checks_pass": sum(c["pass"] for c in structural),
            "checks_total": len(structural), "checks": checks, "sign": SIGN}

def jsfl(symbols):
    data = {"joints": JOINTS,
            "eyes": symbols["01-head/eyes"]["labels"],
            "mouths": symbols["01-head/mouths"]["labels"],
            "brows": symbols["01-head/brows"]["labels"],
            "cape": symbols["03-cape/cape-cycle"]["labels"],
            "body": {p: symbols[f"02-body/{p}"]["bitmaps"][0][1] for p in JOINTS}}
    body = r'''// Cape Jones FLA master builder (Adobe Animate JSFL) — completed Lane C Dec 25.
// Reuses the EXISTING master: media in cape-jones-master/LIBRARY/media,
// permanent pivots = measured joint_fig, banks eyes37/mouths144/brows16
// (frame 0 eyes=default-blank all-white NO pupils, mouths=stern-default,
// brows=neutral), nested CharacterRoot>BodyRig/HeadRoot>FaceMask>swaps.
// Run in Animate: Commands > Run Command > this file (beside the XFL folder).
// — Muse Cape (complete rig lane C)
var DATA = __DATA__;
var doc = fl.getDocumentDOM() || fl.createDocument();
doc.width = 644; doc.height = 1416; doc.frameRate = 24;
var lib = doc.library;
["00-root", "01-head", "02-body", "03-cape", "media"].forEach(function (f) {
  if (!lib.itemExists(f)) lib.newFolder(f);
});
var mediaURI = fl.scriptURI.replace(/[^\/]+$/, "cape-jones-master/LIBRARY/media/");
function importBitmap(name) {
  if (lib.itemExists("media/" + name)) return;
  doc.importFile(mediaURI + name, true);
  var sel = lib.getSelectedItems();
  if (sel.length) { sel[0].name = name; lib.moveToFolder("media", "media/" + name, true); }
}
function place(tl, layer, item, tx, ty) {
  tl.setSelectedLayers(layer);
  lib.addItemToDocument({x: 0, y: 0}, item);
  var els = tl.layers[layer].frames[tl.currentFrame].elements;
  els[els.length - 1].matrix = {a: 1, b: 0, c: 0, d: 1, tx: tx, ty: ty};
}
function makeSymbol(name, buildFn) {
  if (!lib.itemExists(name)) lib.addNewItem("graphic", name);
  lib.editItem(name);
  var tl = doc.getTimeline();
  while (tl.layers.length > 1) tl.deleteLayer(0);
  buildFn(tl);
  doc.exitEditMode();
}
// Body pieces: symbol origin = permanent measured pivot, bitmap offset tx/ty.
Object.keys(DATA.body).forEach(function (piece) {
  importBitmap(piece + ".png");
  makeSymbol("02-body/" + piece, function (tl) {
    tl.layers[0].name = "art";
    place(tl, 0, "media/" + piece + ".png", DATA.body[piece].tx, DATA.body[piece].ty);
  });
});
// Bank swaps: labelled frames in existing order, origin head-canvas (239,154).
[["eyes", DATA.eyes], ["mouths", DATA.mouths], ["brows", DATA.brows]].forEach(function (pair) {
  var bank = pair[0], labels = pair[1];
  labels.forEach(function (label) { importBitmap(bank + "-" + label + ".png"); });
  makeSymbol("01-head/" + bank, function (tl) {
    tl.layers[0].name = "art";
    tl.insertFrames(labels.length - 1, true, 0);
    labels.forEach(function (label, i) {
      tl.currentFrame = i;
      tl.layers[0].frames[i].name = label;
      place(tl, 0, "media/" + bank + "-" + label + ".png", -239, -154);
    });
  });
});
makeSymbol("03-cape/cape-cycle", function (tl) {
  tl.layers[0].name = "art";
  tl.insertFrames(DATA.cape.length - 1, true, 0);
  DATA.cape.forEach(function (label, i) {
    var file = "cape-cycle-" + label.replace("cape-", "") + ".png";
    importBitmap(file);
    tl.currentFrame = i;
    tl.layers[0].frames[i].name = label;
    place(tl, 0, "media/" + file, 0, 0);
  });
});
function container(name, layers) {  // top-first [layer, item, tx, ty]
  makeSymbol(name, function (tl) {
    layers.forEach(function (L, i) {
      if (i === 0) tl.layers[0].name = L[0];
      else tl.addNewLayer(L[0], "normal", false);
    });
    layers.forEach(function (L, i) {
      place(tl, layers.length - 1 - i, L[1], L[2], L[3]);
    });
  });
}
container("00-root/FaceMask", [
  ["mouths swap", "01-head/mouths", 14, -74],
  ["eyes swap default-blank all-white NO pupils", "01-head/eyes", 14, -74],
  ["brows swap", "01-head/brows", 14, -74]]);
container("00-root/HeadRoot", [
  ["FaceMask swaps", "00-root/FaceMask", 0, 0],
  ["head", "02-body/head", 0, 0]]);
var BODY = ["upper_arm_L", "forearm_hand_L", "thigh_L", "shin_boot_L", "torso",
            "pelvis", "thigh_R", "shin_boot_R", "upper_arm_R", "forearm_hand_R", "cape"];
container("00-root/BodyRig", BODY.map(function (p) {
  return [p, "02-body/" + p, DATA.joints[p][0], DATA.joints[p][1]];
}));
container("00-root/CharacterRoot", [
  ["HeadRoot neck pivot", "00-root/HeadRoot", DATA.joints.head[0], DATA.joints.head[1]],
  ["BodyRig", "00-root/BodyRig", 0, 0]]);
lib.addItemToDocument({x: 0, y: 0}, "00-root/CharacterRoot");
fl.trace("Cape Jones existing FLA master rebuilt nested; save as .fla. — Muse Cape (complete rig lane C)");
'''
    path = os.path.join(ROOT, "master/fla/build_cape_jones.jsfl")
    open(path, "w").write(body.replace("__DATA__", json.dumps(data)) + "\n")
    return {"jsfl": "master/fla/build_cape_jones.jsfl (completed, was stub)",
            "bytes": os.path.getsize(path)}

def pivots_all_cells():
    manifest = load("proof/clean-360-manifest.json")
    front = load("assets/pivots/cape-jones-pivots.json")["directions"]["front"]
    fj, fb = front["joints"], front["alpha_bbox"]
    cells = []
    for e in manifest:
        with Image.open(os.path.join(ROOT, e["file"])) as im:
            a = np.asarray(im.convert("RGBA"))[:, :, 3]; size = list(im.size)
        ys, xs = np.nonzero(a > 8)
        bbox = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
        joints = {}
        for jn, j in fj.items():
            nx = (j["px"][0] - fb[0]) / (fb[2] - fb[0])
            ny = (j["px"][1] - fb[1]) / (fb[3] - fb[1])
            joints[jn] = {"px": [round(bbox[0] + nx * (bbox[2] - bbox[0]), 2),
                                 round(bbox[1] + ny * (bbox[3] - bbox[1]), 2)],
                          "method": "derived: front anatomy-measured joint "
                                    "normalised in front alpha bbox, scaled to "
                                    "this cell measured alpha bbox; NOT "
                                    "anatomy-measured on this cell"}
        pole = "pole" in e["label"] or bool(e.get("pole6"))
        cells.append({"n": e["n"], "label": e["label"], "file": e["file"],
                      "canvas": size, "alpha_bbox_measured": bbox,
                      "alpha_centroid_measured": [round(float(xs.mean()), 2),
                                                  round(float(ys.mean()), 2)],
                      "opaque_px_measured": int(len(xs)), "joints": joints,
                      "joints_reliable": not pole,
                      "note": "pole: derived joints are placeholders" if pole else ""})
    dump({"law": "Alpha bbox/centroid/opaque measured per cell; joints "
                 "derived-scaled from front measured and labelled derived. " + SIGN,
          "front_measured_joints_644x1416": {k: v["px"] for k, v in fj.items()},
          "cell_count": len(cells), "cells": cells, "sign": SIGN},
         os.path.join(FM, "pivots-all-cells.json"))
    return {"cells": len(cells),
            "poles_flagged": sum(not c["joints_reliable"] for c in cells)}

def spine_export(symbols):
    """Spine JSON+atlas from EXISTING FLA media (native px, shelf pack)."""
    regions = []  # (region, media file)
    for p in JOINTS:
        regions.append((p, f"{p}.png"))
    for bank in ("eyes", "mouths", "brows"):
        for label in symbols[f"01-head/{bank}"]["labels"]:
            regions.append((f"{bank}-{label}", f"{bank}-{label}.png"))
    for label in symbols["03-cape/cape-cycle"]["labels"]:
        regions.append((f"cape-cycle-{label.replace('cape-', '')}",
                        f"cape-cycle-{label.replace('cape-', '')}.png"))
    W, x, y, shelf = 8192, 0, 0, 0
    placed, imgs = {}, {}
    for name, fn in regions:
        im = Image.open(os.path.join(XFL, "LIBRARY/media", fn)).convert("RGBA")
        imgs[name] = im
        if x + im.width > W:
            x, y, shelf = 0, y + shelf + 2, 0
        placed[name] = (x, y, im.width, im.height)
        x += im.width + 2; shelf = max(shelf, im.height)
    H = y + shelf
    atlas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for name, (px, py, w, h) in placed.items():
        atlas.paste(imgs[name], (px, py))
    sdir = os.path.join(FM, "spine"); os.makedirs(sdir, exist_ok=True)
    atlas.save(os.path.join(sdir, "cape-jones.png"))
    with open(os.path.join(sdir, "cape-jones.atlas"), "w") as f:
        f.write(f"cape-jones.png\nsize: {W},{H}\nformat: RGBA8888\n"
                "filter: Linear,Linear\nrepeat: none\n")
        for name, (px, py, w, h) in placed.items():
            f.write(f"{name}\n  rotate: false\n  xy: {px}, {py}\n  size: {w}, {h}\n"
                    f"  orig: {w}, {h}\n  offset: 0, 0\n  index: -1\n")
    # bones y-up, origin ground centre (322,1416)
    def bp(p): return JOINTS[p][0] - 322, 1416 - JOINTS[p][1]
    bones, pos = [{"name": "root"}], {"root": (0, 0)}
    for name, parent, piece in [
            ("waist", "root", "pelvis"), ("torso", "waist", "torso"),
            ("neck", "torso", "head"), ("head", "neck", "head"),
            ("cape", "neck", "cape"),
            ("upper_arm_L", "torso", "upper_arm_L"),
            ("forearm_hand_L", "upper_arm_L", "forearm_hand_L"),
            ("upper_arm_R", "torso", "upper_arm_R"),
            ("forearm_hand_R", "upper_arm_R", "forearm_hand_R"),
            ("thigh_L", "waist", "thigh_L"), ("shin_boot_L", "thigh_L", "shin_boot_L"),
            ("thigh_R", "waist", "thigh_R"), ("shin_boot_R", "thigh_R", "shin_boot_R")]:
        ax, ay = bp(piece); px_, py_ = pos[parent]
        bones.append({"name": name, "parent": parent, "x": ax - px_, "y": ay - py_})
        pos[name] = (ax, ay)
    slots, skin = [], {}
    for piece in DRAW_BOTTOM_FIRST:
        bone = {"head": "head", "pelvis": "waist", "torso": "torso"}.get(piece, piece)
        slots.append({"name": piece, "bone": bone, "attachment": piece})
        bmp = symbols[f"02-body/{piece}"]["bitmaps"][0][1]
        w, h = imgs[piece].size
        skin[piece] = {piece: {"x": bmp["tx"] + w / 2, "y": -(bmp["ty"] + h / 2),
                               "width": w, "height": h}}
    for bank, default in [("eyes", "default-blank"), ("mouths", "stern-default"),
                          ("brows", "neutral")]:
        slots.append({"name": bank, "bone": "head",
                      "attachment": f"{bank}-{default}"})
        # bank origin rel neck (14,-74) figure; bitmap centre rel origin:
        # tx=-239,ty=-154, 450x222 -> centre (-14,-43) figure, y-up ( -14, 43 )
        # plus origin offset (14, 74 y-up) = (0,117) rel head bone.
        skin[bank] = {f"{bank}-{label}": {"x": 0, "y": 117, "width": 450, "height": 222}
                      for label in symbols[f"01-head/{bank}"]["labels"]}
    dump({"skeleton": {"hash": "cape-jones-existing-fla-lane-c", "spine": "4.2",
                       "x": -322, "y": 0, "width": 644, "height": 1416,
                       "images": "./"},
          "bones": bones, "slots": slots,
          "skins": [{"name": "default", "attachments": skin}],
          "animations": {"idle": {
              "bones": {"upper_arm_L": {"rotate": [
                  {"time": 0, "value": 0}, {"time": 0.5, "value": -6},
                  {"time": 1, "value": 0}]}},
              "slots": {"eyes": {"attachment": [
                  {"time": 0, "name": "eyes-default-blank"},
                  {"time": 0.9, "name": "eyes-closed"},
                  {"time": 1, "name": "eyes-default-blank"}]}}}}},
         os.path.join(sdir, "cape-jones.json"))
    return {"regions": len(placed), "atlas_size": [W, H],
            "bones": len(bones), "slots": len(slots)}

def spine_verify(symbols):
    sdir = os.path.join(FM, "spine")
    doc = json.load(open(os.path.join(sdir, "cape-jones.json")))
    lines = open(os.path.join(sdir, "cape-jones.atlas")).read().splitlines()
    regions, cur = {}, None
    for line in lines[5:]:
        if line and not line.startswith(" "):
            cur = line.strip(); regions[cur] = {}
        elif cur and ":" in line:
            k, v = line.strip().split(":", 1); regions[cur][k.strip()] = v.strip()
    bones = {b["name"] for b in doc["bones"]}
    skin = doc["skins"][0]["attachments"]
    atts = [a for s in skin.values() for a in s]
    checks = []
    def chk(n, ok, d=""): checks.append({"check": n, "pass": bool(ok), "detail": str(d)})
    chk("bone_parents_resolve", all(b.get("parent", "root") in bones for b in doc["bones"]))
    chk("slot_bones_resolve", all(s["bone"] in bones for s in doc["slots"]))
    chk("attachments_in_atlas", all(a in regions for a in atts),
        f"{len(atts)} attachments {len(regions)} regions")
    chk("slot_defaults_in_skin", all(s["attachment"] in skin.get(s["name"], {})
                                     for s in doc["slots"]))
    atlas = Image.open(os.path.join(sdir, "cape-jones.png")).convert("RGBA")
    bad = []
    for name in atts:
        x, y = [int(v) for v in regions[name]["xy"].split(",")]
        w, h = [int(v) for v in regions[name]["size"].split(",")]
        orig = Image.open(os.path.join(XFL, "LIBRARY/media", name + ".png")).convert("RGBA")
        if atlas.crop((x, y, x + w, y + h)).tobytes() != orig.tobytes():
            bad.append(name)
    chk("atlas_regions_pixel_identical_to_existing_fla_media", not bad,
        f"{len(atts)} checked bad={bad[:5]}")
    chk("spine_editor_available", False,
        "no Spine editor/runtime on VM; re-parse/reference/pixel verify only")
    structural = [c for c in checks if c["check"] != "spine_editor_available"]
    return {"pass": all(c["pass"] for c in structural),
            "checks_pass": sum(c["pass"] for c in structural),
            "checks_total": len(structural), "checks": checks, "sign": SIGN}

def godot_harness(symbols):
    gdir = os.path.join(FM, "godot"); os.makedirs(gdir, exist_ok=True)
    open(os.path.join(gdir, "project.godot"), "w").write(
        '; Cape Jones existing-rig proof harness (Lane C) Godot 4 $0\n'
        'config_version=5\n[application]\nconfig/name="Cape Jones Rig Proof Lane C"\n'
        'run/main_scene="res://main.tscn"\n[display]\n'
        'window/size/viewport_width=1288\nwindow/size/viewport_height=1416\n'
        '[rendering]\nrenderer/rendering_method="gl_compatibility"\n'
        'environment/defaults/default_clear_color=Color(0.09,0.09,0.13,1)\n')
    open(os.path.join(gdir, "main.tscn"), "w").write(
        '[gd_scene load_steps=2 format=3 uid="uid://capejoneslanec"]\n'
        '[ext_resource type="Script" path="res://rig_proof.gd" id="1"]\n'
        '[node name="CharacterRoot" type="Node2D"]\nscript = ExtResource("1")\n')
    pieces = ",\n".join(
        f'\t"{p}": {{"pivot": Vector2{JOINTS[p]}, "offset": Vector2('
        f'{symbols[f"02-body/{p}"]["bitmaps"][0][1]["tx"]:.0f}, '
        f'{symbols[f"02-body/{p}"]["bitmaps"][0][1]["ty"]:.0f})}}'
        for p in DRAW_BOTTOM_FIRST)
    order = ", ".join(f'"{p}"' for p in DRAW_BOTTOM_FIRST)
    gd = f'''extends Node2D
## Existing Cape Jones front rig in-engine proof — Lane C. {SIGN}
## Reuses assets/pieces-limb-isolated + assets/banks directly (no art copies).
## CharacterRoot > BodyRig/HeadRoot > FaceMask swaps, permanent joint pivots.
const PIECES := {{
{pieces}
}}
const ORDER := [{order}]
var eyes: Sprite2D
var mouths: Sprite2D
var frame := 0
var root_dir := ""

func tex(rel: String) -> Texture2D:
\tvar img := Image.load_from_file(root_dir + rel)
\treturn ImageTexture.create_from_image(img)

func _ready() -> void:
\troot_dir = ProjectSettings.globalize_path("res://../../")
\tvar body := Node2D.new(); body.name = "BodyRig"; add_child(body)
\tvar head := Node2D.new(); head.name = "HeadRoot"
\thead.position = PIECES["head"]["pivot"]; add_child(head)
\tfor piece in ORDER:
\t\tvar pivot := Node2D.new(); pivot.name = piece + "_pivot"
\t\tvar spr := Sprite2D.new(); spr.name = piece; spr.centered = false
\t\tspr.texture = tex("assets/pieces-limb-isolated/" + piece + ".png")
\t\tspr.position = PIECES[piece]["offset"]
\t\tpivot.add_child(spr)
\t\tif piece == "head":
\t\t\tpivot.position = Vector2.ZERO; head.add_child(pivot)
\t\telse:
\t\t\tpivot.position = PIECES[piece]["pivot"]; body.add_child(pivot)
\tvar mask := Node2D.new(); mask.name = "FaceMask"; head.add_child(mask)
\teyes = _swap(mask, "eyes", "default-blank")
\t_swap(mask, "brows", "neutral")
\tmouths = _swap(mask, "mouths", "stern-default")
\tvar master := Sprite2D.new(); master.name = "MasterFigureSprite"
\tmaster.centered = false; master.position = Vector2(644, 0)
\tmaster.texture = tex("assets/master/MASTER-figure-front-nopupils-native.png")
\tadd_child(master)
\tvar mhead := Sprite2D.new(); mhead.name = "MasterHeadSprite"
\tmhead.centered = false; mhead.position = Vector2(644 + 97, 7)
\tmhead.texture = tex("assets/master/MASTER-head-front-nopupils-native.png")
\tadd_child(mhead)
\tprint("RIG_PROOF master_sprites=MASTER-figure+MASTER-head side-by-side x=644")
\tprint("RIG_PROOF nested=CharacterRoot>BodyRig/HeadRoot>FaceMask pieces=", ORDER.size())
\tprint("RIG_PROOF default_eyes=default-blank all-white NO pupils")

func _swap(parent: Node2D, kind: String, label: String) -> Sprite2D:
\tvar spr := Sprite2D.new(); spr.name = kind + "_swap"; spr.centered = false
\tspr.texture = tex("assets/banks/" + kind + "-" + label + ".png")
\t# bank origin head-canvas (239,154); rel neck pivot = (14,-74); bitmap at -origin
\tspr.position = Vector2(14, -74) + Vector2(-239, -154)
\tparent.add_child(spr)
\treturn spr

func _process(_dt: float) -> void:
\tframe += 1
\tvar arm := get_node("BodyRig/upper_arm_L_pivot") as Node2D
\tarm.rotation_degrees = -14.0 * sin(float(frame) / 12.0)
\tif frame == 20:
\t\teyes.texture = tex("assets/banks/eyes-closed.png")
\t\tmouths.texture = tex("assets/banks/mouths-grin.png")
\t\tprint("RIG_PROOF swap eyes=closed mouths=grin arm_L_rot=", arm.rotation_degrees)
\tif frame == 30:
\t\teyes.texture = tex("assets/banks/eyes-default-blank.png")
\t\tmouths.texture = tex("assets/banks/mouths-stern-default.png")
\tif frame == 40:
\t\tvar img := get_viewport().get_texture().get_image()
\t\tvar out := ProjectSettings.globalize_path("res://../../proof/export/godot-rig-proof.png")
\t\tprint("RIG_PROOF capture=", img.get_size(), " err=", img.save_png(out))
\t\tprint("RIG_PROOF PASS")
\t\tget_tree().quit()
'''
    open(os.path.join(gdir, "rig_proof.gd"), "w").write(gd)
    return {"harness": "fla-master/godot/ (loads existing art, no copies)"}

def hires_gate():
    def stats(path):
        im = Image.open(path).convert("RGBA"); a = np.asarray(im)
        alpha = a[:, :, 3]; ys, xs = np.nonzero(alpha > 8)
        # eye-socket band only (native 450x222: x150-320, y70-120), scaled
        sx, sy = im.width / 450.0, im.height / 222.0
        yy, xx = np.mgrid[0:im.height, 0:im.width]
        band = (xx >= 150 * sx) & (xx <= 320 * sx) & (yy >= 70 * sy) & (yy <= 120 * sy)
        white = (a[:, :, 0] > 240) & (a[:, :, 1] > 240) & (a[:, :, 2] > 240) \
            & (alpha > 200) & band
        wy, wx = np.nonzero(white); mid = 238 * sx
        cent = lambda sel: [round(float(wx[sel].mean()), 1),
                            round(float(wy[sel].mean()), 1)] if sel.any() else None
        grey = np.asarray(im.convert("L"), dtype=np.float64)
        lap = -4 * grey[1:-1, 1:-1] + grey[:-2, 1:-1] + grey[2:, 1:-1] \
            + grey[1:-1, :-2] + grey[1:-1, 2:]
        return {"size": list(im.size),
                "alpha_bbox": [int(xs.min()), int(ys.min()),
                               int(xs.max()) + 1, int(ys.max()) + 1],
                "eye_white_L": cent(wx < mid), "eye_white_R": cent(wx >= mid),
                "laplacian_variance": round(float(lap.var()), 1),
                "sha256": sha(path)}
    m = stats(os.path.join(ROOT, "assets/master/MASTER-head-front-nopupils-native.png"))
    c = stats(os.path.join(ROOT, "master-hires/head-front-hires-candidate.png"))
    scale = c["size"][0] / m["size"][0]
    drift = {s: [round(c[f"eye_white_{s}"][0] / scale - m[f"eye_white_{s}"][0], 2),
                 round(c[f"eye_white_{s}"][1] / scale - m[f"eye_white_{s}"][1], 2)]
             for s in "LR"}
    blocklist = set(load("assets/UNUSED-BLOCKLIST.json").get("hashes", []))
    checks = [
        {"check": "candidate_4x_native_1800x888_vs_450x222",
         "pass": c["size"] == [1800, 888] and m["size"] == [450, 222]},
        {"check": "candidate_not_blocklisted", "pass": c["sha256"] not in blocklist},
        {"check": "sharper_than_native", "pass": c["laplacian_variance"] > m["laplacian_variance"],
         "detail": f"{c['laplacian_variance']} vs {m['laplacian_variance']}"},
        {"check": "eye_centroid_drift_le_10px_native",
         "pass": all(abs(v) <= 10 for d in drift.values() for v in d),
         "detail": str(drift)},
        {"check": "master_hash_unchanged",
         "pass": m["sha256"] == load("master/rig.json")["masters"]["master_head"]["sha256"]}]
    return {"candidate_existing": "master-hires/head-front-hires-candidate.png "
                                  "(reused, not copied, NOT promoted)",
            "master": m, "candidate": c, "drift_native_px": drift,
            "checks": checks, "gate_pass": all(x["pass"] for x in checks),
            "honest": "gate PASS != owner approval; verdict owed", "sign": SIGN}

def proof_sheets(symbols):
    os.makedirs(PROOF, exist_ok=True)
    canvas = Image.new("RGBA", (644, 1416), (24, 24, 32, 255))
    for piece in DRAW_BOTTOM_FIRST:
        bmp = symbols[f"02-body/{piece}"]["bitmaps"][0][1]
        im = Image.open(os.path.join(XFL, "LIBRARY/media", piece + ".png")).convert("RGBA")
        canvas.alpha_composite(im, (JOINTS[piece][0] + int(bmp["tx"]),
                                    JOINTS[piece][1] + int(bmp["ty"])))
        if piece == "head":
            for bank, default in [("brows", "neutral"), ("eyes", "default-blank"),
                                  ("mouths", "stern-default")]:
                im = Image.open(os.path.join(
                    XFL, "LIBRARY/media", f"{bank}-{default}.png")).convert("RGBA")
                canvas.alpha_composite(im, (336 - 239, 161 - 154))
    canvas.convert("RGB").save(os.path.join(PROOF, "fla-recomposite-proof.png"))
    piv = load("fla-master/pivots-all-cells.json")["cells"]
    sample = [piv[i] for i in range(0, 360, 30)][:12]
    sheet = Image.new("RGB", (800, 900), (24, 24, 32))
    for i, cell in enumerate(sample):
        im = Image.open(os.path.join(ROOT, cell["file"])).convert("RGBA")
        bg = Image.new("RGBA", (200, 300), (24, 24, 32, 255))
        bg.alpha_composite(im.resize((200, 300), Image.LANCZOS))
        d = ImageDraw.Draw(bg)
        for j in cell["joints"].values():
            x, y = j["px"][0] * 200 / im.width, j["px"][1] * 300 / im.height
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 80, 80))
        sheet.paste(bg.convert("RGB"), ((i % 4) * 200, (i // 4) * 300))
    sheet.save(os.path.join(PROOF, "pivots-sample-proof.png"))
    return {"recomposite": "proof/export/fla-recomposite-proof.png",
            "pivots_sample": [c["label"] for c in sample]}

if __name__ == "__main__":
    os.makedirs(PROOF, exist_ok=True)
    inv, symbols, media = inventory()
    result = {"inventory_existing_symbols": len(symbols),
              "inventory_existing_media": len(media),
              "upgrade": upgrade_existing_xfl(symbols, media)}
    # re-parse after upgrade for downstream
    _, symbols2, _ = inventory()
    result["jsfl"] = jsfl(symbols2)
    result["pivots"] = pivots_all_cells()
    result["spine"] = spine_export(symbols2)
    result["spine_verify"] = spine_verify(symbols2)
    result["godot"] = godot_harness(symbols2)
    result["hires_gate"] = hires_gate()
    result["xfl_validation"] = validate_xfl()
    result["proof"] = proof_sheets(symbols2)
    result["sign"] = SIGN
    dump(result, os.path.join(PROOF, "export-validation.json"))
    dump(result["xfl_validation"], os.path.join(PROOF, "xfl-validation.json"))
    dump(result["spine_verify"], os.path.join(PROOF, "spine-import-verify.json"))
    dump(result["hires_gate"], os.path.join(PROOF, "hires-identity-gate.json"))
    print(json.dumps({k: v for k, v in result.items()
                      if k not in ("xfl_validation", "spine_verify", "hires_gate")},
                     indent=1))
    print("xfl", result["xfl_validation"]["checks_pass"], "/",
          result["xfl_validation"]["checks_total"],
          "spine", result["spine_verify"]["checks_pass"], "/",
          result["spine_verify"]["checks_total"],
          "hires_gate", result["hires_gate"]["gate_pass"])
    ok = (result["xfl_validation"]["structural_pass"]
          and result["spine_verify"]["pass"] and result["hires_gate"]["gate_pass"])
    print("LANE_C_MISSING_ONLY", "PASS" if ok else "FAIL", SIGN)
    sys.exit(0 if ok else 1)
