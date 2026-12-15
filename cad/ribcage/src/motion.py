"""Motion study: rib tip travel vs servo angle, clearance to heart proxy, shoe gap, contact force, collisions."""
import numpy as np, math, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ribcage as R
from scipy.spatial import cKDTree
from shapely.geometry import LineString
P = R.P; xs, zp = P["xs"], P["zp"]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motion"); os.makedirs(OUT, exist_ok=True)

# heart surface samples (half ellipsoid, z>=0) for signed distance
a, b, c = P["heart_ax"], P["heart_ay"], P["heart_az"]; hx, hy = P["heart_c"]
u = np.linspace(0, math.pi / 2, 500); v = np.linspace(0, 2 * math.pi, 1400)
U, V = np.meshgrid(u, v)
S = np.c_[(hx + a * np.cos(U) * np.cos(V)).ravel(), (hy + b * np.cos(U) * np.sin(V)).ravel(), (c * np.sin(U)).ravel()]
tree = cKDTree(S)
def sdist(p):
    d, _ = tree.query(p); ins = ((p[:, 0] - hx) / a) ** 2 + ((p[:, 1] - hy) / b) ** 2 + (p[:, 2] / c) ** 2 < 1
    d[ins & (p[:, 2] > 0)] *= -1; return d

def rot(p, phi):  # closing rotation about spine axis
    dx, dz = p[:, 0] - xs, p[:, 2] - zp; q = p.copy()
    q[:, 0] = xs + dx * math.cos(phi) + dz * math.sin(phi); q[:, 2] = zp - dx * math.sin(phi) + dz * math.cos(phi); return q

ribs = {}
for i, kind in R.present.items():
    shp, pts, info = R.rib_shape2d(i, kind)
    ring = LineString(list(shp.exterior.coords)); n = int(ring.length / 0.4)
    bd = np.array([ring.interpolate(t).coords[0] for t in np.linspace(0, ring.length, n)])
    y = R.ypos[i]; ys = sorted({y - P["rib_w"] / 2, y + P["rib_w"] / 2, info[2]})
    pp = np.vstack([np.c_[bd[:, 0], np.full(len(bd), yy), bd[:, 1]] for yy in ys])
    tip = np.array([[pts[-1][0], y, pts[-1][1]]])
    ribs[i] = dict(kind=kind, pts=pp, tip=tip, grp="B" if kind == "B" else "M")
# clamp shoe (B rib): from crown insert hole along inward normal
_, _, infoB = R.rib(4, "B")
cx, cy, cz, nx, nz = infoB[-1]
def shoe_pts(standoff):
    base = np.array([cx, cy, cz]) + np.array([nx, 0, nz]) * (P["rib_t"] / 2 + standoff)
    pts = []
    t1 = np.array([nz, 0, -nx]); t2 = np.array([0, 1, 0])
    for r in np.linspace(0, 6, 13):
        for th in np.linspace(0, 2 * math.pi, 36, endpoint=False):
            h = 2.5 + 0.8 * (1 - (r / 6) ** 2)
            pts.append(base + t1 * r * math.cos(th) + t2 * r * math.sin(th) + np.array([nx, 0, nz]) * h)
    return np.array(pts)
STANDOFF = 0.0

# free-motion contact angles (where would each part touch if unconstrained)
def contact_angle(pts):
    for ph in np.radians(np.arange(0, 15, 0.01)):
        if sdist(rot(pts, ph)).min() <= 0: return math.degrees(ph)
    return None
contact = {f"R{i}": contact_angle(r["pts"]) for i, r in ribs.items()}
contact["shoe"] = contact_angle(shoe_pts(STANDOFF))

LIM = dict(B=math.radians(min(contact["R4"], contact["shoe"])),
           M=math.radians(min(v for k, v in contact.items() if k in ("R5", "R6", "R7"))))
