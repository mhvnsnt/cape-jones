# Lane sweep audit Dec 21, 2026 — Higgsfield/Flow show-pipeline lane

Disk before: 97G/150G used (65%), 53G free. Scope: higgsfield-anime-pipeline 652K, cape-jones-ep1-genready 28M, cape-jones-ep01-roughcut 32M.
Method: git blob SHA of every local file matched against cape-jones/so-real origin/main; missing landed one commit per repo; landed files re-verified blob-identical in commit, commit ancestor of main (compare API).
Cape commit 5a54d64b601266ccb4ee5e853738c84575ee1dca ; so-real commit 1df935b9858077664996041a17fd782ae67ebfdb

## Already in repo (75)
| local | repo path |
|---|---|
| higgsfield-anime-pipeline/INDEX.md | so-real:docs/higgsfield-anime-pipeline/INDEX.md |
| higgsfield-anime-pipeline/classification.md | so-real:docs/higgsfield-anime-pipeline/classification.md |
| higgsfield-anime-pipeline/free-alternatives.md | so-real:docs/higgsfield-anime-pipeline/free-alternatives.md |
| higgsfield-anime-pipeline/research.md | so-real:docs/higgsfield-anime-pipeline/research.md |
| higgsfield-anime-pipeline/pack/ASTRA_SUPERCOMPUTER.md | cape-jones:docs/higgsfield-anime-pipeline/ASTRA_SUPERCOMPUTER.md |
| higgsfield-anime-pipeline/pack/README.md | cape-jones:docs/higgsfield-anime-pipeline/README.md |
| higgsfield-anime-pipeline/pack/ROUTE_2D.md | cape-jones:docs/higgsfield-anime-pipeline/ROUTE_2D.md |
| higgsfield-anime-pipeline/pack/ROUTE_3D.md | cape-jones:docs/higgsfield-anime-pipeline/ROUTE_3D.md |
| higgsfield-anime-pipeline/pack/STANDING_RULES.md | cape-jones:docs/higgsfield-anime-pipeline/STANDING_RULES.md |
| higgsfield-anime-pipeline/pack/TOOLS_AND_ACCOUNTS.md | cape-jones:docs/higgsfield-anime-pipeline/TOOLS_AND_ACCOUNTS.md |
| higgsfield-anime-pipeline/pack/templates/prompt_template.md | cape-jones:docs/higgsfield-anime-pipeline/templates/prompt_template.md |
| higgsfield-anime-pipeline/pack/templates/shot_manifest.csv | cape-jones:docs/higgsfield-anime-pipeline/templates/shot_manifest.csv |
| higgsfield-anime-pipeline/pack/templates/shot_manifest.json | cape-jones:docs/higgsfield-anime-pipeline/templates/shot_manifest.json |
| higgsfield-anime-pipeline/pack/tools/ingest_clip.py | cape-jones:docs/higgsfield-anime-pipeline/tools/ingest_clip.py |
| higgsfield-anime-pipeline/pack/tools/test_ingest.py | cape-jones:docs/higgsfield-anime-pipeline/tools/test_ingest.py |
| higgsfield-anime-pipeline/so-real-ep1-2d/ASSEMBLY_CHECKLIST.md | so-real:production/ep01-2d-ice-bath-brain/ASSEMBLY_CHECKLIST.md |
| higgsfield-anime-pipeline/so-real-ep1-2d/COSTS.md | so-real:production/ep01-2d-ice-bath-brain/COSTS.md |
| higgsfield-anime-pipeline/so-real-ep1-2d/README.md | so-real:production/ep01-2d-ice-bath-brain/README.md |
| higgsfield-anime-pipeline/so-real-ep1-2d/SHOT_LIST.md | so-real:production/ep01-2d-ice-bath-brain/SHOT_LIST.md |
| higgsfield-anime-pipeline/so-real-ep1-2d/TODAY_FREE.md | so-real:production/ep01-2d-ice-bath-brain/TODAY_FREE.md |
| higgsfield-anime-pipeline/so-real-ep1-2d/shot_manifest.json | so-real:production/ep01-2d-ice-bath-brain/shot_manifest.json |
| higgsfield-anime-pipeline/cape-jones-ep01-2d/ANTI_SLOP_METHOD.md | cape-jones:production/ep01-2d/ANTI_SLOP_METHOD.md |
| higgsfield-anime-pipeline/cape-jones-ep01-2d/ASSEMBLY_CHECKLIST.md | cape-jones:production/ep01-2d/ASSEMBLY_CHECKLIST.md |
| higgsfield-anime-pipeline/cape-jones-ep01-2d/COSTS.md | cape-jones:production/ep01-2d/COSTS.md |
| higgsfield-anime-pipeline/cape-jones-ep01-2d/GREASE_PENCIL_CLEANUP.md | cape-jones:production/ep01-2d/GREASE_PENCIL_CLEANUP.md |
| higgsfield-anime-pipeline/cape-jones-ep01-2d/READINESS_GATE.md | cape-jones:production/ep01-2d/READINESS_GATE.md |
| higgsfield-anime-pipeline/cape-jones-ep01-2d/README.md | cape-jones:production/ep01-2d/README.md |
| higgsfield-anime-pipeline/cape-jones-ep01-2d/SHOT_LIST.md | cape-jones:production/ep01-2d/SHOT_LIST.md |
| higgsfield-anime-pipeline/cape-jones-ep01-2d/shot_manifest.json | cape-jones:production/ep01-2d/shot_manifest.json |
| cape-jones-ep1-genready/FLOW_GENERATION_READY.md | cape-jones:production/ep01-2d/FLOW_GENERATION_READY.md |
| cape-jones-ep1-genready/GENREADY_MANIFEST.json | cape-jones:production/ep01-2d/GENREADY_MANIFEST.json |
| cape-jones-ep1-genready/build_anim.py | cape-jones:production/ep01-2d/proof/build_anim.py |
| cape-jones-ep1-genready/cape-jones-ep01-purple-lot-animated-proof.mp4 | cape-jones:production/ep01-2d/proof/cape-jones-ep01-purple-lot-animated-proof.mp4 |
| cape-jones-ep1-genready/contact-proof.jpg | cape-jones:production/ep01-2d/proof/contact-proof.jpg |
| cape-jones-ep1-genready/make_frames.py | cape-jones:production/ep01-2d/proof/make_frames.py |
| cape-jones-ep1-genready/boards/cj-pl-01.png | cape-jones:production/2d-parking-lot/boards/cj-pl-01.png |
| cape-jones-ep1-genready/boards/cj-pl-02.png | cape-jones:production/2d-parking-lot/boards/cj-pl-02.png |
| cape-jones-ep1-genready/boards/cj-pl-03.png | cape-jones:production/2d-parking-lot/boards/cj-pl-03.png |
| cape-jones-ep1-genready/boards/cj-pl-04.png | cape-jones:production/2d-parking-lot/boards/cj-pl-04.png |
| cape-jones-ep1-genready/boards/cj-pl-05.png | cape-jones:production/2d-parking-lot/boards/cj-pl-05.png |
| cape-jones-ep1-genready/boards/cj-pl-06.png | cape-jones:production/2d-parking-lot/boards/cj-pl-06.png |
| cape-jones-ep1-genready/boards/cj-pl-07.png | cape-jones:production/2d-parking-lot/boards/cj-pl-07.png |
| cape-jones-ep1-genready/inbetweens/ib-01a-breath-in.png | cape-jones:production/2d-parking-lot/inbetweens/ib-01a-breath-in.png |
| cape-jones-ep1-genready/inbetweens/ib-01b-breath-out.png | cape-jones:production/2d-parking-lot/inbetweens/ib-01b-breath-out.png |
| cape-jones-ep1-genready/inbetweens/ib-02a-hand-drift.png | cape-jones:production/2d-parking-lot/inbetweens/ib-02a-hand-drift.png |
| cape-jones-ep1-genready/inbetweens/ib-03a-raise-mid.png | cape-jones:production/2d-parking-lot/inbetweens/ib-03a-raise-mid.png |
| cape-jones-ep1-genready/inbetweens/ib-03b-raise-high.png | cape-jones:production/2d-parking-lot/inbetweens/ib-03b-raise-high.png |
| cape-jones-ep1-genready/inbetweens/ib-04b-click.png | cape-jones:production/2d-parking-lot/inbetweens/ib-04b-click.png |
| cape-jones-ep1-genready/inbetweens/ib-06a-lower-mid.png | cape-jones:production/2d-parking-lot/inbetweens/ib-06a-lower-mid.png |
| cape-jones-ep1-genready/inbetweens/ib-06b-arm-down-turn.png | cape-jones:production/2d-parking-lot/inbetweens/ib-06b-arm-down-turn.png |
| cape-jones-ep1-genready/inbetweens/ib-07a-nod-mid.png | cape-jones:production/2d-parking-lot/inbetweens/ib-07a-nod-mid.png |
| cape-jones-ep1-genready/inbetweens/ib-07b-pupil-half.png | cape-jones:production/2d-parking-lot/inbetweens/ib-07b-pupil-half.png |
| cape-jones-ep1-genready/frames/CJEP01-S01_end.png | cape-jones:production/ep01-2d/frames/CJEP01-S01_end.png |
| cape-jones-ep1-genready/frames/CJEP01-S01_start.png | cape-jones:production/ep01-2d/frames/CJEP01-S01_start.png |
| cape-jones-ep1-genready/frames/CJEP01-S02_end.png | cape-jones:production/ep01-2d/frames/CJEP01-S02_end.png |
| cape-jones-ep1-genready/frames/CJEP01-S02_start.png | cape-jones:production/ep01-2d/frames/CJEP01-S02_start.png |
| cape-jones-ep1-genready/frames/CJEP01-S03_end.png | cape-jones:production/ep01-2d/frames/CJEP01-S03_end.png |
| cape-jones-ep1-genready/frames/CJEP01-S03_start.png | cape-jones:production/ep01-2d/frames/CJEP01-S03_start.png |
| cape-jones-ep1-genready/frames/CJEP01-S04_end.png | cape-jones:production/ep01-2d/frames/CJEP01-S04_end.png |
| cape-jones-ep1-genready/frames/CJEP01-S04_start.png | cape-jones:production/ep01-2d/frames/CJEP01-S04_start.png |
| cape-jones-ep01-roughcut/CJEP01_PURPLE_LOT_cut_v2_tight_sfx.mp4 | cape-jones:production/ep01-2d/CJEP01_PURPLE_LOT_cut_v2_tight_sfx.mp4 |
| cape-jones-ep01-roughcut/CJEP01_PURPLE_LOT_roughcut_v1_silent.mp4 | cape-jones:production/ep01-2d/CJEP01_PURPLE_LOT_roughcut_v1_silent.mp4 |
| cape-jones-ep01-roughcut/MANIFEST_SHA256.txt | cape-jones:production/ep01-2d/MANIFEST_SHA256.txt |
| cape-jones-ep01-roughcut/POST_PRODUCTION_AUTHORING_PLAN.md | cape-jones:production/ep01-2d/POST_PRODUCTION_AUTHORING_PLAN.md |
| cape-jones-ep01-roughcut/PRIOR_CUTS_COMPARISON.md | cape-jones:production/ep01-2d/PRIOR_CUTS_COMPARISON.md |
| cape-jones-ep01-roughcut/ROUGH_CUT_V1_REPORT.md | cape-jones:production/ep01-2d/ROUGH_CUT_V1_REPORT.md |
| cape-jones-ep01-roughcut/frames/cut_v2_contact.png | cape-jones:production/ep01-2d/frames/cut_v2_contact.png |
| cape-jones-ep01-roughcut/frames/roughcut_contact.png | cape-jones:production/ep01-2d/frames/roughcut_contact.png |
| cape-jones-ep01-roughcut/takes/CJEP01-S01_flow_take1.mp4 | cape-jones:production/ep01-2d/takes/CJEP01-S01_flow_take1.mp4 |
| cape-jones-ep01-roughcut/takes/CJEP01-S02_flow_take1.mp4 | cape-jones:production/ep01-2d/takes/CJEP01-S02_flow_take1.mp4 |
| cape-jones-ep01-roughcut/takes/CJEP01-S03_flow_take1.mp4 | cape-jones:production/ep01-2d/takes/CJEP01-S03_flow_take1.mp4 |
| cape-jones-ep01-roughcut/takes/CJEP01-S04_flow_take1.mp4 | cape-jones:production/ep01-2d/takes/CJEP01-S04_flow_take1.mp4 |
| cape-jones-ep01-roughcut/prior/purple-lot-clean-rig_2026-12-14.mp4 | cape-jones:production/2d-parking-lot/clean-rig-cut/purple-lot-clean-rig-test.mp4 |
| cape-jones-ep01-roughcut/prior/purple-lot-v1_2026-11-22.mp4 | cape-jones:production/2d-parking-lot/video/purple-lot-v1.mp4 |
| cape-jones-ep01-roughcut/prior/purple-lot-v2_2026-11-22_REJECTED.mp4 | cape-jones:production/2d-parking-lot/video/purple-lot-v2.mp4 |

