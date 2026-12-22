# PIVOT-GRID STANDARD — Dec 22, 2026 (all cast, every rig, always)

Owner law: permanent anatomical joints/pivots so limbs never float away; per character how they go together; everything fitted and measured — scale, exact placement on grid, units, height/depth, horizontal/vertical/diagonal. Nothing guessed; where a value is derived rather than anatomy-measured it is LABELLED derived in the JSON, never passed off as measured.

## 1. Measurement system
- **Grid origin:** ground centre under figure. **Units:** 1000 units = alpha figure height (Cape front: 1400px, so 1 unit = 1.4px). x right, y up. Grid coords survive any canvas/resolution change; px coords are per-source-canvas.
- **Scale reference:** character alpha height = 1000 units. Width/depth recorded per direction (alpha width px + ratio vs front).
- **Pivot table schema** (`pivots/<character>-pivots.json`): per direction -> joints {px, grid_units, method}, bones {length_px, length_units, dx, dy, angle_from_vertical}, pieces list; plus joint_overlap_caps and rotation_limits.
- **FK rule (no floating):** child piece pivot target = parent pivot + R(parent angle) x (child joint rest - parent pivot rest); child angle = parent + own. A limb piece NEVER translates independently of its parent joint.
- **Cap rule:** every joint piece must overlap parent piece by >=20px at rotation extremes; cap measurements below. Where cap = 0 (elbows), redraw/generated cap piece is OWED before animation use.
- **Rotation limits (deg):** shoulder ±170, elbow -150..10, wrist ±90, hip ±120, knee -10..150, ankle ±60, neck ±45, waist ±40.

## 2. Cape Jones — front joints (measured: piece offsets template-matched diff 0.0, joints anatomical, visually checked)
| Joint | px (644x1416) | grid units |
|---|---|---|
| neck | [322, 235] | [0.0, 837.9] |
| waist | [322, 640] | [0.0, 548.6] |
| shoulder_L | [140, 340] | [-130.0, 762.9] |
| shoulder_R | [505, 340] | [130.7, 762.9] |
| elbow_L | [125, 525] | [-140.7, 630.7] |
| elbow_R | [520, 525] | [141.4, 630.7] |
| wrist_L | [125, 775] | [-140.7, 452.1] |
| wrist_R | [525, 775] | [145.0, 452.1] |
| hip_L | [250, 730] | [-51.4, 484.3] |
| hip_R | [400, 730] | [55.7, 484.3] |
| knee_L | [240, 1000] | [-58.6, 291.4] |
| knee_R | [410, 1000] | [62.9, 291.4] |
| ankle_L | [220, 1315] | [-72.9, 66.4] |
| ankle_R | [430, 1315] | [77.1, 66.4] |
| cape_attach_L | [180, 300] | [102.1, 791.4] |
| cape_attach_R | [465, 300] | [102.1, 791.4] |

### Bones (front)
| Bone | length px | length units | dx | dy | angle from vertical |
|---|---|---|---|---|---|
| neck->waist | 405.0 | 289.3 | 0 | 405 | 0.0 |
| shoulder_L->elbow_L | 185.6 | 132.6 | -15 | 185 | -4.6 |
| elbow_L->wrist_L | 250.0 | 178.6 | 0 | 250 | 0.0 |
| shoulder_R->elbow_R | 185.6 | 132.6 | 15 | 185 | 4.6 |
| elbow_R->wrist_R | 250.0 | 178.6 | 5 | 250 | 1.1 |
| hip_L->knee_L | 270.2 | 193.0 | -10 | 270 | -2.1 |
| knee_L->ankle_L | 315.6 | 225.5 | -20 | 315 | -3.6 |
| hip_R->knee_R | 270.2 | 193.0 | 10 | 270 | 2.1 |
| knee_R->ankle_R | 315.6 | 225.5 | 20 | 315 | 3.6 |
| shoulder_L->shoulder_R | 365.0 | 260.7 | 365 | 0 | 90.0 |
| hip_L->hip_R | 150.0 | 107.1 | 150 | 0 | 90.0 |
| waist->hip_L | 115.3 | 82.3 | -72 | 90 | -38.7 |
| waist->hip_R | 119.1 | 85.1 | 78 | 90 | 40.9 |

### Directions (x scaled by MEASURED alpha width; y = anatomical bands — labelled derived in JSON)
| Direction | figure px | alpha width | ratio vs front | pieces |
|---|---|---|---|---|
| front | [644, 1416] | 628 | 1.0 | 12 |
| 3q-front-right | [564, 1416] | 548 | 0.873 | 12 |
| side-right | [363, 1416] | 347 | 0.553 | 8 |
| 3q-back-right | [583, 1416] | 567 | 0.903 | 12 |
| back | [579, 1416] | 563 | 0.896 | 12 |
| 3q-back-left | [583, 1416] | 567 | 0.903 | 12 |
| side-left | [363, 1416] | 347 | 0.553 | 8 |
| 3q-front-left | [564, 1416] | 548 | 0.873 | 12 |

### Joint overlap caps (front, masked pieces)
| Joint | cap above pivot px | left | right |
|---|---|---|---|
| shoulder_L | 55 | 62 | 51 |
| shoulder_R | 55 | 51 | 77 |
| elbow_L | 0 | 75 | 66 |
| elbow_R | 0 | 66 | 82 |
| hip_L | 22 | 62 | 73 |
| hip_R | 22 | 67 | 75 |
| knee_L | 19 | 147 | 71 |
| knee_R | 19 | 65 | 136 |

**FK validation** (`proof/pivot-fk-validation.png` local, visually checked): rest / arm raise / elbow bend / leg swing+kick with child-follows-parent chain. HONEST FINDING: chain attachment is correct (no floating pivots), but current front pieces are slice-masked, not limb-isolated — rotating exposes torso/cape slice chunks inside limb pieces. Limb-isolated redraw/generated pieces with joint caps are OWED (elbows cap-above = 0px first). Default head used is no-pupils.

## 3. Cast template tables (front)
Front level cell bbox measured from verdict sheets; joints = Cape proportions scaled to measured bbox, LABELLED template-derived in each JSON. Piece packs are not local, so anatomy-measured pivots per direction are OWED for every cast member — do not animate cast from template values as if measured.
| Character | measured bbox in cell | figure w x h px | status |
|---|---|---|---|
| brotherman | [8, 0, 295, 483] | [287, 483] | template-derived, re-measure owed |
| afrobeatz | [0, 0, 259, 407] | [259, 407] | template-derived, re-measure owed |
| sable | [8, 4, 239, 451] | [231, 447] | template-derived, re-measure owed |
| velvet | [8, 4, 247, 468] | [239, 464] | template-derived, re-measure owed |
| roxie | [8, 4, 255, 469] | [247, 465] | template-derived, re-measure owed |
| pantera | [0, 0, 259, 407] | [259, 407] | template-derived, re-measure owed |
| jerome | [0, 0, 259, 407] | [259, 407] | template-derived, re-measure owed |

Gaps per character are named in each `<character>-pivots.json` (7 directions + pitch rows, caps, Sable/Roxie default outfit).

## 4. Build / regenerate
`python3 build_pivots.py` regenerates all pivot JSONs + FK proof from source pieces. Any new character/direction/cell MUST ship a pivots.json entry under this schema before it is called rigged.
