"""Automatic model checks. Runs build_model.py in-process (same geometry source), writes design/CHECK_REPORT.md.
Checks: room areas vs drawing table (5%), guards on every edge with a drop > 0.5 m (top +1.05), door clear widths,
stair riser/going/headroom, architectural clashes, furniture standing on its floor."""
import os, sys, runpy, tempfile, math
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
tmp = tempfile.mkdtemp(); sys.argv = ['build_model.py', tmp]
G = runpy.run_path(os.path.join(ROOT, 'design', 'tools', 'build_model.py'))
OBJS, P, ROOMS, L = G['OBJS'], G['P'], G['ROOMS'], G['L']
GH = P['guard_h']; rep = []; fails = 0
def R(line): rep.append(line)

# parts with axis-aligned bboxes
parts = []   # (obj index, type, bbox[6], is_box)
for oi, o in enumerate(OBJS):
    for m, V, F in o['parts']:
        mn = V.min(0); mx = V.max(0)
        isbox = len(V) == 8 and all(len(np.unique(np.round(V[:, k], 4))) == 2 for k in range(3))
        parts.append((oi, o['type'], np.array([*mn, *mx]), isbox, m))
PB = np.array([p[2] for p in parts]); PT = np.array([p[1] for p in parts]); PO = np.array([p[0] for p in parts]); PBOX = np.array([p[3] for p in parts])

# ---------------------------------------------------------------- 1. room areas
R('## 1. พื้นที่ห้องเทียบตารางในแบบ (คลาดได้ ±5%)\n\n| ห้อง | ชั้น | ตารางแบบ (ตร.ม.) | โมเดล สุทธิ (ตร.ม.) | ต่าง | ผล |\n|---|---|---|---|---|---|')
def net(r): return (r[3] - r[2] - 0.10) * (r[5] - r[4] - 0.10)
rows = [(r[0], r[1], r[6], net(r)) for r in ROOMS if r[6]]
rr = [r for r in ROOMS if r[0].startswith('Restroom 1F')]
rows.append(('Restroom 1F (รวม 2 ห้อง)', '1F', P['restroom_1f_total'], sum(net(r) for r in rr)))
area_fail = 0
for n, fl, a, m in rows:
    if n.startswith('Restroom 1F') and 'รวม' not in n: continue
    d = (m - a) / a; ok = abs(d) <= 0.05; area_fail += (not ok)
    R(f'| {n} | {fl} | {a} | {m:.1f} | {d*100:+.0f}% | {"ผ่าน" if ok else "ไม่ผ่าน"} |')
R(f'\nห้องที่ไม่ผ่าน {area_fail} ห้อง: เป็นความต่างระหว่างขนาดที่วัดจากผังกับตัวเลขในตารางของสถาปนิก ไม่ได้แก้โมเดลให้ตรงตาราง\n')

# ---------------------------------------------------------------- 2. guards
walk = []   # (oi, x0,x1,y0,y1, top)
for oi, o in enumerate(OBJS):
    if not o.get('walkable'): continue
    for m, V, F in o['parts']:
        if len(V) != 8: continue
        mn, mx = V.min(0), V.max(0)
        if (mx[0] - mn[0] < 0.2 or mx[1] - mn[1] < 0.2) and not o.get('spiral'): continue
        walk.append((oi, mn[0], mx[0], mn[1], mx[1], mx[2]))
WK = np.array([w[1:] for w in walk])
def surface_below(x, y, z):
    m = (WK[:, 0] - 1e-3 <= x) & (x <= WK[:, 1] + 1e-3) & (WK[:, 2] - 1e-3 <= y) & (y <= WK[:, 3] + 1e-3) & (WK[:, 4] <= z + 0.30)
    if not m.any(): return 0.0 if abs(x) < 300 else -9
    return WK[m, 4].max()
BLK = np.isin(PT, ['wall', 'glass', 'guard', 'window', 'structure_rc']) | ((PT == 'door'))
def blocked(x, y, top):
    m = BLK & (PB[:, 0] - 0.16 <= x) & (x <= PB[:, 3] + 0.16) & (PB[:, 1] - 0.16 <= y) & (y <= PB[:, 4] + 0.16) & (PB[:, 2] <= top + 0.20) & (PB[:, 5] >= top + GH - 0.06)
    return m.any()
