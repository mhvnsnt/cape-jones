# House continuity + cut angles — Pensive Window (boss, 2026-12-18 22:46 CST)

Boss ruling: `concepts/house-stage-concept-v1.webp` is approved as room/house
concept, as the LATER, more-improved version of the SAME house already in the
repo — not a different house. Continuity holds. The cut is built from the
exact angles the video needs (beat sheet + camera code), never guessed or
thrown together. Concept-quality gate (`GATE-CONCEPT-QUALITY.md`) is the floor.

## 1. Every existing room/house/setting source found

| # | Source | What it locks |
|---|--------|---------------|
| A | `cape-jones-rig/canonical-room-20261101.jpg` + `canonical-room-20261101/CANONICAL-ROOM-20261101.md` | CANONICAL interior. Two-wall corner, purple/pink walls, darker ceiling, pink-purple floor. Pink neon tube both walls. Left wall: "PET OM UP" poster, blue mask, pink creature poster, CRT TV + rabbit ears on wood stand (VCR, boxes). Thin floor lamp in corner. Right wall: wood 4-pane window (sunset), small round blue side table + cup, large pink wingback (wood scroll arms/feet) right beside window, Jones steepled in it. Pink coffee table foreground. Chair 48% of room height; seated figure 0.826x chair height; seated scale 2.8x locked. |
| B | `docs/environments/HOUSE-DESIGN.md` | House bible. Exterior: single-story 80s ranch, beige siding, brown shingle roof, patchy lawn, one sad bush, crooked mailbox, cracked driveway, no car, quiet suburb near beach. Interior living room: couch facing TV, coffee table + mug, recliner corner, off-white walls, crooked Nosferatu poster, LED strips behind TV/ceiling cove (purple-pulse), worn leather recliner. Kitchen/bedroom/bathroom/ghost-cave basement behind bookshelf. |
| C | `tools/sets.py` plates + proof `r1-sets-first-pass.png`, `r3-room-wide-seat-contact-f300.png`, `r5-room-upgrade-velvet-bangs-f240.png` | Built interior plate (3840x2160 world): canonical room at night — purple-pink walls, pink neon, wood 4-pane window left-of-chair (window 1330,560–2150,1230; chair_cx 2720; floor_y 1480; seat_top 1400), pink wingback, blue side table + mug, floor lamp, poster, plant, oval rug, party light spots. R5 upgrade: wallpaper stripe, crown moulding, baseboard, floorboards, tufting, lamp glow, outlet/switch. |
| D | `tools/sets.py` exterior + proof `r5-house-exterior-upgrade-f12.png`, `r2-window-silhouettes-f130.png` | Built exterior plate: ranch front, beige lap siding, brown shingles, door center (1408, half-moon light, porch light), dark 4-pane window left, ONE lit pink window right (EXT window 2180,1000–2800,1430) with 2 full + 1 partial dancer silhouettes, mailbox, bush, walkway, cracked driveway, palms, moon. Window glow/silhouette color APPROVED by boss (`APPROVED-FLOOR.json`, mean RGB 196.8/120.5/181.1 — floor only rises). |
| E | `concepts/house-stage-concept-v1.webp` (NEW, approved 22:46) | Later/improved party version, 3 panels: ROOM WIDE (navy walls, wood floor, purple sofa + coffee table left, tall window w/ pink shade center-left, pink wingback center, raised stage platform + purple pool + pink neon edge right, disco ball, bunting, record player/speakers, doorway to hall, geometric rug, posters); WINDOW SIDE (window + pink shade left, chair right of window, side table + pink orb lamp, Cape Jones poster); STAGE SIDE (stage pool, disco ball, Party Night poster, record player, doorway). |
| F | `3d-assets/living_room_layout.json` + `living_room.blend`, `stages/cape-house/living-room.glb` | 3D layout contract (7x6m): doorway back-left, TV stand back wall, pink recliner at right window wall angled -45deg (stays empty, light-flicker gag), coffee table, round rug, blue sofa left wall, floor lamp back-right, bookcase, side table + mug. Layout reference only; cold open is 2D (SCENE.md: no 3D file loaded). |
| G | `production/nightlife/proof/frame1-curtains-jones.png`, `frame3-dancers.png` | "THE VELVET MOON" club — separate location (curtains, stage spots), NOT the house. Chowder texture proof only; do not merge into house continuity. |
| H | `SCENE.md` beat sheet + `tools/render_cold_open.py` camera code | The cut itself: 30s, 24fps, 720 frames, 9 beats (below). Camera moves/zooms are measured in code — the angle list is taken from these, not invented. Boards/plates folders are empty (.gitkeep only); proof frames r1–r5 are the board-equivalent frames. |

## 2. Continuity map — same house, later version

### Stays the same (never changes between versions)
- Pink wingback chair right beside the window; Jones steeples in it; chair is
  against the wall beside the window so he is NOT visible from outside.
- 4-pane window, the one lit pink window at night; silhouettes on pink shade.
- Pink/purple party light family (neon tube -> pink shade/party spots/disco).
- Side table by the chair with a cup/mug on it. Floor lamp. Poster(s) on wall.
  Rug under/near chair. Plant. Coffee table.
- Exterior never changes: boring 80s ranch (B/D). Nothing outside says party.

### What house-stage v1 improves/adds (the "more stuff, more improved" layer)
- Painted detail level (gate floor): real shadows, wood floor, fabric shading.
- Party dressing: raised stage platform w/ purple pool + pink neon edge,
  disco ball, bunting/string lights, record player + speakers, sofa upgraded,
  geometric rug, orb lamp, doorway/hall visible.
