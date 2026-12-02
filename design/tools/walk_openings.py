"""Door openings for walk mode: params doors_1f / doors_2f -> design/viewer/openings.json.
Walk collision ignores hits inside these boxes, so every door in the drawing is passable even where the DAE
puts a door leaf, a glass door unit or an uncut wall across it."""
import os, json, yaml
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
P = yaml.safe_load(open(os.path.join(ROOT, 'design', 'params.yaml')))
out = []
for key, zf in (('doors_1f', P.get('floor_1f', 0.59)), ('doors_2f', P.get('floor_2f', 3.69))):
    for ax, c, a, b, room, kind in P[key]:
        out.append(dict(ax=ax, c=c, a=a + 0.03, b=b - 0.03, z0=zf - 0.75, z1=zf + 2.15, room=room, fl=key[-2:].upper()))
# every door leaf in the DAE as well (service doors, factory side, 2F glass strip)
for ob in json.load(open(os.path.join(ROOT, 'model', 'objects.json')))['objects']:
    if ob['type'] != 'door': continue
    bb = ob['bbox']; z = ob['z'][0]
    if 'axis' in ob: ax, c, (a, b) = ob['axis'], ob['c'], ob['s']
    elif bb[3] - bb[0] < bb[4] - bb[1]: ax, c, a, b = 'x', (bb[0] + bb[3]) / 2, bb[1], bb[4]
    else: ax, c, a, b = 'y', (bb[1] + bb[4]) / 2, bb[0], bb[3]
    out.append(dict(ax=ax, c=round(c, 3), a=round(a + 0.03, 3), b=round(b - 0.03, 3), z0=round(z - 0.75, 3), z1=round(z + 2.15, 3), room=ob['name'][-30:], fl='DAE'))
json.dump(out, open(os.path.join(ROOT, 'design', 'viewer', 'openings.json'), 'w'), indent=1)
print('openings', len(out))
