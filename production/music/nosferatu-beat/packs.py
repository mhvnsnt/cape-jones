"""Nosferatu pack loader: resolves free producer packs in packs-registry.json.
Local cache default ~/workspace/music-packs (override NOSFERATU_PACKS).
Raw samples stay out of repo (license: use in songs, no raw redistribution)."""
import os, glob
ROOT = os.environ.get("NOSFERATU_PACKS", os.path.expanduser("~/workspace/music-packs"))
PACKS = {"808mafia": "thp-808-mafia-southside", "southside": "thp-808-mafia-southside", "tm88": "thp-tm88-nightmare", "metro": "clark-ghost-trap-metro", "ghost": "clark-ghost-trap-metro", "clark": "clark-ghost-trap-metro"}
def sounds(pack, pattern="**/*.wav"):
    return sorted(glob.glob(os.path.join(ROOT, PACKS[pack], pattern), recursive=True))
def find(pack, keyword):
    return [p for p in sounds(pack) if keyword.lower() in os.path.basename(p).lower()]
if __name__ == "__main__":
    for k in ("808mafia", "tm88", "metro"):
        print(k, len(sounds(k)), "wav")
