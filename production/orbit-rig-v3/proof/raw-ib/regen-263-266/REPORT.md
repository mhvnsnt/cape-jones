# GATE-FAIL regen ib263-266 SINGLE-PANEL 800x1200
Method: anchor refs on solid magenta, midway yaw/pitch-45, cowl FLAT SOLID RGB(90,30,90) no speckle by prompt, tan/white/purpleV/black cape/white eyes no pupils, ONE magenta key (r>140,g<90,b>100), no other processing. Staging proof/raw-ib/regen-263-266/staging/, gens proof/raw-ib/regen-263-266/gen/, qc-metric.json, contact.jpg (A|new|B rows).
- ib263 yaw39.375: gate PASS (speckle 0.0180, cowl mode 92,27,88, lap1743.2) BUT margins L16 T139 R7 B32 <40 -> NOT SAVED. ahash dist A10 B36.
- ib264 yaw50.625: gate FAIL speckle 0.0426 (>0.035), cowl mode 105,26,105 delta15,4,15; margins 43,55,34,48 -> NOT SAVED. ahash A28 B10.
- ib265 yaw61.875: gate FAIL cowl mode 86,12,121 delta4,18,31 (speckle 0.0128 pass); margins 59,86,35,59 -> NOT SAVED. ahash A14 B33.
- ib266 yaw73.125: gate PASS speckle 0.0120, cowl mode 96,28,94 delta6,2,4, lap2156.7; margins 82,110,41,85 all >=40; ahash A20 B27 distinct; SAVED assets/inbetween-raw/ib-266.png (+.gate.json), re-gated PASS at final path.
Old ib263/264/265 assets left untouched (still gate-FAIL speckle 0.0770/0.0593/0.0576) pending further regen attempts; image-gen 4-call cap reached this lane.
— Muse Cape (raw-alpha GATE-FAIL regen ib263-266 lane)
