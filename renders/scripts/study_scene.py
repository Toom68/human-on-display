"""HUMAN ON DISPLAY — STUDY EDITION (A4) prototype render.
Reuses SceneBuilder helpers + materials from the main piece; composes the 297x210mm A4 study layout.
"""
import math
import sys
import random
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import json
from build_scene import SceneBuilder
from materials import build_all_materials

BW = 297.0
BH = 210.0
SCALE = 0.001

LAYOUT = json.loads((Path(__file__).resolve().parents[2] / "study-piece/cad/layout/study_layout.json").read_text())
STL_DIR = Path(__file__).resolve().parents[2] / "study-piece/cad/stl"


def yup(ydown):
    return BH - float(ydown)


class StudyBuilder(SceneBuilder):
    def setup_root(self):
        root = bpy.data.objects.new("StudyRoot", None)
        bpy.context.scene.collection.objects.link(root)
        # wall at Y+, face toward -Y. center piece at z~1.45m like big one but smaller
        # after scale+rot90x, local board center (148.5,105,z) maps to world (+0.1485, -z, +0.105)
        root.location = (-BW * 0.5 * SCALE, 0.0, 1.45 - BH * 0.5 * SCALE)
        root.rotation_euler = (math.pi * 0.5, 0.0, 0.0)
        root.scale = (SCALE, SCALE, SCALE)
        self.root = root

    def build_room(self):
        # gallery wall
        mesh = bpy.data.meshes.new("GalleryWall")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((2.6, 0.04, 2.0)), verts=bm.verts)
        bm.to_mesh(mesh); bm.free()
        wall = bpy.data.objects.new("GalleryWall", mesh)
        wall.location = (0.0, 0.045, 1.5)
        self._assign_mat(wall, self.mats["gallery_wall"])
        self._link(wall)
        # backing board — dark stained MDF
        self._make_box("Board", (BW, BH, 4.0), (BW*0.5, BH*0.5, -2.0), self.mats["wood_board"], bevel=0.3)
        # black FISKBO-style frame: 20mm wide flat molding standing proud
        fw = 20.0
        fr = 4.5  # frame face height above board front
        for name, size, loc in (
            ("FrameTop", (BW + 2*fw, fw, fr + 3.0), (BW*0.5, BH + fw*0.5, (fr+3.0)*0.5 - 1.0)),
            ("FrameBot", (BW + 2*fw, fw, fr + 3.0), (BW*0.5, -fw*0.5, (fr+3.0)*0.5 - 1.0)),
            ("FrameL", (fw, BH, fr + 3.0), (-fw*0.5, BH*0.5, (fr+3.0)*0.5 - 1.0)),
            ("FrameR", (fw, BH, fr + 3.0), (BW + fw*0.5, BH*0.5, (fr+3.0)*0.5 - 1.0)),
        ):
            self._make_box(name, size, loc, self.mats["frame_matte_black"], bevel=0.6)

    def build_gears(self):
        # fossil tooth-count -> nearest live STL file mapping
        live_stl = {
            "G1": "gear_G1_driver_16T.stl", "G2": "gear_G2_idler_24T.stl", "G3": "gear_G3_crank_28T.stl",
            "G4": "gear_G4_idler_20T.stl", "G5": "gear_G5_intermittent_18T.stl", "G6": "gear_G6_occluder_22T.stl",
            "G7": "gear_G7_jammed_static_20T.stl", "G8": "gear_G8_idler_24T.stl", "G9": "gear_G9_idler_24T.stl",
            "G10": "gear_G10_idler_20T.stl",
        }
        fossil_map = {"F1": ("gear_G6_occluder_22T.stl", 1.0), "F2": ("gear_G4_idler_20T.stl", 1.0),
                      "F3": ("gear_G8_idler_24T.stl", 26/24), "F4": ("gear_G3_crank_28T.stl", 1.0),
                      "F5": ("gear_G8_idler_24T.stl", 26/24)}
        ang = {"G1": 0.3, "G2": 1.1, "G3": 0.5, "G4": 2.0, "G5": 0.9, "G6": 1.7, "G8": 0.2, "G9": 1.4, "G10": 2.6}
        for gid, g in LAYOUT["gears"].items():
            bx, by = g["board"]
            pos = (bx, yup(by), g.get("z", 16) * 0.45)  # compress z bands slightly for look
            if gid in live_stl:
                stl, sc = live_stl[gid], 1.0
                mat = self.mats["gear_brass"] if gid == "G1" else (self.mats["gear_mid"] if gid in ("G2","G3","G6","G9") else self.mats["gear_deep"])
                rot = (0.0, 0.0, ang.get(gid, 0.0))
            elif gid in fossil_map:
                stl, sc = fossil_map[gid]
                mat = self.mats["gear_deep"]
                rot = (0.0, 0.0, self.rng.uniform(0, 3.0))
            else:
                continue
            p = STL_DIR / stl
            if not p.exists():
                continue
            obj = self._place_stl(f"Gear_{gid}", p, pos, rot=rot, mat=mat)
            if obj and sc != 1.0:
                obj.scale = (sc, sc, 1.0)
            # steel axle bolt at each center
            self._make_socket_bolt(f"Axle_{gid}", bx, yup(by), pos[2] + 6.5, radius=1.9, height=2.4)

    def build_flesh_fossils(self):
        # flesh packing on fossil gears: organic blobs swallowing lower halves + blood
        flesh_fossils = ["F2", "F4", "G7"]  # red flesh-packed per layout
        for fid in flesh_fossils:
            g = LAYOUT["gears"].get(fid)
            if not g:
                continue
            bx, by = g["board"]
            rp = g.get("rp", 20.0)
            self._make_organic_blob(
                f"FleshPack_{fid}", (bx + self.rng.uniform(-3, 3), yup(by) - rp*0.28, g.get("z", 16)*0.45 + 3.2),
                (rp*0.72, rp*0.60, 5.2), self.mats["gunky_flesh"],
                rot=(0, 0, self.rng.uniform(0, 3)), subdiv=3, disp_amp=1.6, disp_freq=0.11,
            )
            # wet blood pool in the mesh valley
            self._make_cyl(f"FossilBlood_{fid}", rp*0.30, 1.1, (bx + rp*0.15, yup(by) - rp*0.42, g.get("z",16)*0.45 + 6.0), self.mats["blood_fresh"], segs=18)
        # brown static fossils get smaller flesh webbing
        for fid in ["F1", "F3", "F5"]:
            g = LAYOUT["gears"].get(fid)
            if not g:
                continue
            bx, by = g["board"]
            rp = g.get("rp", 20.0)
            self._make_organic_blob(
                f"FleshWeb_{fid}", (bx - rp*0.2, yup(by) + rp*0.3, g.get("z", 16)*0.45 + 2.4),
                (rp*0.5, rp*0.42, 3.6), self.mats["eyelid_flesh"],
                rot=(0, 0, self.rng.uniform(0, 3)), subdiv=2, disp_amp=1.3, disp_freq=0.13,
            )

    def build_corner_spill(self):
        # bottom-left flesh spill pressing into the frame corner
        self._make_organic_blob(
            "BLCornerSpill", (24.0, yup(196.0), 3.0), (34.0, 26.0, 5.5), self.mats["gunky_flesh"],
            rot=(0, 0, 0.4), subdiv=3, disp_amp=2.0, disp_freq=0.09,
        )
        # armature ribs of the spill (real STL exists)
        p = STL_DIR / "w30_bl_spill_armature.stl"
        if p.exists():
            self._place_stl("BLSpillArmature", p, (24.0, yup(196.0), 1.5), rot=(0, 0, 0), mat=self.mats["eyelid_flesh"])

    def build_lung(self):
        lung = LAYOUT["lung"]
        cx, cy = lung["c"]
        r = lung["r"]
        # clamp ring + backplate real CAD
        pr = STL_DIR / "membrane_clamp_ring.stl"
        if pr.exists():
            self._place_stl("LungClampRing", pr, (cx, yup(cy), 2.0), rot=(math.pi*0.5, 0, 0), mat=self.mats["dark_plate"])
        # silicone membrane dome — half-relief lung-flavoured blob
        dome = self._make_organic_blob(
            "LungMembrane", (cx, yup(cy), 4.0), (r*0.88, r*0.88, 11.0), self.mats["lung_flesh"],
            subdiv=3, disp_amp=1.1, disp_freq=0.16,
        )
        # 6 clamp bolts around rim
        for i in range(6):
            a = i / 6.0 * 2 * math.pi + 0.3
            self._make_socket_bolt(f"LungBolt_{i}", cx + math.cos(a)*r*0.97, yup(cy) + math.sin(a)*r*0.97, 4.5, radius=1.4, height=2.0)

    def build_eye(self):
        eye = LAYOUT["eye"]
        ex, ey = eye["c"]
        eyu = yup(ey)
        # housing (real CAD, recessed)
        # (housing omitted in render — 100% buried under flesh collar per art direction)
        # flesh collar swallowing housing edges (per art direction: bury faceplate)
        self._make_organic_blob(
            "EyeFleshCollar", (ex, eyu, 5.5), (30.0, 26.0, 7.0), self.mats["eyelid_flesh"],
            subdiv=3, disp_amp=1.8, disp_freq=0.10,
        )
        # the eyeball itself peering through — slight off-center suspicious gaze
        self._build_eyeball(
            "StudyEye", (ex, eyu, 9.5), 12.5, self.mats["iris_crossed"],
            look_euler=(math.radians(8), math.radians(-14), 0.0),
        )
        # X-stapled shroud: two TORN FLESH strips crossed over the eye, narrow slit left at center
        for i, (ang, ox, oy) in enumerate(((0.62, -1.5, 1.2), (-0.62, 1.5, -1.2))):
            self._make_organic_blob(
                f"XShroudStrip_{i}", (ex + ox, eyu + oy, 16.4),
                (20.0, 5.4, 2.4), self.mats["eyelid_flesh"],
                rot=(0.0, 0.0, ang), subdiv=3, disp_amp=2.1, disp_freq=0.19,
            )
        # dark rusted U-staples pinning strip ends — two legs + crown each, clearly visible scale
        for i, (dx, dy) in enumerate(((-15, 7), (15, -7), (-15, -7), (15, 7))):
            for leg in (-1.8, 1.8):
                self._make_cyl(
                    f"StapleLeg_{i}_{leg}", 0.75, 3.6, (ex + dx + leg, eyu + dy, 17.6), self.mats["rusted_staple"], segs=8,
                )
            self._make_cyl(
                f"StapleCrown_{i}", 0.75, 4.4, (ex + dx, eyu + dy, 19.0), self.mats["rusted_staple"],
                rot=(0.0, math.pi*0.5, 0.0), segs=8,
            )
        # dried blood weep under the staple line
        self._make_cyl("EyeBloodWeep", 2.8, 1.0, (ex - 13, eyu - 14, 8.0), self.mats["blood_dried"], segs=12)

    def build_vessels(self):
        for vname, pts in LAYOUT["vessels"].items():
            arterial = "arterial" in vname.lower() or "artery" in vname.lower()
            mat = self.mats["vessel_artery"] if arterial else self.mats["vessel_vein"]
            wpts = [(p[0], yup(p[1]), 3.6 + 2.3*abs(math.sin(i*2.1+0.4))) for i, p in enumerate(pts)]
            if len(wpts) >= 2:
                self._make_tube_curve(f"Vessel_{vname[:12]}", wpts, radius=2.0, mat=mat, res=10, bevel_res=5)
            # clips at marked indices
            for ci in LAYOUT.get("clip_at", {}).get(vname, []):
                if ci < len(pts):
                    cx, cy = pts[ci]
                    self._make_cyl(f"VClip_{vname[:8]}_{ci}", 2.6, 1.8, (cx, yup(cy), 4.6), self.mats["silver_hardware"], segs=12)

    def build_blood_detail(self):
        # centrifugal spatter arcs radiating from G1 driver region + jammed gear
        g1 = LAYOUT["gears"]["G1"]["board"]
        for k in range(9):
            a = math.radians(self.rng.uniform(-30, 80))
            d = self.rng.uniform(18, 44)
            x = g1[0] + math.cos(a) * d
            y = yup(g1[1]) + math.sin(a) * d * 0.7
            if 6 < x < BW - 6 and 6 < y < BH - 6:
                r = self.rng.uniform(0.5, 1.5)
                self._make_cyl(f"Spatter_{k}", r, 0.5, (x, y, 1.2), self.mats["blood_dried"], segs=9)
        # gravity drips below lung + below F4 fossil
        for k, (dx, dy) in enumerate([(46, 96), (38, 105), (108, 150)]):
            self._make_cyl(f"Drip_{k}", 1.3, self.rng.uniform(3, 7), (dx, yup(dy), 1.0), self.mats["blood_dried"], segs=9)
        # serous amber bead on lung rim
        lung = LAYOUT["lung"]["c"]
        self._make_cyl("SerousBead", 1.8, 1.4, (lung[0]+24, yup(lung[1])-20, 5.5), self.mats["serous_amber"], segs=12)

    def build_lighting_study(self):
        # key light warm from upper right front
        def area(name, loc, energy, color, size):
            ld = bpy.data.lights.new(name, type="AREA")
            ld.energy = energy; ld.color = color; ld.shape = "DISK"; ld.size = size
            ob = bpy.data.objects.new(name, ld)
            ob.location = loc
            direction = Vector((0.0, 0.0, 1.45)) - Vector(loc)
            ob.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
            bpy.context.scene.collection.objects.link(ob)
        area("KeyWarm", (0.55, -0.85, 2.15), 42.0, (1.0, 0.78, 0.58), 0.6)
        area("FillCool", (-0.75, -0.45, 1.85), 7.0, (0.55, 0.68, 1.0), 0.5)
        area("RimTop", (0.0, 0.05, 2.45), 30.0, (1.0, 0.66, 0.44), 0.4)

    def build_study_all(self):
        self.mats = build_all_materials()
        self.setup_root()
        self.build_room()
        self.build_gears()
        self.build_flesh_fossils()
        self.build_corner_spill()
        self.build_lung()
        self.build_eye()
        self.build_vessels()
        self.build_blood_detail()
        self.build_lighting_study()
        return {"ok": True}


