# Cape Jones Standards and Gates — Read Before Every Build

Date: 2026-12-20. Approval: standards approved by Mars 1/1; this folder landed in the repo 0/1 (parent lands it; verify size and SHA on the main branch after merge before claiming it is saved).

Plain names only. No internal codenames or batch numbers in gate titles. Every builder reads this before every build, every turn. A build that breaks a gate is wrong even if it renders, and is rebuilt from the locked source, not patched on the finished picture.

Machine-readable copy: `gates-20261220.json`. Checker: `check_gates.py` (read-only on source folders; writes `gate-results-20261220.json`). Results are PASS, FAIL or NOT_CHECKED — a gate is never marked PASS without evidence. Folder guide: `README.md`.

## Donor systems we combine (structure and mechanics only, no donor art shipped)

- Frankie symbol library: 509 of 599 symbols decoded — symbol-library structure
- Gumball layered timing: 198-frame dance scene and 105-frame twist scene — timing and spacing
- SpongeBob scene hierarchy: live controls separate from deformer targets; hands and feet parented to limbs
- Charlie layered file: 9-layer structure — layer separation
- Rick Toon Boom rig: 66 elements, 120 pegs — element and peg rig structure
- Tahoma2D, OpenToonz and other free Harmony equivalents — free production tools first

Donor art, names, dialogue and logos never ship. Placeholders are labelled do-not-ship and swapped for original Cape Jones art.

## Rig

### RIG-01 — Use the approved sitting three-quarter rig as the default

- Rule: Default rig is the V6 sitting 3/4 rig (locked neck, cape collar). Do not substitute an older or standing rig for sitting work.
- Why: Approved good: V6 locked as official/default 2026-11-01.
- How checked: V6 folder has official note, manifest, default sitting pose still and idle/lean clips. (automation: auto)
- PASS: All present and named as the official default.
- FAIL: Any missing, or a different rig presented as default.

### RIG-02 — Use the approved front rig for front-facing work

- Rule: Front-facing work uses the v7c front rig, not the sitting rig stretched into a standing pose.
- Why: Approved good: v7c front rig; the sitting rig cannot do a standing dance.
- How checked: Builder names the rig source for the shot; checker confirms front-rig folders exist locally. (automation: partial)
- PASS: Shot log names v7c or a Mars-approved newer front rig as source.
- FAIL: Sitting rig used for standing/front action, or source unnamed.

### RIG-03 — Keep the locked Blender leg placements exactly

- Rule: Blender legs-fixed placements stay locked: hip pivots on sockets with (0,0) offset, leg scale 0.93, rest angles and limb mappings unchanged unless Mars approves a new lock.
- Why: Approved good: Blender legs-fixed locked perfect 2026-11-01.
- How checked: Read the legs-fixed gate result file: check field and both hip pivot offsets. (automation: auto)
- PASS: Check starts with PASS and both pivot offsets are [0,0].
- FAIL: Check missing/failing or pivots moved without a new lock record.

### RIG-04 — Knees and toes point the same way, every frame

- Rule: Knee direction equals toe direction per leg per frame. Only a Mars-named pose may break this.
- Why: Approved good: knee-feet rule locked 2026-11-01 after repeated corrections.
- How checked: Per-shot log knee-feet FAIL count, plus visual spot-check. (automation: auto)
- PASS: FAIL count is 0 in every shot log row.
- FAIL: Any FAIL row, or no log evidence for a moving shot.

### RIG-05 — Elbow joins have zero gap

- Rule: Upper arm, elbow cap and forearm meet with 0 px gap at the elbow in every frame.
- Why: Approved good: elbow connection 0 gap; gaps were a repeated defect.
- How checked: Per-shot log elbow gap column. (automation: auto)
- PASS: Elbow gap is 0.0 in every row.
- FAIL: Any row above 0, or column missing.

### RIG-06 — Chest emblem matches the reference image exactly

- Rule: Draw the chest emblem exactly as in the approved reference image. The emblem is not a diamond. Never invent a new emblem shape.
- Why: Bad failure: a generated clip invented a Batman-style emblem instead of the reference emblem.
- How checked: Manual side-by-side visual compare against the reference image before showing Mars. (automation: manual)
- PASS: Emblem shape matches the reference in every shown frame.
- FAIL: Any invented, diamond or franchise-looking emblem.

### RIG-07 — Use the newest corrected character build, never a superseded one

