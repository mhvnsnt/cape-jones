// Cape Jones FLA master builder (Adobe Animate JSFL) — completed Lane C Dec 25.
// Reuses the EXISTING master: media in cape-jones-master/LIBRARY/media,
// permanent pivots = measured joint_fig, banks eyes37/mouths144/brows16
// (frame 0 eyes=default-blank all-white NO pupils, mouths=stern-default,
// brows=neutral), nested CharacterRoot>BodyRig/HeadRoot>FaceMask>swaps.
// Run in Animate: Commands > Run Command > this file (beside the XFL folder).
// — Muse Cape (complete rig lane C)
var DATA = {"joints": {"cape": [322, 235], "torso": [322, 640], "pelvis": [322, 640], "head": [322, 235], "upper_arm_L": [140, 340], "forearm_hand_L": [125, 525], "upper_arm_R": [505, 340], "forearm_hand_R": [520, 525], "thigh_L": [250, 730], "shin_boot_L": [240, 1000], "thigh_R": [400, 730], "shin_boot_R": [410, 1000]}, "eyes": ["default-blank", "pupils-center", "pupils-audience", "look-left", "look-down", "look-up", "angry", "closed", "sideeye", "smug-sideeye", "deadpan", "determined", "focused", "half-lid", "happy-arc", "heavy-lid", "intrigued", "look-down-left", "look-down-right", "look-right", "look-up-left", "look-up-right", "pupils-down", "pupils-left", "pupils-right", "pupils-up", "questioning", "sad-droop", "sideeye-right", "squint", "straining", "suspicious-narrow", "tired", "wide-fear", "wide-surprised", "wink-left", "wink-right"], "mouths": ["stern-default", "open", "shout", "smile", "teeth", "halfsmile", "viseme-ee", "viseme-eh", "viseme-ah", "viseme-oh", "viseme-oo", "viseme-mbp", "viseme-fv", "viseme-l", "viseme-sz", "viseme-th", "viseme-r", "viseme-w", "viseme-gk", "stern-drawn", "open-drawn", "shout-drawn", "grin", "frown", "laugh", "worried", "snarl", "surprised", "determined", "smirk", "yawn", "whisper", "bite-lip", "chew", "contempt", "determined-open", "frown-deep", "grimace", "grin-small", "grin-wide", "halfsmile-left", "halfsmile-right", "laugh-small", "laugh-wide", "open-small", "open-wide", "pout", "puff-cheeks", "shout-wide", "smile-small", "smile-wide", "smirk-left", "smirk-right", "snarl-wide", "stern-soft", "stern-tight", "surprised-small", "surprised-wide", "talk-1", "talk-2", "talk-3", "talk-4", "talk-5", "talk-6", "teeth-clench", "teeth-grit", "tongue-out", "viseme-ah-small", "viseme-ah-wide", "viseme-ee-small", "viseme-ee-wide", "viseme-eh-small", "viseme-eh-wide", "viseme-fv-bite", "viseme-fv-small", "viseme-gk-open", "viseme-gk-small", "viseme-l-curl", "viseme-l-small", "viseme-mbp-small", "viseme-mbp-tight", "viseme-oh-small", "viseme-oh-wide", "viseme-oo-small", "viseme-oo-wide", "viseme-r-growl", "viseme-r-small", "viseme-sz-clench", "viseme-sz-small", "viseme-th-bite", "viseme-th-small", "viseme-w-pucker", "viseme-w-small", "whisper-small", "worried-open", "yawn-wide", "angry-clench", "angry-open", "awkward-grin", "battle-cry", "blow", "breath-in", "breath-out", "charge-shout", "confused-mouth", "cry-open", "determined-grin", "determined-shout", "dizzy-mouth", "drink-mouth", "eat-mouth", "effort-grit", "effort-shout", "evil-grin", "gasp", "hero-grin", "hit-reaction", "hmm", "impact-grimace", "knocked-out-mouth", "laugh-tears", "nervous-grin", "no-stern", "oh-no", "pain-grit", "pain-open", "proud-smile", "question-mouth", "relieved-smile", "sad-open", "sad-tremble", "sigh", "sing-open", "sing-wide", "sleepy-mouth", "smug-grin", "spit-mouth", "taunt-grin", "taunt-open", "thinking-mouth", "uh-oh", "war-shout", "whistle", "yeah-grin"], "brows": ["neutral", "angry", "confused-asym", "contempt", "determined", "fear", "focused", "furrowed", "questioning-one", "raised", "relaxed", "sad", "smug", "stern", "surprised", "worried"], "cape": ["cape-01", "cape-02", "cape-03", "cape-04", "cape-05", "cape-06", "cape-07", "cape-08", "cape-09", "cape-10", "cape-11", "cape-12"], "body": {"cape": {"tx": -316.0, "ty": -22.0}, "torso": {"tx": -265.0, "ty": -433.0}, "pelvis": {"tx": -277.0, "ty": -13.0}, "head": {"tx": -225.0, "ty": -228.0}, "upper_arm_L": {"tx": -66.0, "ty": -70.0}, "forearm_hand_L": {"tx": -96.0, "ty": -52.0}, "upper_arm_R": {"tx": -176.0, "ty": -70.0}, "forearm_hand_R": {"tx": -191.0, "ty": -52.0}, "thigh_L": {"tx": -235.0, "ty": -62.0}, "shin_boot_L": {"tx": -233.0, "ty": -53.0}, "thigh_R": {"tx": -71.0, "ty": -62.0}, "shin_boot_R": {"tx": -69.0, "ty": -53.0}}};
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

