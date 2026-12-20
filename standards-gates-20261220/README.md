# Cape Jones Standards and Gates — Read Before Every Build

Date: 2026-12-20
Approval: standards approved by Mars 1/1. This folder landed in the repo 0/1 (parent lands it; do not claim it is in the repo until size and SHA are verified on the main branch after merge).

Every agent building Cape Jones reads this before every build, every turn. Plain names only — no internal codenames or batch numbers in titles. A build that breaks a gate is wrong even if it renders, and is rebuilt from the locked source, not patched on the finished picture.

## What each file is

- `README.md` (this file) — what this folder is, when to use it, approval state.
- `STANDARDS-AND-GATES-20261220.md` — the human-readable standards and gates. Each gate has a plain-English name, the rule, why it exists (an approved good example or a bad failure), how it is checked, and PASS/FAIL criteria. Groups: Rig, Movement, Layering, Honesty and labelling, Files and repo, Show and workflow.
- `gates-20261220.json` — the same gates in machine-readable form, for tools and agents.
- `check_gates.py` — the checker. Run `python3 check_gates.py`. It is read-only on source folders and writes only `gate-results-20261220.json` in this folder.
- `gate-results-20261220.json` — the latest checker output: every gate marked PASS, FAIL or NOT_CHECKED with its evidence, plus counts and percentages. A gate is never marked PASS without evidence; manual gates stay NOT_CHECKED until a human checks them.
- `REFER-BACK-INDEX-ADDITION-20261220.md` — the exact entry to add at the top of `REFER-BACK-INDEX-20261101.md` so every agent finds these standards first.
- `TEST-STILL-contact-sheet-copy-from-verified-frames-20261220.png` — a byte-for-byte copy of the existing verified Sunset Punch high-density contact sheet. It is a test still / contact sheet only, not a new render and not a clip.
- `TEST-STILL-LABEL-20261220.md` — the honest label for that test still: where it came from, its size and SHA, and what it is not.

## When to use it

1. Before every build: read the refer-back index top entry, then the gates for the work you are about to do. State which rig, timing source and layer stack the shot uses.
2. Before showing Mars anything: run the checker, fix every FAIL you caused, and label the work honestly (schematic, proof, test still, contact sheet, or real render).
3. Before calling anything done: done means verified by a tool result, a file, or a repo check (size and SHA on the main branch after merge). Started, running, waiting and received-not-verified are said as those words.
4. When a new mistake happens: write it down in plain words where builders will find it, and add or tighten a gate.

## The short version

Approved rigs only (sitting three-quarter default, front rig for front work, locked Blender legs and early arm snap). Knees and toes point the same way. Elbow joins have zero gap. Cape is two parts, legs visible in front of the back cape from the knees down. A clip must really move: at least 12 new poses per second, 24 for action; effects never replace movement; a slideshow is labelled a slideshow. Emblem and costume match the reference image exactly — never invent details. Donor systems give structure and mechanics only; no donor art ships, placeholders are marked do-not-ship. Remove layers, never erase finished pictures. No square crop. Every version is a dated checkpoint, never an overwrite. Nothing important lives only in temporary storage. Work is pushed and verified in the repo before disc cleanup, and our work is never deleted.


## Locked perfect mouth gate — added 2026-12-20 11:20 CST, Mars approved PERFECT

**Clean Mouth Substitution — inner art only, transparent, never black outline, crop, oval, or skin patch.**

Mars, 2026-12-20 11:20 CST: the mouth is PERFECT now. Save that as the way to do it so agents never regress and never do it wrong. This is the new way to make a perfect rig first time.

- Perfect reference: **Cape Jones Applied Dance v1 v2 clean mouth** (`apply-donor-to-rigs-20261220/cape-jones-applied-donor-systems-test-20261220.mp4` and its contact sheet/frames).
- Rule: mouth substitution pieces are the **inner mouth art only**, on a **transparent** background, placed at the mouth position at native scale. The head/face art underneath stays whole.
- NEVER: black outline box/ring around the mouth, square/rectangular/oval crop of the mouth, skin-coloured patch covering the old mouth, erased/inpainted face area, or a mouth piece with baked-in skin/background.
- Why: earlier versions regressed with outline/crop/oval/skin-patch mouths that read as a pasted sticker; the clean inner-art-only transparent substitution is Mars-approved perfect.
- How checked: inspect mouth piece PNG alpha (transparent outside inner art, no opaque rectangle/oval), zoomed still of face, and clip frames; any outline/crop/oval/skin patch = FAIL, rebuild from inner art only.
- PASS: inner art only, transparent, no outline/crop/oval/skin patch, matches Applied Dance v1 v2 clean mouth reference. FAIL: any of those artefacts present.
