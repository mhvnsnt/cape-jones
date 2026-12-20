#!/usr/bin/env python3
"""Cape Jones Standards and Gates checker — read before every build.

Read-only on every source folder. Writes only gate-results-20261220.json
next to this script. A gate is PASS only with evidence found on disc;
manual gates are NOT_CHECKED, never faked as PASS.
Run: python3 check_gates.py
"""
import csv, json, os, re, struct, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
RIG = os.path.dirname(HERE)
WS = os.path.dirname(RIG)
HD = os.path.join(RIG, "sunset-punch-high-density-20261102")
V6 = os.path.join(RIG, "rig-34-locked-neck-v6-cape-collar-20261101")
CLEAN = os.path.join(RIG, "episode-cj01-cj30-clean-20261101")
CHARLIE = os.path.join(RIG, "charlie-piece-placement-fix-v3-4-20261102")
LEGS = os.path.join(RIG, "blender523-legs-fixed-20261101")
SNAP = os.path.join(RIG, "blender523-motion-arm-snap-early-20261101")
SHOWCASE = os.path.join(RIG, "showcase")

def exists(p): return os.path.exists(p)
def size(p): return os.path.getsize(p) if os.path.exists(p) else 0
def png_size(p):
    try:
        with open(p, "rb") as f:
            head = f.read(24)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", head[16:24])
    except OSError:
        pass
    return None

rows = []
log_path = os.path.join(HD, "sunset-punch-high-density-per-shot-log-20261102.csv")
if exists(log_path):
    with open(log_path, newline="") as f:
        rows = list(csv.DictReader(f))

def hd_videos():
    out, scratch = [], []
    for root, dirs, files in os.walk(HD):
        for fn in files:
            if fn.lower().endswith((".mp4", ".mov", ".webm")):
                p = os.path.join(root, fn)
                (scratch if os.sep + "scratch" in p else out).append(
                    {"path": os.path.relpath(p, RIG), "bytes": size(p)})
    return out, scratch