def main():
    builder = StudyBuilder(seed=42)
    builder.build_study_all()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1132
    scene.render.resolution_percentage = 100

    # world: dim gallery
    world = bpy.data.worlds.get("World") or bpy.data.worlds.new("World")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.004, 0.0035, 0.003, 1.0)
    bg.inputs[1].default_value = 1.0

    outdir = Path(__file__).resolve().parents[2] / "renders/study"
    outdir.mkdir(parents=True, exist_ok=True)

    def cam(name, loc, target, lens=52.0):
        cd = bpy.data.cameras.new(name)
        cd.type = "PERSP"; cd.lens = lens; cd.sensor_width = 36.0
        cd.clip_start = 0.01; cd.clip_end = 50.0
        ob = bpy.data.objects.new(name, cd)
        ob.location = loc
        direction = Vector(target) - Vector(loc)
        ob.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(ob)
        scene.camera = ob
        return ob

    shots = [
        ("01_study_hero", (0.03, -0.55, 1.58), (0.0, 0.0, 1.44), 55.0, (1600, 1132)),
        ("02_study_eye_closeup", None, None, 62.0, (1400, 1000)),
    ]
    # eye closeup camera: eye board pos -> world
    eye = LAYOUT["eye"]["c"]
    exw = (eye[0] - BW*0.5) * SCALE
    eyw = (yup(eye[1]) - BH*0.5) * SCALE + 1.45
    shots[1] = ("02_study_eye_closeup", (exw + 0.06, -0.30, eyw + 0.10), (exw, 0.0, eyw), 62.0, (1400, 1000))

    for name, loc, target, lens, res in shots:
        cam(name + "_cam", loc, target, lens)
        scene.render.resolution_x, scene.render.resolution_y = res
        scene.render.filepath = str(outdir / f"{name}.png")
        print(f"[study] rendering {name}", flush=True)
        bpy.ops.render.render(write_still=True)
        print(f"[study] done {name}", flush=True)


if __name__ == "__main__":
    main()
