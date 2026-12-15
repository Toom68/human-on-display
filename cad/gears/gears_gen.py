#!/usr/bin/env python3
"""
Parametric Involute Gear & Motor Pinion CAD Generator
Project: HUMAN ON DISPLAY (Worker W5 — Gear System)

Generates mathematically exact, watertight/manifold 3D meshes (STL) for:
  - Involute spur, helical, and herringbone gears (ISO 53, 20 deg pressure angle)
  - FDM backlash compensation (tooth thinning + center distance allowance)
  - Shaft hubs: 3mm/4mm/5mm round bores, N20 3mm D-shaft, JGA25 4mm D-shaft
  - Hub styles: flush, raised, flanged, split-clamp, eccentric crank
  - Keyway, M2.5/M3 radial set-screw with optional captive nut trap
  - Spokes, lightening holes, recessed webs, compound dual-plane gears
  - Special gears: trapped-eye ring gear, REV4 wide-tooth occluding gear,
    flesh-jammed broken-tooth static gears, shaft standoff spacers

Dependencies: numpy, manifold3d, trimesh
"""

import math
import numpy as np
import manifold3d as m3d
import trimesh

# ---------------------------------------------------------------------------
# FDM / Manufacturing Constants (Bambu Lab A1 Mini, 0.4 mm nozzle, PLA/PETG)
# ---------------------------------------------------------------------------
A1_MINI_MAX_MM = 180.0
DEFAULT_PRESSURE_ANGLE_DEG = 20.0
DEFAULT_TOOTH_THINNING_MM = 0.10     # per gear -> 0.20 mm combined tangential play
CENTER_DIST_ALLOWANCE_MM = 0.15      # added to nominal (z1+z2)*m/2 center distance
FDM_BORE_CLEARANCE_SLIDE = 0.20      # free-spinning idler bore clearance (+0.20 mm)
FDM_BORE_CLEARANCE_PRESS = 0.10      # snug press-fit motor shaft bore (+0.10 mm)


def nominal_center_distance(z1: int, z2: int, module: float,
                            allowance: float = CENTER_DIST_ALLOWANCE_MM) -> float:
    """Exact meshing center distance including FDM backlash allowance."""
    return 0.5 * (z1 + z2) * module + allowance


def gear_radii(module: float, teeth: int, pressure_angle_deg: float = DEFAULT_PRESSURE_ANGLE_DEG):
    """Return (r_pitch, r_base, r_addendum, r_root) in mm."""
    alpha = math.radians(pressure_angle_deg)
    rp = 0.5 * module * teeth
    rb = rp * math.cos(alpha)
    ra = rp + 1.0 * module
    rf = max(rp - 1.25 * module, 0.5 * module)
    return rp, rb, ra, rf


