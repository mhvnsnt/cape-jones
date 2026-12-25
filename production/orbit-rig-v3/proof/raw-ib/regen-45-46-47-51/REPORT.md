# Raw-alpha GATE-FAIL regen ib 45,46,47,51 — single-panel

Method: anchor refs composited on solid magenta, ONE single-panel 800x1200
generation per ib, midway identity, cowl flat solid uniform RGB(90,30,90)
prompted, tan / white suit purple V / black cape / white eyes no pupils,
sharp clean line, centered margin>=40, distinct midway. ONE magenta key only
(r>140 & g<90 & b>100 -> alpha 0, else 255). No other processing.
Gate: gate.py run on each staging file; only GATE-PASS saved to
assets/inbetween-raw/ (existing sidecars untouched), then gate re-run on finals.

- ib-045 (y106.875 p+60, between y101.25/y112.5 p+60): GATE PASS — saved.
  lap=441.1, cowl mode (88,28,87) delta [2,2,3], speckle=0.0026,
  margins L195 T113 R197 B151, center (399,581), ahash16 dist a/b 25/14.
  sha256 a9c17155e9424fce18b20853e9edc7613385ca68e17cb2e446b7e33101072ca6
- ib-046 (y118.125 p+60, between y112.5/y123.75 p+60): GATE PASS — saved.
  lap=460.5, cowl mode (89,27,89) delta [1,3,1], speckle=0.0040,
  margins L170 T88 R237 B65, center (366.5,611.5), ahash16 dist a/b 12/3.
  sha256 28025eb64001617e750d139101514a77055478f65d8194079c418e2733d49193
- ib-047 (y129.375 p+60, between y123.75/y135 p+60): GATE FAIL — NOT saved;
  previous assets/inbetween-raw/ib-047.png left untouched.
  Sole fail palette-lock-cowl: mode (94,16,103) target (90,30,90)
  delta [4,14,13] tol 12. lap=517.5, speckle=0.0028,
  margins L180 T88 R237 B68, ahash16 dist a/b 6/35.
  Staging reject: proof/raw-ib/regen-45-46-47-51/staging/ib-047.png
  sha256 4fa8f10688889fdee8d24163b697a7d93ba7eb9cd60977b3834ac7dc335df718
- ib-051 (y174.375 p+60, between y168.75/y180 p+60): GATE PASS — saved.
  lap=508.8, cowl mode (91,25,91) delta [1,5,1], speckle=0.0009,
  margins L95 T60 R101 B57, center (397,601.5), ahash16 dist a/b 9/22.
  sha256 36105a3d33603b83b87ac1d0b5c7f0980b5ad5e63d39454421155b9d9702a94e

Gate PASS != owner approval.
— Muse Cape (raw-alpha regen 45/46/47/51 lane)