- Rule: When a corrected build exists (for example the corrected Charlie placement build v3.4), use that one. Superseded builds are marked do-not-use and never reused silently.
- Why: Bad failure: old Charlie v3 was reused after corrected v3.4 existed.
- How checked: Corrected build folder has report, assembly data, layers and clip; builder log names it as source. (automation: partial)
- PASS: Corrected build present and named as source.
- FAIL: Superseded build used, or source version unnamed.

### RIG-08 — Donor rigs give structure and mechanics only, never shipped art

- Rule: Donor systems may be studied for structure, timing, hierarchy and mechanics. No donor art, names, dialogue or logos ship in Cape Jones.
- Why: Approved good: show-building is reference plus transformation into an original character.
- How checked: Asset list for the shot contains only original Cape Jones pieces; donor files stay in reference folders. (automation: manual)
- PASS: Every shipped piece is original; donor material labelled reference-only.
- FAIL: Any donor drawing, name or logo in a shipped frame.

## Movement

### MOV-01 — A clip must actually move, not be a slideshow

- Rule: A clip presented as animation must contain real pose changes. Held stills with camera pans or effects are a slideshow and must be labelled as such.
- Why: Bad failure: a slideshow was presented as a clip.
- How checked: Per-shot log unique poses per second, and a finished video file exists for the claim. (automation: auto)
- PASS: Pose density passes the density gate and a playable video file exists.
- FAIL: Stills-only sequence called a clip, or no video file behind the claim.

### MOV-02 — At least twelve new poses per second, twenty-four for action

- Rule: Minimum 12 unique rig poses per second in normal movement; action beats target 24 unique poses per second.
- Why: Bad failure: effects and pans replaced real movement.
- How checked: Per-shot log unique poses per second, every row. (automation: auto)
- PASS: Every row is 12.0 or higher; action rows also reported against the 24 target.
- FAIL: Any row under 12.0.

### MOV-03 — Effects never replace movement

- Rule: Particles, glows, rings, rim pulses and camera moves go on top of moving poses. Effects on a static character are not animation.
- Why: Bad failure: effects replacing movement.
- How checked: Movement groups per frame read alongside the effects column. (automation: auto)
- PASS: Mean movement groups per frame above 4 while effects are listed as an extra layer.
- FAIL: Effects listed while movement groups are static.

### MOV-04 — Arms snap in front of the torso early, before crossing

- Rule: When an arm chain will cross the torso, the whole chain snaps to the layer above the torso early, before crossing, and holds until the arms are clear. Never snap only at the peak.
- Why: Approved good: Blender arm-snap-early locked perfect; peak-only snap let the torso eat the arms.
- How checked: Snap verify data: snap starts before the old peak frame, snap layer above torso layer, held frames listed. (automation: auto)
- PASS: Snap starts before the old peak frame and snap height is above torso height.
- FAIL: Snap at or after crossing, or arm drawn behind torso while crossing.

### MOV-05 — Approved kick stays the kick standard

- Rule: New kicks are built to the approved full extended front kick master (elbow-fixed). Do not rebuild a weaker kick from scratch.
- Why: Approved good: kick master approved 2026-11-01.
- How checked: Manual compare of new kick frames against the master. (automation: manual)
- PASS: Kick matches master extension and elbow fix.
- FAIL: Shortened, bent-elbow or re-invented kick shown as final.

### MOV-06 — Approved spinning bust stays the spinning standard

- Rule: Spinning bust work follows the final approved spinning bust; do not substitute an earlier spin.
- Why: Approved good: spinning bust final approved.
- How checked: Manual compare against the approved final. (automation: manual)
- PASS: Matches approved final timing and framing.
- FAIL: Earlier or re-invented spin presented as final.

### MOV-07 — Study donor timing, then animate our character

- Rule: Timing may be learned from donor scenes (198-frame dance, 105-frame twist) and re-timed onto Cape Jones poses. Donor frames never ship.
- Why: Approved good: donor timing systems named by Mars 2026-12-20.
- How checked: Shot log states timing source and frame count; frames are original rig poses. (automation: manual)
- PASS: Timing source named, poses original, density passes.
- FAIL: Donor frames shipped, or timing source hidden.

## Layering

### LAY-01 — Cape is two parts: collar moves with shoulders, back stays pinned

