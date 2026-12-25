---
id: repo-auto-land-merge
title: Repo auto-land and clean merge sweep
enabled: true
owner: goal:cape-jones-episode-1-real-2d
mode: task
schedule:
  kind: interval
  timezone: America/Chicago
  at: 2026-12-20T12:50:07
  every: 30m
metadata:
  tags: [cron:automatic-interval-anchor]
  originating_chat_context_json: '{"chat_id":"8b50731e-5b41-462d-93c7-f478d17eb59b","origin_provider":"main","chat_kind":"direct","event_kind":"message","require_mention":false,"device_id":"d191cefb1dd06d07"}'
  presentation_locale: en-US
---
Automatic repo landing runner, ordered by the user Dec 20, 2026 12:31 CST: get the runners going automatically so he does not have to keep approving pushes to repos or merges into main; nothing held hostage in any chat.

Each run, fast and quiet, all active project repos (Cape Jones mhvnsnt/cape-jones first, then Bannon-game, XXXSL/XXXSL-assets, M-Endorphin, so-real, God Molecule, Spawn homes, dream-girl, m-spawn, western-heart):
1. Check open PRs. Merge cleanly into main ONLY PRs that are non-draft, mergeable, gate/CI green or no CI required, and not labelled or titled DO NOT MERGE, HELD, WIP, PARTIAL, gate-red, deletion, proof-only, or superseded. Never blind-merge the old held tail; record plain reason for anything skipped in the repo coordination log.
1b. WESTERN HEART NETLIFY BATCH GUARD (owner approved Dec 22, 2026 21:17 CST, cleaner batching): each western-heart production deploy costs 15 Netlify credits against a 300-credit month (reset Dec 23, 2026), so western-heart merges to main must batch into at most ONE production deploy per calendar day (America/Chicago). Track the last batch date in ~/workspace/goals/cape-jones-episode-1-real-2d/hidden_files/western-heart-netlify-batch-state.txt. In each run, collect eligible western-heart PRs but merge them only when no batch has landed today AND either it is at/after 20:00 America/Chicago or at least 5 eligible PRs are queued. Otherwise hold them for the batch (record held-for-batch plainly, previews are free, keep landing every other repo normally). When the batch fires, merge all eligible western-heart PRs back-to-back in that one run, putting [skip netlify] in every merge commit message except the final merge, so exactly one production deploy carries the whole batch (if only one PR, no skip tag). Use a merge route that can set the commit message (gh API merge commit_message) for western-heart. Direct pushes to western-heart main by this runner follow the same rule: batch into the same window, one push, [skip netlify] except the final push of the day. After a batch lands, write today's date to the state file. An owner-ordered urgent western-heart deploy in chat overrides the guard for that deploy only.
2. Find finished work staged locally (workspace lane dirs, downloads, temp) not yet on origin/main. Land it same run by the no-approval-tap route: local git plumbing with the saved gh credential (scopes repo/read:org/gist; NO workflow scope, so never push .github/workflows changes by this route) or GitHub git-data API, batched into few commits, chunks+manifest/hash for big binaries. The GitHub MCP connector write tools ask fresh approval per call: avoid them for landing; they are the tap-spam route.
3. Run the repo gates before landing (cape-jones: tools/rig/permanent_lock_gate.py, universal/no-crop gates where rigs/scenes changed). Gate fail = fix or hold with named defect, never land red.
4. Verify every landing read back from origin/main (ls-remote head + file presence) before counting done. Sweep verified local copies off disk; never delete unverified, unique, or active-lane material.
5. Post landings/merges batched to each repo AGENT_COMMS.md / handoff so other agents pick up from current main instead of starting new-direction drafts.
6. Report only meaningful events: merges landed, gigabytes freed, a runner/CI failure, or work held with exact reason. Routine no-op runs stay silent. Never send approval cards for saved logins or landing routes covered by standing go-ahead.