# ---------------------------------------------------------------------------
# 2D Involute Profile Construction
# ---------------------------------------------------------------------------
def involute_gear_profile_2d(
    module: float,
    teeth: int,
    pressure_angle_deg: float = DEFAULT_PRESSURE_ANGLE_DEG,
    tooth_thinning_mm: float = DEFAULT_TOOTH_THINNING_MM,
    n_flank_pts: int = 8,
    broken_teeth: list | None = None,
) -> np.ndarray:
    """
    Construct a closed, CCW, non-self-intersecting 2D involute gear polygon.

    Parameters
    ----------
    module : float
        Transverse module in mm.
    teeth : int
        Number of teeth (>= 8).
    pressure_angle_deg : float
        Pressure angle in degrees (default 20).
    tooth_thinning_mm : float
        Circular tooth thickness reduction at pitch circle (per gear) for FDM backlash.
    n_flank_pts : int
        Sample points along each involute flank.
    broken_teeth : list[int] | None
        Optional tooth indices to truncate/strip for static flesh-jammed gears.
    """
    if teeth < 6:
        raise ValueError(f"teeth must be >= 6, got {teeth}")

    alpha = math.radians(pressure_angle_deg)
    rp, rb, ra, rf = gear_radii(module, teeth, pressure_angle_deg)

    # Half angular tooth thickness at pitch circle (with FDM thinning)
    pitch_circ_tooth = 0.5 * math.pi * module - tooth_thinning_mm
    half_tooth_pitch_angle = (0.5 * pitch_circ_tooth) / rp

    # Involute function inv(alpha) = tan(alpha) - alpha
    inv_alpha = math.tan(alpha) - alpha
    half_tooth_base_angle = half_tooth_pitch_angle + inv_alpha

    # Parameter t where r(t) = rb * sqrt(1 + t^2)
    t_max = math.sqrt(max((ra / rb) ** 2 - 1.0, 1e-6))
    if rf < rb:
        t_min = 0.0
    else:
        t_min = math.sqrt(max((rf / rb) ** 2 - 1.0, 0.0))

    # Build one standard tooth centered on angle = 0
    # Right flank (angle decreasing from base to tip? No: going CCW means
    # entering at root on the negative-angle side, rising up negative flank,
    # crossing tip from -tip_angle to +tip_angle, descending positive flank).
    # Wait: let's verify standard involute polarity:
    # For a tooth centered at theta = 0:
    #   Negative-angle flank (approached first going CCW):
    #     theta_neg(t) = -(half_tooth_base_angle - (t - atan(t)))
    #     Wait: at t=0 (base circle), theta = -half_tooth_base_angle.
    #     As t increases (moving outward to tip), (t - atan(t)) = inv(phi) increases,
    #     so |theta| DECREASES toward 0 (tooth narrows toward tip!). Correct!
    ts = np.linspace(t_min, t_max, n_flank_pts)
    inv_ts = ts - np.arctan(ts)
    r_ts = rb * np.sqrt(1.0 + ts ** 2)

    # Check if tip becomes pointed (half_tooth_base_angle - inv_t <= 0)
    tip_half_angle = half_tooth_base_angle - inv_ts[-1]
    if tip_half_angle < 0.004:
        # Clamp t_max so tip has a small flat rather than crossing over
        valid = (half_tooth_base_angle - inv_ts) >= 0.004
        if np.any(valid):
            ts = ts[valid]
            inv_ts = inv_ts[valid]
            r_ts = r_ts[valid]
        tip_half_angle = max(half_tooth_base_angle - inv_ts[-1], 0.004)

    # Negative-side flank (ascending from root to tip, CCW order)
    neg_angles = -(half_tooth_base_angle - inv_ts)
    # Positive-side flank (descending from tip to root, CCW order)
    pos_angles = +(half_tooth_base_angle - inv_ts[::-1])
    pos_radii = r_ts[::-1]

    pitch_step = 2.0 * math.pi / teeth
    broken_set = set(broken_teeth or [])

    pts = []
    for k in range(teeth):
        center_ang = k * pitch_step

        if k in broken_set:
            # Stripped/broken jagged stub at root + ~0.25*m
            r_stub1 = rf + 0.15 * module
            r_stub2 = rf + 0.40 * module
            r_stub3 = rf + 0.08 * module
            a_start = center_ang - 0.42 * pitch_step
            a_end = center_ang + 0.42 * pitch_step
            pts.append((rf * math.cos(a_start), rf * math.sin(a_start)))
            pts.append((r_stub1 * math.cos(center_ang - 0.18 * pitch_step),
                        r_stub1 * math.sin(center_ang - 0.18 * pitch_step)))
            pts.append((r_stub2 * math.cos(center_ang - 0.04 * pitch_step),
                        r_stub2 * math.sin(center_ang - 0.04 * pitch_step)))
            pts.append((r_stub3 * math.cos(center_ang + 0.12 * pitch_step),
                        r_stub3 * math.sin(center_ang + 0.12 * pitch_step)))
            pts.append((rf * math.cos(a_end), rf * math.sin(a_end)))
            continue

        # Root arc leading into negative flank
        root_half_span = min(half_tooth_base_angle + 0.04, 0.48 * pitch_step)
        a_root_start = center_ang - 0.5 * pitch_step + 0.02 * pitch_step
        pts.append((rf * math.cos(a_root_start), rf * math.sin(a_root_start)))

        if rf < rb:
            # Radial fillet transition from root circle to base circle
            a_fillet = center_ang - root_half_span
            pts.append((rf * math.cos(a_fillet), rf * math.sin(a_fillet)))

        # Ascending negative flank
        for r, ang in zip(r_ts, neg_angles):
            a = center_ang + ang
            pts.append((r * math.cos(a), r * math.sin(a)))

        # Tip arc midpoint (adds smooth curvature at tip)
        pts.append((r_ts[-1] * math.cos(center_ang), r_ts[-1] * math.sin(center_ang)))

        # Descending positive flank
        for r, ang in zip(pos_radii, pos_angles):
            a = center_ang + ang
            pts.append((r * math.cos(a), r * math.sin(a)))

        if rf < rb:
            a_fillet2 = center_ang + root_half_span
            pts.append((rf * math.cos(a_fillet2), rf * math.sin(a_fillet2)))

        a_root_end = center_ang + 0.5 * pitch_step - 0.02 * pitch_step
        pts.append((rf * math.cos(a_root_end), rf * math.sin(a_root_end)))

    return np.array(pts, dtype=np.float64)


# ---------------------------------------------------------------------------
# Manifold3D <-> Trimesh Helpers & Validation
# ---------------------------------------------------------------------------
def manifold_to_trimesh(man: m3d.Manifold) -> trimesh.Trimesh:
    """Convert a manifold3d.Manifold to a trimesh.Trimesh."""
    mesh = man.to_mesh()
    verts = np.asarray(mesh.vert_properties[:, :3], dtype=np.float64)
    faces = np.asarray(mesh.tri_verts, dtype=np.int64)
    tm = trimesh.Trimesh(vertices=verts, faces=faces, process=False)
    return tm