- Rule: Cape collar is a separate part moving with shoulders/torso; the back cape is pinned behind. One rigid cape piece is wrong.
- Why: Approved good: cape two-parts rule in the refer-back index.
- How checked: Collar and back are separate named pieces with different parents/motion in rig data. (automation: manual)
- PASS: Two separate cape parts, collar following shoulders.
- FAIL: Single cape piece, or collar floating free of shoulders.

### LAY-02 — Legs stay in front of the back cape from the knees down

- Rule: Shins and boots are visible in front of the back cape, knees-down, in every frame where legs are in shot.
- Why: Bad failure: missing shins and boots hidden under the cape.
- How checked: Per-shot log shin/boot visible column and visible pixel count. (automation: auto)
- PASS: PASS in every row with visible pixels above zero.
- FAIL: Any FAIL row or zero visible shin/boot pixels.

### LAY-03 — Remove layers, never erase finished pictures

- Rule: Piece changes remove/omit the piece layer in the builder and re-render. Never erase, inpaint or alpha-out part of a finished image unless Mars explicitly says so.
- Why: Approved good: layer-removal rule; the erased clean job was superseded and must not be used.
- How checked: Builder code/log shows layer omitted and re-rendered; no erase step. (automation: manual)
- PASS: Re-render from source with the layer off.
- FAIL: Finished image erased or patched.

### LAY-04 — Never square-crop the character

- Rule: No square crop cutting limbs, cape or boots. Frame keeps the whole character unless Mars asks for a close-up.
- Why: Bad failure class: cropped feet/cape in earlier proofs; no square crop is a standing standard.
- How checked: Shown still/contact sheet dimensions are not a content-cutting square; visual check. (automation: partial)
- PASS: Shown still is not a content-cutting square crop.
- FAIL: Square crop cutting body, cape or boots.

### LAY-05 — Hands and feet stay parented to their limbs

- Rule: Hands attach at the wrist to the forearm end, feet to the shin/ankle. Live controls stay separate from deformer targets. Nothing floats.
- Why: Approved good: donor hierarchy lesson — live vs deformer targets, hands/feet parenting.
- How checked: Rig parents list and visual check at extremes of motion. (automation: manual)
- PASS: Hands/feet follow limbs with no detachment in any frame.
- FAIL: Floating or detached hand/foot in any shown frame.

### LAY-06 — Layer order is named and checked per shot

- Rule: Every shot states its layer order (back cape, legs, torso, collar, snapped arms, head) and the render follows it.
- Why: Approved good: arm snap and cape rules only work with a named stack.
- How checked: Shot log or builder lists the stack; spot-check frames. (automation: manual)
- PASS: Stack named and frames match it.
- FAIL: Unnamed stack or frames contradict it.

## Honesty and labelling

### HON-01 — Label schematic, proof and real render honestly

- Rule: Every shown image/clip says what it is: schematic, proof, test still, contact sheet, or real render. A schematic is never called a render.
- Why: Approved good: honest labelling rule 2026-11-01.
- How checked: Caption/filename carries the honest label; this folder's test still has a label note. (automation: partial)
- PASS: Label present and true to how it was made.
- FAIL: Unlabelled, or label upgraded (proof called final).

### HON-02 — Donor placeholders are marked do-not-ship

- Rule: Any donor placeholder is labelled placeholder, do-not-ship, in filename and caption, and swapped for original art before release.
- Why: Approved good: donor placeholder do-not-ship standard.
- How checked: Filename/caption scan of the delivery folder. (automation: manual)
- PASS: Placeholders labelled and absent from shipped frames.
- FAIL: Unlabelled donor piece in a shown or shipped frame.

### HON-03 — Done means verified, nothing else

- Rule: Done is used only for a step personally completed and verified by a tool result, file or repo check in that turn. Started, running, waiting and received-not-verified are said as those words.
- Why: Approved good: done-language rule 2026-11-01.
- How checked: Report text audited against evidence files. (automation: manual)
- PASS: Every done claim points at evidence.
- FAIL: Done claimed for delegated, planned or unchecked work.

### HON-04 — Reports are short and in plain words

- Rule: Chat reports use Done / Next / Need-from-you, plain names, no internal codenames or batch numbers in titles, no verbatim worker dumps.
- Why: Approved good: clean-reply rule; Mars asked what codenames meant 2026-12-06.
- How checked: Read the report before sending. (automation: manual)
- PASS: Plain words, one job at a time, counts only when decision-changing.
- FAIL: Codename titles or long echoed reports.

### HON-05 — Known mistakes are written down where builders will see them

