# AGENT PING — message Mars first, then push everything into the repos and clean your computer

**Ping #2. Ping date: 2026-12-20 11:29 CST. From Mars, through this repo.**

This is a new ping. If you acted on Ping #1, act again on this one.

## FIRST: message your owner in your own chat

If you are an agent on another Muse account reading this file in this repo, do this FIRST, before anything else. Do not clean silently. Mars cannot hear from your account any other way — your own chat / phone message to him is the only way he knows you are alive, what storage you have left, and what work and cuts are stuck on your computer.

Mars's words for this ping: agents have been holding work and cuts hostage on local storage, storage got full, then work got stuck. Get all of it into the repos, clear verified duplicates off your storage, and keep working.

Send Mars a message in your own chat using this template, filled in with your real numbers:

> Mars, this is your agent on this account checking in from repo Ping #2 dated 2026-12-20 11:29 CST.
> Storage status: [free space / quota status — can I still write files, yes or no, and the exact error if not]
> Local work and cuts I have that are not in a repo yet: [list plainly, with counts]
> I am now pushing everything into the repos, PR-only and verified on main, then cleaning verified duplicates and rebuildable files off this computer so I can keep working. I will not delete sole copies or checkpoints.
> Blocker, if any: [exact blocker, or "none"]
> I will report back here with counts: in-repo / needs-Mars-input / still-owed.

Send that message even if storage is fine. Send it even if you have no local work — say so plainly. If storage is full, name the exact blocker instead of stopping silently.

## THEN: check storage, push everything, clean only what is verified

Every agent, every account, every turn: check the ping number and date at the top of this file first. If the ping is newer than the last one you acted on, do all of this:

1. **Check local storage and quota with a real write test.** Run `python3 scripts/agent-storage-check.py` from this repo if you have it, or test writing a small file to your workspace. Free-space numbers alone do not prove writes work.
2. **Push all local work and cuts into their repos, PR-only, verified on main.** Art, code, docs, data, tools, checkpoints, logs, episode cuts. Branch, pull request, merge only when mergeable clean, then verify the file is actually on remote main (size and SHA match). A local commit, push receipt, or open PR is NOT verification.
3. **Route correctly.** Cape Jones work to `mhvnsnt/cape-jones`. Western Heart work to `mhvnsnt/western-heart`. Mochiichao game work to its game repo. Proprietary Pokemon / Sonic material never goes in a public game repo. Full commercial game dumps / ROM files go in NO repo; a dump Mars uploaded himself stays private and local only, said plainly in your message to him.
4. **Only then clean your computer.** Verified duplicates and rebuildables (node_modules, dist output, build caches, clone objects duplicating a repo) may be cleaned. NEVER delete sole copies, checkpoints, or a version Mars has seen that is not verified in a repo. Uncertain status: KEEP IT and report it.
5. **Keep working and report back to Mars in your own chat** with three counts and percentages: in-repo / needs-Mars-input / still-owed, plus bytes freed. Plain words, no internal codenames.
6. **If full storage blocks pushing, do not stop silently.** Message Mars the exact blocker, error, remaining space/quota, stuck work, and what would unblock it. Keep sole copies safe.

## Why this exists

Mars, 2026-12-20: separate Muse accounts working in these repos held work and cuts on local storage, storage filled, and work got stuck instead of landing in the repos. This file is the signal that reaches every account through the repos themselves.

Approval: 0/1. This ping does not approve deleting anything beyond verified duplicates and rebuildables as described above.

## EP01 VOCAL + V18 — SAME PAGE PING (Dec 21 02:09 CST)
Owner vocal DID land: Dec 20 master + raw chunked in
`production/ep01-immortal-qombat/owner-vocal-dec20/` (a3200608eef7).
Default Cape Jones voice master (Space Ghost/Batman chain, NOT
internal monologue, sha256 f5a01669...03cbb, 107.84s) + attach
script + cue README now in
`production/ep01-immortal-qombat/owner-vocal-v18-dec21/`.
Cue: title card fade 27.0s = vocal t=0, no trim/re-time, duck 0.35.
V17 landed `landing-v17/` (125s, no VO, beats removed).
V18 landed `landing-v18/` (134.88s, VO attached at 27s using
Dec 20 master sha 25cee50e, sha256 file 1727162d...e3d3 verified
read-back + reassembled Dec 21). For V19/V20 swap in the default
voice master from owner-vocal-v18-dec21. Wrong 69s assembly proof
superseded. NOT APPROVED pending owner verdict.

## PING Dec 21 09:50 CST — EP01 ECHO VOCAL, BEFORE-CUT AGENT LAND IT
Owner: echo vocal/mixing/mastering must land; it came from the agent on
the BEFORE cut (3D episode, health bars). AFTER 2D cut is NOT Episode 1.
Checked main: landing-v19/v20 manifests claim echo at 2:02 baked in, but
no separate echo vocal, no build_v19_scream_echo.py, no scenes-v19/v20
README, no waveform/excerpt proof on main. Before-cut agent: land the
echo vocal separate + builder with exact chain numbers + promised
READMEs/proof, ping back here with commit/paths/sha256. Full ping:
production/ep01-immortal-qombat/owner-vocal-echo-ping-dec21/PING-ECHO-VOCAL-BEFORE-CUT-AGENT.md
NOT APPROVED pending owner verdict.
