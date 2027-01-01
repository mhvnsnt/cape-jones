# Tekken 8 The Dark Awakens cutscene study - Cape Ep1 V32 - Muse Fringe

Jan 1, 2027. Owner correction: V31 used fight animations during the
cutscene interaction. That was wrong. This is the study and the fix.

## What The Dark Awakens cutscenes actually are

- Main story mode, 15 chapters, Jin vs Kazuya spine, linear.
- Cutscenes between fights are movie scenes: characters in the world
  walking, noticing each other, talking, reacting, threatening, then
  the scene hands off into the fight. Nearly seamless cinematics,
  gameplay like a movie you occasionally control. Fully motion-captured
  cinematic cutscenes, roughly three hours, integrated fights flow
  from story beats.
- Grammar: establish the place wide, character enters/searches,
  reveal of the other character, shot/reverse-shot dialogue with
  gestures and listener reactions, reaction beats with no dialogue,
  threat/escalation hold, camera push-ins on lines, pull back to
  fight framing, HUD appears only when the fight starts.
- Nobody throws punches/kicks/chops at each other during the talk.
  Interaction animation is walk/idle/talk/gesture/point/react, not
  combat clips. V31 broke this with a jab clip as a "fan gesture",
  a chop as a "throat slice", elbow clips and a kick-like step.

## Decoded/extracted material, exact state

- Community route researched: FModel + retoc + UAssetGUI / umodel
  open Tekken 8 Unreal pak/IoStore content (Polaris). Story cutscene
  movies are .usm CRI Sofdec video files in
  Polaris/Content/Movies/usm/ (about 47GB of cutscene/UI video per
  the Video Optimizer mod). They are pre-rendered movie files, not a
  bank of reusable real-time interaction clips.
- Exact gap: PC Tekken 8 pak/usm files are NOT held. Tekken 8 is
  owned on Xbox, no PC. So no Dark Awakens cutscene clip, throat
  slice/thumbs-down taunt, or Niagara effect is in hand, and none is
  claimed in V32. Pulling them needs legitimate PC files, then
  FModel/retoc extraction. No pirated download route used.
- Held decoded banks checked Jan 1: western-heart main
  game/assets/anim/t7 king (101 clips) and lars (23 clips) are fight
  clips plus stance. None of them belong in a talk cutscene.
- Held non-fight interaction clips, in the model GLBs themselves:
  Cape walk_default_masc (approved walk), idle_default_masc,
  talk_gesture, wave. Pantera Walk, Idle, intro_a, intro_b,
  intro_c, win_a, win_b, neutral. V32 cutscene uses only these.

## V32 cutscene shot list (no fight animation)

1. Establish wide, Cape walks in searching, camera tracks.
2. Cape stops, looks around, push-in.
3. Reveal: Pantera walks in opposite, Cape turns to face him.
4. Pantera intro arms-up reveal, Cape watches.
5. Shot: Cape talk gesture. Line verbatim: hey I'm a big fan you
   seem like a pretty strong guy
6. Reverse shot: Pantera points/answers. Lines verbatim: I've never
   seen you before / You look pretty strong yourself
7. Reaction beat: Cape steps back, no line.
8. Threat: Pantera steps in pointing, hold, push-in. Line verbatim:
   time to go down. Throat-slice/thumbs-down clip not held, owed,
   not faked with a chop.
9. Both walk to fight marks, camera pulls to fight framing, health
   bars and timer pop. No combo counter. Fight follows exact V31
   fight segment: Cape Lars moves, Pantera King, King chain ending,
   Pantera wins, cape cloth.

Honest defects: temple is still a flat plate card, painter renderer
not in-engine, no voice/announcer audio in cut yet, no facial/lip
animation in painter, throat-slice/thumbs-down and real T8 effects
still owed pending PC files.

- Muse Fringe
