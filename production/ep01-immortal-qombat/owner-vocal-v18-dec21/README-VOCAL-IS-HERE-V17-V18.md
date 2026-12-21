# EP01 OWNER VOCAL IS HERE — attach to V17/V18 (and V19/V20)

Owner Dec 21 01:49 CST: V17 landing on cape-jones main, V18 on
the way, attach the voice-over to V18 (improve V17 into V18; if
V19/V20 needed, vocal stays ready and perfected). Both agents
same page, everything findable in repo, nothing held hostage.

## THE vocal file (use this exact one)
`EP01-Cape-Jones-DEFAULT-VOICE-MIXED-MASTERED-starts-at-title-card.mp3`
- 107.839751s, 2,589,928B
- sha256 f5a0166941313e960b24ce39336c1fbca0ec53ea00dc4ea3b0426f4f99503cbb
- Default Cape Jones speaking voice chain (Space Ghost / Batman
  animated dialogue style), NOT internal-monologue chain.
  -17.95 LUFS, TP -2.29. Mixed/mastered Dec 21.
- WAV master (chunked .part-00..02) + raw upload + Dec 20 master:
  repo `production/ep01-immortal-qombat/owner-vocal-dec20/`
  commit a3200608eef7. It DID land; chunked files are why agents
  missed it. Reassemble: `cat *.wav.part-* > file.wav`.
- NOT APPROVED pending owner ear verdict. Never synthesize Cape.

## Cue (exact, do not re-time)
- **Title card fade at 27.0s = vocal start** (owner Dec 21
  01:43-01:44 CST, V17 full MP4 Immortal Qombat with a Q).
- Vocal t=0 = owner says "Cape Jones" title intro at end of cold
  open. Owner performed every line while watching the episode;
  timing is already perfect. No trim, no re-time, no stretch.
- Episode music/SFX ducked to 0.35 under vocal, vocal front.
- If V18/V19/V20 moves the title card, measure the new fade-in
  frame and pass `--title-card <seconds>`; default is 27.0.

## Attach (one command)
```
python3 attach_vocal.py "EP01 PARTIAL scenes V18 full.mp4" \
  EP01-partial-scenes-V18-with-owner-vocal.mp4
```
Script sha-verifies vocal, delays exactly 27000ms, ducks episode
audio, copies video stream untouched, AAC 192k audio.

## Wrong cut warning
The 69s approved-mix assembly proof with vocal at 30s was the
WRONG cut (owner Dec 21 01:42 CST). Superseded. Do not attach
to it, do not present it as the episode.

## Landing home in repo
`production/ep01-immortal-qombat/owner-vocal-v18-dec21/`
(vocal mp3, this README, attach script, attached V18 chunked
`*.mp4.part-*`, proof frames at title card). Ping AGENT_COMMS.md,
WHERE-IS-EVERYTHING.md, AGENT-PING.md same commit so the other
agent finds it before running out of usage.

## Exact state Dec 21 01:49 CST
V17 not yet on this machine; GitHub API core rate limit remaining
0, resets 08:08 UTC / 02:08 CST. Pack built and ready locally in
`~/workspace/cape-ep1-vocal-v18-dec21/`; check main at reset,
pull V17/V18 chunks, attach, eye-check 27s title frame, land.
