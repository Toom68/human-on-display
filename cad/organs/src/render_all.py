"""Multi-view sheets + turntables for masters and moulds -> renders/."""
import glob, os
import render
from common import STL, RENDERS

g = lambda p: sorted(glob.glob(os.path.join(STL, p)))
J = lambda n: os.path.join(RENDERS, n)
FLESH, METAL, ORG = (0.85, 0.7, 0.5), (0.55, 0.6, 0.7), (0.75, 0.45, 0.42)
render.sheet(g('heart/*.stl'), J('heart_masters_multiview.png'), 'Heart masters (mounted frame, Z = forward off board)', color=ORG)
render.sheet(g('lungs/*master*'), J('lung_masters_multiview.png'), 'Lung masters (solid / 2.5 mm / 3.0 mm inflatable)', color=ORG)
render.sheet(g('lungs/*plate*') + g('lungs/*collar*'), J('lung_backing_plates_collars.png'), 'Lung backing plates (print orientation) + clamp collars', color=METAL)
render.sheet(g('flesh/*master.stl'), J('flesh_masters_multiview.png'), 'Flesh patch masters F1-F4', views=('front', 'front-3/4', 'side'), color=FLESH)
render.sheet(g('flesh/*mould*'), J('flesh_press_moulds.png'), 'Flesh press moulds (print orientation)', views=('front', 'front-3/4', 'back'), color=METAL, px=300)
render.sheet(g('moulds_heart/*'), J('heart_mould_parts.png'), 'Heart mould parts (print orientation)', views=('front', 'front-3/4', 'side', 'back'), color=METAL)
render.sheet(g('moulds_lung_L_small/*'), J('lung_L_mould_parts.png'), 'Lung-L (small) mould parts (print orientation)', views=('front', 'front-3/4', 'side', 'back'), color=METAL)
render.sheet(g('moulds_lung_R_big/*block*') + g('moulds_lung_R_big/*lid_solid*') + g('moulds_lung_R_big/*core2p5*'), J('lung_R_mould_parts.png'),
             'Lung-R (big) split mould parts (print orientation; 3.0 mm core lids analogous)', views=('front', 'front-3/4', 'side', 'back'), color=METAL, px=300)
for f, c in [('heart/heart_master_solid.stl', ORG), ('lungs/lung_R_big_master_solid.stl', ORG), ('lungs/lung_L_small_master_hollow_2p5mm.stl', ORG),
             ('flesh/F2_gearcap_master.stl', FLESH), ('moulds_heart/heart_mould_block.stl', METAL), ('moulds_heart/heart_mould_lid_core_6mm.stl', METAL)]:
    render.turntable(os.path.join(STL, f), J('turntable_' + os.path.basename(f).replace('.stl', '.png')), color=c)
print('renders done')
