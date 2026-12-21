# Google Flow route for Roxie/Sable default 40 — Dec 21, 2026 15:46 CST

Owner: "I think it's using Google VO Flow and so that means we need to use
a Google VO Flow that doesn't have those restrictions because that's what
you use to make your avatar stuff and all that with. I'm pretty sure like
the most recent versions of Google VO or Flow or whatever their highest
image generation and video generation models are"

## 1. Correction: what made our sheets and avatar stuff

- **Not Google.** Muse's own docs (`~/docs/media.md`): "Image generation
  is powered by **Muse Image**, and video generation by **Muse Video**,
  **Meta's** media generation models." The character sheets, turnaround
  cells and avatar images made in these chats came from that built-in
  Meta tool. That is also why the earlier answer said no same-weights
  service exists: Muse Image weights are not a Google model and are not
  downloadable.
- Google Flow is a **separate** route we already hold accounts for. It
  does not run Muse Image weights, so style match there comes from
  reference images + identity locks, exactly like every other service.

## 2. Google Flow's highest models right now (checked Dec 21, 2026)

From Google's own Flow help pages (crawled Dec 21, 2026):

**Image (this is the Roxie/Sable sheet route):**
- **Nano Banana 3** — Google's next-generation/best image model, in Flow
  since Dec 8, 2026. Native 1K/2K, up to **14 reference images**,
  consistent characters, transparent-background extract, object select
  editing. **0 credits**; daily caps instead: no plan 20/day at 1K;
  Google AI Plus/Pro 150/day 1K and 75/day 2K; Ultra 600/day 1K,
  300/day 2K.
- Nano Banana Pro — advanced, but **Ultra only and retires Dec 22,
  2026**. Not our route (owner holds Pro, not Ultra).
- Nano Banana 2.1 / 2 Lite — standard/fast, shared pool 400/day free,
  1,000/day on a plan. Fallback if Nano Banana 3 caps out.

**Video (for shots after sheets):**
- **Omni Flash 1.2** — top video model: higher quality/consistency,
  3–10s free, 3–15s with Plus/Pro/Ultra, text/frames/ingredients/
  video-to-video, extend + upscale on subscription. 720p = 3 credits/s
  up to 10s (8s clip = 24 credits), 360p = 1 credit/s.
- **Veo 3.1 Lite** — dependable low-cost baseline, 720p, 4/6/8s,
  flat 10 credits/clip (5 on Ultra). Ingredients only at 8s. This is
  the Veo model the Dec 16 Cape Jones draft shots used.
- Veo 3.1 Fast/Quality and Omni Flash 1.1 retired Dec 5, 2026.

**Avatar/character system in Flow:** Flow has its own Characters and
avatar (`@me`) features: create a character once from 1–2 reference
images, then call `@Roxie` / `@Sable` in any prompt so every generation
gets the same reference. That is Google's version of the avatar stuff,
separate from Muse's.

## 3. Restrictions, plain

- There is **no unrestricted Google Flow**. Nano Banana 3 / Veo / Omni
  run Google's safety filters on every account tier, free or Pro or
  Ultra. A higher plan buys more generations, not fewer restrictions.
- What is true: it is a **different filter** from Muse Image's. The
  Roxie/Sable default two-piece sheets blocked in Muse Image
  (`integrity_check_failed`, Dec 20 + Dec 21); whether Google's filter
  passes the same adult character turnaround sheet is untested. It may
  pass, it may block. Nobody can promise either way before the test.
- Failed/blocked Flow image generations do not count against the daily
  limit (Google help), and blocked video credits return within an hour,
  so the test costs nothing but the attempt.
- We will not reword, disguise, or route around a safety block on any
  service. The sheet request goes in plain, as an adult animated
  character turnaround in her approved default outfit, and the service
  decides.

## 4. Accounts we hold (verified Dec 16, 2026)

- **Mars FMMG free account** (saved login, agent-clickable): 50 Flow
  video credits/day, Nano Banana 3 20 images/day at 1K. Enough for the
  4-sheet test (Roxie A/B + Sable A/B) at $0.
- **Google AI Pro account** (way more credits; login save approved
  Dec 16, completion not yet shown): Nano Banana 3 150/day 1K, 75/day
  2K, +1,000 video credits/month. Use for 2K sheets once the test
  passes, after that login is saved.
- Ready-before-credits: images cost 0 credits, so no credit spend is
  involved in the sheet test at all. Video spend stays gated as before.

## 5. Exact route, ready to run in the browser

Per character (Roxie first, test one sheet before batching):

1. Flow project "Cape Jones - Roxie Sable default 40".
2. Characters → New character → upload approved default front
   (`production/universal-rig-8dir/roxie-sable-default40-dec21/roxie/cells/pitch+0_front.png`
   in repo; Sable same path) + original exploded sheet as second
   reference. Name `@Roxie` / `@Sable`.
3. Image → **Nano Banana 3**, 2K on Pro / 1K on free, add references:
   approved front, original sheet, Velvet default 40-chart (layout
   reference only). Up to 14 references allowed; use these three.
4. Sheet A prompt (15 figures): see `flow-prompts.json` in this pack.
   Sheet B prompt (10 figures) same file. Identity locks and style
   descriptor restated in full, same as Muse Image calls, because the
   model sees only prompt + references.
5. Download, eye-check against Velvet sheet + approved front (identity,
   outfit exact, bangs over Roxie eyes, Sable strap exactness, same
   height every figure, no square crops). Gate clean alpha/scale,
   slice 25 generated cells + 15 baked left-yaw mirrors = 40, extract
   FLA pieces, land main, update registry. Catsuit stays swap-only.

If Google blocks: record exact message, stop that route, fall back to
ranked options already landed (open-weights ComfyUI on Kaggle /
owner-supplied sheets / Grease Pencil hand-authored). No rewording
around the block.

## Exact state

Roxie/Sable default outfit still **1/40 each**, 39 missing each. Velvet
default 40/40. This pack is the verified route + ready prompts, not
generated cells. **NOT APPROVED pending owner verdict.** Browser
execution (Flow sign-in + generation) is the parent/main agent's route;
this lane cannot operate the live browser.

## Sources (Google official, checked Dec 21, 2026)

- Flow models: https://support.google.com/flow/answer/16352836?hl=en&ref_topic=16355775&visit_id=639327818890551812-4125845713&rd=1
- Create/edit images + limits: https://support.google.com/flow/answer/16729550?hl=en&co=GENIE.Platform%3DDesktop
- Create videos / characters / avatar: https://support.google.com/flow/answer/16353334
- Nano Banana 3 announcement Dec 8, 2026: https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/?utm_source=deepmind.google&utm_medium=referral&utm_campaign=gdm&utm_content=
- Muse media docs: `~/docs/media.md` (Muse Image / Muse Video, Meta)
