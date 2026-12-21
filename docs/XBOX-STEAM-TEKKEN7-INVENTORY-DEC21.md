# Xbox + Steam inventory, Cape Jones Tekken 7 shared material (Dec 21, 2026)

Owner direction Dec 21 02:58 CST, recorded from parent lane: Xbox/Steam
inventory, Cape Tekken 7 shared material, saved sign-ins, browser-main route,
pull/show extracted/decrypted modding material, land proof. Nothing held
hostage, findable in repo.

## Saved sign-ins (verified this lane, metadata only, no values read)

- Steam: saved login available for steampowered.com and steamcommunity.com.
- Microsoft/Xbox: saved login available for live.com. No xbox.com-domain
  entry; live.com is the saved Xbox route.
- Agent clicks sign-in in the live browser. No homework taps, no password
  cards for saved logins. Live signed-in enumeration is the parent/main
  browser route; a generic subagent cannot operate that browser.

## Steam inventory (signed-in browser + licenses reports, Dec 20-21)

- Account vil3m, profile name M.
- Browser library surface: 88 games. Licenses surface: 90 licenses /
  40 games. Different surfaces count differently; both recorded, neither
  overwritten.
- TEKKEN 7 is owned on this Steam account. App 389730.
- Project-relevant owned: WWE 2K19, WWE 2K20, WWE 2K22 (nWo Edition on
  licenses surface), Fire Pro Wrestling World + Move Craft, Wrestling
  Empire, Pro Wrestling X, Gang Beasts, Brawlhalla, Toribash, Toribash
  Next, Overgrowth, Drunken Wrestlers 2, TRAUMA Pro Wrestling, Red Dead
  Online, L.A. Noire.
- Not on this Steam account: GTA V, GTA VI, No Man's Sky, UFC. That does
  not erase physical/other-account ownership.
- $0 claimed Dec 20: Gladio and Glory, Brawlhalla, Half Sword Tech Demo.
- Cloud/DepotDownloader re-verification was pending Steam Mobile App
  approval for Vil3m at last report. No purchases, no account changes.

## Xbox inventory (signed-in browser + Microsoft order history, Dec 20-21)

- Game Pass Ultimate active, next charge Jan 12, 2027, $22.99 plus tax.
  One Xbox Series X device listed.
- Owned filter surface: 23 games, including WWE 2K26, WWE 2K25 and
  WWE 2K24 (Xbox One and Series X|S), Killer Instinct. The Owned filter
  did not show GTA/UFC titles that order history and recently-played prove;
  the filter is not the whole truth.
- Order history completed: GTA VI Ultimate Edition (base + Ultimate
  Edition Upgrade + Vintage Vice City Pack, Nov 17, 2026), WWE 2K26 Monday
  Night War Edition 16-item bundle incl. Standard Edition, Season Pass,
  Ringside Premium Pass Seasons 1-6, packs and WWE 2K25 (Feb 24, 2026),
  WWE 2K26 X Street Fighter Elite Pack (Nov 27, 2026), UFC 6 Ultimate
  Edition (Dec 13, 2026), WWE 2K25 Standard redeemed Mar 14, 2025,
  WWE 2K24 Forty Years of WrestleMania Edition Mar 2, 2024.
- No Tekken title in that Xbox order history; TEKKEN 8 showed Buy, not
  owned there. Tekken 7 ownership route for Cape is Steam + held banks.
- Physical/other-account ownership counts and is never re-presented as a
  buy candidate: UFC 6 and WWE 2K26 on Xbox, GTA V and GTA VI on Xbox,
  GTA V physical disc, AEW Fight Forever on Xbox, No Man's Sky physical.
  Owner has more Xbox accounts and physical copies; he does not have to
  connect every account. No PC/disc route to hand agents a disc.

## Cape Jones Tekken 7 shared / held extracted-decrypted material

Verified on cape-jones main this lane (contents API, exact paths):

- docs/TEKKEN-SHOW-WAVES-2026-12-18.md, 12,204 bytes.
- production/animation/banks/kinrotsm.arc, 7,794,048 bytes (King/Pantera
  base bank).
- production/animation/banks/common.arc, 5,049,396 bytes (shared bank).
- production/animation/banks/ also holds dncrotsm.arc, dnc-bank-manifest,
  DNC-BANK-2026-12-19.md, proof-dnc/ (7 entries total).

Verified in owner repos this lane:

- mhvnsnt/game-reverse-engineering teardown/tkdata/mothead/mask:
  58 entries (57 character rotsm.arc banks + common.arc).
- mhvnsnt/game-reverse-engineering teardown/tekken7-steam: README,
  pakchunk0, pakchunk0_P, pakchunk1, tkdata. Prior inventory: pakchunk0/1
  decrypted, stages stg01-stg21, StoryMode cutscenes, 200 item GLBs,
  textures, mothead banks/move tables.
- mhvnsnt/western-heart tools/anim: 109 entries, the T7 decoder suite.

Standing boundary (owner, Dec 19): Tekken 7 material comes from mod
communities / held repos already decoded, extracted and decrypted,
because straight-source Tekken arrives flipped/reversed/upside down from
hard encoding. Identity-bearing Tekken names/models/costumes do not ship
as-is; motion data and system shapes wire into Cape/Western Heart by show
use, labelled by source game.

Honest gaps, not faked: T7 fight clips are 23-bone with no finger bones
(fingers are a rig layer on top); decoded stage GLBs for stg01-stg21 still
need the UModel/UE export step except Mishima Dojo; StoryMode camera
tracks not separated yet; 0x64 joint-frame crumple gated, no guessed
rotation ships.

## Pull route (own-copy, selective, no full 60 GB install)

- DepotDownloader 3.4.0 held and runs; anonymous test reached Steam and
  refused Tekken 7 without owner login, exactly as expected.
- Filelist held: regex for TekkenGame/Content/Paks/*.pak only.
- First authenticated pull needs the Steam Mobile App approval / QR scan
  already pending; after that -remember-password caches the token and
  later pulls are unattended. Secure Vault passwords are never read back
  for CLI use.
- Extraction tools held: repak (UE4 .pak list/extract), FModel/CUE4Parse
  (asset/animation export), WrestleMINUS (WWE 2K19/2K20 containers).
- Game-derived exports stay local-only, labelled by source game, never
  committed as retail dumps. Tools/docs/manifests/proof land in repo.

## Proof in this pack

- proof/tekken7-held-bank-stills-sheet.png: held Tekken bank clips baked
  and still-checked (Dec 19 proof, re-shown Dec 21).
- proof/dnc-bank-on-pantera-proof.mp4: dnc dance/idol bank on Pantera.
- manifest.json: machine-readable inventory with exact states.

## Ranked next

1. Parent/main live browser: signed-in Steam + Xbox enumeration refresh
   with saved logins, agent-clicked, screenshots/counts landed here.
2. Steam Mobile approval, then DepotDownloader manifest-only for Tekken 7
   app 389730, record depot/file sizes before any selective download.
3. Selective pak pull by filelist, repak list/extract proof, FModel export
   one stage + one character part, side-by-side in Cape scene.
4. Stage GLB export wave stg01-stg21 from held decrypted uassets, one
   stage per landing, reskinnable Western Heart/Cape use.
5. 0x64 joint-frame fix from decoder evidence, gate before any clip ships.