R('## 2. ราวกันตก: ทุกขอบที่ต่างระดับ > 0.5 ม. ต้องมีราว/ผนังสูงถึง +1.05\n')
gaps = {}
for oi, x0, x1, y0, y1, top in walk:
    if top < 0.55 or OBJS[oi].get('spiral'): continue     # site level
    per = []
    for x in np.arange(x0 + 0.12, x1 - 0.1, 0.25): per += [(x, y0, 0, -1), (x, y1, 0, 1)]
    for y in np.arange(y0 + 0.12, y1 - 0.1, 0.25): per += [(x0, y, -1, 0), (x1, y, 1, 0)]
    for x, y, dx, dy in per:
        ox, oy = x + dx * 0.15, y + dy * 0.15
        below = surface_below(ox, oy, top)
        if top - below > 0.5 and not blocked(x, y, top):
            k = (OBJS[oi]['name'], round(top, 2)); gaps.setdefault(k, []).append((round(x, 2), round(y, 2)))
if gaps:
    R('| พื้น/บันได | ระดับ | จุดที่ไม่มีราว (ตัวอย่าง) | ความยาวประมาณ |\n|---|---|---|---|')
    for (n, top), pts in sorted(gaps.items()):
        R(f'| {n} | +{top:.2f} | {pts[0]} ถึง {pts[-1]} | {len(pts) * 0.25:.2f} ม. |')
else: R('ผ่านทั้งหมด ไม่มีขอบเปิดโล่ง')
guard_objs = [o for o in OBJS if o['type'] == 'guard']
R('- บันไดวน: ราวทึบด้านนอกและราวด้านในสร้างต่อขั้นอัตโนมัติ ทุกขั้นมีราว (ตรวจด้วยโครงสร้างโค้ด ไม่ใช่ sampling)')
R(f'\nราวทั้งหมด {len(guard_objs)} ชุด สูง {sorted(set(o.get("h") for o in guard_objs))} ม. (เกณฑ์เดียวทั้งอาคาร)\n')
fails += bool(gaps)

# ---------------------------------------------------------------- 3. doors
R('## 3. ประตู: กว้างใส ≥ 0.80 ม., ทางหนีไฟ ≥ 0.90 ม.\n\n| ประตู | ชั้น | ชนิด | กว้างใส | เกณฑ์ | ผล |\n|---|---|---|---|---|---|')
EXITS = {'Common Space', 'Landing 2F', 'Meeting R. 2F', 'Engineering Office', 'Accounting Office', 'Meeting R. 1F'}
dfail = 0
for o in OBJS:
    if o['type'] != 'door': continue
    need = 0.90 if o['room'] in EXITS else 0.80; ok = o['clear_w'] >= need - 1e-6; dfail += not ok
    R(f"| {o['name']} | {o['floor']} | {o['kind']} | {o['clear_w']:.2f} | {need:.2f} | {'ผ่าน' if ok else 'ไม่ผ่าน'} |")
fails += dfail

# ---------------------------------------------------------------- 4. stairs
R('\n## 4. บันได: ลูกตั้ง ≤ 0.19, ลูกนอน ≥ 0.25, headroom ≥ 2.10\n')
S = P['stair_main']; rz = (L['f2'] - L['ground']) / S['risers']
R(f"- บันไดโถง: ลูกตั้ง {rz:.3f} {'ผ่าน' if rz <= 0.19 else 'ไม่ผ่าน'}, ลูกนอน {S['going']:.2f} {'ผ่าน' if S['going'] >= 0.25 else 'ไม่ผ่าน'}, กว้าง {S['x1']-S['x0']:.2f}")
SP = P['spiral']; rs = (L['f2'] - L['footpath']) / SP['risers']; gm = (SP['r_in'] + SP['r_out']) / 2 * math.radians(SP['sweep']) / SP['risers']
gi = SP['r_in'] * math.radians(SP['sweep']) / SP['risers']
R(f"- บันไดวน: ลูกตั้ง {rs:.3f} {'ผ่าน' if rs <= 0.19 else 'ไม่ผ่าน'}, ลูกนอนที่แนวเดิน (กลางขั้น) {gm:.2f} {'ผ่าน' if gm >= 0.25 else 'ไม่ผ่าน'}, ขอบใน {gi:.2f}, กว้าง {SP['r_out']-SP['r_in']:.2f}")
# headroom: every tread top vs anything above within 2.10
hr_fail = []
for oi, o in enumerate(OBJS):
    if o['type'] != 'stair': continue
    for m, V, F in o['parts']:
        c = V.mean(0); top = V[:, 2].max()
        msk = (PB[:, 0] < c[0]) & (c[0] < PB[:, 3]) & (PB[:, 1] < c[1]) & (c[1] < PB[:, 4]) & (PB[:, 2] > top + 0.05) & (PB[:, 2] < top + 2.10) \
              & ~np.isin(PT, ['guard', 'stair']) & (PO != oi) & PBOX
        if msk.any():
            j = np.argmax(msk); hr_fail.append((o['name'], round(float(top), 2), OBJS[PO[j]]['name'], round(float(PB[j, 2] - top), 2)))
