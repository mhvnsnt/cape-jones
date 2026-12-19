# Pantera show rig — dev log (verbatim)

Marq's words are copied exactly as they reached this thread. `[...]` marks where the
copy that reached the thread was cut off, not an edit.

## 2026-12-18 16:57 UTC — Marq (relayed from the channel, verbatim)

> "Also, what other characters do we have for our Cape Jones universe? We have Pantera. We can do Pantera the WWE, not WWE way, but the, what's it called? The gumball way. Like, we can put Pantera in the world as his actual 3D rig, as the different Tripo 3D model GLB attires I have for him, and actually even the one with the purple pants and the black head that's like the king, Tekken 6 reskinned, that one, you can use that one as the default because that's technically his default look. But then he has like 5 other attires we can swap between when he appears in the show, because he won't always look the same. He has different attires for a reason. Maybe he show up in a different scene in a different attire looking different, and they say, hey man, you look different, and he's like, shit, I changed clothes. And then, you know, but, or he like show up in another episode dressed in different attire sometimes, you know, it's like all that type of shit. But then we actually rig him up and animate his 3D rig in [...]"

## 2026-12-18 17:00 UTC — Marq (relayed, verbatim; the influences study thread owns this one)

> "Also, another thing that really heavily inspires this is three things, or actually four things. Metalocalypse, Aqua Teen Hunger Force, Gumball, JoJo's Bizarre Adventure, and then that other show called Super Ego that's been blown up on YouTube. Those, document that in the repo and in the work, and study and research those and pull in all the industry standard stuff to get us towards their levels or better, and pull it in and wire it up into the repo and make sure we're aiming towards that. [...]"

## 2026-12-18 17:17 UTC — Marq (relayed, verbatim)

> "Make sure you're getting all this work pushed to the repo every turn and merged into main so you don't hold any work hostage. And same for all the other lanes and conversations. I don't want any work held hostage on your computer from the repos or kept out of main. Everything needs to be cleanly merged in and got into the repos and into main."

### Round 1 (this thread, in progress)

- Searched for every Pantera GLB: cape-jones (all files + history), western-heart (HEAD, history, every branch path list), Bannon, Bannon-game. Six attires live in western-heart `roster/pantera/attires/` and `game/assets/models/`; Bannon holds three older copies (Nov 19); Bannon-game has only move clips, no models.
- Found why the default look would move stiffly: the Classic, Snow Leopard, Crimson Rage and Bronze attires ship with zero skin weight on the clavicles, upper chest, feet and toes. `tools/show/pantera/pantera_rig.py` repairs that and retargets the King show clips onto the full body.
- Pushed every round to main per the message above.

## 2026-12-18 17:23 UTC — Marq (relayed, verbatim; the Brotherman rig thread owns the mustache and rig-piece parts)

> "Oh yeah, push that as the next Rick Jones version of him, the accepted one. Also, why does his mustache look like it's turning into a literal horseshoe? When you do the close up on it, instead of it being hair, that might need to be fixed. And also, you can generate, just make sure it's as close as possible to the concept and to his likeness. You can generate new rig pieces, like new clean alpha FLA pieces of hands, arms, pretty much like full rig pieces, how we're making the Rig Jones and the full gumball, different angled rig and different size, doing different things, how the Rig Jones has all the different pieces and FLA pieces to swap out and switch in, and the gumball way of doing it. You gotta document and tell me and list out to me the gumball way, the improved way, that we're making even cleaner rigs and even better industry standard rigs than the ones I have, and keep doing towards that. Pretty much keep raising the ceiling, keep raising the floor, keep raising the standard and the gate to not regress past, and then show me that, because this first one, this is good. That's better than his other rig, because this one is more to his likeness. But you need to fix how his mustache is turning into a little horseshoe. You gotta make it look like hair, you know, like the top of his mustache. I don't know why the sides you turned it to a literal horseshoe. Just because it's the shape of a horseshoe does not mean AI slop it up, bro. But yeah, keep working, show me the work, let's continue. Get the Pantera stuff done, get the cuts made, get everything built, man."

For Pantera: the Gumball way and how this pipeline raises it is listed in `README.md` here, with a gate.

### Round 2 (this thread)

