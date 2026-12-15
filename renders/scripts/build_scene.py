"""Real-CAD + W26 Art-Direction 3D scene builder for HUMAN ON DISPLAY v2 (Worker W18b).

Loads real CAD STLs across all subsystems:
  - W5 verified 3-plane gear field (Y-down converted; orphan STATIC_03..07 removed) + mechanisms
  - W7 eye housings & sculpted dominant eyelids (all square faceplates buried!)
  - W8 anatomical heart, big/small lungs, lung clamp collars, and F1..F4 adipose flesh masters
  - W9 lung bellows & crank/rocker drive (recessed behind CP-2) + throat voice rig (on CP-3, no B01/B05)
  - W11 hydraulic dual clamps, detour/straight junctions, pulse bulb, and throat artery valve
  - W15 ribcage backplate, sternum rail, pivot rocker/comb, and TPU takeover clamp shoe

Adds real-materials elements (RM-1..8):
  - Bent hammered/blued 6.3 mm mild steel ribs on W15 active rib planes
  - Three oxidised sheet-metal cover plates (CP-1..3) with rough inspection cutouts & blackened socket bolts
  - Real matte-black rubber O-ring belt draped slack off throat voice pulley
  - Real oiled steel chain run, stainless jubilee clips, brass barbs, tarnished STOP TALKING tag
"""

import json
import math
import random
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

