# King vs Lars study + Cape/Pantera intro plan (V30/V31) — Muse Fringe

Dec 28, 2026. Owner direction: study Tekken King vs Lars high competitive
gameplay, any ending same chain sequence, King/Lars story-mode scenes and
cutscenes; pull actual cutscene 3D interactions and build on top — Cape
searching, sees Pantera, talk, camera angles, animations, then fight.
Fight built first and understandable: V30 is that fight (sparks removed,
reactions/timing/pushback/hitstop/grapple kept). This doc is the study and
the exact intro build for V31, plus a short intro preview segment rendered
from held clips (see `intro-v31-preview.mp4` when present).

## 1. Competitive King vs Lars — what high-level play actually looks like

- The matchup is even at tournament level: start.gg 12-month data via
  TekkenMatchup lists King vs Lars at **50% (107–107 over 214 sets)**, with
  Giant Swing named as a key VOD/tip topic.
  Source: https://tekkenmatchup.com/m/king
- Lars wins with speed/rushdown: stance pressure, looping strings, dynamic
  entry movement, launchers into wall carry; King wins by slowing the pace,
  checking approaches, and converting any close-range touch into throws.
  That is exactly the V30 choreography shape: Cape (Lars moves) opens with
  fast strikes and pressure, Pantera (King moves) answers with heavier
  single hits, then ends it with the chain grapple. Keep that readable
  cause-and-effect; do not add random exchanges.
- King throw game is the threat that ends rounds: chain throws force
  repeated break guesses. Rolling Death Cradle (Arm Breaker → Chicken Wing
  Face Lock → Rolling Death Cradle) totals ~100 damage in Tekken 8, with
  Dragon Sleeper Finish as the 1-break mixup; King's Bridge chain totals
  ~95; Screwdriver ~116.
  Source: https://www.hotspawn.com/tekken/guide/tekken-8-how-to-break-kings-throws
- **Ending stays the same chain sequence** (owner: any ending, same chain):
  V30 keeps the held King chain pairs `rotsm_741/742 → 743/744 → 745/746 →
  747/748 → 749/750 → 751/752` as the finish, Pantera wins, Cape down.
  Do not swap in a different finisher in V31; only camera/talk/intro change.

## 2. Story-mode / cutscene study — King and Lars

### Lars (Cape's move base)
- Tekken 8: Lars leads Yggdrasil against G Corporation, allied with Jin;
  "Operation Lightning." Official fighter page:
  https://tekken.com/fighters/lars-alexandersson
- Tekken 8 story (The Dark Awakens): Lars spars with Jin to gauge his
  recovery (fist bump, worried check-in, catches Jin when he collapses),
  rescues Xiaoyu from Jack-7s, then makes a last stand against True Devil
  Kazuya to buy Jin time (Chapter 11). Cutscene grammar: arrive into frame,
  save/interrupt, short direct dialogue, stance-up face-off, fight.
  Sources: https://tvtropes.org/pmwiki/pmwiki.php/Awesome/Tekken8 and
  https://tvtropes.org/pmwiki/pmwiki.php/Heartwarming/Tekken8
- Tekken 7 story: Lars finds/rescues Jin in a Middle East market
  ("Apologies, but this one's coming with me"), takes him to Lee/Alisa at
  Violet Systems, argues about what must be done, then fights through the
  Tekken Force attack. Grammar: searching through a place → finds the person
  → one-line claim → talk/argument in a room → interruption → fight.
  Sources: https://tekken.fandom.com/wiki/Tekken_7 and transcript
  https://tekken.fandom.com/wiki/Tekken_7/Transcript
- Lars intro/win lines (Tekken 7): "You think you can stop me?",
  "There's nowhere to run. Give up!", "Okay, let's go.";
  win: "There's no way you can stop me."
  Source: https://tekken.fandom.com/wiki/Lars_Alexandersson/Quotes
- Lars Tekken 8 Character Episode ending: Yggdrasil recruitment-ad shoot
  with Alisa/Lee, then a quiet two-person chat under a spotlight — proof
  Tekken cutscenes cut from big staging to a small talk beat.
  Source: https://www.thegamer.com/tekken-8-shipping-lars-alisa-romance-character-episode-endings/

### King (Pantera's move base)
- Tekken 8: King runs the orphanage, enters the tournament for
  collaborators/funds; joins Jin's side against Kazuya. In story Chapter 10
  he fights G Corporation soldiers with wrestling moves while soldiers chant
  "KING! KING! KING!" — King as spectacle/showman even outside the ring.
  Sources: https://tekken.fandom.com/wiki/King_II and
  https://tvtropes.org/pmwiki/pmwiki.php/Awesome/Tekken8
- King Tekken 8 Character Episode ending is the only ending cutscene with
  **no dialogue**: he confronts Steve Fox in the changing room and arranges
  the "Anger of the Beast" charity match — confrontation staged through
  presence, pointing/roar, and camera, not speeches. That is the model for
  Pantera: few/no words, physical presence, roar/point, then fight.
  Sources: https://tekken.fandom.com/wiki/King_II and
  https://en.wikipedia.org/wiki/King_(Tekken)
- King story content also includes an intense cutscene confrontation with
  Lars (reported from the Season 1 story expansion reveal) — direct
  precedent for a Lars/King face-off talk beat before fighting.
  Source: https://www.indiatodaygaming.com/amp/news/story/king-revealed-as-tekken-8-dlc-fighter-at-combo-breaker-2025-9107

## 3. Held material for the intro (honest inventory)

- Held and usable now: Cape/Pantera models (V22 warpfix Pantera), temple
  plate, Lars stance + King stance clips, Lars step/back clips
  (`amla_step_mid_DVD`, `amla_back_sasi_mid_DVD`), full fight/grapple clips.
