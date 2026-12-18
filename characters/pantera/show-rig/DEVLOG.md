# Pantera show rig — dev log (verbatim)

Marq's words are copied exactly as they reached this thread. `[...]` marks where the
copy that reached the thread was cut off, not an edit.

## 2026-12-18 16:57 UTC — Marq (relayed from the channel, verbatim)

> "Also, what other characters do we have for our Cape Jones universe? We have Pantera. We can do Pantera the WWE, not WWE way, but the, what's it called? The gumball way. Like, we can put Pantera in the world as his actual 3D rig, as the different Tripo 3D model GLB attires I have for him, and actually even the one with the purple pants and the black head that's like the king, Tekken 6 reskinned, that one, you can use that one as the default because that's technically his default look. But then he has like 5 other attires we can swap between when he appears in the show, because he won't always look the same. He has different attires for a reason. Maybe he show up in a different scene in a different attire looking different, and they say, hey man, you look different, and he's like, shit, I changed clothes. And then, you know, but, or he like show up in another episode dressed in different attire sometimes, you know, it's like all that type of shit. But then we actually rig him up and animate his 3D rig in [...]"

## 2026-12-18 17:00 UTC — Marq (relayed, verbatim; the influences study thread owns this one)

> "Also, another thing that really heavily inspires this is three things, or actually four things. Metalocalypse, Aqua Teen Hunger Force, Gumball, JoJo's Bizarre Adventure, and then that other show called Super Ego that's been blown up on YouTube. Those, document that in the repo and in the work, and study and research those and pull in all the industry standard stuff to get us towards their levels or better, and pull it in and wire it up into the repo and make sure we're aiming towards that. [...]"

## 2026-12-18 17:17 UTC — Marq (relayed, verbatim)

> "Make sure you're getting all this work pushed to the repo every turn and merged into main so you don't hold any work hostage. And same for all the other lanes and conversations. I don't want any work held hostage on your computer from the repos or kept out of main. Everything needs to be cleanly merged in and got into the repos and into main."

### Round 1 (this thread, in progress)

- Searched for every Pantera GLB: cape-jones (all files + history), western-heart (HEAD, history, every branch path list), Bannon, Bannon-game. Six attires live in western-heart `roster/pantera/attires/` and `game/assets/models/`; Bannon holds three older copies (Nov 19); Bannon-game has only move clips, no models.
- Found why the default look would move stiffly: the Classic, Snow Leopard, Crimson Rage and Bronze attires ship with zero skin weight on the clavicles, upper chest, feet and toes. `tools/show/pantera/pantera_rig.py` repairs that and retargets the King show clips onto the full body.
- Pushed every round to main per the message above.