def check(gid):
    """Return (status, evidence)."""
    if gid == "RIG-01":
        need = ["OFFICIAL-V6-20261101.md", "MANIFEST-CAPE-COLLAR-V6-20261101.json",
                "poses/default-sitting-pose-locked-neck-v6-cape-collar-20261101.png",
                "animation-idle/sit-idle-neck-v6-cape-collar-20261101.mp4",
                "animation-lean/sit-lean-neck-v6-cape-collar-20261101.mp4"]
        found = [n for n in need if size(os.path.join(V6, n)) > 0]
        return ("PASS" if len(found) == len(need) else "FAIL",
                f"{len(found)}/{len(need)} V6 default files present: {found}")
    if gid == "RIG-02":
        dirs = [d for d in os.listdir(RIG) if "v7c" in d.lower()] if exists(RIG) else []
        return ("NOT_CHECKED",
                f"front-rig folders found locally ({len(dirs)}: {sorted(dirs)[:6]}); "
                "which rig a given shot used must be named in that shot's build log (manual)")
    if gid == "RIG-03":
        p = os.path.join(LEGS, "gate-result-legs.json")
        if not exists(p): return "FAIL", "legs-fixed gate result file missing"
        d = json.load(open(p)); c = d.get("checks", {})
        ok = str(d.get("check", "")).startswith("PASS") and \
            c.get("leg1_hip_pivot_on_socket_px") == [0, 0] and \
            c.get("leg2_hip_pivot_on_socket_px") == [0, 0]
        return ("PASS" if ok else "FAIL",
                f"check={d.get('check')}; pivots leg1={c.get('leg1_hip_pivot_on_socket_px')} "
                f"leg2={c.get('leg2_hip_pivot_on_socket_px')}; known limits recorded: {len(d.get('known_limits', []))}")
    if gid in ("RIG-04", "RIG-05", "LAY-02", "MOV-02", "MOV-03"):
        if not rows: return "FAIL", "per-shot log missing or empty: " + log_path
        if gid == "RIG-04":
            fails = sum(int(re.search(r"'FAIL': (\d+)", r["knee_feet"]).group(1))
                        for r in rows if "'FAIL'" in r.get("knee_feet", ""))
            return ("PASS" if fails == 0 else "FAIL",
                    f"{len(rows)} shots in log; total knee-feet FAIL entries = {fails} (log evidence)")
        if gid == "RIG-05":
            gaps = [float(r["elbow_gap_px"]) for r in rows]
            return ("PASS" if max(gaps) == 0 else "FAIL",
                    f"{len(rows)} shots; max elbow gap = {max(gaps)} px (log evidence)")
        if gid == "LAY-02":
            bad = [r["shot"] for r in rows if r["shin_boot_visible"] != "PASS"
                   or int(r["shin_boot_visible_px"]) <= 0]
            return ("PASS" if not bad else "FAIL",
                    f"{len(rows)-len(bad)}/{len(rows)} shots shin/boot visible PASS; failing: {bad}")
        if gid == "MOV-02":
            ups = [float(r["unique_per_sec"]) for r in rows]
            under24 = [rows[i]["shot"] for i, v in enumerate(ups) if v < 24.0]
            return ("PASS" if min(ups) >= 12.0 else "FAIL",
                    f"unique poses/sec min={min(ups)} max={max(ups)} over {len(rows)} shots; "
                    f"below the 24 action target: {under24}")
        means = [float(r["movement_groups_per_frame_mean"]) for r in rows]
        return ("PASS" if min(means) > 4 else "FAIL",
                f"movement groups/frame mean-of-shot range {min(means)}-{max(means)}; "
                "effects column present as an extra layer in every row: "
                f"{all(r.get('effects') for r in rows)}")
    if gid == "RIG-07":
        need = ["REPORT-20261102.md", "assembly_v3_4.json",
                "cape-jones-charlie-interaction-v3-4-20261102.mp4",
                "contact-sheet-charlie-interaction-v3-4-20261102.png"]
        found = [n for n in need if size(os.path.join(CHARLIE, n)) > 0]
        layers = sorted(os.listdir(os.path.join(CHARLIE, "layers_v3_4"))) \
            if exists(os.path.join(CHARLIE, "layers_v3_4")) else []
        ok = len(found) == len(need)
        return ("PASS" if ok else "FAIL",
                f"corrected Charlie build v3.4: {len(found)}/{len(need)} key files present; "
                f"{len(layers)} local layer files {layers}. Note: donor layered file has 9 layers; "
                "this local corrected build stores 6 layer files — do not claim 9 locally. "
                "Builders must still name v3.4 as source (manual).")
    if gid == "MOV-01":
        ups = [float(r["unique_per_sec"]) for r in rows] if rows else []
        vids, scratch = hd_videos()
        ok = bool(ups) and min(ups) >= 12.0 and bool(vids)
        return ("PASS" if ok else "FAIL",
                f"pose density min={min(ups) if ups else 'no log'}/sec over {len(rows)} shots, "
                f"but finished video files outside scratch in high-density folder: {vids}; "
                f"scratch-only segments: {scratch}. Density alone does not make a clip claim true.")
    if gid == "MOV-04":
        p = os.path.join(SNAP, "snap-early-verify.json")
        if not exists(p): return "FAIL", "snap-early verify file missing"
        d = json.load(open(p))
        ok = d["new_snap_frame"] < d["old_snap_frame"] and d["snap_z"] > d["torso_z"]
        return ("PASS" if ok else "FAIL",
                f"snap starts frame {d['new_snap_frame']} (old peak frame {d['old_snap_frame']}), "
                f"held {d['new_snap_hold_frames']}, off frame {d['snap_off_frame']}; "
                f"snap height {d['snap_z']} above torso {d['torso_z']}, head {d['head_z']}")
    if gid == "LAY-04":
        sheet = os.path.join(HD, "sunset-punch-high-density-contact-sheet-20261102.png")
        still = os.path.join(V6, "poses/default-sitting-pose-locked-neck-v6-cape-collar-20261101.png")
        dims = {os.path.basename(p): png_size(p) for p in (sheet, still)}
        square = [k for k, v in dims.items() if v and v[0] == v[1]]
        return ("NOT_CHECKED",
                f"checked still dimensions {dims}; square files: {square}. "
                "Whether a crop cuts content is a visual check (manual).")
    if gid == "HON-01":
        labels = [f for f in os.listdir(HERE) if f.startswith("TEST-STILL-LABEL")]
        stills = [f for f in os.listdir(HERE) if f.startswith("TEST-STILL-") and f.endswith(".png")]
        ok = bool(labels) and bool(stills)
        return ("PASS" if ok else "FAIL",
                f"honestly labelled test still in this folder: {stills}; label note: {labels}")
    if gid == "HON-05":
        hits = []
        for root, dirs, files in os.walk(SHOWCASE):
            dirs[:] = [d for d in dirs if d not in ("luts-30", "luts-33-upgraded",
                        "luts-spectrum", "luts-spectrum-v2", "lut-approval")]
            hits += [os.path.relpath(os.path.join(root, f), RIG)
                     for f in files if "mistake" in f.lower()]
        return ("PASS" if hits else "FAIL",
                f"plainly named mistake notes found in showcase: {hits if hits else 'none'} "
                "(this standards doc now records the known mistakes; a showcase mistake note is still owed)")
    if gid == "FIL-01":
        dated = [f for f in os.listdir(HERE) if "20261220" in f]
        return ("NOT_CHECKED",
                f"dated files in this folder: {sorted(dated)}. "
                "No-overwrite of Mars-seen versions is checked per delivery (manual).")
    if gid == "FIL-03":
        key = [log_path, os.path.join(HD, "sunset-punch-high-density-contact-sheet-20261102.png")]
        present = [os.path.relpath(p, RIG) for p in key if size(p) > 0]
        vids, scratch = hd_videos()
        ok = len(present) == len(key) and not scratch
        return ("PASS" if ok else "FAIL",
                f"key outputs in workspace: {present}; scratch-only video segments: {scratch} "
                "(sole copy in scratch = the temporary-storage failure this gate bans)")
    if gid == "FIL-04":
        vids, scratch = hd_videos()
        return ("PASS" if vids else "FAIL",
                f"finished video files outside scratch: {vids}; scratch segments: {scratch}; "
                f"out/ folder files: {os.listdir(os.path.join(HD,'out')) if exists(os.path.join(HD,'out')) else 'missing'}")
    if gid == "FIL-05":
        need = ["README.md", "STANDARDS-AND-GATES-20261220.md", "gates-20261220.json",
                "check_gates.py", "REFER-BACK-INDEX-ADDITION-20261220.md"]
        found = [n for n in need if size(os.path.join(HERE, n)) > 0]
        return ("PASS" if len(found) == len(need) else "FAIL",
                f"{len(found)}/{len(need)} plainly named standards files present: {found}")
    if gid == "FIL-06":
        return "PASS", "this checker only reads source folders and writes gate-results-20261220.json in its own folder"
    if gid == "SHO-01":
        finals = os.path.join(CLEAN, "finals")
        shots = sorted(f for f in os.listdir(finals) if f.startswith("CJ-")) if exists(finals) else []
        nums = sorted({int(re.match(r"CJ-(\d+)", f).group(1)) for f in shots})
        ep = [f for f in os.listdir(CLEAN) if f.endswith(".mp4")] if exists(CLEAN) else []
        ok = nums == list(range(1, 31))
        return ("PASS" if ok else "FAIL",
                f"{len(nums)}/30 clean shots present (numbers {nums[:3]}..{nums[-3:] if nums else []}); "
                f"clean episode video files: {[(f, size(os.path.join(CLEAN,f))) for f in ep]}")
    if gid == "SHO-07":
        cand = [os.path.join(WS, "mochiichao-work", "western-heart-anims"),
                os.path.join(WS, "western-heart-update-20261102")]
        found = []
        for c in cand:
            if exists(c):
                files = os.listdir(c)
                found.append({"path": os.path.relpath(c, WS), "top_level_files": len(files),
                              "summaries": sum(1 for f in files if f.endswith("SUMMARY.md")),
                              "videos_top_level": [f for f in files if f.endswith((".mp4", ".mov"))][:10]})
        return ("PASS" if found else "FAIL",
                f"western-heart folders found locally: {found}. "
                "Cut/video files were not found at top level of these folders; "
                "this PASS covers findability only, not a finished cut.")
    return "NOT_CHECKED", "manual gate: needs a human/visual check or repo verification; not faked as PASS"

