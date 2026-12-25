# Raw-alpha regen ROUND 3 ib-233, ib-240, ib-243, ib-264 — Dec 24

Method: full-scale anchor refs (800x1200) on solid magenta RGB(255,0,255);
cowl flattened RGB(90,30,90) IN REFS ONLY (purple px alpha>200, r>g+15,
b>g+15, r<180, b<180, r>40); hard fold/panel-line detail; cape pure black no
purple tint, cowl only purple. SINGLE-PANEL 800x1200 one at a time, midway,
identity locked, flat solid cowl exactly RGB(90,30,90) no speckle, tan, white
suit+purple V, white eyes no pupils where visible, sharp, anchor scale,
centered, margin>0 (>=20 preferred). ONE magenta key (R>140,G<90,B>100 ->
alpha0). NO palette/smooth/resample/warp/flood/crossfade/hand-fill. Gate
staged via gate.py with asset .gate.json sidecar copied next to staged
ib-XXX.png. Save rule: GATE PASS + ahash16 dist>2 both anchors (composite
(40,40,50), L, 16x16, bit>mean) + visually midway. 4 image calls used (cap:
1 attempt each, no retries left). Contact A|new|B: contact.jpg; qc.json;
process.py; refs/; gen/; staging/; rejects/. Gate PASS != owner approval.

- ib-233 (y61.875 p-30, y56.25/y67.5): att1 GATE PASS lap=1186.9, cowl mode
  (92,27,92) delta[2,3,2], speckle 0.0022. Bbox x82-711 y53-1157, margins
  L82 T53 R89 B43. ahash16 dist A22 B21 (prior B=0 copy fixed). Visually
  midway: torso width and far-leg separation between wide A (x52-747) and
  narrow B (x140-659). SAVED assets/inbetween-raw/ib-233.png (sidecar
  unchanged), gate re-run on saved asset PASS, sha256
  30cc166a2bbe42353897de005d7120cff0cda8900c8f76da7003690f6f257ec1.
- ib-240 (y140.625 p-30, y135/y146.25): att1 GATE FAIL palette-lock-cowl
  only: cowl mode (47,38,48) delta[43,8,42] (cowl dome rendered dark/
  desaturated, near-invisible vs anchors), lap=504.6 PASS, speckle 0.0000
  PASS. Bbox x136-682 y50-1162, margins L136 T50 R118 B38, ahash16 A12 B9.
  Reject rejects/ib-240-att1.png sha256
  6d0695a333e75eb7c5e6e0bbf8bbc6413ae6981efd44f4672e6ccc69f13a1a8d.
  NOT saved. REMAINING — cowl dome must render full-size bright flat
  RGB(90,30,90).
- ib-243 (y174.375 p-30, y168.75/y180): att1 GATE FAIL sharpness-floor
  only: lap=395.4 <400 (near miss). Cowl mode (90,29,86) delta[0,1,4]
  PASS (red=blue stress worked), speckle 0.0006 PASS. Bbox x52-749
  y46-1158, margins L52 T46 R51 B42, ahash16 A9 B7, visually midway.
  Reject rejects/ib-243-att1.png sha256
  a3cbe9863172773f197e31962251b3c0812c136cce89a252e32b436ed7162c4b.
  NOT saved. REMAINING — same cowl recipe + harder fold/panel/hem line
  detail for lap>400.
- ib-264 (y50.625 p-45, y45/y56.25): att1 GATE FAIL palette-lock-cowl
  only: cowl mode (36,0,33) delta[54,30,57] far too dark, head rendered
  small/shrunk vs anchors, lap=1718.4 PASS, speckle 0.0000 PASS. Bbox
  x44-756 y117-1135, margins L44 T117 R44 B65, ahash16 A23 B18.
  Reject rejects/ib-264-att1.png sha256
  3049e939294167dccb84400d7914e87d62f1663a2e3ee2dc14e3172ee3548c0b.
  NOT saved. REMAINING — full-size head at anchor registration + bright
  flat cowl RGB(90,30,90), blue up at 90.

Result: 1/4 saved (ib-233). Remaining: ib-240, ib-243, ib-264 — fresh
attempts in a new response (4-call cap exhausted here).
— Muse Cape (raw-alpha regen lane)