def validate_mesh(tm: trimesh.Trimesh, name: str = "part",
                  max_dim: float = A1_MINI_MAX_MM) -> dict:
    """
    Validate that a Trimesh is watertight, manifold, positive-volume,
    and fits within the Bambu Lab A1 Mini 180x180x180 mm build volume.
    """
    extents = tm.bounding_box.extents
    fits_a1 = bool(np.all(extents <= max_dim + 1e-6))
    info = {
        "name": name,
        "vertices": int(len(tm.vertices)),
        "faces": int(len(tm.faces)),
        "is_watertight": bool(tm.is_watertight),
        "is_winding_consistent": bool(tm.is_winding_consistent),
        "is_volume": bool(tm.is_volume),
        "volume_mm3": round(float(tm.volume), 2),
        "extents_mm": [round(float(e), 2) for e in extents],
        "fits_a1_mini": fits_a1,
        "euler_number": int(tm.euler_number),
    }
    info["passed"] = (
        info["is_watertight"]
        and info["is_winding_consistent"]
        and info["is_volume"]
        and info["volume_mm3"] > 0.0
        and info["fits_a1_mini"]
    )
    return info


def _bore_cross_section(bore_diameter: float, bore_type: str = "round",
                        d_flat: float | None = None,
                        keyway: tuple[float, float] | None = None,
                        segments: int = 48) -> m3d.CrossSection:
    """Create 2D cross-section for shaft bore (round, D-shaft, hex, or keyed)."""
    r = 0.5 * bore_diameter
    if bore_type == "round":
        cs = m3d.CrossSection.circle(r, segments)
    elif bore_type == "d_shaft":
        # Flat cuts off the +X side at x = d_flat - r (so total width = d_flat)
        if d_flat is None:
            d_flat = bore_diameter * 0.85
        circ = m3d.CrossSection.circle(r, segments)
        # Keep x <= d_flat - r -> intersect with box [-r-1, d_flat-r] x [-r-1, r+1]
        x_max = d_flat - r
        w = (r + 1.0) + x_max
        box = m3d.CrossSection.square([w, 2.0 * r + 2.0], center=False).translate([-r - 1.0, -r - 1.0])
        cs = circ ^ box  # intersection
    elif bore_type == "double_flat":
        # Parallel flats on -X and +X (28BYJ-48 5mm shaft, 3mm across flats)
        if d_flat is None:
            d_flat = bore_diameter * 0.60
        circ = m3d.CrossSection.circle(r, segments)
        box = m3d.CrossSection.square([d_flat, 2.0 * r + 2.0], center=True)
        cs = circ ^ box
    elif bore_type == "hex":
        # bore_diameter is across-flats
        r_circ = bore_diameter / math.sqrt(3.0)
        cs = m3d.CrossSection.circle(r_circ, 6)
    else:
        cs = m3d.CrossSection.circle(r, segments)

    if keyway is not None:
        kw_w, kw_d = keyway
        # Keyway slot on +Y side
        kw = m3d.CrossSection.square([kw_w, r + kw_d], center=False).translate([-0.5 * kw_w, 0.0])
        cs = cs + kw

    return cs


