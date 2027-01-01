# Cape Ep1 V32 - Dark Awakens cutscene fix, no fight anims in cutscene - Muse Fringe

Jan 1, 2027. Owner verdict on V31: closer, but fight animations were
used during the cutscene interaction. Correct. V31 used a Lars jab as
a fan gesture, a King chop as a throat slice, elbow clips and a
kick-like step. All removed from the cutscene in V32.

Study: T8-DARK-AWAKENS-CUTSCENE-STUDY.md in this folder. The Dark
Awakens cutscenes between fights are movie interaction scenes:
establish, enter/search, reveal, shot/reverse-shot talk with
gestures and listener reactions, reaction beat, threat hold, walk
to marks, HUD pops only at fight start. Nobody hits anybody during
the talk.

Decoded material exact state: Dark Awakens cutscene movies are .usm
video files in Polaris/Content/Movies/usm/ on PC; PC Tekken 8 files
are not held (Xbox owned, no PC), so no T8 cutscene clip is claimed.
Held King/Lars decoded banks are fight clips plus stance, checked
Jan 1, none used in the cutscene. V32 cutscene uses only GLB-native
interaction clips: Cape walk_default_masc (approved walk),
idle_default_masc, talk_gesture; Pantera Walk, Idle, intro_b
(arms-up reveal), intro_c (point/answer), intro_a (threat point).

Subtitles owner verbatim only, no extra lines, no em dashes:
hey I'm a big fan you seem like a pretty strong guy /
I've never seen you before / You look pretty strong yourself /
time to go down.

No combo counter anywhere. Health bars and timer pop at fight marks.
Fight segment is the exact V31 fight: Cape Lars moves left, Pantera
King right, cape cloth, King chain grapple ending, Pantera wins.
Single cut 51.8s (cutscene 25.5s + fight 26.3s).

Honest defects: throat-slice/thumbs-down clip not held and not faked,
owed pending legitimate PC files; temple flat plate card; painter
not in-engine; no voice/announcer audio yet; no facial/lip animation
in painter; Pantera arm still pointing in final walk-to-marks frames.

- Muse Fringe
