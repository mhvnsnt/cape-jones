# Raw-alpha in-between regen — ib-000, ib-002, ib-009, ib-011

Method: single-panel 800x1200 generations, one at a time, both anchors as refs on solid
magenta with cowl flattened to RGB(90,30,90) in refs only (native anchor scale/registration,
no inset shrink, to hold anchor figure height). Output: ONE magenta key only
(R>140,G<90,B>100 -> alpha 0 else 255). No palette correction, smoothing, resample/resize,
warp, flood-key repair, crossfade, or hand fill. Staged candidates gated with
`python3 gate.py` (existing .gate.json sidecar copied next to staged ib-XXX.png).
Saved to assets/inbetween-raw/ only on GATE PASS + ahash16 dist >2 from both anchors
(composite over (40,40,50), L, 16x16, bit>mean) + visual midway check (A|new|B strips).

## Results — all 4 saved, GATE PASS in place

| ib | attempts | saved att | cowl mode (target 90,30,90) | sharpness lap (floor 400) | speckle | margins L/T/R/B | fig h (anchors) | ahash16 dist A/B |
|----|----------|-----------|------------------------------|---------------------------|---------|-----------------|-----------------|------------------|
| ib-000 (yaw 0, pitch +86.25) | 2 | 2 | (89,33,88) delta [1,3,2] | 834.2 | 0.0061 | 75/250/74/250 | 700 (700/728) | 4 / 16 |
| ib-002 (yaw 5.625, pitch +75) | 1 | 1 | (91,29,89) delta [1,1,1] | 707.4 | 0.0042 | 88/206/91/206 | 788 (756/839) | 5 / 5 |
| ib-009 (yaw 84.375, pitch +75) | 2 | 2 | (90,30,89) delta [0,0,1] | 400.6 | 0.0008 | 58/133/75/99 | 968 (1011/1009) | 12 / 35 |
| ib-011 (yaw 106.875, pitch +75) | 1 | 1 | (89,29,88) delta [1,1,2] | 609.3 | 0.0003 | 71/79/81/90 | 1031 (1028/1007) | 22 / 32 |

Rejects kept in rejects/:
- ib-000 att1: GATE PASS (cowl 91,32,88; lap 829.2) but ahash16 dist to anchor A = 1
  (near-copy of pole-top anchor) — rejected, not saved.
- ib-009 att1: GATE FAIL sharpness lap=284.5; also too upright/profile vs anchors — rejected.

Notes:
- ib-000/002 palette fixed by flattened-cowl refs (anchors themselves were off-target blue:
  ib-000 A mode (107,33,124); ib-002 A (107,33,122), B (102,32,113)).
- ib-009 saved att2 passes sharpness narrowly (400.6 vs floor 400) and sits slightly
  smaller/lower than anchors (h968 vs ~1010, top margin 133 vs ~80); visually midway.
  Flagging honestly — owner verdict may want another attempt for margin of safety.
- No image-service rate limits/overloads encountered.
- SHA256 saved: ib-000 1bfb4e77…, ib-002 42aab1c6…, ib-009 c85dc4db…, ib-011 47d0f812…

— Muse Cape (raw-alpha regen lane)
