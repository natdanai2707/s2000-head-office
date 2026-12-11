"""Build the feng shui page (artifact) from page.html + options.json. python3 design/fengshui/build_page.py"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import fs_data
D = json.load(open(os.path.join(H, 'options.json')))
D['score_frac'] = fs_data.SCORE
shot = {k: {v: f'shots/{k}_{v}.jpg' for v in ('ent', 'hall')} for k in 'OABCDE'}
s = open(os.path.join(H, 'page.html')).read().replace('/*DATA*/null', json.dumps(D, ensure_ascii=False, separators=(',', ':'))).replace('/*SHOT*/{}', json.dumps(shot))
open(os.path.join(H, 'fengshui.html'), 'w').write(s); print('fengshui.html', len(s))
