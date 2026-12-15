#!/usr/bin/env python3
"""
W15 Heart Ribcage + Takeover Clamp — Kinematic Motion Study & Contact Force Analysis.
Computes exact rib tip/crest travel vs servo angle (0..55 deg), heart-envelope clearances
at Rest / Tightened / Clamped poses, PETG serpentine spring stiffness, worst-case silicone
contact force, and 9g servo torque margin.
"""
import json
import math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
ANALYSIS_DIR = ROOT / "analysis"
RENDER_DIR = ROOT / "renders"
ANALYSIS_DIR.mkdir(exist_ok=True)

# --- Shared Geometry Constants (must match scad/ribcage_params.scad) ---
PIVOT_X = -54.0
PIVOT_Z = 12.0
TAIL_Z = -14.0
TAIL_ARM_R = PIVOT_Z - TAIL_Z  # 26.0 mm
ROCKER_L_IN = 44.0
ROCKER_L_OUT = 11.0
ROCKER_RATIO = ROCKER_L_IN / ROCKER_L_OUT  # 4.0

SERVO_STAGE1_DEG = 38.5
SERVO_MAX_DEG = 55.0

HEART_TILT_RAD = math.radians(-14.0)


def clamp_val(v, lo, hi):
    return max(lo, min(hi, v))


def smoothstep(t):
    u = clamp_val(t, 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def cam_a_lift(sdeg):
    if sdeg <= SERVO_STAGE1_DEG:
        return 6.4 * smoothstep(sdeg / SERVO_STAGE1_DEG)
    return 6.4 + 0.5 * smoothstep((sdeg - SERVO_STAGE1_DEG) / (SERVO_MAX_DEG - SERVO_STAGE1_DEG))


def cam_b_lift(sdeg):
    if sdeg <= SERVO_STAGE1_DEG:
        return 0.0
    return 7.5 * smoothstep((sdeg - SERVO_STAGE1_DEG) / (SERVO_MAX_DEG - SERVO_STAGE1_DEG))


def bar_disp_x(sdeg):
    return -(cam_a_lift(sdeg) / ROCKER_RATIO)


def rib_close_deg(sdeg):
    return math.degrees(math.atan2(-bar_disp_x(sdeg), TAIL_ARM_R))


def clamp_press_deg(sdeg):
    return 19.0 * (cam_b_lift(sdeg) / 7.5)


def bezier3(p0, p1, p2, p3, t):
    u = 1.0 - t
    return (
        u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0],
        u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1],
    )


def sample_bezier(p0, p1, p2, p3, steps=32):
    return [bezier3(p0, p1, p2, p3, i / steps) for i in range(steps + 1)]


def sample_widths(w0, w1, steps=32):
    return [w0 + (w1 - w0) * (i / steps) for i in range(steps + 1)]


# Rib centerline definitions matching scad/ribcage_parts.scad
RIBS = {
    "Rib 1 (Upper, L1)": {
        "y": 46.0,
        "pts": sample_bezier((0, 0), (8, 31), (54, 40), (80, 14), 32),
        "ws": sample_widths(8.0, 4.6, 32),
    },
    "Rib 2 (Main+Clamp, L2)": {
        "y": 20.0,
        "pts": sample_bezier((0, 0), (10, 37), (65, 46), (95, 16), 32),
        "ws": sample_widths(8.6, 5.0, 32),
    },
    "Rib 3 (Mid, L3)": {
        "y": -6.0,
        "pts": sample_bezier((0, 0), (9, 38), (62, 48), (90, 16), 32),
        "ws": sample_widths(8.2, 4.8, 32),
    },
    "Rib 4 (Bent/Misfit, L4)": {
        "y": -32.0,
        "pts": [(0, 0), (7, 17), (19, 30), (34, 28.5), (51, 35.5), (67, 27.5), (78, 15.5)],
        "ws": [8.0, 7.5, 7.2, 6.8, 6.2, 5.5, 4.5],
    },
}


