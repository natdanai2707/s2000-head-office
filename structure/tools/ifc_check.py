"""Check the IFC: schema validation, geometry of every product builds, counts and weight vs members.json. Writes structure/out/IFC_CHECK.md"""
import os, json, collections, ifcopenshell, ifcopenshell.geom, ifcopenshell.validate, ifcopenshell.util.element as ue
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SD = os.path.join(ROOT, 'structure', 'c') if os.environ.get('S2K_OPT') == 'C' else os.path.join(ROOT, 'structure')   # option C writes to structure/c
MD = os.path.join(ROOT, 'model_c' if os.environ.get('S2K_OPT') == 'C' else 'model')
p = os.path.join(SD, 'out', 'S2000_HQ_steel.ifc'); f = ifcopenshell.open(p)
log = ifcopenshell.validate.json_logger(); ifcopenshell.validate.validate(f, log)
errs = [s for s in log.statements if s.get('level', 'error') == 'error']
st = ifcopenshell.geom.settings(); st.set('use-world-coords', True)
ok = bad = 0; vol = 0.0; bb = [np.full(3, 1e9), np.full(3, -1e9)]; badlist = []
for el in f.by_type('IfcProduct'):
    if not el.Representation: continue
    try:
        sh = ifcopenshell.geom.create_shape(st, el); v = np.array(sh.geometry.verts).reshape(-1, 3)
        bb[0] = np.minimum(bb[0], v.min(0)); bb[1] = np.maximum(bb[1], v.max(0)); ok += 1
    except Exception as e: bad += 1; badlist.append(f'{el.is_a()} {el.Name}: {e}')
cnt = collections.Counter(e.is_a() for e in f.by_type('IfcProduct'))
kg = sum(ue.get_pset(e, 'S2000_Steel').get('Weight_kg', 0) or 0 for e in f.by_type('IfcElement') if ue.get_pset(e, 'S2000_Steel'))
D = json.load(open(os.path.join(SD, 'model', 'members.json')))
kgm = sum(m['kg'] for m in D['members'] if not m['profile'].startswith('PL-1000') and m['role'] not in ('gusset',) and not m.get('nonstructural'))
rep = ['# IFC check', '', f'File: `{os.path.relpath(p, ROOT)}` ({os.path.getsize(p) / 1e6:.1f} MB, schema {f.schema})', '',
       f'- Schema validation errors: {len(errs)}', f'- Geometry built: {ok} products, failed: {bad}',
       f'- Model extent x {bb[0][0]:.2f}..{bb[1][0]:.2f}, y {bb[0][1]:.2f}..{bb[1][1]:.2f}, z {bb[0][2]:.2f}..{bb[1][2]:.2f} m',
       f'- Weight in IFC psets {kg:,.0f} kg (members + connection plates) vs members.json {kgm:,.0f} kg (members only)', '', '| IFC class | count |', '|---|---|']
rep += [f'| {k} | {v} |' for k, v in sorted(cnt.items())]
if errs: rep += ['', '## Validation messages (first 20)'] + ['- ' + str(e.get('message', e))[:200] for e in errs[:20]]
if badlist: rep += ['', '## Geometry failures'] + ['- ' + b for b in badlist[:20]]
open(os.path.join(SD, 'out', 'IFC_CHECK.md'), 'w').write('\n'.join(rep) + '\n'); print('\n'.join(rep[:12]))
