# production/standards — the bar every cut is measured against

- `influence_gate.py` — the five-influence gate (Metalocalypse, Aqua Teen Hunger Force, Gumball, JoJo, $UPEREGO). Standards IS-01..IS-12: `docs/influences/INFLUENCE-STANDARDS.md`. Study: `docs/influences/INFLUENCES-STUDY.md`.
- `influence-floor.json` — no-regress floors, one per track, recorded only from cuts Marq approved (his words + time inside). The floor only rises.
- `manifests/` — what each cut declares (rig route, hero shots, sincere beat + undercut, universe languages, real place, voice first).
- `reports/` — gate output per cut (JSON).
- `proof/` — pictures of the gate at work.

Run before showing any cut as done:

    python3 production/standards/influence_gate.py CUT.mp4 --manifest production/standards/manifests/CUT.json --stage picture
    python3 production/standards/influence_gate.py --self-test

When Marq approves a cut: add `--approve "his words, time"` to raise that track's floor.