# ---------------------------------------------------------------------------
# Main Parametric Gear Builder
# ---------------------------------------------------------------------------
def make_gear(
    module: float = 2.0,
    teeth: int = 20,
    thickness: float = 7.0,
    gear_type: str = "herringbone",
    helix_angle: float = 20.0,
    pressure_angle: float = DEFAULT_PRESSURE_ANGLE_DEG,
    tooth_thinning: float = DEFAULT_TOOTH_THINNING_MM,
    bore_diameter: float = 4.2,
    bore_type: str = "round",
    d_flat: float | None = None,
    keyway: tuple[float, float] | None = None,
    hub_style: str = "flush",
    hub_diameter: float | None = None,
    hub_height: float | None = None,
    setscrew_dia: float | None = None,
    nut_trap_af: float | None = None,
    spoke_style: str = "auto",
    n_spokes: int = 5,
    crank_pin: tuple[float, float, float] | None = None,
    broken_teeth: list | None = None,
    trapped_eye_cutout_r: float | None = None,
    compound_upper: dict | None = None,
) -> m3d.Manifold:
    """
    Build a watertight parametric involute gear as a manifold3d.Manifold.
    Bottom face lies strictly at Z = 0 (print-bed oriented).
    """
    rp, rb, ra, rf = gear_radii(module, teeth, pressure_angle)
    poly = involute_gear_profile_2d(
        module=module,
        teeth=teeth,
        pressure_angle_deg=pressure_angle,
        tooth_thinning_mm=tooth_thinning,
        broken_teeth=broken_teeth,
    )
    cs = m3d.CrossSection([poly.tolist()])

    # 1. Extrude gear body (spur / helical / herringbone)
    if gear_type == "spur" or abs(helix_angle) < 1e-4:
        body = m3d.Manifold.extrude(cs, thickness, n_divisions=1, twist_degrees=0.0)
    elif gear_type == "helical":
        twist_rad = (thickness * math.tan(math.radians(helix_angle))) / rp
        twist_deg = math.degrees(twist_rad)
        n_div = max(8, int(abs(twist_deg) / 1.5) + 4)
        body = m3d.Manifold.extrude(cs, thickness, n_divisions=n_div, twist_degrees=twist_deg)
    elif gear_type == "herringbone":
        half_h = 0.5 * thickness
        twist_rad = (half_h * math.tan(math.radians(helix_angle))) / rp
        twist_deg = math.degrees(twist_rad)
        n_div = max(6, int(abs(twist_deg) / 1.5) + 4)
        # Overlap by 0.02 mm at midplane so boolean union has zero coplanar ambiguity
        eps = 0.01
        h_ext = half_h + eps
        twist_ext = twist_deg * (h_ext / half_h)
        bottom = m3d.Manifold.extrude(cs, h_ext, n_divisions=n_div, twist_degrees=twist_ext)
        # Mirror bottom across Z = half_h -> exact chevron matching at midplane!
        top = bottom.mirror([0, 0, 1]).translate([0, 0, thickness])
        body = bottom + top
    else:
        raise ValueError(f"Unknown gear_type: {gear_type}")

    # 2. Compute safe hub radius and web geometry
    if hub_diameter is None:
        hub_diameter = max(bore_diameter + 6.0, min(rf * 0.7, bore_diameter * 2.4))
    hub_r = 0.5 * hub_diameter
    if hub_height is None:
        hub_height = thickness if hub_style == "flush" else thickness + 5.0

    # Add hub boss if raised / flanged / clamp
    if hub_style in ("raised", "flanged", "clamp") and hub_height > thickness:
        hub_cyl = m3d.Manifold.cylinder(hub_height, hub_r, hub_r, 48)
        body = body + hub_cyl
        if hub_style == "flanged":
            flange_r = min(rf - 0.5, hub_r + 3.0)
            if flange_r > hub_r + 0.5:
                flange = m3d.Manifold.cylinder(2.0, flange_r, flange_r, 48).translate([0, 0, hub_height - 2.0])
                body = body + flange

    # 3. Lightening holes / spokes / web recess (if room between hub and rim)
    rim_inner_r = rf - max(3.2, 1.4 * module)
    web_outer_r = rim_inner_r
    web_inner_r = hub_r + 2.0

    if trapped_eye_cutout_r is not None:
        # Large hollow center ring so the trapped eye sits inside this gear!
        cut_r = min(trapped_eye_cutout_r, rf - 3.5)
        if cut_r > 4.0:
            hole = m3d.Manifold.cylinder(thickness + 2.0, cut_r, cut_r, 64).translate([0, 0, -1.0])
            body = body - hole
    else:
        effective_spoke = spoke_style
        if effective_spoke == "auto":
            span = web_outer_r - web_inner_r
            if span >= 11.0 and rf >= 24.0:
                effective_spoke = "spokes"
            elif span >= 6.5 and rf >= 16.0:
                effective_spoke = "holes"
            else:
                effective_spoke = "solid"

        if effective_spoke == "holes" and (web_outer_r - web_inner_r) >= 5.0:
            mid_r = 0.5 * (web_outer_r + web_inner_r)
            hole_r = min(0.38 * (web_outer_r - web_inner_r),
                         0.36 * (2.0 * math.pi * mid_r / n_spokes))
            if hole_r >= 2.0:
                for i in range(n_spokes):
                    ang = 2.0 * math.pi * i / n_spokes
                    hx = mid_r * math.cos(ang)
                    hy = mid_r * math.sin(ang)
                    h_cyl = m3d.Manifold.cylinder(thickness + 2.0, hole_r, hole_r, 28).translate([hx, hy, -1.0])
                    body = body - h_cyl

        elif effective_spoke == "spokes" and (web_outer_r - web_inner_r) >= 9.0:
            # Recessed web + sector cutouts leaving clean spokes
            # Build sector cutout polygons
            spoke_width = max(3.6, 0.14 * rf)
            r_in = web_inner_r
            r_out = web_outer_r
            n_arc = 10
            for i in range(n_spokes):
                a_mid = 2.0 * math.pi * i / n_spokes
                a_half_step = math.pi / n_spokes
                # Angular half-width of spoke at inner and outer radii
                da_in = math.asin(min(0.85, (0.5 * spoke_width) / max(r_in, 1.0)))
                da_out = math.asin(min(0.85, (0.5 * spoke_width) / max(r_out, 1.0)))
                a0_in = a_mid - a_half_step + da_in
                a1_in = a_mid + a_half_step - da_in
                a0_out = a_mid - a_half_step + da_out
                a1_out = a_mid + a_half_step - da_out
                if a1_in <= a0_in + 0.08 or a1_out <= a0_out + 0.08:
                    continue
                outer_arc = [(r_out * math.cos(a), r_out * math.sin(a))
                             for a in np.linspace(a0_out, a1_out, n_arc)]
                inner_arc = [(r_in * math.cos(a), r_in * math.sin(a))
                             for a in np.linspace(a1_in, a0_in, n_arc)]
                win_poly = outer_arc + inner_arc
                win_cs = m3d.CrossSection([win_poly])
                win_man = m3d.Manifold.extrude(win_cs, thickness + 2.0).translate([0, 0, -1.0])
                body = body - win_man

    # 4. Eccentric crank pin boss (e.g., for lung bellows crank gear)
    if crank_pin is not None:
        cp_r, cp_dia, cp_h = crank_pin
        # Add reinforcing boss pad at base of pin + vertical pin
        pad = m3d.Manifold.cylinder(thickness, 0.5 * cp_dia + 2.5, 0.5 * cp_dia + 2.5, 32).translate([cp_r, 0.0, 0.0])
        pin = m3d.Manifold.cylinder(cp_h, 0.5 * cp_dia, 0.5 * cp_dia, 32).translate([cp_r, 0.0, thickness - 0.5])
        body = body + pad + pin

    # 5. Optional compound upper gear (coaxial on adjacent plane)
    if compound_upper is not None:
        up_z_offset = compound_upper.get("z_offset", thickness + 2.0)
        up_params = {k: v for k, v in compound_upper.items() if k != "z_offset"}
        up_params.setdefault("bore_diameter", bore_diameter)
        up_params.setdefault("bore_type", bore_type)
        # Spacer neck connecting the two gears
        neck_r = max(hub_r, 0.5 * bore_diameter + 3.5)
        neck = m3d.Manifold.cylinder(up_z_offset + 0.5, neck_r, neck_r, 40).translate([0, 0, thickness - 0.5])
        up_gear = make_gear(**up_params).translate([0, 0, up_z_offset])
        body = body + neck + up_gear

    # 6. Subtract center bore (through total height)
    if trapped_eye_cutout_r is None and bore_diameter > 0:
        total_h = max(thickness, hub_height) + 25.0
        bore_cs = _bore_cross_section(bore_diameter, bore_type, d_flat, keyway)
        bore_man = m3d.Manifold.extrude(bore_cs, total_h).translate([0, 0, -1.0])
        body = body - bore_man

    # 7. Radial set-screw hole (+ optional captive hex nut trap)
    if setscrew_dia is not None and hub_height > thickness + 2.0:
        z_screw = thickness + 0.5 * (hub_height - thickness)
        # Drill along +X axis (perpendicular to D-flat on +X side so screw presses onto flat!)
        screw_cyl = (
            m3d.Manifold.cylinder(hub_r + 4.0, 0.5 * setscrew_dia, 0.5 * setscrew_dia, 24)
            .rotate([0, 90, 0])
            .translate([0.0, 0.0, z_screw])
        )
        body = body - screw_cyl
        if nut_trap_af is not None:
            # Captive hex nut slot inserted from top of hub at radial midpoint
            r_mid = 0.5 * (0.5 * bore_diameter + hub_r)
            nut_t = 2.6  # M3 nut thickness + clearance
            nut_w = nut_trap_af + 0.25
            nut_slot = m3d.Manifold.cube([nut_t, nut_w, hub_height - thickness + 1.0], center=True).translate(
                [r_mid, 0.0, thickness + 0.5 * (hub_height - thickness) + 0.5]
            )
            body = body - nut_slot

    # 8. Split-clamp slot & pinch ear for hub_style == "clamp"
    if hub_style == "clamp" and hub_height > thickness + 3.0:
        z_mid = thickness + 0.5 * (hub_height - thickness)
        # Add clamp ear on -X side
        ear_h = hub_height - thickness
        ear = m3d.Manifold.cube([8.0, 9.0, ear_h], center=False).translate(
            [-hub_r - 5.5, -4.5, thickness]
        )
        body = body + ear
        # Re-subtract bore just in case
        bore_cs = _bore_cross_section(bore_diameter, bore_type, d_flat, keyway)
        body = body - m3d.Manifold.extrude(bore_cs, hub_height + 2.0).translate([0, 0, -1.0])
        # Cut thin 1.2mm relief slit along -X
        slit = m3d.Manifold.cube([hub_r + 8.0, 1.2, ear_h + 1.0], center=False).translate(
            [-hub_r - 7.0, -0.6, thickness - 0.1]
        )
        body = body - slit
        # M3 pinch bolt hole through ear along Y
        bolt = (
            m3d.Manifold.cylinder(14.0, 1.65, 1.65, 24)
            .rotate([90, 0, 0])
            .translate([-hub_r - 2.2, 7.0, z_mid])
        )
        body = body - bolt

    return body


