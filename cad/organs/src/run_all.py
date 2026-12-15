"""Full rebuild: python3 run_all.py  (needs ~/organ_src/heart.obj + lung.obj, see ORGANS.md)."""
import build_heart, build_lungs, build_moulds, build_flesh, runpy
build_heart.build()
pair = build_lungs.load_pair()
build_lungs.write_json('lungs_info.json', [build_lungs.build_side(pair, k) for k in ('R', 'L')])
runpy.run_module('build_moulds', run_name='__main__')
runpy.run_module('build_flesh', run_name='__main__')
runpy.run_module('validate_all', run_name='__main__')
runpy.run_module('render_all', run_name='__main__')
