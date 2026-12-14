# Getting the game's code out of Spawn

**Fact (from the Top Rope work in Bannon-game, Dec 14, 2026):** Spawn has no export button. Each game is its own git repo on Spawn's git server, at `https://git.spawn.co/@mhvnsnt/<game-slug>.git`. Cloning it needs a Spawn agent token (Spawn: Menu > Agents > Tokens).

**Fact (Dec 14, 2026):** Claude's cloud workspace can't reach Spawn's git server (the connection is refused), so the clone has to run where that server is reachable.

Steps once the game exists (slug filled in when it does):
1. `git clone https://git.spawn.co/@mhvnsnt/<game-slug>.git /tmp/cj-spawn` (with the Spawn token; never commit the token).
2. Copy everything except `.git/` into `spawn/game/` in this repo.
3. Commit, push, and merge to main. Repeat after every Spawn round.
