"""W15 Heart ribcage + takeover clamp - parametric CAD (Python + manifold3d).
Board coords (mm): X right, Y DOWN from board top-left, Z out of board front face (z=0).
Run: python3 ribcage.py  -> writes ../stl/*.stl (print orientation) + ../cad/assembly_parts.npz-free pickles.
"""
import numpy as np, math, json, os, pickle
from manifold3d import Manifold, CrossSection
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "stl")
SEG = 64

# ---------------- parameters ----------------
P = dict(
    heart_c=(190.0, 240.0), heart_ax=52.0, heart_ay=65.0, heart_az=40.0,   # proxy envelope
    ratchet_c=(280.0, 310.0), ratchet_keepout_r=45.0,
    xs=100.0, zp=13.0,                 # spine pivot axis (along Y)
    pitch=13.0, y0=186.0, npos=10,
    hub_r=6.0, hub_flat_z=8.0,         # hubs flattened at z=8 (print face)
    stub_len=26.0, stub_w=7.0, stub_top=13.0,
    rib_w=7.0, rib_t=4.0, clear=6.0, clear_B=7.0,
    tip_frac=0.74, bolt_dx=(9.0, 21.0),
    lever_tip_x=58.0, lever_top=15.5, spring_x=68.0,
    cam_axis=(58.0, 30.5), cam_R0=11.0,
    phi_t_deg=2.5, phi_Bt_deg=1.3, phi_B_deg=3.6,
    plate_t=4.0, insert_d=4.0, rod_fix_d=3.3, rod_rot_d=3.6, m3_clear=3.4,
)
present = {4: "B", 5: "N", 6: "N", 7: "BENT"}
ypos = [P["y0"] + P["pitch"] * i for i in range(P["npos"])]

# ---------------- primitives ----------------
def box(x0, x1, y0, y1, z0, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])

def cyl_z(x, y, z0, z1, r, seg=SEG):
    return Manifold.cylinder(z1 - z0, r, r, seg).translate([x, y, z0])

def cyl_y(x, z, y0, y1, r, seg=SEG, tear=False):
    cs = CrossSection.circle(r, seg)
    if tear:  # teardrop pointing +Z (printable horizontal hole when printed Z-up)
        k = r * 1.414
        cs = cs + CrossSection([[(-r * 0.7071, r * 0.7071), (0, k), (r * 0.7071, r * 0.7071), (0, 0)]])
    return extrude_xz(cs, y0, y1).translate([x, 0, z])

def extrude_xz(cs, y0, y1):
    """CrossSection in (x,z) -> solid spanning y0..y1."""
    m = Manifold.extrude(cs, y1 - y0)            # (u,v,h)
    m = m.rotate([90, 0, 0])                     # -> (u, -h, v)
    return m.translate([0, y1, 0])

def poly_cs(shp):
    if shp.geom_type == "MultiPolygon":
        shp = max(shp.geoms, key=lambda g: g.area)
    ext = list(shp.exterior.coords)[:-1]
    if Polygon(ext).exterior.is_ccw is False:
        ext = ext[::-1]
    loops = [ext]
    for h in shp.interiors:
        c = list(h.coords)[:-1]
        loops.append(c[::-1] if Polygon(c).exterior.is_ccw else c)
    return CrossSection(loops)

def hole_z(x, y, d, z0=-1, z1=100):
    return cyl_z(x, y, z0, z1, d / 2, 32)

# ---------------- heart proxy ----------------
def heart_section(y):
    cx, cy = P["heart_c"]; t = 1 - ((y - cy) / P["heart_ay"]) ** 2
    if t <= 0: return 0.0, 0.0
    return P["heart_ax"] * math.sqrt(t), P["heart_az"] * math.sqrt(t)

def heart_proxy():
    cx, cy = P["heart_c"]
    m = Manifold.sphere(1.0, 128).scale([P["heart_ax"], P["heart_ay"], P["heart_az"]])
    return m.trim_by_plane([0, 0, 1], 0.0).translate([cx, cy, 0])

