# Cape Ep1 V31 - animated cutscene into fight, combo counter removed - Muse Fringe

Dec 28, 2026.

## Combo counter removed
- The "3 HITS" combo counter / hit count HUD is deleted entirely from
  both render scripts. Gate: grep for HITS/combo in render_v31.py and
  render_intro_v31.py is clean.
- HUD is health bars and timer only. Name labels also removed.
- No HUD at all during the cutscene. Health bars and timer pop in at
  the face-off, then the fight starts.

## Animated cutscene (not standing poses)
Source clips from held Lars/King Tekken banks, animated interaction:
1. Cape walks in searching (Lars step clip, anchor movement, tracking
   camera push).
2. Pantera strides in (King walk clip), reveal pull-back, Cape points.
3. Cape fan gesture (Lars hand clip), close push-in. Subtitle, owner
   verbatim only: hey I'm a big fan you seem like a pretty strong guy
4. Pantera roar/chest gesture (King elbow-up clip), close push-in.
   Growl subtitle, owner verbatim only: I've never seen you before
5. Both step in toward each other, camera swing.
6. Pantera threat: King chop played slow across the throat line, then
   elbow-up hold for thumbs down, push-in. Subtitles, owner verbatim
   only: You look pretty strong yourself / time to go down
7. Orbit to fight framing, health bars and timer pop, fight starts.
No extra AI dialogue lines. No em dashes in subtitles.

Honest: no Tekken 8 throat-slice/thumbs-down taunt clip is held, so
that beat is built from held King chop and elbow-up source clips, not
claimed as a T8 cutscene clip. Announcer audio is not in this cut;
announcer pack mixing is still owed. No voice audio in this cut.

## Fight
V30 fight kept: Cape Lars moves left, Pantera King right, source hit
reactions, contact timing, pushback, hitstop, cape cloth, temple
plate card, King chain grapple ending, Pantera wins. No hand-built
flat procedural effects. Real Tekken 8 effects still not held.

Single cut: intro cutscene plus fight in one file.

- Muse Fringe
