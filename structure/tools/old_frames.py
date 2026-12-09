"""List the architect's structural members in the DAE that the BIM steel replaces -> model/old_frames.json (viewer hides them while "เหล็ก BIM" is on).
Hidden: (1) the DAE objects BIM members were measured from (not the floor deck: the slab stays), (2) old frames checked one by one (list OLD).
Everything else drawn in the steel colour is architecture and stays: 2F slab, 2F walls, louver blades, gable infill, fascia, end panels.
Report: out/OLD_FRAMES.md."""
import os, re, json, collections
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SD = os.path.join(ROOT, 'structure', 'c') if os.environ.get('S2K_OPT') == 'C' else os.path.join(ROOT, 'structure')   # option C writes to structure/c
MD = os.path.join(ROOT, 'model_c' if os.environ.get('S2K_OPT') == 'C' else 'model')
g = json.load(open(os.path.join(MD, 'geo.json'))); o = json.load(open(os.path.join(MD, 'objects.json')))
bin_ = open(os.path.join(MD, 'geo.bin'), 'rb').read()
CH = {}
def tris(ci):
    if ci not in CH:
        ch = g['chunks'][ci]; q = np.frombuffer(bin_, np.uint16, ch['n'] * 3, ch['p']).reshape(-1, 3).astype(float)
        v = np.array(ch['mn']) + q / 65535 * np.array(ch['ex'])
        idx = np.frombuffer(bin_, np.uint32 if ch['b'] else np.uint16, ch['c'], ch['i']); CH[ci] = v[idx].reshape(-1, 3, 3)
    return CH[ci]
# 1) objects the BIM members were measured from (members.json "source"), except the floor deck source (the slab stays: no BIM deck drawn)
M = json.load(open(os.path.join(SD, 'model', 'members.json')))['members']
SRC = set()
for m in M:
    if m['source'].startswith('DAE:') and m['role'] != 'deck': SRC.update(x.strip() for x in m['source'][4:].split(','))
# 2) old frames the BIM redesign removed or replaced without measuring them (checked one by one, Surf 1 Dec 2026)
OLD = [(r'/Component_15(47|48|49|50|51)$', 'old interior bottom cross beam (removed rev D)'),
       (r'/Component_330$', 'old bar diagonal pair'), (r'/Component_382$', 'old common roof rafter'),
       (r'^group_551/group_55[89]$', 'old clerestory end post'), (r'/group_55[47]$', 'louver sill (BIM sill beam SB)'),
       (r'^group_551/group_560/instance_(179\d|180\d|1810)$', 'old purlin'), (r'Component_367/(instance_|group_671)', 'old carport member'),
       (r'Component_(1671|1672|1673|385)$', 'old column under G1'), (r'^group_426/group_430/', 'spiral stair (the BIM spiral is the same mesh)')]
if os.environ.get('S2K_OPT') == 'C':
    OLD += [(r'option_c/carport_new_post\d$', 'placeholder carport post (BIM frame at y 7.55)'), (r'option_c/spiral_column$', 'spiral centre column (BIM SC PIPE-216.3)')]
MIXED = r'^group_551/group_560/instance_178[89]$|^group_551/group_560/instance_1790$'   # roof sheet + purlins in one object
def box(V):
    P = V.reshape(-1, 3); c = P.mean(0); _, _, vt = np.linalg.svd(P - c, full_matrices=False); e = (P - c) @ vt.T
    return np.sort(e.max(0) - e.min(0))
hide, keep = [], []
BASEHIDE = set()
if os.environ.get('S2K_OPT') == 'C':        # C members sit on the new P12 grid: also hide every old DAE frame the base BIM hides (old posts at the base grid)
    _bo = {ob['id']: ob['name'] for ob in json.load(open(os.path.join(ROOT, 'model', 'objects.json')))['objects']}
    _bh = json.load(open(os.path.join(ROOT, 'model', 'old_frames.json'))); BASEHIDE = {_bo[i] for i in _bh['hide'] if i in _bo}
for ob in o['objects']:
    b = ob['bbox']; nm = ob['name']
    if not ((ob['type'] == 'steel' and b[4] < 34 and b[1] > -3) or re.search(r'Component_367|group_560|Component_(1671|1672|1673|385)', nm)): continue
    V = np.concatenate([tris(ci)[a:a + n] for ci, a, n in ob['ranges']]); s = box(V)
    row = dict(id=ob['id'], name=nm, dims=[round(float(x), 2) for x in s], z=[b[2], b[5]])
    why = next((w for pat, w in OLD if re.search(pat, nm)), None)
    if nm in BASEHIDE: why = why or 'old DAE frame (hidden in the base BIM too)'
    if any(nm.endswith(k) or ('/' + k + '/') in nm + '/' for k in SRC) and not nm.endswith('group_426/group_506'): why = why or 'measured as a BIM member'
    if re.search(MIXED, nm): row['why'] = 'roof sheet + old purlins: narrow faces only'; row['narrow_only'] = True; hide.append(row)
    elif why: row['why'] = why; hide.append(row)
    else: row['why'] = 'architecture (wall / slab / louver / fascia / sheet): kept'; keep.append(row)
json.dump(dict(hide=[r['id'] for r in hide if not r.get('narrow_only')], narrow_only=[r['id'] for r in hide if r.get('narrow_only')]),
          open(os.path.join(MD, 'old_frames.json'), 'w'))
L = ['# Old DAE frames hidden by the BIM layer', '', f'{len(hide)} hidden, {len(keep)} steel-coloured objects kept (architecture).', '',
     '| object | PCA box (m) | z | decision |', '|---|---|---|---|']
L += [f"| {r['name']} | {r['dims']} | {r['z'][0]:.2f}..{r['z'][1]:.2f} | {r['why']} |" for r in sorted(hide + keep, key=lambda r: r['name'])]
open(os.path.join(SD, 'out', 'OLD_FRAMES.md'), 'w').write('\n'.join(L) + '\n')
print('hide', len(hide), 'keep', len(keep))
for r in keep: print('KEEP', r['name'], r['dims'])
