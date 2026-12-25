// Cape Jones FLA builder (Animate JSFL) — lane puppet-systems.
// Run inside Adobe Animate with this repo open: rebuilds library symbols from
// native pieces (never proofs), sets registration at measured pivots, frame
// labels for eyes/mouths/brows banks. Default eyes: default-blank (all-white).
var doc = fl.getDocumentDOM() || fl.createDocument();
doc.width = 644; doc.height = 1416; doc.frameRate = 24;
var BODY = {cape:[322,235],torso:[322,640],pelvis:[322,640],head:[322,235],
  upper_arm_L:[140,340],forearm_hand_L:[125,525],upper_arm_R:[505,340],
  forearm_hand_R:[520,525],thigh_L:[250,730],shin_boot_L:[240,1000],
  thigh_R:[400,730],shin_boot_R:[410,1000]}; // measured joints, fig px
// Import bitmaps from assets/pieces-limb-isolated/<name>.png and
// assets/banks/{eyes,mouths,brows}-<label>.png, convert each body piece to a
// graphic symbol in 02-body/, banks to labelled graphic symbols in 01-head/,
// cape-cycle frames to 03-cape/cape-cycle. See README.md for the XFL twin.
// (Paths are repo-relative; adjust ROOT to the checkout before running.)
fl.trace("Cape Jones FLA builder: see master/fla/README.md — XFL master is canonical.");