th = np.arange(0, 181, 1.0)
rows = []
for t in th:
    pm, pb = R.phi_main(t), R.phi_B(t)
    row = dict(servo_deg=t, phi_main_deg=math.degrees(pm), phi_B_deg=math.degrees(pb))
    for i, r in ribs.items():
        ph = min(pb, LIM["B"]) if r["grp"] == "B" else min(pm, LIM["M"])
        tp = rot(r["tip"], ph)[0]; t0 = r["tip"][0]
        row[f"R{i}_tip_travel_mm"] = float(np.hypot(tp[0] - t0[0], tp[2] - t0[2]))
        row[f"R{i}_min_clear_mm"] = float(sdist(rot(r["pts"], ph)).min())
    row["shoe_gap_mm"] = float(sdist(rot(shoe_pts(STANDOFF), min(pb, LIM["B"]))).min())
    row["phi_B_actual_deg"] = math.degrees(min(pb, LIM["B"])); row["phi_main_actual_deg"] = math.degrees(min(pm, LIM["M"]))
    row["B_cam_liftoff_mm"] = max(0.0, R.LC * (math.sin(pb) - math.sin(min(pb, LIM["B"]))) + (R.B_OVERTRAVEL * R.smooth((t - 105) / 60)))
    rows.append(row)

# contact force estimate (spring stage): spring pushes lever up at arm Ls; contact at arm Lc from axis
Ls = xs - P["spring_x"]
SPR = dict(k_N_per_mm=0.15, free_mm=16.0, installed_rest_mm=10.0)   # recommended target spring (see RIBCAGE.md)
def spring_len(phi): return SPR["installed_rest_mm"] + Ls * math.sin(phi)
def spring_F(phi): return max(0.0, SPR["k_N_per_mm"] * (SPR["free_mm"] - spring_len(phi)))
force = {}
for name, pts, ph_c in [("shoe", shoe_pts(STANDOFF), contact["shoe"])] + [(f"R{i}", r["pts"], contact[f"R{i}"]) for i, r in ribs.items()]:
    if ph_c is None: continue
    q = rot(pts, math.radians(ph_c)); k = np.argmin(sdist(q)); p = q[k]
    arm = math.hypot(p[0] - xs, p[2] - zp)
    F = spring_F(math.radians(ph_c)) * Ls / arm
    force[name] = dict(contact_deg=round(ph_c, 2), arm_mm=round(arm, 1), spring_N=round(spring_F(math.radians(ph_c)), 3),
                       contact_force_N=round(F, 3), contact_force_gf=round(F / 9.81 * 1000, 1))
# worst case: a stiffer/longer spring than recommended (k=0.5, free 20)
SPRw = dict(k_N_per_mm=0.5, free_mm=20.0, installed_rest_mm=10.0)
Fw = SPRw["k_N_per_mm"] * (SPRw["free_mm"] - SPRw["installed_rest_mm"]) * Ls / min(v["arm_mm"] for v in force.values())
# servo torque demand (cam must compress spring): F_follower * dr/dtheta
def cam_torque(t, track):
    dr = (R.cam_r(t + 0.5, track, R.B_OVERTRAVEL) - R.cam_r(t - 0.5, track, R.B_OVERTRAVEL)) / math.radians(1)
    ph = R.phi_B(t) if track == "B" else R.phi_main(t)
    Ff = spring_F(ph) * Ls / R.LC
    return abs(Ff * dr)
tq = max(cam_torque(t, "B") + cam_torque(t, "M") for t in th[1:-1])

summary = dict(rest=rows[0], tense_90deg=rows[90], takeover_180deg=rows[180], free_contact_angle_deg=contact,
               spring=SPR, contact_force=force,
               worst_case_stiff_spring=dict(spring=SPRw, max_contact_force_N=round(Fw, 3), gf=round(Fw / 9.81 * 1000, 1)),
               servo_peak_torque_Nmm=round(tq, 2), servo_peak_torque_kgcm=round(tq / 98.1, 4))
json.dump(summary, open(os.path.join(OUT, "motion_summary.json"), "w"), indent=1)
import csv
with open(os.path.join(OUT, "motion_table.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader()
    for r in rows: w.writerow({k: round(v, 3) for k, v in r.items()})
print(json.dumps({k: summary[k] for k in summary if k not in ("rest", "tense_90deg", "takeover_180deg")}, indent=0))
for lab, r in (("rest", rows[0]), ("tense", rows[90]), ("takeover", rows[180])):
    print(lab, {k: round(v, 2) for k, v in r.items()})
