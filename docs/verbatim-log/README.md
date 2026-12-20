# VERBATIM LOG LAW (owner order 2026-12-20 13:13 CST, permanent, every turn)

Owner, exact: "And make sure you're documenting everything that I say and
everything that you say verbatim into the repo everything that's been said
and everything that will be said. Every turn."

## The rule, no repeats needed

1. **Every turn, same session:** the owner's exact words and the agent's
   exact visible reply are appended word-for-word to that chat's file in
   this folder and landed on `main` batched with the turn's work. Nothing
   held hostage, no waiting for a sweep, no summary standing in for
   verbatim. A summary, paraphrase, or cleaned-up quote is NOT the log.
2. **One file per chat**, named `docs/verbatim-log/<chat-slug>.md`, plus
   dated part files when a backfill is large
   (`<chat-slug>-part-N-seqA-B.md`). Side chats log their own turns into
   the repo they work in; Cape Jones chats log here.
3. **Append with the tool, never by hand-editing old entries:**
   `python3 tools/verbatim_log.py append --chat <slug> --role user|assistant --at <ISO8601> --file <exact-text-file>`
   (or pipe exact text on stdin). The tool stamps chars + sha256 of the
   exact text and refuses secret values (see 5).
4. **Verify before landing:** `python3 tools/verbatim_log.py check docs/verbatim-log/<file>.md`
   re-reads every entry, checks char count and sha256 against the body,
   and fails on any mismatch, missing header, or secret pattern. A FAIL
   is fixed before landing, never landed red.
5. **Only redaction allowed:** actual secret VALUES (passwords, tokens,
   API keys, credential strings) are replaced with `[REDACTED-SECRET]`.
   Standing law: no passwords/credential values in repos, ever. Everything
   else stays exact, including spelling, casing, and punctuation. Every
   redaction is counted in the landing report, values never shown.
6. **Public-repo warning:** `mhvnsnt/cape-jones` is public. Verbatim
   entries are readable by anyone. That is the owner's explicit order for
   this repo; secrets still never land (rule 5). If the owner ever wants
   the log private, move this folder to a private repo and leave a
   pointer here, do not delete history.
7. **Backfill:** past turns are exported from the chat record itself
   (message rows, user + assistant visible text only; developer/system
   injections and tool calls/outputs are not owner/agent speech and are
   not logged). Backfill parts carry `seq`, role, and timestamp per entry
   so completeness can be checked against the record's row count and
   total chars. Never reconstruct a past turn from memory or summary and
   call it verbatim; if the record is gone, mark the gap plainly.
8. **Runners are the backstop, not the mechanism:** the repo auto-land
   runner merges clean work and sweeps verified copies; it cannot invent
   a turn nobody logged. The agent in the turn logs the turn. A turn
   with no log entry is unfinished work.
9. This law also lives in repo `AGENTS.md`, `AGENT_COMMS.md`, and
   `WHERE-IS-EVERYTHING.md` so every agent finds it without being told
   again (permanent-lock method: law + tool + gate + index).

## Files

- `cape-jones-spawn-games-and-repos-part-1-seq0-450.md` .. `part-4`:
  backfill of chat "Cape Jones spawn games and repos"
  (chat_id `3e744d6e-13b6-4ce6-80d4-faee3aa697d2`), 2026-12-14 to
  2026-12-20, exported 2026-12-20. Record at export: 361 user/assistant
  messages, 225,274 chars, seq 0..1639. Entries after the export point
  append to `cape-jones-spawn-games-and-repos.md` with the tool.
- `tools/verbatim_log.py`: append + check gate.
