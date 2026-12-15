"""Interference check of the assembly at rest / tense / takeover poses (manifold boolean volumes)."""
import os, sys, math, itertools, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ribcage as R
from manifold3d import Manifold
P = R.P; xs, zp = P["xs"], P["zp"]
parts = R.build(); parts["_servo"] = dict(m=R.servo_model(), group="F")
def pose(m, grp, pb, pm, th):
    if grp in ("B", "M"):
        ph = math.degrees(pb if grp == "B" else pm)
        return m.translate([-xs, 0, -zp]).rotate([0, ph, 0]).translate([xs, 0, zp])  # +Y rot: +X side goes -Z
    if grp == "C":
        cx, cz = P["cam_axis"]; return m.translate([-cx, 0, -cz]).rotate([0, th, 0]).translate([cx, 0, cz])
    return m
skip = {"clamp_shoe_TPU", "spring_preload_shims", "test_coupon_tolerances"}
# expected contacts: bolted rib roots on stubs share faces (touching only), rod bores n/a
res = {}
for lab, th in (("rest", 0), ("tense", 90), ("takeover", 180)):
    pb, pm = R.phi_B(th), R.phi_main(th)
    M = {n: pose(d["m"], d["group"], pb, pm, th) for n, d in parts.items() if n not in skip}
    hits = []
    for a, b in itertools.combinations(M, 2):
        v = (M[a] ^ M[b]).volume()
        if v > 0.5: hits.append((a, b, round(v, 2)))
    res[lab] = hits; print(lab, hits)
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motion", "interference.json"), "w"), indent=1)