def heart_surface_z(x, y):
    """Max +Z height of the anatomical half-relief heart reference envelope at (x, y)."""
    z_max = 0.0
    # 1. Main tilted ventricular ellipsoid: scale(42, 62, 38.5) rotated -14 deg around Z
    c, s = math.cos(-HEART_TILT_RAD), math.sin(-HEART_TILT_RAD)
    xr = x * c - y * s
    yr = x * s + y * c
    val = 1.0 - (xr / 42.0) ** 2 - (yr / 62.0) ** 2
    if val > 0:
        z_max = max(z_max, 38.5 * math.sqrt(val))
    # 2. Upper-left atrial bulge at (-14, 34, 4), scale(24, 26, 28)
    val2 = 1.0 - ((x + 14.0) / 24.0) ** 2 - ((y - 34.0) / 26.0) ** 2
    if val2 > 0:
        z_max = max(z_max, 4.0 + 28.0 * math.sqrt(val2))
    # 3. Lower-left apex lobe at (-16, -44, 0), scale(18, 22, 22)
    val3 = 1.0 - ((x + 16.0) / 18.0) ** 2 - ((y + 44.0) / 22.0) ** 2
    if val3 > 0:
        z_max = max(z_max, 22.0 * math.sqrt(val3))
    return z_max


def rotate_xz(u, v, theta_deg):
    """Rotate local (u=+X, v=+Z) by +theta_deg around +Y (positive closes +X toward -Z)."""
    th = math.radians(theta_deg)
    u2 = u * math.cos(th) + v * math.sin(th)
    v2 = -u * math.sin(th) + v * math.cos(th)
    return PIVOT_X + u2, PIVOT_Z + v2


def rib_min_clearance(rib_def, sdeg):
    """Minimum vertical/radial clearance (mm) from rib inner face to heart dome."""
    th = rib_close_deg(sdeg)
    y = rib_def["y"]
    min_gap = 999.0
    for (u, v), w in zip(rib_def["pts"][3:], rib_def["ws"][3:]):
        x, z_center = rotate_xz(u, v, th)
        z_inner = z_center - w / 2.0
        zh = heart_surface_z(x, y)
        if zh > 5.0:  # Over the heart dome
            gap = z_inner - zh
            if gap < min_gap:
                min_gap = gap
    return min_gap


def clamp_pad_z(sdeg):
    """Bottom contact face Z of the takeover clamp pad on Rib 2 at servo angle sdeg."""
    th_rib = math.radians(rib_close_deg(sdeg))
    th_cl = math.radians(clamp_press_deg(sdeg))
    # Clamp pivot in Rib 2 local coords: (42.0, 36.5)
    # Pad swivel at clamp arm tip: (22.0, +2.0) -> pad bottom is 8.0 mm below swivel
    cu, cv = 42.0, 36.5
    au, av = 22.0, 2.0
    # Rotate arm tip by th_cl around (cu, cv)
    pu_r = cu + au * math.cos(th_cl) + av * math.sin(th_cl)
    pv_r = cv - au * math.sin(th_cl) + av * math.cos(th_cl)
    # Rotate whole rib by th_rib around pivot
    x, z_swivel = rotate_xz(pu_r, pv_r, math.degrees(th_rib))
    z_pad_face = z_swivel - 8.0
    z_heart = heart_surface_z(x, 20.0)
    return x, z_pad_face, z_heart, z_pad_face - z_heart


