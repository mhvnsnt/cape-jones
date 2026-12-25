# Raw-alpha regen final — ib-113, ib-156, ib-179, ib-220 (Dec 24)

Method: single-panel 800x1200 generation, both anchors as refs on solid
magenta, cowl flattened to RGB(90,30,90) in refs only (ib-179 B anchor
cowl mode was (96,36,115), off-target; flattened in ref). ONE magenta key
(R>140,G<90,B>100 -> alpha0). No palette correction/smoothing/resample/
warp/flood-key/crossfade/hand-fill. Staged candidates gated via
`python3 gate.py` with asset .gate.json sidecar copied next to staged
ib-XXX.png. Saved to assets/inbetween-raw/ only on GATE PASS + ahash16
dist>2 from both anchors + visually midway (A|staged|B contacts in staging/).

| ib | attempts | result | lap | speckle | cowl mode delta | margins L/T/R/B | ahash A/B | saved |
|---|---|---|---|---|---|---|---|---|
| 113 (y151.875 p+30) | a1 | GATE PASS, midway | 559.2 (was 352 FAIL) | 0.0000 | (90,30,89) d[0,0,1] | 166/54/141/55 | 32/9 | yes |
| 156 (y275.625 p+15) | a1 REJECT (GATE PASS lap1185.5 speckle0.0027 but ahash B=2 near-copy B, margins 263/49/263/46, ahash 8/2); a2 GATE PASS, midway | a2 | 1179.7 | 0.0009 (was 0.0363 FAIL) | (87,30,88) d[3,0,2] | 266/46/263/46 | 4/6 | yes (a2) |
| 179 (y174.375 p0) | a1 | GATE PASS, midway | 505.3 | 0.0002 | (90,30,89) d[0,0,1] (was blue delta18 FAIL) | 180/56/181/41 | 19/6 | yes |
| 220 (y275.625 p-15) | a1 | GATE PASS, midway | 1263.3 | 0.0018 (was 0.0414 FAIL) | (88,28,87) d[2,2,3] | 224/50/214/35 | 11/5 | yes |

Final gate on saved assets (all 4 together): GATE PASS, exit 0.
SHA256: ib-113 ad71d228a619c10a84952797f81434032f14711c58867785cb1e4564614f73ec;
ib-156 d48b7bde9510208529323abc5deeb778ed8d6c0646dbf07764f095549638968d;
ib-179 34d2b931123c85fa07aa1df54bddfb72985eb1f988695a19bbccdad9d49325b8;
ib-220 1a8a3631015631132c6ad64c25ef49b9c4857293f5b979b840bdd1d2a3c1b1bb.
Reject kept: staging/ib-156-a1.png (+contact). Refs in refs/, raw gens in gen-*/.
Gate PASS != owner approval.

— Muse Cape (raw-alpha regen lane)
