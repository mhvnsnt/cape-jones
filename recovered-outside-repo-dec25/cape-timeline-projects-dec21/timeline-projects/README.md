# Timeline Projects — saved projects, CapCut/FL style

Owner Dec 21 2026 11:11 CST: multiple projects saved in the timeline
editor, named, openable, editable, so any agent can work on any saved
project without mixing them up, editing the full timeline and full
rigs without hand-tooling or copy-paste.

## How it works

- `projects.json` — registry of every saved project. Read this first.
- `projects/<slug>/project.json` — source of truth for one project:
  name, status, fps, strips (channel/start/trim/duration/mute),
  markers, and rig references.
- `projects/<slug>/timeline.blend` — openable Blender file built from
  project.json. Scene **EDIT** = Video Sequencer timeline.
  Scene **RIG-LINKS** = one named empty per rig carrying its repo
  path; `.blend` rigs under a repo checkout are library-linked.
  Text block **PROJECT.json** embeds the exact definition.
- Media and rigs are **referenced by repo path only**. Nothing is
  copy-pasted into a project; edit the rig at its repo home and every
  project using it sees the same rig. No hand-tooled duplicates.

## Commands (tools/timeline_projects.py)

```
python3 timeline-projects/tools/timeline_projects.py list
python3 timeline-projects/tools/timeline_projects.py info ep01-immortal-qombat
python3 timeline-projects/tools/timeline_projects.py new my-scene "My Scene"
python3 timeline-projects/tools/timeline_projects.py save-as ep01-immortal-qombat ep01-v19-working "EP01 V19 Working"
python3 timeline-projects/tools/timeline_projects.py validate
python3 timeline-projects/tools/timeline_projects.py build ep01-immortal-qombat [--repo-root /path/to/cape-jones]
```

Edit flow: change `project.json` (or edit strips in Blender and mirror
the change back into project.json), run `validate`, run `build`, land
both files. The validate gate fails on channel overlaps, strips past
duration, markers outside duration, and any strip/rig without a
repo_path reference (the copy-paste ban, executable).

## Saved projects (Dec 21 2026)

1. `ep01-immortal-qombat` — EP01 both-3D episode, working. 7 strips,
   echo vocal at 27s, fight marker 81.04s, 5 rigs referenced.
   The 2D-rig cut is NOT in here (owner Dec 21 09:49).
2. `ep01-v19-working` — save-as copy of Ep1 for V19 work, draft.
   Original untouched.
3. `cold-open-pensive-window` — v6 title-card fade, approved base.
4. `brotherman-introduces-afrobeatz` — intro v5, APPROVED.

NOT APPROVED pending owner verdict (except where a project README
records an earlier approval). Media referenced not packed; relink
from the repo paths in each project.json.
