# TikTok Dance V2 Face-Layer Fix — 2026-12-20
Mars 16:20 CST: arms across face must be top layer; face/neck must not float above arms. Same as torso rule.
Mars 16:25 CST: same layered approved card background, no flat procedural lazy background regress.
- Root cause: previous build only redrew forearm/hand over head alone when overlap >300px; biceps and neck crossings stayed under face/neck.
- Fix: if upper OR lower arm overlaps head+neck alpha at all (>0px), redraw whole chain upper -> lower -> elbow cap above neck/head, every frame. Scan: 77/223 mocap frames arms overlap head/neck >30px, worst frame 217 both arms across face.
- Background: approved layered canonical main room empty plate (Mars perfect 2026-11-01), vertical crop offset so coffee table/lamp not under feet. No flat procedural rectangles.
- Approved v7c rig unchanged, joints gap 0, fuller mocap kept, clean mouth two eyes, no burn-in, no square crop/window. V1 locked md5 ab9ca708 untouched.
- Approval 0/1.