# ---------------- ribs ----------------
def rib_centerline(i, kind):
    y = ypos[i]; lo, hi = y - P["rib_w"] / 2, y + P["rib_w"] / 2
    ye = min(max(P["heart_c"][1], lo), hi)            # largest heart section inside slab
    w, h = heart_section(ye)
    c = P["clear_B"] if kind == "B" else P["clear"]
    d = c + P["rib_t"] / 2
    zc = P["stub_top"] + P["rib_t"] / 2
    cx = P["heart_c"][0]
    al = np.linspace(math.pi, 0, 900)
    px, pz = cx + w * np.cos(al), h * np.sin(al)
    nx, nz = np.cos(al) / w, np.sin(al) / h
    nn = np.hypot(nx, nz); nx, nz = nx / nn, nz / nn
    qx, qz = px + d * nx, pz + d * nz
    xend = cx + P["tip_frac"] * w
    sel = (qz >= zc) & ~((qx > xend) & (np.arange(len(al)) > len(al) // 2))
    idx = np.where(sel)[0]
    k0, k1 = idx[0], idx[-1]
    arch = list(zip(qx[k0:k1 + 1], qz[k0:k1 + 1]))
    xj = arch[0][0]
    root = [(P["xs"] + 6.6, zc), (xj, zc)]   # starts clear of hub radius
    pts = root + arch[1:]
    if kind == "BENT":   # kink outer 45% of the arch 6 deg toward heart, plus dropped tip
        L = LineString(pts); s_k = 0.55 * L.length
        kp = L.interpolate(s_k); kx, kz = kp.x, kp.y
        a = math.radians(6.0); ca, sa = math.cos(a), math.sin(a)  # kinked AWAY from heart (forced/pried look); ca, sa = math.cos(a), math.sin(a)
        newp = []
        acc = 0.0
        for j, (x, z) in enumerate(pts):
            if j > 0: acc += math.hypot(x - pts[j - 1][0], z - pts[j - 1][1])
            if acc > s_k:
                dx, dz = x - kx, z - kz
                x, z = kx + dx * ca - dz * sa, kz + dx * sa + dz * ca
            newp.append((x, z))
        pts = newp
    return pts, (w, h, ye, c)

def rib_shape2d(i, kind):
    pts, info = rib_centerline(i, kind)
    t = P["rib_t"]
    shp = LineString(pts).buffer(t / 2, cap_style=2, join_style=1, resolution=16)
    shp = shp.buffer(5.0, join_style=1).buffer(-5.0, join_style=1)  # fillet concave corners
    # restore flat root underside at stub_top (closing may round it)
    return shp, pts, info

def rib(i, kind):
    shp, pts, info = rib_shape2d(i, kind)
    y = ypos[i]
    m = extrude_xz(poly_cs(shp.simplify(0.02)), y - P["rib_w"] / 2, y + P["rib_w"] / 2)
    if kind == "B":   # clamp saddle: thicker in +Y around crown
        L = LineString(pts); cp = None
        best = 1e9
        for s in np.linspace(0.3, 0.8, 400) * L.length:
            p = L.interpolate(s)
            if abs(p.x - P["heart_c"][0]) < best: best, cp, sc = abs(p.x - P["heart_c"][0]), p, s
        seg = LineString([L.interpolate(s).coords[0] for s in np.linspace(sc - 13, sc + 13, 40)])
        sad = seg.buffer(P["rib_t"] / 2, cap_style=2, join_style=1)
        m = m + extrude_xz(poly_cs(sad), y - P["rib_w"] / 2, y + 7.5)
        # radial insert hole at crown (normal ~ -Z there), centered y+2
        p1 = L.interpolate(sc - 1); p2 = L.interpolate(sc + 1)
        tx, tz = p2.x - p1.x, p2.y - p1.y; tl = math.hypot(tx, tz); tx, tz = tx / tl, tz / tl
        nx, nz = tz, -tx                     # inward normal (toward heart)
        if nz > 0: nx, nz = -nx, -nz
        ang = math.degrees(math.atan2(nx, -nz))
        hole = Manifold.cylinder(20, P["insert_d"] / 2, P["insert_d"] / 2, 32).translate([0, 0, -10])
        hole = hole.rotate([0, ang, 0]).translate([cp.x, y + 2.0, cp.y])
        m = m - hole
        info = info + ((cp.x, y + 2.0, cp.y, nx, nz),)
    # root bolt holes (along Z)
    for dx in P["bolt_dx"]:
        hx = P["xs"] + dx
        if kind == "BENT" and dx == P["bolt_dx"][1]:  # misfit: re-drilled slot
            m = m - (hole_z(hx - 1.0, y, P["m3_clear"], 0, 40) + hole_z(hx + 1.0, y, P["m3_clear"], 0, 40)
                     + box(hx - 1.0, hx + 1.0, y - P["m3_clear"] / 2, y + P["m3_clear"] / 2, 0, 40))
        else:
            m = m - hole_z(hx, y, P["m3_clear"], 0, 40)
    # tip hole (planned sternum bolt) through rib thickness
    (x1, z1), (x0, z0) = pts[-1], pts[-6]
    tx, tz = x1 - x0, z1 - z0; tl = math.hypot(tx, tz); tx, tz = tx / tl, tz / tl
    hx, hz = x1 - 6 * tx, z1 - 6 * tz
    nang = math.degrees(math.atan2(-tz, tx))
    th = Manifold.cylinder(20, 1.7, 1.7, 32).translate([0, 0, -10]).rotate([0, nang, 0]).translate([hx, y, hz])
    m = m - th
    return m, pts, info

# ---------------- rotating rockers ----------------
def hub_profile_cs(r):
    c = CrossSection.circle(r, SEG)
    cut = CrossSection.square([4 * r, 4 * r]).translate([-2 * r, P["hub_flat_z"] - P["zp"] - 4 * r])
    return c - cut

def hub(y0, y1, r=None):
    r = r or P["hub_r"]
    return extrude_xz(hub_profile_cs(r), y0, y1).translate([P["xs"], 0, P["zp"]])

def stub(y, fixed=False):
    w = P["stub_w"]; xs = P["xs"]
    z0 = P["plate_t"] if fixed else P["hub_flat_z"]
    m = box(xs, xs + P["stub_len"], y - w / 2, y + w / 2, z0, P["stub_top"])
    m = m + cyl_z(xs + P["stub_len"], y, z0, P["stub_top"], w / 2)
    for dx in P["bolt_dx"]:
        m = m - hole_z(xs + dx, y, P["insert_d"], z0 + (0.0 if not fixed else 1.0), 30)
    return m

def lever(y):
    xs, xt = P["xs"], P["lever_tip_x"]
    z0, z1 = P["hub_flat_z"], P["lever_top"]
    m = box(xt, xs - 2, y - 3.5, y + 3.5, z0, z1)
    m = m + cyl_z(xt, y, z0, z1, 5.0) + cyl_z(P["spring_x"], y, z0, z1, 5.5)
    m = m - hole_z(xt, y, P["insert_d"])                                   # follower screw insert
    m = m - cyl_z(P["spring_x"], y, z0 - 1, z0 + 4.0, 3.7)                 # spring pocket
    return m

def rod_bore(y0, y1, d):
    return cyl_y(P["xs"], P["zp"], y0 - 1, y1 + 1, d / 2, 32, tear=True)

def rocker_B():
    y = ypos[4]; a, b = y - 6, y + 6
    m = hub(a, b) + stub(y) + lever(y)
    return m - rod_bore(a, b, P["rod_rot_d"])

def comb():
    a, b = ypos[5] - 6, ypos[7] + 6
    m = hub(a, b) + lever(ypos[5])
    for i in (5, 6, 7): m = m + stub(ypos[i])
    # web joining stubs for stiffness (hidden, low)
    m = m + box(P["xs"] + 4, P["xs"] + 8, ypos[5], ypos[7], P["hub_flat_z"], P["stub_top"] - 1)
    return m - rod_bore(a, b, P["rod_rot_d"])

# ---------------- cam stack ----------------
def smooth(u):
    u = min(max(u, 0.0), 1.0); return 0.5 - 0.5 * math.cos(math.pi * u)

def phi_main(th):  # deg servo -> rad rib angle
    return math.radians(P["phi_t_deg"]) * smooth((th - 15) / 60)

def phi_B(th):  # B rib closes less when tense (shoe stays clear), then clamps in takeover band
    return math.radians(P["phi_Bt_deg"]) * smooth((th - 15) / 60) + math.radians(P["phi_B_deg"] - P["phi_Bt_deg"]) * smooth((th - 105) / 60)

LC = P["xs"] - P["lever_tip_x"]   # 42 mm follower arm
def cam_r(th, track, overtravel=0.0):
    f = phi_B if track == "B" else phi_main
    th = min(max(th, 0), 180)
    extra = overtravel * smooth((th - 105) / 60) if track == "B" else 0
    return P["cam_R0"] - LC * math.sin(f(th)) - extra

B_OVERTRAVEL = 0.9  # mm extra drop on B track past nominal so the shoe is spring-loaded, not cam-held

def cam_cs(track):
    pts = []
    for k in range(720):
        beta = 360.0 * k / 720
        th = (-90.0 - beta) % 360.0      # servo angle whose contact point is at polar angle beta
        if th <= 180: r = cam_r(th, track, B_OVERTRAVEL)
        else:
            u = (th - 180) / 180.0
            r = cam_r(180, track, B_OVERTRAVEL) + (P["cam_R0"] - cam_r(180, track, B_OVERTRAVEL)) * smooth(u)
        pts.append((r * math.cos(math.radians(beta)), r * math.sin(math.radians(beta))))
    return CrossSection([pts])

def cam_stack():
    y4, y5 = ypos[4], ypos[5]
    cx, cz = P["cam_axis"]
    m = extrude_xz(cam_cs("B"), y4 - 3.5, y4 + 3.5) + extrude_xz(cam_cs("M"), y5 - 3.5, y5 + 3.5)
    m = m + extrude_xz(CrossSection.circle(6.0, SEG), y4 - 5.5, y5 + 3.5)          # hub
    m = m + extrude_xz(CrossSection.circle(P["cam_R0"] + 0.5, SEG), y4 - 5.5, y4 - 3.5)  # horn plate (horn arms trimmed to R10.5)
    m = m.translate([cx, 0, cz])
    m = m - cyl_y(cx, cz, y4 - 6.5, y5 + 4.5, 3.8, 32)                            # horn hub / screw access
    m = m - box(cx - 11, cx + 11, y4 - 6.5, y4 - 5.5 + 1.6, cz - 3.0, cz + 3.0)    # trimmed double-arm horn slot
    m = m - box(cx - 0.6, cx + 0.6, y5 + 2.9, y5 + 4.5, cz + P["cam_R0"] - 1.6, cz + 20)  # index notch (rest=0deg at top)
    return m

# ---------------- servo (reference model only) + mount ----------------
SV = dict(L=22.5, W=12.1, H=22.4, ear_span=32.5, ear_t=2.5, ear_from_top=6.8, hole_sp=27.8,
          shaft_from_end=5.9, top_face_y=228.0)   # FS90 body per Core Electronics listing; ear/shaft offsets UNVERIFIED - measure yours
def servo_body_center_x():
    return P["cam_axis"][0] - (SV["L"] / 2 - SV["shaft_from_end"])

def servo_model():
    cx, cz = P["cam_axis"]; bx = servo_body_center_x(); ty = SV["top_face_y"]
    m = box(bx - SV["L"] / 2, bx + SV["L"] / 2, ty - SV["H"], ty, cz - SV["W"] / 2, cz + SV["W"] / 2)
    ey1 = ty - SV["ear_from_top"]
    m = m + box(bx - SV["ear_span"] / 2, bx + SV["ear_span"] / 2, ey1 - SV["ear_t"], ey1, cz - SV["W"] / 2, cz + SV["W"] / 2)
    m = m + cyl_y(cx, cz, ty, ty + 4.0, 2.4) + cyl_y(cx, cz, ty - 1, ty + 0.5, 6.0)
    m = m + box(cx - 10.5, cx + 10.5, ty + 2.5, ty + 4.5, cz - 2.8, cz + 2.8)   # horn (arms trimmed)
    return m

def servo_mount():
    cx, cz = P["cam_axis"]; bx = servo_body_center_x(); ty = SV["top_face_y"]
    ey0 = ty - SV["ear_from_top"] - SV["ear_t"]      # ears sit on wall face at y=ey0
    wy0, wy1 = ey0 - 3.0, ey0
    zb = P["plate_t"] + 2.0   # sits on 6 mm insert bosses
    m = box(33, 78, wy0, wy1, zb, cz + SV["W"] / 2 + 5)
    m = m - box(bx - SV["L"] / 2 - 0.4, bx + SV["L"] / 2 + 0.4, wy0 - 1, wy1 + 1, cz - SV["W"] / 2 - 0.4, cz + SV["W"] / 2 + 0.4)
    for s in (-1, 1):
        m = m - cyl_y(bx + s * SV["hole_sp"] / 2, cz, wy0 - 1, wy1 + 1, 0.85, 24)  # pilot for supplied screws
    # foot flange toward -Y with 2 slotted M3 holes
    foot = box(33, 78, wy0 - 12, wy1, zb, zb + 3)
    for fx in (36, 72):
        foot = foot - (hole_z(fx, wy0 - 6 - 2, P["m3_clear"]) + hole_z(fx, wy0 - 6 + 2, P["m3_clear"])
                       + box(fx - 1.7, fx + 1.7, wy0 - 8, wy0 - 4, 0, 20))
    m = m + foot
    for gx in (34.5, 76.5):  # gussets
        m = m + box(gx - 1.5, gx + 1.5, wy0 - 10, wy0, zb, zb + 14)
    return m, (wy0, wy1)

SERVO_FOOT = None

# ---------------- spine plate (left backplate) ----------------
COVER = dict(x0=30.0, x1=88.0, y0=196.0, y1=262.0, z1=46.0)
def spine_plate():
    xs = P["xs"]; t = P["plate_t"]
    m = box(26, 130, 176, 322, 0, t)
    m = m - box(116, 131, 300, 323, -1, t + 1)               # notch for tie / dovetail region rebuilt below
    m = m + box(116, 130, 300, 311.5, 0, t)
    # fixed empty posts 0..3, 8, 9 (hub + pedestal + stub w/ inserts)
    spans = {0: (180, 192), 1: (193, 205), 2: (206, 218), 3: (219, 231), 8: (284, 296), 9: (297, 309)}
    for i, (a, b) in spans.items():
        m = m + hub(a, b) + box(xs - 5, xs + 5, a, b, 0, P["zp"]) + stub(ypos[i], fixed=True)
    m = m + box(xs - 5, xs + 5, 284, 309, 0, 8) + box(xs - 5, xs + 5, 180, 231, 0, 8)
    m = m - rod_bore(180, 309, P["rod_fix_d"])
    # spring cups (floor z=2) with guide pins
    for y in (ypos[4], ypos[5]):
        m = m + cyl_z(P["spring_x"], y, 0, 6, 5.5)
        m = m - cyl_z(P["spring_x"], y, 2, 7, 3.7)
        m = m + cyl_z(P["spring_x"], y, 1.5, 7.0, 1.25, 24)
    # servo foot inserts
    _, (wy0, wy1) = servo_mount()
    for fx in (36, 72):
        m = m + cyl_z(fx, wy0 - 6, 0, 6, 4.0); m = m - hole_z(fx, wy0 - 6, P["insert_d"], 1.0)
    # cover tab inserts
    for (cx, cy) in ((COVER["x0"] - 0, COVER["y0"] - 4), (COVER["x1"] - 4, COVER["y0"] - 4),
                     (COVER["x0"] - 0, COVER["y1"] + 4), (COVER["x1"] - 4, COVER["y1"] + 4)):
        m = m + cyl_z(cx, cy, 0, 6, 4.0); m = m - hole_z(cx, cy, P["insert_d"], 1.0)
    # board fixing holes (M3 through board, nut in rear cavity)
    for (hx, hy) in ((32, 182), (32, 316), (88, 182), (88, 316), (60, 290), (118, 260)):
        m = m - hole_z(hx, hy, P["m3_clear"])
    m = m - hole_z(46, 205, 9.0)                       # servo cable pass-through
    # dovetail socket for bottom tie
    m = m - dovetail(130, 316.5, clearance=0.15)
    m = m - hole_z(122, 316.5, P["m3_clear"])
    return m

def dovetail(x_edge, yc, clearance=0.0):
    c = clearance
    pts = [(x_edge + 0.01, yc - 3 - c), (x_edge - 10 - c, yc - 5 - c), (x_edge - 10 - c, yc + 5 + c), (x_edge + 0.01, yc + 3 + c)]
    cs = CrossSection([pts])
    return Manifold.extrude(cs, P["plate_t"] + 2).translate([0, 0, -1])

def bottom_tie():
    t = P["plate_t"]
    m = box(130, 236, 311.5, 321.5, 0, t) + dovetail(130.02, 316.5).translate([0, 0, 1]).trim_by_plane([0, 0, -1], -t).trim_by_plane([0, 0, 1], 0)
    m = m + Manifold.extrude(CrossSection([[(130.01, 316.5 - 3), (120, 316.5 - 5), (120, 316.5 + 5), (130.01, 316.5 + 3)]]), t)
    m = m - hole_z(122, 316.5, P["m3_clear"])
    for hx in (160, 200): m = m - hole_z(hx, 316.5, P["m3_clear"])
    m = m + cyl_z(229, 316.5, 0, 8, 5.0) - hole_z(229, 316.5, P["insert_d"], 1.0)   # ratchet interface boss
    return m

def sternum_rail():
    t = P["plate_t"]; x = 256.0
    m = box(250, 262, 172, 264, 0, t)
    for i in range(6):
        m = m + cyl_z(x, ypos[i], 0, 12, 5.0) - hole_z(x, ypos[i], P["insert_d"], 4.0)
    for hy in (176.5, 259.5): m = m - hole_z(x, hy, P["m3_clear"])
    return m

def drive_cover():
    c = COVER; t = 2.0
    m = box(c["x0"], c["x1"], c["y0"], c["y1"], P["plate_t"], c["z1"])
    m = m - box(c["x0"] + t, c["x1"] - t, c["y0"] + t, c["y1"] - t, P["plate_t"] - 1, c["z1"] - t)
    for y in (ypos[4], ypos[5]):  # lever slots in +X wall
        m = m - box(c["x1"] - t - 1, c["x1"] + 1, y - 6.5, y + 6.5, P["plate_t"] - 1, 21)
    m = m - box(c["x0"] - 1, c["x0"] + t + 1, 200, 214, P["plate_t"] - 1, 12)   # cable relief
    for (cx, cy) in ((c["x0"], c["y0"] - 4), (c["x1"] - 4, c["y0"] - 4), (c["x0"], c["y1"] + 4), (c["x1"] - 4, c["y1"] + 4)):
        tab = box(cx - 4, cx + 4, min(cy, c["y0"]) if cy < c["y0"] else c["y1"] - 1,
                  c["y0"] + 1 if cy < c["y0"] else cy + 4, P["plate_t"] + 2, P["plate_t"] + 4.5)
        tab = tab + cyl_z(cx, cy, P["plate_t"] + 2, P["plate_t"] + 4.5, 4.0)
        m = m + (tab - hole_z(cx, cy, P["m3_clear"]))
    # riveted-plate look: raised rivet heads on top
    for rx in np.linspace(c["x0"] + 5, c["x1"] - 5, 6):
        for ry in (c["y0"] + 5, c["y1"] - 5):
            m = m + Manifold.sphere(1.6, 24).scale([1, 1, 0.6]).translate([rx, ry, c["z1"]])
    return m

def clamp_shoe():
    m = Manifold.cylinder(2.5, 6.0, 6.0, SEG) + Manifold.sphere(6.0, SEG).scale([1, 1, 0.8 / 6]).translate([0, 0, 2.5]).trim_by_plane([0, 0, 1], 2.5)
    return m - Manifold.cylinder(2.5, 1.25, 1.25, 24).translate([0, 0, -0.01])  # M3 screw tip self-taps into TPU from flat side

def spring_shims():
    m = None
    for k, th in enumerate((0.5, 1.0, 1.5, 2.0)):
        s = (Manifold.cylinder(th, 3.4, 3.4, 48) - Manifold.cylinder(th + 1, 1.6, 1.6, 24).translate([0, 0, -0.5])).translate([k * 9.0, 0, 0])
        m = s if m is None else m + s
    for k, th in enumerate((0.5, 1.0, 1.0, 2.0)):   # rib-root lift shims (under rib root on stub, 2 bolt holes)
        L = P["bolt_dx"][1] - P["bolt_dx"][0] + 8
        s = box(0, L, 0, P["stub_w"], 0, th) - hole_z(4, P["stub_w"] / 2, P["m3_clear"]) - hole_z(L - 4, P["stub_w"] / 2, P["m3_clear"])
        m = m + s.translate([k * (L + 3), 12, 0])
    return m

def test_coupon():
    m = box(0, 64, 0, 22, 0, 12)
    for k, d in enumerate((3.2, 3.3, 3.5, 3.6)):          # horizontal rod bores (teardrop) along Y
        m = m - cyl_y(8 + k * 14, 6.5, -1, 23, d / 2, 32, tear=True)
    m = m + box(0, 64, 22, 34, 0, 6)
    for k, d in enumerate((3.8, 3.9, 4.0, 4.1, 4.2)):      # insert holes
        m = m - hole_z(7 + k * 12.5, 28, d, 1.0)
    for k in range(5):                                      # engraved index notches
        m = m - box(6 + k * 12.5, 8 + k * 12.5, 33, 35, 4.5, 7)
    return m

# ---------------- build all ----------------
def build():
    parts = {}
    for i, kind in present.items():
        m, pts, info = rib(i, kind)
        name = {"B": "rib_R4_largest_clamp", "N": f"rib_R{i}", "BENT": f"rib_R{i}_bent_misfit"}[kind]
        parts[name] = dict(m=m, group="B" if kind == "B" else "M", print="rib", pts=pts, info=info, i=i)
    parts["rocker_B"] = dict(m=rocker_B(), group="B", print="flat")
    parts["comb_R5_R7"] = dict(m=comb(), group="M", print="flat")
    parts["spine_plate"] = dict(m=spine_plate(), group="F", print="flat")
    parts["bottom_tie"] = dict(m=bottom_tie(), group="F", print="flat")
    parts["sternum_rail"] = dict(m=sternum_rail(), group="F", print="flat")
    parts["cam_stack"] = dict(m=cam_stack(), group="C", print="cam")
    parts["servo_mount"] = dict(m=servo_mount()[0], group="F", print="wall")
    parts["drive_cover"] = dict(m=drive_cover(), group="F", print="flip")
    parts["clamp_shoe_TPU"] = dict(m=clamp_shoe(), group="X", print="asis")
    parts["spring_preload_shims"] = dict(m=spring_shims(), group="X", print="asis")
    parts["test_coupon_tolerances"] = dict(m=test_coupon(), group="X", print="asis")
    parts["heart_proxy_fitcheck"] = dict(m=heart_proxy(), group="H", print="flat")
    return parts

def to_print(m, mode):
    if mode == "rib": m = m.rotate([90, 0, 0])
    elif mode == "cam": m = m.rotate([-90, 0, 0])
    elif mode == "wall": m = m.rotate([90, 0, 0])
    elif mode == "flip": m = m.rotate([180, 0, 0])
    lo, hi = m.bounding_box()[:3], m.bounding_box()[3:]
    return m.translate([-lo[0], -lo[1], -lo[2]])

def write_stl(m, path):
    import trimesh
    mesh = m.to_mesh()
    tm = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts), process=True)
    tm.export(path)
    return tm

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    parts = build()
    report = {}
    for name, d in parts.items():
        pm = to_print(d["m"], d["print"])
        write_stl(pm, os.path.join(OUT, name + ".stl"))
        report[name] = dict(status=str(d["m"].status()), tris=d["m"].num_tri())
    # assembly (board coords) meshes for motion/render
    asm = {}
    for name, d in parts.items():
        mm = d["m"].to_mesh()
        asm[name] = dict(v=np.asarray(mm.vert_properties)[:, :3], f=np.asarray(mm.tri_verts), group=d["group"],
                         pts=d.get("pts"), info=d.get("info"), i=d.get("i"))
    sm = servo_model().to_mesh()
    asm["_servo_ref"] = dict(v=np.asarray(sm.vert_properties)[:, :3], f=np.asarray(sm.tri_verts), group="F", pts=None, info=None, i=None)
    with open(os.path.join(HERE, "assembly.pkl"), "wb") as fh: pickle.dump(dict(asm=asm, P=P, ypos=ypos, present=present), fh)
    print(json.dumps(report, indent=1))