def main():
    data = json.load(open(os.path.join(HERE, "gates-20261220.json")))
    results = []
    for g in data["gates"]:
        status, evidence = check(g["id"])
        results.append({"id": g["id"], "group": g["group"], "name": g["name"],
                        "automation": g["automation"], "status": status, "evidence": evidence})
    counts = Counter(r["status"] for r in results)
    total = len(results)
    summary = {k: {"count": counts.get(k, 0),
                   "percent": round(100 * counts.get(k, 0) / total, 1)}
               for k in ("PASS", "FAIL", "NOT_CHECKED")}
    by_group = {}
    for grp in sorted({r["group"] for r in results}):
        sub = [r for r in results if r["group"] == grp]
        c = Counter(r["status"] for r in sub)
        by_group[grp] = {k: c.get(k, 0) for k in ("PASS", "FAIL", "NOT_CHECKED")}
        by_group[grp]["total"] = len(sub)
    out = {"title": "Cape Jones Standards and Gates — check results",
           "date": "2026-12-20", "total_gates": total, "summary": summary,
           "by_group": by_group, "results": results,
           "note": "PASS only with evidence on disc. Manual gates are NOT_CHECKED, never faked."}
    with open(os.path.join(HERE, "gate-results-20261220.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(f"total {total} gates")
    for k in ("PASS", "FAIL", "NOT_CHECKED"):
        print(f"{k}: {summary[k]['count']}/{total} = {summary[k]['percent']}%")
    for r in results:
        print(f"{r['status']:11s} {r['id']} {r['name']}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
