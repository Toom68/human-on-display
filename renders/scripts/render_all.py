"""CLI render runner for HUMAN ON DISPLAY v2 (Worker W18b / R2 Art Direction).

Usage:
    /home/ubuntu/blender/blender --background --python renders/scripts/render_all.py -- --shots all --samples 64
"""

import argparse
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from build_scene import SceneBuilder
from config import RENDERS_ROOT, WALL_Z_CENTER, board_to_world


def setup_camera(
    name: str,
    loc: tuple[float, float, float],
    target: tuple[float, float, float],
    lens: float = 50.0,
    ortho: bool = False,
    ortho_scale: float = 1.05,
    dof_fstop: float | None = None,
) -> bpy.types.Object:
    cdata = bpy.data.cameras.new(name)
    if ortho:
        cdata.type = "ORTHO"
        cdata.ortho_scale = ortho_scale
    else:
        cdata.type = "PERSP"
        cdata.lens = lens
        cdata.sensor_width = 36.0
    cdata.clip_start = 0.01
    cdata.clip_end = 50.0

    cam = bpy.data.objects.new(name, cdata)
    cam.location = loc
    direction = Vector(target) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(cam)

    if dof_fstop is not None and not ortho:
        cdata.dof.use_dof = True
        cdata.dof.focus_distance = direction.length
        cdata.dof.aperture_fstop = dof_fstop

    bpy.context.scene.camera = cam
    return cam


SHOTS = {
    "hero_3q": {
        "out": RENDERS_ROOT / "hero/01_hero_gallery_3quarter.png",
        "res": (1920, 1280),
        "mode": "gallery",
        "cam": lambda: setup_camera(
            "Cam_Hero3Q",
            (-0.42, -1.28, WALL_Z_CENTER - 0.05),
            (0.02, 0.0, WALL_Z_CENTER),
            lens=42.0,
            dof_fstop=5.6,
        ),
    },
    "hero_front": {
        "out": RENDERS_ROOT / "hero/02_hero_front_moody.png",
        "res": (1920, 1280),
        "mode": "gallery",
        "cam": lambda: setup_camera(
            "Cam_HeroFront",
            (0.0, -1.32, WALL_Z_CENTER),
            (0.0, 0.0, WALL_Z_CENTER),
            lens=48.0,
        ),
    },
    "closeup_heart": {
        "out": RENDERS_ROOT / "closeups/03_closeup_heart_ribcage.png",
        "res": (1600, 1200),
        "mode": "gallery",
        "cam": lambda: setup_camera(
            "Cam_Heart",
            board_to_world(285, 315, 300),
            board_to_world(195, 365, 28),
            lens=55.0,
            dof_fstop=4.5,
        ),
    },
    "closeup_eye": {
        "out": RENDERS_ROOT / "closeups/04_closeup_dominant_eye.png",
        "res": (1600, 1200),
        "mode": "gallery",
        "cam": lambda: setup_camera(
            "Cam_DomEye",
            board_to_world(412, 438, 215),
            board_to_world(370, 470, 28),
            lens=64.0,
            dof_fstop=3.8,
        ),
    },
    "closeup_pipe": {
        "out": RENDERS_ROOT / "closeups/05_closeup_pipe_highway.png",
        "res": (1600, 1200),
        "mode": "gallery",
        "cam": lambda: setup_camera(
            "Cam_PipeHighway",
            board_to_world(200, 175, 275),
            board_to_world(265, 232, 26),
            lens=54.0,
            dof_fstop=4.5,
        ),
    },
    "closeup_throat": {
        "out": RENDERS_ROOT / "closeups/06_closeup_throat_corner.png",
        "res": (1600, 1200),
        "mode": "gallery",
        "cam": lambda: setup_camera(
            "Cam_ThroatCorner",
            board_to_world(685, 370, 445),
            board_to_world(795, 405, 24),
            lens=46.0,
            dof_fstop=5.0,
        ),
    },
    "closeup_crossed_eye": {
        "out": RENDERS_ROOT / "closeups/06b_closeup_crossed_eye_cp1.png",
        "res": (1600, 1200),
        "mode": "gallery",
        "cam": lambda: setup_camera(
            "Cam_CrossedEye",
            board_to_world(185, 115, 220),
            board_to_world(118, 155, 22),
            lens=58.0,
            dof_fstop=4.0,
        ),
    },
    "lighting_red": {
        "out": RENDERS_ROOT / "lighting_study/07_lighting_dark_inlets_red.png",
        "res": (1920, 1280),
        "mode": "inlets_red",
        "cam": lambda: setup_camera(
            "Cam_LightingRed",
            (0.0, -1.32, WALL_Z_CENTER),
            (0.0, 0.0, WALL_Z_CENTER),
            lens=48.0,
        ),
    },
    "topview_base": {
        "out": RENDERS_ROOT / "diagrams/_topview_base.png",
        "res": (1920, 1280),
        "mode": "diagram",
        "cam": lambda: setup_camera(
            "Cam_TopOrtho",
            (0.0, -1.5, WALL_Z_CENTER),
            (0.0, 0.0, WALL_Z_CENTER),
            ortho=True,
            ortho_scale=0.985,
        ),
    },
}


def parse_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    p = argparse.ArgumentParser()
    p.add_argument("--shots", nargs="+", default=["all"])
    p.add_argument("--samples", type=int, default=64)
    p.add_argument("--scale", type=int, default=100, help="Resolution percentage (e.g. 50 for fast test)")
    p.add_argument("--save-blend", type=Path, default=None, help="Optional path to save assembled .blend file")
    return p.parse_args(argv)


def main():
    args = parse_args()
    builder = SceneBuilder(seed=42)
    audit = builder.build_all()

    audit_path = RENDERS_ROOT / "cad_audit.json"
    audit_path.write_text(json.dumps(audit, indent=2))
    total_stl_instances = sum(e["count"] for e in audit["real_cad_loaded"])
    print(
        f"[W18b] Scene built. Real CAD groups: {len(audit['real_cad_loaded'])} "
        f"({total_stl_instances} STL instances), Stand-ins: {len(audit['procedural_standins'])}"
    )

    if args.save_blend is not None:
        blend_path = args.save_blend.resolve()
        blend_path.parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
        print(f"[W18b] Saved Blender scene -> {blend_path}")

    shot_keys = list(SHOTS.keys()) if "all" in args.shots else args.shots
    scene = bpy.context.scene
    scene.cycles.samples = args.samples
    scene.render.resolution_percentage = args.scale

    for key in shot_keys:
        if key not in SHOTS:
            print(f"[W18b] Unknown shot: {key}")
            continue
        spec = SHOTS[key]
        builder.build_lighting(spec["mode"])
        spec["cam"]()
        scene.render.resolution_x, scene.render.resolution_y = spec["res"]
        out_path = spec["out"]
        out_path.parent.mkdir(parents=True, exist_ok=True)
        scene.render.filepath = str(out_path)
        print(f"[W18b] Rendering {key} -> {out_path} ({spec['res'][0]}x{spec['res'][1]} @ {args.scale}%, {args.samples} spp)")
        bpy.ops.render.render(write_still=True)
        print(f"[W18b] Done {key}")


if __name__ == "__main__":
    main()
