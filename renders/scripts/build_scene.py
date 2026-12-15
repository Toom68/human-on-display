"""Procedural + Real-CAD 3D scene builder for HUMAN ON DISPLAY (Worker W18).

Loads verified CAD STLs from cad/gears/stl/ and cad/structure/ (plus optional
sibling-branch CAD in cad/eyes/stl/ and cad/pneumatics/stl/ when present), and
builds detailed procedural stand-ins for silicone organs, ribcage, pipe highway,
organic vessels, flesh patches/webs, blood, plaque, frame, and gallery room.
"""

import json
import math
import random
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

from config import (
    BOARD_H,
    BOARD_THICK,
    BOARD_W,
    EXT_DEPTH,
    FEATURES,
    FRAME_DEPTH,
    FRAME_W,
    REAR_CAVITY,
    REPO_ROOT,
    SCALE,
    WALL_Z_CENTER,
    board_to_world,
    gear_signature_to_filename,
    resolve_cad,
)
from materials import build_all_materials


class SceneBuilder:
    def __init__(self, seed: int = 42):
        self.rng = random.Random(seed)
        self.mats = {}
        self.stl_cache: dict[str, bpy.types.Mesh] = {}
        self.root = None
        self.inlet_lights: list[bpy.types.Object] = []
        self.audit = {
            "real_cad_loaded": [],
            "procedural_standins": [],
        }

    def _record_cad(self, label: str, path: Path, count: int = 1):
        self.audit["real_cad_loaded"].append(
            {"label": label, "path": str(path), "count": count}
        )

    def _record_standin(self, label: str, notes: str):
        self.audit["procedural_standins"].append({"label": label, "notes": notes})

    def _link(self, obj: bpy.types.Object, parent=None):
        bpy.context.scene.collection.objects.link(obj)
        if parent is not None:
            obj.parent = parent
        return obj

    def _set_smooth(self, obj: bpy.types.Object, smooth: bool = True):
        if obj.type != "MESH":
            return
        mesh = obj.data
        vals = [smooth] * len(mesh.polygons)
        mesh.polygons.foreach_set("use_smooth", vals)
        mesh.update()

    def _assign_mat(self, obj: bpy.types.Object, mat: bpy.types.Material):
        if obj.data.materials:
            obj.data.materials[0] = mat
        else:
            obj.data.materials.append(mat)

    def _import_stl_mesh(self, path: Path) -> bpy.types.Mesh:
        key = str(path)
        if key in self.stl_cache:
            return self.stl_cache[key]
        before = set(bpy.data.objects)
        bpy.ops.wm.stl_import(filepath=key)
        added = [o for o in bpy.data.objects if o not in before]
        if not added:
            raise RuntimeError(f"STL import produced no objects: {path}")
        obj = added[0]
        mesh = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        self.stl_cache[key] = mesh
        return mesh

    def _place_stl(
        self,
        name: str,
        path: Path,
        loc: tuple[float, float, float],
        rot: tuple[float, float, float] = (0.0, 0.0, 0.0),
        scale: tuple[float, float, float] = (1.0, 1.0, 1.0),
        mat: bpy.types.Material | None = None,
        smooth: bool = False,
    ) -> bpy.types.Object:
        mesh = self._import_stl_mesh(path)
        if mat is not None and not mesh.materials:
            mesh.materials.append(None)
        obj = bpy.data.objects.new(name, mesh)
        obj.location = loc
        obj.rotation_euler = rot
        obj.scale = scale
        if mat is not None:
            obj.material_slots[0].link = "OBJECT"
            obj.material_slots[0].material = mat
        if smooth:
            self._set_smooth(obj, True)
        return self._link(obj, self.root)

    def _make_box(self, name, size, loc, mat, rot=(0, 0, 0), bevel=0.0):
        mesh = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
        if bevel > 0:
            bmesh.ops.bevel(
                bm, geom=bm.edges[:], offset=bevel, segments=2, affect="EDGES"
            )
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        obj.location = loc
        obj.rotation_euler = rot
        self._assign_mat(obj, mat)
        return self._link(obj, self.root)

    def _make_cyl(self, name, radius, depth, loc, mat, rot=(0, 0, 0), segs=24):
        mesh = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=False,
            segments=segs,
            radius1=radius,
            radius2=radius,
            depth=depth,
        )
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        obj.location = loc
        obj.rotation_euler = rot
        self._assign_mat(obj, mat)
        self._set_smooth(obj, True)
        return self._link(obj, self.root)

    def _make_tube_curve(
        self,
        name: str,
        points: list[tuple[float, float, float]],
        radius: float,
        mat: bpy.types.Material,
        radii: list[float] | None = None,
        res: int = 12,
        bevel_res: int = 8,
    ) -> bpy.types.Object:
        curve = bpy.data.curves.new(name, type="CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = radius
        curve.bevel_resolution = bevel_res
        curve.resolution_u = res
        curve.use_fill_caps = True
        spline = curve.splines.new("POLY" if len(points) == 2 else "NURBS")
        spline.points.add(len(points) - 1)
        for i, p in enumerate(points):
            spline.points[i].co = (p[0], p[1], p[2], 1.0)
            if radii is not None:
                spline.points[i].radius = radii[i]
        if spline.type == "NURBS":
            spline.use_endpoint_u = True
            spline.order_u = min(4, len(points))
        obj = bpy.data.objects.new(name, curve)
        self._assign_mat(obj, mat)
        return self._link(obj, self.root)

    def _make_organic_blob(
        self,
        name: str,
        loc: tuple[float, float, float],
        scale: tuple[float, float, float],
        mat: bpy.types.Material,
        rot: tuple[float, float, float] = (0, 0, 0),
        subdiv: int = 3,
        disp_amp: float = 2.5,
        disp_freq: float = 0.06,
        flatten_back: bool = True,
    ) -> bpy.types.Object:
        """Create a sculpted half-relief organic mesh with multi-octave noise displacement."""
        mesh = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
        seed_off = Vector(
            (self.rng.uniform(0, 100), self.rng.uniform(0, 100), self.rng.uniform(0, 100))
        )
        for v in bm.verts:
            p = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
            if flatten_back and p.z < 0:
                p.z *= 0.15  # half-relief sitting flush on board
            # Multi-frequency organic lumps
            q = (p + seed_off) * disp_freq
            d = (
                math.sin(q.x * 1.7 + q.y * 1.3) * math.cos(q.y * 1.9 - q.z * 1.1)
                + 0.45 * math.sin(q.x * 3.8 - q.y * 2.9 + q.z * 2.4)
            )
            n = v.co.normalized()
            p += n * (d * disp_amp)
            if flatten_back and p.z < 0:
                p.z = max(p.z, -1.5)
            v.co = p
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        obj.location = loc
        obj.rotation_euler = rot
        self._assign_mat(obj, mat)
        self._set_smooth(obj, True)
        return self._link(obj, self.root)

    # ------------------------------------------------------------------
    # 1. Room, Frame, Wood Backing Board, Dark Inlets & Structure Plates
    # ------------------------------------------------------------------
    def build_room_and_frame(self):
        # Dark gallery plaster wall behind artwork (world coordinates, meters)
        wall_mesh = bpy.data.meshes.new("GalleryWall")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((4.6, 0.04, 3.0)), verts=bm.verts)
        bm.to_mesh(wall_mesh)
        bm.free()
        wall = bpy.data.objects.new("GalleryWall", wall_mesh)
        wall.location = (0.0, 0.065, 1.50)
        self._assign_mat(wall, self.mats["gallery_wall"])
        self._link(wall)

        # Dark gallery floor
        floor_mesh = bpy.data.meshes.new("GalleryFloor")
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((5.0, 4.0, 0.04)), verts=bm.verts)
        bm.to_mesh(floor_mesh)
        bm.free()
        floor = bpy.data.objects.new("GalleryFloor", floor_mesh)
        floor.location = (0.0, -1.9, -0.02)
        self._assign_mat(floor, self.mats["wood_board"])
        self._link(floor)

        # Vertical timber planks forming the 914x610 main backing board (z = -9..0mm)
        n_planks = 28
        plank_w = BOARD_W / n_planks
        for i in range(n_planks):
            px = (i + 0.5) * plank_w
            self._make_box(
                f"BoardPlank_{i:02d}",
                (plank_w - 0.9, BOARD_H, BOARD_THICK),
                (px, BOARD_H * 0.5, -BOARD_THICK * 0.5),
                self.mats["wood_board"],
                bevel=0.4,
            )
        # Solid dark sub-backing behind plank grooves
        self._make_box(
            "BoardSubBack",
            (BOARD_W, BOARD_H, 4.0),
            (BOARD_W * 0.5, BOARD_H * 0.5, -BOARD_THICK - 2.0),
            self.mats["inlet_void"],
        )

        # Matte-black 3D-printed depth extension box behind frame (z = -45..+14mm)
        ext_z_center = (-45.0 + 14.0) * 0.5
        ext_depth = 59.0
        wall_t = 12.0
        # Top, Bottom, Left, Right extension walls
        self._make_box(
            "ExtTop", (BOARD_W + 2 * wall_t, wall_t, ext_depth),
            (BOARD_W * 0.5, BOARD_H + wall_t * 0.5, ext_z_center),
            self.mats["matte_black"], bevel=0.8,
        )
        self._make_box(
            "ExtBot", (BOARD_W + 2 * wall_t, wall_t, ext_depth),
            (BOARD_W * 0.5, -wall_t * 0.5, ext_z_center),
            self.mats["matte_black"], bevel=0.8,
        )
        self._make_box(
            "ExtLeft", (wall_t, BOARD_H, ext_depth),
            (-wall_t * 0.5, BOARD_H * 0.5, ext_z_center),
            self.mats["matte_black"], bevel=0.8,
        )
        self._make_box(
            "ExtRight", (wall_t, BOARD_H, ext_depth),
            (BOARD_W + wall_t * 0.5, BOARD_H * 0.5, ext_z_center),
            self.mats["matte_black"], bevel=0.8,
        )

        # Kmart 61x91.5cm dark gel-stained wood poster frame at front perimeter (z = +10..+32mm)
        fz = 21.0
        fd = 22.0
        fw = FRAME_W
        self._make_box(
            "FrameTop", (BOARD_W + 2 * fw, fw, fd),
            (BOARD_W * 0.5, BOARD_H + fw * 0.5 - 4.0, fz),
            self.mats["wood_frame"], bevel=2.2,
        )
        self._make_box(
            "FrameBot", (BOARD_W + 2 * fw, fw, fd),
            (BOARD_W * 0.5, -fw * 0.5 + 4.0, fz),
            self.mats["wood_frame"], bevel=2.2,
        )
        self._make_box(
            "FrameLeft", (fw, BOARD_H + 8.0, fd),
            (-fw * 0.5 + 4.0, BOARD_H * 0.5, fz),
            self.mats["wood_frame"], bevel=2.2,
        )
        self._make_box(
            "FrameRight", (fw, BOARD_H + 8.0, fd),
            (BOARD_W + fw * 0.5 - 4.0, BOARD_H * 0.5, fz),
            self.mats["wood_frame"], bevel=2.2,
        )

        # Real CAD structure layer plates (dark recessed mechanical sub-plates)
        plate_placements = [
            ("cad/structure/02_layer_plates/plate1_tile_A_heart.stl", (110.0, 290.0, 2.0)),
            ("cad/structure/02_layer_plates/plate1_tile_B_eyes_center.stl", (380.0, 260.0, 2.0)),
            ("cad/structure/02_layer_plates/plate1_tile_C_lungs_right.stl", (640.0, 250.0, 2.0)),
        ]
        loaded_plates = 0
        for rel, pos in plate_placements:
            p = resolve_cad(rel)
            if p:
                self._place_stl(
                    p.stem, p, pos, mat=self.mats["dark_plate"]
                )
                self._record_cad(f"Structure plate ({p.name})", p, 1)
                loaded_plates += 1

        # Industrial dark metal accent plates with corner bolts (matches D5_final.png)
        metal_plates = [
            ("PlateTopCenter", (78, 52, 5.0), (475, 490, 5.0), 0.08),
            ("PlateTopRight", (76, 46, 5.0), (725, 505, 5.0), -0.07),
            ("PlateBotLeft", (84, 54, 5.0), (225, 78, 5.0), 0.06),
            ("PlateHeartBack", (110, 120, 4.0), (185, 375, 2.5), -0.04),
            ("PlateThroatBack", (88, 175, 4.0), (855, 435, 3.0), 0.0),
        ]
        for pname, sz, loc, rz in metal_plates:
            self._make_box(pname, sz, loc, self.mats["dark_plate"], rot=(0, 0, rz), bevel=0.8)
            # Corner hex rivets
            for sx in (-0.42, 0.42):
                for sy in (-0.40, 0.40):
                    bx = loc[0] + sx * sz[0] * math.cos(rz) - sy * sz[1] * math.sin(rz)
                    by = loc[1] + sx * sz[0] * math.sin(rz) + sy * sz[1] * math.cos(rz)
                    self._make_cyl(
                        f"{pname}_bolt_{sx}_{sy}", 2.2, 3.5,
                        (bx, by, loc[2] + sz[2] * 0.5 + 1.0),
                        self.mats["silver_hardware"], segs=6,
                    )

        # 4 Dark Inlet shadow cavities + internal dim-red accent lights (toggled for Lighting Study)
        for inlet in FEATURES["dark_inlets"]:
            ix, iy, ir = inlet["x"], inlet["y"], inlet["r"]
            # Pitch-black recessed disc + bevelled dark shroud rim
            self._make_cyl(
                f"InletVoid_{inlet['name']}", ir, 2.5, (ix, iy, 0.8),
                self.mats["inlet_void"], segs=32,
            )
            # Internal red accent point light (default power=0 for hero; switched on for lighting study)
            ldata = bpy.data.lights.new(name=f"InletRed_{inlet['name']}", type="POINT")
            ldata.color = (1.0, 0.045, 0.025)
            ldata.energy = 0.0
            ldata.shadow_soft_size = 0.035
            lobj = bpy.data.objects.new(name=f"InletRed_{inlet['name']}", object_data=ldata)
            lobj.location = board_to_world(ix, iy, 7.0)
            self._link(lobj)
            self.inlet_lights.append(lobj)

        self._record_standin(
            "Backing board & Kmart wood frame + matte-black extension",
            "Procedural planked dark timber board + mitered frame profile matching 914x610x90mm spec",
        )

    # ------------------------------------------------------------------
    # 2. Real CAD Gear Field (65 Gears + 4 Mechanisms from W5)
    # ------------------------------------------------------------------
    def build_gear_field(self):
        layout_path = REPO_ROOT / "cad/gears/layout/gear_layout.json"
        with open(layout_path) as f:
            data = json.load(f)

        planes = data["planes"]
        stl_dir = REPO_ROOT / "cad/gears/stl"
        gears = data["gears"]
        loaded = 0

        for idx, g in enumerate(gears):
            fname = gear_signature_to_filename(g)
            fpath = stl_dir / fname
            if not fpath.exists():
                continue
            pinfo = planes[str(g["plane"])]
            z_base = float(pinfo["z_base"])
            gx, gy = float(g["x"]), float(g["y"])

            # Choose varied physically plausible metal material by plane & role
            gtype = g["gear_type"]
            if gtype in ("escape_wheel", "worm_wheel", "pulley") or g["role"] == "anchor" and g["teeth"] == 30:
                mat = self.mats["gear_brass"]
            elif g["role"] == "jammed":
                mat = self.mats["gear_deep"]
            elif g["plane"] == 0:
                mat = self.mats["gear_deep"]
            elif g["plane"] == 1:
                mat = self.mats["gear_mid"] if (idx % 5 != 0) else self.mats["gear_brass"]
            else:
                mat = self.mats["gear_front"]

            rot_z = (idx * 0.37) % (2 * math.pi)
            self._place_stl(
                f"Gear_{g['id']}", fpath, (gx, gy, z_base), rot=(0, 0, rot_z), mat=mat
            )
            loaded += 1

            # Center axle pin / hex nut so gears are mechanically mounted
            if g["bore_type"] != "trapped_eye_ring" and gtype != "occluder":
                pin_h = z_base + float(g["thickness"]) + 2.5
                self._make_cyl(
                    f"Axle_{g['id']}", 2.6, pin_h, (gx, gy, pin_h * 0.5),
                    self.mats["silver_hardware"], segs=6,
                )

        self._record_cad("W5 Verified 3-Plane Gear Field (65 gears)", stl_dir, loaded)

        # Real CAD Mechanisms from W5
        mech_files = [
            ("MECH_escapement_anchor", "cad/gears/stl/mech_escapement_anchor.stl", (280.0, 331.0, 24.0), (0, 0, 0.12), "gear_brass"),
            ("MECH_cam_lobe", "cad/gears/stl/mech_cam_lobe_2l.stl", (596.7, 182.1, 24.0), (0, 0, 0.4), "gear_front"),
            ("MECH_cam_arm", "cad/gears/stl/mech_cam_follower_arm.stl", (618.0, 152.0, 24.0), (0, 0, -0.35), "gear_mid"),
            ("MECH_worm_screw", "cad/gears/stl/mech_worm_screw_m2.stl", (47.85, 310.0, 14.0), (math.pi * 0.5, 0, 0), "gear_brass"),
            ("MECH_worm_bracket", "cad/gears/stl/mech_worm_bracket.stl", (47.85, 310.0, 4.0), (0, 0, 0), "dark_plate"),
        ]
        for mname, rel, pos, rot, mkey in mech_files:
            p = resolve_cad(rel)
            if p:
                self._place_stl(mname, p, pos, rot=rot, mat=self.mats[mkey])
                self._record_cad(f"W5 Mechanism ({p.name})", p, 1)

        # Chain run between bottom-right sprockets (665, 58) -> (801, 68) using real chain link STL
        link_p = resolve_cad("cad/gears/stl/mech_chain_link_8mm.stl")
        if link_p:
            x1, y1, x2, y2 = 665.0, 58.0, 801.0, 68.0
            dx, dy = x2 - x1, y2 - y1
            dist = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            n_links = 16
            for side in (-1, 1):
                for k in range(n_links):
                    t = k / max(1, n_links - 1)
                    lx = x1 + dx * t - side * 14.5 * math.sin(ang)
                    ly = y1 + dy * t + side * 14.5 * math.cos(ang)
                    self._place_stl(
                        f"ChainLink_{side}_{k}", link_p, (lx, ly, 25.0),
                        rot=(0, 0, ang), mat=self.mats["gear_front"],
                    )
            self._record_cad("W5 Printable Chain Run", link_p, n_links * 2)

    # ------------------------------------------------------------------
    # 3. Heart + Half-Built Metal Ribcage
    # ------------------------------------------------------------------
    def build_heart_and_ribcage(self):
        hx, hy = FEATURES["heart"]  # (190, 370)

        # Main sculpted ventricular mass (tapered apex pointing down-left)
        self._make_organic_blob(
            "HeartVentricleMain", (hx - 4, hy - 8, 22.0), (42.0, 54.0, 26.0),
            self.mats["heart_flesh"], rot=(0.08, -0.06, 0.34),
            subdiv=4, disp_amp=2.6, disp_freq=0.055,
        )
        # Apex lower tip
        self._make_organic_blob(
            "HeartApex", (hx - 20, hy - 44, 17.0), (23.0, 28.0, 18.0),
            self.mats["heart_flesh"], rot=(0.0, 0.0, 0.45),
            subdiv=3, disp_amp=1.8, disp_freq=0.07,
        )
        # Right & left auricles (upper lobes)
        self._make_organic_blob(
            "HeartRightAtrium", (hx + 22, hy + 18, 20.0), (24.0, 26.0, 18.0),
            self.mats["heart_flesh"], subdiv=3, disp_amp=1.8, disp_freq=0.08,
        )
        self._make_organic_blob(
            "HeartLeftAuricle", (hx - 18, hy + 26, 21.0), (20.0, 22.0, 16.0),
            self.mats["heart_flesh"], subdiv=3, disp_amp=1.6, disp_freq=0.08,
        )

        # Aortic arch + 3 branching great-vessel stubs at top
        self._make_tube_curve(
            "HeartAorticArch",
            [
                (hx - 2, hy + 30, 28),
                (hx - 10, hy + 62, 30),
                (hx + 8, hy + 78, 26),
                (hx + 26, hy + 64, 20),
                (hx + 26, hy + 32, 16),
            ],
            radius=10.5, mat=self.mats["vessel_artery"], res=16,
        )
        for idx, ox in enumerate((-8, 5, 18)):
            self._make_tube_curve(
                f"AortaBranch_{idx}",
                [(hx + ox, hy + 72, 26), (hx + ox + (idx - 1) * 4, hy + 94, 22)],
                radius=4.2, mat=self.mats["vessel_artery"],
            )
        # Pulmonary trunk
        self._make_tube_curve(
            "HeartPulmonaryTrunk",
            [(hx + 8, hy + 24, 30), (hx - 14, hy + 52, 34), (hx - 34, hy + 60, 24)],
            radius=8.0, mat=self.mats["vessel_vein"],
        )

        # Coronary surface vessels snaking across the heart
        coronaries = [
            ([(hx - 2, hy + 26, 44), (hx - 12, hy + 4, 48), (hx - 18, hy - 22, 42), (hx - 24, hy - 46, 32)], 2.2, "vessel_artery"),
            ([(hx + 10, hy + 16, 42), (hx + 22, hy - 6, 42), (hx + 12, hy - 28, 36)], 1.8, "vessel_vein"),
            ([(hx - 14, hy + 12, 42), (hx - 30, hy - 12, 36), (hx - 24, hy - 34, 32)], 1.6, "vessel_artery"),
        ]
        for idx, (pts, r, mkey) in enumerate(coronaries):
            self._make_tube_curve(f"HeartCoronary_{idx}", pts, radius=r, mat=self.mats[mkey])

        # HALF-BUILT METAL RIBCAGE (4 curved steel ribs arching OVER heart with 5-7mm clearance, NEVER piercing!)
        # Central vertical spine/sternum strut offset slightly left of heart center (carries "V1" marker)
        self._make_box(
            "RibSternumStrut", (22.0, 96.0, 5.5), (hx - 34, hy + 2, 49.0),
            self.mats["rib_steel"], rot=(0.0, 0.14, 0.12), bevel=1.0,
        )
        # Mounting bolts on sternum strut
        for by_off in (-36, -12, 12, 36):
            self._make_cyl(
                f"SternumBolt_{by_off}", 2.4, 4.0,
                (hx - 34 - by_off * 0.12, hy + 2 + by_off, 52.5),
                self.mats["silver_hardware"], segs=6,
            )

        # 4 curved steel ribs arching cleanly over the heart (one slightly bent/asymmetric)
        rib_specs = [
            (hy + 34, 56.0, 0.0, 1.0),
            (hy + 10, 58.0, 0.03, 1.0),
            (hy - 14, 57.0, -0.08, 0.92),  # slightly bent/shorter rib
            (hy - 38, 52.0, 0.04, 0.85),
        ]
        for idx, (ry, apex_z, tilt, span) in enumerate(rib_specs):
            pts = [
                (hx - 62, ry - 4, 14.0),
                (hx - 48, ry + 2, apex_z * 0.82),
                (hx - 12, ry + 6 + idx * 1.2, apex_z),
                (hx + 34 * span, ry + 2 + tilt * 30, apex_z * 0.86),
                (hx + 58 * span, ry - 6 + tilt * 40, 14.0),
            ]
            # Flat-bar rib profile via curved ribbon
            curve = bpy.data.curves.new(f"MetalRib_{idx}", type="CURVE")
            curve.dimensions = "3D"
            curve.bevel_depth = 3.2
            curve.extrude = 2.4
            curve.bevel_resolution = 2
            curve.resolution_u = 16
            spline = curve.splines.new("NURBS")
            spline.points.add(len(pts) - 1)
            for j, p in enumerate(pts):
                spline.points[j].co = (p[0], p[1], p[2], 1.0)
            spline.use_endpoint_u = True
            obj = bpy.data.objects.new(f"MetalRib_{idx}", curve)
            self._assign_mat(obj, self.mats["rib_steel"])
            self._link(obj, self.root)

            # Side mounting brackets where ribs anchor to board (outside flesh)
            self._make_box(
                f"RibMountL_{idx}", (12.0, 14.0, 14.0), (hx - 64, ry - 4, 10.0),
                self.mats["dark_plate"], bevel=0.8,
            )
            self._make_box(
                f"RibMountR_{idx}", (12.0, 14.0, 14.0), (hx + 60 * span, ry - 6 + tilt * 40, 10.0),
                self.mats["dark_plate"], bevel=0.8,
            )

        # Empty planned rib mounts (half-finished story!)
        for idx, ry in enumerate((hy - 60, hy + 56)):
            self._make_box(
                f"RibEmptyMount_{idx}", (14.0, 14.0, 10.0), (hx + 58, ry, 8.0),
                self.mats["dark_plate"], bevel=0.6,
            )
            self._make_cyl(
                f"RibEmptyHole_{idx}", 2.5, 11.0, (hx + 58, ry, 8.2),
                self.mats["inlet_void"], segs=12,
            )

        self._record_standin(
            "Anatomical silicone heart + half-built metal ribcage",
            "Sculpted multi-lobe procedural stand-in (no heart/ribcage STL in repo yet); ribs clear flesh by 5-7mm",
        )

    # ------------------------------------------------------------------
    # 4. Lungs, Bellows & Violently Torn Trachea
    # ------------------------------------------------------------------
    def build_lungs_and_airway(self):
        # Big Lung at (710, 170) — primary organ mass, lower-right
        lbx, lby = FEATURES["lung_big"]
        self._make_organic_blob(
            "LungBigUpperLobe", (lbx + 4, lby + 28, 22.0), (42.0, 48.0, 24.0),
            self.mats["lung_flesh"], rot=(0.04, 0.05, -0.18),
            subdiv=4, disp_amp=2.6, disp_freq=0.055,
        )
        self._make_organic_blob(
            "LungBigLowerLobe", (lbx - 4, lby - 28, 21.0), (46.0, 52.0, 23.0),
            self.mats["lung_flesh"], rot=(-0.03, 0.04, -0.10),
            subdiv=4, disp_amp=2.8, disp_freq=0.052,
        )

        # Small Lung at (400, 140) — lying nearly sideways, lower-center-left
        lsx, lsy = FEATURES["lung_small"]
        self._make_organic_blob(
            "LungSmallLeftLobe", (lsx - 22, lsy - 2, 19.0), (42.0, 30.0, 20.0),
            self.mats["lung_flesh"], rot=(0.0, 0.04, 0.22),
            subdiv=4, disp_amp=2.2, disp_freq=0.06,
        )
        self._make_organic_blob(
            "LungSmallRightLobe", (lsx + 26, lsy + 8, 19.0), (36.0, 27.0, 19.0),
            self.mats["lung_flesh"], rot=(0.0, -0.04, 0.14),
            subdiv=4, disp_amp=2.0, disp_freq=0.065,
        )

        # Pleated TPU accordion bellows unit at (475, 315)
        bx, by = FEATURES["bellows"]
        self._make_box("BellowsBase", (56.0, 56.0, 8.0), (bx, by, 7.0), self.mats["matte_black"], bevel=1.2)
        for k in range(6):
            r = 25.0 if k % 2 == 0 else 19.0
            self._make_cyl(
                f"BellowsPleat_{k}", r, 4.2, (bx, by, 13.0 + k * 4.0),
                self.mats["tpu_bellows"], segs=28,
            )
        self._make_cyl("BellowsCap", 27.0, 4.5, (bx, by, 37.5), self.mats["gear_mid"], segs=28)
        self._make_cyl("BellowsPivotPin", 3.5, 8.0, (bx, by, 41.0), self.mats["silver_hardware"], segs=12)
        self._record_standin(
            "Lung accordion bellows",
            "Procedural vertical pleated TPU bellows (W9 A01/A02 STL uses a larger side-mounted envelope)",
        )

        # Crank linkage rod from bellows crank gear (430, 330) to bellows (475, 315)
        self._make_tube_curve(
            "BellowsCrankRod", [(430, 330, 26), (bx, by, 30)],
            radius=3.0, mat=self.mats["silver_hardware"],
        )

        # Ribbed cartilage bronchi + TORN TRACHEA
        # Bronchus to small lung
        bronchus_s = [(lsx + 12, lsy + 14, 34), (470, 230, 34), (545, 255, 34)]
        self._make_tube_curve("BronchusSmall", bronchus_s, radius=5.5, mat=self.mats["trachea_cartilage"])
        # Bronchus to big lung
        bronchus_b = [(lbx - 16, lby + 62, 34), (625, 252, 34), (545, 255, 34)]
        self._make_tube_curve("BronchusBig", bronchus_b, radius=6.2, mat=self.mats["trachea_cartilage"])
        # Main trachea running up-right from Y-junction (545, 255) to VIOLENT TORN END at (755, 382)
        tx, ty = FEATURES["trachea_torn_pt"]
        trachea_pts = [(545, 255, 34), (620, 298, 35), (695, 345, 36), (tx, ty, 35)]
        self._make_tube_curve("TracheaMain", trachea_pts, radius=7.2, mat=self.mats["trachea_cartilage"])

        # Cartilage rings along trachea for unmistakable anatomical texture
        ang_tr = math.atan2(ty - 255, tx - 545)
        for k in range(18):
            t = k / 17.0
            rx = 545 + (tx - 545) * t
            ry = 255 + (ty - 255) * t
            self._make_cyl(
                f"TracheaRing_{k}", 8.3, 2.8, (rx, ry, 35.0),
                self.mats["trachea_cartilage"],
                rot=(0.0, math.pi * 0.5, ang_tr), segs=16,
            )

        # Jagged torn dark lumen + bloodied frayed end at (755, 382)
        self._make_cyl(
            "TracheaTornLumen", 5.2, 4.0, (tx + 2, ty + 1, 35.0),
            self.mats["blood_dried"], rot=(0.0, math.pi * 0.5, ang_tr), segs=12,
        )
        # Upper severed stub hanging from the exiled throat (855, 470) -> (825, 430)
        thx, thy = FEATURES["throat"]
        self._make_tube_curve(
            "TracheaUpperStub", [(thx - 4, thy - 22, 30), (826, 424, 32)],
            radius=6.8, mat=self.mats["throat_dead"],
        )

        self._record_standin(
            "Silicone lungs + ribbed cartilage bronchi & torn trachea",
            "Sculpted multi-lobe procedural stand-ins (no lung/trachea STL in repo yet)",
        )

    # ------------------------------------------------------------------
    # 5. Five Revision-Differentiated Eyes
    # ------------------------------------------------------------------
    def _build_eyeball(
        self,
        name: str,
        loc: tuple[float, float, float],
        radius: float,
        iris_mat: bpy.types.Material,
        look_euler: tuple[float, float, float] = (0.0, 0.0, 0.0),
    ) -> bpy.types.Object:
        pivot = bpy.data.objects.new(f"{name}_Pivot", None)
        pivot.location = loc
        pivot.rotation_euler = look_euler
        self._link(pivot, self.root)

        # Sclera sphere
        mesh = bpy.data.meshes.new(f"{name}_Sclera")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=radius)
        bm.to_mesh(mesh)
        bm.free()
        sclera = bpy.data.objects.new(f"{name}_Sclera", mesh)
        self._assign_mat(sclera, self.mats["eye_sclera"])
        self._set_smooth(sclera, True)
        self._link(sclera, pivot)

        # Iris disc cleanly protruding on +Z front pole of sclera (inside clear cornea)
        iris_mesh = bpy.data.meshes.new(f"{name}_Iris")
        bm = bmesh.new()
        bmesh.ops.create_cone(
            bm, cap_ends=True, segments=32,
            radius1=radius * 0.48, radius2=radius * 0.44, depth=radius * 0.24,
        )
        bm.to_mesh(iris_mesh)
        bm.free()
        iris = bpy.data.objects.new(f"{name}_Iris", iris_mesh)
        iris.location = (0, 0, radius * 0.90)
        self._assign_mat(iris, iris_mat)
        self._set_smooth(iris, True)
        self._link(iris, pivot)

        # Jet-black pupil centered on front of iris
        pupil_mesh = bpy.data.meshes.new(f"{name}_Pupil")
        bm = bmesh.new()
        bmesh.ops.create_cone(
            bm, cap_ends=True, segments=28,
            radius1=radius * 0.21, radius2=radius * 0.20, depth=radius * 0.14,
        )
        bm.to_mesh(pupil_mesh)
        bm.free()
        pupil = bpy.data.objects.new(f"{name}_Pupil", pupil_mesh)
        pupil.location = (0, 0, radius * 0.97)
        self._assign_mat(pupil, self.mats["eye_pupil"])
        self._link(pupil, pivot)

        # Glossy clear cornea dome arching over iris & pupil
        cornea_mesh = bpy.data.meshes.new(f"{name}_Cornea")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=radius * 0.56)
        bm.to_mesh(cornea_mesh)
        bm.free()
        cornea = bpy.data.objects.new(f"{name}_Cornea", cornea_mesh)
        cornea.location = (0, 0, radius * 0.72)
        cornea.scale = (1.0, 1.0, 0.78)
        self._assign_mat(cornea, self.mats["eye_cornea"])
        self._set_smooth(cornea, True)
        self._link(cornea, pivot)

        return pivot

    def build_eyes(self):
        eyes = FEATURES["eyes"]

        # (a) DOMINANT EYE — (370, 470): realistic, eyelids, smooth precise tracking
        dx, dy = eyes["dominant"]
        dom_housing = resolve_cad("cad/eyes/stl/dominant_housing.stl")
        if dom_housing:
            self._place_stl("EyeDom_Housing_CAD", dom_housing, (dx, dy, 2.0), mat=self.mats["matte_black"])
            self._record_cad("W7 Dominant Eye Housing", dom_housing, 1)
        else:
            self._make_cyl("EyeDom_Housing", 28.0, 26.0, (dx, dy, 13.0), self.mats["matte_black"])

        self._build_eyeball("EyeDominant", (dx, dy, 26.0), 18.0, self.mats["iris_dominant"], look_euler=(0.06, -0.05, 0.0))
        # Sculpted fleshy upper & lower eyelids wrapping tightly around the dominant eye
        self._make_organic_blob(
            "EyeDom_UpperLid", (dx, dy + 15.5, 33.5), (24.0, 8.5, 9.5),
            self.mats["eyelid_flesh"], rot=(0.28, 0.0, 0.0), subdiv=4, disp_amp=0.65, disp_freq=0.11,
        )
        self._make_organic_blob(
            "EyeDom_LowerLid", (dx, dy - 15.0, 32.5), (23.0, 8.0, 8.5),
            self.mats["eyelid_flesh"], rot=(-0.25, 0.0, 0.0), subdiv=4, disp_amp=0.60, disp_freq=0.11,
        )
        # Dark recessed crimson eye socket surround
        self._make_organic_blob(
            "EyeDom_Socket", (dx, dy, 17.0), (31.0, 26.0, 13.0),
            self.mats["heart_flesh"], subdiv=3, disp_amp=1.4, disp_freq=0.09,
        )

        # (b) REV4 EYE — (795, 330): older cloudy eye behind real 5-tooth occluding gear!
        rx, ry = eyes["rev4"]
        self._make_cyl("EyeREV4_Housing", 20.0, 18.0, (rx, ry, 9.0), self.mats["dark_plate"])
        self._build_eyeball("EyeREV4", (rx, ry, 14.0), 13.5, self.mats["iris_rev4"], look_euler=(0.12, -0.18, 0.0))

        # (c) CROSSED-OUT EYE — (110, 140): X-cuts + 4 rusted staples + dried blood, aiming OFF-target
        cx, cy = eyes["crossed"]
        self._make_cyl("EyeCrossed_Housing", 21.0, 18.0, (cx, cy, 9.0), self.mats["dark_plate"])
        self._make_organic_blob(
            "EyeCrossed_Socket", (cx, cy, 14.0), (25.0, 23.0, 10.0),
            self.mats["heart_flesh"], subdiv=3, disp_amp=1.5, disp_freq=0.09,
        )
        # Aimed visibly off-target (tilted up-left!)
        piv = self._build_eyeball("EyeCrossed", (cx, cy, 20.0), 14.5, self.mats["iris_crossed"], look_euler=(-0.24, -0.28, 0.0))
        # X-shaped deep dark bloodied cuts spanning the entire 29 mm eye edge-to-edge
        for ang in (math.pi * 0.25, -math.pi * 0.25):
            cut = self._make_box(
                f"EyeCrossed_Cut_{ang:.2f}", (30.0, 1.8, 2.4),
                (cx, cy, 34.0), self.mats["blood_dried"], rot=(0, 0, ang),
            )
            # 2 rusted wire staples bridging each cut
            for off in (-6.5, 6.5):
                sx = cx + off * math.cos(ang)
                sy = cy + off * math.sin(ang)
                self._make_box(
                    f"EyeStaple_{ang:.2f}_{off:.1f}", (1.1, 6.2, 1.4),
                    (sx, sy, 35.4), self.mats["rusted_staple"], rot=(0, 0, ang),
                )
                # Dried blood crust at staple punctures
                for side in (-2.8, 2.8):
                    px = sx - side * math.sin(ang)
                    py = sy + side * math.cos(ang)
                    self._make_cyl(
                        f"StapleBlood_{ang:.2f}_{off:.1f}_{side:.1f}", 1.7, 1.0,
                        (px, py, 34.4), self.mats["blood_fresh"], segs=10,
                    )

        # (d) TRAPPED EYE — (505, 360): inside real W5 anchor_trapped_eye ring gear!
        tx, ty = eyes["trapped"]
        trap_h = resolve_cad("cad/eyes/stl/trapped_housing.stl")
        if trap_h:
            self._place_stl("EyeTrapped_Housing_CAD", trap_h, (tx, ty, 0.0), mat=self.mats["matte_black"])
            self._record_cad("W7 Trapped Eye Housing", trap_h, 1)
        self._build_eyeball("EyeTrapped", (tx, ty, 20.0), 12.5, self.mats["iris_trapped"], look_euler=(0.05, 0.22, 0.0))

        # (e) HIDDEN EYE — (440, 280): recessed deep inside the dark inlet cavity!
        hix, hiy = eyes["hidden"]
        self._build_eyeball("EyeHidden", (hix, hiy, 8.0), 11.5, self.mats["iris_hidden"], look_euler=(0.0, 0.08, 0.0))

        self._record_standin(
            "5 Eyeballs (sclera, procedural iris, clear cornea, fleshy lids, X-cut staples)",
            "Procedural optical eyeballs fitted inside W7 housings and W5 occluding/trapped gear rings",
        )

    # ------------------------------------------------------------------
    # 6. Pipe Highway, Flange Clamps, Organic Splices & Closed Valve
    # ------------------------------------------------------------------
    def build_pipe_highway(self):
        hw = FEATURES["highway"]
        x0, x1 = hw["x0"], hw["x1"]
        ys, yr = hw["supply_y"], hw["return_y"]
        zs, zr = hw["z_supply"], hw["z_return"]
        length = x1 - x0
        xc = (x0 + x1) * 0.5

        # Straight rigid clear acrylic mains (12mm OD) + inner fluid cores (8.6mm OD)
        self._make_cyl(
            "PipeSupply_Glass", 6.0, length, (xc, ys, zs),
            self.mats["clear_pipe"], rot=(0, math.pi * 0.5, 0), segs=28,
        )
        self._make_cyl(
            "PipeSupply_Fluid", 4.3, length - 1.0, (xc, ys, zs),
            self.mats["fluid_artery"], rot=(0, math.pi * 0.5, 0), segs=24,
        )
        self._make_cyl(
            "PipeReturn_Glass", 6.0, length, (xc, yr, zr),
            self.mats["clear_pipe"], rot=(0, math.pi * 0.5, 0), segs=28,
        )
        self._make_cyl(
            "PipeReturn_Fluid", 4.3, length - 1.0, (xc, yr, zr),
            self.mats["fluid_vein"], rot=(0, math.pi * 0.5, 0), segs=24,
        )

        # End U-loop at x1 connecting supply to return
        loop_pts = [(x1, ys, zs), (x1 + 16, (ys + yr) * 0.5, zs - 1), (x1, yr, zr)]
        self._make_tube_curve("PipeEndLoop_Glass", loop_pts, radius=5.5, mat=self.mats["clear_pipe"])
        self._make_tube_curve("PipeEndLoop_Fluid", loop_pts, radius=3.8, mat=self.mats["fluid_vein"])

        # Dual flange clamps + silver hex bolts along pipe highway
        for idx, cx in enumerate(hw["clamps_x"]):
            self._make_box(
                f"FlangeClamp_{idx}", (14.0, 48.0, 18.0), (cx, (ys + yr) * 0.5, zr - 2.0),
                self.mats["matte_black"], bevel=1.2,
            )
            # Top & bottom silver M3 hex bolts
            for by in (ys + 14.0, (ys + yr) * 0.5, yr - 14.0):
                self._make_cyl(
                    f"ClampBolt_{idx}_{by:.0f}", 2.0, 5.0, (cx, by, zs + 6.5),
                    self.mats["silver_hardware"], segs=6,
                )

        # Biology-to-plumbing splices (brass barb + silver jubilee worm-drive clamp + organic vessels)
        def add_splice(name, sx, sy, sz, target_pts, is_artery=True):
            # Brass tee collar + silver jubilee clamp band
            self._make_cyl(f"{name}_Barb", 7.2, 12.0, (sx, sy, sz), self.mats["gear_brass"], segs=18)
            self._make_cyl(f"{name}_Jubilee", 7.6, 5.0, (sx, sy + (8 if target_pts[1][1] > sy else -8), sz), self.mats["silver_hardware"], segs=18)
            self._make_tube_curve(
                f"{name}_Vessel", target_pts, radius=3.6 if is_artery else 3.2,
                mat=self.mats["vessel_artery"] if is_artery else self.mats["vessel_vein"],
            )

        hx, hy = FEATURES["heart"]
        lsx, lsy = FEATURES["lung_small"]
        lbx, lby = FEATURES["lung_big"]

        # Heart feed & return vessels
        add_splice("Splice_HeartFeed", 125.0, ys, zs, [(125, ys, zs), (145, 290, 26), (hx - 12, hy - 30, 26)], True)
        add_splice("Splice_HeartReturn", 180.0, yr, zr, [(180, yr, zr), (195, 280, 22), (hx + 16, hy - 25, 22)], False)
        # Small lung arterial & venous splices
        add_splice("Splice_LungSmallA", 300.0, ys, zs, [(300, ys, zs), (325, 195, 28), (lsx - 10, lsy + 18, 28)], True)
        add_splice("Splice_LungSmallV", 430.0, yr, zr, [(430, yr, zr), (435, 175, 24), (lsx + 30, lsy + 8, 24)], False)
        # Big lung arterial & venous splices
        add_splice("Splice_LungBigA", 520.0, ys, zs, [(520, ys, zs), (585, 220, 28), (lbx - 28, lby + 30, 28)], True)
        add_splice("Splice_LungBigV", 650.0, yr, zr, [(650, yr, zr), (660, 175, 24), (lbx - 20, lby - 15, 24)], False)
        # Organic arterial vessel meandering from heart -> ratchet -> lower gear field (stays clear of trapped eye)
        self._make_tube_curve(
            "Artery_HeartToRatchet",
            [(hx + 24, hy - 22, 24), (242, 312, 22), (282, 286, 21), (345, 265, 20), (410, 255, 20)],
            radius=2.6, mat=self.mats["vessel_artery"],
        )

        # THROAT ARTERY BRANCH + CLOSED VALVE WHEEL at (770, 310)
        vx, vy = hw["valve"]
        # Vertical clear pipe from supply main (770, 245) up to valve (770, 310)
        self._make_cyl(
            "ThroatPipeLower_Glass", 5.0, vy - ys, (vx, (ys + vy) * 0.5, zs),
            self.mats["clear_pipe"], rot=(math.pi * 0.5, 0, 0), segs=20,
        )
        self._make_cyl(
            "ThroatPipeLower_Fluid", 3.4, vy - ys - 2.0, (vx, (ys + vy) * 0.5, zs),
            self.mats["fluid_artery"], rot=(math.pi * 0.5, 0, 0), segs=18,
        )
        # Dry/starved empty clear tube continuing above CLOSED valve to exiled throat!
        thx, thy = FEATURES["throat"]
        self._make_tube_curve(
            "ThroatPipeDryUpper",
            [(vx, vy + 10, zs), (vx + 10, 385, 24), (thx - 16, thy - 15, 22)],
            radius=4.0, mat=self.mats["clear_pipe"],
        )
        # Real W9 valve wheel if available, else detailed spoked red handwheel
        valve_stl = resolve_cad("cad/pneumatics/stl/assemblies/ASM_artery_valve_complete.stl")
        if valve_stl:
            self._place_stl(
                "ThroatValve_CAD",
                valve_stl,
                (vx, vy, zs - 6.0),
                rot=(0.0, 0.0, math.pi * 0.5),
                mat=self.mats["valve_red"],
            )
            self._record_cad("W9 Artery Valve Complete", valve_stl, 1)
        else:
            self._make_cyl("ValveBody", 9.0, 14.0, (vx, vy, zs), self.mats["gear_brass"], segs=16)
            self._make_cyl("ValveStem", 3.0, 16.0, (vx, vy, zs + 10.0), self.mats["silver_hardware"], segs=12)
            # Torus handwheel + 4 spokes
            bpy.ops.mesh.primitive_torus_add(
                major_radius=13.5, minor_radius=2.2, location=(vx, vy, zs + 18.0)
            )
            wheel = bpy.context.active_object
            wheel.name = "ValveHandwheel"
            wheel.parent = self.root
            self._assign_mat(wheel, self.mats["valve_red"])
            for k in range(4):
                self._make_box(
                    f"ValveSpoke_{k}", (24.0, 2.2, 2.2), (vx, vy, zs + 18.0),
                    self.mats["valve_red"], rot=(0, 0, k * math.pi * 0.25),
                )
            self._record_standin("Throat artery valve wheel", "Procedural spoked red valve handwheel")

        self._record_standin(
            "Pipe highway (clear acrylic mains + red/venous fluid + flange clamps + organic splices)",
            "Procedural clear rigid mains with internal fluid cylinders and barbed organic transitions",
        )

    # ------------------------------------------------------------------
    # 7. Exiled Plated-Shut Throat & Disengaged Voice Machinery
    # ------------------------------------------------------------------
    def build_throat_and_voice(self):
        thx, thy = FEATURES["throat"]  # (855, 470)
        # Under-perfused greyed anatomical throat column
        self._make_organic_blob(
            "ThroatColumn", (thx, thy, 22.0), (22.0, 56.0, 20.0),
            self.mats["throat_dead"], rot=(0.0, 0.0, -0.08),
            subdiv=4, disp_amp=2.0, disp_freq=0.07,
        )
        # 3 bolted dark metal suppression plates clamping the throat shut
        for idx, y_off in enumerate((-28, 0, 28)):
            self._make_box(
                f"ThroatPlate_{idx}", (52.0, 14.0, 5.0),
                (thx, thy + y_off, 40.0), self.mats["rib_steel"],
                rot=(0, 0, -0.08), bevel=0.8,
            )
            for sx in (-20, 20):
                self._make_cyl(
                    f"ThroatBolt_{idx}_{sx}", 2.2, 4.0,
                    (thx + sx, thy + y_off, 43.0), self.mats["silver_hardware"], segs=6,
                )

        # Voice machinery (real W9 CAD if available, else procedural bellows + reed + slipped belt)
        vx, vy = FEATURES["voice_machine"]  # (858, 385)
        voice_stl = resolve_cad("cad/pneumatics/stl/assemblies/ASM_throat_voice_complete.stl")
        if voice_stl:
            self._place_stl("VoiceMachine_CAD", voice_stl, (vx, vy, 8.0), mat=self.mats["gear_mid"])
            self._record_cad("W9 Throat Voice Machine Complete (with slipped belt)", voice_stl, 1)
        else:
            self._make_box("VoiceChassis", (52, 62, 10), (vx, vy, 10), self.mats["dark_plate"], bevel=1.0)
            for k in range(5):
                self._make_cyl(f"VoiceBellows_{k}", 15 if k % 2 == 0 else 11, 3.5, (vx, vy, 18 + k * 3.2), self.mats["tpu_bellows"])
            self._make_box("VoiceReedBox", (22, 16, 12), (vx - 18, vy + 18, 22), self.mats["gear_brass"], bevel=0.6)
            self._record_standin("Voice machinery", "Procedural mini-bellows + reed box")

        # Explicitly visible SLIPPED BLACK TPU DRIVE BELT hanging loose off the voice pulley!
        self._make_tube_curve(
            "VoiceSlippedBelt",
            [(vx - 8, vy + 36, 26), (vx + 16, vy + 24, 24), (vx + 26, vy - 12, 18), (vx + 4, vy - 28, 16), (vx - 12, vy + 6, 20)],
            radius=2.2, mat=self.mats["tpu_bellows"],
        )

        self._record_standin(
            "Plated-shut mechanical throat column",
            "Procedural greyed under-perfused throat tissue with 3 bolted steel suppression plates",
        )

    # ------------------------------------------------------------------
    # 8. Gunky Wet Flesh Patches/Webs & Physically Plausible Blood
    # ------------------------------------------------------------------
    def build_flesh_and_blood(self):
        # Flesh patch P-a: upper-center around dominant eye (330-450, 450-550)
        for i, (px, py, sx, sy, sz) in enumerate([
            (370, 505, 42, 24, 12),
            (415, 488, 28, 20, 10),
            (335, 480, 24, 18, 10),
        ]):
            self._make_organic_blob(
                f"FleshPatch_Pa_{i}", (px, py, 10.0), (sx, sy, sz),
                self.mats["gunky_flesh"], subdiv=3, disp_amp=2.6, disp_freq=0.09,
            )

        # Flesh patch P-b: lower-right over gears near big lung (tapped by cam-tapper!)
        for i, (px, py, sx, sy, sz) in enumerate([
            (635, 130, 38, 30, 14),
            (665, 105, 32, 24, 12),
            (612, 155, 22, 18, 12),
        ]):
            self._make_organic_blob(
                f"FleshPatch_Pb_{i}", (px, py, 16.0), (sx, sy, sz),
                self.mats["gunky_flesh"], subdiv=3, disp_amp=2.8, disp_freq=0.085,
            )

        # Flesh patch P-c: bottom-left corner spilling toward frame edge
        for i, (px, py, sx, sy, sz) in enumerate([
            (135, 62, 46, 28, 13),
            (175, 44, 34, 22, 11),
            (105, 90, 28, 24, 11),
        ]):
            self._make_organic_blob(
                f"FleshPatch_Pc_{i}", (px, py, 10.0), (sx, sy, sz),
                self.mats["gunky_flesh"], subdiv=3, disp_amp=2.5, disp_freq=0.08,
            )

        # Flesh webs P-d: stretched sinew strands bridging heart -> ratchet -> gears
        webs = [
            [(224, 355, 26), (255, 330, 24), (275, 308, 24)],
            [(220, 342, 22), (250, 305, 20), (268, 290, 20)],
            [(195, 316, 20), (220, 275, 18), (248, 232, 18)],
            [(345, 455, 20), (315, 425, 18), (295, 405, 18)],
            [(660, 145, 22), (690, 165, 24), (710, 180, 22)],
        ]
        for idx, pts in enumerate(webs):
            self._make_tube_curve(
                f"FleshWeb_{idx}", pts, radius=2.4, mat=self.mats["gunky_flesh"],
                radii=[1.4, 0.65, 1.3],
            )

        # Jammed gears: wet flesh oozing into broken teeth + fresh glossy crimson blood!
        for idx, (jx, jy, jr) in enumerate(FEATURES["jammed_gears"]):
            self._make_organic_blob(
                f"JammedFlesh_{idx}", (jx + 6, jy + 4, 20.0), (jr * 0.78, jr * 0.68, 10.0),
                self.mats["gunky_flesh"], subdiv=3, disp_amp=2.4, disp_freq=0.11,
            )
            self._make_organic_blob(
                f"JammedFreshBlood_{idx}", (jx - 4, jy - 5, 21.0), (jr * 0.58, jr * 0.48, 6.5),
                self.mats["blood_fresh"], subdiv=3, disp_amp=1.5, disp_freq=0.12,
            )

        # Physically plausible blood: gravity runs (dried matte black-brown) down board from key sources
        drip_sources = [
            (185, 320, 110, 4.2),   # below heart
            (205, 315, 85, 3.0),
            (168, 325, 70, 2.5),
            (255, 195, 95, 3.8),    # below jammed gear 1
            (720, 195, 90, 3.4),    # below jammed gear 2
            (110, 122, 68, 2.8),    # below crossed-out eye
            (755, 372, 65, 2.6),    # below torn trachea
            (370, 448, 55, 2.2),    # below dominant eye
        ]
        for idx, (dx, dy, drop_len, w) in enumerate(drip_sources):
            pts = [
                (dx, dy, 1.8),
                (dx + self.rng.uniform(-3, 3), dy - drop_len * 0.45, 1.4),
                (dx + self.rng.uniform(-4, 4), dy - drop_len, 1.1),
            ]
            self._make_tube_curve(
                f"BloodGravityDrip_{idx}", pts, radius=w,
                mat=self.mats["blood_dried"], radii=[1.2, 0.75, 0.45],
            )

        # Centrifugal spatter arcs radiating around fast gears (subtle dried droplets on wood board)
        spatter_centers = [(300, 430, 56), (505, 360, 46), (795, 330, 48), (280, 300, 36)]
        for ci, (cx, cy, r_ring) in enumerate(spatter_centers):
            for k in range(14):
                ang = self.rng.uniform(0, 2 * math.pi)
                rr = r_ring + self.rng.uniform(4, 24)
                sx = cx + rr * math.cos(ang)
                sy = cy + rr * math.sin(ang)
                if 20 < sx < BOARD_W - 20 and 20 < sy < BOARD_H - 20:
                    self._make_cyl(
                        f"BloodSpatter_{ci}_{k}",
                        self.rng.uniform(1.0, 2.8), 0.7, (sx, sy, 0.5),
                        self.mats["blood_dried"], segs=8,
                    )

        self._record_standin(
            "Flesh patches (P-a..P-d), jammed-gear flesh, gravity blood runs & centrifugal spatter",
            "Procedural sculpted silicone flesh blobs + dried/fresh blood geometry (finishing stage)",
        )

    # ------------------------------------------------------------------
    # 9. Engraved Plaque ("STOP TALKING") & Maker's Marker Notes
    # ------------------------------------------------------------------
    def _add_text(self, name, body, loc, size, mat, rot=(0, 0, 0), extrude=0.6):
        tcurve = bpy.data.curves.new(name=name, type="FONT")
        tcurve.body = body
        tcurve.size = size
        tcurve.extrude = extrude
        tcurve.align_x = "CENTER"
        tcurve.align_y = "CENTER"
        obj = bpy.data.objects.new(name, tcurve)
        obj.location = loc
        obj.rotation_euler = rot
        self._assign_mat(obj, mat)
        return self._link(obj, self.root)

    def build_plaque_and_markers(self):
        px, py = FEATURES["plaque_center"]  # (677.5, 29.0)
        # Brushed silver aluminium plaque (155 x 26 x 3.5 mm)
        self._make_box(
            "StopTalkingPlaque", (155.0, 26.0, 4.0), (px, py, 18.0),
            self.mats["plaque_metal"], bevel=0.8,
        )
        # 4 corner rivets
        for sx in (-69.0, 69.0):
            for sy in (-8.5, 8.5):
                self._make_cyl(
                    f"PlaqueRivet_{sx}_{sy}", 1.8, 3.0, (px + sx, py + sy, 20.5),
                    self.mats["silver_hardware"], segs=12,
                )
        # Dark engraved lettering
        self._add_text(
            "PlaqueText", "STOP TALKING", (px, py, 20.3),
            size=13.5, mat=self.mats["engraved_dark"], extrude=0.35,
        )

        # Maker's industrial paint-marker notes on metal
        hx, hy = FEATURES["heart"]
        self._add_text("Marker_V1", "V1", (hx - 34, hy + 2, 52.3), 10.5, self.mats["marker_white"], rot=(0, 0.14, 0.12), extrude=0.2)
        self._add_text("Marker_REV4", "REV 4", (752, 275, 10.0), 9.5, self.mats["marker_white"], rot=(0, 0, -0.05), extrude=0.2)
        self._add_text("Marker_Drill", "drill 4mm x2 ->", (132, 448, 6.0), 7.2, self.mats["marker_white"], rot=(0, 0, 0.04), extrude=0.2)
        self._add_text("Marker_Tally", "|||| |||", (470, 192, 6.0), 8.5, self.mats["marker_white"], rot=(0, 0, -0.04), extrude=0.2)
        self._add_text("Marker_v2", "v2?", (225, 78, 8.2), 9.5, self.mats["marker_white"], rot=(0, 0, 0.06), extrude=0.2)

        self._record_standin(
            "Engraved STOP TALKING plaque & maker's marker notes",
            "Procedural brushed silver plate + 3D engraved/paint-marker typography",
        )

    # ------------------------------------------------------------------
    # 10. Lighting Rig & Cycles Configuration
    # ------------------------------------------------------------------
    def build_lighting(self, mode: str = "gallery"):
        """Set up cinematic museum/gallery lighting or dim-red dark-inlet lighting study."""
        # Remove any existing studio lights (keep inlet_lights!)
        for obj in list(bpy.data.objects):
            if obj.type == "LIGHT" and obj not in self.inlet_lights:
                bpy.data.objects.remove(obj, do_unlink=True)

        # Dark atmospheric world background
        world = bpy.context.scene.world
        if world is None:
            world = bpy.data.worlds.new("DarkGalleryWorld")
            bpy.context.scene.world = world
        world.use_nodes = True
        bg = world.node_tree.nodes.get("Background")
        if bg:
            if mode == "inlets_red":
                bg.inputs["Color"].default_value = (0.002, 0.002, 0.003, 1.0)
                bg.inputs["Strength"].default_value = 0.04
            elif mode == "diagram":
                bg.inputs["Color"].default_value = (0.04, 0.04, 0.045, 1.0)
                bg.inputs["Strength"].default_value = 0.75
            else:
                bg.inputs["Color"].default_value = (0.003, 0.004, 0.006, 1.0)
                bg.inputs["Strength"].default_value = 0.07

        def add_area(name, loc, target, energy, color, size_x, size_y):
            ldata = bpy.data.lights.new(name=name, type="AREA")
            ldata.shape = "DISK"
            ldata.size = (size_x + size_y) * 0.5
            ldata.energy = energy
            ldata.color = color
            lobj = bpy.data.objects.new(name, ldata)
            lobj.location = loc
            direction = Vector(target) - Vector(loc)
            lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
            self._link(lobj)
            return lobj

        def add_spot(name, loc, target, energy, color, spot_deg=44.0, blend=0.55, radius=0.14):
            ldata = bpy.data.lights.new(name=name, type="SPOT")
            ldata.energy = energy
            ldata.color = color
            ldata.spot_size = math.radians(spot_deg)
            ldata.spot_blend = blend
            ldata.shadow_soft_size = radius
            lobj = bpy.data.objects.new(name, ldata)
            lobj.location = loc
            direction = Vector(target) - Vector(loc)
            lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
            self._link(lobj)
            return lobj

        if mode == "diagram":
            add_area("DiagKey", (0.0, -1.6, 1.55), (0.0, 0.0, WALL_Z_CENTER), 165.0, (1.0, 0.98, 0.96), 1.5, 1.1)
            add_area("DiagRake", (-0.8, -0.9, 2.0), (0.0, 0.0, WALL_Z_CENTER), 55.0, (1.0, 0.96, 0.92), 0.6, 0.6)
            for lobj in self.inlet_lights:
                lobj.data.energy = 0.0
            return

        # Focused museum halogen track spotlight from upper-left (dramatic vignette on dark wall!)
        key_energy = 115.0 if mode == "gallery" else 24.0
        add_spot(
            "GalleryTrackSpot", (-0.52, -0.95, 2.38), (0.02, 0.0, WALL_Z_CENTER - 0.03),
            key_energy, (1.0, 0.89, 0.76), spot_deg=48.0, blend=0.62, radius=0.12,
        )
        # Very subtle cool ambient room fill so deep gear cavities stay readable
        fill_energy = 7.5 if mode == "gallery" else 2.2
        add_area(
            "RoomFillCool", (0.90, -1.35, 1.05), (-0.05, 0.0, WALL_Z_CENTER),
            fill_energy, (0.58, 0.72, 1.0), 0.85, 0.65,
        )
        # Tight specular kicker from upper-right to catch wet flesh, clear acrylic pipes & cornea glints
        rim_energy = 26.0 if mode == "gallery" else 8.0
        add_spot(
            "WetSpecKicker", (0.72, -0.60, 2.15), (0.06, 0.0, WALL_Z_CENTER),
            rim_energy, (0.98, 0.88, 0.84), spot_deg=52.0, blend=0.55, radius=0.08,
        )

        # Toggle internal dim-red accent lights inside the 4 dark inlets
        inlet_power = 2.6 if mode == "inlets_red" else 0.0
        for lobj in self.inlet_lights:
            lobj.data.energy = inlet_power

    def build_all(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.mats = build_all_materials()

        # Root transform: board mm -> wall-mounted world meters
        self.root = bpy.data.objects.new("BoardRoot", None)
        self.root.location = (
            -BOARD_W * 0.5 * SCALE,
            0.0,
            WALL_Z_CENTER - BOARD_H * 0.5 * SCALE,
        )
        self.root.rotation_euler = (math.pi * 0.5, 0.0, 0.0)
        self.root.scale = (SCALE, SCALE, SCALE)
        self._link(self.root)

        self.build_room_and_frame()
        self.build_gear_field()
        self.build_heart_and_ribcage()
        self.build_lungs_and_airway()
        self.build_eyes()
        self.build_pipe_highway()
        self.build_throat_and_voice()
        self.build_flesh_and_blood()
        self.build_plaque_and_markers()
        self.build_lighting("gallery")

        # Configure Cycles CPU + OpenImageDenoise + AgX filmic color management
        scene = bpy.context.scene
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.use_denoising = True
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        scene.cycles.max_bounces = 8
        scene.cycles.diffuse_bounces = 4
        scene.cycles.glossy_bounces = 4
        scene.cycles.transmission_bounces = 6
        scene.cycles.transparent_max_bounces = 6
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = 0.02

        scene.view_settings.view_transform = "AgX"
        try:
            scene.view_settings.look = "AgX - Medium High Contrast"
        except Exception:
            pass
        scene.view_settings.exposure = -0.10
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_depth = "8"

        return self.audit