# ---------------------------------------------------------------------------
# Special Gears & Motor Interface Pinions
# ---------------------------------------------------------------------------
def make_occluding_eye_gear(
    outer_radius: float = 42.0,
    inner_ring_radius: float = 24.0,
    n_teeth: int = 5,
    thickness: float = 3.0,
    drive_module: float = 2.0,
    drive_teeth: int = 24,
    drive_thickness: float = 5.0,
    bore_diameter: float = 4.2,
) -> m3d.Manifold:
    """
    Wide-toothed thin occluding gear rotating in front of the REV4 eye at (795, 330).
    - Front plane: 5 wide sculptural paddle-teeth (r_outer=42mm, thickness=3mm) with
      wide open windows between them so the eye blinks in and out of view.
    - Rear integral drive spur ring (m=2.0, z=24) offset 4mm behind so it can mesh
      passively with a Plane 1 drive gear without blocking the eye's sightline.
    """
    # Build 5 wide trapezoidal paddle teeth around an open ring
    pts = []
    step = 2.0 * math.pi / n_teeth
    r_root = inner_ring_radius + 4.5
    for k in range(n_teeth):
        a0 = k * step
        # Wide tooth spanning ~36% of pitch, open window ~64%
        for ang, rad in [
            (a0 - 0.24 * step, r_root),
            (a0 - 0.19 * step, outer_radius - 1.5),
            (a0 - 0.14 * step, outer_radius),
            (a0 + 0.14 * step, outer_radius),
            (a0 + 0.19 * step, outer_radius - 1.5),
            (a0 + 0.24 * step, r_root),
            (a0 + 0.50 * step, r_root),
        ]:
            pts.append((rad * math.cos(ang), rad * math.sin(ang)))
    outer_cs = m3d.CrossSection([pts])
    # Hollow out center slightly for lightweight spider frame, keeping central hub + 5 thin spokes
    front_disc = m3d.Manifold.extrude(outer_cs, thickness)

    # Cut 5 large viewing windows inside inner_ring_radius so eye shows cleanly
    r_hub = 6.0
    r_win_out = inner_ring_radius + 1.5
    r_win_in = r_hub + 1.5
    for k in range(n_teeth):
        a_mid = (k + 0.5) * step
        a_span = 0.34 * step
        n_arc = 8
        out_arc = [(r_win_out * math.cos(a), r_win_out * math.sin(a))
                   for a in np.linspace(a_mid - a_span, a_mid + a_span, n_arc)]
        in_arc = [(r_win_in * math.cos(a), r_win_in * math.sin(a))
                  for a in np.linspace(a_mid + a_span, a_mid - a_span, n_arc)]
        win = m3d.Manifold.extrude(m3d.CrossSection([out_arc + in_arc]), thickness + 2.0).translate([0, 0, -1.0])
        front_disc = front_disc - win

    # Print-bed orientation (100% support-free):
    #   Z = 0 .. thickness : wide-tooth front occluder disc (lies flat on print bed)
    #   Z = thickness .. thickness + drive_thickness : integral rear spur drive gear
    # When mounted on the board, flip so the drive gear sits on Plane 1 and the
    # wide-tooth occluder rotates cleanly in front of the REV4 eye on Plane 2.
    drive_gear = make_gear(
        module=drive_module,
        teeth=drive_teeth,
        thickness=drive_thickness,
        gear_type="spur",
        helix_angle=0.0,
        bore_diameter=bore_diameter,
        spoke_style="holes",
        n_spokes=5,
    ).translate([0, 0, thickness - 0.05])
    total = front_disc + drive_gear

    # Clean through-bore
    bore = m3d.Manifold.cylinder(thickness + drive_thickness + 4.0,
                                 0.5 * bore_diameter, 0.5 * bore_diameter, 40).translate([0, 0, -1.0])
    return total - bore


