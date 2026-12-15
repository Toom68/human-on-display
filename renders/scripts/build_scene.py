"""Real-CAD + Art-Direction v2 3D scene builder for HUMAN ON DISPLAY (Worker W18b).

Loads verified production CAD STLs across all subsystems:
- W8 real organ masters (heart, big lung, small lung, lung clamp collars, F1..F4 flesh masters)
- W15 real ribcage CAD (backplate, rocker_B, comb_R5_R7, clamp_shoe_TPU) + real bent hammered/blued steel ribs
- W5 real 3-plane gear field (canonical Y-down -> Y-up, zero floating orphan gears) + mechanisms
- W6 real structure layer plate tiles
- W7 real eye housings (100% buried under flesh collars / CP-3 steel aperture / CP-2 shadow cavity)
- W9 real lung bellows & crank drive (A01..A06, recessed behind CP-2) + voice rig (B02..B04, B06; no B01/B05)
- W11 real hydraulics fittings (dual clamps, junction tees, pulse chamber, return bend, diaphragm valve)

Applies docs/ART_DIRECTION.md & docs/REAL_MATERIALS.md directives throughout.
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
    DELETED_ORPHAN_GEARS,
    FEATURES,
    FRAME_DEPTH,
    FRAME_W,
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
            "version": "v2 (W18b / R2 Art Direction)",
            "real_cad_loaded": [],
            "procedural_standins": [],
        }

    def _record_cad(self, label: str, path: Path, count: int = 1):
        self.audit["real_cad_loaded"].append(
            {"label": label, "path": str(path.relative_to(REPO_ROOT)) if path.is_relative_to(REPO_ROOT) else str(path), "count": count}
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
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect="EDGES")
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
            bm, cap_ends=True, cap_tris=False, segments=segs,
            radius1=radius, radius2=radius, depth=depth,
        )
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        obj.location = loc
        obj.rotation_euler = rot
        self._assign_mat(obj, mat)
        self._set_smooth(obj, True)
        return self._link(obj, self.root)

    def _make_socket_bolt(self, name: str, bx: float, by: float, bz: float, radius: float = 2.6, height: float = 3.2, with_rust: bool = True):
        """Real blackened DIN 912 socket-head cap screw + optional dry rust scale washer ring."""
        self._make_cyl(f"{name}_head", radius, height, (bx, by, bz + height * 0.5), self.mats["blackened_bolt"], segs=12)
        self._make_cyl(f"{name}_hex", radius * 0.52, 0.8, (bx, by, bz + height + 0.1), self.mats["inlet_void"], segs=6)
        if with_rust:
            self._make_cyl(f"{name}_rust", radius * 1.48, 0.45, (bx, by, bz + 0.2), self.mats["rust_scale"], segs=12)

    def _make_tube_curve(
        self,
        name: str,
        points: list[tuple[float, float, float]],
        radius: float,
        mat: bpy.types.Material,
        radii: list[float] | None = None,
        res: int = 14,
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
        disp_amp: float = 2.2,
        disp_freq: float = 0.065,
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

    def _make_plate_with_cutout(
        self,
        name: str,
        outer_2d: list[tuple[float, float]],
        hole_2d: list[tuple[float, float]],
        z_bottom: float,
        thickness: float,
        mat: bpy.types.Material,
        bolt_xy: list[tuple[float, float]] | None = None,
        standoff_h: float = 0.0,
    ) -> bpy.types.Object:
        """Build a real 1.6mm sheet-metal cover plate with a clean geometric inspection cutout."""
        mesh = bpy.data.meshes.new(name)
        bm = bmesh.new()
        n_out = len(outer_2d)
        n_hole = len(hole_2d)

        # Resample outer and hole to equal vertex counts so bridge_loops makes a clean quad ring!
        def resample_loop(pts: list[tuple[float, float]], target_n: int) -> list[tuple[float, float]]:
            # Perimeter-parameterized resampling
            segs = []
            total = 0.0
            for i in range(len(pts)):
                a = pts[i]
                b = pts[(i + 1) % len(pts)]
                L = math.hypot(b[0] - a[0], b[1] - a[1])
                segs.append((a, b, L))
                total += L
            out = []
            for k in range(target_n):
                d = (k / target_n) * total
                acc = 0.0
                for a, b, L in segs:
                    if acc + L >= d or L < 1e-6:
                        t = 0.0 if L < 1e-6 else (d - acc) / L
                        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
                        break
                    acc += L
            return out

        m_n = max(n_out, n_hole, 36)
        o_pts = resample_loop(outer_2d, m_n)
        h_pts = resample_loop(hole_2d, m_n)

        # Align start vertex of hole to closest vertex of outer so bridge_loops never twists
        best_shift = 0
        best_d2 = 1e18
        for sh in range(m_n):
            d2 = (o_pts[0][0] - h_pts[sh][0]) ** 2 + (o_pts[0][1] - h_pts[sh][1]) ** 2
            if d2 < best_d2:
                best_d2 = d2
                best_shift = sh
        h_pts = h_pts[best_shift:] + h_pts[:best_shift]

        v_out = [bm.verts.new((x, y, z_bottom)) for x, y in o_pts]
        v_hol = [bm.verts.new((x, y, z_bottom)) for x, y in h_pts]
        bm.verts.ensure_lookup_table()
        for i in range(m_n):
            ni = (i + 1) % m_n
            bm.faces.new((v_out[i], v_out[ni], v_hol[ni], v_hol[i]))

        # Extrude upward by sheet-metal thickness
        ret = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
        ext_verts = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, verts=ext_verts, vec=Vector((0.0, 0.0, thickness)))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(mesh)
        bm.free()

        obj = bpy.data.objects.new(name, mesh)
        self._assign_mat(obj, mat)
        self._link(obj, self.root)

        if bolt_xy:
            for i, (bx, by) in enumerate(bolt_xy):
                self._make_socket_bolt(f"{name}_bolt_{i}", bx, by, z_bottom + thickness, radius=2.7, height=3.0)
                if standoff_h > 0:
                    self._make_cyl(
                        f"{name}_standoff_{i}", 3.6, standoff_h,
                        (bx, by, z_bottom - standoff_h * 0.5), self.mats["matte_black"], segs=12,
                    )
        return obj

    # ------------------------------------------------------------------
    # 1. Room, Continuous Matte-Black Shadow-Box Frame, Industrial Board & Cover Plates
    # ------------------------------------------------------------------
    def build_room_and_frame(self):
        # Dark gallery plaster wall behind artwork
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

        # Solid dark oiled industrial backing board (NO 1970s brown wood slats!)
        self._make_box(
            "MainChassisBoard",
            (BOARD_W, BOARD_H, BOARD_THICK),
            (BOARD_W * 0.5, BOARD_H * 0.5, -BOARD_THICK * 0.5),
            self.mats["wood_board"],
            bevel=0.4,
        )
        # Subtle recessed industrial panel seam grooves (3 asymmetric dark machine chassis panels)
        for sx in (310.0, 640.0):
            self._make_box(
                f"ChassisSeamV_{sx:.0f}", (1.8, BOARD_H - 12, 1.2),
                (sx, BOARD_H * 0.5, 0.2), self.mats["inlet_void"],
            )
        self._make_box(
            "ChassisSeamH", (BOARD_W - 12, 1.8, 1.2),
            (BOARD_W * 0.5, 310.0, 0.2), self.mats["inlet_void"],
        )

        # Continuous matte-black shadow-box frame perimeter (seamless black alu angle / bookcloth wrap!)
        # Single continuous deep perimeter from z = -45mm (wall) to z = +36mm (front lip) = 81mm + board
        fw = FRAME_W
        z_back = -45.0
        z_front = 36.0
        box_d = z_front - z_back
        box_zc = (z_back + z_front) * 0.5

        self._make_box(
            "ShadowBoxTop", (BOARD_W + 2 * fw, fw, box_d),
            (BOARD_W * 0.5, BOARD_H + fw * 0.5 - 3.0, box_zc),
            self.mats["frame_matte_black"], bevel=1.4,
        )
        self._make_box(
            "ShadowBoxBot", (BOARD_W + 2 * fw, fw, box_d),
            (BOARD_W * 0.5, -fw * 0.5 + 3.0, box_zc),
            self.mats["frame_matte_black"], bevel=1.4,
        )
        self._make_box(
            "ShadowBoxLeft", (fw, BOARD_H + 6.0, box_d),
            (-fw * 0.5 + 3.0, BOARD_H * 0.5, box_zc),
            self.mats["frame_matte_black"], bevel=1.4,
        )
        self._make_box(
            "ShadowBoxRight", (fw, BOARD_H + 6.0, box_d),
            (BOARD_W + fw * 0.5 - 3.0, BOARD_H * 0.5, box_zc),
            self.mats["frame_matte_black"], bevel=1.4,
        )

        # Real W6 Structure Layer Plate tiles (recessed dark sub-plates anchoring gear clusters)
        w6_tiles = [
            ("cad/structure/02_layer_plates/plate1_r1_c1.stl", (160.0, 170.0, -10.5)),
            ("cad/structure/02_layer_plates/plate1_r1_c3.stl", (465.0, 210.0, -10.5)),
            ("cad/structure/02_layer_plates/plate1_r2_c4.stl", (610.0, 310.0, -10.5)),
        ]
        for rel, pos in w6_tiles:
            p = resolve_cad(rel)
            if p:
                self._place_stl(p.stem, p, pos, mat=self.mats["dark_plate"])
                self._record_cad(f"W6 Structure Layer Plate ({p.name})", p, 1)

        # 3 Real Weathered Sheet-Metal Cover Plates (CP-1, CP-2, CP-3) per docs/LAYOUT.md & REAL_MATERIALS.md
        # CP-1: (60..175, 180..330) Y-up — irregular notched L-plate with rough Ø55mm inspection cutout
        # half-burying STATIC_08 (120, 240) and framing Crossed-Out shroud!
        cp1_outer = [(60, 180), (172, 184), (176, 260), (145, 268), (142, 328), (62, 330)]
        cp1_hole = [
            (118 + (27.5 + 2.2 * math.sin(k * 1.9)) * math.cos(2 * math.pi * k / 24),
             238 + (26.5 + 2.0 * math.cos(k * 2.3)) * math.sin(2 * math.pi * k / 24))
            for k in range(24)
        ]
        self._make_plate_with_cutout(
            "CoverPlate_CP1", cp1_outer, cp1_hole, z_bottom=16.5, thickness=1.6,
            mat=self.mats["sheet_metal_plate"],
            bolt_xy=[(72, 192), (160, 195), (132, 316), (72, 318)],
            standoff_h=16.5,
        )

        # CP-2: (465..635, 195..415) Y-up — stepped cutaway shroud on P2 standoffs (z=35.5)
        # RECESSES W9 bellows at (554, 330), casts shadow lip over Hidden Eye (440, 280),
        # and SWALLOWS the bare Pipe Highway at x=550..620 (notched clear of (520,245) tee)!
        cp2_outer = [
            (545, 195), (635, 196), (634, 412), (466, 415), (465, 262), (542, 258),
        ]
        # Ragged vertical inspection slot (~76 x 106 mm) exposing black pleated W9 bellows + crank rod
        cp2_hole = [
            (518, 280), (556, 276), (594, 282), (598, 332), (592, 384), (552, 388), (514, 382), (512, 330),
        ]
        self._make_plate_with_cutout(
            "CoverPlate_CP2", cp2_outer, cp2_hole, z_bottom=35.5, thickness=1.6,
            mat=self.mats["sheet_metal_plate"],
            bolt_xy=[(478, 402), (622, 400), (622, 208), (556, 208), (478, 274)],
            standoff_h=35.5,
        )
        # Deep shadow lip baffle behind CP-2 left edge framing Hidden Eye (440, 280)
        self._make_box(
            "CP2_HiddenEyeBaffle", (28.0, 92.0, 1.8), (458.0, 284.0, 31.0),
            self.mats["sheet_metal_plate"], rot=(0.0, -0.22, 0.04), bevel=0.3,
        )

        # CP-3: (745..895, 225..365) Y-up — oxidised steel aperture plate with bevelled Ø30mm cutout at REV4 (795, 280)
        # Buries REV4 square bezel + provides direct steel backing for W9 voice machine (872, 350)!
        cp3_outer = [(745, 228), (894, 225), (895, 368), (748, 364)]
        cp3_hole = [
            (795.0 + 16.5 * math.cos(2 * math.pi * k / 28),
             280.0 + 16.5 * math.sin(2 * math.pi * k / 28))
            for k in range(28)
        ]
        self._make_plate_with_cutout(
            "CoverPlate_CP3", cp3_outer, cp3_hole, z_bottom=21.5, thickness=1.6,
            mat=self.mats["sheet_metal_plate"],
            bolt_xy=[(758, 240), (882, 238), (882, 354), (758, 352)],
            standoff_h=21.5,
        )

        # CP-1 lower pipe-bridge apron (W29 Dive-Behind #1: X=76..146, bridges above clamp cap/bolts at z=43.8)
        self._make_box(
            "CoverPlate_CP1_PipeBridge", (70.0, 62.0, 1.8), (111.0, 234.0, 43.8),
            self.mats["sheet_metal_plate"], rot=(0.0, 0.0, -0.02), bevel=0.3,
        )
        for bx, by in [(83, 209), (139, 211), (83, 258), (139, 256)]:
            self._make_socket_bolt(f"CP1BridgeBolt_{bx}_{by}", bx, by, 44.8, radius=2.3, height=2.6)

        # CP-3 lower pipe-cuff strap (W29 Dive-Behind #4: X=780..842, bridges above clamp cap/bolts at z=43.8)
        self._make_box(
            "CoverPlate_CP3_PipeCuff", (62.0, 64.0, 1.8), (811.0, 231.0, 43.8),
            self.mats["sheet_metal_plate"], rot=(0.0, 0.0, 0.025), bevel=0.3,
        )
        for bx, by in [(787, 206), (835, 208), (788, 256), (834, 254)]:
            self._make_socket_bolt(f"CP3CuffBolt_{bx}_{by}", bx, by, 44.8, radius=2.3, height=2.6)

        # 3 Dark Inlet shadow cavities + internal dim-red accent lights (toggled for Lighting Study)
        for inlet in FEATURES["dark_inlets"]:
            ix, iy, ir = inlet["x"], inlet["y"], inlet["r"]
            if inlet["name"] == "top_center_inlet":
                ix, iy, ir = 508.0, 444.0, 22.0
            self._make_cyl(
                f"InletVoid_{inlet['name']}", ir, 0.8, (ix, iy, 0.2),
                self.mats["inlet_void"], segs=32,
            )
            ldata = bpy.data.lights.new(name=f"InletRed_{inlet['name']}", type="POINT")
            ldata.color = (1.0, 0.04, 0.02)
            ldata.energy = 0.0
            ldata.shadow_soft_size = 0.032
            lobj = bpy.data.objects.new(name=f"InletRed_{inlet['name']}", object_data=ldata)
            lobj.location = board_to_world(ix, iy, 9.0)
            self._link(lobj)
            self.inlet_lights.append(lobj)

        self._record_standin(
            "Continuous matte-black shadow-box frame, dark industrial chassis backing & CP-1..3 sheet-metal cover plates",
            "Matches docs/ART_DIRECTION.md & docs/REAL_MATERIALS.md (0.95-1.6mm oxidised steel plates with inspection cutouts)",
        )

    # ------------------------------------------------------------------
    # 2. Real CAD Gear Field (W5 Canonical Y-down -> Y-up, Zero Floating Orphans)
    # ------------------------------------------------------------------
    def _build_asymmetric_shutter_wheel(self, rx: float, ry: float, rz: float):
        """Asymmetric industrial slotted steel shutter wheel replacing W5's 5-paddle ninja star (R2 P0-1)."""
        mesh = bpy.data.meshes.new("REV4_AsymmetricShutterWheel")
        bm = bmesh.new()
        r_in = 8.0
        r_out = 33.5
        thick = 2.4
        n_seg = 72
        # 4 asymmetric solid vanes separated by varying aperture slots (18, 44, 24, 56 deg)
        # Solid angular spans (degrees):
        solid_spans = [(0, 42), (60, 128), (172, 224), (248, 304)]

        def in_solid(deg):
            d = deg % 360.0
            return any(a <= d <= b for a, b in solid_spans)

        # Continuous thin outer bezel ring + inner hub + asymmetric solid shutter sectors
        for i in range(n_seg):
            a0 = 2.0 * math.pi * i / n_seg
            a1 = 2.0 * math.pi * (i + 1) / n_seg
            mid_deg = (i + 0.5) * 360.0 / n_seg

            # Outer structural rim (always present, 3.2mm wide)
            r_rim_in = r_out - 3.4
            v0 = bm.verts.new((r_rim_in * math.cos(a0), r_rim_in * math.sin(a0), 0.0))
            v1 = bm.verts.new((r_out * math.cos(a0), r_out * math.sin(a0), 0.0))
            v2 = bm.verts.new((r_out * math.cos(a1), r_out * math.sin(a1), 0.0))
            v3 = bm.verts.new((r_rim_in * math.cos(a1), r_rim_in * math.sin(a1), 0.0))
            bm.faces.new((v0, v1, v2, v3))

            # Asymmetric shutter vane sectors (intermittently blinding REV4!)
            if in_solid(mid_deg):
                u0 = bm.verts.new((r_in * math.cos(a0), r_in * math.sin(a0), 0.0))
                u1 = bm.verts.new((r_rim_in * math.cos(a0), r_rim_in * math.sin(a0), 0.0))
                u2 = bm.verts.new((r_rim_in * math.cos(a1), r_rim_in * math.sin(a1), 0.0))
                u3 = bm.verts.new((r_in * math.cos(a1), r_in * math.sin(a1), 0.0))
                bm.faces.new((u0, u1, u2, u3))

        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.05)
        ret = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
        ext_v = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]
        bmesh.ops.translate(bm, verts=ext_v, vec=Vector((0.0, 0.0, thick)))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(mesh)
        bm.free()

        obj = bpy.data.objects.new("REV4_AsymmetricShutterWheel", mesh)
        # Offset hub slightly so one wide aperture frames the cloudy REV4 iris cleanly!
        obj.location = (rx + 18.0, ry + 6.0, rz)
        obj.rotation_euler = (0.0, 0.0, 0.35)
        self._assign_mat(obj, self.mats["sheet_metal_plate"])
        self._link(obj, self.root)
        self._make_socket_bolt("REV4_ShutterHubBolt", rx + 18.0, ry + 6.0, rz + thick, radius=3.0, height=3.2)

    def build_gear_field(self):
        layout_path = REPO_ROOT / "cad/gears/layout/gear_layout.json"
        with open(layout_path) as f:
            data = json.load(f)

        planes = data["planes"]
        stl_dir = REPO_ROOT / "cad/gears/stl"
        gears = data["gears"]
        is_y_down = data.get("board_mm", {}).get("coord_sys") == "Y-down"
        loaded = 0

        for idx, g in enumerate(gears):
            gid = g["id"]
            # Delete floating orphan static gears per ART_DIRECTION.md & LAYOUT.md
            if gid in DELETED_ORPHAN_GEARS:
                continue

            gx, gy = float(g["x"]), float(g["y"])
            if is_y_down:
                gx, gy = svg_to_board(gx, gy)

            # Replace 5-paddle ninja star with asymmetric slotted steel shutter wheel (R2 P0-1)
            if g["gear_type"] == "occluder":
                self._build_asymmetric_shutter_wheel(gx, gy, 29.0)
                continue

            fname = gear_signature_to_filename(g)
            fpath = stl_dir / fname
            if not fpath.exists():
                continue

            pinfo = planes[str(g["plane"])]
            z_base = float(pinfo["z_base"])
            gtype = g["gear_type"]

            # Gunmetal-dominant palette (restrained brass only on escapement/worm — NOT steampunk!)
            if gtype in ("escape_wheel", "worm_wheel"):
                mat = self.mats["gear_brass"]
            elif g["role"] == "jammed":
                mat = self.mats["gear_deep"]
            elif g["plane"] == 0:
                mat = self.mats["gear_deep"]
            elif g["plane"] == 1:
                mat = self.mats["gear_mid"]
            else:
                mat = self.mats["gear_front"]

            rot_z = (idx * 0.37) % (2 * math.pi)
            self._place_stl(f"Gear_{gid}", fpath, (gx, gy, z_base), rot=(0, 0, rot_z), mat=mat)
            loaded += 1

            # Blackened socket-head axle bolt + dry rust scale ring
            if g["bore_type"] != "trapped_eye_ring":
                pin_top = z_base + float(g["thickness"])
                self._make_socket_bolt(f"Axle_{gid}", gx, gy, pin_top, radius=2.5, height=2.6, with_rust=(idx % 2 == 0))

        self._record_cad(
            f"W5 Verified 3-Plane Gear Field ({loaded} gears; 4 floating orphans removed, REV4 shutter upgraded)",
            stl_dir,
            loaded,
        )

        # Real CAD Mechanisms from W5 + W29 (converted from canonical Y-down -> Board Y-up)
        mech_files = [
            ("MECH_escapement_anchor", "cad/gears/stl/mech_escapement_anchor.stl", (*svg_to_board(280.0, 279.0), 26.5), (0, 0, 0.12), "gear_brass"),
            ("MECH_cam_lobe", "cad/gears/stl/mech_cam_lobe_2l.stl", (*svg_to_board(663.24, 488.59), 26.5), (0, 0, 0.4), "gear_front"),
            ("MECH_cam_arm", "cad/gears/stl/mech_cam_follower_arm.stl", (*svg_to_board(655.0, 500.0), 26.5), (0, 0, -0.35), "gear_mid"),
            ("MECH_worm_screw", "cad/gears/stl/mech_worm_screw_m2.stl", (*svg_to_board(47.85, 110.0), 14.5), (math.pi * 0.5, 0, 0), "gear_brass"),
            ("MECH_worm_bracket", "cad/gears/stl/mech_worm_bracket.stl", (*svg_to_board(47.85, 110.0), 4.0), (0, 0, 0), "dark_plate"),
            # W29 Compression Pass mechanisms: upper flywheel, inline 4mm needle valve, 3-drum tumbling counter
            ("MECH_flywheel_upper", "cad/gears/stl/mech_flywheel_spoked_d76.stl", (*svg_to_board(544.87, 76.98), 26.5), (0, 0, 0.25), "gear_front"),
            ("MECH_needle_valve_body", "cad/gears/stl/mech_needle_valve_body.stl", (*svg_to_board(312.0, 512.0), 22.0), (0, 0, 0.0), "dark_plate"),
            ("MECH_needle_valve_knob", "cad/gears/stl/mech_needle_valve_knob.stl", (*svg_to_board(312.0, 512.0), 38.0), (0, 0, 0.3), "gear_brass"),
            ("MECH_tumbling_counter_frame", "cad/gears/stl/mech_tumbling_counter_frame.stl", (*svg_to_board(556.0, 534.0), 22.0), (0, 0, 0.0), "dark_plate"),
        ]
        for mname, rel, pos, rot, mkey in mech_files:
            p = resolve_cad(rel)
            if p:
                self._place_stl(mname, p, pos, rot=rot, mat=self.mats[mkey])
                self._record_cad(f"W5/W29 Mechanism ({p.name})", p, 1)

        # W29 Flywheel blackened center axle bolt + 3 Tumbling Counter numeral drums
        fx, fy = svg_to_board(544.87, 76.98)
        self._make_socket_bolt("Axle_MECH_flywheel_upper", fx, fy, 37.8, radius=3.0, height=3.0, with_rust=True)
        drum_stl = resolve_cad("cad/gears/stl/mech_tumbling_counter_drum.stl")
        if drum_stl:
            tcx, tcy = svg_to_board(556.0, 534.0)
            for di, dx_off in enumerate((-15.0, 0.0, 15.0)):
                # Drum STL spans local z=0..13.0 -> +X after +90deg Y rotation; shift -6.5mm to center in window
                self._place_stl(
                    f"MECH_tumbling_drum_{di}", drum_stl, (tcx + dx_off - 6.5, tcy, 33.5),
                    rot=(0.45 * di, math.pi * 0.5, 0.0), mat=self.mats["silver_hardware"],
                )
            self._record_cad("W29 Tumbling Counter Drums (3x)", drum_stl, 3)

        # Real Steel Roller/Jack Chain Run (RM-3) between bottom-right sprockets (665, 58) -> (801, 68)
        x1, y1 = FEATURES["chain_run"]["p1"]
        x2, y2 = FEATURES["chain_run"]["p2"]
        dx, dy = x2 - x1, y2 - y1
        ang = math.atan2(dy, dx)
        n_links = 18
        for side in (-1, 1):
            for k in range(n_links):
                t = k / max(1, n_links - 1)
                lx = x1 + dx * t - side * 14.2 * math.sin(ang)
                ly = y1 + dy * t + side * 14.2 * math.cos(ang)
                # Real steel outer/inner roller-chain link plates + steel pin
                self._make_box(
                    f"SteelChainLink_{side}_{k}", (8.6, 3.8, 3.6), (lx, ly, 28.5),
                    self.mats["steel_chain"], rot=(0, 0, ang), bevel=0.5,
                )
                self._make_cyl(
                    f"SteelChainPin_{side}_{k}", 1.35, 5.2, (lx, ly, 28.5),
                    self.mats["blackened_bolt"], segs=10,
                )
        self._record_standin("Real steel roller/jack chain run (RM-3)", "Interlocking oiled steel chain links replacing printed PLA links")

    # ------------------------------------------------------------------
    # 3. Real W8 Heart Master + Real W15 Ribcage + Bent Hammered/Blued Steel Ribs
    # ------------------------------------------------------------------
    def build_heart_and_ribcage(self):
        hx, hy = FEATURES["heart"]  # (190, 370)

        # Real W15 Ribcage Backplate (centered on heart (0,0), z=0..10mm, base plate 5mm)
        bp_stl = resolve_cad("cad/ribcage/stl/ribcage_backplate.stl")
        if bp_stl:
            self._place_stl("W15_RibcageBackplate", bp_stl, (hx, hy, 0.0), mat=self.mats["dark_plate"])
            self._record_cad("W15 Ribcage Backplate", bp_stl, 1)

        # Real W15 Pivot/Drive hardware visible beside left rail
        for rname, rel, off, rot, mkey in [
            ("W15_RockerB", "cad/ribcage/stl/rocker_B.stl", (hx - 74, hy - 38, 6.0), (0, 0, 0.0), "gear_mid"),
            ("W15_CombR5R7", "cad/ribcage/stl/comb_R5_R7.stl", (hx - 74, hy - 14, 6.0), (0, 0, 0.0), "gear_mid"),
            ("W15_ClampShoeTPU", "cad/ribcage/stl/clamp_shoe_TPU.stl", (hx - 6, hy + 20, 47.5), (0, 0, 0.0), "tpu_bellows"),
        ]:
            p = resolve_cad(rel)
            if p:
                self._place_stl(rname, p, off, rot=rot, mat=self.mats[mkey])
                self._record_cad(f"W15 Ribcage ({p.name})", p, 1)

        # REAL W8 Anatomical Heart Master (60,782 tris, NIH 3DPX-022787 half-relief, z=0..40mm)
        heart_stl = resolve_cad("cad/organs/stl/heart/heart_master_solid.stl")
        if heart_stl:
            self._place_stl(
                "W8_HeartMaster_CAD", heart_stl, (hx, hy, 5.0),
                mat=self.mats["heart_flesh"], smooth=True,
            )
            self._record_cad("W8 Real Anatomical Heart Master (heart_master_solid.stl)", heart_stl, 1)
        else:
            self._make_organic_blob("HeartFallback", (hx, hy, 22.0), (44, 62, 24), self.mats["heart_flesh"])
            self._record_standin("Heart", "Fallback procedural blob (W8 STL missing)")

        # REAL BENT 6.3 mm MILD-STEEL ROD RIBS (RM-1: hammered, heat-blued, clearing W8 heart by >=6mm everywhere!)
        # Exact W15 active rib planes from cad/ribcage/scad/ribcage_params.scad: ACTIVE_RIB_YS = [46, 20, -6, -32]
        # W8 heart_master_solid.stl at z=5 reaches maxZ=44.9mm & X=-47.2..+47.2 -> arches stay >=52mm across X=-46..+46.
        active_rib_ys = [46.0, 20.0, -6.0, -32.0]
        rib_apex_zs = [54.0, 56.0, 59.0, 58.5]
        rib_spans = [0.98, 1.00, 0.98, 0.95]   # 4th rib R7 slightly shorter/asymmetric while still clearing heart X=+41.2
        rib_tilts = [0.0, 0.02, -0.04, -0.07]

        # Left vertical steel spine strut carrying clinical "V1" marker
        self._make_box(
            "RibSpineStrutSteel", (16.0, 118.0, 4.5), (hx - 54.0, hy + 6.0, 14.0),
            self.mats["rib_steel"], bevel=0.7,
        )
        for idx, (dy_loc, apex_z, span, tilt) in enumerate(zip(active_rib_ys, rib_apex_zs, rib_spans, rib_tilts)):
            ry = hy + dy_loc
            pts = [
                (hx - 54.0, ry, 14.0),
                (hx - 50.0, ry + 1.0, apex_z * 0.90),
                (hx - 24.0, ry + 2.5 + tilt * 10.0, apex_z * 0.98),
                (hx + 24.0 * span, ry + 2.0 + tilt * 18.0, apex_z),
                (hx + 48.0 * span, ry + 0.5 + tilt * 24.0, apex_z * 0.90),
                (hx + 54.0 * span, ry - 2.5 + tilt * 28.0, 15.0),
            ]
            # 6.3 mm Ø cold-bent mild steel round bar (radius 3.15 mm)
            self._make_tube_curve(
                f"SteelRibRod_R{idx + 4}", pts, radius=3.15, mat=self.mats["rib_steel"], res=24, bevel_res=10,
            )
            # Pivot clevis bolt on left spine rail
            self._make_socket_bolt(f"RibPivotBolt_L{idx}", hx - 54.0, ry, 16.5, radius=2.6, height=3.2)

        # Printed PETG takeover clamp saddle collar on Rib R5 (second rib, dy=+20) holding clamp_shoe_TPU
        self._make_cyl(
            "R4_TakeoverSaddleCollar", 5.2, 10.0, (hx - 6.0, hy + 20.0, 55.5),
            self.mats["matte_black"], rot=(0, math.pi * 0.5, 0), segs=16,
        )

        # Empty planned rib mount stations on right rail & station L5 (half-finished story!)
        for idx, ry in enumerate([hy + 46.0, hy + 20.0, hy - 6.0, hy - 32.0, hy - 56.0]):
            self._make_box(
                f"RibEmptyMountR_{idx}", (11.0, 11.0, 7.0), (hx + 54.0, ry, 8.5),
                self.mats["dark_plate"], bevel=0.5,
            )
            self._make_cyl(
                f"RibEmptyHoleR_{idx}", 2.2, 8.0, (hx + 54.0, ry, 8.8),
                self.mats["inlet_void"], segs=12,
            )
        self._make_cyl("RibEmptyHoleL5", 2.2, 12.0, (hx - 54.0, hy - 56.0, 9.0), self.mats["inlet_void"], segs=12)

        self._record_standin(
            "Bent 6.3mm mild-steel ribcage rods (RM-1)",
            "Hammered/heat-blued round steel bars at exact W15 ACTIVE_RIB_YS planes over real W8 heart",
        )

    # ------------------------------------------------------------------
    # 4. Real W8 Lungs + Real W9 Bellows (Recessed Behind CP-2) + Torn Trachea
    # ------------------------------------------------------------------
    def build_lungs_and_airway(self):
        lbx, lby = FEATURES["lung_big"]    # (710, 170)
        lsx, lsy = FEATURES["lung_small"]  # (400, 140)

        # REAL W8 Big Lung Master (90,926 tris, NIH 3DPX-023883) + Clamp Collar
        lung_r_stl = resolve_cad("cad/organs/stl/lungs/lung_R_big_master_solid.stl")
        lung_r_col = resolve_cad("cad/organs/stl/lungs/lung_R_big_clamp_collar.stl")
        rot_r = (0.0, 0.0, -0.16)  # ~9 deg off vertical per ORGANS.md
        if lung_r_col:
            self._place_stl("W8_LungBig_Collar", lung_r_col, (lbx, lby, 0.0), rot=rot_r, mat=self.mats["dark_plate"])
            self._record_cad("W8 Big Lung Clamp Collar", lung_r_col, 1)
        if lung_r_stl:
            self._place_stl("W8_LungBig_CAD", lung_r_stl, (lbx, lby, 4.0), rot=rot_r, mat=self.mats["lung_flesh"], smooth=True)
            self._record_cad("W8 Real Big Lung Master (lung_R_big_master_solid.stl)", lung_r_stl, 1)

        # REAL W8 Small Lung Master (51,968 tris, lying ~sideways) + Clamp Collar
        lung_l_stl = resolve_cad("cad/organs/stl/lungs/lung_L_small_master_solid.stl")
        lung_l_col = resolve_cad("cad/organs/stl/lungs/lung_L_small_clamp_collar.stl")
        rot_l = (0.0, 0.0, 1.38)  # ~79 deg sideways per ORGANS.md
        if lung_l_col:
            self._place_stl("W8_LungSmall_Collar", lung_l_col, (lsx, lsy, 0.0), rot=rot_l, mat=self.mats["dark_plate"])
            self._record_cad("W8 Small Lung Clamp Collar", lung_l_col, 1)
        if lung_l_stl:
            self._place_stl("W8_LungSmall_CAD", lung_l_stl, (lsx, lsy, 4.0), rot=rot_l, mat=self.mats["lung_flesh"], smooth=True)
            self._record_cad("W8 Real Small Lung Master (lung_L_small_master_solid.stl)", lung_l_stl, 1)

        # REAL W9 Lung Bellows & Crank Drive (recessed behind sheet-metal cutaway plate CP-2!)
        bx, by = FEATURES["bellows"]          # (554, 330)
        cx, cy = FEATURES["bellows_crank"]    # (430, 330)
        px, py = FEATURES["bellows_pinion"]   # (384.85, 330)
        rx, ry = FEATURES["bellows_rocker"]   # (492, 400)

        w9_parts = [
            # A01 bellows pleats lie along local Z (0..108mm) -> rotate +90deg around X so pleats run along Y in-plane!
            ("W9_A01_LungBellows_TPU", "cad/pneumatics/stl/lung_drive/A01_lung_bellows_tpu.stl", (bx, by + 52.0, 15.0), (math.pi * 0.5, 0.0, 0.0), "tpu_bellows"),
            ("W9_A02_BellowsBaseFrame", "cad/pneumatics/stl/lung_drive/A02_bellows_base_frame_petg.stl", (bx, by - 55.0, 0.0), (0, 0, 0), "matte_black"),
            ("W9_A03_BellowsMovingPlaten", "cad/pneumatics/stl/lung_drive/A03_bellows_moving_platen_petg.stl", (bx, by + 50.0, 0.0), (0, 0, 0), "dark_plate"),
            ("W9_A04_CrankDriveGear30T", "cad/pneumatics/stl/lung_drive/A04_crank_drive_gear_m2_30t_petg.stl", (cx, cy, 4.0), (0, 0, 0.25), "gear_mid"),
            ("W9_A05_MotorPinion15T", "cad/pneumatics/stl/lung_drive/A05_motor_pinion_m2_15t_petg.stl", (px, py, 4.0), (0, 0, -0.5), "gear_deep"),
            ("W9_A06_WalkingBeamRocker", "cad/pneumatics/stl/lung_drive/A06_walking_beam_rocker_petg.stl", (rx, ry, 12.0), (0, 0, -0.10), "gear_front"),
        ]
        for wname, rel, loc, rot, mkey in w9_parts:
            p = resolve_cad(rel)
            if p:
                self._place_stl(wname, p, loc, rot=rot, mat=self.mats[mkey])
                self._record_cad(f"W9 Lung Drive ({p.name})", p, 1)

        # Exposed steel crank conrod + bellows pushrod aligned to exact W9 CAD joint bores:
        # A04 crank pin at local (22, 0) rotated +0.25 rad; A06 rocker ends at local (+/-62, 0) rotated -0.10 rad;
        # A03 moving platen clevis pin bore at local (0, +18, 14) -> board (bx, by + 68, 14).
        crank_ang = 0.25
        rocker_ang = -0.10
        crank_pin_xy = (cx + 22.0 * math.cos(crank_ang), cy + 22.0 * math.sin(crank_ang))
        rocker_l_xy = (rx - 62.0 * math.cos(rocker_ang), ry - 62.0 * math.sin(rocker_ang))
        rocker_r_xy = (rx + 62.0 * math.cos(rocker_ang), ry + 62.0 * math.sin(rocker_ang))
        clevis_xy = (bx, by + 68.0)

        self._make_tube_curve(
            "BellowsSteelPushrodL",
            [(crank_pin_xy[0], crank_pin_xy[1], 22.0), (rocker_l_xy[0], rocker_l_xy[1], 22.0)],
            radius=2.6, mat=self.mats["silver_hardware"],
        )
        self._make_tube_curve(
            "BellowsSteelPushrodR",
            [(rocker_r_xy[0], rocker_r_xy[1], 22.0), (clevis_xy[0], clevis_xy[1], 14.0)],
            radius=2.6, mat=self.mats["silver_hardware"],
        )
        self._make_socket_bolt("BellowsCrankPinBolt", crank_pin_xy[0], crank_pin_xy[1], 23.0, radius=2.4, height=3.2)
        self._make_socket_bolt("BellowsRockerLeftBolt", rocker_l_xy[0], rocker_l_xy[1], 23.0, radius=2.4, height=3.2)
        self._make_socket_bolt("BellowsRockerRightBolt", rocker_r_xy[0], rocker_r_xy[1], 23.0, radius=2.4, height=3.2)
        self._make_socket_bolt("BellowsPlatenClevisBolt", clevis_xy[0], clevis_xy[1], 24.0, radius=2.4, height=3.2)
        self._make_socket_bolt("BellowsRockerPivot", rx, ry, 26.0, radius=3.2, height=3.5)

        # Ribbed cartilage bronchi + VIOLENTLY TORN TRACHEA
        bronchus_s = [(lsx + 18, lsy + 20, 29.0), (475, 212, 31.0), (548, 242, 32.0)]
        self._make_tube_curve("BronchusSmall", bronchus_s, radius=5.2, mat=self.mats["trachea_cartilage"])
        bronchus_b = [(lbx - 18, lby + 68, 30.0), (625, 244, 32.0), (548, 242, 32.0)]
        self._make_tube_curve("BronchusBig", bronchus_b, radius=6.0, mat=self.mats["trachea_cartilage"])

        tx, ty = FEATURES["trachea_torn_pt"]  # (760, 380)
        # ROUTED trachea: visible fragment leaves the bronchi low, bends right like a clipped
        # flexible hose, then DIVES behind the CP-3 plate's left edge (x=745). The run is hidden
        # behind the machine; only the torn end re-emerges above the plate top edge (y~365).
        trachea_pts = [
            (548, 242, 32.0), (592, 250, 26.0), (648, 270, 23.0), (706, 292, 22.0), (749, 320, 21.5),
        ]
        self._make_tube_curve("TracheaMain", trachea_pts, radius=6.8, mat=self.mats["trachea_cartilage"])
        trachea_emerge = [(750, 368, 21.8), (755, 373, 28.0), (tx, ty, 35.0)]
        self._make_tube_curve("TracheaEmerge", trachea_emerge, radius=6.8, mat=self.mats["trachea_cartilage"])

        # Cartilage rings sampled along the ACTUAL bent path, oriented to the local tangent
        def _path_sample(pts, t):
            segs = []
            total = 0.0
            for a, b in zip(pts[:-1], pts[1:]):
                L = math.dist(a, b)
                segs.append((a, b, L))
                total += L
            d = t * total
            for i, (a, b, L) in enumerate(segs):
                if d <= L or i == len(segs) - 1:
                    f = min(max(d / max(L, 1e-6), 0.0), 1.0)
                    pos = tuple(a[j] + (b[j] - a[j]) * f for j in range(3))
                    tang = math.atan2(b[1] - a[1], b[0] - a[0])
                    rise = (b[2] - a[2]) / max(L, 1e-6)
                    return pos, tang, rise
                d -= L
            return pts[-1], 0.0, 0.0

        for k in range(15):
            t = (k / 14.0) * 0.86
            (rx_t, ry_t, rz_t), tang, rise = _path_sample(trachea_pts, t)
            pitch = math.asin(max(-1.0, min(1.0, rise)))
            self._make_cyl(
                f"TracheaRing_{k}", 7.9, 2.6, (rx_t, ry_t, rz_t),
                self.mats["trachea_cartilage"], rot=(0.0, math.pi * 0.5 - pitch, tang), segs=16,
            )
        # Two board clips anchoring the hose mid-run (dark strap ring + bolt)
        for ci, ct in enumerate((0.30, 0.62)):
            (ccx, ccy, ccz), ctang, _crise = _path_sample(trachea_pts, ct)
            self._make_cyl(
                f"TracheaClip_{ci}", 9.2, 2.2, (ccx, ccy, ccz),
                self.mats["dark_plate"], rot=(0.0, math.pi * 0.5, ctang), segs=16,
            )
            self._make_socket_bolt(f"TracheaClipBolt_{ci}", ccx, ccy - 7.5, ccz - 6.5, radius=2.0, height=2.6)
        for k in range(2):
            t = 0.30 + 0.45 * k
            (ex_t, ey_t, ez_t), etang, epitch = _path_sample(trachea_emerge, t)
            self._make_cyl(
                f"TracheaRingE_{k}", 7.9, 2.6, (ex_t, ey_t, ez_t),
                self.mats["trachea_cartilage"], rot=(0.0, math.pi * 0.5, etang), segs=16,
            )
        ang_tr = math.atan2(ty - 755.0, tx - 755.0) if tx != 755.0 else 0.0
        # Torn bloodied lumen at violent break point
        self._make_cyl(
            "TracheaTornLumen", 5.0, 4.0, (tx + 2, ty + 1, 35.0),
            self.mats["blood_dried"], rot=(0.0, math.pi * 0.5, ang_tr), segs=12,
        )
        # Upper severed stub hanging from exiled throat
        thx, thy = FEATURES["throat"]
        self._make_tube_curve(
            "TracheaUpperStub", [(thx - 4, thy - 24, 30.0), (826, 424, 32.0)],
            radius=6.4, mat=self.mats["throat_dead"],
        )

        self._record_standin("Ribbed cartilage bronchi & torn trachea", "Procedural anatomical airway tubing connecting real W8 lungs to severed throat")

    # ------------------------------------------------------------------
    # 5. Four Eyes (Realistic 24mm Acrylic Doll-Eye Shading, ZERO Bare Square Faceplates)
    # ------------------------------------------------------------------
    def _build_eyeball(
        self,
        name: str,
        loc: tuple[float, float, float],
        radius: float,
        iris_mat: bpy.types.Material,
        look_euler: tuple[float, float, float] = (0.0, 0.0, 0.0),
    ) -> bpy.types.Object:
        """Realistic 24mm acrylic doll-eye optics: veined sclera, recessed concave fibrous iris,
        deep black pupil, and refractive optical corneal bulge (IOR 1.49)."""
        pivot = bpy.data.objects.new(f"{name}_Pivot", None)
        pivot.location = loc
        pivot.rotation_euler = look_euler
        self._link(pivot, self.root)

        # 1. Sclera sphere with recessed anterior chamber (flattened at 0.72 so sclera NEVER pokes through concave iris!)
        mesh = bpy.data.meshes.new(f"{name}_Sclera")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=22, radius=radius)
        for v in bm.verts:
            if v.co.z > radius * 0.72:
                v.co.z = radius * 0.72
        bm.to_mesh(mesh)
        bm.free()
        sclera = bpy.data.objects.new(f"{name}_Sclera", mesh)
        self._assign_mat(sclera, self.mats["eye_sclera"])
        self._set_smooth(sclera, True)
        self._link(sclera, pivot)

        # 2. Concave fibrous iris disc recessed inside the anterior chamber (Object-space radial shader!)
        iris_r = radius * 0.54
        iris_mesh = bpy.data.meshes.new(f"{name}_Iris")
        bm = bmesh.new()
        n_ring = 40
        # Outer rim at z=0.25, inner pupil rim recessed to z=-0.95mm for deep acrylic doll-eye parallax!
        v_out = [bm.verts.new((iris_r * math.cos(2 * math.pi * i / n_ring), iris_r * math.sin(2 * math.pi * i / n_ring), 0.25)) for i in range(n_ring)]
        v_mid = [bm.verts.new((iris_r * 0.55 * math.cos(2 * math.pi * i / n_ring), iris_r * 0.55 * math.sin(2 * math.pi * i / n_ring), -0.45)) for i in range(n_ring)]
        v_in = [bm.verts.new((iris_r * 0.30 * math.cos(2 * math.pi * i / n_ring), iris_r * 0.30 * math.sin(2 * math.pi * i / n_ring), -0.95)) for i in range(n_ring)]
        for i in range(n_ring):
            ni = (i + 1) % n_ring
            bm.faces.new((v_out[i], v_out[ni], v_mid[ni], v_mid[i]))
            bm.faces.new((v_mid[i], v_mid[ni], v_in[ni], v_in[i]))
        bm.to_mesh(iris_mesh)
        bm.free()
        iris = bpy.data.objects.new(f"{name}_Iris", iris_mesh)
        iris.location = (0.0, 0.0, radius * 0.84)
        self._assign_mat(iris, iris_mat)
        self._set_smooth(iris, True)
        self._link(iris, pivot)

        # 3. Deep jet-black pupil seated cleanly behind iris inner rim (zero gap!)
        pupil_mesh = bpy.data.meshes.new(f"{name}_Pupil")
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=iris_r * 0.38, radius2=iris_r * 0.36, depth=0.7)
        bm.to_mesh(pupil_mesh)
        bm.free()
        pupil = bpy.data.objects.new(f"{name}_Pupil", pupil_mesh)
        pupil.location = (0.0, 0.0, radius * 0.84 - 0.82)
        self._assign_mat(pupil, self.mats["eye_pupil"])
        self._link(pupil, pivot)

        # 4. Optical acrylic corneal bulge arching over anterior chamber (sharp specular catchlights!)
        cornea_mesh = bpy.data.meshes.new(f"{name}_Cornea")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=22, radius=radius * 0.58)
        bm.to_mesh(cornea_mesh)
        bm.free()
        cornea = bpy.data.objects.new(f"{name}_Cornea", cornea_mesh)
        cornea.location = (0.0, 0.0, radius * 0.72)
        cornea.scale = (1.0, 1.0, 0.72)
        self._assign_mat(cornea, self.mats["eye_cornea"])
        self._set_smooth(cornea, True)
        self._link(cornea, pivot)

        return pivot

    def build_eyes(self):
        eyes = FEATURES["eyes"]

        # (a) DOMINANT EYE — (370, 470): 24mm acrylic doll eye, W7 housing 100% BURIED under torn flesh collar!
        dx, dy = eyes["dominant"]
        dom_h = resolve_cad("cad/eyes/stl/dominant_housing.stl")
        if dom_h:
            self._place_stl("EyeDom_Housing_Buried", dom_h, (dx, dy, -24.0), mat=self.mats["matte_black"])
            self._record_cad("W7 Dominant Eye Housing (buried under torn flesh collar)", dom_h, 1)

        self._build_eyeball("EyeDominant", (dx, dy, 25.0), 15.0, self.mats["iris_dominant"], look_euler=(0.05, -0.06, 0.0))

        # Continuous anatomical almond-shaped fleshy eyelid collar + organic torn silicone socket (NO sausage lips!)
        lid_pts = []
        lid_radii = []
        n_lid = 28
        for k in range(n_lid):
            a = 2.0 * math.pi * k / n_lid
            # Almond eye opening: wider horizontally (20.5mm), tighter vertically (13.8mm), recessed at inner/outer canthus
            lx = dx + 20.5 * math.cos(a)
            ly = dy + 13.8 * math.sin(a)
            lz = 29.0 + 4.8 * (math.sin(a) ** 2)
            lid_pts.append((lx, ly, lz))
            lid_radii.append(0.85 + 0.35 * abs(math.sin(a)))
        self._make_tube_curve(
            "EyeDom_EyelidAperture", lid_pts, radius=4.6, mat=self.mats["eyelid_flesh"],
            radii=lid_radii, res=24, bevel_res=12, cyclic=True,
        )
        # Outer irregular torn adipose flesh socket swallowing the 60x60 housing seamlessly
        outer_pts = []
        outer_radii = []
        for k in range(24):
            a = 2.0 * math.pi * k / 24
            r_x = 30.0 + 5.5 * math.sin(a * 3.0 + 0.6)
            r_y = 26.0 + 4.5 * math.cos(a * 2.0 - 0.4)
            outer_pts.append((dx + r_x * math.cos(a), dy + r_y * math.sin(a), 19.5 + 3.0 * math.sin(a * 4.0)))
            outer_radii.append(0.9 + 0.35 * math.cos(a * 3.0))
        self._make_tube_curve(
            "EyeDom_TornFleshCollar", outer_pts, radius=11.5, mat=self.mats["gunky_flesh"],
            radii=outer_radii, res=24, bevel_res=10, cyclic=True,
        )
        # Amber serous seepage at flesh-metal socket margin
        self._make_organic_blob(
            "EyeDom_SerousSeep", (dx - 18, dy - 22, 17.0), (9.5, 6.5, 3.2),
            self.mats["serous_amber"], subdiv=3, disp_amp=0.8, disp_freq=0.15,
        )

        # (b) REV4 EYE — (795, 280): cloudy blue-grey macro eye buried behind CP-3 steel aperture & asymmetric shutter!
        rx, ry = eyes["rev4"]
        sim_h = resolve_cad("cad/eyes/stl/simple_housing.stl")
        if sim_h:
            self._place_stl("EyeREV4_Housing_Buried", sim_h, (rx, ry, -24.0), mat=self.mats["matte_black"])
            self._record_cad("W7 Simple Eye Housing (REV4, buried behind CP-3)", sim_h, 1)
        self._build_eyeball("EyeREV4", (rx, ry, 14.0), 13.0, self.mats["iris_rev4"], look_euler=(0.10, -0.15, 0.0))

        # (c) CROSSED-OUT EYE — (110, 140): 24mm acrylic eye peering through an X-STAPLED FLESHY SILICONE SHROUD!
        cx, cy = eyes["crossed"]
        if sim_h:
            self._place_stl("EyeCrossed_Housing_Buried", sim_h, (cx, cy, -24.0), mat=self.mats["matte_black"])
            self._record_cad("W7 Simple Eye Housing (Crossed-Out, buried under X-stapled shroud)", sim_h, 1)

        # Eyeball shifted behind the stapled fleshy shroud, staring visibly OFF-target!
        self._build_eyeball("EyeCrossed", (cx, cy, 19.5), 13.5, self.mats["iris_crossed"], look_euler=(-0.22, -0.26, 0.0))

        # 4 fleshy silicone quadrant lobes separated by TWO FULL-WIDTH DIAGONAL (+/-45 deg) X-INCISIONS!
        flap_specs = [
            (cx, cy + 15.5, 29.0, (19.0, 10.8, 7.6), (0.24, 0.0, 0.0)),   # top quadrant lobe
            (cx, cy - 15.5, 29.0, (19.0, 10.8, 7.6), (-0.24, 0.0, 0.0)),  # bottom quadrant lobe
            (cx - 15.5, cy, 28.8, (10.8, 19.0, 7.6), (0.0, -0.24, 0.0)),  # left quadrant lobe
            (cx + 15.5, cy, 28.8, (10.8, 19.0, 7.6), (0.0, 0.24, 0.0)),   # right quadrant lobe
        ]
        for fi, (fx, fy, fz, fsc, frot) in enumerate(flap_specs):
            self._make_organic_blob(
                f"EyeCrossed_ShroudFlap_{fi}", (fx, fy, fz), fsc,
                self.mats["eyelid_flesh"], rot=frot, subdiv=4, disp_amp=1.0, disp_freq=0.11,
            )
        # Outer torn flesh surround completely hiding the 58x58 housing
        self._make_organic_blob(
            "EyeCrossed_OuterCollar", (cx, cy, 14.0), (36.0, 34.0, 11.0),
            self.mats["gunky_flesh"], subdiv=4, disp_amp=2.2, disp_freq=0.08,
        )

        # Full-width diagonal X-incision wound clefts spanning the entire eye shroud (-25mm..+25mm)
        for ci, ang in enumerate((math.pi * 0.25, -math.pi * 0.25)):
            ca, sa = math.cos(ang), math.sin(ang)
            # Two halves of each full-width slash meeting at the central eye aperture, plus thin corneal scar line
            for side_name, r0, r1 in (("Neg", -25.5, -5.2), ("Pos", 5.2, 25.5)):
                cut_pts = [
                    (cx + r0 * ca, cy + r0 * sa, 24.5 + 10.2 * math.cos(r0 / 26.0 * 1.15)),
                    (cx + 0.5 * (r0 + r1) * ca, cy + 0.5 * (r0 + r1) * sa, 34.8),
                    (cx + r1 * ca, cy + r1 * sa, 33.4),
                ]
                self._make_tube_curve(
                    f"EyeCrossed_XCutCleft_{ci}_{side_name}", cut_pts, radius=1.55,
                    mat=self.mats["blood_dried"], res=14, bevel_res=6,
                )
            # Fine dark dried-blood slash line crossing right over the eye opening to complete the full X
            cross_pts = [
                (cx - 12.0 * ca, cy - 12.0 * sa, 33.0),
                (cx, cy, 33.8),
                (cx + 12.0 * ca, cy + 12.0 * sa, 33.0),
            ]
            self._make_tube_curve(
                f"EyeCrossed_XCutCenter_{ci}", cross_pts, radius=0.55,
                mat=self.mats["blood_dried"], res=12, bevel_res=6,
            )

        # Real rusted steel staples bridging perpendicularly across both full-width X-incisions + puncture blood!
        for ang in (math.pi * 0.25, -math.pi * 0.25):
            for off in (-16.0, -9.0, 9.0, 16.0):
                sx = cx + off * math.cos(ang)
                sy = cy + off * math.sin(ang)
                sz = 36.2 if abs(off) < 12.0 else 35.5
                # Wire staple bridge perpendicular to the cut (box Y-axis spans across cut along ang + 90 deg)
                self._make_box(
                    f"EyeStapleBridge_{ang:.2f}_{off:.1f}", (1.15, 7.6, 1.25),
                    (sx, sy, sz), self.mats["rusted_staple"], rot=(0, 0, ang), bevel=0.2,
                )
                for side in (-3.3, 3.3):
                    px = sx - side * math.sin(ang)
                    py = sy + side * math.cos(ang)
                    self._make_cyl(
                        f"EyeStapleLeg_{ang:.2f}_{off:.1f}_{side:.1f}", 0.58, 3.6,
                        (px, py, sz - 1.6), self.mats["rusted_staple"], segs=8,
                    )
                    self._make_cyl(
                        f"StapleBlood_{ang:.2f}_{off:.1f}_{side:.1f}", 1.5, 0.9,
                        (px, py, sz - 1.8), self.mats["blood_fresh"], segs=10,
                    )

        # (d) HIDDEN EYE — (440, 280): recessed deep inside matte-black shadow cavity behind CP-2 lip!
        hix, hiy = eyes["hidden"]
        hid_h = resolve_cad("cad/eyes/stl/hidden_housing.stl")
        if hid_h:
            self._place_stl("EyeHidden_Housing_Buried", hid_h, (hix, hiy, -18.0), mat=self.mats["matte_black"])
            self._record_cad("W7 Hidden Eye Housing (deep recessed behind CP-2)", hid_h, 1)
        self._build_eyeball("EyeHidden", (hix, hiy, 9.0), 11.5, self.mats["iris_hidden"], look_euler=(0.0, 0.08, 0.0))

        self._record_standin(
            "4 Optical Eyeballs (24mm acrylic doll-eye shading for Dominant & Crossed-Out; macro iris for REV4 & Hidden; X-stapled flesh shroud)",
            "Trapped eye cut per docs/ART_DIRECTION.md default; all W7 square faceplates buried under flesh/metal",
        )

    # ------------------------------------------------------------------
    # 6. Pipe Highway (Real W11 Hydraulics Fittings, Frosted Supply, Smoked Return, Swallowed!)
    # ------------------------------------------------------------------
    def build_pipe_highway(self):
        hw = FEATURES["highway"]
        x0, x1 = hw["x0"], hw["x1"]
        ys, yr = hw["supply_y"], hw["return_y"]  # 245.0, 219.0 (26mm W11 spacing)
        zs, zr = hw["z_supply"], hw["z_return"]  # 28.0, 28.0
        length = x1 - x0
        xc = (x0 + x1) * 0.5
        yc = (ys + yr) * 0.5

        # Supply main: frosted lab sight-glass (12mm OD) + deep oxblood arterial fluid (NO neon glow!)
        # Segmented around each W11 organ detour fitting (half-width 31mm, socket stop at +/-18mm)
        # so neither glass nor fluid crosses the fitting's solid internal divider.
        detour_half_gap = 18.0
        detours_sorted = sorted(float(tx) for tx in hw["tees_supply_x"])
        seg_edges: list[tuple[float, float]] = []
        cur_x = float(x0)
        for tx in detours_sorted:
            if tx - detour_half_gap > cur_x + 1.0:
                seg_edges.append((cur_x, tx - detour_half_gap))
            cur_x = tx + detour_half_gap
        if x1 > cur_x + 1.0:
            seg_edges.append((cur_x, float(x1)))
        for si, (sx0, sx1) in enumerate(seg_edges):
            slen = sx1 - sx0
            sxc = (sx0 + sx1) * 0.5
            self._make_cyl(
                f"PipeSupply_FrostedGlass_{si}", 6.0, slen, (sxc, ys, zs),
                self.mats["clear_pipe"], rot=(0, math.pi * 0.5, 0), segs=28,
            )
            self._make_cyl(
                f"PipeSupply_OxbloodFluid_{si}", 4.3, max(1.0, slen - 0.6), (sxc, ys, zs),
                self.mats["fluid_artery"], rot=(0, math.pi * 0.5, 0), segs=24,
            )
        # Return main: dark smoked/tinted glass (12mm OD) + dark venous fluid
        self._make_cyl(
            "PipeReturn_SmokedGlass", 6.0, length, (xc, yr, zr),
            self.mats["smoked_pipe"], rot=(0, math.pi * 0.5, 0), segs=28,
        )
        self._make_cyl(
            "PipeReturn_VenousFluid", 4.3, length - 1.0, (xc, yr, zr),
            self.mats["fluid_vein"], rot=(0, math.pi * 0.5, 0), segs=24,
        )

        # End U-loop at x1 + REAL W11 return bend guide
        loop_pts = [(x1, ys, zs), (x1 + 16, yc, zs - 0.5), (x1, yr, zr)]
        self._make_tube_curve("PipeEndLoop_Glass", loop_pts, radius=5.6, mat=self.mats["smoked_pipe"])
        self._make_tube_curve("PipeEndLoop_Fluid", loop_pts, radius=3.8, mat=self.mats["fluid_vein"])
        bend_stl = resolve_cad("cad/hydraulics/stl/07_return_bend_guide_petg.stl")
        if bend_stl:
            self._place_stl("W11_ReturnBendGuide", bend_stl, (x1 + 6.0, yc, 18.0), mat=self.mats["matte_black"])
            self._record_cad("W11 Return Bend Guide", bend_stl, 1)

        # REAL W11 Dual Pipe Clamps (base + cap) with REAL BLACKENED SOCKET-HEAD SCREWS (NO printed thumbscrews!)
        clamp_base = resolve_cad("cad/hydraulics/stl/01_clamp_dual_base.stl")
        clamp_cap = resolve_cad("cad/hydraulics/stl/01_clamp_dual_cap.stl")
        if clamp_base and clamp_cap:
            for idx, cx in enumerate(hw["clamps_x"]):
                self._place_stl(f"W11_ClampBase_{idx}", clamp_base, (cx, yc, zs - 14.0), mat=self.mats["matte_black"])
                # 01_clamp_dual_cap.stl is exported upside-down for support-free printing; flip 180 deg around X
                self._place_stl(
                    f"W11_ClampCap_{idx}", clamp_cap, (cx, yc, zs + 13.8),
                    rot=(math.pi, 0.0, 0.0), mat=self.mats["dark_plate"],
                )
                for by in (ys + 11.5, yc, yr - 11.5):
                    self._make_socket_bolt(f"W11_ClampBolt_{idx}_{by:.0f}", cx, by, zs + 11.8, radius=2.1, height=2.6)
            self._record_cad("W11 Dual Pipe Clamps (base + cap)", clamp_base, len(hw["clamps_x"]) * 2)

        # REAL W11 Compliant Silicone Pulse Chambers (#1 heart feed + #2 W23/W29 lung detour at (585, 130))
        pcx, pcy = hw["pulse_chamber_xy"]
        p_housing = resolve_cad("cad/hydraulics/stl/07_pulse_housing_petg.stl")
        p_bulb = resolve_cad("cad/hydraulics/stl/07_pulse_bulb_tpu.stl")
        if p_housing and p_bulb:
            self._place_stl("W11_PulseHousing", p_housing, (pcx, pcy, zs - 6.0), mat=self.mats["dark_plate"])
            self._place_stl("W11_PulseBulb", p_bulb, (pcx, pcy, zs + 1.0), mat=self.mats["vessel_artery"], smooth=True)
            pc2x, pc2y = svg_to_board(585.0, 480.0)
            self._place_stl("W11_PulseHousing_2", p_housing, (pc2x, pc2y, 18.0), rot=(0, 0, -0.35), mat=self.mats["dark_plate"])
            self._place_stl("W11_PulseBulb_2", p_bulb, (pc2x, pc2y, 25.0), rot=(0, 0, -0.35), mat=self.mats["vessel_artery"], smooth=True)
            self._record_cad("W11 Compliant Pulse Chambers x2 (housing + bulb)", p_housing, 4)

        # REAL W11 Junction Tees at organic splice stations
        tee_det = resolve_cad("cad/hydraulics/stl/02_junction_tee_detour.stl")
        tee_str = resolve_cad("cad/hydraulics/stl/02_junction_tee_straight.stl")
        if tee_det:
            for idx, tx in enumerate(hw["tees_supply_x"]):
                self._place_stl(f"W11_TeeSupply_{idx}", tee_det, (tx, ys, zs - 13.0), mat=self.mats["dark_plate"])
            self._record_cad("W11 Junction Tee Detour (supply)", tee_det, len(hw["tees_supply_x"]))
        if tee_str:
            for idx, tx in enumerate(hw["tees_return_x"]):
                self._place_stl(f"W11_TeeReturn_{idx}", tee_str, (tx, yr, zr - 13.0), mat=self.mats["dark_plate"])
            self._record_cad("W11 Junction Tee Straight (return)", tee_str, len(hw["tees_return_x"]))

        # Real Brass Barbs + Stainless Jubilee Clips + Organic Vessel Splices (RM-4)
        def add_splice(name, sx, sy, sz, target_pts, is_artery=True):
            dy_dir = 1.0 if target_pts[1][1] > sy else -1.0
            self._make_cyl(f"{name}_BrassBarb", 6.5, 11.0, (sx, sy + dy_dir * 6.0, sz), self.mats["gear_brass"], rot=(math.pi * 0.5, 0, 0), segs=18)
            self._make_cyl(f"{name}_SSJubilee", 7.3, 5.2, (sx, sy + dy_dir * 12.0, sz), self.mats["silver_hardware"], rot=(math.pi * 0.5, 0, 0), segs=18)
            self._make_box(f"{name}_JubileeScrew", (5.5, 3.8, 3.8), (sx + 6.8, sy + dy_dir * 12.0, sz + 2.0), self.mats["silver_hardware"], bevel=0.3)
            self._make_tube_curve(
                f"{name}_Vessel", target_pts, radius=3.5 if is_artery else 3.1,
                mat=self.mats["vessel_artery"] if is_artery else self.mats["vessel_vein"],
            )

        hx, hy = FEATURES["heart"]
        lsx, lsy = FEATURES["lung_small"]
        lbx, lby = FEATURES["lung_big"]

        add_splice("Splice_HeartFeed", 125.0, ys, zs, [(125, ys + 10, zs), (146, 294, 27), (hx - 14, hy - 34, 24)], True)
        add_splice("Splice_HeartReturn", 185.0, yr, zr, [(185, yr + 10, zr), (198, 282, 22), (hx + 16, hy - 28, 22)], False)
        add_splice("Splice_LungSmallA", 300.0, ys, zs, [(300, ys - 10, zs), (332, 195, 27), (lsx - 12, lsy + 18, 26)], True)
        add_splice("Splice_LungSmallV", 430.0, yr, zr, [(430, yr - 10, zr), (434, 174, 24), (lsx + 28, lsy + 10, 23)], False)
        # Route large-lung arterial feed through W11_PulseHousing_2 ports (-X inlet at 552.7,141.8 -> +X outlet at 617.3,118.2)
        add_splice("Splice_LungBigA", 520.0, ys, zs, [(520, ys - 10, zs), (538, 190, 26), (552.7, 141.8, 24.3)], True)
        self._make_tube_curve(
            "Splice_LungBigA_PulseOut",
            [(617.3, 118.2, 24.3), (642, 138, 25), (lbx - 28, lby + 30, 26)],
            radius=3.5, mat=self.mats["vessel_artery"],
        )
        add_splice("Splice_LungBigV", 650.0, yr, zr, [(650, yr - 10, zr), (662, 174, 24), (lbx - 20, lby - 15, 23)], False)

        # Organic artery meandering from heart -> ratchet
        self._make_tube_curve(
            "Artery_HeartToRatchet",
            [(hx + 24, hy - 22, 24), (242, 314, 22), (282, 288, 21), (345, 266, 20)],
            radius=2.5, mat=self.mats["vessel_artery"],
        )

        # W29 WHOLE-BOARD 4mm SILICONE CAPILLARY NETWORK (CAP-1..4 + upper branch diversions)
        # Connects organs, gears, needle valve, and frame edges so the Pipe Highway reads as a circulatory SYSTEM
        capillary_runs = [
            # CAP-1: Upper-left arterial from heart upper root across M4 gears to Dominant Eye P-a collar
            ("CAP1_UpperLeftArtery", [
                (hx - 5, hy + 52, 24), (125, 458, 19), (86, 512, 16), (175, 542, 16), (275, 530, 17), (348, 488, 20),
            ], 2.5, "vessel_artery"),
            # CAP-1b: Branch from supply main (300,245) climbing UP into P-a / upper-center gears
            ("CAP1b_MainToPa", [
                (300, ys + 10, zs - 1), (328, 325, 22), (355, 405, 19), (368, 452, 20),
            ], 2.3, "vessel_artery"),
            # CAP-2: Upper-right venous from Dominant Eye behind flywheel -> P-e / STATIC_02 -> throat valve
            ("CAP2_UpperRightVein", [
                (398, 466, 20), (470, 510, 18), (545, 522, 17), (648, 485, 18), (674, 392, 21), (712, 330, 24),
            ], 2.4, "vessel_vein"),
            # CAP-2b: Upper-right branch from supply main (520,245) routed clear of CP-2 bellows slot into P-e / M3 gears
            ("CAP2b_MainToPe", [
                (520, ys + 10, zs - 1), (636, 268, 22), (654, 326, 21), (664, 376, 21),
            ], 2.2, "vessel_artery"),
            # CAP-3: Left-edge frame-pinned return from heart apex -> behind CP-1 -> left frame edge -> Crossed-Out Eye -> P-c
            ("CAP3_LeftEdgeReturn", [
                (hx - 28, hy - 50, 22), (105, 320, 15), (42, 290, 15), (30, 215, 16), (34, 145, 18), (85, 128, 20), (92, 42, 15),
            ], 2.6, "vessel_vein"),
            # CAP-4: Bottom-edge return highway from P-c -> Needle Valve -X barb (289,98,31) -> +X barb (335,98,31) -> Tumbling Counter -> right edge -> return end
            ("CAP4_BottomReturnLeft", [
                (128, 34, 15), (215, 28, 15), (262, 68, 22), (289, 98, 31),
            ], 2.6, "vessel_vein"),
            ("CAP4_BottomReturnMid", [
                (335, 98, 31), (362, 82, 22), (402, 72, 16), (485, 68, 16), (556, 76, 21), (632, 84, 17), (688, 112, 19),
            ], 2.5, "vessel_vein"),
            ("CAP4_BottomReturnRight", [
                (725, 118, 18), (795, 52, 16), (862, 58, 17), (886, 138, 19), (878, 208, 24), (865, yr, zr),
            ], 2.5, "vessel_vein"),
            # CAP-4b: Supply bleed from (300,245) down to Needle Valve -X inlet barb (289,98,31)
            ("CAP4b_SupplyToNeedleValve", [
                (300, ys - 10, zs - 1), (284, 178, 23), (280, 122, 27), (289, 98, 31),
            ], 2.3, "vessel_artery"),
        ]
        for cname, cpts, crad, cmkey in capillary_runs:
            self._make_tube_curve(cname, cpts, radius=crad, mat=self.mats[cmkey])

        # THROAT ARTERY BRANCH + REAL W11 CLOSED DIAPHRAGM VALVE at canonical (715, 320)!
        vx, vy = hw["valve"]  # (715, 320)
        self._make_cyl(
            "ThroatPipeLower_Glass", 5.0, vy - ys, (vx, (ys + vy) * 0.5, zs),
            self.mats["clear_pipe"], rot=(math.pi * 0.5, 0, 0), segs=20,
        )
        self._make_cyl(
            "ThroatPipeLower_Fluid", 3.3, vy - ys - 2.0, (vx, (ys + vy) * 0.5, zs),
            self.mats["fluid_artery"], rot=(math.pi * 0.5, 0, 0), segs=18,
        )
        # Dry/starved empty frosted tube continuing above CLOSED valve to exiled throat
        thx, thy = FEATURES["throat"]
        self._make_tube_curve(
            "ThroatPipeDryUpper",
            [(vx, vy + 12, zs), (vx + 32, 396, 25), (thx - 16, thy - 16, 23)],
            radius=3.9, mat=self.mats["clear_pipe"],
        )

        # Load REAL W11 Valve assembly (body + bonnet + stem + handwheel)
        v_body = resolve_cad("cad/hydraulics/stl/03_valve_body.stl")
        v_bonnet = resolve_cad("cad/hydraulics/stl/03_valve_bonnet.stl")
        v_stem = resolve_cad("cad/hydraulics/stl/03_valve_stem.stl")
        v_wheel = resolve_cad("cad/hydraulics/stl/03_valve_handwheel.stl")
        if v_body and v_bonnet and v_stem and v_wheel:
            self._place_stl("W11_ValveBody", v_body, (vx, vy, zs - 8.5), rot=(0, 0, math.pi * 0.5), mat=self.mats["dark_plate"])
            self._place_stl("W11_ValveBonnet", v_bonnet, (vx, vy, zs + 6.0), mat=self.mats["gear_brass"])
            self._place_stl("W11_ValveStem", v_stem, (vx, vy, zs + 10.0), mat=self.mats["silver_hardware"])
            self._place_stl("W11_ValveHandwheel", v_wheel, (vx, vy, zs + 30.0), mat=self.mats["valve_red"])
            self._record_cad("W11 Diaphragm Artery Valve (body, bonnet, stem, handwheel)", v_body, 4)

        # W29 4mm SILICONE CAPILLARY VESSEL NETWORK (thin-vein/arteriole runs webbing organs to pipe mains & edges)
        # All points converted from canonical Y-down via svg_to_board -> Board Y-up
        def _cap(pts_ydown, z_vals):
            return [(*svg_to_board(x, y), z) for (x, y), z in zip(pts_ydown, z_vals)]

        capillary_runs = [
            # C-1a: Bottom-edge venous return left -> Needle Valve (312, 512)
            ("Cap_C1a_BottomReturnL", _cap([(122, 548), (195, 586), (262, 578), (290, 515)], [14, 12, 16, 25]), 1.9, "vessel_vein"),
            # C-1b: Needle Valve (312, 512) -> bottom edge around Radar (457, 580) -> Big Lung & return tee
            ("Cap_C1b_BottomReturnR", _cap([(334, 510), (382, 578), (457, 542), (535, 582), (655, 584), (718, 512)], [25, 13, 12, 13, 14, 22]), 1.9, "vessel_vein"),
            # C-2: Heart upper coronary arteriole -> Dominant Eye collar across top-left gears
            ("Cap_C2_HeartToDomEye", _cap([(194, 182), (228, 118), (282, 74), (344, 96), (366, 122)], [26, 22, 18, 22, 24]), 1.8, "vessel_artery"),
            # C-3: Top-edge venous drainage arc pinned near top frame rebate (FP-2) behind Flywheel -> Throat zone
            ("Cap_C3_TopEdgeArc", _cap([(394, 108), (455, 36), (545, 24), (652, 38), (748, 52), (804, 118)], [22, 14, 13, 14, 15, 20]), 1.85, "vessel_vein"),
            # C-4: Left-edge Heart -> under CP-1 -> pinned against left inner frame wall (FP-3) -> Crossed-Out Eye & P-c
            ("Cap_C4_LeftEdgePinch", _cap([(142, 294), (66, 332), (22, 405), (34, 468), (82, 474), (68, 558)], [24, 16, 14, 15, 22, 16]), 1.95, "vessel_artery"),
            # C-5a/b: Small Lung -> Return Main fine venous branches
            ("Cap_C5a_SmallLungV1", _cap([(362, 482), (324, 444), (304, 396)], [22, 18, 26]), 1.75, "vessel_vein"),
            ("Cap_C5b_SmallLungV2", _cap([(442, 498), (492, 466), (518, 396)], [22, 19, 26]), 1.75, "vessel_vein"),
            # C-6: Big Lung -> Bottom-right corner pinned against right frame edge (FP-4) -> under chain run
            ("Cap_C6_BottomRightLoop", _cap([(754, 458), (878, 468), (882, 566), (780, 582), (676, 562)], [23, 15, 14, 14, 18]), 1.9, "vessel_vein"),
            # C-7a/b: Heart -> Ratchet -> Pipe Highway fine capillary web along P-d
            ("Cap_C7a_HeartRatchetA", _cap([(214, 272), (254, 318), (264, 362)], [25, 24, 28]), 1.65, "vessel_artery"),
            ("Cap_C7b_HeartRatchetV", _cap([(202, 292), (234, 342), (244, 388)], [23, 24, 28]), 1.65, "vessel_vein"),
            # C-8: Upper-left worm -> far-left edge beside W15 Ribcage spine (left-edge compression)
            ("Cap_C8_UpperLeftEdge", _cap([(84, 138), (38, 178), (22, 242), (32, 318)], [16, 13, 13, 16]), 1.75, "vessel_vein"),
            # C-9: Upper-right starved capillary branch from Closed Valve -> top-right gears
            ("Cap_C9_UpperRightDry", _cap([(715, 268), (748, 212), (792, 162), (836, 144)], [24, 18, 18, 22]), 1.65, "vessel_vein"),
        ]
        for cname, cpts, crad, cmat in capillary_runs:
            self._make_tube_curve(cname, cpts, radius=crad, mat=self.mats[cmat])

        # Frame-pressure dark steel P-clip retainer straps pinning capillaries tight against frame rebates (FP-2, FP-3, FP-4)
        retainer_clips = [
            ("FP2_TopClipA", *svg_to_board(455.0, 36.0), 15.0, 0.0),
            ("FP2_TopClipB", *svg_to_board(652.0, 38.0), 15.0, 0.0),
            ("FP3_LeftClip", *svg_to_board(24.0, 405.0), 15.0, math.pi * 0.5),
            ("FP4_RightClip", *svg_to_board(880.0, 468.0), 16.0, math.pi * 0.5),
            ("FP1_BottomClip", *svg_to_board(195.0, 586.0), 13.5, 0.0),
            ("FP4_BottomRightClip", *svg_to_board(780.0, 582.0), 15.0, 0.0),
        ]
        for rname, rx, ry, rz, rrot in retainer_clips:
            self._make_box(rname, (14.0, 6.5, 4.5), (rx, ry, rz), self.mats["dark_plate"], rot=(0, 0, rrot), bevel=0.4)
            self._make_socket_bolt(f"{rname}_Bolt", rx, ry, rz + 2.5, radius=1.8, height=2.0)

        self._record_standin(
            "Frosted lab-glass supply main, smoked return main, brass barbs, stainless jubilee clips & 4mm silicone capillary network (C-1..C-9)",
            "Paired with real W11 CAD clamps, tees, pulse chamber, bend guide, closed diaphragm valve, and W29 inline needle valve",
        )

    # ------------------------------------------------------------------
    # 7. Exiled Plated-Shut Throat & Disengaged Voice Machinery (NO B01 tray, NO B05 rigid belt)
    # ------------------------------------------------------------------
    def build_throat_and_voice(self):
        thx, thy = FEATURES["throat"]  # (855, 470)
        # Under-perfused greyed anatomical throat column
        self._make_organic_blob(
            "ThroatColumn", (thx, thy, 22.0), (21.0, 52.0, 19.0),
            self.mats["throat_dead"], rot=(0.0, 0.0, -0.06),
            subdiv=4, disp_amp=2.0, disp_freq=0.07,
        )
        # Real W9 Throat Strain Collar (B06)
        b06 = resolve_cad("cad/pneumatics/stl/throat_voice/B06_throat_strain_collar_petg.stl")
        if b06:
            self._place_stl("W9_B06_ThroatStrainCollar", b06, (thx, thy + 6.0, 4.0), mat=self.mats["rib_steel"])
            self._record_cad("W9 Throat Strain Collar (B06)", b06, 1)

        # 3 bolted blued-steel suppression plates clamping the throat shut
        for idx, y_off in enumerate((-26, 0, 26)):
            self._make_box(
                f"ThroatPlate_{idx}", (50.0, 13.0, 4.2),
                (thx, thy + y_off, 40.5), self.mats["rib_steel"],
                rot=(0, 0, -0.06), bevel=0.7,
            )
            for sx in (-19, 19):
                self._make_socket_bolt(f"ThroatBolt_{idx}_{sx}", thx + sx, thy + y_off, 42.6, radius=2.3, height=2.6)

        # Real W9 Voice Machinery bolted DIRECTLY to steel plate CP-3 (NO B01 rounded tray, NO B05 rigid belt!)
        vx, vy = FEATURES["voice_machine"]  # (872, 350)
        voice_parts = [
            ("W9_B02_VoiceMiniBellows", "cad/pneumatics/stl/throat_voice/B02_voice_mini_bellows_tpu.stl", (vx - 6, vy - 18, 23.2), (0, 0, 0), "tpu_bellows"),
            ("W9_B03_VoiceReedBox", "cad/pneumatics/stl/throat_voice/B03_voice_reed_box_petg.stl", (vx - 12, vy - 48, 23.2), (0, 0, 0), "gear_brass"),
            ("W9_B04_VoicePulleys", "cad/pneumatics/stl/throat_voice/B04_voice_pulleys_and_linkage_petg.stl", (vx - 34, vy - 16, 23.2), (0, 0, 0), "gear_front"),
        ]
        for vname, rel, loc, rot, mkey in voice_parts:
            p = resolve_cad(rel)
            if p:
                self._place_stl(vname, p, loc, rot=rot, mat=self.mats[mkey])
                self._record_cad(f"W9 Voice Machine ({p.name}; bolted direct to CP-3)", p, 1)

        # REAL BLACK RUBBER O-RING BELT (RM-2) draped slack & slipped off the voice pulley!
        belt_pts = [
            (818.0, 368.0, 32.0),  # resting loosely on W5 MECH_voice_pulley (818, 360)
            (842.0, 362.0, 34.0),
            (866.0, 344.0, 33.0),
            (876.0, 316.0, 27.0),  # sagging down onto CP-3 steel plate!
            (852.0, 304.0, 25.5),
            (826.0, 324.0, 28.0),
        ]
        self._make_tube_curve(
            "RealRubberSlippedBelt_RM2", belt_pts, radius=1.8, mat=self.mats["rubber_belt"],
            res=20, bevel_res=10, cyclic=True,
        )

        self._record_standin(
            "Plated-shut throat column & real black rubber O-ring slipped belt (RM-2)",
            "Replaces rigid printed B05 belt and B01 rounded tray per docs/ART_DIRECTION.md",
        )

    # ------------------------------------------------------------------
    # 8. Real W8 Flesh Masters (F1..F4), Amber Serous Seepage & Focal-Only Blood
    # ------------------------------------------------------------------
    def build_flesh_and_blood(self):
        f1 = resolve_cad("cad/organs/stl/flesh/F1_web_master.stl")
        f2 = resolve_cad("cad/organs/stl/flesh/F2_gearcap_master.stl")
        f3 = resolve_cad("cad/organs/stl/flesh/F3_fatpad_master.stl")
        f4 = resolve_cad("cad/organs/stl/flesh/F4_drape_master.stl")

        # P-a: upper-center around Dominant Eye pressed UP against top frame rebate (FP-1!)
        if f1:
            self._place_stl("W8_Flesh_Pa_Web", f1, (382.0, 502.0, 8.0), rot=(0, 0, -0.18), mat=self.mats["gunky_flesh"], smooth=True)
            # P-d: flesh web GROWING OVER & SWALLOWING Pipe Highway at x=225..288 (Dive-Behind #2!)
            self._place_stl("W8_Flesh_Pd_PipeSwallow", f1, (254.0, 236.0, 32.5), rot=(0, 0, 0.35), scale=(1.12, 1.18, 1.15), mat=self.mats["gunky_flesh"], smooth=True)
            # P-e: right-mid compression membrane swallowing STATIC_02 & webbing into M3 gears + torn trachea
            self._place_stl("W8_Flesh_Pe_RightBridge", f1, (682.0, 368.0, 12.0), rot=(0, 0, -0.62), scale=(0.95, 0.90, 0.95), mat=self.mats["gunky_flesh"], smooth=True)
            self._record_cad("W8 Flesh Web Master (F1_web_master.stl — P-a, P-d pipe swallow, P-e bridge)", f1, 3)

        # P-b: lower-right over gears near big lung + P-f: left-edge squeeze nestled against ribcage & CP-1 (FP-2!)
        if f3:
            self._place_stl("W8_Flesh_Pb_Fatpad", f3, (644.0, 126.0, 14.0), rot=(0, 0, 0.24), scale=(1.15, 1.10, 1.05), mat=self.mats["gunky_flesh"], smooth=True)
            self._place_stl("W8_Flesh_Pf_LeftEdge", f3, (74.0, 340.0, 12.0), rot=(0, 0, 1.15), scale=(1.08, 0.92, 1.0), mat=self.mats["gunky_flesh"], smooth=True)
            self._record_cad("W8 Flesh Fatpad Master (F3_fatpad_master.stl — P-b & P-f left-edge squeeze)", f3, 2)

        # P-c: bottom-left corner spill wedged continuously into left+bottom frame corner (FP-2!) + P-a top-edge frame press (FP-1!)
        if f4:
            self._place_stl("W8_Flesh_Pc_Drape", f4, (142.0, 76.0, 10.0), rot=(0, 0, -0.25), scale=(1.32, 1.22, 1.18), mat=self.mats["gunky_flesh"], smooth=True)
            self._place_stl("W8_Flesh_Pc_CornerPress", f4, (84.0, 56.0, 9.5), rot=(0, 0, 0.62), scale=(0.98, 0.92, 1.08), mat=self.mats["gunky_flesh"], smooth=True)
            # Tuck P-a top-edge organic press seamlessly into top frame rebate above Dominant Eye
            self._make_organic_blob(
                "W8_Flesh_Pa_TopPress", (378.0, 568.0, 13.0), (46.0, 26.0, 8.5),
                self.mats["gunky_flesh"], subdiv=3, disp_amp=3.8, disp_freq=0.06,
            )
            self._record_cad("W8 Flesh Drape Master (F4_drape_master.stl — P-c corner spill)", f4, 2)

        # STATIC_01 (255, 215), STATIC_02 (664, 376) & STATIC_03 (163, 73): real W8 F2_gearcap_master choking dead gears
        if f2:
            for idx, (jx, jy, jr) in enumerate(FEATURES["jammed_gears"]):
                self._place_stl(
                    f"W8_Flesh_JammedCap_{idx}", f2, (jx + 4, jy + 2, 17.0),
                    rot=(0, 0, idx * 1.1), scale=(0.78, 0.78, 0.95),
                    mat=self.mats["gunky_flesh"], smooth=True,
                )
            # STATIC_03 crushed inside P-c bottom-left corner
            s3x, s3y = svg_to_board(163.0, 537.0)
            self._place_stl(
                "W8_Flesh_JammedCap_S3", f2, (s3x - 4, s3y + 2, 12.0),
                rot=(0, 0, 2.2), scale=(0.82, 0.82, 0.95),
                mat=self.mats["gunky_flesh"], smooth=True,
            )
            self._record_cad("W8 Flesh Gearcap Master (F2_gearcap_master.stl — STATIC_01..03)", f2, 3)

        # Pulled fascia strands bridging EVERY flesh patch into adjacent gears, pipes & frame (zero isolated islands!)
        fascia_strands = [
            # Heart -> ratchet -> P-d pipe swallow (over both mains!)
            [(218, 344, 24), (244, 310, 28), (266, 272, 35), (258, 240, 38), (252, 206, 35)],
            [(204, 328, 22), (232, 286, 28), (240, 244, 37), (236, 212, 34)],
            # P-a Dominant Eye -> left into M4/M1 gears & right into M2/Flywheel gears & top frame
            [(342, 492, 18), (305, 510, 17), (275, 520, 16)],
            [(415, 488, 18), (455, 500, 17), (495, 512, 17)],
            [(375, 540, 15), (382, 574, 14), (390, 594, 12)],
            # P-b Lung Big -> across M3 gears toward Tumbling Counter (556, 76)
            [(648, 146, 22), (682, 166, 24), (702, 178, 22)],
            [(628, 118, 18), (595, 102, 18), (568, 86, 21)],
            # P-e STATIC_02 -> into M3 gears & torn trachea
            [(672, 384, 21), (708, 388, 22), (748, 382, 23)],
            # P-c bottom-left -> into left frame & M1_35 gears
            [(98, 106, 16), (68, 92, 15), (38, 82, 14)],
            # P-f left-edge squeeze -> ribcage left spine, CP-1 top & left frame wall (organic curved fascia)
            [(102, 356, 17), (78, 344, 16), (48, 336, 14), (24, 326, 12)],
            [(88, 322, 16), (76, 304, 15), (68, 286, 14)],
        ]
        for idx, pts in enumerate(fascia_strands):
            self._make_tube_curve(
                f"FasciaStrand_{idx}", pts, radius=2.1, mat=self.mats["gunky_flesh"],
                radii=[1.3, 0.65, 0.75, 1.15, 1.0][:len(pts)],
            )

        # AMBER-YELLOW SEROUS SEEPAGE (B4-serous) at flesh-to-metal & frame-pressure junctions!
        serous_sites = [
            (256, 250, 34.5, (14, 7, 2.8)),    # P-d flesh clamping frosted supply pipe
            (652, 118, 22.0, (11, 8, 2.5)),    # P-b cam-tapper serous bruise
            (132, 108, 18.0, (12, 7, 2.6)),    # P-c / Crossed-Out shroud margin
            (184, 310, 12.0, (10, 8, 2.4)),    # heart base / ribcage backplate junction
            (395, 488, 16.0, (9, 6, 2.2)),     # P-a flesh / gear border
            (*svg_to_board(42.0, 582.0), 14.0, (13, 6, 2.5)),  # FP-1 bottom-left frame-pressure seepage
            (*svg_to_board(260.0, 26.0), 13.0, (11, 5, 2.2)),  # FP-2 top-edge compression seepage
        ]
        for si, (sx, sy, sz, sc) in enumerate(serous_sites):
            self._make_organic_blob(
                f"SerousSeep_{si}", (sx, sy, sz), sc,
                self.mats["serous_amber"], subdiv=2, disp_amp=0.9, disp_freq=0.14,
            )

        # SURGICAL FOCAL BLOOD ONLY (cut ~65% per ART_DIRECTION.md — dark oxblood, mostly matte dried)
        # Focal Zone 1 & 2: Jammed gears STATIC_01 (255, 215) & STATIC_02 (664, 376)
        for idx, (jx, jy, jr) in enumerate(FEATURES["jammed_gears"]):
            self._make_organic_blob(
                f"FocalBlood_JammedDried_{idx}", (jx - 5, jy - 4, 21.5), (jr * 0.48, jr * 0.38, 4.2),
                self.mats["blood_dried"], subdiv=3, disp_amp=1.2, disp_freq=0.12,
            )
            # Selective tiny fresh wet gloss strictly in recessed gear-tooth crush point
            self._make_organic_blob(
                f"FocalBlood_JammedWet_{idx}", (jx - 2, jy - 1, 22.5), (jr * 0.24, jr * 0.20, 2.8),
                self.mats["blood_fresh"], subdiv=2, disp_amp=0.8, disp_freq=0.14,
            )
            # Subtle single dried gravity streak below each jammed gear
            self._make_tube_curve(
                f"FocalBlood_Drip_{idx}",
                [(jx - 3, jy - 14, 1.5), (jx - 1, jy - 48, 1.2), (jx - 2, jy - 76, 0.9)],
                radius=2.4, mat=self.mats["blood_dried"], radii=[1.1, 0.7, 0.35],
            )

        # Focal Zone 3: Subtle dried drip under Crossed-Out X-stapled slit & torn trachea
        self._make_tube_curve(
            "FocalBlood_CrossedDrip",
            [(110, 120, 1.6), (112, 92, 1.2), (109, 68, 0.9)],
            radius=2.1, mat=self.mats["blood_dried"], radii=[1.1, 0.65, 0.3],
        )
        self._make_tube_curve(
            "FocalBlood_TracheaDrip",
            [(760, 374, 23.5), (761, 352, 23.2), (759, 332, 23.0)],
            radius=1.8, mat=self.mats["blood_dried"], radii=[1.1, 0.6, 0.3],
        )

        self._record_standin(
            "Pulled fascia strands, amber serous seepage & 3 surgical focal blood zones",
            "Paired with real W8 F1..F4 flesh master STLs; blood cut ~65% per docs/ART_DIRECTION.md",
        )

    # ------------------------------------------------------------------
    # 9. Tarnished Equipment Tag ("STOP TALKING") & Strictly 4 Clinical Shop Marks
    # ------------------------------------------------------------------
    def _add_text(self, name, body, loc, size, mat, rot=(0, 0, 0), extrude=0.35):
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
        # Small tarnished stamped brass/alu equipment tag (72 x 20 mm) near severed throat (850, 402)
        # Replaces 155mm bright silver trophy plaque per docs/ART_DIRECTION.md!
        tx, ty = FEATURES["equipment_tag"]
        tag_rz = -0.045  # slightly crookedly riveted!
        self._make_box(
            "EquipmentTag_StopTalking", (72.0, 20.0, 2.2), (tx, ty, 24.5),
            self.mats["tag_tarnished"], rot=(0, 0, tag_rz), bevel=0.4,
        )
        for sx in (-30.0, 30.0):
            rx_b = tx + sx * math.cos(tag_rz)
            ry_b = ty + sx * math.sin(tag_rz)
            self._make_socket_bolt(f"TagRivet_{sx:.0f}", rx_b, ry_b, 25.6, radius=1.7, height=1.6)
        self._add_text(
            "EquipmentTag_Text", "STOP TALKING", (tx, ty, 25.8),
            size=6.8, mat=self.mats["engraved_dark"], rot=(0, 0, tag_rz), extrude=0.18,
        )

        # Strictly 4 clinical shop marks ONLY (zero tally marks, zero "v2?", zero hard lines!)
        hx, hy = FEATURES["heart"]
        # 1. V1 on ribcage spine strut
        self._add_text("Marker_V1", "V1", (hx - 54.0, hy + 6.0, 16.6), 8.2, self.mats["marker_white"], rot=(0, 0, 0.04), extrude=0.15)
        # 2. Ø4.0 x2 -> pointing to empty planned rib mount
        self._add_text("Marker_Dim", "Ø4.0 x2 ->", (130.0, 452.0, 2.2), 6.4, self.mats["marker_white"], rot=(0, 0, 0.03), extrude=0.15)
        # 3. REV 4 on CP-3 steel aperture near cloudy eye
        self._add_text("Marker_REV4", "REV 4", (770.0, 252.0, 23.4), 7.6, self.mats["marker_white"], rot=(0, 0, -0.04), extrude=0.15)
        # 4. CLOSED beside throat artery valve (715, 320) — offset right of pipe for 100% legibility
        self._add_text("Marker_CLOSED", "CLOSED", (739.0, 298.0, 15.0), 6.2, self.mats["marker_white"], rot=(0, 0, 0.02), extrude=0.15)

        self._record_standin(
            "Tarnished 72x20mm STOP TALKING equipment tag & 4 clinical shop marks",
            "Per docs/ART_DIRECTION.md (V1, Ø4.0 x2 ->, REV 4, CLOSED; trophy plaque/tallies/v2? deleted)",
        )

    # ------------------------------------------------------------------
    # 10. Moody Warm-Cool Gallery Lighting & Optional Dim-Red Dark Inlets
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
                bg.inputs["Strength"].default_value = 0.03
            elif mode == "diagram":
                bg.inputs["Color"].default_value = (0.045, 0.045, 0.050, 1.0)
                bg.inputs["Strength"].default_value = 0.85
            else:
                bg.inputs["Color"].default_value = (0.002, 0.003, 0.005, 1.0)
                bg.inputs["Strength"].default_value = 0.045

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

        def add_spot(name, loc, target, energy, color, spot_deg=44.0, blend=0.58, radius=0.11):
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
            add_area("DiagKey", (0.0, -1.6, 1.55), (0.0, 0.0, WALL_Z_CENTER), 210.0, (1.0, 0.98, 0.96), 1.6, 1.1)
            add_area("DiagRake", (-0.8, -0.9, 2.0), (0.0, 0.0, WALL_Z_CENTER), 65.0, (0.95, 0.97, 1.0), 0.7, 0.7)
            for lobj in self.inlet_lights:
                lobj.data.energy = 0.0
            return

        # 1. Warm raking gallery track spotlight from upper-left (sculpts 90mm depth & metal edges)
        key_energy = 128.0 if mode == "gallery" else 28.0
        add_spot(
            "GalleryWarmKey", (-0.56, -0.92, 2.40), (0.01, 0.0, WALL_Z_CENTER - 0.02),
            key_energy, (1.0, 0.86, 0.70), spot_deg=46.0, blend=0.62, radius=0.10,
        )
        # 2. Cool gallery ambient fill from right-low (warm-cool cinematic contrast!)
        fill_energy = 14.0 if mode == "gallery" else 4.2
        add_area(
            "GalleryCoolFill", (0.92, -1.25, 1.02), (-0.06, 0.0, WALL_Z_CENTER),
            fill_energy, (0.46, 0.68, 1.0), 0.90, 0.65,
        )
        # 3. Tight cool-neutral specular rim kicker from upper-right (catches wet crevices, steel plates & corneal domes)
        rim_energy = 32.0 if mode == "gallery" else 9.5
        add_spot(
            "CoolSpecRim", (0.76, -0.56, 2.18), (0.05, 0.0, WALL_Z_CENTER),
            rim_energy, (0.82, 0.90, 1.0), spot_deg=48.0, blend=0.54, radius=0.07,
        )

        # Toggle internal dim-red accent LEDs in the 3 dark inlets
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
