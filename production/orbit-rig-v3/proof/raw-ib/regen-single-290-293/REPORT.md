# Regen single-panel ib 290-293 — attempt 1 (2026-12-24)

Method: anchor refs composited on solid magenta, SINGLE-PANEL 800x1200 generation
per ib, prompt-locked flat solid cowl RGB(90,30,90) no speckle, tan face,
white suit, purple V, black cape, white eyes no pupils, sharp, centered,
margin>=40 requested (>=60 in prompt), distinct midway. ONE magenta key only
(R>140,G<90,B>100). No palette/smooth/resample/warp/flood/crossfade.
Staging only; assets/inbetween-raw/ NOT overwritten (save ONLY PASS).

| ib | between | bbox | margins L/T/R/B | ahash16 dist A/B | gate |
|---|---|---|---|---|---|
| 290 | y337.5 p-45 / y348.75 p-45 (343.125,-45) | 96,146-768,1148 | 96/146/32/52 FAIL R | 28/22 | FAIL speckle 0.0637 (>0.035); cowl mode (86,29,85) PASS |
| 291 | y348.75 p-45 / y0 p-60 (354.375,-52.5) | 71,212-740,1098 | 71/212/60/102 PASS | 21/23 | FAIL speckle 0.0372 (>0.035); cowl mode (92,23,99) PASS |
| 292 | y0 p-60 / y11.25 p-60 (5.625,-60) | 38,301-776,1113 | 38/301/24/87 FAIL L/R | 31/25 | FAIL palette cowl mode (107,30,125) delta 17/0/35 tol12; speckle 0.0000 PASS; head/scale drift small |
| 293 | y11.25 p-60 / y22.5 p-60 (16.875,-60) | 22,198-776,1162 | 22/198/24/38 FAIL L/R/B | 22/23 | gate PASS all checks (cowl (100,29,101), speckle 0.0253) but margin FAIL, NOT saved |

Result: 0/4 saved. Original GATE-FAIL assets unchanged. Retry batch needed
for all four (293 only needs smaller/centered framing to clear margin>=40
while keeping gate PASS).
Files: gen/*.webp, refs/, staging/ib-29x.png(+.gate.json), qc-metric.json,
contact.jpg (A|new|B rows), process.py.
Gate PASS != owner approval.
— Muse Cape (raw-alpha in-betweens lane)