## Landed Dec 21 (61)
| local | repo path | commit | verified |
|---|---|---|---|
| higgsfield-anime-pipeline/broadcast-0.log | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/broadcast-0.log | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/broadcast-1.log | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/broadcast-1.log | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/broadcast-2.log | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/broadcast-2.log | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/broadcast-3.log | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/broadcast-3.log | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/broadcast-all.log | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/broadcast-all.log | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/broadcast-list.json | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/broadcast-list.json | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/broadcast-results-all.json | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/broadcast-results-all.json | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/broadcast.log | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/broadcast.log | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/broadcast.py | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/broadcast.py | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/broadcast2.py | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/broadcast2.py | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/broadcast3.py | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/broadcast3.py | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/land-results.json | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/land-results.json | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/land.py | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/land.py | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/land2.py | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/land2.py | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/raw-evidence-snippets.txt | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/raw-evidence-snippets.txt | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/raw-evidence.json | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/raw-evidence.json | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/standing-rules-block.md | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/standing-rules-block.md | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/targets-cape.json | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/targets-cape.json | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/targets-rest.json | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/targets-rest.json | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/targets-test.json | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/targets-test.json | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/targets.json | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/targets.json | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/pack/HEADER.md | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/pack/HEADER.md | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/cape-jones-ep01-2d/shot_manifest.csv | cape-jones:docs/higgsfield-anime-pipeline/worklog-dec16/cape-jones-ep01-2d/shot_manifest.csv | 5a54d64b6012 | True |
| cape-jones-ep1-genready/contact-boards.jpg | cape-jones:production/ep01-2d/lane-archive-dec21/genready/contact-boards.jpg | 5a54d64b6012 | True |
| cape-jones-ep1-genready/contact-frames.jpg | cape-jones:production/ep01-2d/lane-archive-dec21/genready/contact-frames.jpg | 5a54d64b6012 | True |
| cape-jones-ep1-genready/land_api.py | cape-jones:production/ep01-2d/lane-archive-dec21/genready/land_api.py | 5a54d64b6012 | True |
| cape-jones-ep1-genready/land_genready.py | cape-jones:production/ep01-2d/lane-archive-dec21/genready/land_genready.py | 5a54d64b6012 | True |
| cape-jones-ep1-genready/proof-1.jpg | cape-jones:production/ep01-2d/lane-archive-dec21/genready/proof-1.jpg | 5a54d64b6012 | True |
| cape-jones-ep1-genready/proof-10.5.jpg | cape-jones:production/ep01-2d/lane-archive-dec21/genready/proof-10.5.jpg | 5a54d64b6012 | True |
| cape-jones-ep1-genready/proof-13.jpg | cape-jones:production/ep01-2d/lane-archive-dec21/genready/proof-13.jpg | 5a54d64b6012 | True |
| cape-jones-ep1-genready/proof-15.jpg | cape-jones:production/ep01-2d/lane-archive-dec21/genready/proof-15.jpg | 5a54d64b6012 | True |
| cape-jones-ep1-genready/proof-17.5.jpg | cape-jones:production/ep01-2d/lane-archive-dec21/genready/proof-17.5.jpg | 5a54d64b6012 | True |
| cape-jones-ep1-genready/proof-4.jpg | cape-jones:production/ep01-2d/lane-archive-dec21/genready/proof-4.jpg | 5a54d64b6012 | True |
| cape-jones-ep1-genready/proof-6.jpg | cape-jones:production/ep01-2d/lane-archive-dec21/genready/proof-6.jpg | 5a54d64b6012 | True |
| cape-jones-ep1-genready/proof-8.jpg | cape-jones:production/ep01-2d/lane-archive-dec21/genready/proof-8.jpg | 5a54d64b6012 | True |
| cape-jones-ep1-genready/segs/A_wide_breath.mp4 | cape-jones:production/ep01-2d/lane-archive-dec21/genready/segs/A_wide_breath.mp4 | 5a54d64b6012 | True |
| cape-jones-ep1-genready/segs/A_wide_breath.txt | cape-jones:production/ep01-2d/lane-archive-dec21/genready/segs/A_wide_breath.txt | 5a54d64b6012 | True |
| cape-jones-ep1-genready/segs/B_hand_drift.mp4 | cape-jones:production/ep01-2d/lane-archive-dec21/genready/segs/B_hand_drift.mp4 | 5a54d64b6012 | True |
| cape-jones-ep1-genready/segs/B_hand_drift.txt | cape-jones:production/ep01-2d/lane-archive-dec21/genready/segs/B_hand_drift.txt | 5a54d64b6012 | True |
| cape-jones-ep1-genready/segs/C_cape_raise.mp4 | cape-jones:production/ep01-2d/lane-archive-dec21/genready/segs/C_cape_raise.mp4 | 5a54d64b6012 | True |
| cape-jones-ep1-genready/segs/C_cape_raise.txt | cape-jones:production/ep01-2d/lane-archive-dec21/genready/segs/C_cape_raise.txt | 5a54d64b6012 | True |
| cape-jones-ep1-genready/segs/D_click.mp4 | cape-jones:production/ep01-2d/lane-archive-dec21/genready/segs/D_click.mp4 | 5a54d64b6012 | True |
| cape-jones-ep1-genready/segs/D_click.txt | cape-jones:production/ep01-2d/lane-archive-dec21/genready/segs/D_click.txt | 5a54d64b6012 | True |
| cape-jones-ep1-genready/segs/E_shift.mp4 | cape-jones:production/ep01-2d/lane-archive-dec21/genready/segs/E_shift.mp4 | 5a54d64b6012 | True |
| cape-jones-ep1-genready/segs/E_shift.txt | cape-jones:production/ep01-2d/lane-archive-dec21/genready/segs/E_shift.txt | 5a54d64b6012 | True |
| cape-jones-ep1-genready/segs/F_lower.mp4 | cape-jones:production/ep01-2d/lane-archive-dec21/genready/segs/F_lower.mp4 | 5a54d64b6012 | True |
| cape-jones-ep1-genready/segs/F_lower.txt | cape-jones:production/ep01-2d/lane-archive-dec21/genready/segs/F_lower.txt | 5a54d64b6012 | True |
| cape-jones-ep1-genready/segs/G_button.mp4 | cape-jones:production/ep01-2d/lane-archive-dec21/genready/segs/G_button.mp4 | 5a54d64b6012 | True |
| cape-jones-ep1-genready/segs/G_button.txt | cape-jones:production/ep01-2d/lane-archive-dec21/genready/segs/G_button.txt | 5a54d64b6012 | True |
| cape-jones-ep1-genready/segs/H_black.mp4 | cape-jones:production/ep01-2d/lane-archive-dec21/genready/segs/H_black.mp4 | 5a54d64b6012 | True |
| cape-jones-ep1-genready/segs/all.txt | cape-jones:production/ep01-2d/lane-archive-dec21/genready/segs/all.txt | 5a54d64b6012 | True |
| cape-jones-ep01-roughcut/CJEP01_PURPLE_LOT_cut_v2_tight_silent.mp4 | cape-jones:production/ep01-2d/lane-archive-dec21/roughcut/CJEP01_PURPLE_LOT_cut_v2_tight_silent.mp4 | 5a54d64b6012 | True |
| cape-jones-ep01-roughcut/land2.py | cape-jones:production/ep01-2d/lane-archive-dec21/roughcut/land2.py | 5a54d64b6012 | True |
| cape-jones-ep01-roughcut/land_api.py | cape-jones:production/ep01-2d/lane-archive-dec21/roughcut/land_api.py | 5a54d64b6012 | True |
| cape-jones-ep01-roughcut/frames/S01_strip.png | cape-jones:production/ep01-2d/lane-archive-dec21/roughcut/frames/S01_strip.png | 5a54d64b6012 | True |
| cape-jones-ep01-roughcut/frames/S02_strip.png | cape-jones:production/ep01-2d/lane-archive-dec21/roughcut/frames/S02_strip.png | 5a54d64b6012 | True |
| cape-jones-ep01-roughcut/frames/S03_strip.png | cape-jones:production/ep01-2d/lane-archive-dec21/roughcut/frames/S03_strip.png | 5a54d64b6012 | True |
| cape-jones-ep01-roughcut/frames/S04_strip.png | cape-jones:production/ep01-2d/lane-archive-dec21/roughcut/frames/S04_strip.png | 5a54d64b6012 | True |
| lane-sweep-dec21/CONVERSATION_DECISION_LOG_DEC16-21.md | cape-jones:production/ep01-2d/CONVERSATION_DECISION_LOG_DEC16-21.md | 5a54d64b6012 | True |
| higgsfield-anime-pipeline/so-real-ep1-2d/shot_manifest.csv | so-real:production/ep01-2d-ice-bath-brain/shot_manifest.csv | 1df935b98580 | True |
| lane-sweep-dec21/CONVERSATION_DECISION_LOG_DEC16-21.md | so-real:docs/higgsfield-anime-pipeline/CONVERSATION_DECISION_LOG_DEC16-21.md | 1df935b98580 | True |

## Not this lane / refused
- browser_downloads Lucia_V1.1.rar 515M: other lane, untouched.
- No secrets landed.