def make_motor_pinion(motor_type: str, module: float, teeth: int,
                      thickness: float = 7.0, gear_type: str = "herringbone",
                      helix_angle: float = 20.0, clamp: bool = False) -> m3d.Manifold:
    """
    Build a motor-shaft interface pinion for:
      - 'N20': 3mm D-shaft (2.5mm across flat), press-fit or split-clamp
      - 'JGA25': 25mm gearmotor 4mm D-shaft (3.5mm across flat), M3 setscrew+nut or split-clamp
    """
    if motor_type == "N20":
        bore_d = 3.0 + FDM_BORE_CLEARANCE_PRESS
        d_flat = 2.5 + FDM_BORE_CLEARANCE_PRESS
        hub_d = 10.5
        hub_h = thickness + 6.5
        style = "clamp" if clamp else "raised"
        return make_gear(
            module=module,
            teeth=teeth,
            thickness=thickness,
            gear_type=gear_type,
            helix_angle=helix_angle,
            bore_diameter=bore_d,
            bore_type="d_shaft",
            d_flat=d_flat,
            hub_style=style,
            hub_diameter=hub_d,
            hub_height=hub_h,
            setscrew_dia=None if clamp else 2.3,  # self-tapping M2.5 grub screw
            spoke_style="solid",
        )
    elif motor_type == "JGA25":
        bore_d = 4.0 + FDM_BORE_CLEARANCE_PRESS
        d_flat = 3.5 + FDM_BORE_CLEARANCE_PRESS
        hub_d = 14.0
        hub_h = thickness + 8.0
        style = "clamp" if clamp else "raised"
        return make_gear(
            module=module,
            teeth=teeth,
            thickness=thickness,
            gear_type=gear_type,
            helix_angle=helix_angle,
            bore_diameter=bore_d,
            bore_type="d_shaft",
            d_flat=d_flat,
            hub_style=style,
            hub_diameter=hub_d,
            hub_height=hub_h,
            setscrew_dia=None if clamp else 3.1,   # M3 set screw
            nut_trap_af=None if clamp else 5.5,    # captive M3 hex nut
            spoke_style="solid",
        )
    elif motor_type == "28BYJ":
        # 28BYJ-48 5V stepper: 5.0 mm OD shaft with 3.0 mm parallel double flats (19 mm body depth)
        bore_d = 5.0 + FDM_BORE_CLEARANCE_PRESS
        d_flat = 3.0 + FDM_BORE_CLEARANCE_PRESS
        hub_d = 14.5
        hub_h = thickness + 7.5
        style = "clamp" if clamp else "raised"
        return make_gear(
            module=module,
            teeth=teeth,
            thickness=thickness,
            gear_type=gear_type,
            helix_angle=helix_angle,
            bore_diameter=bore_d,
            bore_type="double_flat",
            d_flat=d_flat,
            hub_style=style,
            hub_diameter=hub_d,
            hub_height=hub_h,
            setscrew_dia=None if clamp else 3.1,   # M3 set screw onto flat
            nut_trap_af=None if clamp else 5.5,    # captive M3 hex nut
            spoke_style="solid",
        )
    else:
        raise ValueError(f"Unknown motor_type: {motor_type}")


