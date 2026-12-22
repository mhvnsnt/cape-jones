# Script audit Dec22

Canonical exporter: render_master_proofs.py (master-only). Legacy render_v*/build_* : do not use as source chain; migrate to master/rig.json references.

| script | proof-input? | old-base? | NEAREST? |
|---|---|---|---|
| build_banks.py |  |  |  |
| build_banks_v5.py |  |  |  |
| build_banks_v6.py |  | base-head |  |
| build_banks_v8.py |  | base-head |  |
| build_expression_measurements.py |  |  |  |
| build_libraries.py |  |  |  |
| build_pivots.py |  |  |  |
| fix_eye_quality.py |  | base-head | NEAREST |
| fix_pupil_remnant.py |  | base-head | NEAREST |
| gate.py |  |  |  |
| render_master_proofs.py |  | base-head | NEAREST |
| render_orbit.py |  |  |  |
| render_sheets.py |  |  |  |
| render_v2.py |  |  |  |
| render_v3.py |  | base-head |  |
| render_v4.py |  | base-head |  |
| render_v5.py |  |  |  |
| render_v7.py |  |  |  |
| render_v8.py |  |  |  |
| verdict_mouths.py |  | base-head | NEAREST |
