# Dancer concepts: prompts, consistency blocks and how they are made

Made the way Cape Jones and BROTHERMAN were made: generated concept art first, locked by a
consistency block (docs/higgsfield-anime-pipeline/templates/prompt_template.md), then the 2D rig
cut straight out of the approved concept (the Rig Jones 3 method,
production/2d-parking-lot/brotherman-v3/BROTHERMAN-2D-RIG-V3.md), never redrawn by hand.

House style taken from the repo's locked likeness notes (docs/BROTHERMAN.md): cartoon
comic-book style, bold black outlines, flat bright colors. Marq's dancer inspiration
(TEAM-CONVERSATION.md, Dec 18): the long-red-hair-over-the-eyes look of a Powerpuff Girls
side character, Josie and the Pussycats, cheetah / tiger / snow-leopard prints, "almost look
like the same girl, a little reskinned and different race". Nods only: no existing character
is copied. All three are adult women in covering party outfits.

Marq's outfit direction (Dec 18, 17:32 UTC): one full one-piece, one tube top / bandeau with
bikini, one real strappy two-piece "kind of like more villain". Marq (17:43 UTC): the
dark-haired dancer gets curly bangs covering her eyes, like the redhead's bangs.

## Shared style block (verbatim in every prompt)

```text
Art style: 2D cartoon character design, 1970s Saturday-morning TV cartoon crossed with a modern
Adult Swim comic-book look, bold clean black outlines of even weight, flat bright colors with
simple two-tone cel shading, stylized long legs and small waist, big expressive hair, full body
head to toe, front view, standing in a relaxed A-pose with arms held slightly away from the
body, plain flat light gray background, single character, adult woman, tasteful and covered.
Never: no text, no watermark, no photorealism, no 3D render, no nudity.
```

## Consistency blocks

**Velvet**
```text
Character: Velvet, adult Black woman, late 20s, nightclub dancer. Hair: big voluminous dark
brown-black curly hair, thick curly bangs falling over and covering her eyes. Skin: deep brown.
Outfit: full-coverage cheetah-print one-piece swimsuit with a high neckline and black trim, a gold
ring at the hip, gold hoop earrings, black platform heels. Lips: plum.
```

**Roxie**
```text
Character: Roxie, adult white woman, late 20s, nightclub dancer. Hair: very long straight
fire-red hair with heavy bangs covering her eyes completely. Skin: fair. Lips: bright red
lipstick. Outfit: orange-and-black tiger-print bandeau tube top and high-waisted tiger-print
bikini bottoms with side ties, black trim, gold bangles, black platform heels.
```

**Sable**
```text
Character: Sable, adult tan-skinned woman, late 20s, nightclub dancer. Hair: long wavy chestnut
brown hair. Skin: warm tan. Lips: mauve. Outfit: snow-leopard-print (white, gray, black rosettes)
strappy two-piece with a halter top and high-waisted bottoms, black criss-cross straps and
silver metal rings, villain-style, black choker, black platform heels.
```

**Group**
```text
The three characters above standing together side by side, same scale, same style, Velvet
left, Roxie center (tallest), Sable right, front view, full body, plain light gray background.
```

## Generation log

Each generated image, its model, seed and prompt file go in `concepts/manifest.json`.