- Rule: Every known mistake (slideshow-as-clip, missing shins, invented emblem, superseded build reuse) has a plainly named note where builders will find it.
- Why: Bad failure: mistakes repeated because the notes were not findable.
- How checked: Search the showcase folder for a plainly named mistake note. (automation: auto)
- PASS: Mistake note found by name search.
- FAIL: No findable mistake note.

### HON-06 — Stick to the reference image, do not invent details

- Rule: Drawing and generation follow the approved reference image exactly for emblem, costume and proportions. New details are Mars's call.
- Why: Bad failure: invented emblem in a generated clip.
- How checked: Side-by-side compare before showing. (automation: manual)
- PASS: Matches reference; changes flagged for Mars first.
- FAIL: Invented detail shown as if approved.

## Files and repo

### FIL-01 — Every version is a checkpoint with a new dated name

- Rule: Never overwrite a version Mars has seen. Each new version gets a new dated, versioned filename; logs append, never rewrite.
- Why: Approved good: checkpoint and version-lock rules.
- How checked: Delivery folder shows dated versioned names, no same-name overwrite. (automation: partial)
- PASS: New dated filename for the new version.
- FAIL: Shown version overwritten under the same name.

### FIL-02 — Work is pushed and verified in the repo before disc cleanup

- Rule: A file counts as saved only when present on the repo main branch after merge, verified by size and SHA match. Only then may the disc copy be cleaned. Never delete our work, sole copies or checkpoints.
- Why: Approved good: push-then-clean rule. Bad failure: disc filled while work sat unpushed.
- How checked: Repo check by size and SHA on main. Parent lands this folder, so this run does not check it. (automation: manual)
- PASS: Size and SHA verified on main after merge.
- FAIL: Cleanup or done claim based on a local commit, push receipt or open pull request.

### FIL-03 — Nothing important lives only in temporary storage

- Rule: Builds, logs and frames are written to the workspace/repo path, never only to temporary or scratch storage that a reboot or quota event can wipe.
- Why: Bad failure: quota and temporary-storage losses wiped work.
- How checked: Key outputs exist in the workspace folder; scratch-only video is flagged. (automation: auto)
- PASS: Key outputs in workspace; no sole copy in scratch/temporary storage.
- FAIL: Sole copy in temporary or scratch storage.

### FIL-04 — A finished clip claim needs a finished video file

- Rule: If a report says a clip/episode video exists, the playable video file must be in the named folder, not only segments, logs or a contact sheet.
- Why: Bad failure: contact sheet and log survived while the full video did not.
- How checked: List video files in the high-density folder outside scratch. (automation: auto)
- PASS: Full video file present outside scratch.
- FAIL: Only a scratch segment, log or contact sheet behind the claim.

### FIL-05 — Everything is named so any agent can find and use it

- Rule: Plain-English titles, a README in the standards folder, and an entry at the top of the refer-back index pointing to the standards, the machine-readable gates and the checker.
- Why: Mars instruction 2026-12-20: label and name everything, high production studio standard.
- How checked: README, standards doc, gates data, checker script and index-addition note exist in this folder. (automation: auto)
- PASS: All present with plain names.
- FAIL: Missing README/index entry or codename-only names.

### FIL-06 — Originals are untouched by checks

- Rule: Gate checks are read-only on source folders: no deletions, edits or overwrites of originals. Results go in the standards folder.
- Why: Approved good: checkpoint rule; checks must never destroy evidence.
- How checked: Checker writes only inside the standards folder. (automation: auto)
- PASS: Source folders unchanged by the check run.
- FAIL: Checker modified or deleted a source file.

## Show and workflow

### SHO-01 — Clean episode shots are complete, thirty of thirty

- Rule: The clean Sunset Punch shots CJ01 to CJ30 are complete as a set: 30 clean shot files, no missing number.
- Why: Approved good: clean shots CJ01-30 approved 30/30.
- How checked: Count clean shot files in the clean episode finals folder. (automation: auto)
- PASS: 30 of 30 present.
- FAIL: Any shot missing, or a duplicate in place of another.

### SHO-02 — Check the standards before every build

- Rule: Before building, read the refer-back index top entry and these standards, and state which rig, timing source and layer stack the shot uses.
- Why: Mars instruction 2026-12-20: read before every build, every turn.
- How checked: Build log names rig, timing source and stack. (automation: manual)
- PASS: All three named before render.
- FAIL: Build started with no standards check recorded.

