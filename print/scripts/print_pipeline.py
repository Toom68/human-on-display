#!/usr/bin/env python3
"""
HUMAN ON DISPLAY — Automated A1 Mini Print Inventory, Validator, Plater, 3MF & Slicer Pipeline
Worker W12 (original) / Worker W27 (R2/W23-W26 regeneration)

Discovers all .stl files across cad/, models/, and print/fit_test_kit/ (plus optional staged
unmerged branches), validates watertightness/manifoldness, checks 180x180x180mm Bambu Lab A1 Mini
bed fit, assigns material/phase/settings, 2D bin-packs into numbered build plates, exports
SVG + JSON + Bambu-Studio-compatible 3MF files, and runs headless PrusaSlicer for real print
time & filament estimates.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Optional, Tuple

import numpy as np
import trimesh

# Bambu Lab A1 Mini build volume constants
BED_X = 180.0
BED_Y = 180.0
BED_Z = 180.0
MARGIN = 4.0                 # 4 mm border margin (safe from purge line & edge clips)
USABLE_X = BED_X - 2 * MARGIN  # 172 mm
USABLE_Y = BED_Y - 2 * MARGIN  # 172 mm
PART_GAP = 5.0               # 5 mm spacing between parts on bed

# Filament densities (g/cm3)
DENSITY = {
    "PLA+": 1.24,
    "PETG": 1.27,
    "TPU 95A": 1.21,
}

# Material colors for SVG badges
MAT_COLOR = {
    "PLA+": "#2563eb",
    "PETG": "#059669",
    "TPU 95A": "#d97706",
}

PHASE_ORDER = [
    (0, "Phase 0 — Fit-Test Calibration Kit"),
    (1, "Phase 1 — Structural Frame, Plates & Rear Cavity"),
    (2, "Phase 2 — Gear Field & Mechanisms"),
    (3, "Phase 3 — Eye Modules (x5)"),
    (4, "Phase 4 — Heart, Ribcage & Organs"),
    (5, "Phase 5 — Lung Pneumatics & Throat Voice"),
    (6, "Phase 6 — Liquid Circulation & Pipe Highway"),
    (7, "Phase 7 — Miscellaneous / Other"),
]


@dataclass
class PartRecord:
    rel_path: str
    abs_path: str
    source_branch: str
    name: str
    subsystem: str
    phase_num: int
    phase_name: str
    dim_x: float
    dim_y: float
    dim_z: float
    volume_cm3: float
    triangles: int
    watertight: bool
    winding_ok: bool
    bed_fit: str              # OK | TIGHT_FIT | ROTATE_TO_FIT | OVERSIZE_REDESIGN
    flags: str                # Semicolon-separated engineering/safety/mesh flags
    plate_eligible: bool
    material: str             # PLA+ | PETG | TPU 95A
    layer_height: float
    walls: int
    infill_pct: int
    infill_pattern: str
    supports: str
    orientation: str
    qty: int
    est_grams: float = 0.0
    plate_id: str = ""


def estimate_part_grams(
    volume_cm3: float,
    material: str,
    walls: int,
    infill_pct: int,
    infill_pattern: str,
    ext_mm: Tuple[float, float, float],
) -> float:
    """Estimate printed filament mass (g) from volume, wall count, infill %, pattern, and part thickness."""
    density = DENSITY.get(material, 1.24)
    if infill_pct >= 100:
        eff_fill = 1.0
    elif infill_pct == 0:
        # Thin-wall hollow TPU dome (0.8 mm wall)
        eff_fill = 0.32
    elif infill_pattern == "lightning":
        # Short-use shell casting mould: 3 walls (1.2mm) + 10% lightning only under upper cavity surfaces
        eff_fill = 0.24
    else:
        # Surface-to-volume shell factor: thin parts (<=6mm) have higher wall/top/bottom fraction than chunky blocks
        min_dim = max(1.0, min(ext_mm))
        shell_frac = min(0.65, max(0.16, (walls * 0.8 + 1.2) / max(min_dim * 1.6, 4.0)))
        eff_fill = min(0.95, shell_frac + (1.0 - shell_frac) * (infill_pct / 100.0))
    return round(volume_cm3 * eff_fill * density, 1)


# W29 Lightweighting: 28 layer-plate tiles 100% hidden beneath dense W29 gear field, hero organs & CP-1..3 plates
W29_HIDDEN_TILES = {
    # Row 0 (top band): front Plane-2 tiles buried under W29 top-edge gears, Flywheel & P-a
    "plate2_r0_c1.stl", "plate2_r0_c2.stl", "plate2_r0_c3.stl", "plate2_r0_c4.stl",
    # Row 1 (upper-mid): all 6 Plane-2 tiles + 4 interior Plane-1 tiles buried under Heart/Ribcage, CP-2/Bellows, CP-3/Voice
    "plate2_r1_c0.stl", "plate2_r1_c1.stl", "plate2_r1_c2.stl", "plate2_r1_c3.stl", "plate2_r1_c4.stl", "plate2_r1_c5.stl",
    "plate1_r1_c0.stl", "plate1_r1_c1.stl", "plate1_r1_c3.stl", "plate1_r1_c5.stl",
    # Row 2 (lower-mid): all 6 Plane-2 tiles + 3 Plane-1 tiles under CP-1, CP-2, CP-3, Pipe Highway & Lungs
    "plate2_r2_c0.stl", "plate2_r2_c1.stl", "plate2_r2_c2.stl", "plate2_r2_c3.stl", "plate2_r2_c4.stl", "plate2_r2_c5.stl",
    "plate1_r2_c0.stl", "plate1_r2_c3.stl", "plate1_r2_c5.stl",
    # Row 3 (bottom band): 5 Plane-2 tiles buried under P-c, Needle Valve, Small Lung, P-f, Big Lung, P-b & Chain
    "plate2_r3_c0.stl", "plate2_r3_c1.stl", "plate2_r3_c2.stl", "plate2_r3_c4.stl", "plate2_r3_c5.stl",
}


def classify_part(rel_path: str, ext: Tuple[float, float, float]) -> dict:
    """Assign subsystem, assembly phase, material, print settings, and safety/design flags."""
    p = rel_path.lower()
    fname = Path(p).name
    flags = []
    plate_eligible = True
    qty = 1

    # Skip reference assemblies from build plates (still catalogued in inventory)
    if "/assemblies/" in p or fname.startswith("asm_") or "full_assembly" in fname or "preview" in fname:
        plate_eligible = False
        flags.append("REF_ASSEMBLY_DO_NOT_PRINT")

    # W26 / R2 Real-Materials exclusions (docs/REAL_MATERIALS.md, docs/ART_DIRECTION.md)
    if "b05_voice_slipped_belt" in fname:
        plate_eligible = False
        flags.append("EXCLUDED_REAL_MATERIALS_RM2: Rigid printed belt deleted (W26/R2); use real Ø55x3mm black rubber O-ring or salvaged rubber belt")
    elif "b01_voice_chassis_base" in fname:
        plate_eligible = False
        flags.append("EXCLUDED_REAL_MATERIALS_RM6: Rounded printed tray omitted (W26/R2); bolt voice pulleys & reed box directly onto weathered steel plate CP-3 or board")
    elif "01_clamp_thumbscrew_m3" in fname:
        plate_eligible = False
        flags.append("EXCLUDED_REAL_MATERIALS_RM5: Printed PETG thumbscrews replaced (W26/R2) by real blackened M3/M4 socket-head cap screws")
    elif fname in (
        "rib_r4_largest_clamp.stl",
        "rib_r5.stl",
        "rib_r6.stl",
        "rib_r7_bent_misfit.stl",
    ):
        plate_eligible = False
        flags.append("EXCLUDED_REAL_MATERIALS_RM1: Printed rib arms replaced (W26/R2) by cold-bent 6.3mm mild steel rod on W15 pivots (retain PETG saddle collar on R4 for clamp_shoe_TPU)")
    elif fname == "mech_chain_link_8mm.stl":
        plate_eligible = False
        flags.append("EXCLUDED_REAL_MATERIALS_RM3: Printed PLA chain links replaced (W26/R2) by real steel chain (docs/REAL_MATERIALS.md RM-3)")
    elif fname == "mech_sprocket_12t_p8.stl":
        plate_eligible = False
        flags.append("EXCLUDED_REAL_MATERIALS_RM3: 8.0mm-pitch printed sprocket incompatible with 2mm jack / 12.7mm bike steel chain; use smooth V-grooved idler or matched-pitch sprocket (fallback only with mech_chain_link_8mm)")

    # Superseded alternate W15 OpenSCAD ribcage branch artifacts (origin/w15-ribcage-devin)
    # Canonical W15 set is src/ribcage.py (spine_plate, rocker_B, comb_R5_R7, cam_stack, etc.) per RIBCAGE.md & REAL_MATERIALS.md
    if "cad/ribcage/" in p and fname in (
        "actuator_bar.stl",
        "endstop_bumper.stl",
        "pivot_clevis.stl",
        "reduction_rocker.stl",
        "rib_01_upper.stl",
        "rib_02_main_clamp.stl",
        "rib_03_mid.stl",
        "rib_04_bent_misfit.stl",
        "ribcage_backplate.stl",
        "servo_dual_cam.stl",
        "servo_mount_rear.stl",
        "spring_compliance_stage.stl",
        "takeover_clamp_arm.stl",
        "takeover_clamp_pad.stl",
    ):
        plate_eligible = False
        flags.append("EXCLUDED_SUPERSEDED_ALT_CAD: Alternate W15 OpenSCAD branch artifact superseded by canonical src/ribcage.py set in RIBCAGE.md (rib_01..04 also replaced by RM-1 bent steel rod)")

    # Legacy duplicate electronics_tray.stl (byte-for-byte identical to electronics_tray_logic.stl after W24 split)
    if fname == "electronics_tray.stl":
        plate_eligible = False
        flags.append("EXCLUDED_DUPLICATE: Byte-for-byte duplicate of electronics_tray_logic.stl (W24 split into electronics_tray_logic + electronics_tray_power)")

    # Silicone organ master reference models (cast in Ecoflex 00-30 from moulds, not FDM-printed)
    if "cad/organs/" in p and "_master" in fname:
        plate_eligible = False
        flags.append("EXCLUDED_SILICONE_MASTER_REF: Cast silicone organ geometry reference — print casting moulds under cad/organs/stl/moulds_* and flesh/*_press_mould_* instead")

    # Optional fit-check proxy (superseded now that W8b heart casting mould exists)
    if fname == "heart_proxy_fitcheck.stl":
        plate_eligible = False
        flags.append("EXCLUDED_OPTIONAL_FITCHECK: Optional 283cm3 dry-fit proxy (RIBCAGE.md §3) — omit from default schedule now that W8b heart mould is available")

    # Optional alternate organ mould lids (default schedule prints primary hollow moulds: heart 6mm, lungs 2.5mm)
    if "cad/organs/" in p and ("_lid_solid" in fname or "_lid_core3p0" in fname):
        plate_eligible = False
        flags.append("EXCLUDED_OPTIONAL_ALT_LID: Optional solid or 3.0mm Gate-G2 fallback lid — default schedule prints primary hollow moulds (heart 6mm, lungs 2.5mm)")

    # W29 Lightweighting: eliminate 28 layer-plate tiles 100% hidden beneath dense machinery, hero organs, and CP-1..3 steel plates
    if fname in W29_HIDDEN_TILES:
        plate_eligible = False
        flags.append("EXCLUDED_W29_HIDDEN_TILE: Layer-plate tile fully occluded beneath W29 compressed gear field / organs / CP-1..3 sheet-metal cover plates (saves ~960g)")

    # Subsystem & Phase
    if "fit_test_kit" in p:
        subsystem = "fit_test_kit"
        phase_num = 0
    elif "cad/structure" in p or "structure" in p:
        subsystem = "structure"
        phase_num = 1
    elif "cad/gears" in p or "/gears/" in p:
        subsystem = "gears"
        phase_num = 2
    elif "cad/eyes" in p or "/eyes/" in p:
        subsystem = "eyes"
        phase_num = 3
    elif "cad/heart" in p or "cad/organs" in p or "models/" in p or "ribcage" in p or "heart" in p:
        subsystem = "organs_heart"
        phase_num = 4
    elif "cad/pneumatics" in p or "pneumatics" in p or "lung" in p or "throat" in p:
        subsystem = "pneumatics"
        phase_num = 5
    elif "cad/hydraulics" in p or "hydraulics" in p or "pipe" in p:
        subsystem = "hydraulics"
        phase_num = 6
    else:
        subsystem = "other"
        phase_num = 7

    phase_name = dict(PHASE_ORDER)[phase_num]

    # Material assignment
    if (
        "_tpu" in fname
        or "tpu" in fname
        or ("bellows" in fname and not any(k in fname for k in ("base", "platen", "clamp", "ring", "crank")))
        or "gasket" in fname
        or "seal" in fname
        or "diaphragm" in fname
        or "grommet" in fname
        or "wall_spacer_pad" in fname
        or "bumper" in fname
    ):
        material = "TPU 95A"
    elif (
        "_petg" in fname
        or subsystem in ("hydraulics", "pneumatics")
        or any(
            k in fname
            for k in (
                "bracket", "mount", "tray", "raceway", "clamp", "plate1_", "plate2_",
                "carrier", "standoff", "splice", "cleat", "tether", "shim", "adapter",
                "drill_jig", "pipe_clamps", "inserts_holes",
                "backing_plate", "spine_plate", "rocker_b", "comb_r5_r7", "cam_stack",
                "bottom_tie", "sternum_rail", "test_coupon_tolerances", "service_foot",
            )
        )
    ):
        material = "PETG"
    else:
        material = "PLA+"

    # Print settings per material & geometry
    if material == "TPU 95A":
        if "bellows" in fname:
            layer_height = 0.16
            walls = 3
            infill_pct = 100
            infill_pattern = "rectilinear"
            supports = "None"
            orientation = "Upright (pleat axis Z, 3 walls = 1.2mm solid, 100% infill, aligned rear seam, 25-35mm/s)"
        elif "pulse_bulb" in fname:
            layer_height = 0.16
            walls = 2
            infill_pct = 0
            infill_pattern = "gyroid"
            supports = "None"
            orientation = "Upright (pleat axis Z, 2 walls = 0.8mm thin-wall dome, 0% infill, 15-25mm/s, fan 25%)"
        else:
            layer_height = 0.20
            walls = 3
            infill_pct = 20
            infill_pattern = "gyroid"
            supports = "None"
            orientation = "Flat on bed (15-25mm/s, max 3.6 mm3/s flow)"
    elif subsystem == "organs_heart":
        if "mould_block" in fname:
            layer_height = 0.16
            walls = 3
            infill_pct = 10
            infill_pattern = "lightning"
            supports = "None"
            orientation = "Cavity face UP (W29 lightweight shell: 3 walls, 10% lightning infill, 0.12-0.16mm adaptive; wet-sand + filler-primer + Gate G1 before casting)"
        elif "mould_lid" in fname or "press_mould" in fname or "dowel_pins" in fname:
            layer_height = 0.20
            walls = 3
            infill_pct = 10
            infill_pattern = "lightning"
            supports = "None"
            orientation = "Flat bottom down (W29 lightweight shell: 3 walls, 10% lightning infill; support-free)"
        elif "backing_plate" in fname or "clamp_collar" in fname:
            layer_height = 0.20
            walls = 4
            infill_pct = 25
            infill_pattern = "gyroid"
            supports = "None"
            orientation = "Flat on bed (MUST STAY STRONG: M3 nut traps / flange face flat, support-free)"
        else:
            # Canonical W15 ribcage mechanical parts (PETG/PLA+) — MUST STAY STRONG
            layer_height = 0.20
            walls = 4
            infill_pct = 25
            infill_pattern = "gyroid"
            supports = "None"
            orientation = "Flat on bed (MUST STAY STRONG: structural ribcage drive per RIBCAGE.md §3)"
    elif subsystem == "gears" or "gears_m" in fname or "occluding_gear" in fname or "gear_" in fname or "pinion" in fname or "escapement" in fname:
        if "worm" in fname:
            layer_height = 0.12
            walls = 4
            infill_pct = 30
            infill_pattern = "gyroid"
            supports = "None"
            orientation = "Upright (worm axis Z, asymmetric flanks print support-free)"
        elif "static" in fname or "jammed" in fname:
            layer_height = 0.20
            walls = 2
            infill_pct = 10
            infill_pattern = "gyroid"
            supports = "None"
            orientation = "Flat on bed (cosmetic static/fossil gear — W29 lightweight)"
        else:
            layer_height = 0.16
            walls = 4
            infill_pct = 20
            infill_pattern = "gyroid"
            supports = "None"
            orientation = "Flat on bed (hub up, Scarf Joint seam, 0.15mm elephant-foot comp; 4 walls make teeth solid, 20% gyroid + W29 spoke cutouts)"
    elif subsystem == "eyes":
        if "servo_horn" in fname:
            layer_height = 0.12
            walls = 4
            infill_pct = 35
            infill_pattern = "gyroid"
            supports = "None"
            orientation = "Flat on bed (spline hub up)"
        elif "eyeball" in fname or "eyelid" in fname:
            layer_height = 0.12
            walls = 3
            infill_pct = 15
            infill_pattern = "gyroid"
            supports = "Tree (auto, build plate only)" if "eyelid" in fname or "gimbal" in fname else "None"
            orientation = "Iris/dome face up (minimise layer lines on visible sphere)"
        elif "housing" in fname or "yoke" in fname or "arm" in fname:
            layer_height = 0.16
            walls = 3
            infill_pct = 20
            infill_pattern = "gyroid"
            supports = "Tree (auto, build plate only)"
            orientation = "Flattest rear face down"
        else:
            layer_height = 0.16
            walls = 3
            infill_pct = 20
            infill_pattern = "gyroid"
            supports = "None"
            orientation = "Flat on bed"
    elif subsystem == "hydraulics":
        layer_height = 0.16 if ("valve" in fname or "barb" in fname or "junction" in fname or "thumbscrew" in fname) else 0.20
        walls = 4
        infill_pct = 25
        infill_pattern = "gyroid"
        supports = "Tree (auto, build plate only)" if ("tee" in fname or "cross" in fname or "valve_body" in fname) else "None"
        orientation = "Flat on bed (clamps oriented for XY-plane snap flex)"
    elif subsystem == "pneumatics":
        layer_height = 0.16 if ("gear" in fname or "pinion" in fname or "needle" in fname or "valve" in fname) else 0.20
        walls = 4
        infill_pct = 25
        infill_pattern = "gyroid"
        supports = "Tree (auto, build plate only)" if ("manifold" in fname or "chassis" in fname) else "None"
        orientation = "Flat on bed"
    elif subsystem == "structure":
        if fname.startswith("plate1_") or fname.startswith("plate2_"):
            # W29 Lightweighting: 1.6-2.0mm shell, 10% gyroid on the 20 kept layer-plate tiles
            layer_height = 0.20
            walls = 3
            infill_pct = 10
            infill_pattern = "gyroid"
            supports = "None"
            orientation = "Flat on bed (W29 lightweight 1.6-2mm shell: 3 walls, 10% gyroid)"
        elif any(k in fname for k in ("bracket", "mount", "cleat", "tether", "standoff", "carrier", "splice", "adapter")):
            # MUST STAY STRONG: structural brackets, motor mounts, bearing carriers, standoffs, splice keys
            layer_height = 0.20
            walls = 4
            infill_pct = 25
            infill_pattern = "gyroid"
            supports = "None"
            orientation = "Flat on bed (MUST STAY STRONG: structural/bearing/motor hardware)"
        else:
            layer_height = 0.20
            walls = 3
            infill_pct = 15
            infill_pattern = "gyroid"
            supports = "None"
            orientation = "Flat on bed (dovetails/slots facing up)"
    else:
        layer_height = 0.16 if subsystem == "fit_test_kit" else 0.20
        walls = 4
        infill_pct = 25
        infill_pattern = "gyroid"
        supports = "None"
        orientation = "Flat on bed"

    # Domain-specific safety / design / integration flags
    if "french_cleat" in fname:
        flags.append("SAFETY_DO_NOT_USE_FOR_WALL_LOAD: Printed PLA/PETG cleats creep under 12kg in Brisbane heat; use Bunnings Hangman 45kg aluminium cleat (DECISIONS/W4)")
        plate_eligible = False
    if "motor_bracket_n20" in fname:
        flags.append("INTEGRATION_NOTE: Matches W1/Orchestrator GA12-N20 resolution for continuous gear sub-trains")
    if "motor_bracket_25mm" in fname:
        flags.append("INTEGRATION_NOTE: Verify against 37mm Altronics J0064 lung motor (W4) vs 25mm JGA25-370")
    if "eyeball_24mm" in fname:
        flags.append("VERIFY_CABOCHON: Confirm 25mm glass cabochon dome (W3) fits 24mm eyeball socket")
    if "valve" in fname and subsystem == "hydraulics":
        flags.append("HYDRAULIC_SAFETY: Prop valve ONLY — never restrict live peristaltic series loop (W2)")
    if "trapped" in fname and subsystem == "eyes":
        flags.append("OPTIONAL_PENDING_USER_CONFIRM: W26/R2 recommends cutting Trapped Eye (4-eye default) pending user confirmation; kept plated until confirmed")
    elif fname == "anchor_trapped_eye_m2.0_z32_p.stl":
        flags.append("REQUIRED_M2_IDLER: Train M2 primary driven gear (drives upper field + flywheel even in 4-eye default when Trapped Eye optics are omitted per LAYOUT.md)")
    if "mould_block" in fname:
        flags.append("CASTING_GATE_G1: Mandatory wet-sand + filler-primer + matte clear sealer + Gate G1 cure-inhibition test before casting Ecoflex 00-30 (W26/R2 FABRICATION.md §1.2)")
    # W29 Compression Pass mechanisms
    if fname == "mech_tumbling_counter_drum.stl":
        qty = 3
        flags.append("W29_MECHANISM: Print 3x drums for 3-digit tumbling counter at (556, 534)")
    elif fname == "mech_needle_valve_body.stl":
        material = "PETG"
        flags.append("W29_MECHANISM: Inline 4mm capillary needle valve at (312, 512) — bleed/prop valve ONLY, keep open on live peristaltic loop")
    elif fname in ("mech_needle_valve_knob.stl", "mech_flywheel_spoked_d76.stl", "mech_tumbling_counter_frame.stl"):
        flags.append("W29_MECHANISM: Compression pass mechanism (see cad/gears/GEARMAP.md §5)")

    return {
        "subsystem": subsystem,
        "phase_num": phase_num,
        "phase_name": phase_name,
        "material": material,
        "layer_height": layer_height,
        "walls": walls,
        "infill_pct": infill_pct,
        "infill_pattern": infill_pattern,
        "supports": supports,
        "orientation": orientation,
        "qty": qty,
        "flags": flags,
        "plate_eligible": plate_eligible,
    }


def check_bed_fit(ext: Tuple[float, float, float]) -> Tuple[str, List[str]]:
    x, y, z = ext
    flags = []
    if x <= USABLE_X and y <= USABLE_Y and z <= BED_Z:
        return "OK", flags
    if x <= BED_X and y <= BED_Y and z <= BED_Z:
        flags.append("TIGHT_FIT_NEAR_180MM_EDGE")
        return "TIGHT_FIT", flags
    # Check 90-deg or 45-deg XY rotation (or flipping Z)
    dims = sorted([x, y, z])
    if dims[2] <= BED_Z and dims[1] <= BED_Y and dims[0] <= BED_X:
        flags.append("NEEDS_REORIENTATION_TO_FIT_180MM")
        return "ROTATE_TO_FIT", flags
    # Diagonal check on 180x180 bed: thin strip length L, width W fits at 45 deg if (L+W)/sqrt(2) <= 180
    if z <= BED_Z and (x + y) / math.sqrt(2.0) <= USABLE_X:
        flags.append("FITS_AT_45DEG_DIAGONAL_ONLY")
        return "ROTATE_TO_FIT", flags
    flags.append(f"OVERSIZE_EXCEEDS_180MM_CUBE ({x:.1f}x{y:.1f}x{z:.1f}mm) — REDESIGN/SPLIT REQUIRED")
    return "OVERSIZE_REDESIGN", flags


def inspect_stl(abs_path: Path, rel_path: str, source_branch: str) -> PartRecord:
    mesh = trimesh.load(str(abs_path), force="mesh")
    if isinstance(mesh, trimesh.Scene):
        mesh = trimesh.util.concatenate(tuple(mesh.geometry.values()))
    ext = tuple(float(v) for v in mesh.bounding_box.extents)
    vol_cm3 = abs(float(mesh.volume)) / 1000.0
    tris = int(len(mesh.faces))
    watertight = bool(mesh.is_watertight)
    winding_ok = bool(mesh.is_winding_consistent)

    fit_status, fit_flags = check_bed_fit(ext)
    meta = classify_part(rel_path, ext)
    all_flags = list(meta["flags"]) + fit_flags
    if not watertight:
        all_flags.append("NON_WATERTIGHT_NEEDS_REPAIR")
    if not winding_ok:
        all_flags.append("INCONSISTENT_WINDING")
    if fit_status == "OVERSIZE_REDESIGN":
        meta["plate_eligible"] = False

    return PartRecord(
        rel_path=rel_path,
        abs_path=str(abs_path),
        source_branch=source_branch,
        name=abs_path.stem,
        subsystem=meta["subsystem"],
        phase_num=meta["phase_num"],
        phase_name=meta["phase_name"],
        dim_x=round(ext[0], 2),
        dim_y=round(ext[1], 2),
        dim_z=round(ext[2], 2),
        volume_cm3=round(vol_cm3, 2),
        triangles=tris,
        watertight=watertight,
        winding_ok=winding_ok,
        bed_fit=fit_status,
        flags="; ".join(all_flags) if all_flags else "OK",
        plate_eligible=meta["plate_eligible"],
        material=meta["material"],
        layer_height=meta["layer_height"],
        walls=meta["walls"],
        infill_pct=meta["infill_pct"],
        infill_pattern=meta["infill_pattern"],
        supports=meta["supports"],
        orientation=meta["orientation"],
        qty=meta["qty"],
        est_grams=estimate_part_grams(
            vol_cm3, meta["material"], meta["walls"], meta["infill_pct"], meta["infill_pattern"], ext
        ),
    )


@dataclass
class PlacedItem:
    part: PartRecord
    x: float          # bottom-left X on 180x180 bed (mm)
    y: float          # bottom-left Y on 180x180 bed (mm)
    w: float          # placed X footprint (mm)
    h: float          # placed Y footprint (mm)
    rot_z: int        # 0 or 90 degrees


@dataclass
class BuildPlate:
    plate_num: int
    plate_id: str
    phase_num: int
    phase_name: str
    material: str
    layer_height: float
    walls: int
    infill_pct: int
    items: List[PlacedItem]
    est_time_min: float = 0.0
    est_time_str: str = ""
    est_filament_g: float = 0.0
    est_filament_m: float = 0.0
    est_method: str = "volumetric"


def pack_group_into_plates(
    parts: List[PartRecord],
    start_plate_num: int,
    phase_num: int,
    phase_name: str,
    material: str,
) -> List[BuildPlate]:
    """Shelf-based 2D bin-packer for 180x180mm A1 Mini bed with bedslinger small-part cap."""
    # Sort largest footprint first for tighter packing
    ordered = sorted(parts, key=lambda p: max(p.dim_x, p.dim_y) * min(p.dim_x, p.dim_y), reverse=True)
    # Bedslinger safety cap: max 6 gears per plate (per W4 §8), max 10 general parts per plate
    max_items_per_plate = 6 if phase_num == 2 else 10

    plates: List[BuildPlate] = []
    remaining = list(ordered)
    pnum = start_plate_num

    while remaining:
        placed: List[PlacedItem] = []
        shelves: List[List[float]] = []  # [y_start, shelf_h, next_x]
        still_left: List[PartRecord] = []
        tight_fit_solo = False

        for part in remaining:
            if tight_fit_solo or len(placed) >= max_items_per_plate:
                still_left.append(part)
                continue

            # Try 0 deg and 90 deg orientations
            candidates = [(part.dim_x, part.dim_y, 0)]
            if abs(part.dim_x - part.dim_y) > 0.5:
                candidates.append((part.dim_y, part.dim_x, 90))

            did_place = False
            # Try existing shelves first
            for w, h, rot in candidates:
                if w > USABLE_X or h > USABLE_Y:
                    continue
                for sh in shelves:
                    sy, sh_h, sx = sh
                    if h <= sh_h and sx + w <= MARGIN + USABLE_X:
                        placed.append(PlacedItem(part=part, x=sx, y=sy, w=w, h=h, rot_z=rot))
                        sh[2] = sx + w + PART_GAP
                        did_place = True
                        break
                if did_place:
                    break

            # Try opening a new shelf
            if not did_place:
                # Pick orientation with smaller Y height to conserve vertical space
                candidates.sort(key=lambda c: c[1])
                for w, h, rot in candidates:
                    if w > USABLE_X or h > USABLE_Y:
                        continue
                    next_y = MARGIN if not shelves else shelves[-1][0] + shelves[-1][1] + PART_GAP
                    if next_y + h <= MARGIN + USABLE_Y:
                        shelves.append([next_y, h, MARGIN + w + PART_GAP])
                        placed.append(PlacedItem(part=part, x=MARGIN, y=next_y, w=w, h=h, rot_z=rot))
                        did_place = True
                        break

            # Special case: single tight-fit part (172 < dim <= 180) alone on a plate
            if not did_place and not placed and part.dim_x <= BED_X and part.dim_y <= BED_Y:
                ox = (BED_X - part.dim_x) / 2.0
                oy = (BED_Y - part.dim_y) / 2.0
                placed.append(PlacedItem(part=part, x=ox, y=oy, w=part.dim_x, h=part.dim_y, rot_z=0))
                did_place = True
                tight_fit_solo = True

            if not did_place:
                still_left.append(part)

        if not placed:
            # Safety guard against infinite loop on an oversize part
            break

        # Choose representative plate slicer settings (finest layer height & max walls in plate)
        lh = min(it.part.layer_height for it in placed)
        walls = max(it.part.walls for it in placed)
        infill = max(it.part.infill_pct for it in placed)
        pid = f"plate_{pnum:02d}"
        for it in placed:
            it.part.plate_id = pid

        plates.append(
            BuildPlate(
                plate_num=pnum,
                plate_id=pid,
                phase_num=phase_num,
                phase_name=phase_name,
                material=material,
                layer_height=lh,
                walls=walls,
                infill_pct=infill,
                items=placed,
            )
        )
        pnum += 1
        remaining = still_left

    return plates


def export_plate_3mf(plate: BuildPlate, out_path: Path) -> None:
    """Export a spec-compliant 3MF Core 1.2.3 archive compatible with Bambu Studio / OrcaSlicer / PrusaSlicer."""
    ns = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
    ET.register_namespace("", ns)
    model = ET.Element(f"{{{ns}}}model", {"unit": "millimeter", "xml:lang": "en-US"})
    meta = ET.SubElement(model, f"{{{ns}}}metadata", {"name": "Title"})
    meta.text = f"Human on Display — {plate.plate_id} ({plate.material}, {plate.phase_name})"
    resources = ET.SubElement(model, f"{{{ns}}}resources")
    build = ET.SubElement(model, f"{{{ns}}}build")

    for idx, item in enumerate(plate.items, start=1):
        mesh = trimesh.load(item.part.abs_path, force="mesh")
        if isinstance(mesh, trimesh.Scene):
            mesh = trimesh.util.concatenate(tuple(mesh.geometry.values()))

        # Apply 90 deg Z rotation if packed rotated
        if item.rot_z == 90:
            rot_m = trimesh.transformations.rotation_matrix(math.radians(90.0), [0, 0, 1])
            mesh.apply_transform(rot_m)

        # Shift local origin so min corner sits at (0, 0, 0)
        bounds = mesh.bounds
        shift = np.array([-bounds[0][0], -bounds[0][1], -bounds[0][2]])
        mesh.apply_translation(shift)

        obj = ET.SubElement(
            resources,
            f"{{{ns}}}object",
            {"id": str(idx), "name": item.part.name, "type": "model"},
        )
        m_el = ET.SubElement(obj, f"{{{ns}}}mesh")
        verts_el = ET.SubElement(m_el, f"{{{ns}}}vertices")
        for v in mesh.vertices:
            ET.SubElement(
                verts_el,
                f"{{{ns}}}vertex",
                {"x": f"{v[0]:.4f}", "y": f"{v[1]:.4f}", "z": f"{v[2]:.4f}"},
            )
        tris_el = ET.SubElement(m_el, f"{{{ns}}}triangles")
        for f in mesh.faces:
            ET.SubElement(
                tris_el,
                f"{{{ns}}}triangle",
                {"v1": str(int(f[0])), "v2": str(int(f[1])), "v3": str(int(f[2]))},
            )

        # 3MF affine transform: m00 m01 m02 m10 m11 m12 m20 m21 m22 m30 m31 m32
        transform_str = f"1 0 0 0 1 0 0 0 1 {item.x:.3f} {item.y:.3f} 0"
        ET.SubElement(build, f"{{{ns}}}item", {"objectid": str(idx), "transform": transform_str})

    model_xml = ET.tostring(model, encoding="utf-8", xml_declaration=True)
    content_types = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
        '  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
        '  <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
        '</Types>\n'
    ).encode("utf-8")
    rels = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        '  <Relationship Target="/3D/3dmodel.model" Id="rel0" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
        '</Relationships>\n'
    ).encode("utf-8")

    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("3D/3dmodel.model", model_xml)


def parse_slicer_time_minutes(time_str: str) -> float:
    total = 0.0
    for val, unit in re.findall(r"(\d+)\s*([dhms])", time_str):
        v = float(val)
        if unit == "d":
            total += v * 1440.0
        elif unit == "h":
            total += v * 60.0
        elif unit == "m":
            total += v
        elif unit == "s":
            total += v / 60.0
    return total


def format_minutes(mins: float) -> str:
    h = int(mins // 60)
    m = int(round(mins % 60))
    if m == 60:
        h += 1
        m = 0
    return f"{h}h {m:02d}m" if h > 0 else f"{m}m"


def slice_plate_headless(plate: BuildPlate, threemf_path: Path) -> None:
    """Run headless PrusaSlicer with A1 Mini speeds/flow caps to get real print time & filament."""
    density = DENSITY[plate.material]
    # Realistic Bambu Lab A1 Mini speeds & accelerations (conservative for quiet/accurate mechanical parts)
    if plate.material == "TPU 95A":
        perim_spd, ext_spd, inf_spd, solid_spd, top_spd, first_spd, travel_spd, accel, max_vol = (
            28, 22, 30, 28, 22, 20, 200, 2500, 3.6
        )
    elif plate.material == "PETG":
        perim_spd, ext_spd, inf_spd, solid_spd, top_spd, first_spd, travel_spd, accel, max_vol = (
            120, 80, 160, 140, 100, 45, 350, 5000, 12.0
        )
    else:  # PLA+
        perim_spd, ext_spd, inf_spd, solid_spd, top_spd, first_spd, travel_spd, accel, max_vol = (
            140, 80, 200, 160, 120, 50, 400, 6000, 16.0
        )

    with tempfile.NamedTemporaryFile(suffix=".gcode", delete=False) as tf:
        gcode_path = tf.name

    fill_pattern = "rectilinear" if plate.infill_pct >= 100 else "gyroid"
    cmd = [
        "prusa-slicer",
        "--export-gcode",
        "--dont-arrange",
        f"--layer-height={plate.layer_height}",
        f"--perimeters={plate.walls}",
        f"--fill-density={plate.infill_pct}%",
        f"--fill-pattern={fill_pattern}",
        "--nozzle-diameter=0.4",
        "--filament-diameter=1.75",
        f"--filament-density={density}",
        "--bed-shape=0x0,180x0,180x180,0x180",
        f"--perimeter-speed={perim_spd}",
        f"--external-perimeter-speed={ext_spd}",
        f"--infill-speed={inf_spd}",
        f"--solid-infill-speed={solid_spd}",
        f"--top-solid-infill-speed={top_spd}",
        f"--first-layer-speed={first_spd}",
        f"--gap-fill-speed={ext_spd}",
        f"--bridge-speed={min(50, ext_spd)}",
        f"--travel-speed={travel_spd}",
        f"--default-acceleration={accel}",
        f"--perimeter-acceleration={accel}",
        f"--infill-acceleration={accel}",
        f"--max-volumetric-speed={max_vol}",
        "-o", gcode_path,
        str(threemf_path),
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if res.returncode == 0 and os.path.exists(gcode_path):
            with open(gcode_path, "r", encoding="utf-8", errors="ignore") as f:
                tail = f.read()[-8000:]
            m_time = re.search(r"estimated printing time \(normal mode\)\s*=\s*(.+)", tail)
            m_cm3 = re.search(r"filament used \[cm3\]\s*=\s*([0-9.]+)", tail)
            m_mm = re.search(r"filament used \[mm\]\s*=\s*([0-9.]+)", tail)
            if m_time and m_cm3:
                mins = parse_slicer_time_minutes(m_time.group(1).strip())
                cm3 = float(m_cm3.group(1))
                mm = float(m_mm.group(1)) if m_mm else (cm3 * 1000.0 / (math.pi * (1.75 / 2) ** 2))
                plate.est_time_min = round(mins, 1)
                plate.est_time_str = format_minutes(mins)
                plate.est_filament_g = round(cm3 * density, 1)
                plate.est_filament_m = round(mm / 1000.0, 2)
                plate.est_method = "prusa-slicer"
                return
    except Exception:
        pass
    finally:
        if os.path.exists(gcode_path):
            os.remove(gcode_path)

    # Volumetric fallback if headless slicer fails — uses per-part W29 shell/infill/lightning mass model
    grams = sum(it.part.est_grams for it in plate.items)
    cm3 = grams / density
    g_per_hr = {"PLA+": 28.0, "PETG": 24.0, "TPU 95A": 11.0}[plate.material]
    mins = max(15.0, (grams / g_per_hr) * 60.0)
    plate.est_time_min = round(mins, 1)
    plate.est_time_str = format_minutes(mins)
    plate.est_filament_g = round(grams, 1)
    plate.est_filament_m = round((cm3 * 1000.0 / (math.pi * (1.75 / 2) ** 2)) / 1000.0, 2)
    plate.est_method = "w29_shell_model"


def export_plate_svg(plate: BuildPlate, out_path: Path) -> None:
    """Export a clean 180x180mm top-down SVG build plate diagram."""
    scale = 3.0  # 180mm -> 540px
    pad_l, pad_t, pad_r, pad_b = 40, 65, 25, 45
    w_px = int(BED_X * scale + pad_l + pad_r)
    h_px = int(BED_Y * scale + pad_t + pad_b)
    mat_col = MAT_COLOR.get(plate.material, "#334155")

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_px}" height="{h_px}" viewBox="0 0 {w_px} {h_px}">',
        '<rect width="100%" height="100%" fill="#0f172a"/>',
        f'<text x="{pad_l}" y="26" fill="#f8fafc" font-family="sans-serif" font-size="16" font-weight="bold">'
        f'{plate.plate_id.upper()} — {plate.phase_name}</text>',
        f'<text x="{pad_l}" y="46" fill="#cbd5e1" font-family="sans-serif" font-size="12">'
        f'Material: {plate.material} | {plate.layer_height}mm layers, {plate.walls} walls, {plate.infill_pct}% gyroid | '
        f'Est: {plate.est_time_str}, {plate.est_filament_g:.1f}g ({plate.est_method})</text>',
        # Bed outer 180x180
        f'<rect x="{pad_l}" y="{pad_t}" width="{BED_X*scale}" height="{BED_Y*scale}" '
        f'fill="#1e293b" stroke="#64748b" stroke-width="2"/>',
        # Safe usable area 172x172
        f'<rect x="{pad_l + MARGIN*scale}" y="{pad_t + MARGIN*scale}" '
        f'width="{USABLE_X*scale}" height="{USABLE_Y*scale}" '
        f'fill="none" stroke="#475569" stroke-dasharray="6,4" stroke-width="1"/>',
    ]
    # 30mm grid lines
    for g in range(30, 180, 30):
        gx = pad_l + g * scale
        gy = pad_t + (BED_Y - g) * scale
        lines.append(f'<line x1="{gx}" y1="{pad_t}" x2="{gx}" y2="{pad_t + BED_Y*scale}" stroke="#334155" stroke-width="0.6"/>')
        lines.append(f'<line x1="{pad_l}" y1="{gy}" x2="{pad_l + BED_X*scale}" y2="{gy}" stroke="#334155" stroke-width="0.6"/>')

    # Placed parts (SVG Y is inverted relative to bed Y)
    for it in plate.items:
        rx = pad_l + it.x * scale
        ry = pad_t + (BED_Y - (it.y + it.h)) * scale
        rw = it.w * scale
        rh = it.h * scale
        lines.append(
            f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{rw:.1f}" height="{rh:.1f}" '
            f'fill="{mat_col}" fill-opacity="0.35" stroke="{mat_col}" stroke-width="1.8" rx="3"/>'
        )
        cx = rx + rw / 2.0
        cy = ry + rh / 2.0
        label = it.part.name if len(it.part.name) <= 24 else it.part.name[:21] + "..."
        rot_tag = " [90°]" if it.rot_z == 90 else ""
        lines.append(
            f'<text x="{cx:.1f}" y="{cy - 3:.1f}" fill="#f8fafc" font-family="monospace" '
            f'font-size="9.5" text-anchor="middle">{label}</text>'
        )
        lines.append(
            f'<text x="{cx:.1f}" y="{cy + 10:.1f}" fill="#cbd5e1" font-family="sans-serif" '
            f'font-size="8.5" text-anchor="middle">{it.w:.0f}×{it.h:.0f}×{it.part.dim_z:.0f}mm{rot_tag}</text>'
        )

    lines.append(
        f'<text x="{pad_l}" y="{pad_t + BED_Y*scale + 24}" fill="#94a3b8" font-family="sans-serif" font-size="11">'
        f'Bambu Lab A1 Mini (180 × 180 × 180 mm) — 4 mm safe margin dashed — {len(plate.items)} parts</text>'
    )
    lines.append("</svg>")
    out_path.write_text("\n".join(lines), encoding="utf-8")


def export_plate_json(plate: BuildPlate, out_path: Path) -> None:
    data = {
        "plate_id": plate.plate_id,
        "plate_num": plate.plate_num,
        "printer": "Bambu Lab A1 Mini (180x180x180mm)",
        "phase_num": plate.phase_num,
        "phase_name": plate.phase_name,
        "material": plate.material,
        "settings": {
            "nozzle_mm": 0.4,
            "layer_height_mm": plate.layer_height,
            "wall_loops": plate.walls,
            "infill_pct": plate.infill_pct,
            "infill_pattern": "rectilinear" if plate.infill_pct >= 100 else "gyroid",
        },
        "estimate": {
            "time_minutes": plate.est_time_min,
            "time_formatted": plate.est_time_str,
            "filament_grams": plate.est_filament_g,
            "filament_meters": plate.est_filament_m,
            "method": plate.est_method,
        },
        "parts": [
            {
                "name": it.part.name,
                "rel_path": it.part.rel_path,
                "source_branch": it.part.source_branch,
                "bed_x_mm": round(it.x, 2),
                "bed_y_mm": round(it.y, 2),
                "footprint_x_mm": round(it.w, 2),
                "footprint_y_mm": round(it.h, 2),
                "height_z_mm": it.part.dim_z,
                "rot_z_deg": it.rot_z,
                "supports": it.part.supports,
                "orientation": it.part.orientation,
            }
            for it in plate.items
        ],
    }
    out_path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def discover_stls(repo_root: Path, staging_root: Optional[Path]) -> List[Tuple[Path, str, str]]:
    """Return list of (abs_path, rel_path, source_branch) deduplicated by rel_path."""
    found = {}
    # 1. Local repo (cad/, models/, print/fit_test_kit/)
    for sub in ("print/fit_test_kit", "cad", "models"):
        d = repo_root / sub
        if d.exists():
            for p in sorted(d.rglob("*.stl")):
                rel = str(p.relative_to(repo_root))
                found[rel] = (p, rel, "local/main")

    # 2. Optional staged remote branches (only adds paths not already in main)
    if staging_root and staging_root.exists():
        for bdir in sorted(staging_root.iterdir()):
            if not bdir.is_dir():
                continue
            bname = bdir.name
            for sub in ("cad", "models"):
                d = bdir / sub
                if d.exists():
                    for p in sorted(d.rglob("*.stl")):
                        rel = str(p.relative_to(bdir))
                        if rel not in found:
                            found[rel] = (p, rel, f"origin/{bname}")

    return [found[k] for k in sorted(found.keys())]


def main() -> int:
    parser = argparse.ArgumentParser(description="HUMAN ON DISPLAY — A1 Mini Print Pipeline (W27 Regen)")
    parser.add_argument("--repo", default=".", help="Repo root")
    parser.add_argument("--staging", default=None, help="Optional dir with extracted unmerged worker branches")
    parser.add_argument("--skip-slicer", action="store_true", help="Skip headless PrusaSlicer (use volumetric)")
    args = parser.parse_args()

    repo_root = Path(args.repo).resolve()
    staging_root = Path(args.staging).resolve() if args.staging else None
    out_print = repo_root / "print"
    out_plates = out_print / "plates"
    out_plates.mkdir(parents=True, exist_ok=True)

    # Clear old plate files
    for old in out_plates.glob("plate_*.*"):
        old.unlink()

    stl_entries = discover_stls(repo_root, staging_root)
    print(f"[W27] Discovered {len(stl_entries)} unique STL files.")

    records: List[PartRecord] = []
    for abs_p, rel_p, branch in stl_entries:
        rec = inspect_stl(abs_p, rel_p, branch)
        records.append(rec)

    # Group plate-eligible parts by (phase_num, material); sub-group TPU by slicer profile
    # so thin-wall 0%-infill parts (e.g. 07_pulse_bulb_tpu) never inherit gasket walls/infill
    plates: List[BuildPlate] = []
    next_pnum = 1
    for pnum, pname in PHASE_ORDER:
        for mat in ("PLA+", "PETG", "TPU 95A"):
            group = [r for r in records if r.plate_eligible and r.phase_num == pnum and r.material == mat]
            if not group:
                continue
            if mat == "TPU 95A":
                subgroups = {}
                for r in group:
                    key = (r.layer_height, r.walls, r.infill_pct)
                    subgroups.setdefault(key, []).append(r)
                for key in sorted(subgroups.keys(), reverse=True):
                    new_plates = pack_group_into_plates(subgroups[key], next_pnum, pnum, pname, mat)
                    plates.extend(new_plates)
                    next_pnum += len(new_plates)
            else:
                new_plates = pack_group_into_plates(group, next_pnum, pnum, pname, mat)
                plates.extend(new_plates)
                next_pnum += len(new_plates)

    print(f"[W27] Packed into {len(plates)} A1 Mini build plates. Exporting 3MF + slicing...")

    for pl in plates:
        p_3mf = out_plates / f"{pl.plate_id}.3mf"
        p_svg = out_plates / f"{pl.plate_id}.svg"
        p_json = out_plates / f"{pl.plate_id}.json"
        export_plate_3mf(pl, p_3mf)
        if not args.skip_slicer:
            slice_plate_headless(pl, p_3mf)
        else:
            # Per-part shell/infill/lightning volumetric model
            density = DENSITY[pl.material]
            pl.est_filament_g = round(sum(it.part.est_grams for it in pl.items), 1)
            cm3 = pl.est_filament_g / density
            pl.est_filament_m = round((cm3 * 1000.0 / (math.pi * (1.75 / 2) ** 2)) / 1000.0, 2)
            pl.est_time_min = round(max(15.0, (pl.est_filament_g / 25.0) * 60.0), 1)
            pl.est_time_str = format_minutes(pl.est_time_min)
            pl.est_method = "w29_shell_model"
        export_plate_svg(pl, p_svg)
        export_plate_json(pl, p_json)
        print(
            f"  {pl.plate_id}: {len(pl.items):2d} parts | {pl.material:7s} | "
            f"{pl.est_time_str:>8s} | {pl.est_filament_g:6.1f}g ({pl.est_method})"
        )

    # Write inventory.csv
    csv_path = out_print / "inventory.csv"
    fields = [
        "rel_path", "source_branch", "subsystem", "phase_name", "plate_id",
        "dim_x", "dim_y", "dim_z", "volume_cm3", "est_grams", "triangles",
        "watertight", "winding_ok", "bed_fit", "material",
        "layer_height", "walls", "infill_pct", "infill_pattern",
        "supports", "orientation", "qty", "flags",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in records:
            d = asdict(r)
            w.writerow({k: d[k] for k in fields})

    # Write INVENTORY.md
    inv_md = out_print / "INVENTORY.md"
    flagged = [r for r in records if r.flags != "OK"]
    oversize = [r for r in records if r.bed_fit == "OVERSIZE_REDESIGN"]
    non_wt = [r for r in records if not r.watertight]
    excluded = [r for r in records if not r.plate_eligible]
    md_lines = [
        "# Master Print Inventory — HUMAN ON DISPLAY (Bambu Lab A1 Mini)",
        "",
        f"- **Total STLs catalogued:** {len(records)}",
        f"- **Plate-eligible printable parts:** {sum(1 for r in records if r.plate_eligible)}",
        f"- **Excluded from build plates (real-materials, reference, superseded, optional):** {len(excluded)}",
        f"- **Watertight / Manifold:** {sum(1 for r in records if r.watertight)} / {len(records)}",
        f"- **Oversize (>180 mm cube, needs split/redesign):** {len(oversize)}",
        f"- **Flagged parts (safety, integration, reference, exclusion, or fit notes):** {len(flagged)}",
        "",
    ]
    if flagged:
        md_lines += [
            "## Flagged Parts Requiring Attention",
            "",
            "| File | Dimensions (mm) | Bed Fit | Watertight | Flags |",
            "|---|---|---|---|---|",
        ]
        for r in flagged:
            md_lines.append(
                f"| `{r.rel_path}` | {r.dim_x}×{r.dim_y}×{r.dim_z} | {r.bed_fit} | "
                f"{'PASS' if r.watertight else 'FAIL'} | {r.flags} |"
            )
        md_lines.append("")

    md_lines += [
        "## Complete STL Catalogue",
        "",
        "| File | Branch | Plate | Dims (X×Y×Z mm) | Fit | WT | Material | Settings (LH/W/Inf) | Supports |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in records:
        pl_lbl = r.plate_id if r.plate_id else "*(skip)*"
        wt_lbl = "PASS" if r.watertight else "**FAIL**"
        md_lines.append(
            f"| `{r.rel_path}` | `{r.source_branch}` | {pl_lbl} | "
            f"{r.dim_x}×{r.dim_y}×{r.dim_z} | {r.bed_fit} | {wt_lbl} | {r.material} | "
            f"{r.layer_height}mm / {r.walls}w / {r.infill_pct}% | {r.supports} |"
        )
    inv_md.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    # Write PLATES.md and plates_summary.json
    tot_min = sum(p.est_time_min for p in plates)
    tot_g = sum(p.est_filament_g for p in plates)
    tot_m = sum(p.est_filament_m for p in plates)
    by_mat = {}
    for mat in ("PLA+", "PETG", "TPU 95A"):
        mp = [p for p in plates if p.material == mat]
        by_mat[mat] = {
            "plates": len(mp),
            "parts": sum(len(p.items) for p in mp),
            "time_min": round(sum(p.est_time_min for p in mp), 1),
            "time_str": format_minutes(sum(p.est_time_min for p in mp)),
            "filament_g": round(sum(p.est_filament_g for p in mp), 1),
            "filament_m": round(sum(p.est_filament_m for p in mp), 2),
        }

    summary = {
        "printer": "Bambu Lab A1 Mini (180x180x180mm, 0.4mm nozzle)",
        "total_stls": len(records),
        "printable_stls": sum(1 for r in records if r.plate_eligible),
        "excluded_stls": len(excluded),
        "total_plates": len(plates),
        "total_time_min": round(tot_min, 1),
        "total_time_str": format_minutes(tot_min),
        "total_filament_g": round(tot_g, 1),
        "total_filament_m": round(tot_m, 2),
        "by_material": by_mat,
        "plates": [
            {
                "plate_id": p.plate_id,
                "phase": p.phase_name,
                "material": p.material,
                "part_count": len(p.items),
                "layer_height": p.layer_height,
                "walls": p.walls,
                "infill_pct": p.infill_pct,
                "time_min": p.est_time_min,
                "time_str": p.est_time_str,
                "filament_g": p.est_filament_g,
                "filament_m": p.est_filament_m,
                "method": p.est_method,
            }
            for p in plates
        ],
    }
    (out_plates / "plates_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    pl_md = [
        "# Build Plate Schedule & Print Estimates — Bambu Lab A1 Mini",
        "",
        f"- **Total build plates:** {len(plates)} (1-of-each unique STL; multi-copy structural parts like frame segments & standoffs noted in `PRINTING.md`)",
        f"- **Total estimated print time:** **{format_minutes(tot_min)}** ({tot_min/60:.1f} hours)",
        f"- **Total estimated filament:** **{tot_g:.1f} g** ({tot_g/1000:.2f} kg, {tot_m:.1f} m)",
        "",
        "## Filament & Time Totals by Material",
        "",
        "| Material | Plates | Parts | Est. Time | Filament (g) | Spools (1 kg) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for mat, s in by_mat.items():
        spools = math.ceil(s["filament_g"] / 850.0) if s["filament_g"] > 0 else 0
        pl_md.append(
            f"| **{mat}** | {s['plates']} | {s['parts']} | {s['time_str']} | {s['filament_g']:.1f} g | {spools} |"
        )
    pl_md += [
        "",
        "## Numbered Build Plates (Print in Order)",
        "",
        "| Plate | Phase | Material | Parts | Settings | Est. Time | Filament | Files |",
        "|---|---|---|---:|---|---:|---:|---|",
    ]
    for p in plates:
        pl_md.append(
            f"| **{p.plate_id}** | {p.phase_name} | {p.material} | {len(p.items)} | "
            f"{p.layer_height}mm / {p.walls}w / {p.infill_pct}% | {p.est_time_str} | "
            f"{p.est_filament_g:.1f} g | `plates/{p.plate_id}.3mf`, `.svg`, `.json` |"
        )
    (out_print / "PLATES.md").write_text("\n".join(pl_md) + "\n", encoding="utf-8")

    print(f"[W27] DONE: {len(plates)} plates, {format_minutes(tot_min)}, {tot_g:.1f}g total.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