from config import (
    BOARD_H,
    BOARD_THICK,
    BOARD_W,
    FEATURES,
    FRAME_W,
    ORPHAN_STATIC_IDS,
    REPO_ROOT,
    SCALE,
    WALL_Z_CENTER,
    board_to_world,
    gear_signature_to_filename,
    resolve_cad,
    svg_to_board,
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
            "version": "v2 (W18b / W26 Art Direction)",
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

    def _make_socket_bolt(self, name, loc, radius=2.6, height=3.2):
        """Blackened M3/M4 socket-head cap screw (RM-5) with recessed hex socket."""
        self._make_cyl(name, radius, height, loc, self.mats["black_oxide_bolt"], segs=16)
        self._make_cyl(
            f"{name}_sock", radius * 0.52, 1.0,
            (loc[0], loc[1], loc[2] + height * 0.42),
            self.mats["inlet_void"], segs=6,
        )

    def _make_tube_curve(
        self,
        name: str,
        points: list[tuple[float, float, float]],
        radius: float,
        mat: bpy.types.Material,
        radii: list[float] | None = None,
        res: int = 12,
        bevel_res: int = 8,
        cyclic: bool = False,
    ) -> bpy.types.Object:
        curve = bpy.data.curves.new(name, type="CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = radius
        curve.bevel_resolution = bevel_res
        curve.resolution_u = res
        curve.use_fill_caps = not cyclic
        spline = curve.splines.new("POLY" if len(points) == 2 else "NURBS")
        spline.points.add(len(points) - 1)
        for i, p in enumerate(points):
            spline.points[i].co = (p[0], p[1], p[2], 1.0)
            if radii is not None:
                spline.points[i].radius = radii[i]
        if spline.type == "NURBS":
            spline.use_cyclic_u = cyclic
            spline.use_endpoint_u = not cyclic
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
        disp_amp: float = 2.0,
        disp_freq: float = 0.06,
        flatten_back: bool = True,
    ) -> bpy.types.Object:
        mesh = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
        seed_off = Vector(
            (self.rng.uniform(0, 100), self.rng.uniform(0, 100), self.rng.uniform(0, 100))
        )
        for v in bm.verts:
            p = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
            if flatten_back and p.z < 0:
                p.z *= 0.15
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

    def _make_sheet_plate_with_cutouts(
        self,
        name: str,
        x0: float,
        x1: float,
        y0: float,
        y1: float,
        z_front: float,
        thick: float,
        cutouts: list[dict],
        bolt_positions: list[tuple[float, float]],
        standoff_z0: float = 0.0,
    ) -> bpy.types.Object:
        """Build a real patinated sheet-metal cover plate with boolean inspection cutouts & blackened bolts."""
        cx = (x0 + x1) * 0.5
        cy = (y0 + y1) * 0.5
        w = x1 - x0
        h = y1 - y0
        zc = z_front - thick * 0.5

        plate = self._make_box(
            name, (w, h, thick), (cx, cy, zc), self.mats["cover_plate"], bevel=0.55
        )

        # Apply boolean cutouts (circles or rectangles) in local board space
        for idx, cut in enumerate(cutouts):
            cname = f"{name}_Cut_{idx}"
            if cut["type"] == "circle":
                cutter = self._make_cyl(
                    cname, cut["r"], thick + 10.0, (cut["x"], cut["y"], zc),
                    self.mats["inlet_void"], segs=cut.get("segs", 32),
                )
            else:
                cutter = self._make_box(
                    cname, (cut["w"], cut["h"], thick + 10.0), (cut["x"], cut["y"], zc),
                    self.mats["inlet_void"], rot=(0, 0, cut.get("rot", 0.0)), bevel=cut.get("bevel", 2.0),
                )
            mod = plate.modifiers.new(name=f"Bool_{idx}", type="BOOLEAN")
            mod.operation = "DIFFERENCE"
            mod.solver = "FAST"
            mod.object = cutter
            bpy.context.view_layer.objects.active = plate
            bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(cutter, do_unlink=True)

        # Blackened M4 socket-head cap screws + dark standoffs
        for bi, (bx, by) in enumerate(bolt_positions):
            self._make_socket_bolt(f"{name}_Bolt_{bi}", (bx, by, z_front + 1.5), radius=2.8, height=3.2)
            if z_front - thick > standoff_z0 + 2.0:
                sh = (z_front - thick) - standoff_z0
                self._make_cyl(
                    f"{name}_Standoff_{bi}", 3.5, sh,
                    (bx, by, standoff_z0 + sh * 0.5),
                    self.mats["dark_plate"], segs=12,
                )
        return plate

    # ------------------------------------------------------------------
    # 1. Room, Continuous Matte-Black Shadow-Box Frame, Industrial Board,
    #    W6 Plates & Architectural Sheet-Metal Cover Plates (CP-1..3)
    # ------------------------------------------------------------------
    def build_room_and_frame(self):
        # Dark gallery plaster wall behind artwork (world meters)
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

        # Continuous matte-dark industrial chassis backing board (NO 1970s wood slats!)
        self._make_box(
            "ChassisMainBoard",
            (BOARD_W, BOARD_H, BOARD_THICK),
            (BOARD_W * 0.5, BOARD_H * 0.5, -BOARD_THICK * 0.5),
            self.mats["wood_board"],
            bevel=0.5,
        )
        # Subtle recessed industrial chassis seam lines (2 asymmetric panel grooves)
        for sx in (310.0, 645.0):
            self._make_box(
                f"ChassisSeam_{sx:.0f}", (1.2, BOARD_H, 1.4),
                (sx, BOARD_H * 0.5, -0.3), self.mats["inlet_void"],
            )

        # Continuous matte-black shadow-box perimeter (hides all 20 extension seams; RM-7)
        # Single continuous sleek matte-black box z = -46..+36 mm (82 mm side profile)
        ext_z_center = (-46.0 + 36.0) * 0.5
        ext_depth = 82.0
        fw = FRAME_W
        self._make_box(
            "ShadowFrameTop", (BOARD_W + 2 * fw, fw, ext_depth),
            (BOARD_W * 0.5, BOARD_H + fw * 0.5 - 3.0, ext_z_center),
            self.mats["wood_frame"], bevel=1.4,
        )
        self._make_box(
            "ShadowFrameBot", (BOARD_W + 2 * fw, fw, ext_depth),
            (BOARD_W * 0.5, -fw * 0.5 + 3.0, ext_z_center),
            self.mats["wood_frame"], bevel=1.4,
        )
        self._make_box(
            "ShadowFrameLeft", (fw, BOARD_H + 6.0, ext_depth),
            (-fw * 0.5 + 3.0, BOARD_H * 0.5, ext_z_center),
            self.mats["wood_frame"], bevel=1.4,
        )
        self._make_box(
            "ShadowFrameRight", (fw, BOARD_H + 6.0, ext_depth),
            (BOARD_W + fw * 0.5 - 3.0, BOARD_H * 0.5, ext_z_center),
            self.mats["wood_frame"], bevel=1.4,
        )

        # 3 Real Sheet-Metal Architectural Cover Plates (CP-1, CP-2, CP-3 per docs/LAYOUT.md & RM-6)
        # CP-1: (60-175, y_down=280-430 -> y_up=180-330), irregular notched plate w/ Ø55 inspection cutout
        self._make_sheet_plate_with_cutouts(
            "CP1_LeftInspectionPlate",
            x0=56.0, x1=172.0, y0=176.0, y1=324.0,
            z_front=17.5, thick=2.0,
            cutouts=[
                {"type": "circle", "x": 118.0, "y": 248.0, "r": 27.5, "segs": 28},
                {"type": "rect", "x": 162.0, "y": 312.0, "w": 36.0, "h": 34.0, "rot": 0.12},
            ],
            bolt_positions=[(66, 186), (160, 186), (66, 312), (134, 314)],
            standoff_z0=0.0,
        )

        # CP-2: (465-635, y_down=195-415 -> y_up=195-415), recesses W9 bellows, shadow lip over Hidden Eye,
        # and bridges/swallows bare Pipe Highway at x=550-625 (notched clear of (520,245) junction!)
        self._make_sheet_plate_with_cutouts(
            "CP2_CenterBellowsShroud",
            x0=465.0, x1=635.0, y0=196.0, y1=412.0,
            z_front=35.5, thick=2.2,
            cutouts=[
                # Ragged vertical slot exposing black pleated W9 bellows + steel crank rod
                {"type": "rect", "x": 556.0, "y": 330.0, "w": 68.0, "h": 106.0, "rot": 0.02, "bevel": 4.0},
                # Relief notch around (520, 245) lung-big supply junction block
                {"type": "rect", "x": 506.0, "y": 236.0, "w": 76.0, "h": 62.0, "rot": 0.0, "bevel": 3.0},
            ],
            bolt_positions=[(476, 400), (624, 400), (476, 286), (624, 300), (558, 206), (624, 206)],
            standoff_z0=0.0,
        )

        # CP-3: (745-895, y_down=245-385 -> y_up=225-365), bevelled Ø30 circular aperture at REV4 (795,280),
        # direct oxidised steel backing for throat voice machine (862,345)
        self._make_sheet_plate_with_cutouts(
            "CP3_RightAperturePlate",
            x0=745.0, x1=896.0, y0=225.0, y1=368.0,
            z_front=21.0, thick=2.0,
            cutouts=[
                {"type": "circle", "x": 795.0, "y": 280.0, "r": 16.5, "segs": 36},
            ],
            bolt_positions=[(756, 236), (886, 236), (756, 356), (886, 356), (832, 236)],
            standoff_z0=0.0,
        )

        # 3 Dark Inlet internal dim-red accent lights (toggled for Lighting Study; no fake flat discs on board)
        for inlet in FEATURES["dark_inlets"]:
            ix, iy, _ir = inlet["x"], inlet["y"], inlet["r"]
            ldata = bpy.data.lights.new(name=f"InletRed_{inlet['name']}", type="POINT")
            ldata.color = (1.0, 0.04, 0.02)
            ldata.energy = 0.0
            ldata.shadow_soft_size = 0.032
            lobj = bpy.data.objects.new(name=f"InletRed_{inlet['name']}", object_data=ldata)
            lobj.location = board_to_world(ix, iy, 8.0)
            self._link(lobj)
            self.inlet_lights.append(lobj)

        self._record_standin(
            "Matte-black shadow-box frame, industrial chassis board & CP-1..3 sheet-metal cover plates",
            "Continuous matte-black shadow-box perimeter (RM-7) + 3 patinated sheet-steel cutaway plates (RM-6) with blackened socket bolts (RM-5)",
        )

    # ------------------------------------------------------------------
    # 2. Real CAD W5 Gear Field (Y-down -> Y-up, orphan STATIC_03..07 removed)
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
            gid = g["id"]
            # Skip floating corner orphan static gears per docs/ART_DIRECTION.md
            if gid in ORPHAN_STATIC_IDS:
                continue
            # Skip old 5-paddle yellow ninja-star REV4 occluder (replaced by asymmetric steel shutter wheel)
            if g["gear_type"] == "occluder":
                continue

            fname = gear_signature_to_filename(g)
            fpath = stl_dir / fname
            if not fpath.exists():
                continue

            pinfo = planes[str(g["plane"])]
            z_base = float(pinfo["z_base"])
            # W23 gear_layout.json is canonical Y-down -> convert to Y-up board space!
            gx, gy = svg_to_board(g["x"], g["y"])

            # Gunmetal with oil-grimed recesses + polished wear bands (NO steampunk bright brass!)
            gtype = g["gear_type"]
            if g["role"] == "jammed":
                mat = self.mats["gear_deep"]
            elif gtype == "escape_wheel":
                mat = self.mats["gear_front"]
            elif g["plane"] == 0:
                mat = self.mats["gear_deep"]
            elif g["plane"] == 1:
                mat = self.mats["gear_mid"]
            else:
                mat = self.mats["gear_front"]

            rot_z = (idx * 0.37) % (2 * math.pi)
            self._place_stl(
                f"Gear_{gid}", fpath, (gx, gy, z_base), rot=(0, 0, rot_z), mat=mat
            )
            loaded += 1

            # Blackened socket-head axle bolt (RM-5)
            if g["bore_type"] != "trapped_eye_ring":
                pin_h = z_base + float(g["thickness"]) + 2.0
                self._make_socket_bolt(
                    f"Axle_{gid}", (gx, gy, pin_h), radius=2.5, height=3.0
                )

        self._record_cad(
            f"W5 Verified 3-Plane Gear Field ({loaded} gears; 5 corner orphans & ninja-star occluder excluded per W26)",
            stl_dir,
            loaded,
        )

        # Real CAD Mechanisms from W5 (converted Y-down -> Y-up!)
        ea_x, ea_y = FEATURES["escapement_anchor"]
        cam_x, cam_y = FEATURES["cam_tapper"]
        worm_x, worm_y = svg_to_board(47.85, 110.0)
        mech_files = [
            ("MECH_escapement_anchor", "cad/gears/stl/mech_escapement_anchor.stl", (ea_x, ea_y, 26.5), (0, 0, 0.12), "gear_brass"),
            ("MECH_cam_lobe", "cad/gears/stl/mech_cam_lobe_2l.stl", (cam_x, cam_y, 26.5), (0, 0, 0.4), "gear_front"),
            ("MECH_cam_arm", "cad/gears/stl/mech_cam_follower_arm.stl", (cam_x - 14.0, cam_y - 18.0, 26.5), (0, 0, -0.35), "gear_mid"),
            ("MECH_worm_screw", "cad/gears/stl/mech_worm_screw_m2.stl", (worm_x, worm_y, 14.5), (math.pi * 0.5, 0, 0), "gear_brass"),
            ("MECH_worm_bracket", "cad/gears/stl/mech_worm_bracket.stl", (worm_x, worm_y, 4.0), (0, 0, 0), "dark_plate"),
        ]
        for mname, rel, pos, rot, mkey in mech_files:
            p = resolve_cad(rel)
            if p:
                self._place_stl(mname, p, pos, rot=rot, mat=self.mats[mkey])
                self._record_cad(f"W5 Mechanism ({p.name})", p, 1)

        # Real Steel Chain Run (RM-3: oiled matte-black steel chain between bottom-right pulleys)
        x1, y1 = svg_to_board(665.0, 552.0)  # (665, 58)
        x2, y2 = svg_to_board(801.0, 542.0)  # (801, 68)
        dx, dy = x2 - x1, y2 - y1
        ang = math.atan2(dy, dx)
        # V-grooved steel idler pulleys at chain ends
        for idx, (px, py) in enumerate(((x1, y1), (x2, y2))):
            self._make_cyl(f"ChainPulley_{idx}", 14.0, 6.0, (px, py, 24.0), self.mats["gear_mid"], segs=24)
            self._make_socket_bolt(f"ChainPulleyBolt_{idx}", (px, py, 28.0), radius=3.0, height=3.0)
        # Real steel chain links (interlocking alternating oval links in oiled steel_chain)
        n_links = 20
        for side in (-1, 1):
            for k in range(n_links):
                t = k / max(1, n_links - 1)
                lx = x1 + dx * t - side * 13.8 * math.sin(ang)
                ly = y1 + dy * t + side * 13.8 * math.cos(ang)
                # Slight natural gravity sag on bottom span
                sag = -3.0 * math.sin(t * math.pi) if side == -1 else 0.0
                bpy.ops.mesh.primitive_torus_add(
                    major_radius=4.2, minor_radius=1.15,
                    major_segments=14, minor_segments=8,
                    location=(lx, ly + sag, 24.5),
                )
                lk = bpy.context.active_object
                lk.name = f"SteelChainLink_{side}_{k}"
                lk.scale = (1.35, 0.72, 1.0)
                lk.rotation_euler = (math.pi * 0.5 if k % 2 == 0 else 0.0, 0.0, ang)
                lk.parent = self.root
                self._assign_mat(lk, self.mats["steel_chain"])
        self._record_standin(
            "Real oiled steel chain run (RM-3)",
            "Procedural interlocking steel chain links on V-grooved pulleys replacing printed PLA chain",
        )

    # ------------------------------------------------------------------
    # 3. REAL W8 Anatomical Heart + REAL W15 Ribcage + Bent Mild-Steel Ribs (RM-1)
    # ------------------------------------------------------------------
    def build_heart_and_ribcage(self):
        hx, hy = FEATURES["heart"]  # (190, 370) Y-up

        # Real W15 ribcage backplate (centered on heart, flat on P0 z=0..10)
        bp_stl = resolve_cad("cad/ribcage/stl/ribcage_backplate.stl")
        if bp_stl:
            self._place_stl("W15_RibcageBackplate", bp_stl, (hx, hy, 0.0), mat=self.mats["dark_plate"])
            self._record_cad("W15 Ribcage Backplate", bp_stl, 1)

        # Real W15 sternum rail (empty planned rib posts on the right side of heart)
        sternum_stl = resolve_cad("cad/ribcage/stl/sternum_rail.stl")
        if sternum_stl:
            self._place_stl("W15_SternumRail", sternum_stl, (hx + 52.0, hy - 48.0, 2.0), mat=self.mats["dark_plate"])
            self._record_cad("W15 Sternum Rail (empty planned posts)", sternum_stl, 1)

        # Real W15 pivot rocker & comb hardware on left spine
        rocker_stl = resolve_cad("cad/ribcage/stl/rocker_B.stl")
        if rocker_stl:
            self._place_stl("W15_RockerB", rocker_stl, (hx - 74.0, hy + 14.0, 6.0), rot=(0, 0, math.pi * 0.5), mat=self.mats["gear_mid"])
            self._record_cad("W15 Rib Pivot Rocker B", rocker_stl, 1)

        # REAL W8 ANATOMICAL HEART MASTER STL (NIH 3DPX-022787 half-relief, 94.4 x 140 x 40 mm)
        heart_stl = resolve_cad("cad/organs/stl/heart/heart_master_solid.stl")
        if heart_stl:
            self._place_stl(
                "W8_HeartMaster_CAD", heart_stl, (hx, hy, 5.0),
                mat=self.mats["heart_flesh"], smooth=True,
            )
            self._record_cad("W8 Anatomical Heart Master (NIH 3DPX-022787)", heart_stl, 1)
        else:
            self._make_organic_blob("HeartFallback", (hx, hy, 22.0), (42.0, 58.0, 22.0), self.mats["heart_flesh"])

        # Left spine mounting bar (carries clinical "V1" marker) + blackened bolts
        self._make_box(
            "RibSpineStrut", (16.0, 114.0, 6.0), (hx - 54.0, hy + 6.0, 18.0),
            self.mats["rib_steel"], bevel=0.8,
        )
        for ry_off in (46.0, 20.0, -6.0, -32.0):
            self._make_socket_bolt(f"SpinePivotBolt_{ry_off:.0f}", (hx - 54.0, hy + ry_off, 22.5), radius=2.6, height=3.2)

        # 4 BENT 6.3 mm MILD STEEL ROD RIBS (RM-1: hammered, heat-blued, lightly rusted)
        # Exact W15 ACTIVE_RIB_YS = [46, 20, -6, -32] local Y-up.
        # W8 heart_master_solid.stl placed at Z=5.0 peaks at Z=43.9 (ry=-6) and Z=44.9 (ry=-32),
        # so lower ribs arch to Z=55.5..56.0 with high shoulders (0.94) to clear the mesh by >=5.4 mm!
        rib_specs = [
            (hy + 46.0, 50.0, 0.0,   0.96, 0.85, 24.0),
            (hy + 20.0, 53.5, 0.02,  1.00, 0.86, 25.0),   # R4 main clamp rib (carries W15 clamp_shoe_TPU!)
            (hy - 6.0,  55.5, -0.02, 0.96, 0.94, 30.0),
            (hy - 32.0, 56.0, -0.08, 0.90, 0.94, 31.0),   # R7 slightly kinked/misfit rib clearing 44.9 mm dome
        ]
        for idx, (ry, apex_z, kink, span, sh_fac, tip_z) in enumerate(rib_specs):
            pts = [
                (hx - 54.0, ry, 18.0),
                (hx - 42.0, ry + 3.0, apex_z * sh_fac),
                (hx - 6.0,  ry + 5.0 + idx * 0.8, apex_z),
                (hx + 32.0 * span, ry + 2.0 + kink * 35.0, apex_z * sh_fac),
                (hx + 52.0 * span, ry - 4.0 + kink * 48.0, tip_z),
            ]
            # 6.3 mm OD round mild steel bar (radius 3.15 mm)
            self._make_tube_curve(
                f"SteelRibRod_{idx}", pts, radius=3.15, mat=self.mats["rib_steel"], res=20, bevel_res=8
            )
            # Small welded/pinned tip cap
            self._make_cyl(
                f"SteelRibTip_{idx}", 3.3, 4.0, pts[-1], self.mats["rib_steel"], segs=12
            )

        # Real W15 TPU takeover clamp shoe + split PETG saddle collar on Rib 1 (R4)
        shoe_stl = resolve_cad("cad/ribcage/stl/clamp_shoe_TPU.stl")
        if shoe_stl:
            self._make_cyl("R4_SaddleCollar", 5.8, 12.0, (hx - 6.0, hy + 25.0, 53.5), self.mats["matte_black"], rot=(0, math.pi * 0.5, 0), segs=16)
            self._place_stl("W15_ClampShoeTPU", shoe_stl, (hx - 12.0, hy + 19.0, 47.5), mat=self.mats["tpu_bellows"])
            self._record_cad("W15 Takeover Clamp Shoe (TPU)", shoe_stl, 1)

        # Empty planned rib mount holes (above heart, pointed to by Ø4.0 x2 ->)
        for idx, (ex, ey) in enumerate(((hx - 54.0, hy + 72.0), (hx - 40.0, hy + 72.0))):
            self._make_cyl(f"EmptyRibHole_{idx}", 2.2, 6.0, (ex, ey, 3.0), self.mats["inlet_void"], segs=12)

        self._record_standin(
            "Bent 6.3 mm mild steel rod ribs (RM-1)",
            "Hammered heat-blued 6.3 mm mild steel rods on W15 active rib planes Y=[+46,+20,-6,-32], clearing W8 heart by 5-7 mm",
        )

    # ------------------------------------------------------------------
    # 4. REAL W8 Lungs + REAL W9 Bellows (recessed behind CP-2) + Torn Trachea
    # ------------------------------------------------------------------
    def build_lungs_and_airway(self):
        # REAL W8 BIG LUNG (NIH 3DPX-023883) at (710, 170) Y-up, rotated -10 deg
        lbx, lby = FEATURES["lung_big"]
        lung_big_stl = resolve_cad("cad/organs/stl/lungs/lung_R_big_master_solid.stl")
        lung_big_collar = resolve_cad("cad/organs/stl/lungs/lung_R_big_clamp_collar.stl")
        if lung_big_stl:
            self._place_stl(
                "W8_LungBig_CAD", lung_big_stl, (lbx, lby, 6.0),
                rot=(0.0, 0.0, math.radians(-10.0)), mat=self.mats["lung_flesh"], smooth=True,
            )
            self._record_cad("W8 Anatomical Big Lung Master (NIH 3DPX-023883)", lung_big_stl, 1)
        if lung_big_collar:
            self._place_stl(
                "W8_LungBig_Collar", lung_big_collar, (lbx, lby, 2.0),
                rot=(0.0, 0.0, math.radians(-10.0)), mat=self.mats["matte_black"],
            )
            self._record_cad("W8 Big Lung Clamp Collar", lung_big_collar, 1)

        # REAL W8 SMALL LUNG (NIH 3DPX-023883) at (400, 140) Y-up, lying nearly sideways (~78 deg)
        lsx, lsy = FEATURES["lung_small"]
        lung_small_stl = resolve_cad("cad/organs/stl/lungs/lung_L_small_master_solid.stl")
        lung_small_collar = resolve_cad("cad/organs/stl/lungs/lung_L_small_clamp_collar.stl")
        if lung_small_stl:
            self._place_stl(
                "W8_LungSmall_CAD", lung_small_stl, (lsx, lsy, 6.0),
                rot=(0.0, 0.0, math.radians(78.0)), mat=self.mats["lung_flesh"], smooth=True,
            )
            self._record_cad("W8 Anatomical Small Lung Master (NIH 3DPX-023883)", lung_small_stl, 1)
        if lung_small_collar:
            self._place_stl(
                "W8_LungSmall_Collar", lung_small_collar, (lsx, lsy, 2.0),
                rot=(0.0, 0.0, math.radians(78.0)), mat=self.mats["matte_black"],
            )
            self._record_cad("W8 Small Lung Clamp Collar", lung_small_collar, 1)

        # REAL W9 LUNG BELLOWS & CRANK DRIVE (recessed behind dark steel cutaway plate CP-2!)
        bx, by = FEATURES["bellows"]          # (554, 330)
        cx, cy = FEATURES["bellows_crank"]    # (430, 330)
        px, py = FEATURES["bellows_pinion"]   # (384.85, 330)
        rx, ry = FEATURES["bellows_rocker"]   # (492, 400)

        a01 = resolve_cad("cad/pneumatics/stl/lung_drive/A01_lung_bellows_tpu.stl")
        a02 = resolve_cad("cad/pneumatics/stl/lung_drive/A02_bellows_base_frame_petg.stl")
        a03 = resolve_cad("cad/pneumatics/stl/lung_drive/A03_bellows_moving_platen_petg.stl")
        a04 = resolve_cad("cad/pneumatics/stl/lung_drive/A04_crank_drive_gear_m2_30t_petg.stl")
        a05 = resolve_cad("cad/pneumatics/stl/lung_drive/A05_motor_pinion_m2_15t_petg.stl")
        a06 = resolve_cad("cad/pneumatics/stl/lung_drive/A06_walking_beam_rocker_petg.stl")
        a08 = resolve_cad("cad/pneumatics/stl/lung_drive/A08_airway_y_manifold_petg.stl")

        if a01:
            # A01 bellows: local Z=0..108 is compression axis -> rotate -90 deg X so it compresses along Y!
            self._place_stl(
                "W9_BellowsTPU", a01, (bx, by - 52.0, 15.0),
                rot=(-math.pi * 0.5, 0.0, 0.0), mat=self.mats["tpu_bellows"], smooth=True,
            )
            self._record_cad("W9 Lung Bellows TPU (A01, recessed behind CP-2)", a01, 1)
        if a02:
            self._place_stl("W9_BellowsBaseFrame", a02, (bx, by - 55.0, 2.0), mat=self.mats["dark_plate"])
            self._record_cad("W9 Bellows Base Frame (A02)", a02, 1)
        if a03:
            self._place_stl("W9_BellowsMovingPlaten", a03, (bx, by + 48.0, 2.0), mat=self.mats["gear_mid"])
            self._record_cad("W9 Bellows Moving Platen (A03)", a03, 1)
        if a04:
            self._place_stl("W9_CrankDriveGear_30T", a04, (cx, cy, 4.0), mat=self.mats["gear_mid"])
            self._make_socket_bolt("W9_CrankGearBolt", (cx, cy, 25.0), radius=3.0, height=3.2)
            self._record_cad("W9 Bellows Crank Gear m=2.0 Z=30 (A04)", a04, 1)
        if a05:
            self._place_stl("W9_MotorPinion_15T", a05, (px, py, 4.0), mat=self.mats["gear_front"])
            self._make_socket_bolt("W9_PinionBolt", (px, py, 23.0), radius=2.6, height=3.0)
            self._record_cad("W9 Bellows Motor Pinion m=2.0 Z=15 (A05)", a05, 1)
        if a06:
            self._place_stl("W9_WalkingBeamRocker", a06, (rx, ry, 14.0), rot=(0, 0, -0.08), mat=self.mats["gear_front"])
            self._make_socket_bolt("W9_RockerPivotBolt", (rx, ry, 29.0), radius=3.2, height=3.5)
            self._record_cad("W9 Walking Beam Rocker (A06)", a06, 1)
        if a08:
            self._place_stl("W9_AirwayManifold", a08, (bx, by - 95.0, 4.0), mat=self.mats["matte_black"])
            self._record_cad("W9 Airway Y-Manifold (A08)", a08, 1)

        # Steel crank connecting rod visible through CP-2 slot
        self._make_tube_curve(
            "BellowsSteelConrod", [(cx + 14, cy + 16, 25.0), (rx - 56, ry - 4, 24.0)],
            radius=2.6, mat=self.mats["silver_hardware"],
        )
        self._make_tube_curve(
            "BellowsSteelPushrod", [(rx + 56, ry + 4, 24.0), (bx, by + 50, 22.0)],
            radius=2.6, mat=self.mats["silver_hardware"],
        )

        # Ribbed cartilage bronchi + VIOLENTLY TORN TRACHEA (routing cleanly over CP-2 / pipes)
        bronchus_s = [(lsx + 28, lsy + 14, 30), (478, 222, 32), (554, 248, 36)]
        self._make_tube_curve("BronchusSmall", bronchus_s, radius=5.2, mat=self.mats["trachea_cartilage"])
        bronchus_b = [(lbx - 24, lby + 58, 32), (632, 246, 36), (554, 248, 36)]
        self._make_tube_curve("BronchusBig", bronchus_b, radius=5.8, mat=self.mats["trachea_cartilage"])

        tx, ty = FEATURES["trachea_torn_pt"]  # (760, 380)
        trachea_pts = [(554, 248, 37), (628, 294, 39), (698, 342, 38), (tx, ty, 36)]
        self._make_tube_curve("TracheaMain", trachea_pts, radius=6.8, mat=self.mats["trachea_cartilage"])

        ang_tr = math.atan2(ty - 248, tx - 554)
        for k in range(18):
            t = k / 17.0
            rx_t = 554 + (tx - 554) * t
            ry_t = 248 + (ty - 248) * t
            self._make_cyl(
                f"TracheaRing_{k}", 7.9, 2.6, (rx_t, ry_t, 38.0 - abs(t - 0.5) * 3.0),
                self.mats["trachea_cartilage"],
                rot=(0.0, math.pi * 0.5, ang_tr), segs=16,
            )

        # Jagged torn dark lumen (selective dried oxblood)
        self._make_cyl(
            "TracheaTornLumen", 4.8, 3.8, (tx + 2, ty + 1, 36.0),
            self.mats["blood_dried"], rot=(0.0, math.pi * 0.5, ang_tr), segs=12,
        )
        # Upper severed stub hanging from exiled throat
        thx, thy = FEATURES["throat"]
        self._make_tube_curve(
            "TracheaUpperStub", [(thx - 6, thy - 24, 30), (824, 424, 31)],
            radius=6.2, mat=self.mats["throat_dead"],
        )

        self._record_standin(
            "Ribbed cartilage bronchi & torn trachea",
            "Procedural cartilage airway & severed trachea connecting W8 lungs, W9 manifold, and exiled throat",
        )

    # ------------------------------------------------------------------
    # 5. Four Revision-Differentiated Eyes (NO bare square faceplates!)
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

        # Moist veined sclera sphere
        mesh = bpy.data.meshes.new(f"{name}_Sclera")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=22, radius=radius)
        bm.to_mesh(mesh)
        bm.free()
        sclera = bpy.data.objects.new(f"{name}_Sclera", mesh)
        self._assign_mat(sclera, self.mats["eye_sclera"])
        self._set_smooth(sclera, True)
        self._link(sclera, pivot)

        # Recessed deep concave iris disc (authentic acrylic reborn doll-eye parallax!)
        iris_mesh = bpy.data.meshes.new(f"{name}_Iris")
        bm = bmesh.new()
        bmesh.ops.create_cone(
            bm, cap_ends=True, segments=36,
            radius1=radius * 0.52, radius2=radius * 0.48, depth=radius * 0.22,
        )
        bm.to_mesh(iris_mesh)
        bm.free()
        iris = bpy.data.objects.new(f"{name}_Iris", iris_mesh)
        iris.location = (0, 0, radius * 0.86)
        self._assign_mat(iris, iris_mat)
        self._set_smooth(iris, True)
        self._link(iris, pivot)

        # Jet-black pupil deeply inset on iris
        pupil_mesh = bpy.data.meshes.new(f"{name}_Pupil")
        bm = bmesh.new()
        bmesh.ops.create_cone(
            bm, cap_ends=True, segments=32,
            radius1=radius * 0.20, radius2=radius * 0.19, depth=radius * 0.14,
        )
        bm.to_mesh(pupil_mesh)
        bm.free()
        pupil = bpy.data.objects.new(f"{name}_Pupil", pupil_mesh)
        pupil.location = (0, 0, radius * 0.93)
        self._assign_mat(pupil, self.mats["eye_pupil"])
        self._link(pupil, pivot)

        # Realistic protruding acrylic corneal dome (IOR 1.49, crisp specular catchlight)
        cornea_mesh = bpy.data.meshes.new(f"{name}_Cornea")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=radius * 0.58)
        bm.to_mesh(cornea_mesh)
        bm.free()
        cornea = bpy.data.objects.new(f"{name}_Cornea", cornea_mesh)
        cornea.location = (0, 0, radius * 0.74)
        cornea.scale = (1.0, 1.0, 0.84)
        self._assign_mat(cornea, self.mats["eye_cornea"])
        self._set_smooth(cornea, True)
        self._link(cornea, pivot)

        return pivot

    def _build_asymmetric_shutter_wheel(self, cx: float, cy: float, z: float):
        """Asymmetric industrial shutter/baffle wheel for REV4 eye (replaces 5-paddle ninja star per R2 P0-1)."""
        wheel = self._make_cyl(
            "REV4_ShutterWheel", 34.0, 2.8, (cx + 12.0, cy + 4.0, z),
            self.mats["cover_plate"], segs=40,
        )
        # Keep flat-shaded faces on boolean-cut steel disc to avoid shading artifacts
        self._set_smooth(wheel, False)
        # Cut 4 asymmetric inspection slots of varying angular widths & radii
        slots = [
            (0.25, 16.0, 12.0, 20.0),
            (1.65, 22.0, 10.0, 22.0),
            (3.10, 13.0, 15.0, 18.0),
            (4.75, 20.0, 11.0, 21.0),
        ]
        for idx, (ang, w, h, rad) in enumerate(slots):
            sx = cx + 12.0 + rad * math.cos(ang)
            sy = cy + 4.0 + rad * math.sin(ang)
            cutter = self._make_box(
                f"ShutterCut_{idx}", (w, h, 8.0), (sx, sy, z),
                self.mats["inlet_void"], rot=(0, 0, ang), bevel=1.8,
            )
            mod = wheel.modifiers.new(name=f"Slot_{idx}", type="BOOLEAN")
            mod.operation = "DIFFERENCE"
            mod.solver = "FAST"
            mod.object = cutter
            bpy.context.view_layer.objects.active = wheel
            bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(cutter, do_unlink=True)
        self._set_smooth(wheel, False)
        # Center hub + blackened bolt
        self._make_cyl("REV4_ShutterHub", 7.5, 5.5, (cx + 12.0, cy + 4.0, z + 1.2), self.mats["gear_mid"], segs=18)
        self._make_socket_bolt("REV4_ShutterBolt", (cx + 12.0, cy + 4.0, z + 4.5), radius=2.8, height=3.0)

    def build_eyes(self):
        eyes = FEATURES["eyes"]

        # (a) DOMINANT EYE — (370, 470): 24 mm acrylic doll eye; W7 housing BURIED completely under torn silicone flesh collar
        dx, dy = eyes["dominant"]
        dom_housing = resolve_cad("cad/eyes/stl/dominant_housing.stl")
        if dom_housing:
            # Recessed deep behind board/collar so zero square bosses poke through!
            self._place_stl("EyeDom_Housing_CAD", dom_housing, (dx, dy, -26.0), mat=self.mats["matte_black"])
            self._record_cad("W7 Dominant Eye Housing (buried under torn flesh collar)", dom_housing, 1)

        self._build_eyeball("EyeDominant", (dx, dy, 25.0), 15.5, self.mats["iris_dominant"], look_euler=(0.04, -0.05, 0.0))

        # Sculpted torn silicone flesh socket + organic curved crescent eyelids hugging the eyeball tightly
        self._make_organic_blob(
            "EyeDom_TornCollarOuter", (dx, dy, 13.0), (43.0, 35.0, 14.0),
            self.mats["gunky_flesh"], subdiv=4, disp_amp=2.4, disp_freq=0.08,
        )
        # Curved crescent upper & lower eyelids (organic arcs hugging eyeball, not thick sausages!)
        self._make_tube_curve(
            "EyeDom_UpperLid",
            [
                (dx - 21.0, dy + 2.0, 26.0),
                (dx - 11.0, dy + 13.5, 33.5),
                (dx,        dy + 15.8, 35.2),
                (dx + 11.0, dy + 13.5, 33.5),
                (dx + 21.0, dy + 2.0, 26.0),
            ],
            radius=4.6, mat=self.mats["eyelid_flesh"], radii=[0.55, 1.0, 1.15, 1.0, 0.55], res=16,
        )
        self._make_tube_curve(
            "EyeDom_LowerLid",
            [
                (dx - 20.5, dy - 1.5, 25.5),
                (dx - 10.5, dy - 12.2, 32.2),
                (dx,        dy - 14.2, 33.6),
                (dx + 10.5, dy - 12.2, 32.2),
                (dx + 20.5, dy - 1.5, 25.5),
            ],
            radius=3.9, mat=self.mats["eyelid_flesh"], radii=[0.5, 0.95, 1.05, 0.95, 0.5], res=16,
        )
        # Thin translucent amber serous film seeping at lower lid crease
        self._make_organic_blob(
            "EyeDom_SerousSeep", (dx + 10, dy - 17, 21.0), (9.5, 4.5, 1.1),
            self.mats["serous_amber"], subdiv=3, disp_amp=0.25, disp_freq=0.18,
        )

        # (b) REV4 EYE — (795, 280): cloudy eye buried behind CP-3 Ø30 steel aperture + asymmetric shutter wheel!
        rx, ry = eyes["rev4"]
        simple_h = resolve_cad("cad/eyes/stl/simple_housing.stl")
        if simple_h:
            self._place_stl("EyeREV4_Housing_CAD", simple_h, (rx, ry, -22.0), mat=self.mats["matte_black"])
            self._record_cad("W7 REV4 Eye Housing (buried behind CP-3)", simple_h, 1)
        self._build_eyeball("EyeREV4", (rx, ry, 13.5), 13.2, self.mats["iris_rev4"], look_euler=(0.08, -0.14, 0.0))
        self._build_asymmetric_shutter_wheel(rx, ry, 25.0)

        # (c) CROSSED-OUT EYE — (110, 140): 24 mm acrylic eye clearly glimpsed behind X-stapled flesh shroud!
        cx, cy = eyes["crossed"]
        self._make_cyl("EyeCrossed_Cavity", 17.0, 14.0, (cx, cy, 8.0), self.mats["inlet_void"], segs=24)
        # Eyeball aimed visibly off-target and sitting high enough to peek through the stapled X-cut
        self._build_eyeball("EyeCrossed", (cx, cy, 21.5), 14.2, self.mats["iris_crossed"], look_euler=(-0.18, -0.22, 0.0))
        # Continuous organic sculpted fleshy socket (single displaced torus — no flower petals!)
        bpy.ops.mesh.primitive_torus_add(
            major_radius=18.5, minor_radius=11.0,
            major_segments=36, minor_segments=18,
            location=(cx, cy, 20.5),
        )
        shroud = bpy.context.active_object
        shroud.name = "EyeCrossed_FleshSocket"
        shroud.parent = self.root
        bm_s = bmesh.new()
        bm_s.from_mesh(shroud.data)
        for v in bm_s.verts:
            if v.co.z < 0:
                v.co.z *= 0.35
            q = v.co * 0.14
            disp = math.sin(q.x * 1.9 + q.y * 1.3) * math.cos(q.y * 2.1 - q.z * 1.5) * 1.8
            v.co += v.normal * disp
        bm_s.to_mesh(shroud.data)
        bm_s.free()
        self._assign_mat(shroud, self.mats["eyelid_flesh"])
        self._set_smooth(shroud, True)
        # 2 crisp dark X-cuts across the eye aperture + 4 curved thin rusted steel wire staples!
        for ang in (math.pi * 0.25, -math.pi * 0.25):
            self._make_tube_curve(
                f"EyeCrossed_Cut_{ang:.2f}",
                [
                    (cx - 21.0 * math.cos(ang), cy - 21.0 * math.sin(ang), 30.5),
                    (cx, cy, 34.8),
                    (cx + 21.0 * math.cos(ang), cy + 21.0 * math.sin(ang), 30.5),
                ],
                radius=1.05, mat=self.mats["blood_fresh"], res=12,
            )
            for off in (-11.5, 11.5):
                sx = cx + off * math.cos(ang)
                sy = cy + off * math.sin(ang)
                nx, ny = -math.sin(ang), math.cos(ang)
                # Curved U-shaped rusted steel wire staple piercing the flesh on either side of the cut
                self._make_tube_curve(
                    f"EyeWireStaple_{ang:.2f}_{off:.1f}",
                    [
                        (sx - 4.2 * nx, sy - 4.2 * ny, 31.0),
                        (sx - 3.6 * nx, sy - 3.6 * ny, 34.4),
                        (sx + 3.6 * nx, sy + 3.6 * ny, 34.4),
                        (sx + 4.2 * nx, sy + 4.2 * ny, 31.0),
                    ],
                    radius=0.62, mat=self.mats["rusted_staple"], res=8,
                )
                for side in (-4.0, 4.0):
                    px = sx + side * nx
                    py = sy + side * ny
                    self._make_cyl(
                        f"StapleCrust_{ang:.2f}_{off:.1f}_{side:.1f}", 1.5, 0.8,
                        (px, py, 32.2), self.mats["blood_dried"], segs=10,
                    )

        # (d) HIDDEN EYE — tucked directly beneath CP-2's left overhang lip (x=464, y=280) so it truly peeks from shadow!
        hix, hiy = eyes["hidden"]
        hid_h = resolve_cad("cad/eyes/stl/hidden_housing.stl")
        if hid_h:
            self._place_stl("EyeHidden_Housing_CAD", hid_h, (hix + 24.0, hiy, -14.0), mat=self.mats["inlet_void"])
            self._record_cad("W7 Hidden Eye Housing (recessed under CP-2 lip)", hid_h, 1)
        self._build_eyeball("EyeHidden", (hix + 24.0, hiy, 11.0), 11.5, self.mats["iris_hidden"], look_euler=(0.04, -0.24, 0.0))

        self._record_standin(
            "4 Optical Acrylic Eyeballs, torn flesh collars, X-stapled flesh shroud & asymmetric REV4 shutter wheel",
            "Procedural 24 mm acrylic doll-eye optics & dressed sockets (Trapped eye cut per W26 default; zero square faceplates visible)",
        )

    # ------------------------------------------------------------------
    # 6. Pipe Highway (Frosted Lab Glass + Smoked Return) & REAL W11 Fittings
    # ------------------------------------------------------------------
    def build_pipe_highway(self):
        hw = FEATURES["highway"]
        x0, x1 = hw["x0"], hw["x1"]
        ys, yr = hw["supply_y"], hw["return_y"]
        zs, zr = hw["z_supply"], hw["z_return"]
        length = x1 - x0
        xc = (x0 + x1) * 0.5

        # Rigid 12 mm OD supply & return mains segmented at series-detour blocks
        # (02_junction_tee_detour has an internal 5 mm solid septum at x=±2.5 mm, L=62 mm,
        #  so the rigid tube terminates in the ±22 mm sockets rather than passing through the septum!)
        def _build_segmented_main(prefix, y_pos, z_pos, glass_mat, fluid_mat, detour_xs):
            breaks = sorted(detour_xs)
            segs = []
            cur = x0
            for dx in breaks:
                seg_end = dx - 20.0
                if seg_end > cur + 2.0:
                    segs.append((cur, seg_end))
                cur = dx + 20.0
            if x1 > cur + 2.0:
                segs.append((cur, x1))
            for idx, (sx0, sx1) in enumerate(segs):
                seg_len = sx1 - sx0
                seg_xc = 0.5 * (sx0 + sx1)
                self._make_cyl(
                    f"{prefix}_Glass_{idx}", 6.0, seg_len, (seg_xc, y_pos, z_pos),
                    glass_mat, rot=(0, math.pi * 0.5, 0), segs=28,
                )
                self._make_cyl(
                    f"{prefix}_Fluid_{idx}", 4.3, max(1.0, seg_len - 1.0), (seg_xc, y_pos, z_pos),
                    fluid_mat, rot=(0, math.pi * 0.5, 0), segs=24,
                )

        # Supply main has the 2 active series-detour blocks at x=300 & x=520 (docs/INTEGRATION.md:173-193);
        # Return main runs unbroken directly back to the pump (flanges at 430 & 650 are straight-through, no septum break).
        _build_segmented_main("PipeSupply", ys, zs, self.mats["clear_pipe"], self.mats["fluid_artery"], [300.0, 520.0])
        _build_segmented_main("PipeReturn", yr, zr, self.mats["smoked_pipe"], self.mats["fluid_vein"], [])

        # End U-loop at x1
        loop_pts = [(x1, ys, zs), (x1 + 16, (ys + yr) * 0.5, zs), (x1, yr, zr)]
        self._make_tube_curve("PipeEndLoop_Glass", loop_pts, radius=5.6, mat=self.mats["smoked_pipe"])
        self._make_tube_curve("PipeEndLoop_Fluid", loop_pts, radius=3.8, mat=self.mats["fluid_vein"])

        # REAL W11 Dual Pipe Clamps (01_clamp_dual_base + 01_clamp_dual_cap) + blackened socket bolts (RM-5)
        clamp_base = resolve_cad("cad/hydraulics/stl/01_clamp_dual_base.stl")
        clamp_cap = resolve_cad("cad/hydraulics/stl/01_clamp_dual_cap.stl")
        n_clamps = 0
        for idx, cx in enumerate(hw["clamps_x"]):
            yc = (ys + yr) * 0.5
            if clamp_base and clamp_cap:
                self._place_stl(f"W11_ClampBase_{idx}", clamp_base, (cx, yc, zs - 13.7), mat=self.mats["matte_black"])
                self._place_stl(f"W11_ClampCap_{idx}", clamp_cap, (cx, yc, zs), mat=self.mats["matte_black"])
                n_clamps += 1
            else:
                self._make_box(f"FlangeClamp_{idx}", (14.0, 48.0, 18.0), (cx, yc, zr - 2.0), self.mats["matte_black"], bevel=1.2)
            # Blackened M3 socket-head cap screws (NO printed PETG thumbscrews!)
            for by in (ys + 14.0, yc, yr - 14.0):
                self._make_socket_bolt(f"ClampBolt_{idx}_{by:.0f}", (cx, by, zs + 13.8), radius=2.2, height=3.0)
        if n_clamps:
            self._record_cad("W11 Dual Pipe Clamps (01_clamp_dual_base/cap)", clamp_base, n_clamps)

        # REAL W11 Compliant Pulse Chamber near heart feed (07_pulse_housing_petg + 07_pulse_bulb_tpu)
        pcx = hw["pulse_chamber_x"]
        pulse_h = resolve_cad("cad/hydraulics/stl/07_pulse_housing_petg.stl")
        pulse_b = resolve_cad("cad/hydraulics/stl/07_pulse_bulb_tpu.stl")
        if pulse_h and pulse_b:
            self._place_stl("W11_PulseHousing", pulse_h, (pcx, ys, zs - 8.0), mat=self.mats["dark_plate"])
            self._place_stl("W11_PulseBulb", pulse_b, (pcx, ys, zs + 2.0), mat=self.mats["vessel_artery"], smooth=True)
            self._record_cad("W11 Compliant Silicone Pulse Chamber (07_pulse_*)", pulse_b, 1)

        # REAL W11 Junction Tee Blocks + Real Stainless Jubilee Clips (RM-4) + Tarnished Brass Barbs
        tee_detour = resolve_cad("cad/hydraulics/stl/02_junction_tee_detour.stl")
        tee_straight = resolve_cad("cad/hydraulics/stl/02_junction_tee_straight.stl")
        n_tees = 0

        def add_splice(name, sx, sy, sz, target_pts, is_artery=True, use_detour=True, return_pts=None):
            nonlocal n_tees
            stl = tee_detour if (use_detour and tee_detour) else tee_straight
            dir_y = 1.0 if target_pts[1][1] > sy else -1.0
            if stl:
                rot_z = 0.0 if dir_y > 0 else math.pi
                self._place_stl(f"W11_{name}_Tee", stl, (sx, sy, sz - 13.0), rot=(0, 0, rot_z), mat=self.mats["matte_black"])
                n_tees += 1

            v_mat = self.mats["vessel_artery"] if is_artery else self.mats["vessel_vein"]
            v_rad = 3.5 if is_artery else 3.1

            if use_detour:
                # Series-detour block (02_junction_blocks.py:141) has twin side-by-side ports at x = sx - 9.5 and sx + 9.5
                port_a_x = sx - 9.5
                port_b_x = sx + 9.5
                for tag, px in (("A", port_a_x), ("B", port_b_x)):
                    self._make_cyl(f"{name}_{tag}_BrassBarb", 4.4, 10.0, (px, sy + dir_y * 16.0, sz), self.mats["gear_brass"], rot=(math.pi * 0.5, 0, 0), segs=18)
                    self._make_cyl(f"{name}_{tag}_SSJubilee", 5.4, 4.8, (px, sy + dir_y * 20.5, sz), self.mats["silver_hardware"], rot=(math.pi * 0.5, 0, 0), segs=20)
                    self._make_box(f"{name}_{tag}_JubileeScrew", (3.8, 5.5, 3.8), (px + (4.5 if tag == "B" else -4.5), sy + dir_y * 20.5, sz + 2.6), self.mats["silver_hardware"], bevel=0.4)
                # Port A outgoing vessel -> organ; Port B return vessel <- organ
                pts_a = [(port_a_x, sy + dir_y * 18.0, sz)] + list(target_pts[1:])
                self._make_tube_curve(f"{name}_VesselOut", pts_a, radius=v_rad, mat=v_mat)
                if return_pts is not None:
                    pts_b = [(port_b_x, sy + dir_y * 18.0, sz)] + list(return_pts)
                else:
                    mid = target_pts[1]
                    end = target_pts[-1]
                    pts_b = [
                        (port_b_x, sy + dir_y * 18.0, sz),
                        (mid[0] + 18.0, mid[1] - dir_y * 6.0, mid[2]),
                        (end[0] + 14.0, end[1], end[2]),
                    ]
                self._make_tube_curve(f"{name}_VesselRet", pts_b, radius=v_rad * 0.92, mat=v_mat)
            else:
                # Straight tee has single central barb at x = sx
                self._make_cyl(f"{name}_BrassBarb", 5.2, 12.0, (sx, sy + dir_y * 16.0, sz), self.mats["gear_brass"], rot=(math.pi * 0.5, 0, 0), segs=18)
                self._make_cyl(f"{name}_SSJubilee", 6.2, 5.5, (sx, sy + dir_y * 21.0, sz), self.mats["silver_hardware"], rot=(math.pi * 0.5, 0, 0), segs=20)
                self._make_box(f"{name}_JubileeScrew", (4.5, 6.5, 4.5), (sx + 5.5, sy + dir_y * 21.0, sz + 3.0), self.mats["silver_hardware"], bevel=0.4)
                self._make_tube_curve(f"{name}_Vessel", target_pts, radius=v_rad, mat=v_mat)

        hx, hy = FEATURES["heart"]
        lsx, lsy = FEATURES["lung_small"]
        lbx, lby = FEATURES["lung_big"]

        add_splice("Splice_HeartFeed", 132.0, ys, zs, [(132, ys + 18, zs), (146, 295, 25), (hx - 14, hy - 32, 24)], True, False)
        add_splice("Splice_HeartReturn", 186.0, yr, zr, [(186, yr + 18, zr), (198, 285, 22), (hx + 18, hy - 26, 22)], False, False)
        add_splice("Splice_LungSmallA", 300.0, ys, zs, [(300, ys - 18, zs), (332, 192, 26), (lsx - 12, lsy + 18, 24)], True, True)
        add_splice("Splice_LungSmallV", 430.0, yr, zr, [(430, yr - 18, zr), (434, 178, 22), (lsx + 28, lsy + 8, 22)], False, False)
        add_splice("Splice_LungBigA", 520.0, ys, zs, [(520, ys - 18, zs), (590, 215, 26), (lbx - 30, lby + 28, 24)], True, True)
        add_splice("Splice_LungBigV", 650.0, yr, zr, [(650, yr - 18, zr), (662, 175, 22), (lbx - 24, lby - 18, 22)], False, False)
        if n_tees and tee_detour:
            self._record_cad("W11 Series Detour & Straight Junction Tees (02_junction_*)", tee_detour, n_tees)

        # Organic arterial vessel heart -> ratchet -> gear field
        self._make_tube_curve(
            "Artery_HeartToRatchet",
            [(hx + 24, hy - 22, 24), (242, 312, 22), (282, 286, 21), (345, 265, 20)],
            radius=2.5, mat=self.mats["vessel_artery"],
        )

        # THROAT ARTERY BRANCH + REAL W11 CLOSED VALVE at W23 reconciled (715, 320) Y-up
        vx, vy = hw["valve"]
        self._make_cyl(
            "ThroatPipeLower_Glass", 4.8, vy - ys, (vx, (ys + vy) * 0.5, zs),
            self.mats["clear_pipe"], rot=(math.pi * 0.5, 0, 0), segs=20,
        )
        self._make_cyl(
            "ThroatPipeLower_Fluid", 3.2, vy - ys - 2.0, (vx, (ys + vy) * 0.5, zs),
            self.mats["fluid_artery"], rot=(math.pi * 0.5, 0, 0), segs=18,
        )
        # Dry/empty frosted clear tube exiting straight +Y off the W11 valve outlet barb
        # (W11_ValveBody is rotated +90 deg Z so its +X outlet barb points along +Y from vy+14 to vy+28)
        thx, thy = FEATURES["throat"]
        self._make_cyl(
            "ThroatValveOutlet_SSJubilee", 5.4, 4.8, (vx, vy + 24.0, zs),
            self.mats["silver_hardware"], rot=(math.pi * 0.5, 0, 0), segs=20,
        )
        self._make_tube_curve(
            "ThroatPipeDryUpper",
            [(vx, vy + 24.0, zs), (vx, vy + 46.0, zs), (vx + 56.0, 392.0, 23.0), (thx - 16.0, thy - 16.0, 22.0)],
            radius=3.5, mat=self.mats["clear_pipe"],
        )

        # Load REAL W11 Valve Assembly (03_valve_body + bonnet + stem + handwheel)
        v_body = resolve_cad("cad/hydraulics/stl/03_valve_body.stl")
        v_bonnet = resolve_cad("cad/hydraulics/stl/03_valve_bonnet.stl")
        v_wheel = resolve_cad("cad/hydraulics/stl/03_valve_handwheel.stl")
        if v_body and v_bonnet and v_wheel:
            self._place_stl("W11_ValveBody", v_body, (vx, vy, zs - 8.5), rot=(0, 0, math.pi * 0.5), mat=self.mats["dark_plate"])
            self._place_stl("W11_ValveBonnet", v_bonnet, (vx, vy, zs + 6.0), mat=self.mats["gear_brass"])
            self._place_stl("W11_ValveHandwheel", v_wheel, (vx, vy, zs + 24.0), mat=self.mats["valve_red"])
            self._make_socket_bolt("W11_ValveStemNut", (vx, vy, zs + 31.5), radius=2.4, height=2.5)
            self._record_cad("W11 Throat Artery Diaphragm Valve (03_valve_*)", v_body, 3)

        self._record_standin(
            "Frosted sight-glass supply main, smoked return main, organic vessels & stainless jubilee clips",
            "Procedural 12 mm OD frosted/smoked acrylic tubes + silicone vessels + RM-4 stainless clamps fitted into real W11 CAD blocks",
        )

    # ------------------------------------------------------------------
    # 7. Exiled Plated-Shut Throat & REAL W9 Voice Rig on CP-3 (Real Rubber Belt!)
    # ------------------------------------------------------------------
    def build_throat_and_voice(self):
        thx, thy = FEATURES["throat"]  # (855, 470)
        # Under-perfused greyed anatomical throat column
        self._make_organic_blob(
            "ThroatColumn", (thx, thy, 20.0), (21.0, 54.0, 19.0),
            self.mats["throat_dead"], rot=(0.0, 0.0, -0.07),
            subdiv=4, disp_amp=1.8, disp_freq=0.07,
        )
        # 3 bolted blued-steel suppression plates clamping throat shut
        for idx, y_off in enumerate((-26, 0, 26)):
            self._make_box(
                f"ThroatPlate_{idx}", (50.0, 13.0, 4.5),
                (thx, thy + y_off, 38.0), self.mats["rib_steel"],
                rot=(0, 0, -0.07), bevel=0.7,
            )
            for sx in (-19, 19):
                self._make_socket_bolt(f"ThroatBolt_{idx}_{sx}", (thx + sx, thy + y_off, 41.2), radius=2.3, height=3.0)

        # REAL W9 Voice Machinery bolted directly onto CP-3 (OMITTING B01 rounded tray & B05 rigid belt!)
        vx, vy = FEATURES["voice_machine"]  # (862, 345)
        b02 = resolve_cad("cad/pneumatics/stl/throat_voice/B02_voice_mini_bellows_tpu.stl")
        b03 = resolve_cad("cad/pneumatics/stl/throat_voice/B03_voice_reed_box_petg.stl")
        b04 = resolve_cad("cad/pneumatics/stl/throat_voice/B04_voice_pulleys_and_linkage_petg.stl")
        if b02:
            self._place_stl("W9_VoiceMiniBellows", b02, (vx + 4, vy - 18, 22.0), rot=(-math.pi * 0.5, 0, 0), mat=self.mats["tpu_bellows"], smooth=True)
            self._record_cad("W9 Voice Mini-Bellows (B02, bolted direct to CP-3)", b02, 1)
        if b03:
            self._place_stl("W9_VoiceReedBox", b03, (vx - 6, vy - 28, 21.0), mat=self.mats["gear_mid"])
            self._record_cad("W9 Voice Reed Box (B03)", b03, 1)
        if b04:
            self._place_stl("W9_VoicePulleys", b04, (vx - 26, vy - 12, 21.0), mat=self.mats["gear_front"])
            self._record_cad("W9 Voice Pulleys & Linkage (B04)", b04, 1)

        # REAL MATTE-BLACK RUBBER O-RING BELT (RM-2) draped genuinely slack & limp off the voice pulley!
        self._make_tube_curve(
            "RealRubberSlippedBelt",
            [
                (vx - 40, vy + 14, 29.0),
                (vx - 16, vy + 18, 29.0),
                (vx + 6,  vy + 4,  26.0),
                (vx + 10, vy - 22, 23.0),
                (vx - 14, vy - 34, 23.0),
                (vx - 34, vy - 14, 25.0),
            ],
            radius=1.7, mat=self.mats["rubber_belt"], cyclic=True, res=16,
        )

        self._record_standin(
            "Plated-shut throat column & real rubber O-ring slipped belt (RM-2)",
            "Procedural greyed larynx with 3 bolted steel suppression plates + matte black Buna-N O-ring belt draped slack off W9 B04 pulley",
        )

    # ------------------------------------------------------------------
    # 8. REAL W8 Flesh Masters (F1..F4), Restrained Focal Blood (3 zones ONLY),
    #    Amber Serous Seepage & Machine Oil
    # ------------------------------------------------------------------
    def build_flesh_and_blood(self):
        # Load REAL W8 Sculpted Adipose Flesh Masters (F1..F4)
        f1 = resolve_cad("cad/organs/stl/flesh/F1_web_master.stl")
        f2 = resolve_cad("cad/organs/stl/flesh/F2_gearcap_master.stl")
        f3 = resolve_cad("cad/organs/stl/flesh/F3_fatpad_master.stl")
        f4 = resolve_cad("cad/organs/stl/flesh/F4_drape_master.stl")

        # P-a: top-center adipose web around Dominant Eye (370, 470)
        if f1:
            self._place_stl("W8_Flesh_Pa_F1", f1, (382, 502, 4.0), rot=(0, 0, -0.18), mat=self.mats["gunky_flesh"], smooth=True)
            self._record_cad("W8 Adipose Flesh Web Master (F1)", f1, 1)
        # P-b: lower-right gear-cap flesh over gears near big lung (tapped by cam-tapper!)
        if f2:
            self._place_stl("W8_Flesh_Pb_F2", f2, (642, 128, 12.0), rot=(0, 0, 0.35), mat=self.mats["gunky_flesh"], smooth=True)
            self._record_cad("W8 Adipose Gearcap Flesh Master (F2)", f2, 1)
        # P-c: bottom-left fatpad merging with Crossed-Out shroud
        if f3:
            self._place_stl("W8_Flesh_Pc_F3", f3, (128, 86, 4.0), rot=(0, 0, 0.22), mat=self.mats["gunky_flesh"], smooth=True)
            self._record_cad("W8 Adipose Fatpad Flesh Master (F3)", f3, 1)
        # P-d: adipose drape partially SWALLOWING Pipe Highway at x=230-285 (clearing (300,245) junction!)
        if f4:
            self._place_stl("W8_Flesh_Pd_PipeSwallow_F4", f4, (254, 232, 27.0), rot=(0.06, -0.05, 0.48), mat=self.mats["gunky_flesh"], smooth=True)
            self._record_cad("W8 Adipose Drape Master (F4, swallowing Pipe Highway)", f4, 1)

        # Fine curved fascia webs dissolving organically into metal (not straight sticks!)
        fascia_webs = [
            [(224, 345, 16), (248, 322, 19), (272, 304, 17)],
            [(248, 212, 26), (255, 190, 16), (264, 168, 9)],
            [(344, 456, 15), (318, 434, 14), (296, 412, 13)],
            [(660, 145, 18), (686, 162, 20), (706, 174, 18)],
        ]
        for idx, pts in enumerate(fascia_webs):
            self._make_tube_curve(
                f"FasciaStrand_{idx}", pts, radius=1.35, mat=self.mats["gunky_flesh"],
                radii=[1.1, 0.45, 1.0],
            )

        # AMBER-YELLOW SEROUS SEEPAGE (thin translucent golden fluid pools at flesh-metal junctions)
        serous_spots = [
            (655, 114, 21.5, (10.0, 7.5, 1.1)),   # cam-tapper bruise on P-b
            (254, 254, 30.8, (8.5, 5.0, 1.0)),    # P-d swallowing supply pipe
            (184, 314, 9.5,  (12.0, 6.0, 1.0)),   # heart-to-backplate lower junction
            (395, 454, 13.5, (8.5, 5.0, 1.0)),    # dominant eye collar seam
            (126, 114, 13.5, (8.0, 5.0, 1.0)),    # crossed-out shroud lower edge
        ]
        for idx, (sx, sy, sz, sc) in enumerate(serous_spots):
            self._make_organic_blob(
                f"AmberSerous_{idx}", (sx, sy, sz), sc,
                self.mats["serous_amber"], subdiv=3, disp_amp=0.22, disp_freq=0.18,
            )

        # RESTRAINED BLOOD — ONLY 2-3 SURGICAL FOCAL ZONES (dark oxblood, mostly dried; fresh gloss only at jammed teeth + X-slit!)
        for idx, (jx, jy, jr) in enumerate(FEATURES["jammed_gears"]):
            self._make_organic_blob(
                f"JammedFlesh_{idx}", (jx + 5, jy + 3, 21.0), (jr * 0.72, jr * 0.62, 8.5),
                self.mats["gunky_flesh"], subdiv=3, disp_amp=2.0, disp_freq=0.11,
            )
            self._make_organic_blob(
                f"JammedBloodFocal_{idx}", (jx - 3, jy - 4, 22.0), (jr * 0.44, jr * 0.36, 4.8),
                self.mats["blood_fresh"], subdiv=3, disp_amp=1.2, disp_freq=0.12,
            )

        # Minimal dried gravity runs strictly below the 3 focal blood zones (NO frame pools, NO board-wide spatter!)
        drip_sources = [
            (255, 198, 52, 2.4),    # below STATIC_01
            (664, 358, 44, 2.0),    # below STATIC_02
            (110, 122, 42, 2.0),    # below Crossed-Out X-slit
        ]
        for idx, (dx, dy, drop_len, w) in enumerate(drip_sources):
            pts = [
                (dx, dy, 1.5),
                (dx + self.rng.uniform(-2, 2), dy - drop_len * 0.5, 1.2),
                (dx + self.rng.uniform(-3, 3), dy - drop_len, 0.9),
            ]
            self._make_tube_curve(
                f"BloodDriedDrip_{idx}", pts, radius=w,
                mat=self.mats["blood_dried"], radii=[1.1, 0.65, 0.35],
            )

        # Dark machine oil grime streaks below bearings / cover plate seams (B4-oil)
        oil_streaks = [(430, 298, 48), (308, 378, 55), (558, 196, 40), (795, 240, 36)]
        for idx, (ox, oy, olen) in enumerate(oil_streaks):
            pts = [(ox, oy, 1.0), (ox + 1.5, oy - olen * 0.5, 0.9), (ox - 1.0, oy - olen, 0.7)]
            self._make_tube_curve(
                f"MachineOilStreak_{idx}", pts, radius=2.8,
                mat=self.mats["machine_oil"], radii=[1.2, 0.8, 0.4],
            )

        self._record_standin(
            "Fascia strands, 3-zone focal oxblood, amber serous seepage & machine oil",
            "Restrained finishing layer per W26 ART_DIRECTION (~65% less blood; zero frame pools or board-wide spatter)",
        )

    # ------------------------------------------------------------------
    # 9. Tarnished Equipment Tag ("STOP TALKING") & Strictly 4 Clinical Shop Marks
    # ------------------------------------------------------------------
    def _add_text(self, name, body, loc, size, mat, rot=(0, 0, 0), extrude=0.4):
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
        # Small tarnished stamped industrial equipment tag (72 x 20 mm, oil-dulled) near severed throat!
        # Replaces 155 mm bright silver trophy plaque per R2 P0-2 & RM-8
        tx, ty = FEATURES["equipment_tag"]  # (846, 404) Y-up
        tag_rot = -0.045  # subtly crooked industrial rivet job
        self._make_box(
            "StopTalkingTag", (72.0, 20.0, 2.4), (tx, ty, 20.0),
            self.mats["plaque_metal"], rot=(0, 0, tag_rot), bevel=0.5,
        )
        for sx in (-31.0, 31.0):
            rx = tx + sx * math.cos(tag_rot)
            ry = ty + sx * math.sin(tag_rot)
            self._make_cyl(
                f"TagRivet_{sx:.0f}", 1.5, 2.5, (rx, ry, 21.6),
                self.mats["black_oxide_bolt"], segs=10,
            )
        self._add_text(
            "TagText", "STOP TALKING", (tx, ty, 21.4),
            size=6.8, mat=self.mats["engraved_dark"], rot=(0, 0, tag_rot), extrude=0.18,
        )

        # STRICTLY 4 CLINICAL SHOP MARKS ONLY (per docs/ART_DIRECTION.md & docs/LAYOUT.md)
        hx, hy = FEATURES["heart"]
        vx, vy = FEATURES["highway"]["valve"]
        # 1. V1 on bent steel heart rib spine strut
        self._add_text("Marker_V1", "V1", (hx - 54.0, hy + 6.0, 21.4), 8.2, self.mats["marker_white"], rot=(0, 0, 0.03), extrude=0.15)
        # 2. Ø4.0 x2 -> pointing to empty planned rib mount
        self._add_text("Marker_Drill", "Ø4.0 x2 ->", (hx - 82.0, hy + 72.0, 3.0), 6.2, self.mats["marker_white"], rot=(0, 0, 0.02), extrude=0.15)
        # 3. REV 4 on CP-3 steel aperture near cloudy eye
        self._add_text("Marker_REV4", "REV 4", (768.0, 246.0, 21.3), 7.4, self.mats["marker_white"], rot=(0, 0, -0.03), extrude=0.15)
        # 4. CLOSED beside throat artery valve
        self._add_text("Marker_CLOSED", "CLOSED", (vx, vy + 28.0, 21.5), 6.4, self.mats["marker_white"], rot=(0, 0, 0.01), extrude=0.15)

        self._record_standin(
            "Tarnished STOP TALKING equipment tag (RM-8) & 4 clinical shop marks",
            "72 x 20 mm oil-dulled stamped tag near severed throat + 4 clinical marks only (V1, Ø4.0 x2 ->, REV 4, CLOSED)",
        )

    # ------------------------------------------------------------------
    # 10. Moody Gallery Warm-Cool Lighting Rig & Cycles Configuration
    # ------------------------------------------------------------------
    def build_lighting(self, mode: str = "gallery"):
        for obj in list(bpy.data.objects):
            if obj.type == "LIGHT" and obj not in self.inlet_lights:
                bpy.data.objects.remove(obj, do_unlink=True)

        world = bpy.context.scene.world
        if world is None:
            world = bpy.data.worlds.new("DarkGalleryWorld")
            bpy.context.scene.world = world
        world.use_nodes = True
        bg = world.node_tree.nodes.get("Background")
        if bg:
            if mode == "inlets_red":
                bg.inputs["Color"].default_value = (0.0015, 0.002, 0.0035, 1.0)
                bg.inputs["Strength"].default_value = 0.035
            elif mode == "diagram":
                bg.inputs["Color"].default_value = (0.04, 0.04, 0.045, 1.0)
                bg.inputs["Strength"].default_value = 0.72
            else:
                bg.inputs["Color"].default_value = (0.002, 0.003, 0.005, 1.0)
                bg.inputs["Strength"].default_value = 0.055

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

        def add_spot(name, loc, target, energy, color, spot_deg=46.0, blend=0.58, radius=0.11):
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
            add_area("DiagKey", (0.0, -1.6, 1.55), (0.0, 0.0, WALL_Z_CENTER), 175.0, (1.0, 0.98, 0.96), 1.5, 1.1)
            add_area("DiagRake", (-0.8, -0.9, 2.0), (0.0, 0.0, WALL_Z_CENTER), 65.0, (0.98, 0.95, 0.92), 0.6, 0.6)
            for lobj in self.inlet_lights:
                lobj.data.energy = 0.0
            return

        # Warm raking museum track spotlight from upper-left (carves 90 mm depth shadows & SSS)
        key_energy = 130.0 if mode == "gallery" else 22.0
        add_spot(
            "GalleryWarmKey", (-0.56, -0.92, 2.38), (0.01, 0.0, WALL_Z_CENTER - 0.02),
            key_energy, (1.0, 0.86, 0.70), spot_deg=48.0, blend=0.64, radius=0.11,
        )
        # Cool slate-blue dim room ambient fill from right/below (warm-cool gallery tension)
        fill_energy = 11.0 if mode == "gallery" else 3.0
        add_area(
            "DimRoomCoolFill", (0.95, -1.30, 1.02), (-0.06, 0.0, WALL_Z_CENTER),
            fill_energy, (0.46, 0.64, 1.0), 0.95, 0.70,
        )
        # Tight grazing specular kicker from upper-right (catches hammered steel ribs, jubilee clips, acrylic corneas)
        rim_energy = 28.0 if mode == "gallery" else 7.0
        add_spot(
            "MetallicSpecKicker", (0.76, -0.56, 2.12), (0.08, 0.0, WALL_Z_CENTER),
            rim_energy, (0.92, 0.94, 1.0), spot_deg=50.0, blend=0.58, radius=0.07,
        )

        # Optional dim red accent LEDs in 3 dark inlets (hidden eye, throat, top-center)
        inlet_power = 2.8 if mode == "inlets_red" else 0.0
        for lobj in self.inlet_lights:
            lobj.data.energy = inlet_power

    def build_all(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.mats = build_all_materials()

        # Root transform: board mm (Y-up) -> wall-mounted world meters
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
        scene.view_settings.exposure = -0.05
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_depth = "8"

        return self.audit