- **Not held:** actual Tekken cutscene animation files (searching walk,
  talk/gesture, head-turn, point/roar intro, win pose) for King/Lars, and
  no T8 Niagara effects (see `T8-EFFECTS-INVENTORY.md`). No walk/intro/win
  clips exist in the held King (101 clips) or Lars (23 clips) move packs.
- So V31 intro is built **on top of** the cutscene grammar above using held
  stance/step clips + camera work, honestly labeled a preview — not claimed
  as pulled cutscene animation. Pulling real cutscene clips needs the same
  PC pak route as the effects (FModel + retoc + UAssetGUI), not held yet.

## 4. V31 intro segment — OWNER EXACT CUTSCENE (Dec 28, supersedes draft above)

Immersed 3D story cutscene first, **no HUD at all** during the cutscene.
Health bars pop in only at the moment the fight starts. Back-and-forth
camera angles, pans, and zooms with real animations on every beat — never a
static two-shot, never burned production labels (dialogue subtitles only).

1. **Cape went into the TV:** Cape has entered the TV/game world (existing
   TV-portal material: `cape-ep1-tv-portal-dec20/`). He is now inside the
   temple arena in 3D, searching — walking/looking around, camera tracking
   and panning with him, immersed, no HUD.
2. **Sees Pantera:** Cape spots Pantera across the temple. Cut to
   over-shoulder / reverse angle; slow zoom on Pantera standing in King
   stance. Cape stops, faces him.
3. **Fan / strong-guy dialogue:** Cape talks like a fan who finally found
   him and like a strong guy who came to test himself — excited/respectful
   first, then confident: he knows who Pantera is, he came looking for this
   fight, he is not backing down. Shot/reverse-shot close angles, pans and
   zooms between them, stance/gesture animation on each line. Owner voice.
4. **Pantera growls, subtitles translate:** Pantera answers only in King
   growls/roars; subtitles carry the meaning, exact owner beats:
   - "(Never seen you before.)"
   - "(You're strong yourself.)" — he recognizes Cape's strength.
   King grammar: presence and growl, no spoken speech (see King episode
   study above).
5. **Threat:** Pantera turns threatening — "(Time for you to go down.)"
   with the King throat-slice gesture into thumbs-down animation. This
   exact gesture clip is **not in the held King pack** (101 clips checked,
   no intro/taunt clip); it must be pulled from real King cutscene/intro
   animation via the PC pak route or authored on the King/Pantera rig at
   source quality — not faked with flat shapes. Preview uses stance +
   push-in zoom + subtitle and labels the gesture owed.
6. **Western Heart announcer:** announcer lines over the face-off/fight
   start from the owner's recorded Western Heart announcer pack (secretly
   Sun Ra in fiction; pre-fight pool = get-ready call, then round/fight
   call). Announcer cue wiring for the Pantera fight already landed as
   raw-line premix (fc1413c36b90); mixed Western Heart bank goes in V31.
7. **Fight starts, HUD pops:** both settle Cape-left/Pantera-right, camera
   pulls to fight framing, **health bars pop in**, announcer fight call,
   V30 fight plays unchanged — understandable exchanges, same King chain
   grapple ending, Pantera wins.

Camera rules: wide immersed establish → tracking search → OTS reveal →
close shot/reverse-shot talk with pans/zooms → threat push-in →
pull-back face-off → HUD pop → fight framing. One idea per shot.

## 5. Ranked next steps

1. Owner verdict on V30 fight + intro preview; approve/replace talk lines.
2. Render full V31 = intro segment + V30 fight in one cut, owner voice.
3. PC T8 pak route (when a PC/files exist) for real cutscene clips +
   Niagara common/heavy/counter/block effects; wire on top, never fake.

— Muse Fringe

## 6. Research alignment — T8 cutscene tech + held animation labels (Dec 28)

- Tekken 8 is Unreal Engine 5. Many story cutscenes are **real-time**,
  rendered with the **same character models** in battle and cinematic
  scenes (not separate cutscene models); some sequences are pre-rendered.
  Animation production is Maya / MotionBuilder based. The game holds
  60 fps without Nanite/Lumen. Story movies total roughly **100 minutes**.
- Meaning for Cape: one model set carries cutscene and fight — exactly our
  V30/V31 structure (same Cape/Pantera models, temple, cloth; cutscene
  angles first, HUD pops, fight). No model swap, no quality drop between
  talk and fight. Pre-rendered-style beats (TV entry) can be composited,
  but the temple interaction stays real-time-style 3D.
- Held animation labels, aligned:
  - Lars/Cape: `amla_*`, `kola_*`, `layt_*` clips (23 in held pack) —
    strikes, step/back movement, stance.
  - King/Pantera: `kg*`, `yg*`, `su*`, `mo*` prefixed clips (101 in held
    pack) — strikes, elbows, knee, chop, flower kick.
  - `common_*` — shared hit/block/launch reaction clips.
  - `rotsm_*` — paired chain-grapple clips (741–752 ending sequence).
- How Cape 3D sections use them: searching/talk beats use stance +
  `amla_step_mid_DVD`/`amla_back_sasi_mid_DVD` movement under tracking/
  OTS/close cameras; Pantera presence/growl/threat beats use King stance
  under push-in zooms (throat-slice/thumbs-down gesture clip still owed,
  see §4.5); fight uses Lars/King strike clips + `common_*` reactions at
  contact timing; ending uses `rotsm_741–752` chain pairs unchanged.
  Cutscene and fight share models/temple/cloth like T8 real-time scenes.

— Muse Fringe