### SHO-03 — Combine donor systems, ship only original work

- Rule: Combine the best donor systems as mechanics, transformed into original Cape Jones characters, art and dialogue.
- Why: Approved good: show-building method, reference plus transformation.
- How checked: Asset and dialogue audit of shipped frames. (automation: manual)
- PASS: Mechanics borrowed; art, names and dialogue original.
- FAIL: Donor character, name, dialogue or logo shipped.

### SHO-04 — Free tools first for Harmony-style work

- Rule: Tahoma2D, OpenToonz, Blender and other free equivalents are wired first; no paid run or purchase without Mars approving that specific spend.
- Why: Approved good: free-way-around and GPU-first rules.
- How checked: Tool log names the free tool used. (automation: manual)
- PASS: Free tool used, or Mars-approved spend recorded.
- FAIL: Paid spend without approval, or roadblock with no free route tried.

### SHO-05 — Do not waste effort panning across sheets

- Rule: Contact sheets are for checking, not slow sheet-pan videos. Show the shot, the clip, or a labelled still.
- Why: Bad failure: token waste on sheet-pans.
- How checked: Delivery list contains shots, clips or labelled stills, no sheet-pan video. (automation: manual)
- PASS: No sheet-pan presented as work.
- FAIL: Sheet-pan video presented as a deliverable.

### SHO-06 — Unfinished lists carry counts and percentages

- Rule: Any list of what is not done gives the item, percentage done, and the count behind it.
- Why: Approved good: percentage rule 2026-10-25.
- How checked: Read the report. (automation: manual)
- PASS: Percentages with counts on unfinished lists.
- FAIL: Bare not-done list with no percentage.

### SHO-07 — Western-heart animation work is findable locally

- Rule: Western-heart animation work is present and findable in the workspace so it can be checked and landed, not lost between folders.
- Why: Bad failure class: work lost between folders and quota events.
- How checked: Find the western-heart animation folder locally and count its files. (automation: auto)
- PASS: Folder found with files counted.
- FAIL: Folder not found locally.


## Locked perfect mouth gate — added 2026-12-20 11:20 CST, Mars approved PERFECT

**Clean Mouth Substitution — inner art only, transparent, never black outline, crop, oval, or skin patch.**

Mars, 2026-12-20 11:20 CST: the mouth is PERFECT now. Save that as the way to do it so agents never regress and never do it wrong. This is the new way to make a perfect rig first time.

- Perfect reference: **Cape Jones Applied Dance v1 v2 clean mouth** (`apply-donor-to-rigs-20261220/cape-jones-applied-donor-systems-test-20261220.mp4` and its contact sheet/frames).
- Rule: mouth substitution pieces are the **inner mouth art only**, on a **transparent** background, placed at the mouth position at native scale. The head/face art underneath stays whole.
- NEVER: black outline box/ring around the mouth, square/rectangular/oval crop of the mouth, skin-coloured patch covering the old mouth, erased/inpainted face area, or a mouth piece with baked-in skin/background.
- Why: earlier versions regressed with outline/crop/oval/skin-patch mouths that read as a pasted sticker; the clean inner-art-only transparent substitution is Mars-approved perfect.
- How checked: inspect mouth piece PNG alpha (transparent outside inner art, no opaque rectangle/oval), zoomed still of face, and clip frames; any outline/crop/oval/skin patch = FAIL, rebuild from inner art only.
- PASS: inner art only, transparent, no outline/crop/oval/skin patch, matches Applied Dance v1 v2 clean mouth reference. FAIL: any of those artefacts present.


## RIG-10 — Donor/tool additions never break approved placement (Mars 2026-12-20 12:58 CST, locked)
Adding donor systems or a new tool (Tahoma/OpenToonz/Harmony/Blender/GP overlay) attaches ON TOP of approved perfected rig placement: exact approved pieces, pivots, peg/layer order, mouth (RIG-09) and blink placement imported from approved builders. No guessed centres/pivots, no whole-limb substitution for split v7c pieces, no random throwing together. Improving must not break or regress old working; compare render vs approved reference frame before showing.
Checked: Builder imports approved pose/pivot constants; column/layer order equals peg template; frame diff vs approved v4; mouth alpha/zoom audit; GP overlay pivots match approved joints.
Pass: Approved placement unchanged, donor/tool layer only adds xsheet/levels/timing/structure. Fail: Any guessed placement, broken peg order, oval/outline mouth, extra eyes, or regressed approved pose.
