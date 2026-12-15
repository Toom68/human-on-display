"""Render rest / tense / takeover poses + section views + travel plot (matplotlib, no GPU)."""
import os, sys, math, csv, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import ribcage as R
from shapely.geometry import Polygon
P = R.P; xs, zp = P["xs"], P["zp"]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "renders"); os.makedirs(OUT, exist_ok=True)
MOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motion")
parts = R.build(); parts["_servo"] = dict(m=R.servo_model(), group="F")
summ = json.load(open(os.path.join(MOT, "motion_summary.json")))
lim = dict(B=math.radians(min(summ["free_contact_angle_deg"]["R4"], summ["free_contact_angle_deg"]["shoe"])))
COL = {"rib": (0.55, 0.50, 0.46), "B": (0.42, 0.40, 0.38), "M": (0.42, 0.40, 0.38), "F": (0.16, 0.16, 0.17),
       "C": (0.75, 0.55, 0.20), "H": (0.62, 0.16, 0.18), "S": (0.10, 0.25, 0.65), "X": (0.2, 0.2, 0.2)}
def pose_m(n, d, th):
    m = d["m"]; g = d["group"]
    if g in ("B", "M"):
        ph = min(R.phi_B(th), lim["B"]) if g == "B" else R.phi_main(th)
        return m.translate([-xs, 0, -zp]).rotate([0, math.degrees(ph), 0]).translate([xs, 0, zp])
    if g == "C":
        cx, cz = P["cam_axis"]; return m.translate([-cx, 0, -cz]).rotate([0, th, 0]).translate([cx, 0, cz])
    return m
def shoe_m(th):
    _, _, info = R.rib(4, "B"); cx, cy, cz, nx, nz = info[-1]
    s = R.clamp_shoe().rotate([180, 0, 0])            # dome toward -Z
    ang = math.degrees(math.atan2(-nx, -nz))
    s = s.rotate([0, ang, 0])
    base = np.array([cx, cy, cz]) + np.array([nx, 0, nz]) * (P["rib_t"] / 2)
    s = s.translate(list(base))
    ph = min(R.phi_B(th), lim["B"])
    return s.translate([-xs, 0, -zp]).rotate([0, math.degrees(ph), 0]).translate([xs, 0, zp])
LIGHT = np.array([-0.4, -0.5, 0.75]); LIGHT /= np.linalg.norm(LIGHT)
def draw(ax, m, col, alpha=1.0):
    mm = m.to_mesh(); v = np.asarray(mm.vert_properties)[:, :3]; f = np.asarray(mm.tri_verts)
    v = v.copy(); v[:, 1] = -v[:, 1]                    # board Y-down -> plot Y-up
    tri = v[f]; n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    sh = 0.35 + 0.65 * np.clip(n @ LIGHT, 0, 1)
    fc = np.clip(np.array(col)[None, :] * sh[:, None] * 1.25, 0, 1)
    pc = Poly3DCollection(tri, facecolors=np.c_[fc, np.full(len(fc), alpha)], edgecolors="none"); ax.add_collection3d(pc)
def scene(th, title, fn, cover=False, elev=38, azim=-62):
    fig = plt.figure(figsize=(11, 8.5), dpi=110); ax = fig.add_subplot(111, projection="3d")
    for n, d in parts.items():
        if n in ("clamp_shoe_TPU", "spring_preload_shims", "test_coupon_tolerances"): continue
        if n == "drive_cover" and not cover: continue
        g = d["group"]; col = COL["rib"] if n.startswith("rib") else COL.get(g, (0.3, 0.3, 0.3))
        if n == "_servo": col = COL["S"]
        draw(ax, pose_m(n, d, th), col, 0.55 if n == "heart_proxy_fitcheck" else 1.0)
    draw(ax, shoe_m(th), (0.85, 0.75, 0.35))
    ax.set_xlim(20, 290); ax.set_ylim(-330, -170); ax.set_zlim(0, 80); ax.set_box_aspect((270, 160, 80))
    ax.view_init(elev=elev, azim=azim); ax.set_xlabel("board X mm"); ax.set_ylabel("-board Y mm"); ax.set_zlabel("Z (out of board) mm")
    ax.set_title(title, fontsize=11); fig.tight_layout(); fig.savefig(os.path.join(OUT, fn)); plt.close(fig)
