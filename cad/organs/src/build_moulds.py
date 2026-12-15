"""Heart + lung moulds (cavity block + solid lid + core lids). Lung-R mould split into two A1-Mini sections
with bolted ears + dowels. Run after build_heart.py and build_lungs.py."""
import numpy as np, json, sys
import manifold3d as mf
import hf
from mould import *

DOWEL_D, DOWEL_L = 5.0, 10.0   # 5 mm dowel (printed pin provided, or cut 5 mm steel/bamboo rod)
EAR_W, EAR_L = 14.0, 24.0
SPLIT_Y = 0.0
report = {}


def load(name):
    d = np.load(os.path.join(BUILD, name))
    return {k: d[k] for k in d.files}


def heart():
    d = load('heart.npz')
    M = Mould('heart', d['H'], d['flange'], d['org'], tuple(d['origin']), cores={'core6': d['C6']})
    r = {}
    r['block'] = M.export_block(M.block(), 'moulds_heart', 'heart_mould_block.stl')[0]
    r['lid_solid'] = M.export_lid(M.lid(), 'moulds_heart', 'heart_mould_lid_solid.stl')[0]; r['feed_solid'] = M.last_feed
    r['lid_core6'] = M.export_lid(M.lid('core6'), 'moulds_heart', 'heart_mould_lid_core_6mm.stl')[0]; r['feed_core'] = M.last_feed
    report['heart'] = r


def lung(key, nm):
    d = load(f'lung_{key}.npz')
    M = Mould(nm, d['H'], d['flange'], d['org'], tuple(d['origin']), cores={'core2p5': d['C25'], 'core3p0': d['C30']},
              pins=[tuple(p) for p in d['holes']], pin_d=3.4, tf=float(d['tf']))
    sub = f'moulds_{nm}'
    r = {}
    if key == 'L':
        r['block'] = M.export_block(M.block(), sub, f'{nm}_mould_block.stl')[0]
        r['lid_solid'] = M.export_lid(M.lid(), sub, f'{nm}_mould_lid_solid.stl')[0]; r['feed_solid'] = M.last_feed
        for c in ('core2p5', 'core3p0'):
            r[f'lid_{c}'] = M.export_lid(M.lid(c), sub, f'{nm}_mould_lid_{c}.stl')[0]; r[f'feed_{c}'] = M.last_feed
        report[nm] = r
        return
    # ---- split right-lung mould at y = SPLIT_Y
    M.bolts = [b for b in M.bolts if abs(b[1] - SPLIT_Y) > 16]
    B = M.block()
    zt = M.ztop
    big = 1000
    halves = {'A_top': hf.box(-big, -big, -big, big, SPLIT_Y, big), 'B_bottom': hf.box(-big, SPLIT_Y, -big, big, big, big)}
    ears, ear_bolts, dowels = [], [], []
    for side in (-1, 1):
        xe = M.x0 - EAR_W if side < 0 else M.x1
        ears.append(hf.box(xe, SPLIT_Y - EAR_L / 2, 0, xe + EAR_W, SPLIT_Y + EAR_L / 2, zt))
        xb = xe + EAR_W / 2
        ear_bolts.append(hf.teardrop_y(M4_CLR / 2, EAR_L + 2, xb, SPLIT_Y - EAR_L / 2 - 1, zt * 0.5))
        xd = (M.x0 + 9) if side < 0 else (M.x1 - 9)
        dowels.append(hf.teardrop_y(DOWEL_D / 2 + 0.15, 2 * DOWEL_L + 1, xd, SPLIT_Y - DOWEL_L - 0.5, zt * 0.5))
    B = (B + mf.Manifold.batch_boolean(ears, mf.OpType.Add)) - mf.Manifold.batch_boolean(ear_bolts + dowels, mf.OpType.Add)
    for hn, box in halves.items():
        r[f'block_{hn}'] = M.export_block(B ^ box, sub, f'{nm}_mould_block_{hn}.stl')[0]
    for lname, core in [('solid', None), ('core2p5', 'core2p5'), ('core3p0', 'core3p0')]:
        L = M.lid(core)
        r[f'feed_{lname}'] = M.last_feed
        for hn, box in halves.items():
            r[f'lid_{lname}_{hn}'] = M.export_lid(L ^ box, sub, f'{nm}_mould_lid_{lname}_{hn}.stl')[0]
    # printable dowel pins (lie flat: D-cut flat bottom)
    pin = hf.cyl(DOWEL_D / 2 - 0.1, 2 * DOWEL_L - 1, 0, 0, 0, seg=32).rotate((0, 90, 0)) ^ hf.box(-1, -5, -(DOWEL_D / 2 - 0.5), 30, 5, 5)
    pins = mf.Manifold.batch_boolean([pin.translate((0, 8 * k, 0)) for k in range(2)], mf.OpType.Add)
    pm = hf.from_mf(pins); pm.apply_translation(-pm.bounds[0])
    export(pm, sub, f'{nm}_mould_dowel_pins_x2.stl', grid_frame=False)
    report[nm] = r


if __name__ == '__main__':
    heart(); lung('L', 'lung_L_small'); lung('R', 'lung_R_big')
    write_json('moulds_feed.json', {k: {kk: vv for kk, vv in v.items() if kk.startswith('feed')} for k, v in report.items()})
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk.startswith('feed')} for k, v in report.items()}, indent=0)[:1500])