- Found a second defect: the Classic family's skeleton is mirrored (its "Left" bones drive his right side) and its toe bones sit at the heel. The first motion test showed him leaning back with arms behind; the build now maps by body side and the stance reads right.
- Leopard King's refit puts the wrist joint off the straight arm; arm rest-alignment is off for every attire so his arms stay straight.
- All six attires built with all 29 King clips; manifest with sha256s; gate added to `.mspawn/still_works.txt`; test shot 01 (Classic intro, hard cut to Leopard King) in `production/pantera-show/test-shot-01/`.
- Test shot 01 lighting: the first composite read muddy, so a warm bounce light from the camera side was added to the render and the grade was lifted. 8 s, 192 frames at 24 fps; Pantera animated on twos, Jones on the 2D clean rig, Jones reaction close-up at 5.4 to 6.7 s while Pantera changes clothes off frame.
- Leopard King's show export took over 30 minutes because the decimate was left as a live modifier and re-evaluated on every sampled frame of all 29 clips. The builder now applies it once before export and writes the report before the export, so a slow export can't leave the gate without data.
- Proof sheets (`tools/show/pantera/proof_sheets.py`): six-attire lineup, full-body motion strip, test-shot contact sheet.


## Round 3 — Dec 18, 2026 (Marq: get to 100%, stop listing)

See ROUND3-2026-12-18.md. Rig/weights 90->94, motion 85->92, swaps 85->90, composite 60->80; Cape Tripo motion 88->91, mouth/blinks 85->88. Proof videos in production/pantera-show/ and 3d-assets/cape-jones-tripo/proof/. Not 100 yet, remaining defects named in ROUND3.


## Round 4 — Dec 18, 2026 (Marq: stop listing, keep working to 100)

See ROUND4-2026-12-18.md. Composite 80->90, swaps 90->94; Cape Tripo motion 91->94, cloth/cape 85->89, mouth/blinks 88->92. Leopard King fixed GLB landed chunked de1da6e2. Proof videos production/pantera-show/test-shot-03-swap-round4/ and 3d-assets/cape-jones-tripo/proof/. Not 100, gaps named in ROUND4.


## Round 5 — Dec 18, 2026 (Marq: keep working to 100)

See ROUND5-2026-12-18.md. Pantera rig 94->96 motion 92->93 composite 90->93; Cape motion 94->95 cloth 89->91 mouth 92->96. Lip/cheek morph visemes, Jones body/cape reaction + existing SFX, finger V3 dead joints 12->0. Leopard single-file not run (execution-risk flag, needs Marq plain yes; chunks de1da6e2 stand). Proof videos in production/pantera-show/test-shot-04-swap-round5/, 3d-assets/cape-jones-tripo/proof/, characters/pantera/show-rig/proof-round5/.


## Round 6 wave 1 — Dec 18, 2026 (rapid wave, Marq 21:19 pace verdict: Duet rapid-fire, ship small finished proof, never hold for giant round)

Marq Dec 18 20:39 CST: talking really good; save current walk as campy walk, arms bent up/backwards folded, wrists unnatural backward bend instead of down to sides/front, torso crumpled, industry-standard audit+fix, new default walk. DONE: campy walk saved exact (max joint diff 0.0m, bended up comedic arms and walk kept), audit found wrist bent exactly 90deg sideways every frame + palm-down pronation + elbows over-folded + swing biased back + shoulder girdle crumple, root cause hand-bone-axis retarget offset. New walk_default_r6 + idle_default_r6: wrist 90->2.3deg, palm to thigh, reciprocal swing, arms at sides, legs/root identical, talk/viseme/blink byte-identical. Video 3d-assets/cape-jones-tripo/proof/cape-jones-walk-fix-round6-proof.mp4. Cape rig 92->93 motion 95->96 mouth 96 unchanged.

Marq Dec 18 20:52 CST: "That's good but he has to be able to curl all his fingers at all the joints." DONE: 30/30 finger joints both hands classic + Leo (Leo fingered claw given 30 joints), thumb/wrist pivots into mesh, tuned fist clips all attires incl Leo, per-joint table, video proof-round6/pantera_hand_round6_proof.mp4. Pantera rig 96->97 motion 93->94. Leopard untouched. Remaining waves: brow/lip-sync/cape collision, composite Jones arms/legs+clean plate, dancers Velvet/Roxie/Sable + Brotherman, talk/run wrist follow-up.


## Round 6 wave 2 — dancers + Brotherman + Duet standard (Dec 18, 2026)