- Read: same living room after he fixed it up / party night, later in show.

### Conflicts — named, with the ruling each build must follow
1. WALL COLOR: canonical/sets = purple-pink walls; v1 = dark navy.
   Ruling: navy is the later repaint (party version). Canonical purple-pink
   remains the earlier/default room. A cut uses ONE version start to finish —
   Pensive Window cut = canonical layout; v1 dressing may be layered only
   where it does not move furniture/window (see angle list).
2. WINDOW VIEW: canonical = sunset; sets night = stars/moon/rooftops;
   v1 = city skyline. Ruling: ranch suburb wins — skyline is WRONG for this
   house, do not use v1 window view in the cut; night sky/rooftops (C/D) or
   pink shade only. Exterior approved glow unchanged.
3. LAYOUT REVERSED: canonical/sets = TV left, window center, chair right;
   v1 room-wide = sofa left, window center-left, chair center, stage right,
   TV gone. Ruling: canonical layout is truth for the cut (chair right of
   window, dancers between window and chair). V1 stage = party platform added
   where open floor/TV side was — it must not replace the chair/window axis.
   If stage is used, dancers dance on/around it AND toward chair per beats.
4. CHAIR: canonical = pink wingback, WOOD SCROLL arms/feet, button tufting;
   v1 = plain pink wingback, wood legs, no scroll arms. Ruling: scroll arms
   stay (measured canonical chair). V1 chair is quality reference, not design.
5. MISSING IN V1: CRT TV/stand, neon tubes, blue side table (v1: dark cube +
   orb), "PET OM UP"/mask/Nosferatu posters (v1: Cape Jones/Party Night
   posters). Ruling: keep canonical props in cut; v1 posters are later
   additions, may hang alongside, never silently replace canonical wall.
6. HOUSE-DESIGN vs canonical: bible says off-white walls/worn leather
   recliner/couch-facing-TV; canonical picture (owner's own, later, marked
   CANONICAL "do not guess another room") wins for the living room.
7. 3D layout (F) chair angled at right window wall vs 2D chair flat beside
   window: 2D cut follows canonical/sets; 3D is separate lane reference.

## 3. Cut angle list — exact shots the video needs

From SCENE.md beat sheet (720f/24fps) + render_cold_open.py cameras
(ext_camera / int_camera, world 3840x2160). Each angle: coverage today + gap.

| # | Frames | Angle/framing (exact) | Covered by | Gap / build needed |
|---|--------|----------------------|------------|--------------------|
| 1 | 0–95 | EXT wide night, ranch front, slow push zoom 1.0->1.35 toward house center-right, one pink window lit | D exterior plate (r5) | Repaint exterior plate at v1 painted quality; layout/glow locked, do not redesign |
| 2 | 96–191 | EXT window push zoom 1.35->6.4 to lit window center; 2 full silhouettes + 3rd partial at right edge, no Jones | D ext window + APPROVED-FLOOR glow | Silhouette shapes must be new locked rigs (Velvet/Roxie/Sable), same poses as inside; shade/glow color floor holds |
| 3 | 192–263 | Through-window dissolve to INT wide reverse: room wide, chair right of window, Jones in chair, 3 dancers in color; int cam zoom 1.45->1.12 | C interior plate; E room-wide is quality/dressing reference ONLY (layout conflicts 1–5) | NEW painted INT wide plate: canonical layout + v1 detail/dressing, layered (back wall/window/chair/stage floor/foreground) for occlusion |
| 4 | 264–407 | INT push-in to medium close-up on Jones (zoom 1.12->3.0, head center), steeple held, dancers circle/dance toward him, one leans in | C plate crop + chair; E window-side panel is nearest painted angle | Painted chair/window-side plate at MCU crop quality (no soft upscale); dancer foreground layer for lean-in occlusion |
| 5 | 408–455 | INSERT eye close-up, both eyes, twitch x2, slow creep +12% | Rig head trace (existing) | No house plate needed; gate = likeness/ink only |
| 6 | 456–491 | INT medium (zoom ~1.42, center 2600,1290): scratch, dancers freeze + look at him, lights stop | C plate crop | Same new INT plate as #3, wider crop; frozen party-light state |
| 7 | 492–527 | INT medium held, silence, one blink | Same as #6 | None beyond #6 |
| 8 | 528–575 | INT medium, music back, dancers resume | Same as #6 | None beyond #6 |
| 9 | 576–719 | Pull back: INT zoom 1.58->1.0 to wide, through window (silhouettes return), EXT zoom 6.4->1.0 to house, fade black | Reverse of #3/#2/#1 plates | Plates must hold at both ends of zoom (painted at 3840 world, no detail pop) |

Angles NOT in this cut (do not build for it): stage-side hero angle,
sofa/coffee-table angle, kitchen/bedroom/bathroom/ghost cave, Velvet Moon
club, any 3D angle. E stage-side panel = future party-scene reference only.

## 4. Build order (no guessing, no slop)
1. Painted EXT plate from D layout (angle 1–2, 9) — glow floor locked.
2. Painted INT wide plate, canonical layout + v1 dressing (angle 3, 6–9),
   split layers: back wall / window+shade / chair / stage-floor / foreground.
3. Painted window-side/MCU plate (angle 4) matching INT wide light/shadow.
4. Composite locked rigs; gate-check every angle against
   GATE-CONCEPT-QUALITY.md + conflicts 1–7 above before showing boss.
