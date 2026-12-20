"""Nosferatu pack loader: resolves free producer packs in packs-registry.json.
Local cache default ~/workspace/music-packs (override NOSFERATU_PACKS).
Raw samples stay out of repo (license: use in songs, no raw redistribution)."""
import os, glob
ROOT = os.environ.get("NOSFERATU_PACKS", os.path.expanduser("~/workspace/music-packs"))
PACKS = {"808mafia": "thp-808-mafia-southside", "southside": "thp-808-mafia-southside", "tm88": "thp-tm88-nightmare", "metro": "clark-ghost-trap-metro", "ghost": "clark-ghost-trap-metro", "clark": "clark-ghost-trap-metro", "lilpeep": "cr8tes-lil-peep-drumkit", "gbc": "cr8tes-lil-peep-drumkit", "gothboiclique": "cr8tes-lil-peep-drumkit", "fishnarc": "cr8tes-lil-peep-drumkit", "nedarb": "cr8tes-lil-peep-drumkit", "faded": "clark-faded-tapes-lofi", "fishnarc-guitar": "clark-faded-tapes-lofi", "pulse": "clark-pulse-trap-melodies", "nedarb-cloud": "clark-pulse-trap-melodies", "subzero": "clark-subzero-808s"}
def sounds(pack, pattern="**/*.wav"):
    hits = glob.glob(os.path.join(ROOT, PACKS[pack], pattern), recursive=True)
    if pattern.endswith(".wav"):
        hits += glob.glob(os.path.join(ROOT, PACKS[pack], pattern[:-4] + ".WAV"), recursive=True)
    return sorted(set(hits))
def find(pack, keyword):
    return [p for p in sounds(pack) if keyword.lower() in os.path.basename(p).lower()]
if __name__ == "__main__":
    for k in ("808mafia", "southside", "tm88", "metro", "lilpeep", "gbc", "fishnarc", "nedarb", "faded", "pulse", "subzero"):
        print(k, len(sounds(k)), "wav")
