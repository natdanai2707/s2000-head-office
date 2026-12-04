"""Labels for the viewers: rooms (params rooms_1f / rooms_2f) and factory machines (arch_changes.MACHINES) -> model/labels.json.
Used by the floor-plan buttons in /model/ and the machine labels in walk mode."""
import os, sys, json, collections, yaml
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.dirname(__file__)); import arch_changes as A
P = yaml.safe_load(open(os.path.join(ROOT, 'design', 'params.yaml')))
TH_ROOM = {'Common Space': 'โถงกลาง', 'Manager R. 1': 'ห้องผู้จัดการ 1', 'Manager R. 2': 'ห้องผู้จัดการ 2', 'Engineering Office': 'ฝ่ายวิศวกรรม', 'Storage R.': 'ห้องเก็บของ',
           'Procurement Office': 'ฝ่ายจัดซื้อ', 'Meeting R. 1F': 'ห้องประชุม ชั้น 1', 'Pantry': 'แพนทรี', 'Accounting Office': 'ฝ่ายบัญชี', 'Document R.': 'ห้องเอกสาร',
           'Restroom 1F': 'ห้องน้ำ', 'Restroom 1F back': 'ห้องน้ำ', 'Service R. 1F': 'ห้องบริการ', 'Janitor R.': 'ห้องแม่บ้าน', 'Meeting R. 2F': 'ห้องประชุม ชั้น 2',
           'CEO R. 20 A': 'ห้อง CEO 20 A', 'CEO R. 20 B': 'ห้อง CEO 20 B', 'CEO R. 30': 'ห้อง CEO 30', 'Restroom 2F': 'ห้องน้ำ ชั้น 2', 'Service R. 2F': 'ห้องบริการ ชั้น 2'}
rooms = []
for key, fl, z in (('rooms_1f', '1F', 0.59), ('rooms_2f', '2F', 3.70)):
    for n, (x0, x1, y0, y1, *_rest) in P[key].items():
        if n.startswith(('Corridor', 'Landing', 'Water')): continue
        rooms.append(dict(fl=fl, n=TH_ROOM.get(n, n), en=n, x=round((x0 + x1) / 2, 2), y=round((y0 + y1) / 2, 2), z=z, a=round((x1 - x0) * (y1 - y0), 1)))
rooms.append(dict(fl='1F', n='ลานถังน้ำ', en='Water tank yard', x=22.3, y=23.6, z=0.14, a=20.0))
mach, weld = [], collections.defaultdict(list)
for no, name, cx, cy, sx, sy, h, col in A.MACHINES:
    x, y = round(cx + A.DWG_DX, 2), round(cy + A.DWG_DY, 2)
    if no == 17: weld[round(cy + 0.0, 1), round((cx - 319.32) / 15)].append((x, y)); continue
    tag = name.split()[-1] if name.split()[-1] not in ('cutter', 'roller', 'drill', 'shaper', 'saw', 'brake', 'press', 'ft') else ''
    tag = {'HACO': '', '8': ''}.get(tag, tag)
    mach.append(dict(no=no, n=A.TH[no] + (' ' + tag if tag and A.TH[no].find(tag) < 0 else ''), x=x, y=y, z=round(A.FZ + h, 2), sx=sx, sy=sy))
for (_, i), pts in sorted(weld.items()):
    mach.append(dict(no=17, n=f'ตู้เชื่อม x{len(pts)}', x=round(sum(p[0] for p in pts) / len(pts), 2), y=pts[0][1], z=round(A.FZ + 0.8, 2), sx=4.0, sy=0.7))
legend = collections.OrderedDict()
for no, name, *_ in sorted(A.MACHINES): legend.setdefault(no, [A.TH[no], 0]); legend[no][1] += 1
legend = [dict(no=k, n=v[0], q=v[1]) for k, v in legend.items()]
json.dump(dict(rooms=rooms, machines=mach, legend=legend, plans=dict(
    office1=dict(th='แปลนออฟฟิศ ชั้น 1', c=[13.4, 11.6], w=34, h=29, cut=2.0, fl='1F'),
    office2=dict(th='แปลนออฟฟิศ ชั้น 2', c=[13.6, 4.5], w=34, h=10, cut=5.2, fl='2F'),
    factory=dict(th='แปลนโรงงาน', c=[16.65 + A.SITE_DX, 53.6], w=104, h=44, cut=3.2, fl='F'))),
    open(os.path.join(ROOT, 'model', 'labels.json'), 'w'), ensure_ascii=False, indent=0)
print('labels', len(rooms), 'rooms', len(mach), 'machines', sum(l['q'] for l in legend), 'units')
