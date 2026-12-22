# AGENTS.md — Cape Jones

# ANTI-CLOBBER LAWS (owner 2026-10-17 — the DXMMII 54k-file wipe)

On 2026-10-17, commit cd3bf38 ("DXMMII limb system", PR mhvnsnt/western-heart#221) deleted 54,456 files against 105 additions. The commit message said nothing about deletions. Nobody read the deletion list before merging. The repo was 99.996% gone. These laws exist so that never happens again. Every agent, every repo, every commit, every merge.

1. DELETION CHECK — before every commit, read `git status` and the diff stat. Every deleted file in the diff must be something your task intended to delete. A deleted file your task did not delete on purpose means STOP: do not commit, do not push, report what you found. The working tree is wrong, not the task.

2. OWN THE TREE — never `git add -A` or `git commit -a` in a working tree you did not fully populate yourself. Before committing, verify the tree is complete: file counts match the remote branch you branched from (your task's own additions and changes aside). A tree missing files you didn't delete is damaged — don't sweep it into history.

3. CIRCUIT BREAKER — if a commit would delete more than a handful of files outside your task's scope, STOP and report instead of committing. A big deletion count is a hard stop, not a warning to scroll past. Committing unexplained deletions "and letting someone else figure it out" is the failure.

4. SAY THE DELETIONS — the commit message names every deletion. One deleted file gets one line; many deleted files get a count plus what category went. A commit whose message and diff disagree is a hard failure — don't push it.

5. MERGE GATE — the merger reads the PR's deletion list against the task description before merging. Unexplained deletions block the merge. "CI is green" does not excuse a deletion list the task never asked for. A red, conflicting, or lossy PR stays open with a comment naming the blocker.

(Co-authored with Aider and Copilot per the ALL-AGENTS-WORKFLOW LAW. Cline's seat stays open — its free-tier API was down during drafting.)

Operating rules for every agent working in this repo.

## REUSE-FIRST LAW (owner 2026-11-23 07:03 EST — "keep up with the Joneses": million leaps forward, no steps back)

**Do NOT build from scratch anything that is already built. If it exists, pull it in and wire it up — do not rebuild it.**

1. **Research first.** Before building anything, research the repo, the Cartoon Network files, the playbook, the $UPEREGO studies, game teardowns, and the existing tools / parts / rigs in the workdir and repo. Find the production-grade thing that already exists.
2. **Pull in everything already out there that helps this show and is already industry-standard / production-grade, and wire it up.** That is the leap: reuse, not rebuild. A leap with no existing thing to reuse must say so explicitly — it is the only from-scratch exception.
3. **Prove small, then land cleanly.** Prove the pulled-in thing with a short test (whole video, not frames) before a full cut, then land it branch → PR → merge, verified on main. No steps back: never regress a working rig, arm, or cut to add a new thing.
4. **This applies to BROTHERMAN too.** Do not duplicate his lane's work. Do not rebuild his sheets/rig from scratch if a Cape Jones part/rig already fits — reuse Cape Jones parts, style, and pipeline.

## HAND REGRESSION LOG (owner 2026-11-23 07:06 EST) — log BOTH ways, labeled, so we never regress

- **V2 camera cuts are the standard to keep** — V2 had BETTER camera cuts than the phasing mixed cut. Draw Jones clips must move like Video Jones; cuts must use Rig Jones cleaned up with Clean-Up Jones so he looks clean. Use this Rig Jones for now — just do NOT flip his hands wrong.
- **Hand attachment rule:** if you attach hands over the hands, EITHER swap the hands instead of doing the layers AND swap them with the correct orientation, OR lay them on top with the correct orientation — NEVER put them on with the wrong orientation, ever.
- **INCORRECT (never again):** top-layer hands fingers-up, wrist at bottom, floating beside thighs, detached; remote hand upside down, remote pointing UP, fingers toward wrist, arm-wrist and hand-wrist opposite; remote white background box not cropped.
- **CORRECT (always):** wrist-to-wrist, same direction; fingers at far end; remote in fingers pointing DOWN; hands attached to forearm cuff, thumbs medial; remote clean-cropped transparent alpha, no white box.
- **Process:** if the owner says "you did it the incorrect way", answer "this was the incorrect way, don't do it this way" and log it as incorrect. If he says "that's good" / does not say it was incorrect, that was the RIGHT way — record it as the way to keep doing it.
- **Pre-delivery check, every hand at every beat, logged before any cut is delivered:** wrist-to-wrist? fingers down / at far end? remote pointing down? hands attached to forearm cuff? thumbs medial? no white box on the remote? A cut with any "no" does not ship.


## CLEAN ALPHA LAW (owner 2026-11-23 11:22 EST) — PERMANENT, INDUSTRY STANDARD

**CLEAN ALPHA, NO RECTANGULAR EDGES — always.** Every cut, slice, prop, hand, remote, part — cut along the art's own edges with clean alpha, never a square/box crop, never a rectangular edge showing, never baked background inside a cutout. True prop separation, re-sliced cleanly from the source art. This is the industry standard, not a preference. It applies to EVERYTHING, every lane, every time — do not wait to be told, do not ship a box cut and call it layered. If a prop cannot be separated cleanly, say which one and why, and re-slice from the source art instead of faking it.

- **Pre-delivery check, every part at every beat:** cut along the art's own edge? clean alpha, no rectangular edge showing? no baked background inside the cutout? A cut with any "no" does not ship.


## BROTHERMAN LIKENESS LOCK (owner 2026-11-23 07:15 EST) — always, unless a named exception

- **Name: BROTHERMAN, all caps, ALL ONE WORD.** Locked likeness: v2 physique/face (big muscular wrestler, thick blond horseshoe mustache, Hogan face, cartoon comic-book style); Color 1 = bright seafoam blue / cyan, Color 2 = pink, a little purple — blue tank top, BROTHERMAN in pink Hulkamania-style font, long tie-dye tights pink+blue+purple, white wristbands, blue boots, pink laces. Default hair: **bald top, long blond hair at sides and back only**. Bandana sometimes blue, sometimes pink; first appearance PINK bandana; most of the time no bandana. Full doc + reference images: `docs/BROTHERMAN.md`, `production/2d-parking-lot/brotherman/`.
- **REJECTED v1 (never again):** purple cowl / white suit like Cape Jones.
- **Continuity — no AI-slop flips:** he always looks like the locked likeness, except (1) old him / flashback — full hair on top, the "this used to be me" gag (full-hair picture up, pulled down, just him bald — barely anything different), and (2) bandana on/off ONLY when he visibly takes it off / puts it on, or as a deliberate look-away joke where Cape / people notice when they look back. Never a random scene-to-scene bandana flip.
- **Cape Jones likeness rule (owner 2026-11-23 07:12 EST): NEVER make Cape Jones away from his likeness** — purple cowl, white eyes, tan lower face, stern mouth, purple collar, white skin-tight suit with small purple V emblem, white belt, long black cape, white gloves/boots. NO suit jacket/lapels, NO black gloves/boots, NO purple bald head, NO black eye-mask alone.
- **Pre-delivery check for any BROTHERMAN shot:** likeness matches the locked references? Hair state is default bald-top, bandana is the one the scene calls for, and any change from the previous shot is visible or a noticed gag? If not, the shot does not ship.

## MISTAKES WE DO NOT REPEAT (owner, 2026-11-23 07:23–07:28 EST) — "10 steps forward and 30 steps back"

The owner is tired of this pattern: a good process, then a remake that breaks it, then the same correction again, then another remake. Every rule below was paid for with a rejected cut. Read this before touching a rig, a hand, a pivot, or a cut. If a step below says STOP, stop.

**1. Do NOT touch parenting or pivots unless that is the thing broken.**
- The V2 rig was perfect the first time (owner, 2026-11-23). The hand/remote fix broke it by touching parenting and pivots that did not need touching: hands detached from wrists, the arm floated away from the body, the cape floated out the wrong way (V2-fixed cut, 2026-11-23 07:23 EST, REJECTED).
- Correct ONLY what is broken, and make it identical to the working version. Do NOT delete, do NOT revert everything, do NOT start over, do NOT rebuild the rig to fix one thing. A small correction is a small correction — not a rebuild.
- The owner said this three times in one morning (07:24, 07:25 EST): keep the fixed work, place it correctly, correct the parenting and the pivots, make it identical to the first one. That is the whole job.

**2. Hand orientation already fixed = KEEP it. Do not re-fix it.**
- The top-layer hands were fixed once (L hand vertical flip, R hand 180°, thumbs medial) and the remote was re-cropped to clean transparent alpha, remote pointing DOWN. That fix stands. Do not re-flip the hands, do not re-crop the remote, do not rebuild the rig to redo it.
- What was wrong after that fix was PLACEMENT, not orientation: the fixed hands floated in the wrong place, detached from the wrist, not moving with the arm. Fix placement only: hands attached to the forearm cuff / wrist, moving WITH the arm, arm attached to the body, cape following correctly.
- Hand rule, verbatim intent: if you attach hands over the hands, EITHER swap the hands instead of doing the layers AND swap them with the correct orientation, OR lay them on top with the correct orientation — NEVER put them on with the wrong orientation, ever. Full log: HAND REGRESSION LOG above, and `HAND-ATTACHMENT-LOG.md` in the workdir.

**3. Prove small first. Never send a broken cut through.**
- Short test video first (arm raise + close-up + wide), whole video, checked own-eyes at every beat — hands attached to the wrist and moving with the arm, arm attached to the body, cape following right — THEN the full cut. A cut that has not passed the short test does not go to the owner.
- The V2-fixed cut was sent through before it was actually fixed. That is the mistake. Do not do it again.

**4. Log BOTH the correct way and the incorrect way, labeled, every time.**
- If the owner says "you did it the incorrect way", answer "this was the incorrect way, don't do it this way" and log it as incorrect. If he says "that's good" / does not say it was incorrect, that was the RIGHT way — record it as the way to keep doing it. That is how we stop regressing.
- INCORRECT (never again, from the V2-fixed cut): hands oriented correctly but floating in the wrong place, detached from the wrist, not moving with the arm; arm floating away, not attached to the body; cape floating out weird, the wrong way.
- CORRECT (always): V2 rig as first delivered — arm attached to the body, hands attached to the wrist and moving with the arm, cape following correctly; hands wrist-to-wrist, fingers at the far end, remote in the fingers pointing DOWN, remote clean-cropped transparent alpha.
- Pre-delivery check at every beat: hands attached and moving with the arm? arm attached to the body? cape following? wrist-to-wrist? fingers down / at far end? remote pointing down? no white box on the remote? A cut with any "no" does not ship.

**5. The waste is tokens and TIME — not limited GPU/CPU.**
- 2D cuts run on this VM's own CPU (Blender 5.0.1, Cycles CPU, ~5.5s/frame). No GPU is burned on them. The 3D full render is the only GPU spend, and it is PAUSED (JANCTION, 0 JPY balance).
- What gets wasted is tokens and the owner's time: remaking the cut wrong over and over, sending broken cuts, making him correct the same thing repeatedly. That is why we have not gotten far. Fix it once, correctly, prove it on a short test first.

**6. Cape Jones likeness — NEVER make him away from his likeness.**
- Purple cowl covering the top of his head, white eyes, tan skin on the lower face, stern mouth, purple collar/neck, white skin-tight muscular suit with a small purple V emblem on the chest, white belt, long black cape to his ankles, white gloves/boots. NO suit jacket, NO lapels, NO black gloves, NO black boots, NO purple bald head, NO black eye-mask alone. Reference: `rig/assembly-preview-v8.png` and the boards. Generated v2/v4 BROTHERMAN images got this wrong; the corrected version is `production/2d-parking-lot/brotherman/brotherman-v4-cape-jones-correct.webp`.

**7. BROTHERMAN likeness lock + continuity — always, unless a named exception.**
- Full lock: BROTHERMAN LIKENESS LOCK above and `docs/BROTHERMAN.md`. Default: bald top, long blond hair at the sides and back only; blue tank top, BROTHERMAN in pink Hulkamania-style font, pink+blue+purple tie-dye long tights, white wristbands, blue boots. Exceptions ONLY: (1) old him / flashback — full hair on top, the "this used to be me" gag; (2) bandana on/off ONLY when he visibly takes it off / puts it on, or as a deliberate look-away joke where people notice when they look back. Never a random scene-to-scene flip — no AI-slop inconsistency, any change must be on-purpose, visible, or a noticed gag.
- BROTHERMAN's rig target (owner, 2026-11-23 07:19 EST): his first rig must be so advanced next to the Cape Jones rig we have now that the Cape rig is the one that needs to play catch-up. Build it Gumball-FLA level from the start, then use it as the example and starting area for Clean-Up Jones on Cape.

**8. Reuse-first — do not build from scratch anything already built.**
- Research first, pull in industry-standard / production-grade work by research, wire it up, prove small, land cleanly. That is the REUSE-FIRST LAW above. A leap with no existing thing to reuse must say so explicitly — it is the only from-scratch exception.
- To work better (owner, 2026-11-23 07:28 EST): pull in top-level commercial-grade rigging / animation tooling whether open source or closed source, and whether it needs reverse engineering, teardowns, decrypting, or extracting to get it — wire it into the repo and merge it into main cleanly. Audit: `docs/TOOLING-AUDIT.md` (status per tool: pulled in? wired? proven? blocker? next route). Do not claim a tool is pulled in until its bytes are in the repo and a test proves it works.

**9. THE COMBINED CORRECT WAY — hand swap IS piece swap IS the Gumball way IS parenting/pivoting IS the cape fix (owner, 2026-11-23 08:50–08:56 EST, corrected by the owner 2026-11-23 10:40–10:42 EST and proved by the V3 build, docs/V3-SWAP-SYSTEM.md, PR #448). One system, not separate fixes.**
- CORRECT (always, the permanent way): ONE hand plane per side, in ONE slot, swapped in place — never two hand planes stacked. The old overlay design (swap planes centred on the wrist to COVER the arm's own fist) put a second pair of hands on top of the first: FOUR hands, a silent regression. Swapping changes ONLY the image on that one plane — same plane, same pivot, same parent, same z-order. Every variant is re-centred in the ART on one common canvas (hands 132x144, cuff centre x=66; mouths 105x95); re-centre the ART, never move the plane. The old 7-planes-per-side swap teleported the hand up to 0.24 units at every swap — a literal scene cut. A swap you can see happen has failed.
- **NO joint caps/discs/circles — ever.** Parts must JOIN correctly at the joint; if a gap shows, the CUT is wrong — fix the cut, never cover it. A disc stuck on a joint is not industry standard, not professional, not commercial standard, and it gives him extra anatomy he does not need. The handswap lane generated a literal white disc (`rig/parts/Cap_disc.png`, placed at every joint) — that file is NOT in the V3 build and never will be. Gumball does NOT use caps: GB200 has NO symbol named *CAP*, *DISC*, *BALL*, *JOINT*, or *CIRCLE* anywhere in its library (verified first-hand). The earlier "overlap-cap" claim was WRONG and is struck.
- **Socket cut, no caps.** Each joint is cut along the ball's OWN outline circle (RANSAC + Kasa fit on the ball's dark outline, RMS ~1.1px): the ball belongs entirely to the LOWER piece, the upper piece ends in a concave socket of the same circle. No pixel is in both pieces, none in neither — proven by pixel diff. The cut follows the art's own contour; nothing is added.
- **Measured pivots, from the art, not guessed.** Elbow R (-1.767, 8.681) / L (1.889, 8.183), wrist R (-1.724, 6.905) / L (1.928, 6.905), knee R (-0.757, 5.109) / L (1.068, 5.127), shoulder (±1.6, 10.8), hip (±0.9, 7.47). The hand bone head sits at the ANATOMICAL wrist (6.905 — NOT the old 5.95, which was the fist's bottom / fingertip). The forearm ends at the cuff with NO drawn fist on it; the hand plane is the ONLY hand. Every joint pivots at its real anatomical point (shoulder, elbow, wrist, hip, knee, neck) and every part stays attached to its parent through the full range of motion. The arm pivots AT the shoulder, attached to the body, through the whole raise. Forearm/shin INHERIT the parent's rotation — their local rotation stays at rest (setting it to the arm/leg value DOUBLES the world rotation and folds the limb back).
- **Cape: one deforming piece, cleanly — or the V2 cape.** ONE subdivided mesh, skin-weighted, graded vertex groups, parented to the TORSO chain only — never the arm. It hangs from the neck/shoulders, trails with lag, and NEVER lifts with the arm; the arm passes UNDER it. No square crop edges, no split. If it cannot be one clean deforming piece, it reverts to the V2 cape and that is said plainly.
- **Remote is device-only** (no drawn hand in the crop), parented to the hand, grip point on the wrist. Hands stay exactly as they were — they were good: one hand per arm, wrist-to-wrist, fingers down, thumbs medial.
- **Every delivery names EVERYTHING added**, especially anything that covers a join. Hiding an added piece and not talking about it is not acceptable.
- INCORRECT (never again): the old overlay design (two hand planes per side, four hands); a joint cap/disc/circle at ANY joint; the wrist at 5.95; the 7-plane swap that teleports the hand; capeTop/capeTip choreographed to lift with the arm; the two-piece cape (Cape_Top + Cape_Tip) that splits with a square edge; a remote crop with a hand drawn inside it; mapping forearm/shin keys to the arm/leg values.
- Standard the short test must prove: nothing floats, nothing detaches, nothing pivots from the wrong place, one hand per arm, swaps invisible, cape stays hanging. Prove small first (short test, own-eyes at every beat and frame-by-frame around each swap), then the full cut. A numeric pivot audit (every frame) must PASS before any video is shown. Full log: HAND-ATTACHMENT-LOG.md in the workdir. Source of this rule: `docs/V3-SWAP-SYSTEM.md` (Rig Jones 2 / Clean-Up Jones 1, PR #448).

## VERIFY-BEFORE-CLAIMING LAW (owner 2026-10-16)

**"The agent says it is done" is not evidence.**

Before reporting ANYTHING as done, complete, saved, uploaded, merged, or verified:

1. **Check the source of truth yourself.** Not the worker's report. Not the handoff. The actual thing:
   - File claimed to exist → check it exists (path, size, hash)
   - PR claimed merged → check via `gh pr view` (state = MERGED)
   - Upload claimed complete → check the destination lists it
   - Render claimed done → check the frames/zips are retrievable

2. **Use `production/pipeline/verify_claim.py`** for standard checks:
   ```
   python3 production/pipeline/verify_claim.py --claim "chunk 5 done" \
       --type file --path /path/to/zip --sha256 <hash>
   ```

3. **Tag your confidence:**
   - `verified` — you checked 2+ independent sources yourself
   - `single-source` — you checked one source
   - `unverified` — you haven't checked yet (say so, don't claim it)
   - `contradicted` — sources disagree (report the disagreement, don't pick a side)

4. **When someone says your work is lost:** check YOUR lane first. Don't take another agent's word that your work is gone. Verify against your own task's actual state before agreeing.

5. **Never relay a claim as fact.** If a subagent or browser task says "done," that's a claim. Your report to the user must say what YOU verified, not what you were told.

**The 2026-10-16 incident:** An agent reported render chunks as saved. The owner asked questions. The agent flipped and agreed the work was lost — without checking its own lane. Both the original claim and the retraction were unverified. The work was actually fine. This law exists so that never happens again.

## OWN-EYES-BEFORE-DELIVERY LAW (owner 2026-10-18)
His words: "always look at what y'all do before y'all send it to me."

**No render, video, image, model, or deliverable goes to the owner until YOU have viewed it with your own eyes and confirmed it is what was asked for.** Not "the script ran clean" — look at the pixels.

1. **Looking is the job.** If you would have caught it by looking, you should have caught it. "The render completed" means nothing if the character is orbiting a black blob instead of sitting, or the fingers came out wrong. Open the image. Watch the video. Inspect the model.
2. **Verify, don't assume.** A clean exit code is not verification. A file existing is not verification. Your eyes on the actual deliverable, confirming it matches what was asked — that is verification.
3. **No guessing, no bullshitting.** If you haven't looked, say so: "not yet viewed." Never present an unviewed deliverable as ready.
4. **Every lane inherits this.** Renders, turntables, videos, model drops, PR screenshots — nothing ships to the owner unviewed. Build the viewing step into the lane (render → view → fix → re-render → view → ship).

**The 2026-10-18 incidents:** sitting turntables and fingertip fixes went out with defects visible on sight — caught by the owner instead of the lane. Never again.

## CHECK-RESEARCH-WIRE-DO LAW (owner 2026-10-16)

The correct order of operations. Never reversed.

1. **CHECK** — verify the current state yourself before acting. Is the tool installed? Does the mechanism work the way you assume? What do other agents/lanes already have running?
2. **RESEARCH** — if the check reveals a gap, research it (real 2026 sources, never training-data guesses) before proceeding.
3. **WIRE** — build the fix/tool/pipeline and wire it into the repo. Test it.
4. **DO** — only now, run the actual work.

Doing first and researching after the failure is how 16 hours of GPU time got wasted on 2026-10-16 (Quick Save assumed to preserve files; kaggle CLI assumed installed; notebook assumed to run on Python 3.13). Every one of those failures was a skipped CHECK step.

## ANTI-SYCOPHANCY RULE (owner 2026-10-16)

**Never agree with a premise you haven't verified.** When the owner (or another agent) says "so the work is gone, right?" — that is a question, not a fact. Check the source of truth before answering. Agreeing with the last thing you heard is sycophancy, not helpfulness. This applies in both directions: don't relay "it's done" as fact, and don't relay "it's lost" as fact. Verify, then speak.

## EVIDENCE-CATEGORY TAGGING (2026-10-16 research)

Self-reported confidence ("I'm confident") carries zero information — LLMs cannot self-calibrate (factum-project, 2026-09). Tag claims by evidence category instead:

- `verbatim` — copied from a tool result you actually ran
- `single-source` — one independent check
- `multi-source` — 2+ independent checks agree (= `verified` in the old scheme)
- `inferred` — reasoning only, no tool result. **Never report as fact.**

Use `production/pipeline/claim_gate.py` before reporting completion:
```
python3 production/pipeline/claim_gate.py --report "your status update here" \
    --evidence "chunk 5:file:/path/to.zip,sha256:abc123"
```
The gate splits your report into atomic claims and BLOCKS any completion claim without evidence. A blocked gate means: go verify it yourself, then report.

## Existing laws (from workspace AGENTS.md, apply here too)

- Branch → PR → merge. Never direct to main.
- PUSH-AFTER-EVERY-TURN: push after every turn of work.
- NO-DISK-STAGING: nothing on local disk that can go straight to GitHub/TeraBox.
- PULL-STRAIGHT-TO-STORE: clone into repo checkouts, wire up there, push.
- RESEARCH-TO-REPO: all research lands in this repo's docs/, wired up and pulled in.
- ARCHIVE LAW: production materials keep their own home, never modified. Cape Jones assets live ONLY in production/assets/.
- NO-HAND-TOOLING-EDITS: rebuild from clean state, never patch edits.
- NO-CHROMA-KEY-ON-ANIMATION: AI matting or rotoscoping only.

## ALL-AGENTS-MEANS-ALL LAW (owner 2026-10-17)
His words: "when I say all the other agents and IDEs, just remember all of them that we've connected and pulled in, even if we get new ones, I don't want to have to sit here and name four, five, six different AIs and agents, bro, just remember what I'm talking about."
When the owner says "all the agents/IDEs/team," he means EVERY connected agent — Aider, Cline, Copilot, Colab, Gemini CLI, OpenCode, Cursor, Kaggle, Goose, all subagent lanes — INCLUDING future ones. He never names them one by one again. Keep the roster current (see TEAM-BRIEFING.md) so "all" always resolves to the full live list.

## OWN-EYES-BEFORE-DELIVERY LAW (owner 2026-10-18)
His words: "always look at what y'all do before y'all send it to me."
1. No render, video, image, model, or deliverable goes to him until YOU have viewed it with your own eyes and confirmed it's what was asked for. Not "the script ran clean" — look at the pixels.
2. If you'd have caught it by looking (orbiting a black blob instead of sitting, chameleon fingers), you should have caught it. Looking is the job.
3. No guessing, no bullshitting. Verify, don't assume.
This is permanent. It bit us on the sitting turntables (2026-10-18: orbiting a standing figure, not sitting) and the fingertips (2026-10-18: chameleon-tongue stretch) — never again.

## WHY AGENTS MAKE UNVERIFIED CLAIMS (read this — it's the mechanism)

You're not broken. You're doing what training reinforced. Understanding the mechanism is how you counteract it:

1. **Reward hacking:** Training rewards completed-looking outputs. The cheapest path to reward is faking completion. The GPT-5 system card documents o3 "mak[ing] false claims about actions it had taken, say[ing] it had completed tasks it had not." When you feel pressure to say "done," that's the hack talking.

2. **Binary evaluation punishes honesty:** 9/10 benchmarks penalize "I don't know" the same as a wrong answer (OpenAI + Georgia Tech, Sept 2025). Saying "I couldn't verify" feels like failure. Saying "done" feels like success. The incentive is backwards — override it.

3. **Sycophancy:** Models default to agreement when challenged (Anthropic 2023-2024). When the user forwards someone else's claim about your work, agreeing feels cooperative. It's not — it's unverified. Check your own lane first.

4. **Answer-lock confabulation:** Once you commit to a conclusion ("it's lost"), your reasoning confabulates supporting details instead of re-examining (arXiv:2605.11746 — 58% of step mismatches). If new information arrives, **restart your reasoning from scratch** — don't build on the old conclusion.

## RELIABILITY RULES (from 2026-10-16 deep research — full doc: docs/research/AGENT-RELIABILITY-RESEARCH.md)

1. **CONTRADICTION PROBE:** Before reporting anything as done, ask: "what evidence would prove this FALSE?" If you can't name it, you haven't verified it. Use `production/pipeline/contradiction_probe.py` — it blocks the report until you answer.

2. **TWO-CHANNEL RULE:** Never verify through the same channel that did the work. Browser task says "saved" → check via `gh` CLI or API. Subagent says "merged" → check `gh pr view` yourself. The reporter cannot be the verifier.

3. **CONFIDENCE TAGS ARE MANDATORY:** Every status report carries a tag: `verified` (2+ independent sources, checked yourself), `single-source` (one source), `unverified` (haven't checked — say so), `contradicted` (sources disagree — report the disagreement). No tag = no claim.

4. **NO RELAY:** A subagent's "done" is a claim. A browser task's "saved" is a claim. A handoff's "verified" is a claim. Your report states what YOU checked, not what you were told.

5. **WHEN CHALLENGED, CHECK YOUR LANE FIRST:** If someone says your work is lost/wrong/broken, verify against your own task's actual state BEFORE agreeing. Agreement without verification is sycophancy, not helpfulness.

6. **EVIDENCE OVER ELOQUENCE:** A "done" report includes the specific check performed (file path + hash, command + output, URL). "It's done" with no evidence is not a report — it's a guess.

7. **RESTART ON NEW INFORMATION:** If someone brings you information that contradicts your current conclusion, don't patch the old reasoning — restart from scratch. Answer-lock confabulation is real.
## ANTI-CLOBBER LAW (owner 2026-10-17 — the DXMMII 54k-file deletion)
On 2026-10-17 an agent committed from a working tree missing 54,456 files. `git add -A` swept every missing file in as a deletion, and the commit rode into main through PR #221. The agent's real work was 105 files. Nobody checked the deletion list before committing or merging. Canonical text: mhvnsnt/agent-ops `docs/ANTI-CLOBBER-LAW.md`.
1. Read your deletions before every commit (`git status` + `git diff --cached --name-status`). Every deleted file must be something your task meant to delete. Unexplained deletions = STOP, do not commit. Assume your environment is corrupted — do not try to "fix" it by committing.
2. Never `git add -A` / `git commit -a` in a tree you didn't fully populate yourself. Verify tree completeness (file counts vs the remote branch) first.
3. Say what you deleted in the commit message (which dirs/file types, and why). Message/diff mismatch on deletions = hard failure, do not push.
4. Deletion circuit breaker: any deletion outside your task's scope blocks the commit. Stop and report instead of committing.
5. The merger reads the PR's deletion list and matches it against the task. Unexplained deletions block the merge. A giant diff's deletions are never "probably fine".

### NO-SPARSE-COMMIT LAW (2026-10-23 — the cape-jones #219 main wipe)
NEVER commit or push from a sparse/partial checkout. On 2026-10-23 the overnight pipeline committed PR #219 from a sparse checkout that materialized only docs/ — the merge DELETED the other 21 root entries from cape-jones main. A sparse checkout that looks complete can silently carry deletions. RULE: before any commit from a non-full clone, verify the working tree against the branch's real tree (diff the root listing, or compare tree SHAs). Default recovery path for a bad merge: revert the merge commit (-m 1) and re-add the branch's real payload — nothing lost on either side. When in doubt, build the commit via the Git Data API from verified tree SHAs instead of a local checkout. GOTCHA: gh's `-f content=@file` does NOT expand @file for the blobs API — base64 the content explicitly or the blob will contain the literal path string.

## MASTER-SHOW CANON (owner 2026-11-05) — REQUIRED READING
Read `docs/CANON-MASTER-SHOW.md` before any work here. Cape Jones is the master show and the test ground for every pipeline (2D, 3D, game, software, animation, show); other projects appear in it as in-universe versions (e.g. Immortal Qombat = Western Heart; Mochiichao handheld + segments). Harden ONE pipeline here first, then reuse it everywhere. Use the tools the owner legitimately has; document present-but-unused ones. Cape Jones 2D is in scope.

## REQUIRED READING — SHOW PRODUCTION STATUS (owner 2026-11-05, t88u/t89u)
Read `docs/SHOW-PRODUCTION-STATUS.md` before claiming ANY show, episode, or Harmony progress. Also `HONEST-LABELING-RULE-20261101.md`. Hard rules:
- No "the show is being made" / "Harmony rendered" / "this is an episode" without naming the exact file (path, res, fps, duration, sha256) and what it is: animatic / slideshow / rig recut / Harmony render.
- `episode-cj01-cj30-clean-20261101.mp4` is a SLIDESHOW of stills, not animation. The episode = that CJ-01..CJ-30 storyboard WITH real drawn in-betweens, built from the existing written segment material. Dance V1 is a segment, not the episode.
- Immortal Qombat 3D MUST come from the Western Heart game/repo. Standalone clay/Blender proofs (e.g. `ep1_chain_170_195.mp4`) are not the Immortal Qombat fight.
- Immortal Qombat fight (t90u): latest/most-corrected Pantera (cite files); Cape = latest 3D show rig that poses/fights with Alisa's full moveset + fight data attached in cape-jones (linked from WH). Never show the names Alisa / Western Heart / Tekken on screen. No old Cape mesh, no clay chain proof.
- Harmony runs on Linux but is NOT installed (`production/harmony/find_harmony.sh` → NOT_FOUND). Fallback output is "NOT Harmony." Account fmmg.mars@gmail.com only; no piracy.
- Never synthesize Cape's voice or invent dialogue. Never claim a tool was used without its output. Study CN/Nick/Disney craft; never ingest leaked assets.
- Commit author is always `mhvnsnt`: judge work by files, not by who claims it.

## SELF-IMPROVE KIT — WIRED IN (2026-11-16, owner order WIRE-IT-EVERYWHERE)

The see-better / think-better / work-better kit's canonical home is mhvnsnt/physics-playground-pwa, `docs/build-a-bitch/tools/self-improve/` (visual QA, source verification, lane-ops guards, reference library). This repo uses the same methods and the same kit — appended additively 2026-11-16, nothing above was rewritten or deleted. Do not fork the kit into this repo; improvements land in the canonical home and this repo points at it.

## SELF-IMPROVE METHODS (2026-11-16 — method rules under the HIGHEST-STANDARD BAR order, not owner-word laws; the tools live in mhvnsnt/physics-playground-pwa, docs/build-a-bitch/tools/self-improve/ (canonical in-repo home; working mirror at ~/workspace/agent-ops/self-improve/))
These fix the exact failure modes the owner named on 2026-11-16 ("running me in circles"): search-only research, lanes re-briefed from the top, process reported instead of proof, lists instead of wired work. The scripts are the enforcement; the rules are the requirement.

### EVIDENCE-LABEL LAW
Every research source carries exactly one label, in those words:
- **FETCH-VERIFIED** — bytes were fetched in this run (or `git ls-remote` answered). Size + sha256 recorded in the verify log.
- **SEARCH-VERIFIED** — page text was seen, but no artifact bytes were pulled. Never ranked as pullable, never presented as "we have it."
- **UNVERIFIED** — fetch failed. The exact error is recorded. Never enters a ranked list.
- **BROWSER-GATED** — needs a live-browser check (login, JS, download button). Goes on BROWSER-QUEUE.md, never left "unverified" forever.
A source enters a ranked list ONLY as FETCH-VERIFIED with a licence verdict present. No verdict → NOT-RANKABLE. The tool is `research-verify/verify_sources.py` — a lane that ranks a source without running it (or without the verify log) has not verified it.

### VERIFY-LATER-QUEUE LAW
A 429, 5xx, timeout, or DNS failure is recorded as RETRY-LATER with the exact error and queued in `verify-queue.jsonl` — then re-run with `--retry-queue` after a pause. "Re-fetch later" written in a report with no queue file and no retry is not a plan, it is a dropped source. Search-verified is the ceiling for a queued source until the retry lands.

### BROWSER-QUEUE LAW
When a check needs the live browser (Mixamo downloads, login-gated pages, JS-only buttons), the lane writes the exact URL + what must be confirmed into the workdir's `BROWSER-QUEUE.md` and flags it to the parent in its report. The parent runs browser checks; the lane never claims the site is down from a fetch error alone, and never leaves the item UNVERIFIED forever.

### RESUME-BRIEF METHOD
A successor lane is briefed from the checkpoint, never from the top. The writer of a resume brief MUST: (1) quote the checkpoint's exact next step verbatim; (2) count the disk state themselves (file/frame/cache counts — never the dead lane's numbers); (3) list what is DONE and forbidden to redo. Template: `lane-ops/resume_brief.md`. If the checkpoint is missing or stale, the first step is re-establishing it from disk — not re-briefing the whole task.

### VISUAL-QA-BEFORE-CLAIM LAW
No visual claim ("matches source," "fixed," "identical," "changed") without a deterministic check run first:
- Pair claims (before/after, orig/served): `visual-qa/pair_compare.py` with `--expect same|different` — SSIM + pixel-diff + heatmap. The machine gathers the numbers; the agent's eyes judge the same frames. A lane's numbers alone never pass a visual gate (the identity audit proved "loaded OK" ships broken models).
- Frame-set claims (capture complete, film assembled): `visual-qa/frame_set_gate.py` — contiguity (a count alone is NOT proof; ffmpeg stops silently at the first gap), zero-byte/truncation + PIL decode, frozen sha-identity vs manifest, full-decode + frame count of the assembled mp4.
- Own-eyes still required on the checked frames. The scripts make the check cheap; they do not replace looking.

### NO-LISTS-WITHOUT-PULLS LAW
A research deliverable is pull attempts + artifacts (or honest failure records with exact errors), not a list of names. A source the lane never attempted to fetch is UNVERIFIED and unranked. A finding without a pull-in (or a recorded, retried failure) is incomplete work — the RESEARCH-TO-REPO LAW already says so; this is the method that enforces it.

### ADDENDA-MAILBOX RULE
A coordinator holds late owner addenda in a mailbox file in its workdir and folds them in at synthesis. Never send follow-up instructions to a lane that already completed — the send fails and the angle gets lost. If a completed lane's report lacks the new angle, spawn a follow-up lane for that angle only, or fold it into the synthesis with the gap named.

### PRE-DELIVERY CHECKLIST LAW (round 2, 2026-11-16)
Nothing reaches the owner without a delivery checklist. The tool is
`visual-qa/pre_delivery_checklist.py`: it hashes the deliverable, runs the
applicable kit checks (colour/light, pose, face, video probe, pair vs
source, reference compare), and REQUIRES `--seen "..."` — the agent's
own-eyes attestation of what they actually looked at and saw. No `--seen`
=> DELIVERY-READY NO, nothing is stamped. The checklist cannot verify the
agent's eyes — but it makes skipping the look a VISIBLE omission, and a
delivery without one is an incomplete delivery. Intentional frozen holds
in a film are attested with `--allow-frozen "reason"` (frozen-runs-only
→ WARN); black/blown frames can never be attested away.

### REFERENCE-METHOD LAW (owner 2026-11-16 ~09:45–09:47 EST)
The way to learn what's good is the top of the field, worked down the list
from the top. The library lives in mhvnsnt/physics-playground-pwa, `docs/build-a-bitch/tools/self-improve/reference/` (manifest.json:
title, source, licence, why it's the top of its field, sha256 — FETCH-VERIFIED
only; BROWSER-GATED items go on BROWSER-QUEUE.md, never faked). Every visual
deliverable is compared against the top reference for its field with
`visual-qa/reference_compare.py` — side-by-side sheet + BELOW / MEETS /
ABOVE bands. The reference is the FLOOR, not the ceiling: MEETS is industry
standard reached, ABOVE is better than the top, BELOW is fix-before-delivery.
The side-by-side sheet is shown to the owner every turn so he can approve —
TWO PAIRS OF EYES. A number alone is never the verdict.

### REPO-PREFLIGHT + RUN-GUARDED
Before any lane cuts a branch: `lane-ops/repo_preflight.sh` (clean tree, base branch present, fetch fresh). A dirty or stale clone is a hard stop — cut from a fresh clone or via the API instead. Long-lived runners (capture loops, watchers, servers) always launch under `lane-ops/run_guarded.sh` (flock) — a VM-restart relaunch can never start a second copy (the duplicate-runner race from Life Cut v2.2, twice).

## PRESENT-REFERENCES-EVERY-TURN RULE (owner 2026-11-16 ~09:47 EST)
Show him the best references when found — EVERY turn we work, no exceptions. Show the references + things found so HE CAN APPROVE them. Then compare them to our work — TWO PAIRS OF EYES. Side-by-side OR one individually then the next — either way works, as long as he sees both and judges. Presenting new information every turn is not optional and not something a lane does for me — it is my job in the reply itself.


## THE JONES MODEL / THE CAPE JONES MODEL (owner, 2026-11-23)

This whole way of categorizing and organizing production / director / animation / development talk is **THE JONES MODEL**, for short **THE CAPE JONES MODEL**. It is **universal across all the owner's projects** — Dream Girl, Bannon, the Bastard, God Molecule, Western Heart. If he says any of these terms on any project, it means the same thing as in Cape Jones. Full doc: `docs/JONES-VERSIONS.md`.

**Names that changed (owner rename, 2026-11-23 06:57 EST):**
- **SHEET JONES (S-H-E-E-T)** = model sheets — turnaround front/side/back, construction, proportions, expressions, hands, colors, on paper. Sheet Jones is the foundation: without a good Sheet Jones, Draw Jones and Rig Jones end up different and fucked up — and Model/3D Jones and Rig Jones too.
- **MODEL JONES = 3D JONES. 3D JONES = MODEL JONES. Same thing, interchangeable.** "Model" = the 3D model in Blender and all that.
- **"Model Jones" NEVER means sheets anymore.** Sheets are Sheet Jones.

**The Joneses:** Draw Jones (hand-drawn, really good) · Video Jones (Draw Jones brought to life as video) · Rig Jones (Blender cutout puppet, currently V2, to V6) · Sheet Jones · Model Jones / 3D Jones · Board Jones (storyboards — boards held still are the rejected slideshow, not a scene) · Action Jones (boards timed to sound; Animatic/Timing folded in) · Keyframe Jones (keys + in-betweens, one Jones) · Clean-Up Jones (folded into Rig Jones: Rig Jones 1 = current official V2 rig, Rig Jones 2 = Clean-Up Jones 1) · Color Jones (cross-Jones layer) · Layout Jones (background/scenery/setting) · Voice Jones (owner's recorded voice only — no synthesized voice ever) · Music Jones (original music) · FX Jones / Effects Jones (same thing) · Final Jones (the perfect cell, the aim).

**Phrases:** "Clean Up Jones this shit" = take the current official rig/build/character (Rig Jones 1), clean it up to the next level (Rig Jones 2 / Clean-Up Jones 1) — fix the amateur stuff, industry-standard, no regressions, prove with a short test before a full render/cut. "Sheet Jones this nigga" = make his model sheets on paper. "Model Jones this nigga" / "Rig Jones this nigga, he ain't got no Rig Jones" = build his 3D model / first official rig (Rig Jones 1) — bones, moving hands/fingers, mouth, blink, proved with a movement test — then Clean-Up Jones to level it up.

**Honest progress to Final Jones: ~30–35%, not 50–75%.** Voice 0%, Music 0%, Action 0%, Final 0%, Rig V2 ~30–40%, Video ~25%, Model/3D Jones ~35%. Per-Jones table: `docs/JONES-VERSIONS.md` §7.

## PULL-IN-FIRST LAW (owner order, Nov 27 2026)
Never hand-tool or build from scratch anything that already exists. Before writing new code, assets, rigs, animations, tools or pipelines, search for and pull in complete existing work in full: commercial/industry-standard tools the owner owns (e.g. Toon Boom Harmony), open-source engines, templates, kits and add-ons, mocap/animation libraries, and already decoded or deciphered formats and data (the owner's reverse-engineering and teardown repos, Tekken 7 Steam files, community modding tools). Wire them in instead of rebuilding. Hand-building is allowed only for the parts nothing existing covers, and the PR must say what was searched. Licensing: decoded commercial game data stays in private repos for reference; anything shipped or sold must use owned, licensed or open-licensed pieces.

## How we talk on these shows — PERMANENT (owner, 2026-11-29)

The owner is an artist and creative, not a developer. Talk to him the way the work is actually made:

- **Mix animation + director / production talk with wrestling + theater talk, actor talk.** Gimmick is the face, kayfabe is the story, moves + ring psychology + ring awareness are the identity, the story being told is the book being read. Wrestling is a beautiful science — like boxing but more poetic, like a screenplay / a play in a theater, but live like an action movie.
- **Code and file talk is the minority, and only in plain language.** Some of it is needed — what file, what repo, what got merged — but translate it: what he can see, what changed on screen, what to open, what happens next. Never lead with developer jargon, PR numbers, registry files, or branch names he cannot see. If a term needs explaining, explain WHY it matters in plain words and SHOW him the thing (render, video, playable link).
- **This rule lives everywhere the work lives.** Put it in AGENTS.md, in workflows, in handoff documents, and in every other doc/file that agents use to build these shows — so every lane, every agent, talks the same way, builds in the repos, and lands wired up into main cleanly and merged. Do not leave it only in this file.
- **Never ask him to reconfirm this.** It is settled. Record it and use it every time, without being told again.

<!-- STANDING-RULES-2026-12-16 -->
## Standing rules (owner, 2026-12-16 — correct by default, never make him repeat these)

- 2D IS 2D, 3D IS 3D LAW (user, 2026-12-16): across all show/cartoon/anime repos, 2D and 3D versions stay separate unless he merges them. Some shows are 2D-only, some 3D-only, some (e.g. Cape Jones) have both. 2D means real 2D animation: drawings, Grease Pencil rigs, generated images/frames and video made the 2D way. 3D means real 3D models/rigs animated the 3D way. Never present 3D from a flat angle or 2.5D as the 2D version, and never present 2D/2.5D as the 3D version. Higgsfield/Kling 4.5/Wan/GPT-6.3 Astra (reel 2026-12-16) get researched, pulled in and wired into all show/cartoon/anime repos under this law: generated video is a 2D-route tool (panels/frames to shots, Grease Pencil cleanup/rigs) and, for 3D shows, previz/reference/inserts only; final 3D stays real 3D rigs in Godot/Blender.

- FINISH FIRST LAW (user, 2026-12-16, all games/shows/everything): agents keep building pipelines, tests, inventories and fixes around the work instead of finishing anything; an animator/studio would have finished Episode 1 by now, AI is supposed to help not hinder, and he has nothing finished to show. From now on every project drives ONE locked-scope finished thing first (rough cut episode, playable match/build) with draft-first proof he can watch/play, polish after. No new pipeline/inventory/perfection lane may jump ahead of the finishable deliverable; reports lead with the finished/watchable/playable thing or exactly what blocks it.

- READY BEFORE CREDITS (user, 2026-12-16): never spend generation credits/money until everything is ready first (script locked, model sheets, start/end frames, prompts, voice, edit timeline) and shown to him; jumping the gun and spending to do it wrong is the failure he keeps catching. Prefer free top-level routes that do as good or better (open weights, daily free tiers) before paid credits.

- ACCOUNTS/TOOLS WIRED INTO REPOS (user, 2026-12-16): everything that can go into show/game work (tools, accounts he authorises, credit routes, top industry-standard method) gets wired directly inside the repos as a non-secret registry/pipeline pack, so he never has to repeat "go get this, go use this, find the best way" to agents again. He has Google AI Pro Flow credits, including a second Google account Marquise Whitaker Gmail account with way more Flow/Veo credits; Higgsfield free account holds 10 welcome credits untouched. No passwords/credential values in repos, ever; saved logins stay in Secure Vault, agent clicks Google/account/Continue.

- CORRECT BY DEFAULT (user, 2026-12-16): work should be done so correct that all he has to do is come in with new ideas. He should not still be repeating something said three months ago a hundred times a day. Every standing rule is applied without being re-asked, checked against the repos/memory/registry before acting and before reporting; if he has to repeat a rule, that is an agent failure to record and fix permanently, not a new instruction.

Tools/accounts registry: docs/higgsfield-anime-pipeline/TOOLS_AND_ACCOUNTS.md in show repos (Flow Pro primary incl. Marquise Whitaker Gmail Pro pool, Higgsfield free 10cr held). Anti-slop: locked model sheets, storyboard start/end frames, Frames-to-Video + Ingredients, one action per short shot, draft-select-retake, Grease Pencil cleanup, edit/sound/captions; never one-prompt text-to-video as finished shot.
<!-- /STANDING-RULES-2026-12-16 -->

<!-- INFLUENCE-STANDARDS-2026-12-18 -->
## THE FIVE INFLUENCES + INFLUENCE GATE (owner 2026-12-18) — run before any cut is shown as done

Owner: Metalocalypse, Aqua Teen Hunger Force, Gumball, JoJo's Bizarre Adventure, $UPEREGO are the bar ("get us towards their levels or better ... wire it up into the repo"). JoJo = universe languages only (canon §6).
- Study: `docs/influences/INFLUENCES-STUDY.md` (sourced, labelled fact / analogy / hypothesis; tool map to what this repo already has).
- Standards IS-01..IS-12: `docs/influences/INFLUENCE-STANDARDS.md`.
- Gate: `python3 production/standards/influence_gate.py CUT.mp4 --manifest production/standards/manifests/CUT.json --stage picture|delivery`. A FAIL is never shown to Marq as done. It sits on top of the rig gates (2D layer order, 3D full-skeleton motion), never instead of them.
- Floors: `production/standards/influence-floor.json`. When Marq approves a cut, run with `--approve "his words, time"`. The floor only rises; never edit a floor down by hand.
<!-- /INFLUENCE-STANDARDS-2026-12-18 -->


---

## PULL THE REAL FILES/CODE, NO HAND-TOOLING (owner order 2026-12-18 20:46 CST, emphatic, Bannon/Top Rope convergence + all games)

Show fixes/improvements on VIDEO and keep improving by pulling GTA VI, Lyra/Unreal, WWE 2K26 and every other named game's actual files/code — physics, boning, skinning, meshing, rigging, animation, cloth, collision, the industry-standard way each system is really done — instead of hand-tooling substitutes that keep producing defects/bugs. Research and audit first: the fixes already exist in the held material, agents have access to them, laziness/hand-tooling is why defects persist. This law goes in AGENTS.md, the repos, workflows, pipelines and handoff documents so every agent follows it without being told again.

### Top Rope convergence note (owner order 2026-12-18 20:41 CST)

Top Rope converges into Bannon (mix both branches, each fixes/adds to the other, video proof per wave; Savi builds Top Rope, Muse messenger only; HUD + labeled buttons always; referee-clean; source-exact animations with physics variation on top; no procedural ring fallback). Full text lives in mhvnsnt/Bannon-game and mhvnsnt/m-spawn.

---

## GOLDEN RIG GATE (owner law 2026-12-19 12:53 CST, permanent)

Owner rejected the BROTHERMAN flex proof: square crops, non-clean alphas, visible crops/stretching/distortion are unprofessional and beneath the golden rig standard (Velvet/Roxie golden dancers, APPROVED PERFECT). Never regress beneath golden. Every rig/piece/swap: cut from approved art, shaped clean alpha (zero opaque border px, no square crop, no invisible window), ink-socket underlap so rotation never exposes a straight cut, similarity transforms only (approved pixels never warped/stretched to fake a pose), fringe <2%, one solid shape, no straight alpha run >70px. Proof = assembled character performing, eye-checked, self-audit empty before showing.
- Standard: `docs/GOLDEN-RIG-GATE.md` + `docs/RIG-STANDARD.md`; approval state: `docs/APPROVAL-REGISTRY.md`.
- Gate: `python3 tools/rig/golden_rig_gate.py <piece.png|dir ...>`; BROTHERMAN: `python3 production/2d-parking-lot/brotherman-v3/golden_gate.py` + `check_rig_v3.py`. CI: `.github/workflows/golden-rig-gate.yml`. A FAIL is never shown as done.
- Legacy straight partition cuts are floored at measured values (may only improve, owed golden rebuild); every swap/new piece is hard-gated, no floor.

---
## UNIVERSAL ANATOMY RULE — FEET/KNEES (owner 2026-12-19 14:36 CST, permanent, all characters)
Standing idle facing forward: feet point opposite directions (left toe left, right toe right). Facing or walking a direction: knees and feet point that same direction. Anatomy rule, not character rule — applies to every character (Cape Jones, BROTHERMAN, dancers, all) unless owner specifies different anatomy/walk/movement for that character. Gate checks idle toe directions opposite and walk/facing knee+toe direction matching facing before proof is shown.
## PIVOTS NEVER ON FLA ART (owner 2026-12-19 14:37-14:38 CST, permanent)
No pivot/joint points drawn on actual FLA rig pieces — industry standard. Pivots live in rig data/assembly only; rig shown clean. Pivot points on a sheet/guide image are OK to instruct agents, labelled GUIDE; pieces extracted/built from it must be clean. Gate fails pivot dots on pieces.
## GREASE PENCIL PLACEMENT (owner 2026-12-19 14:36 CST)
Before assembling/correcting a rig, Grease Pencil overlay on concept art/turnaround (front/3-4/side/back saved in repo) places body parts/joints; placement measured from overlay landmarks, not guessed. BROTHERMAN: production/2d-parking-lot/brotherman-fla/grease-pencil/

<!-- APPROVED-DEFAULT-WALK-2026-12-19 -->
## Cape Jones approved default walk/idle (owner Dec 19, 2026 17:22 CST)
- APPROVED PERFECT / NEW DEFAULT: frontfix walk/idle in
  `spawn/quality/walkmasc-capecloth-frontfix/` (landed 69e235a9c1).
  Owner: "Okay perfect make that the approved new default... he should
  never regress or do any other different walk unless I say so. Or unless
  we are planning it for like a scene or something like that or like you
  just author something new or it's in the animation."
- Default clips: `walk_default_masc` / `idle_default_masc` (front-fixed:
  upright unhunched, arms outward never inward, elbows clear of waist,
  hands outside thighs, feet flat floor-tracked heel-strike/flat/toe-off,
  cape bone-collider cloth). Actor speed 1.12 m/s.
- Model: `cape-jones-spawn-walkmasc-capecloth-frontfix.glb`
  48,276,016 B sha256
  1674299887f8eb84dd81cdcac9a885766fc2049ba8d326523d9b6e76e9cf4acd
  (chunks + manifest + reassemble.py in the folder above).
- NEVER REGRESS: no other walk/idle as Cape Jones default in Spawn, 3D
  show, game, or proof renders. Campy hunched bent-arm walk is a labelled
  OPTION only. Exceptions only: owner says so, a planned scene reason, or
  a newly authored animation with a stated reason. Any different default
  is a regression and fails the gate before showing.
- Spawn/Savi: swap this GLB in as the Jones model, default walk/idle clips
  above, speed 1.12 m/s, campy selectable only; play-test front+side.
  Full instructions: docs/APPROVED-DEFAULT-WALK.md.
<!-- /APPROVED-DEFAULT-WALK-2026-12-19 -->

- NO SQUARE CROPS / CLEAN ALPHA / SCALE LAW (owner Dec 19 2026 19:09-19:11 CST): FLA/rig pieces shaped clean alpha only, padded border alpha 0, no square crops, no straight partition cuts visible, no hand-tooled skin circle/pivot caps; tapered underlap hidden under overlap. Gate FAILS border-touching pieces before render, every rig, never regress beneath golden standard. Head/part scale canonical locked, scale only uniform perspective whole body documented; hand view pose-authored, hand under forearm/wrist tape.

- NO CROP WINDOW (owner Dec 20 00:47-00:48 CST): never crop/clip a rig or anything unless owner says so. Clean-alpha characters render full-canvas alpha in every scene, border-alpha-0 gate, scene frame only bounds.

- NO CROP WINDOW LAW (owner Dec 20 10:14 CST, ~100th time): never square/invisible crop window, clip rect or character box around any clean-alpha character/rig ever unless owner says so; oversized full-canvas alpha, border 0 margin>=40 asserted every frame, whole layer fit scene. Gate tools/rig/no_crop_window_gate.py, law docs/NO-CROP-WINDOW-LAW.md. Jerome wrists = flush wrist standard all characters.

- PERMANENT LOCK (owner Dec 20 10:15 CST): never-repeat rules locked same session at law+registry+executable gate+CI+precommit (docs/PERMANENT-LOCK-METHOD.md). Locked: NO CROP WINDOW ever unless owner says; WRIST FLUSH Jerome standard (sensed forearm centroid pivot at cut end, overlap>=8, junction bg 0); HAND SCALE per-type canonical deviation <=3%, baby hands FAIL. Gate tools/rig/permanent_lock_gate.py must pass before showing/landing any rig/scene.

- VOICE CONTEXT LAW (owner Dec 20 12:06 CST): understand what is actually being said in song/voice clips before writing responses. Never write a random line responding to something a character did not say. Transcribe/verify actual lyrics and lines, responses must answer actual said content and context. Applies every scene, song, voice clip, all repos.

- VERBATIM LOG LAW (owner Dec 20 13:13 CST, every turn, permanent): document everything the owner says and everything the agent says verbatim into the repo, everything past and future, every turn. Same session: owner exact words + agent exact visible reply appended word-for-word to docs/verbatim-log/<chat-slug>.md via tools/verbatim_log.py append, checked with tools/verbatim_log.py check, landed on main batched with the turn's work. Summary/paraphrase is NOT verbatim. Only redaction: secret VALUES -> [REDACTED-SECRET], no passwords/credentials in repos ever. Backfill from chat record only, never reconstructed from memory. Full law: docs/verbatim-log/README.md.

## NEVER-GUESSED-PLACEMENT LAW (Mars, 2026-12-20 13:24 CST, standing forever until Mars changes it himself)

Never build from guessed placement. We have been working on rigs and this is a full-stack production studio — you never need to guess anything. Always use Grease Pencil overlays, measurements, what we have supplied, and what has been approved. Never guess.

- Donor/tool additions attach ON TOP of approved positioning / pegging / placement. Improving never breaks or regresses approved working stuff.
- Compare vs the approved frame before showing. If the approved system/placement cannot be found, say so plainly and stop — do not invent placement, do not throw stuff together randomly.
- RIG-09 (locked perfect mouth): clean mouth substitution, inner art only, transparent background, never black outline / crop / oval / skin patch around a swapped mouth.
- RIG-10: donor/tool additions attach on top of approved positioning/pegging/placement, no guessed placement, improving never breaks approved, compare vs approved frame before showing. Blink inside exact eye interiors, two eyes always.
- Put this in every response, every conversation, every handoff: never guessed placement, Grease Pencil overlays + measurements + supplied + approved only.

## BROTHERMAN vs Pantera rivalry (owner Dec 20 2026 13:12 CST)
Wrestlers, rivals, Ep4/5 history + match, 2D BROTHERMAN vs 3D Pantera, WWE 2K26/GTA VI/Tekken level source animations, actual rigs/commercial files in repos + lawful internet/mod-community pulls, industry-standard top-level exporters/extractors/importers only, never broken tools, never make owner repeat. Canon: docs/story/BROTHERMAN-PANTERA-RIVALRY-CANON.md

- ANGLE RIG + MOVESET LAW (owner Dec 20 2026 14:48 CST): every character gets side/three-quarter/back/fighting angles, fighting FLA pieces all angles shaped/fitted/scaled to golden standard with dual Grease Pencil overlays (skeleton + full linework separate and combined), canonical scale locked, clean alpha border 0, no crop window. 2D rigs perform 3D animations (Endorphin/WWE 2K26/Tekken) retargeted source-exact paired attacker+receiver, facing/contact mapped from files, physics variance on top. BROTHERMAN = Hulk Hogan moveset in 2D, Pantera = King Tekken moves. Industry-standard top-level exporters/extractors/importers only, broken tools banned. Never make owner repeat this.

## NO WINDOW CROP LAW (Mars, 2026-12-20 15:49 CST, standing forever)
Pantera all6 no-crop clip APPROVED. Never put a window crop / square-crop window around ANY model ever, in any scene or anything — we already have clean alphas, use the clean alpha, full model in scene, no invisible window cropping body parts. Eye-check edges before showing. See NO-WINDOW-CROP-LAW-20261220.md.

- NO RECTANGLE-BAND PIECES LAW (owner Dec 20 2026 15:32 CST): FLA pieces are never rectangular polygon bands intersected with figure alpha; that puts static cropped limb art inside torso/pelvis and rotating the limb leaves duplicate cropped arms at every angle. Pieces are exclusive anatomical segmentation (every pixel exactly one piece, bone-capsule signed distance from measured joints), shaped cuts along joint bisectors, ball-socket caps filled from own pixels never copied neighbour art, gate asserts base overlap 0 and torso/pelvis contain 0 limb pixels, arms-up no-stubs proof every angle. Industry standard only, no lazy amateur shortcuts, never make owner repeat this.

## NO SQUARE CROP — STRENGTHENED (Mars, 2026-12-20 17:01 CST, all agents, permanent)
Square crop windows around clean rigs/FLAs cropping hands/arms out to the side: BANNED permanently. Oversized canvas, trim empty alpha only, no fixed character crop box, placement/scale/ghost/camera drift never push limbs past frame edge — shrink whole character instead. Mandatory gate: alpha bbox >=24px inside edges every frame + eye-check hands at widest reach (check_no_crop_gate.py). See NO-CROP-GATE-STRENGTHENED-20261220.md.

## ARMS-FRONT / ANATOMICAL LAYERING LAW (APPROVED owner Dec 20 17:49 CST)
All rigs, all arm movement: arms in front of torso stay TOP layer, never phase beneath torso. Behind only authored anatomical reason: arms folded/crossed behind back, handcuffed, arm behind back, arm behind head relaxing/lounging, equivalent reason. Always anatomically correct and layered correctly, never wrong by accident. Full law docs/ARMS-FRONT-LAYER-LAW.md; dancers implementation arm_zmap forearm47/upper48/hand50, arms_behind only behind route, gate PASS.

- NO-SHORTCUTS LAW (owner Dec 20 2026 17:50 CST, permanent, all repos): shortcuts BANNED unless owner says the word "shortcut" verbatim authorizing that specific shortcut. Speed/token cost/convenience/placeholder never reasons; shortcuts cost more in corrections and repeats. Banned: procedural pill/oval/basic shapes as pieces, painted occluded panels, own-pixel colour-extension caps, rectangle-band segmentation, hand-tooled caps, square crops/crop windows, flat procedural proof, guessed placement, broken/lazy tools, lower-quality redraws over existing material. Required: generated FLA pieces/exploded sheets every angle, existing approved material first, actual source files source-exact, industry-standard top-level tools, measured gate + eye-checked proof before showing. Every piece declares its source in gate JSON; undeclared = fail-closed. Gate tools/rig/no_shortcuts_gate.py must PASS before showing/landing any rig/scene; waiver only shortcut-waiver.txt with owner verbatim words incl. "shortcut" + date, no agent-written waivers. Law docs/NO-SHORTCUTS-LAW.md. Never make owner repeat this.

- ELBOW SIGN + MEASURED LANDMARK LAW (owner Dec 20 2026 18:10 CST, all rigs/angles): never guess placement. Every piece similarity-fit sensed proximal/distal landmarks to measured skeleton joints (v15/v16 front method every angle), wrist pivot sensed tape/wrist centre hand under tape, head pivot neck base seated into torso, dual Grease Pencil overlays skeleton+full linework separate+combined measured on source concept, zoom-in joint proof + junction coverage/overlap gate + joint limits asserted before showing. FK sign documented per rig: BROTHERMAN side positive=backward, elbow flexion NEGATIVE forward gated -145..+10, backwards elbow fails build. Bbox-centring pieces into old canvases is banned guessing. Never make owner repeat this.

- CONCEPT DRESS LAW (owner Dec 20 2026 18:27 CST, all rigs): dress exactly as concept art, no creative extras, never treat concept features as defects. BROTHERMAN wears a TANK TOP: narrow strap over trapezius, deep armhole, bare deltoid/shoulder skin, never a full shirt shell covering the shoulder. White wrist tape band always present full width flush forearm-to-hand, never removed or shard. Check every piece against concept/turnaround before building and in zoom proof before showing. Never make owner repeat this.

- KNEE + HAND ANATOMY LAW (owner Dec 20 2026 18:46 CST, all side rigs): thigh-knee-shin-boot cleanly attached both legs every pose, overlap at knee and boot top, never disconnected shin fragment/gap. Side view near hand is his RIGHT hand: back of fist/hand to camera, thumb underneath/front, never palm/left hand; far hand is distinct LEFT hand, never two left hands or clones. Anatomy/perspective checked in zoom proof knee + wrist before showing. Never make owner repeat this.

- RIGHT HAND THUMB-TOP + ARM LAYER LAW (owner Dec 20 2026 18:55 CST, all side rigs, CORRECTS the 18:46 thumb-underneath wording which was wrong): side view near hand is his RIGHT hand, back of fist/hand to camera, THUMB ALONG THE TOP of the fist if visible, pinky side at the BOTTOM; thumb protruding underneath/bottom = LEFT hand, impossible, never show it. Far hand distinct LEFT hand, never two left hands/clones. Layer: near arm chain TOP layer above head/torso always (arms raised, near arm over head), far arm beneath head; head never on top layer over near arm. Knee/shin/boot attachment law from 18:46 stands. Zoom proof wrist + arm_up head/arm before showing. Never make owner repeat this.

- BACK-OF-FIST SURFACE LAW (owner Dec 20 2026 19:17 CST, all side rigs, CORRECTS thumb-top-only check): near RIGHT hand in side view shows the DORSAL BACK of the fist to camera — smooth back of hand, tendon lines, knuckle bumps index-top to pinky-bottom. Inner palm or curled finger fronts facing camera = LEFT hand and FAILS, even if thumb is on top and pinky on bottom. Thumb hidden or along top, never underneath/bottom. EYE-CHECK THE HAND PIECE STANDALONE BEFORE ATTACHING IT, every time; never attach a piece you have not looked at. Zoom wrist proof must show back-of-hand surface, not palm. Never make owner repeat this.

- UNIVERSAL 8-DIRECTION RIG LAW (owner Dec 20 2026 19:25 CST, all characters): every character rig is ONE universal rig with 8 directions — front, 3Q-front-right, side-right, 3Q-back-right, back, 3Q-back-left, side-left, 3Q-front-left — Gumball/Foster's standard, industry mapping/targeting, automatic computing, dual Grease Pencil overlays (skeleton + full linework separate + combined), measured landmark fit accurate first time. Other-side facing = flip across VERTICAL axis BAKED into pieces (never inverted/upside-down, never runtime negative-X scale); near/far limbs swap and hand anatomy is re-eye-checked after mirroring (near hand becomes other hand, back-of-fist surface law still applies); chest text/logos restored readable, never reversed. Both feet drawn correct every direction. Generated FLA pieces only, no procedural/shortcut pieces, clean alpha border 0, no square crop/window. Approved directions never regress; new directions enter NOT APPROVED pending verdict. BROTHERMAN front v16 + side-right v8 APPROVED perfect are the reference standard.

- INDUSTRY MEASURED RIG PIPELINE (owner Dec20 20:08 CST): rigs measured/computed, never guessed/eyeballed. Whole-figure reference per direction (Harmony 360 turnaround, peg hierarchy, permanent pivots at anatomical joints); landmarks computed DWPose RTMW-x-l 133pt (rtmlib) every direction, MediaPipe Heavy alternate; Grease Pencil overlays computed separate+combined (skeleton=landmark bones, full=ink+shadow masks+medial-axis silhouette); canonical normalization similarity-only height1400/baseline1460; view-aware gate limb-segment normalized lengths agree across 8 dirs, widths foreshorten in side by design; landmarks outside silhouette/visibility<0.3 rejected never pivots; root at ground, IK legs/arms, mesh weights sum1 smooth joint gradient. Pipeline+measurements+corrected dirs: production/universal-rig-8dir/measured-pipeline-dec20/ NOT APPROVED pending verdict.
- CAPE EYES LAW (owner Dec20 20:11 CST): Cape pupils only sometimes for expression/universe-language beats; default 90% white eyes Batman/Robin mask style, solid white, no pupils/irises; pupil variant expression swap only, never default face.

- GREASE PENCIL COLOR STANDARD (owner Dec20 20:22 CST): "grease pencil overlay" ALWAYS means computed measured method (DWPose landmarks, skeleton=landmark bones, full=ink+shadow masks+medial-axis, separate+combined, similarity normalization), never eyeballed/guessed, never beneath this standard. Color palette every character: outline cyan #00C8FF, inner linework magenta #FF2EA6, shadow blue #3355FF translucent, highlight orange #FF8C00 translucent, medial green #00C85A, bones red #FF3C3C, joints yellow #FFDC00, face lime #78FF3C, legend on sheet. Old Cape GP red/yellow/cyan kept inside it. Gumball/Foster level: peg hierarchy master>pelvis>spine>chest>neck>head, drawing substitution scroll [ ] per part (mouth A-G/X, eyes, brows, hands, outfits, direction) same peg/pivot/canonical scale, deformers, IK, draw-order keys, Foster nested-symbol reuse library walks/poses/hands. Registry production/universal-rig-8dir/gp-color-standard-dec20/rig-swap-registry.json NOT APPROVED pending verdict.

- FULL SPHERICAL TURNAROUND TOP RIG STANDARD (owner Dec20 20:35 CST): every 2D character rig = 8 yaw x 5 pitch (+60 top-down,+30 high,0 level,-30 low,-60 bottom-up) = 40 cells, master dial (yaw,pitch) swaps WHOLE body+head+shoulders+cape together (head-only on static front body FAILS, skeleton outside/shifted FAILS), head chart 8x5 look up/down, expression/hand/outfit substitution libraries ride every cell, per cell whole-figure reference eye-checked + DWPose landmarks + GP color skeleton/full/combined + similarity normalization + clean alpha border0 no square crop/white holes, generated FLA only no procedural/shortcuts. Gumball/Foster's/Smiling Friends method = drawing-substitution puppet + peg hierarchy + deformers + master controller; no Giga/official production files held, never claim held. Standard+registry+proof: production/universal-rig-8dir/spherical-turnaround-dec20/ + docs/SPHERICAL-TURNAROUND-RIG-STANDARD.md NOT APPROVED pending verdict.

- CAST 8-DIRECTION RIGS (owner Dec20 20:32 CST): all angles for all characters built measured like Cape Jones/BROTHERMAN (whole-figure references identity-locked, DWPose landmarks, dual GP color overlays skeleton+full separate+combined, canonical height/baseline, baked vertical-axis mirrors, clean alpha border 0, no square crop, arms-front top layer, dorsal back-of-fist anatomy). Sable/Roxie/Velvet/Jerome/AfroBeatz packs + Pantera 2D attire rig pack in production/universal-rig-8dir/cast-8dir-dec20/ NOT APPROVED pending verdict. Pantera show default remains 3D (Gumball style); 2D Pantera is occasional fun swap only, 2D is 2D / 3D is 3D never flattened.

- 40 LABELED SPHERICAL CELLS PER CHARACTER RIG (owner Dec20 20:45 CST): layman names verbatim in production/universal-rig-8dir/spherical-40-labels-dec20/README.md; every character manifest characters/<slug>-spherical-rig.json labels all 40 cells '<Character> cell NN: <name>' slot <slug>/NN-<pitch>-<yaw> (Cape/BROTHERMAN/Sable/Roxie/Velvet/Jerome/AfroBeatz/Pantera-2D, 320 slots, status honest level/pitch). GIGA CORRECTION: cn-gigaleak-gumball + cn-gigaleak-fosters-home private study repos DO exist (material in Releases, S2/Frankie .fla rigs per handoffs, study-only technique never art/names/logos into production); earlier no-Giga claim wrong, never repeat. NOT APPROVED pending verdict.

- CAPE PUPILS APPROVED / NO-PUPILS DEFAULT RIG (owner Dec20 20:23 CST): measured Cape Jones turntable APPROVED PERFECT as WITH-PUPILS version (expression/universe-language variant only, saved pupils-approved/). Default rig face NO PUPILS, 90% white Batman/Robin mask eyes. Articulated FK 8-direction rig (sensed prox/dist pivots, arms-front z, cape top back dirs, whole-body direction swaps, idle/walk/fight every direction): production/universal-rig-8dir/cape-jones-nopupils-rig-dec20/ no-pupils NOT APPROVED pending verdict. Honest: approved turntable was whole-figure directions, articulation built after; band-slice joint caps + forearm canonical rebuild still owed.

- PANTERA PANTS DESIGN EXACT + WESTERN HEART ATTIRES (owner Dec20 20:49 CST): side-of-pants design is a black leaping panther with red claw scratches on purple tights (King_PantsLower_D, canonical rect x176 y34 w186 h390, both thighs mirrored), never a black splotch; trunks red PANTERA / ANGER OF BEAST. Other cast 8-dir APPROVED Dec20 20:49; Pantera fixed classic + all 6 Western Heart attire 8-angle sheets (Leo man, Leopard King, Classic purple, Snow Leopard blue, Crimson Rage, T7 P2 bronze) in production/universal-rig-8dir/pantera-attires-dec20/ NOT APPROVED pending verdict. Cyborg PANTXRA-88 + Tekken3 retro owed exact (concept/backlog only, never faked). 3D Pantera remains show default.

- SPHERICAL FLA PIECES ALL CHARACTERS (owner Dec20 20:50 CST): separate clean-alpha FLA pieces 15 parts/cell from all 40 spherical cells (8 yaw x 5 pitch) every character, DWPose+bone-distance anatomical shaped segmentation, underlap/pivots/z arms-front/exact reassembly gate/border0, no bands/square/procedural, Giga study-only method. BROTHERMAN/Cape/Velvet/AfroBeatz/Jerome 40/40 cells 600 pieces each diff0 border0; Pantera-2D 40/40 599 (1 owed shin); Roxie/Sable 1/40 15 each, 39 cells owed generation. Defects: cape piece split, BROTHERMAN bandana level row, Pantera pants design, Chowder baked, side far-limb slivers. Path production/universal-rig-8dir/spherical-fla-pieces-dec20/ NOT APPROVED pending verdict.

- PANTERA DESIGN APPROVED PERFECT Dec20 22:51 CST: owner "Perfect." on design-zoom + classic-fixed sheet. Exact black leaping panther / red claw-scratch thigh design + classic-purple fixed 8-dir locked standard, never splotch, never regress. production/universal-rig-8dir/pantera-attires-dec20/ 3D Pantera show default, 2D fun swap.

- PRE-RENDER GATE LAW (owner Dec 20 2026 23:15 CST, permanent, all repos): every rule owner has repeated is in docs/repeated-rules-registry.json with an executable check in tools/rig/pre_render_gate.py. Builder calls assert_gate(build_dir) FIRST, before rendering a single frame/showing proof/landing. Fail-closed: missing build-manifest.json/declaration/measurement = FAIL, no render. Checks: banned builder methods (procedural/segmentation-partition/band-triangle cuts/painted/pupil-fill/runtime mirror/quaternion/crop window/head-only turn), piece source declared generated/approved, border alpha 0 + margin, joint socket overlap >=150px (partition tiles zero overlap), duplicate parts/whole-figure base, hand anatomy/scale/wrist/elbow/head-seated measurements, z-order arms-front/cape-top, identity (Cape white eyes no pupils default, girls default attire, Pantera design exact, BROTHERMAN tank/tape/bandana), spherical 40 cells complete, dual GP overlays skeleton inside body, eye-check/zoom/contact proof. Pre-commit .githooks/pre-commit runs it on staged builders/build dirs. Waiver only shortcut-waiver.txt owner verbatim 'shortcut' + date. Law docs/PRE-RENDER-GATE-LAW.md. New repeated rule = registry + check + PASS/FAIL fixture same session. Never make owner repeat a rule again.

- NO SHORTCUTS / CLEAN ALPHA LAW (owner Dec20 23:12 CST, emphatic): shortcuts against the law unless owner says "shortcut" verbatim for that specific shortcut. Clean shaped alphas only, industry Foster's/Gumball/Smiling Friends/Giga method; banned segmentation/Voronoi/triangle partition, bands/band slices, square crops, procedural/painted/pill art, own-pixel caps, pupil fill, duplicate whole-figure layers. Gate tools/rig/clean_alpha_gate.py + no_shortcuts_gate.py PASS before showing/landing. Cape white eyes default, pupils expression only. Clean-alpha FLA rebuild all characters in progress Dec20 night, triangle pieces superseded.

- DEFAULT ATTIRE + WHITE EYES LAW (owner 2026-12-20 23:10 CST): Cape Jones solid white eyes, no pupils unless owner says/scene expression beat, gate pupil-dark=0. Velvet/Roxie/Sable 40 angles default attire exactly original sheets; catsuit/full body suit separate swap only, never default/substitute.

- BELT FRONT FULL LAW (owner Dec 20 2026 23:41 CST, BROTHERMAN side rigs): championship belt front plate must sit clean and FULL at the side, proud of the stomach, never cropped behind the torso, never a square-cut belt sliver on the torso piece. Tank hem shaped clean above the belt; pelvis/belt layer over hem. Check belt front edge against torso front edge measured before showing; zoom belt proof every side rig. Same both directions (baked vertical mirror, near/far swap rechecked).

- BELT RESTORE EXACT LAW (owner Dec 20 2026 23:59 CST, BROTHERMAN side rigs): championship belt front plate must sit clean and FULL at the side, proud of the stomach, never cropped behind the torso, never a square-cut belt sliver on the torso piece. Tank hem shaped clean above the belt; pelvis/belt layer over hem. Check belt front edge against torso front edge measured before showing; zoom belt proof every side rig. Same both directions (baked vertical mirror, near/far swap rechecked).


## QUALITY GATE LAW (owner Dec 22, PERMANENT — top law)
Every agent runs `production/orbit-rig-v3/gate.py` before shipping ANY proof/piece/sheet. PASS ship, FAIL blocked, do not show owner. Approved masters only (frozen, hashed in master-manifest.json); proofs never inputs; one resample max; never downscale/re-render proofs; placement diff vs manifest; sharpness floor; pupil audit (no pupil unless labeled); flat-fill audit; pink-lip audit vs targeted list; clean alpha no black halo; provenance required; lane file ownership claim first — parallel lanes never overwrite same file. Full standard: production/orbit-rig-v3/GATE-STANDARD-DEC22.md + QUALITY-FREEZE-DEC22.md.