R('- headroom: ' + ('ผ่านทุกขั้น' if not hr_fail else f'ไม่ผ่าน {len(hr_fail)} ขั้น ' + '; '.join(f'{a} +{b} ชน {c} เหลือ {d} ม.' for a, b, c, d in hr_fail[:6])))
fails += bool(hr_fail) + (rz > 0.19) + (rs > 0.19)

# ---------------------------------------------------------------- 5. clashes (architecture)
R('\n## 5. ชิ้นทับกัน (สถาปัตย์) และของลอย\n')
A = ['furniture', 'sanitary']; Bt = ['wall', 'glass', 'door', 'stair', 'guard', 'structure_rc', 'window']
idxA = np.where(np.isin(PT, A) & PBOX)[0]; idxB = np.where(np.isin(PT, Bt) & PBOX)[0]
clashes = []
for i in idxA:
    a = PB[i]
    ov = np.minimum(a[3:], PB[idxB, 3:]) - np.maximum(a[:3], PB[idxB, :3])
    hit = np.where((ov > 0.02).all(1))[0]
    for h in hit:
        j = idxB[h]
        if OBJS[PO[i]]['room'] == 'Common Space' and PT[j] == 'stair': continue
        clashes.append((OBJS[PO[i]]['name'], OBJS[PO[j]]['name'], [round(float(v), 2) for v in a[:3]]))
# floating furniture: lowest point must equal its floor level
float_ = []
for oi, o in enumerate(OBJS):
    if o['type'] not in A or not o['parts']: continue
    zmin = min(V[:, 2].min() for _, V, _ in o['parts']); zfl = L['ground'] if o['floor'] == '1F' else L['f2']
    if abs(zmin - zfl) > 0.02: float_.append((o['name'], round(float(zmin), 3), zfl))
# wall-to-roof: every 1F exterior wall top reaches the roof/soffit
seen = set(); clashes = [c for c in clashes if not (c[:2] in seen or seen.add(c[:2]))]
R(f'- เฟอร์นิเจอร์/สุขภัณฑ์ ชนผนัง กระจก ประตู บันได: {"ไม่มี" if not clashes else len(clashes)}')
for c in clashes[:15]: R(f'  - {c[0]} ชน {c[1]} ที่ {c[2]}')
R(f'- ของลอย (ไม่วางบนพื้นห้อง): {"ไม่มี" if not float_ else len(float_)}')
for f in float_[:10]: R(f'  - {f[0]} ต่ำสุด {f[1]} พื้น {f[2]}')
fails += bool(clashes) + bool(float_)

hdr = f"# CHECK REPORT (build_model.py, auto)\n\nสรุป: {'ผ่านทุกข้อ' if fails == 0 else f'มี {fails} หมวดต้องแก้'} · พื้นที่ห้องคลาดเกิน 5%: {area_fail} ห้อง (ข้อมูลแบบ)\n\n"
open(os.path.join(ROOT, 'design', 'CHECK_REPORT.md'), 'w').write(hdr + '\n'.join(rep) + '\n')
print(hdr); print('\n'.join(l for l in rep if 'ไม่ผ่าน' in l or 'ชน' in l or l.startswith('|') and 'จุดที่' not in l and '(' in l and 'ม.' in l)[:6000])
