#!/usr/bin/env python3
"""CapCut/FL-style saved timeline projects for Cape Jones.

Every saved project is a folder in timeline-projects/projects/<slug>/:
  project.json   source of truth: name, strips, markers, rig references
  timeline.blend built openable Blender VSE timeline (regenerable)
  README.md      what it is, verdict status, relink notes
projects.json at the root is the registry every agent reads first, so
projects never get mixed up. Media and rigs are referenced by repo
path only -- never copy-pasted into a project, never hand-tooled.

Commands:
  list                          show every saved project
  info <slug>                   full project definition summary
  new <slug> "<Name>"           create a named empty project
  save-as <slug> <new-slug> "<New Name>"   duplicate as a new project
  validate [slug]               gate: schema, channels, references
  build <slug> [--repo-root D]  rebuild timeline.blend from project.json
"""
import json, pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROJECTS = ROOT / "projects"
REGISTRY = ROOT / "projects.json"
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def load_registry():
    return json.loads(REGISTRY.read_text()) if REGISTRY.exists() else {"projects": []}


def save_registry(reg):
    REGISTRY.write_text(json.dumps(reg, indent=2) + "\n")


def load_project(slug):
    return json.loads((PROJECTS / slug / "project.json").read_text())


def sync_registry():
    """Registry is derived from project folders; folders are truth."""
    entries = []
    for d in sorted(PROJECTS.iterdir()):
        pj = d / "project.json"
        if not pj.exists():
            continue
        p = json.loads(pj.read_text())
        entries.append({
            "slug": p["slug"], "name": p["name"], "status": p["status"],
            "fps": p["fps"], "duration_s": p["duration_s"],
            "strips": len(p["strips"]), "rigs": [r["character"] for r in p.get("rigs", [])],
            "actual_filename": p.get("actual_filename",""), "role": p.get("role",""),
            "layers": [l["layer"] for l in p.get("layers",[])],
            "path": f"timeline-projects/projects/{p['slug']}/",
            "verdict": p.get("verdict", "NOT APPROVED pending owner verdict"),
        })
    save_registry({"projects": entries})
    return entries


def cmd_list():
    for e in sync_registry():
        print(f"{e['slug']:38} {e['name']}  [{e['status']}] "
              f"{e['duration_s']}s {e['fps']}fps strips={e['strips']} "
              f"rigs={','.join(e['rigs'])}")


def cmd_info(slug):
    p = load_project(slug)
    print(json.dumps(p, indent=2))


def write_project(p):
    d = PROJECTS / p["slug"]
    d.mkdir(parents=True, exist_ok=True)
    (d / "project.json").write_text(json.dumps(p, indent=2) + "\n")
    (d / "README.md").write_text(
        f"# {p['name']}\n\nSlug: `{p['slug']}`  Status: {p['status']}  "
        f"{p['duration_s']}s @ {p['fps']}fps {p['resolution'][0]}x{p['resolution'][1]}\n\n"
        f"{p.get('notes','')}\n\n"
        "Open `timeline.blend` (EDIT scene = VSE timeline, RIG-LINKS scene = "
        "rig references). Edit `project.json`, then rebuild with "
        "`tools/timeline_projects.py build " + p["slug"] + "`. "
        "Media/rigs are referenced by repo path, never copy-pasted.\n\n"
        f"Verdict: {p.get('verdict','NOT APPROVED pending owner verdict')}\n")
    sync_registry()
    return d


def cmd_new(slug, name):
    assert SLUG_RE.match(slug), f"bad slug {slug}"
    assert not (PROJECTS / slug).exists(), f"{slug} already exists"
    write_project({
        "name": name, "slug": slug, "status": "draft", "fps": 24,
        "resolution": [1280, 720], "duration_s": 30.0,
        "strips": [], "markers": [], "rigs": [],
        "notes": "New saved project. Add strips/rigs in project.json.",
        "verdict": "NOT APPROVED pending owner verdict"})
    print("created", slug)


def cmd_save_as(slug, new_slug, new_name):
    assert SLUG_RE.match(new_slug), f"bad slug {new_slug}"
    assert not (PROJECTS / new_slug).exists(), f"{new_slug} already exists"
    p = load_project(slug)
    p["slug"], p["name"], p["status"] = new_slug, new_name, "draft"
    p["notes"] = (p.get("notes", "") +
                  f"\nSaved-as from {slug}; edit freely, original untouched.")
    write_project(p)
    print(f"saved-as {slug} -> {new_slug} ({new_name})")


def validate(p):
    errs = []
    if not SLUG_RE.match(p.get("slug", "")):
        errs.append("bad slug")
    if not p.get("name"):
        errs.append("missing name")
    if not p.get("actual_filename"):
        errs.append("missing actual_filename label")
    if not p.get("role"):
        errs.append("missing role (episode/other/reference/superseded)")
    if len(p.get("layers", [])) < 5:
        errs.append("missing full layers picture/rigs/production/post/audio")
    if len(p.get("editors", [])) < 4:
        errs.append("missing full editors")
    by_channel = {}
    for s in p.get("strips", []):
        if not s["media"].get("repo_path"):
            errs.append(f"strip {s['name']}: no repo_path (copy-paste ban)")
        end = s["start_s"] + (s.get("duration_s") or 0)
        for other in by_channel.get(s["channel"], []):
            if s["start_s"] < other[1] - 1e-6 and other[0] < end - 1e-6:
                errs.append(f"channel {s['channel']} overlap: {s['name']}")
        by_channel.setdefault(s["channel"], []).append((s["start_s"], end))
        if end > p["duration_s"] + 0.5:
            errs.append(f"strip {s['name']} ends past project duration")
    for r in p.get("rigs", []):
        if not r.get("repo_path"):
            errs.append(f"rig {r.get('character')}: no repo_path reference")
    for m in p.get("markers", []):
        if not (0 <= m["t_s"] <= p["duration_s"]):
            errs.append(f"marker {m['name']} outside duration")
    return errs


def cmd_validate(slug=None):
    slugs = [slug] if slug else [d.name for d in sorted(PROJECTS.iterdir())
                                  if (d / "project.json").exists()]
    bad = 0
    for s in slugs:
        errs = validate(load_project(s))
        print(("PASS " if not errs else "FAIL ") + s +
              ("" if not errs else ": " + "; ".join(errs)))
        bad += bool(errs)
    if bad:
        raise SystemExit(1)


def cmd_build(slug, repo_root=None):
    cmd_validate(slug)
    args = ["blender", "-b", "--python",
            str(ROOT / "tools" / "build_timeline.py"), "--",
            str(PROJECTS / slug)]
    if repo_root:
        args += ["--repo-root", repo_root]
    out = subprocess.run(args, capture_output=True, text=True)
    print("\n".join(l for l in out.stdout.splitlines()
                    if l.startswith(("SAVED", "STRIP", "MARKERS", "RIGS"))))
    if out.returncode:
        print(out.stderr[-2000:])
        raise SystemExit(out.returncode)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] == "list":
        cmd_list()
    elif a[0] == "info":
        cmd_info(a[1])
    elif a[0] == "new":
        cmd_new(a[1], a[2])
    elif a[0] == "save-as":
        cmd_save_as(a[1], a[2], a[3])
    elif a[0] == "validate":
        cmd_validate(a[1] if len(a) > 1 else None)
    elif a[0] == "build":
        cmd_build(a[1], a[3] if len(a) > 3 and a[2] == "--repo-root" else None)
    else:
        raise SystemExit(__doc__)