poses = [(0, f"REST (servo 0 deg): rib min clearance {min(summ['rest'][k] for k in summ['rest'] if k.endswith('min_clear_mm')):.1f} mm, shoe gap {summ['rest']['shoe_gap_mm']:.1f} mm", "pose_rest.png"),
         (90, f"TENSE (servo 90 deg): main ribs close {P['phi_t_deg']} deg (tip {summ['tense_90deg']['R5_tip_travel_mm']:.1f} mm), R4 {P['phi_Bt_deg']} deg, shoe gap {summ['tense_90deg']['shoe_gap_mm']:.1f} mm", "pose_tightened.png"),
         (180, f"TAKEOVER (servo 180 deg): R4 spring-loads TPU shoe onto heart, ~{summ['contact_force']['shoe']['contact_force_N']:.2f} N (spring only)", "pose_clamped.png")]
for th, t, fn in poses: scene(th, t, fn)
scene(0, "REST with drive cover fitted (as built)", "pose_rest_cover.png", cover=True)
# section views at each rib plane
fig, axs = plt.subplots(1, 4, figsize=(18, 4.6), dpi=110)
for ax, i in zip(axs, (4, 5, 6, 7)):
    kind = R.present[i]; shp, pts, info = R.rib_shape2d(i, kind); w, h, ye, c = info[:4]
    al = np.linspace(0, math.pi, 200); ax.fill(P["heart_c"][0] + w * np.cos(al), h * np.sin(al), color=(0.7, 0.2, 0.2, 0.5), label=f"heart section y={ye:.0f}")
    for th, ls, lab in ((0, "-", "rest"), (90, "--", "tense"), (180, ":", "takeover")):
        ph = (min(R.phi_B(th), lim["B"]) if kind == "B" else R.phi_main(th))
        X, Z = np.array(shp.exterior.xy); dx, dz = X - xs, Z - zp
        ax.plot(xs + dx * math.cos(ph) + dz * math.sin(ph), zp - dx * math.sin(ph) + dz * math.cos(ph), ls, color="k", lw=1, label=lab)
    ax.plot([xs], [zp], "o", color="tab:blue"); ax.set_aspect("equal"); ax.set_xlim(95, 260); ax.set_ylim(0, 62)
    ax.set_title(f"R{i} ({kind}) section, pivot at x={xs:.0f} z={zp:.0f}"); ax.legend(fontsize=7, loc="upper right")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "sections_rib_planes.png")); plt.close(fig)
# travel vs servo angle
rows = list(csv.DictReader(open(os.path.join(MOT, "motion_table.csv"))))
t = [float(r["servo_deg"]) for r in rows]
fig, (a1, a2) = plt.subplots(2, 1, figsize=(9, 7), dpi=110, sharex=True)
for i in (4, 5, 6, 7):
    a1.plot(t, [float(r[f"R{i}_tip_travel_mm"]) for r in rows], label=f"R{i} tip travel")
    a2.plot(t, [float(r[f"R{i}_min_clear_mm"]) for r in rows], label=f"R{i} min clearance")
a2.plot(t, [float(r["shoe_gap_mm"]) for r in rows], "k--", label="clamp shoe gap")
for a in (a1, a2):
    for x0, x1, lab in ((0, 15, "rest dwell"), (75, 105, "tense dwell"), (165, 180, "takeover dwell")): a.axvspan(x0, x1, color="0.9")
    a.grid(alpha=0.3); a.legend(fontsize=8)
a1.set_ylabel("tip travel (mm)"); a2.set_ylabel("clearance to heart (mm)"); a2.set_xlabel("servo angle (deg)")
a1.set_title("Rib tip travel and heart clearance vs servo angle (cam-driven, spring-closed)")
fig.tight_layout(); fig.savefig(os.path.join(MOT, "travel_vs_servo.png")); plt.close(fig)
# cam profile plot
fig, ax = plt.subplots(figsize=(5, 5), dpi=110)
for tr, c in (("B", "tab:red"), ("M", "tab:blue")):
    pts = np.array(R.cam_cs(tr).to_polygons()[0]); ax.plot(pts[:, 0], pts[:, 1], color=c, label=f"track {tr}")
ax.set_aspect("equal"); ax.legend(); ax.set_title("cam tracks (servo axis view)"); ax.grid(alpha=0.3)
fig.savefig(os.path.join(MOT, "cam_profiles.png")); plt.close(fig)
print("ok")