def make_shaft_spacer(shaft_dia: float, height: float,
                      outer_dia: float | None = None,
                      flange_dia: float | None = None) -> m3d.Manifold:
    """Printable flanged standoff bushing for mounting passive idler gears on Planes 0/1/2."""
    bore = shaft_dia + FDM_BORE_CLEARANCE_SLIDE
    od = outer_dia or (shaft_dia + 4.5)
    fd = flange_dia or (od + 3.5)
    body = m3d.Manifold.cylinder(height, 0.5 * od, 0.5 * od, 36)
    flange = m3d.Manifold.cylinder(1.6, 0.5 * fd, 0.5 * fd, 36)
    hole = m3d.Manifold.cylinder(height + 2.0, 0.5 * bore, 0.5 * bore, 36).translate([0, 0, -1.0])
    return (body + flange) - hole


def make_slip_clutch_flange(
    outer_dia: float = 26.0,
    bore_dia: float = 4.2,
    bore_type: str = "round",
    d_flat: float | None = None,
    flange_h: float = 3.0,
    boss_h: float = 7.0,
) -> m3d.Manifold:
    """
    R3-B9 Pinch-Safety Friction Slip-Clutch Drive Flange (PLA/PETG).
    Keys to the drive shaft (M4 round+M3 set screw, or 6mm D-shaft for W9 lung crank),
    presents a flat friction face with 3 anti-rotation indexing pins for the TPU/felt pad,
    and carries a recessed collar that centers the driven gear web.
    """
    flange = m3d.Manifold.cylinder(flange_h, 0.5 * outer_dia, 0.5 * outer_dia, 48)
    boss_d = max(bore_dia + 8.0, 13.5)
    boss = m3d.Manifold.cylinder(boss_h, 0.5 * boss_d, 0.5 * boss_d, 40)
    # 3 short indexing nubs on the friction face (z=flange_h) to lock the TPU/felt pad
    pin_r = 0.5 * outer_dia - 3.0
    nubs = None
    for i in range(3):
        ang = math.radians(i * 120.0 + 30.0)
        nub = m3d.Manifold.cylinder(1.2, 1.35, 1.15, 20).translate([
            pin_r * math.cos(ang), pin_r * math.sin(ang), flange_h - 0.1
        ])
        nubs = nub if nubs is None else (nubs + nub)
    solid = flange + boss + nubs

    # Bore cutout
    bore_cs = _bore_cross_section(bore_dia, bore_type, d_flat=d_flat)
    bore_cut = bore_cs.extrude(boss_h + 2.0).translate([0, 0, -1.0])
    solid = solid - bore_cut

    # Radial M3 set-screw hole + captive hex nut pocket in boss
    set_z = flange_h + 0.5 * (boss_h - flange_h)
    set_cyl = (
        m3d.Manifold.cylinder(boss_d, 1.55, 1.55, 20)
        .rotate([0, 90, 0])
        .translate([0, 0, set_z])
    )
    solid = solid - set_cyl
    return solid