Marq 20:52: dancers Velvet/Roxie/Sable concept art + rigs, more Brotherman rigs, study Duet workflow match speed/quality never lower bar. 21:26 verdict: Velvet bang too low covering nose/face, raise to Roxie level keep curly texture; concept art must reach Cape Jones/Brotherman approved level. Shipped: dance loop video 8s + Brotherman flex/laugh video 8s, concept sheets v1 + group lineup, layered rigs, Brotherman pose rigs, DUET_STANDARD.md, Velvet bang raised in tools/dancers.py. Honest: v1 vector sheets do NOT yet reach Brotherman-concept level, generated concept route paid HF waiting Marq money word, no credits spent. Dancers 70% Brotherman 75% pose-complete.


## Round 6 wave 3 — composite Jones arms/legs + clean plate (Dec 18, 2026)

Jones 2D arms/legs reaction from segmented existing plate art (rig-pose material searched, none matched plate scale/grade, transplant would regress): recoil fling, point+brace+jab, both-arms-up punchline, shoulder to 132deg, brace step 42px. Clean lot plate streak residual 6.06->-0.07. Composite 93->95 proof-backed. Video production/pantera-show/test-shot-05-swap-round6/pantera-swap-scene-round6.mp4, existing SFX, owner voice placeholder.


## Round 6 wave 4 — brow/lip-sync/cape cloth + final GLB (Dec 18, 2026)

Brow morphs raise/frown/sad + expression combos, lip-sync placeholder timing on existing Ep1 SFX (no generated voice, owner voice placeholder), cape vertex collision drape + bone-grid PBD clothsim: attachment penetration idle 46.9->15.2% walk 47.5->13.3% run 39.2->15.3% talk 50->19%, free cape ~0%. Sparse morphs verified three.js GLTFLoader (58 clips, Body 13 morphs). Walk fix applied onto final GLB: campy walk exact + walk_default_r6 + idle_default_r6, 61 clips total. Cape cloth 91->94 mouth 96->97 rig 93 motion 96. Video proof/cape-jones-round6-proof.mp4.

## Round 6 totals (waves 1-4 landed rapid, Marq 21:19 pace law)

Pantera attires 100 rig 97 motion 94 swaps 94 composite 95. Cape rig 93 motion 96 cloth/cape 94 mouth/blinks 97. Dancers 70 Brotherman 75. Remaining: talk/run wrist follow-up, fist tearing absolute, Leo thumb, dancers generated-concept quality (free unlimited route per Marq 21:42, never paid-gated), Leopard single-file + Spawn code copy await Marq plain yes.

### Round 3b (thread cmsg_…75dDw, Dec 18 evening; written in parallel with the rounds 3 to 7 above)

Coordinator note after the round 2 post (not Marq's words): add the toon and ink pass, grade him and the lot to the approved v4 purple floor, fix Leo Man's hunch.

- Toon + ink (`render_pantera.py --toon --light neutral`): Cycles' own light passes snapped to three cel bands (shadow / mid / lit) over the flat albedo, the light's hue kept, a touch of gloss, Freestyle ink on silhouettes and contours. Card borders (fur, hair) are left out because they scribble.
- Found why the PBR renders read dark and muddy: every Tripo material is exported fully metallic. The toon pass flattens metallic to 0 so his real texture colours read; the Classic black head and boots now read black, the purple tights purple.
- One grade: test shot v2 runs the lot, Cape Jones AND Pantera through the approved Purple Lot v4 colour key (`color_key.py`: keyed plate + lamp bloom, `key_figure`, purple rim, Level 5 finish). Pantera is lit white in 3D so the key tints him exactly as it tints the 2D cast.
- Leo Man: measured, his skeleton is 8 degrees MORE upright than Classic's; the hunch was his mane hanging over his shoulders, plus the leg/foot rest alignment tipping his paws onto their toes. Manifest now gives him a constant back-tilt posture layer (Spine 4, Chest 9, Neck 14, Head 16 degrees) and no rest alignment.
- Gate raised (`check_pantera_rig.py` items 7 to 10): toon/ink pass kept, the v4 key on both figures, Leo Man's posture, and test shot v2 at 95% purple in every sampled frame.

- Merge note (Dec 19): rounds 3 to 7 by the other Pantera lane landed on main while this round was rendering. Their `glb/leo_man.glb` is kept as the show file; this round's posture build is kept beside it as `glb-posture-r3b/leo_man.glb` (its report is `reports/leo_man.json`). Nothing of theirs was replaced.
