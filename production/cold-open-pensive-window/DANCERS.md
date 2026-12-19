# Dancers: design sheet (original characters)

Three adult women, one base body reskinned three ways (Marq: "they almost look like the same
girl, a little reskinned"). Retro TV-cartoon feel (thin ink line, flat colour, big hair),
nods only; none of them copies an existing character. Party dancing, non-explicit: full
one-piece swimsuits in animal prints, and through the window they are silhouettes.

| Working name | Skin | Hair | Suit | Height | Notes |
|---|---|---|---|---|---|
| Velvet | deep brown #6b3f2a | big dark-brunette curls | cheetah one-piece | 1.00 | |
| Roxie | fair #f3d3c0 | long red, bangs over her eyes | tiger one-piece | 1.07 (tallest) | red lipstick; eyes never shown |
| Sable | tan #c08a5e | brown waves | snow-leopard one-piece | 0.94 | wider hips |

Rig (`tools/dancers.py`): joint skeleton (hip, chest, neck, head, shoulders, elbows, wrists,
hips, knees, ankles), limbs drawn ink line first then colour, tileable print patterns,
`dance_pose()` driven by the beat with a freeze switch for the record-scratch beat.
Working names are labels for the files; Marq can rename them.

## Concept sheets (Dec 19, vector, from the rig)
- `tools/concept_sheet.py` writes concepts/sheets/: one sheet per dancer (hero pose, three dance beats, palette, outfit notes) plus a group concept, in the show's comic style (bold ink, flat colour, halftone starburst).
- These are vector concepts drawn from the dancer rig, labelled "not AI art" on the sheet. The AI concepts in concepts/PROMPTS.md still wait on a GPU route (free Hugging Face spaces are off and the model host is blocked from this computer).
