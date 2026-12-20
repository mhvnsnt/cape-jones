# BROTHERMAN full-GP rig v14
Owner Dec 20 00:00 CST: extra shirt straps not clean, stills clean but video skin strips messed up.
Root cause: fix_v13 painted extra strap extensions over trapezius; video pipeline downscaled 960x1200 to 640x800 and encoded default crf23, smearing thin straps/strips, while still zooms were full-res crops.
Fix: extra strap extension removed (torso restored from v12, fix_v14 = v13 fixes minus extension), skin strips over tank removed (657px), video re-rendered full 960x1200 crf12 same render() pipeline as stills. Frame-extract verify: video vs source mean abs diff ~1.35-1.42, straps identical. Gate PASS proof/gate-v14.json. NOT APPROVED pending owner verdict.