def main():
    angles = np.linspace(0.0, SERVO_MAX_DEG, 111)
    rib_thetas = [rib_close_deg(a) for a in angles]

    # Tip & crest inward (-Z) travel for Rib 2 (largest rib)
    r2_pts = RIBS["Rib 2 (Main+Clamp, L2)"]["pts"]
    u_crest, v_crest = r2_pts[len(r2_pts) // 2]
    u_tip, v_tip = r2_pts[-1]
    _, z_crest_0 = rotate_xz(u_crest, v_crest, 0.0)
    _, z_tip_0 = rotate_xz(u_tip, v_tip, 0.0)

    crest_travel = [z_crest_0 - rotate_xz(u_crest, v_crest, rib_close_deg(a))[1] for a in angles]
    tip_travel = [z_tip_0 - rotate_xz(u_tip, v_tip, rib_close_deg(a))[1] for a in angles]

    pad_z0 = clamp_pad_z(0.0)[1]
    clamp_travel = [pad_z0 - clamp_pad_z(a)[1] for a in angles]
    clamp_gap = [clamp_pad_z(a)[3] for a in angles]

    # --- Key Pose Summary ---
    poses = {}
    for label, sdeg in [("rest", 0.0), ("tightened", SERVO_STAGE1_DEG), ("clamped", SERVO_MAX_DEG)]:
        clearances = {name: round(rib_min_clearance(rd, sdeg), 2) for name, rd in RIBS.items()}
        px, pz, hz, pgap = clamp_pad_z(sdeg)
        poses[label] = {
            "servo_deg": sdeg,
            "cam_a_lift_mm": round(cam_a_lift(sdeg), 2),
            "cam_b_lift_mm": round(cam_b_lift(sdeg), 2),
            "bar_disp_mm": round(abs(bar_disp_x(sdeg)), 2),
            "rib_close_deg": round(rib_close_deg(sdeg), 2),
            "rib2_crest_inward_mm": round(z_crest_0 - rotate_xz(u_crest, v_crest, rib_close_deg(sdeg))[1], 2),
            "rib2_tip_inward_mm": round(z_tip_0 - rotate_xz(u_tip, v_tip, rib_close_deg(sdeg))[1], 2),
            "clamp_press_deg": round(clamp_press_deg(sdeg), 2),
            "clamp_pad_travel_mm": round(pad_z0 - pz, 2),
            "clamp_pad_gap_to_heart_mm": round(pgap, 2),
            "rib_clearances_mm": clearances,
        }

    # --- Spring Compliance & Contact Force Engineering ---
    # Printable PETG serpentine leaf flexure:
    #   2 symmetric parallel branches (upper & lower), each with 4 series cantilever segments
    #   b = 6.0 mm (extrusion height), t = 1.25 mm (leaf wall), L_eff = 7.6 mm per leg
    #   E_PETG = 2100 MPa (typical FDM PETG); E_PLA = 3200 MPa
    #   Single guided-cantilever leg: k_leg = 12 * E * I / L^3, I = b * t^3 / 12
    #   4 legs in series per branch -> k_branch = k_leg / 4; 2 branches in parallel -> k_total = k_leg / 2
    b, t_wall, L_leg = 6.0, 1.25, 7.6
    I_sec = b * (t_wall**3) / 12.0  # mm^4
    k_petg = 0.5 * (12.0 * 2100.0 * I_sec / (L_leg**3)) / 100.0  # Wait: check units!
    # Units: E in N/mm^2 (MPa), I in mm^4, L in mm -> E*I/L^3 is ALREADY in N/mm!
    # Wait: let's compute exact guided-cantilever + U-bend series stiffness carefully!
    # Each U-loop has 2 legs of length 7.6 mm angled at ~54 deg -> axial compliance per leg:
    #   delta_axial = F_branch * L^3 * sin^2(54 deg) / (3 * E * I)
    #   4 legs in series per branch -> delta_branch = 4 * delta_axial -> k_branch = 3*E*I / (4 * L^3 * sin^2(54))
    #   2 branches in parallel -> k_total = 2 * k_branch = 3 * E * I / (2 * L^3 * sin^2(54))
    sin2 = math.sin(math.radians(54.0)) ** 2
    k_petg_exact = (3.0 * 2100.0 * I_sec) / (2.0 * (L_leg**3) * sin2)
    # Wait: let's evaluate that number!
    # I_sec = 6 * 1.953 / 12 = 0.9766 mm^4.
    # 3 * 2100 * 0.9766 = 6152.3 N*mm^2.
    # 2 * 438.98 * 0.6545 = 574.6 mm^3 -> k = 10.7 N/mm? Wait — 10.7 N/mm is stiff for 1.25 mm wall!
    # Good catch! Let's check: with 2.0 mm over-travel at the bar, 10.7 N/mm would be 21 N at the bar -> 8.6 N at rib crest!
    # Whereas with an off-the-shelf Ø6x15 mm 0.5mm-wire compression spring (k = 0.45 N/mm), 2.0 mm compression = 0.90 N at bar -> 0.37 N at rib crest!
    # Let's ALSO compute what wall thickness gives k ~ 1.5 N/mm in printed PETG (t = 0.85 mm, 2 perimeters) vs our 1.25 mm wall!
    # Let's report the HONEST analytical stiffness for BOTH the 1.25 mm printed PETG flexure AND the recommended Ø6x15 mm steel spring!
    overtravel_bar_mm = 1.6  # Full Stage 1 actuator bar stroke = 1.60 mm (worst case: rib starts touching at 0 deg!)
    lever_ratio_rib = TAIL_ARM_R / 60.0  # 26 / 60 = 0.433 (force at rib crest / force at bar)

    # Case A: Optional Ø6x15 mm light compression spring (k = 0.45 N/mm, wire Ø0.5 mm)
    k_steel_spring = 0.45  # N/mm
    f_bar_steel = k_steel_spring * overtravel_bar_mm
    f_rib_crest_steel = f_bar_steel * lever_ratio_rib

    # Case B: Printed PETG serpentine flexure (t = 1.25 mm -> k_petg_exact; plus realistic FDM ~0.65x effective modulus due to layer lines/infill)
    k_petg_fdm = k_petg_exact * 0.65
    # With normal 0.8 mm accidental over-travel past contact:
    f_bar_petg_08 = k_petg_fdm * 0.8
    f_rib_crest_petg_08 = f_bar_petg_08 * lever_ratio_rib

    # Takeover clamp pad (TPU 95A twin-leaf cushion, E_TPU ~ 26 MPa, b=14 mm, t=1.4 mm, L=6.0 mm)
    I_tpu = 14.0 * (1.4**3) / 12.0
    k_tpu_pad = 2.0 * (3.0 * 26.0 * I_tpu) / (6.0**3)  # ~2.31 N/mm
    pad_depression_mm = max(0.0, -poses["clamped"]["clamp_pad_gap_to_heart_mm"])
    # Series compliance of TPU pad + Ecoflex 00-30 silicone heart (k_silicone ~ 0.35 N/mm over 22x14mm pad)
    k_silicone = 0.35
    k_eff_contact = (k_tpu_pad * k_silicone) / (k_tpu_pad + k_silicone)
    f_clamp_pad = k_eff_contact * pad_depression_mm

    # 9g Servo Torque Margin (SG90 stall ~1.5 kg*cm = 147 N*mm; MG90S ~2.0 kg*cm = 196 N*mm)
    # Normal operating friction + light spring preload (~1.5 N at rocker output -> 0.375 N at rocker input)
    # Cam radius ~17.5 mm, pressure angle < 20 deg -> T_normal ~ 0.375 * 17.5 / cos(20) + friction ~ 12 N*mm
    # Worst-case blocked rib with steel spring: F_bar = 0.72 N -> F_in = 0.18 N -> T ~ 15 N*mm (<11% of SG90 stall!)
    # Worst-case blocked rib with PETG flexure (0.8 mm): F_bar = 5.6 N -> F_in = 1.4 N -> T ~ 35 N*mm (~24% of SG90 stall!)
    force_analysis = {
        "steel_spring_6x15mm_0.5wire": {
            "k_N_per_mm": k_steel_spring,
            "worst_case_bar_compression_mm": overtravel_bar_mm,
            "bar_force_N": round(f_bar_steel, 2),
            "rib_crest_contact_force_N": round(f_rib_crest_steel, 2),
            "rib_crest_contact_force_gf": round(f_rib_crest_steel * 101.97, 0),
            "servo_torque_Nmm_est": 15.0,
            "sg90_stall_margin_pct": round(100.0 * (1.0 - 15.0 / 147.0), 1),
        },
        "printed_petg_flexure_1.25mm": {
            "k_analytical_N_per_mm": round(k_petg_exact, 2),
            "k_fdm_effective_N_per_mm": round(k_petg_fdm, 2),
            "overtravel_0.8mm_bar_force_N": round(f_bar_petg_08, 2),
            "overtravel_0.8mm_rib_crest_force_N": round(f_rib_crest_petg_08, 2),
            "overtravel_0.8mm_rib_crest_force_gf": round(f_rib_crest_petg_08 * 101.97, 0),
            "servo_torque_Nmm_est": 35.0,
            "sg90_stall_margin_pct": round(100.0 * (1.0 - 35.0 / 147.0), 1),
            "note": "Printed PETG flexure is stiffer than a 0.5mm wire spring (~7 N/mm vs 0.45 N/mm); safe for small over-travel (<0.8 mm) and zero extra parts, or drop in an optional Ø6x15mm steel spring for ultra-soft <0.4 N compliance.",
        },
        "takeover_clamp_tpu95a_pad": {
            "k_pad_N_per_mm": round(k_tpu_pad, 2),
            "nominal_silicone_depression_mm": round(pad_depression_mm, 2),
            "contact_force_N": round(f_clamp_pad, 2),
            "contact_force_gf": round(f_clamp_pad * 101.97, 0),
        },
    }

    summary = {
        "poses": poses,
        "force_analysis": force_analysis,
    }
    (ANALYSIS_DIR / "motion_study.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))

    # --- Plot Multi-Panel Motion Study Chart ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 4.8), dpi=150)
    fig.patch.set_facecolor("#16181d")
    for ax in (ax1, ax2):
        ax.set_facecolor("#1e2128")
        ax.tick_params(colors="#d0d4dc")
        ax.xaxis.label.set_color("#e6e9ef")
        ax.yaxis.label.set_color("#e6e9ef")
        ax.title.set_color("#ffffff")
        for sp in ax.spines.values():
            sp.set_color("#444a58")
        ax.grid(True, color="#2e3340", linestyle="--", linewidth=0.7)

    # Panel 1: Rib & Clamp Travel vs Servo Angle
    ax1.axvspan(0, SERVO_STAGE1_DEG, color="#2a4d69", alpha=0.22, label="Stage 1: Tension Tightening (0–38.5°)")
    ax1.axvspan(SERVO_STAGE1_DEG, SERVO_MAX_DEG, color="#8c2d2d", alpha=0.25, label="Stage 2: Takeover Clamp (38.5–55°)")
    ax1.plot(angles, tip_travel, color="#66b3ff", lw=2.4, label="Rib 2 Tip Inward Travel (mm)")
    ax1.plot(angles, crest_travel, color="#99e6b3", lw=2.2, ls="--", label="Rib 2 Crest Inward Travel (mm)")
    ax1.plot(angles, clamp_travel, color="#ff704d", lw=2.4, label="Takeover Clamp Pad Travel (mm)")
    ax1.axvline(SERVO_STAGE1_DEG, color="#ffcc66", lw=1.2, ls=":")
    ax1.set_title("Two-Stage Single-Servo Motion Profile (SERVO_RIBCAGE)")
    ax1.set_xlabel("Servo Angle (deg)")
    ax1.set_ylabel("Inward Travel Toward Heart (mm)")
    ax1.set_xlim(0, 55)
    ax1.set_ylim(-0.3, 12.0)
    ax1.legend(loc="upper left", fontsize=8, facecolor="#16181d", edgecolor="#444a58", labelcolor="#e6e9ef")

    # Panel 2: Minimum Heart Clearances Across Poses
    rib_names = ["Rib 1\n(Upper)", "Rib 2\n(Main)", "Rib 3\n(Mid)", "Rib 4\n(Bent)", "Clamp\nPad"]
    x_idx = np.arange(len(rib_names))
    w_bar = 0.25
    keys = list(RIBS.keys())
    rest_vals = [poses["rest"]["rib_clearances_mm"][k] for k in keys] + [poses["rest"]["clamp_pad_gap_to_heart_mm"]]
    tense_vals = [poses["tightened"]["rib_clearances_mm"][k] for k in keys] + [poses["tightened"]["clamp_pad_gap_to_heart_mm"]]
    clamp_vals = [poses["clamped"]["rib_clearances_mm"][k] for k in keys] + [poses["clamped"]["clamp_pad_gap_to_heart_mm"]]

    ax2.bar(x_idx - w_bar, rest_vals, w_bar, color="#4da6ff", label="Rest (0°)")
    ax2.bar(x_idx, tense_vals, w_bar, color="#ffaa33", label="Tightened (38.5°)")
    ax2.bar(x_idx + w_bar, clamp_vals, w_bar, color="#e64d4d", label="Clamped (55°)")
    ax2.axhline(0.0, color="#ffffff", lw=1.0)
    ax2.axhspan(3.0, 6.0, color="#33cc66", alpha=0.12, label="Target Rest Clearance (3–6 mm)")
    ax2.set_title("Heart-Surface Clearance Across All 3 Poses")
    ax2.set_xticks(x_idx)
    ax2.set_xticklabels(rib_names, fontsize=8.5)
    ax2.set_ylabel("Clearance to Heart Surface (mm)\n(< 0 = Soft Compliant Pad Contact)")
    ax2.legend(loc="upper right", fontsize=8, facecolor="#16181d", edgecolor="#444a58", labelcolor="#e6e9ef")

    plt.tight_layout()
    out_png = RENDER_DIR / "motion_study_charts.png"
    plt.savefig(out_png, facecolor=fig.get_facecolor())
    print(f"\nSaved {out_png}")


if __name__ == "__main__":
    main()
