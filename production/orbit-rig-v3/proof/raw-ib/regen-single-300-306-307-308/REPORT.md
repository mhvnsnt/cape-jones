# Regen ib 300,306,307,308 — single-panel 800x1200 (attempt 1)
Targets (proof/raw-ib/targets.json): 300 y95.625 p-60 (y90/y101.25), 306 y163.125 p-60 (y157.5/y168.75), 307 y174.375 p-60 (y168.75/y180), 308 y185.625 p-60 (y180/y191.25).
Existing asset gate FAILs confirmed: 300 cowl (99,30,104) delta B14; 306 cowl (39,30,40) + speckle 0.0545; 307 cowl (40,31,41) + speckle 0.0776; 308 speckle 0.0676.
Method: solid-magenta anchor refs, midway prompt, cowl FLAT SOLID RGB(90,30,90), neutral black cape, tan/white/purple-V/white-eyes-no-pupils, margin>=40, ONE magenta key only, no other processing.
Results: 306+307 generation service_overloaded (no file; not repeated per system instruction). 300 staged: bbox 82,45-706,1163 margins L82 T45 R94 B37 (<40), ahash16 dist A30 B0 (identical to B), gate FAIL cowl (98,34,110) delta [8,4,20], speckle 0.0181 PASS. 308 staged: bbox 32,62-766,1166 margins 32/62/34/34 (<40), ahash16 dist A6 B11, gate.py PASS all checks (cowl 82,22,99 delta [8,8,9], speckle 0.0101) BUT margin law FAIL, so NOT saved.
Saved to assets/inbetween-raw/: NONE (0/4). Original failing assets untouched. Fresh attempts needed for all 4 (smaller figure ~10% for margin, cowl B channel lower toward 90 for 300).
— Muse Cape