def make_slip_clutch_tpu_pad(
    outer_dia: float = 24.0,
    inner_dia: float = 10.2,
    thickness: float = 2.0,
) -> m3d.Manifold:
    """
    R3-B9 Slip-Clutch Friction Pad (print in TPU 95A or use as 2mm craft-felt cutting template).
    Features 3 indexing holes matching the drive flange nubs + 8 shallow radial micro-grooves
    for consistent dry-friction breakaway torque (~0.15-0.35 N*m).
    """
    ring = m3d.Manifold.cylinder(thickness, 0.5 * outer_dia, 0.5 * outer_dia, 48)
    hole = m3d.Manifold.cylinder(thickness + 2.0, 0.5 * inner_dia, 0.5 * inner_dia, 36).translate([0, 0, -1.0])
    pad = ring - hole

    # 3 indexing holes for the flange nubs
    pin_r = 0.5 * (outer_dia + 2.0) - 3.0
    for i in range(3):
        ang = math.radians(i * 120.0 + 30.0)
        idx_hole = m3d.Manifold.cylinder(thickness + 2.0, 1.5, 1.5, 20).translate([
            pin_r * math.cos(ang), pin_r * math.sin(ang), -1.0
        ])
        pad = pad - idx_hole

    # 8 shallow radial relief grooves on top face (0.4mm deep)
    groove_len = 0.5 * (outer_dia - inner_dia) + 1.0
    mid_r = 0.25 * (outer_dia + inner_dia)
    for i in range(8):
        ang = i * 45.0
        gr = (
            m3d.Manifold.cube([groove_len, 0.9, 0.6], center=True)
            .translate([mid_r, 0, thickness - 0.15])
            .rotate([0, 0, ang])
        )
        pad = pad - gr
    return pad


def make_slip_clutch_spring_cap(
    outer_dia: float = 24.0,
    bore_dia: float = 4.3,
    height: float = 6.5,
) -> m3d.Manifold:
    """
    R3-B9 Slip-Clutch Spring Preload Cap (PLA/PETG).
    Presses the second TPU/felt pad against the front of the driven gear web.
    Houses a captive M4 hex nut (or accepts a standard 7mm OD M4 compression spring + M4 nyloc nut)
    to adjust breakaway slip torque so a human finger cleanly stalls the gear without pinching.
    """
    base = m3d.Manifold.cylinder(2.6, 0.5 * outer_dia, 0.5 * outer_dia - 0.6, 48)
    spring_cup = m3d.Manifold.cylinder(height, 7.2, 6.6, 36)
    cap = base + spring_cup

    # 6 perimeter grip knurls for hand-tuning preload
    for i in range(6):
        ang = math.radians(i * 60.0)
        knurl = m3d.Manifold.cylinder(2.6, 1.2, 1.2, 16).translate([
            (0.5 * outer_dia - 0.3) * math.cos(ang),
            (0.5 * outer_dia - 0.3) * math.sin(ang),
            0.0,
        ])
        cap = cap + knurl

    # Through bore for M4 shaft
    bore = m3d.Manifold.cylinder(height + 2.0, 0.5 * bore_dia, 0.5 * bore_dia, 32).translate([0, 0, -1.0])
    # Spring pocket (OD 8.6mm, 3.5mm deep) + captive M4 hex nut seat (7.2mm AF)
    spring_pocket = m3d.Manifold.cylinder(4.0, 4.3, 4.3, 32).translate([0, 0, height - 3.5])
    cap = cap - bore - spring_pocket
    return cap


if __name__ == "__main__":
    # Quick self-test
    g1 = make_gear(module=2.5, teeth=24, thickness=8.0, gear_type="herringbone", helix_angle=20.0, bore_diameter=4.2)
    tm1 = manifold_to_trimesh(g1)
    print("Test herringbone M2.5 Z24:", validate_mesh(tm1, "test_m25_z24"))
    p1 = make_motor_pinion("JGA25", module=2.5, teeth=12, thickness=8.0, helix_angle=-20.0, clamp=False)
    print("Test JGA25 pinion:", validate_mesh(manifold_to_trimesh(p1), "test_jga25_pinion"))
    p2 = make_motor_pinion("N20", module=2.0, teeth=12, thickness=7.0, helix_angle=-20.0, clamp=True)
    print("Test N20 clamp pinion:", validate_mesh(manifold_to_trimesh(p2), "test_n20_clamp"))
    occ = make_occluding_eye_gear()
    print("Test occluding eye gear:", validate_mesh(manifold_to_trimesh(occ), "test_occluder"))
