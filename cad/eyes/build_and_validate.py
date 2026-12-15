#!/usr/bin/env python3
"""
Export all W7 Eye Mechanism STLs, validate every STL watertight/manifold
with trimesh + admesh, check Bambu Lab A1 Mini (180x180x180 mm) fit,
and render multi-pose assembly PNGs.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path
import trimesh

ROOT = Path(__file__).resolve().parent
SCAD_DIR = ROOT / "scad"
STL_DIR = ROOT / "stl"
RENDER_DIR = ROOT / "renders"
STL_DIR.mkdir(exist_ok=True)
RENDER_DIR.mkdir(exist_ok=True)

PARTS = [
    # (output_stl_name, scad_file, extra_D_args)
    ("eyeball_24mm_gimbal.stl",      "eyeball_24mm.scad",       ['PART="gimbal"']),
    ("eyeball_24mm_trapped.stl",     "eyeball_24mm.scad",       ['PART="trapped"']),
    ("eyeball_24mm_hidden.stl",      "eyeball_24mm.scad",       ['PART="hidden"']),

    ("dominant_housing.stl",         "eye_dominant.scad",       ['PART="housing"']),
    ("dominant_pan_yoke.stl",        "eye_dominant.scad",       ['PART="pan_yoke"']),
    ("dominant_eyelid_upper.stl",    "eye_dominant.scad",       ['PART="eyelid_upper"']),
    ("dominant_eyelid_lower.stl",    "eye_dominant.scad",       ['PART="eyelid_lower"']),
    ("dominant_rear_plate.stl",      "eye_dominant.scad",       ['PART="rear_plate"']),
    ("servo_horn_single_10mm.stl",   "eye_dominant.scad",       ['PART="horn_single"']),
    ("servo_horn_eyelid_dual.stl",   "eye_dominant.scad",       ['PART="horn_eyelid"']),

    ("simple_housing.stl",           "eye_simple_pantilt.scad", ['PART="housing"']),
    ("simple_rear_plate.stl",        "eye_simple_pantilt.scad", ['PART="rear_plate"']),

    ("rev4_gear_mount.stl",          "rev4_occluding_gear.scad",['PART="gear_mount"']),
    ("rev4_occluding_gear.stl",      "rev4_occluding_gear.scad",['PART="occluding_gear"']),
    ("rev4_gear_cap.stl",            "rev4_occluding_gear.scad",['PART="gear_cap"']),

    ("trapped_housing.stl",          "eye_trapped.scad",        ['PART="housing"']),
    ("trapped_rear_plate.stl",       "eye_trapped.scad",        ['PART="rear_plate"']),

    ("hidden_housing.stl",           "eye_hidden.scad",         ['PART="housing"']),
    ("hidden_swing_arm.stl",         "eye_hidden.scad",         ['PART="swing_arm"']),
    ("hidden_rear_plate.stl",        "eye_hidden.scad",         ['PART="rear_plate"']),
]

RENDERS = [
    # (png_name, scad_file, D_args, camera_str)
    ("dominant_neutral.png",       "eye_dominant.scad",       ['PART="assembly"', 'PAN_ANG=0', 'TILT_ANG=0', 'LID_OPEN=0.75'],    "0,0,-15,62,0,35,145"),
    ("dominant_look_squint.png",   "eye_dominant.scad",       ['PART="assembly"', 'PAN_ANG=30', 'TILT_ANG=18', 'LID_OPEN=0.35'],  "0,0,-15,58,0,28,145"),
    ("dominant_blink_rear.png",    "eye_dominant.scad",       ['PART="assembly"', 'PAN_ANG=-20', 'TILT_ANG=-12', 'LID_OPEN=0.0'], "0,0,-18,118,0,215,155"),
    ("rev4_occluding_open.png",    "rev4_occluding_gear.scad",['PART="assembly"', 'GEAR_ANG=36', 'PAN_ANG=-15', 'TILT_ANG=8'],    "10,0,-10,55,0,25,170"),
    ("rev4_occluding_covered.png", "rev4_occluding_gear.scad",['PART="assembly"', 'GEAR_ANG=0', 'PAN_ANG=12', 'TILT_ANG=-5'],     "10,0,-10,55,0,25,170"),
    ("trapped_pan_left.png",       "eye_trapped.scad",        ['PART="assembly"', 'PAN_ANG=-30'],                                  "0,-5,-16,60,0,35,130"),
    ("trapped_pan_right.png",      "eye_trapped.scad",        ['PART="assembly"', 'PAN_ANG=30'],                                   "0,-5,-16,115,0,215,135"),
    ("hidden_retracted.png",       "eye_hidden.scad",         ['PART="assembly"', 'REVEAL=0.0'],                                   "0,0,-16,52,0,22,155"),
    ("hidden_peeking.png",         "eye_hidden.scad",         ['PART="assembly"', 'REVEAL=1.0'],                                   "0,0,-16,52,0,22,155"),
    ("hidden_rear_service.png",    "eye_hidden.scad",         ['PART="assembly"', 'REVEAL=0.6'],                                   "0,0,-18,118,0,210,155"),
]

def run_cmd(cmd):
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.returncode, res.stdout, res.stderr

def validate_stl(stl_path: Path):
    mesh = trimesh.load_mesh(str(stl_path), force="mesh")
    extents = [round(float(x), 2) for x in mesh.extents]
    fits_a1 = all(x <= 180.0 for x in extents)
    components = len(mesh.split(only_watertight=False))

    # Run admesh check (read-only analysis, no write)
    rc, out, err = run_cmd(["admesh", "--no-check", "--exact", str(stl_path)])
    ad_rc, ad_out, _ = run_cmd(["admesh", str(stl_path)])
    ad_summary = {}
    for key in ["Degenerate facets", "Edges fixed", "Facets removed", "Facets added", "Facets reversed", "Backwards edges", "Normals fixed"]:
        m = re.search(rf"{key}\s*:\s*(\d+)", ad_out)
        if m:
            ad_summary[key] = int(m.group(1))

    return {
        "file": stl_path.name,
        "faces": int(len(mesh.faces)),
        "vertices": int(len(mesh.vertices)),
        "watertight": bool(mesh.is_watertight),
        "winding_consistent": bool(mesh.is_winding_consistent),
        "is_volume": bool(mesh.is_volume),
        "volume_cm3": round(float(mesh.volume) / 1000.0, 3),
        "bbox_mm": extents,
        "fits_a1_mini": fits_a1,
        "components": components,
        "admesh": ad_summary,
    }

def main():
    report = []
    failures = []

    print(f"=== Exporting & Validating {len(PARTS)} STL parts ===")
    for stl_name, scad_name, d_args in PARTS:
        stl_path = STL_DIR / stl_name
        scad_path = SCAD_DIR / scad_name
        cmd = ["openscad", "-o", str(stl_path)]
        for d in d_args:
            cmd += ["-D", d]
        cmd.append(str(scad_path))

        rc, out, err = run_cmd(cmd)
        if rc != 0 or not stl_path.exists():
            print(f"[FAIL] {stl_name}: openscad rc={rc}\n{err}")
            failures.append((stl_name, f"openscad error: {err}"))
            continue

        info = validate_stl(stl_path)
        info["openscad_warnings"] = [l for l in err.splitlines() if "WARNING" in l or "ERROR" in l]
        report.append(info)

        ok = info["watertight"] and info["is_volume"] and info["fits_a1_mini"] and info["components"] == 1
        status = "PASS" if ok else "WARN/FAIL"
        print(f"[{status}] {stl_name:28s} | wt={info['watertight']} vol={info['volume_cm3']:6.2f}cm3 | bbox={info['bbox_mm']} | comp={info['components']} | faces={info['faces']}")
        if not ok:
            failures.append((stl_name, info))

    (ROOT / "validation_report.json").write_text(json.dumps(report, indent=2))

    print(f"\n=== Rendering {len(RENDERS)} multi-pose PNGs ===")
    for png_name, scad_name, d_args, cam in RENDERS:
        png_path = RENDER_DIR / png_name
        scad_path = SCAD_DIR / scad_name
        cmd = [
            "xvfb-run", "-a", "openscad",
            "--imgsize=1000,750",
            "--colorscheme=Tomorrow Night",
            f"--camera={cam}",
            "-o", str(png_path),
        ]
        for d in d_args:
            cmd += ["-D", d]
        cmd.append(str(scad_path))
        rc, out, err = run_cmd(cmd)
        if rc == 0 and png_path.exists():
            print(f"[OK]   {png_name} ({png_path.stat().st_size // 1024} KB)")
        else:
            print(f"[FAIL] {png_name}: rc={rc} {err}")
            failures.append((png_name, err))

    if failures:
        print(f"\n!!! {len(failures)} issues detected !!!")
        sys.exit(1)
    print("\nALL STLS VALIDATED WATERTIGHT/MANIFOLD AND ALL RENDERS SUCCEEDED!")

if __name__ == "__main__":
    main()
