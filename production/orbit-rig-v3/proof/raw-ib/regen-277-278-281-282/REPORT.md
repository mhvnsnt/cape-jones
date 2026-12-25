# Regen ib 277,278,281,282 — single-panel 800x1200

Targets (proof/raw-ib/targets.json):
- ib-277 yaw 196.875 pitch -45, between y191.25 p-45 and y202.5 p-45 — generation FAILED service_overloaded, no image produced, not saved.
- ib-278 yaw 208.125 pitch -45, between y202.5 p-45 and y213.75 p-45 — generation FAILED service_overloaded, no image produced, not saved.
- ib-281 yaw 241.875 pitch -45, between y236.25 p-45 and y247.5 p-45 — generated single-panel 800x1200 on solid magenta, ONE magenta key only (r>140,g<90,b>100). Staging proof/raw-ib/regen-277-278-281-282/staging/ib-281.png. gate.py PASS all checks (cowl mode 94,29,92 vs target 90,30,90; speckle 0.0191; sharpness 1785.2). BUT alpha bbox x37-646 y40-1154, margins L37 T40 R153 B45, center x342 — violates margin>=40 / centered spec, so NOT saved to assets/inbetween-raw/.
- ib-282 yaw 253.125 pitch -45, between y247.5 p-45 and y258.75 p-45 — generated single-panel 800x1200 on solid magenta, ONE magenta key only. Staging proof/raw-ib/regen-277-278-281-282/staging/ib-282.png, margins L53 T64 R86 B64, center 383.5,600, ahash16 dist 28/39 distinct. gate.py FAIL: eye-mask-purple-blotch cowl speckle 0.0364 > 0.035 (cowl mode 94,35,94 PASS). NOT saved.

Saved to assets/inbetween-raw/: NONE (0/4). Existing ib-277/278/281/282 untouched, still gate-FAIL originals.
Next: fresh regen attempts needed for all four (277/278 service overload; 281 recenter/margin; 282 flat cowl no speckle), one at a time not parallel to avoid overload.
— Muse Cape (raw-alpha GATE-FAIL regen lane)
