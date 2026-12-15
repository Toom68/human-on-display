#!/usr/bin/env python3
"""
Export all W15 Heart Ribcage + Takeover Clamp STLs, validate every STL
watertight/manifold/single-component with trimesh + admesh, verify Bambu Lab
A1 Mini (180x180x180 mm) fit, and render multi-pose assembly PNGs.
"""
import json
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
    "ribcage_backplate",
    "rib_01_upper",
    "rib_02_main_clamp",
    "rib_03_mid",
    "rib_04_bent_misfit",
    "pivot_clevis",
    "actuator_bar",
    "spring_compliance_stage",
    "reduction_rocker",
    "servo_dual_cam",
    "servo_mount_rear",
    "takeover_clamp_arm",
    "takeover_clamp_pad",
    "endstop_bumper",
]

RENDERS = [
    # (filename, D_args, camera_str)
    ("pose_01_rest_front34.png",
     ["SERVO_DEG=0.0", "SHOW_HEART=true", "SHOW_BOARD=true", "SHOW_RATCHET=true", "SHOW_REAR_MECH=false"],
     "5,0,22,52,0,32,310"),
    ("pose_02_tightened_front34.png",
     ["SERVO_DEG=38.5", "SHOW_HEART=true", "SHOW_BOARD=true", "SHOW_RATCHET=true", "SHOW_REAR_MECH=false"],
     "5,0,22,52,0,32,310"),
    ("pose_03_clamped_front34.png",
     ["SERVO_DEG=55.0", "SHOW_HEART=true", "SHOW_BOARD=true", "SHOW_RATCHET=true", "SHOW_REAR_MECH=false"],
     "5,0,22,52,0,32,310"),
    ("pose_04_rest_side_profile.png",
     ["SERVO_DEG=0.0", "SHOW_HEART=true", "SHOW_BOARD=true", "SHOW_RATCHET=false", "SHOW_REAR_MECH=true"],
     "-5,0,16,86,0,4,260"),
    ("pose_05_clamped_side_profile.png",
     ["SERVO_DEG=55.0", "SHOW_HEART=true", "SHOW_BOARD=true", "SHOW_RATCHET=false", "SHOW_REAR_MECH=true"],
     "-5,0,16,86,0,4,260"),
    ("pose_06_rear_mechanism.png",
     ["SERVO_DEG=38.5", "SHOW_HEART=false", "SHOW_BOARD=false", "SHOW_RATCHET=false", "SHOW_REAR_MECH=true"],
     "-20,-12,-18,145,0,195,230"),
    ("pose_07_top_layout_ratchet.png",
     ["SERVO_DEG=0.0", "SHOW_HEART=true", "SHOW_BOARD=true", "SHOW_RATCHET=true", "SHOW_REAR_MECH=false"],
     "15,-5,15,8,0,0,360"),
]


def run_cmd(cmd):
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.returncode, res.stdout, res.stderr


def validate_stl(stl_path: Path):
    # Recompute exact facet normal vectors (zero vertex/face changes) if needed
    _, ad_pre, _ = run_cmd(["admesh", str(stl_path)])
    if re.search(r"Normals fixed\s*:\s*[1-9]", ad_pre):
        run_cmd(["admesh", "--no-check", "--normal-values", f"--write-binary-stl={stl_path}", str(stl_path)])

    mesh = trimesh.load_mesh(str(stl_path), force="mesh")
    extents = [round(float(x), 2) for x in mesh.extents]
    fits_a1 = all(x <= 180.0 for x in extents)
    components = len(mesh.split(only_watertight=False))

    _, ad_out, _ = run_cmd(["admesh", str(stl_path)])
    ad_summary = {}
    for key in [
        "Degenerate facets",
        "Edges fixed",
        "Facets removed",
        "Facets added",
        "Facets reversed",
        "Backwards edges",
        "Normals fixed",
    ]:
        m = re.search(rf"{key}\s*:\s*(\d+)", ad_out)
        if m:
            ad_summary[key] = int(m.group(1))

    ad_clean = all(v == 0 for v in ad_summary.values())

    return {
        "file": stl_path.name,
        "faces": int(len(mesh.faces)),
        "vertices": int(len(mesh.vertices)),
        "watertight": bool(mesh.is_watertight),
        "winding_consistent": bool(mesh.is_winding_consistent),
        "is_volume": bool(mesh.is_volume),
        "volume_cm3": round(float(mesh.volume) / 1000.0, 3),
        "est_pla_grams": round(float(mesh.volume) / 1000.0 * 1.24 * 0.45, 1),
        "bbox_mm": extents,
        "fits_a1_mini": fits_a1,
        "components": components,
        "admesh": ad_summary,
        "admesh_clean": ad_clean,
    }


def main():
    report = []
    failures = []

    print(f"=== Exporting & Validating {len(PARTS)} STL parts ===")
    scad_parts = SCAD_DIR / "ribcage_parts.scad"
    for name in PARTS:
        stl_path = STL_DIR / f"{name}.stl"
        cmd = ["openscad", "-o", str(stl_path), "-D", f'PART="{name}"', str(scad_parts)]
        rc, out, err = run_cmd(cmd)
        if rc != 0 or not stl_path.exists():
            print(f"[FAIL] {name}.stl: openscad rc={rc}\n{err}")
            failures.append((name, err))
            continue

        info = validate_stl(stl_path)
        warnings = [l for l in err.splitlines() if "WARNING" in l or "ERROR" in l]
        info["openscad_warnings"] = warnings
        report.append(info)

        ok = (
            info["watertight"]
            and info["is_volume"]
            and info["winding_consistent"]
            and info["fits_a1_mini"]
            and info["components"] == 1
            and info["admesh_clean"]
            and len(warnings) == 0
        )
        status = "PASS" if ok else "FAIL"
        print(
            f"[{status}] {info['file']:28s} | wt={info['watertight']} vol={info['volume_cm3']:6.2f}cm3 "
            f"| bbox={info['bbox_mm']} | comp={info['components']} | admesh_clean={info['admesh_clean']}"
        )
        if not ok:
            failures.append((name, info))

    (ROOT / "validation_report.json").write_text(json.dumps(report, indent=2))

    print(f"\n=== Rendering {len(RENDERS)} multi-pose PNGs ===")
    scad_asm = SCAD_DIR / "ribcage_assembly.scad"
    for png_name, d_args, cam in RENDERS:
        png_path = RENDER_DIR / png_name
        cmd = [
            "xvfb-run", "-a", "openscad",
            "--imgsize=1200,900",
            "--colorscheme=Tomorrow Night",
            f"--camera={cam}",
            "-o", str(png_path),
        ]
        for d in d_args:
            cmd += ["-D", d]
        cmd.append(str(scad_asm))
        rc, out, err = run_cmd(cmd)
        if rc == 0 and png_path.exists():
            print(f"[OK]   {png_name:32s} ({png_path.stat().st_size // 1024} KB)")
        else:
            print(f"[FAIL] {png_name}: rc={rc}\n{err}")
            failures.append((png_name, err))

    if failures:
        print(f"\n!!! {len(failures)} issues detected !!!")
        for f in failures:
            print("  -", f[0], ":", f[1])
        sys.exit(1)

    print("\nALL 14 STLS VALIDATED WATERTIGHT/MANIFOLD/A1-MINI AND ALL 7 RENDERS SUCCEEDED!")


if __name__ == "__main__":
    main()
