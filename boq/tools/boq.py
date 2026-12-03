"""Phase 4: preliminary BOQ of the S-2000 Head Office (new building + carports + site works; the existing factory is out of scope).
Quantities: steel from the Phase 3 BIM (structure/out/bom_summary.json, members.json); glass, plaster faces, bar cladding and partitions
measured on the SketchUp DAE (model/geo.*, objects.json, old_frames.json); rooms / floors / doors from the PRELIM 3 schedule
(design/params.yaml, drawn by the architect); RC frame of the wings, foundations, MEP, sanitary = ratios [ASSUMED].
Rates: material = Songkhla Commerce Office Aug 2569 (yotathai.com/material-prices/สงขลา, excl. VAT) where listed, else market 2569 (web,
source per line) or [ASSUMED]; labour = Comptroller General ว480 (26 Jun 2569). Writes boq/out/*.json, *.xlsx and boq/index.html."""
import os, json, math, re, collections, datetime
import numpy as np, yaml
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUT = os.path.join(ROOT, 'boq', 'out'); os.makedirs(OUT, exist_ok=True)
J = lambda *p: json.load(open(os.path.join(ROOT, *p)))
P = yaml.safe_load(open(os.path.join(ROOT, 'design', 'params.yaml')))
BOM = J('structure', 'out', 'bom_summary.json'); M = J('structure', 'model', 'members.json')['members']
G = J('model', 'geo.json'); O = J('model', 'objects.json'); BIN = open(os.path.join(ROOT, 'model', 'geo.bin'), 'rb').read()
OLD = set(J('model', 'old_frames.json')['hide']) | set(J('model', 'old_frames.json')['narrow_only'])
PV = J('model', 'pv.json')

# ------------------------------------------------------------------ sources
S_SK = 'พาณิชย์จังหวัดสงขลา ส.ค. 2569 (ไม่รวม VAT) yotathai.com/material-prices/สงขลา'
S_W480 = 'ค่าแรง ว480 กรมบัญชีกลาง 26 มิ.ย. 2569 yotathai.com/labor-rates'
S_HB = 'ราคาตลาด H-beam 2569 22-34 บ./กก. steeldee.com, steellead.com'
S_MS = 'ราคาตลาดเมทัลชีท 2569 215-450 บ./ตร.ม. phetmetalsheet.com, sangthaimetalsheet.com'
S_AL = 'ราคาตลาดประตูหน้าต่างอลูมิเนียม 2569 3,500-12,500 บ./ตร.ม. smartglassquality.com'
S_PV = 'ราคาตลาดโซลาร์ 10 kW 300,000-450,000 บาท (naewna.com 2569) -> 30,000-45,000 บ./kWp'
A = '[ASSUMED]'

# ------------------------------------------------------------------ DAE measurements
def tris(ci):
    ch = G['chunks'][ci]; q = np.frombuffer(BIN, np.uint16, ch['n'] * 3, ch['p']).reshape(-1, 3).astype(float)
    v = np.array(ch['mn']) + q / 65535 * np.array(ch['ex'])
    idx = np.frombuffer(BIN, np.uint32 if ch['b'] else np.uint16, ch['c'], ch['i']); return v[idx].reshape(-1, 3, 3)
CH = {}
def in_building(c): return -2.5 <= c[0] <= 30.2 and -0.6 <= c[1] <= 25.0
meas = collections.defaultdict(float); GLP = collections.defaultdict(float)
_R = [(0, 7.9, 3.6, 23.6), (17.3, 27.3, 5.85, 22.6), (7.9, 17.3, 5.85, 23.6)]
def in_plan(q): return any(a < q[0] < b and c_ < q[1] < d for a, b, c_, d in _R)
PLASTER = {'material_27', 'material', 'material_28'}          # grey plaster family on the walls
for ob in O['objects']:
    if ob['id'] in OLD or ob['name'].startswith('instance_2434'): continue      # replaced steel, existing factory
    for ci, a, n in ob['ranges']:
        if ci not in CH: CH[ci] = tris(ci)
        T = CH[ci][a:a + n]; ch = G['chunks'][ci]; mat = ch['k'].split('#')[0]
        nr = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(nr, axis=1) / 2; nz = nr[:, 2] / (2 * ar + 1e-12); c = T.mean(1)
        inb = np.array([in_building(p) for p in c]); vert = np.abs(nz) < 0.3
        if ch['ty'] == 'glass' and mat != 'PolyCarbonate':
            meas['glass_faces'] += float(ar[inb & vert].sum())
            for t in np.where(inb & vert)[0]:                      # pane = thin box, every face drawn in both windings: one winding, one face per pane
                n = nr[t] / (2 * ar[t]); ax = 0 if abs(n[0]) > abs(n[1]) else 1
                if n[ax] > 0: GLP[(ob['name'], ax, round(float(c[t][ax]), 3))] += float(ar[t])
        if ch['ty'] == 'wall' and mat in PLASTER:
            meas['plaster_faces'] += float(ar[inb & vert].sum())
            for t in np.where(inb & vert)[0]:                      # side of a wall: its outward winding looks outside the footprint -> exterior
                n = nr[t] / (2 * ar[t]); q = c[t] + n * 0.4
                meas['plaster_ext' if not in_plan(q) else 'plaster_inw'] += float(ar[t]) / 2
        if mat.startswith('Metal_Pattern_F'): meas['mesh_faces'] += float(ar[inb & vert].sum())
def obj_dims(name):
    ob = next(o for o in O['objects'] if o['name'] == name)
    V = np.concatenate([tris(ci)[a:a + n] for ci, a, n in ob['ranges']]).reshape(-1, 3); c = V.mean(0)
    _, _, vt = np.linalg.svd(V - c, full_matrices=False); e = (V - c) @ vt.T; return np.sort(e.max(0) - e.min(0))
clad = sum(float(np.prod(obj_dims(f'group_426/group_{g}')[1:])) for g in (507, 508, 509, 510, 511, 512, 521, 527, 528))      # bar 2F outer wall panels 0.3 thick
part2 = sum(float(np.prod(obj_dims(f'group_426/group_{g}')[1:])) for g in (517, 518, 519, 524, 525, 526, 529))              # bar 2F partitions / core walls 0.1
carport_sheet = sum(float(np.prod(obj_dims(f'{p}/Component_367/group_670')[1:])) for p in ('instance_2658', 'instance_2686'))
_pan = collections.defaultdict(list)
for (nm, ax, off), a in GLP.items(): _pan[(nm, ax)].append((off, a))
glass_true = 0.0
for v in _pan.values():                                            # front + back face of a pane (< 30 mm apart) counted once
    v.sort(); grp = []
    for off, a in v:
        if grp and off - grp[-1][-1][0] <= 0.03: grp[-1].append((off, a))
        else: grp.append([(off, a)])
    glass_true += sum(max(a for _, a in g_) for g_ in grp)
meas.update(mesh_m2=meas['mesh_faces'] / 2, glass_m2=glass_true, bar_cladding_m2=clad, bar_partition_m2=part2, carport_sheet_m2=carport_sheet)

# ------------------------------------------------------------------ schedule quantities (PRELIM 3 drawings)
def area(r): return (r[1] - r[0]) * (r[3] - r[2])
R1 = P['rooms_1f']; R2 = P['rooms_2f']
floor = collections.Counter()
for nm, r in list(R1.items()) + list(R2.items()): floor[r[5]] += area(r)
room1 = sum(area(r) for nm, r in R1.items() if nm not in ('Common Space', 'Water System'))
room2 = sum(area(r) for r in R2.values())
wet = sum(area(r) for nm, r in list(R1.items()) + list(R2.items()) if r[5] == 'tile')
aircon = sum(area(r) for nm, r in list(R1.items()) + list(R2.items()) if r[5] in ('terrazzo', 'carpet') and not nm.startswith(('Corridor', 'Storage', 'Landing')))
gfa = room1 + area(R1['Common Space']) + area(R1['Water System']) + room2
doors = P['doors_1f'] + P['doors_2f']; n_glass_door = sum(1 for d in doors if d[5].startswith('glass')); n_wood = len(doors) - n_glass_door
n_dae_doors = sum(1 for o in O['objects'] if o['type'] == 'door' and not o['name'].startswith('arch/water_yard')); n_ext_doors = max(0, n_dae_doors - len(doors))   # the yard gate is priced in the fence line
fp = P['footprint']; LW, RW = fp['left_wing'], fp['right_wing']; WA = fp['water']
wing_roof = (LW['x1'] - LW['x0']) * (LW['y1'] - LW['y0']) + (RW['x1'] - RW['x0']) * (RW['y1'] - RW['y0']) + (WA['x1'] - WA['x0']) * (WA['y1'] - WA['y0'])
slab_on_grade = room1 + area(R1['Common Space']) + area(R1['Water System'])
ext_len = 2 * ((LW['x1'] - LW['x0']) + (LW['y1'] - LW['y0'])) + 2 * ((RW['x1'] - RW['x0']) + (RW['y1'] - RW['y0'])) + 2 * (WA['x1'] - WA['x0'])
# walls (fixed 2 Dec 2026: each wall face is drawn in both windings; the old /2 counted every wall twice)
wall_ext = meas['plaster_ext']; plaster_in = meas['plaster_inw']; wall_int = (plaster_in - wall_ext) / 2      # one side of the partitions
bar_roof = 30.5 * 5.25 / math.cos(math.radians(5)); cr_roof = 8.06 / math.cos(math.radians(5)) * 26.98; skylight = 22.5
deck = next(m for m in M if m['mark'] == 'DK1'); deck_m2 = deck['L'] * deck['width']
battens_kg = sum(m['L'] for m in M if m['mark'] == 'BT') * 23.5 / 6
cols_rc = len({(round(m['a'][0], 1), round(m['a'][1], 1)) for m in M if m['role'] == 'column'}) + 2            # steel column bases + 2 RC piers
QS = dict(gfa=gfa, rooms_1f=room1, rooms_2f=room2, common_space=area(R1['Common Space']), wet=wet, aircon=aircon, floor=dict(floor), wing_roof=wing_roof,
          slab_on_grade=slab_on_grade, wall_ext=wall_ext, wall_int=wall_int, ext_len=ext_len, bar_roof=bar_roof, cr_roof=cr_roof, deck_m2=deck_m2,
          battens_kg=battens_kg, n_steel_bases=cols_rc, doors=dict(wood=n_wood, glass=n_glass_door, ext_al=n_ext_doors), **meas)

# ------------------------------------------------------------------ BOQ lines, S-2000 quotation format (Surf 2 Dec 2026: one sheet per main section)
# (cat, sub, desc, qty, unit, mat_rate, lab_rate, qty_source, mat_source, lab_source)
L = []
def add(cat, sub, desc, q, u, m, l, qs, ms, ls): L.append(dict(cat=cat, sub=sub, desc=desc, qty=round(q, 2), unit=u, mat=round(m, 2), lab=round(l, 2), q_src=qs, m_src=ms, l_src=ls))
C1, C2, C3, C4, C5, C6 = ('1 งานเตรียมการและงานดิน', '2 งานโครงสร้าง ค.ส.ล.', '3 งานโครงสร้างเหล็ก', '4 งานสถาปัตยกรรม', '5 งานระบบไฟฟ้า', '6 งานระบบประปาและสุขาภิบาล')
S_S2K = 'อัตรา S-2000 ใบเสนอราคา SA69-10/304-R6 (28 พ.ย. 2569)'
S_NAIL = S_SK + ' ตะปูตอกไม้ 3" 51.40 บ./กก.'
S_TANK = 'ราคาตลาดถังสแตนเลส 2,000 ลิตร 13,265-16,900 บาท (buildmate.co.th, moderntankshop.com, 2tank.com)'
S_GL = 'กระจกเทมเปอร์ใส 6 มม. 110 บ./ตร.ฟุต ก่อน VAT (wazzadu.com); ติดตั้งแล้ว 1,800-2,400 บ./ตร.ม. (av-house65.com 2025)'
S_XM = 'เหล็กฉีก XS-42 4x8 ฟุต 12.2 กก./แผ่น (vrsteel.com) x ~30 บ./กก. + กรอบ ' + A
n_ft = math.ceil(slab_on_grade / 20) + cols_rc                    # wing grid ~4.5 x 4.5 + steel column / pier bases
piles = n_ft * 2 + 2 * 2                                          # 2 piles per footing, piers 4
v_ft = n_ft * 1.2 * 1.2 * 0.5; v_slab = slab_on_grade * 0.12; v_roof = wing_roof * 0.12; v_frame = wing_roof * 0.10 + 3.6; v_deck = deck_m2 * 0.10
exc = n_ft * 1.8 * 1.8 * 1.5
# ---- 1 preliminaries + earthwork
s = '1.1 งานเตรียมพื้นที่'
add(C1, s, 'งานวางผังอาคาร ป้ายโครงการ รั้วชั่วคราว', 1, 'Job.', 60000, 30000, A, A, A)
s = '1.2 งานดิน'
add(C1, s, 'ขุดดินฐานราก', exc, 'm3', 0, 153, f'{A} {n_ft} ฐาน 1.8x1.8 ลึก 1.5', '-', S_W480)
add(C1, s, 'ถมดินกลับ บดอัด', exc - v_ft - n_ft * 1.4 * 1.4 * 0.15, 'm3', 0, 90, 'ดินขุด - ฐาน - ทราย/คอนกรีตหยาบ', '-', S_S2K)
add(C1, s, 'ทรายถมใต้พื้นวางบนดิน หนา 0.10 บดอัด', slab_on_grade * 0.10, 'm3', 650, 120, f'พื้นวางบนดิน {slab_on_grade:.0f} ตร.ม. x 0.10', S_S2K, S_S2K)
# ---- 2 RC: one sub-group per element, itemised like the S-2000 sheet (concrete, formwork, nails, rebar, tie wire)
def rc(sub, vol, form, rb_kg, vs, extra=()):
    add(C2, sub, 'คอนกรีตโครงสร้าง 240 ksc CUBE (ผสมเสร็จ)', vol, 'm3', 2597.20, 522, vs, S_SK, S_W480)
    if form: add(C2, sub, 'แบบหล่อคอนกรีต (ไม้แบบ + ค้ำยัน ใช้ซ้ำ 3 ครั้ง)', form, 'm2', 160, 163, f'{A} อัตราส่วน ตร.ม./ลบ.ม.', A, S_W480)
    if form: add(C2, sub, 'ตะปู', form * 0.3, 'kg.', 51.40, 10, '0.3 กก./ตร.ม.แบบ (อัตรา S-2000)', S_NAIL, S_S2K)
    add(C2, sub, 'เหล็กเสริม SD40 DB12-DB20 (รวมเผื่อเสีย 7%)', rb_kg * 1.07, 'kg.', 19.18, 3.90, f'{A} กก./ลบ.ม.', S_SK + ' DB16', S_W480 + ' (10-16 มม.)')
    add(C2, sub, 'ลวดผูกเหล็ก', rb_kg * 1.07 * 15 / 1000, 'kg.', 39.72, 0, '15 กก./ตันเหล็ก', S_SK, '-')
    for e in extra: add(C2, sub, *e)
s = '2.1 เสาเข็มและฐานราก'
add(C2, s, f'เสาเข็ม คอร. 0.22x0.22x15 ม. ({n_ft} ฐาน x 2 ต้น, ตอม่อ bar 4 ต้น) รวมตอก', piles, 'ต้น', 6026.21, 1047, f'{A} 2 ต้น/ฐาน, ไม่มีผลเจาะสำรวจดิน', S_SK, S_W480 + ' (25-50 ต้น)')
add(C2, s, 'ตัดหัวเสาเข็ม', piles, 'ต้น', 0, 350, 'จำนวนเข็ม', '-', S_S2K)
add(C2, s, 'ทรายหยาบรองก้นฐาน หนา 0.10', n_ft * 1.4 * 1.4 * 0.10, 'm3', 650, 120, 'ฐาน 1.4x1.4', S_S2K, S_S2K)
add(C2, s, 'คอนกรีตหยาบ หนา 0.05', n_ft * 1.4 * 1.4 * 0.05, 'm3', 2100, 500, 'ฐาน 1.4x1.4', S_S2K, S_S2K)
rc(s, v_ft, v_ft * 3.3, v_ft * 70, f'{A} {n_ft} ฐาน 1.2x1.2x0.5')
rc('2.2 เสา คาน ค.ส.ล. (ปีกอาคาร + ตอม่อ bar)', v_frame, v_frame * 10, v_frame * 150, f'{A} 0.10 ลบ.ม./ตร.ม.หลังคา + ตอม่อ 2x0.3x2x3')
rc('2.3 พื้นวางบนดิน หนา 0.12', v_slab, slab_on_grade * 0.4, v_slab * 50, f'พื้นวางบนดิน {slab_on_grade:.0f} ตร.ม. x 0.12')
rc('2.4 พื้นหลังคา ค.ส.ล. ปีกอาคาร หนา 0.12', v_roof, v_roof * 8.3, v_roof * 90, f'หลังคาปีก {wing_roof:.0f} ตร.ม. x 0.12')
rc('2.5 พื้นชั้น 2 bar บน metal deck หนา 0.10', v_deck, 0, deck_m2 * 2.0 / 1.07, 'BIM DK1 31.1 x 6.2',
   extra=[('แผ่นพื้น metal deck 0.9 มม.', deck_m2, 'm2', 420, 60, 'BIM DK1', A, A)])
s = '2.6 ลานจอดรถ ทางวิ่ง ค.ส.ล. หนา 0.15'
pk = 35 * 2.75 * 6.0 * 2
add(C2, s, 'คอนกรีต 240 ksc (ผสมเสร็จ)', pk * 0.15, 'm3', 2597.20, 329, f'params parking 35 ช่อง x 2.75x6.0 x 2 (ทางวิ่ง) {A}', S_SK, S_W480 + ' (ถนนภายใน)')
add(C2, s, 'ตะแกรงเหล็ก wire mesh 6 มม. @0.20', pk, 'm2', 120, 35, 'พื้นที่ลาน', A, A)
# ---- 3 steel (Phase 3 BIM), by section
s = '3.1 เหล็กรูปพรรณ (BOM Phase 3 BIM)'
for sec in sorted(BOM['by_section'], key=lambda x: -x['kg']):
    add(C3, s, f'{sec["section"]} (ยาวรวม {sec["L"]:,.1f} ม.)', sec['kg'], 'kg.', 30, 16, 'BIM bom_summary.json', S_HB + ' (ใช้ 30)', S_W480 + ' 1.11.3 E70')
s = '3.2 เพลท สลักเกลียว ระแนง'
add(C3, s, 'เหล็กแผ่นต่อเชื่อม (เพลทฐาน ครีบ เกสเส็ท ฝาครอบ)', BOM['plates_kg'], 'kg.', 3364.49 / 140, 16, 'BIM connections.json', S_SK + ' PL6 4x8', S_W480 + ' 1.11.3 E70')
add(C3, s, 'สลักเกลียว + พุก (M12-M20 เกรด 8.8 / 4.6)', BOM['n_bolts'], 'ชุด', 35, 0, 'BIM connections.json', A, 'รวมในค่าแรงประกอบ')
add(C3, s, 'ระแนง C-100x50x20x2.3 หลังคาโถงกลาง (ไม่รับแรง)', battens_kg, 'kg.', 607.48 / 23.5, 12, 'BIM BT', S_SK + ' C100x50x20x2.3', S_W480 + ' 1.11.1')
s = '3.3 งานสี ขนส่ง ติดตั้ง'
add(C3, s, 'ทาสีรองพื้นกันสนิม + สีทับหน้า 2 ชั้น (Epoxy/PU)', BOM['paint_m2'], 'm2', 85, 75, 'BIM paint_m2', A + ' epoxy primer + PU', S_W480 + ' 2.8.3 + 2.8.2')
add(C3, s, 'ค่าขนส่ง + เครน 25 ตัน ติดตั้ง (~15 วัน)', 1, 'Job.', 0, 180000, A, '-', A)
# ---- 4 architecture
s = '4.1 งานหลังคา'
add(C4, s, 'หลังคาเมทัลชีท 0.47 มม. + ฉนวน PU 25 มม. (bar, โถงกลาง)', bar_roof + cr_roof - skylight, 'm2', 450, 110, 'bar 30.5x5.25 / โถง 8.06x26.98 (5 องศา) - skylight', S_MS + ' (บุ PU ใช้ 450)', S_W480 + ' 1.12.1')
add(C4, s, 'หลังคาเมทัลชีท 0.47 มม. โรงจอดรถ 2 หลัง', meas['carport_sheet_m2'], 'm2', 300, 110, 'DAE group_670 x 2', S_MS, S_W480 + ' 1.12.1')
add(C4, s, 'แผ่นโพลีคาร์บอเนต skylight', skylight, 'm2', 900, 110, 'DAE PolyCarbonate', A, S_W480)
add(C4, s, 'รางน้ำซ่อน bar + รางน้ำโถงกลาง + ท่อลง 6 จุด', 30.5 + 2 * 27 + 6 * 2.7, 'm', 1200, 250, 'แบบ rev E6 + DAE Component_437', A, A)
add(C4, s, 'กันซึมพื้นหลังคา ค.ส.ล. ปีก (polyurethane membrane)', wing_roof, 'm2', 380, 90, 'params footprint', A, A)
add(C4, s, 'louver เมทัลชีท clerestory (บานเกล็ดพับ Z + โครงเหล็กตัวซี)', 2 * 17.4 * 2.8 + 7.5 * 2.8, 'm2', 306.5 / 0.83 * 1.4 + 5 * 22.4 / 0.83, (40 * 1.4 + 5 * 12) / 0.83, 'DAE group_553/556 (Surf: ใช้เมทัลชีท แทนอลูมิเนียม)', 'ต้นทุน S-2000 TRIMDEK 306.5 x 1.4 (ระยะพับ) + โครง C 5 กก./ตร.ม. / 0.83 (ต้นทุน/ขาย งานเหล็ก) ' + A, A)
s = '4.2 งานผนัง'
add(C4, s, 'ผนังก่ออิฐมวลเบา 0.20 ม. ภายนอก (ปีก)', wall_ext, 'm2', 420, 102, f'เส้นรอบปีก {ext_len:.1f} ม. x 3.6 ม.', A + ' บล็อก 20 ซม. + ปูนก่อ', S_W480 + ' (0.20 ม.)')
add(C4, s, 'ผนังก่ออิฐมวลเบา 0.10 ม. ภายใน', wall_int, 'm2', 240, 76, 'DAE ผิวฉาบผนัง / 2 - ผนังนอก (rev G: ผนังจัดซื้อ/วิศวกรรม ออก)', A + ' บล็อก 10 ซม. + ปูนก่อ', S_W480 + ' (0.10 ม.)')
add(C4, s, 'เสาเอ็น คานทับหลัง ค.ส.ล.', (wall_ext + wall_int) * 0.6, 'm', 120, 95, A + ' 0.6 ม./ตร.ม.ผนัง', A, A)
add(C4, s, 'ฉาบปูนภายนอก', wall_ext, 'm2', 70, 109, 'DAE ผิวผนังด้านนอกอาคาร', A + ' ปูนฉาบสำเร็จรูป', S_W480)
add(C4, s, 'ฉาบปูนภายใน', plaster_in, 'm2', 60, 96, 'DAE ผิวผนังด้านในอาคาร (ผนังใน 2 ด้าน + ผนังนอกด้านใน)', A, S_W480)
add(C4, s, 'ผนังห้องน้ำบุกระเบื้องเซรามิค สูง 2.40 ม.', 55 * 2.4, 'm2', 280, 184, A + ' เส้นรอบห้องน้ำ ~55 ม.', A, S_W480)
add(C4, s, 'ผนังภายนอกชั้น 2 bar: แผงหุ้มอลูมิเนียมคอมโพสิต/เมทัลชีท พร้อมโครงคร่าว', meas['bar_cladding_m2'], 'm2', 1500, 250, 'DAE group_507..528 (หนา 0.3)', A, A)
add(C4, s, 'ผนังเบา ยิปซัม 2 ด้าน ชั้น 2 bar', meas['bar_partition_m2'], 'm2', 380, 133, 'DAE group_517..529 (หนา 0.1)', S_SK + ' ยิปซัม 9 มม. 144.86/แผ่น + โครง ' + A, S_W480)
add(C4, s, 'ผนังตะแกรงเหล็กฉีก XS-42 กรอบเหล็กกล่อง (ข้างบันไดหลัก + กันตกโถง)', meas['mesh_m2'], 'm2', 650, 200, 'DAE Metal_Pattern_F / 2', S_XM, A)
s = '4.3 งานพื้น'
fl = floor
add(C4, s, 'เทปูนทรายปรับระดับ (ใต้วัสดุปูพื้น)', fl['terrazzo'] + fl['tile'] + fl['carpet'] + fl['wood'], 'm2', 45, 75, 'ตารางห้อง PRELIM 3', A, S_W480)
add(C4, s, 'พื้นกระเบื้องแกรนิตโต้ 60x60 (ห้องทำงาน ทางเดิน โถงชั้น 2)', fl['terrazzo'], 'm2', 450, 228, 'ตารางห้อง (terrazzo)', A, S_W480 + ' 2.4.8 24"')
add(C4, s, 'พื้นกระเบื้องเซรามิคกันลื่น ห้องน้ำ', fl['tile'], 'm2', 300, 161, 'ตารางห้อง (tile)', A, S_W480 + ' 2.4.6')
add(C4, s, 'พื้นพรมแผ่น ห้องประชุม ห้องผู้บริหารชั้น 2', fl['carpet'], 'm2', 650, 103, 'ตารางห้อง (carpet)', A, S_W480 + ' 2.4.15')
add(C4, s, 'พื้นโถงกลาง กระเบื้องแกรนิตโต้ 60x60 (Surf: กระเบื้องทั้งหมด)', fl['wood'], 'm2', 450, 228, 'ตารางห้อง (common space)', A, S_W480 + ' 2.4.8 24"')
add(C4, s, 'พื้นขัดมัน ลานถังน้ำ', fl.get('concrete', 0), 'm2', 0, 96, 'ตารางห้อง', '-', S_W480)
add(C4, s, 'บันไดหลัก ลูกนอนเหล็กแผ่นเจาะรู + ชานพัก (โครงในงานเหล็ก)', 18 * 1.5 * 0.28 + 1.5 * 1.2, 'm2', 1200, 310, 'params stair_main', A, A)
s = '4.4 งานฝ้าเพดาน'
add(C4, s, 'ฝ้ายิปซัม 9 มม. ฉาบเรียบ โครงเหล็กชุบสังกะสี (ห้องปีก + ชั้น 2 bar)', room1 + room2 - wet, 'm2', 160, 77, 'ตารางห้อง', S_SK + ' ยิปซัม 144.86/แผ่น + โครง ' + A, S_W480 + ' 2.2.3')
add(C4, s, 'ฝ้ายิปซัมกันชื้น ห้องน้ำ', wet, 'm2', 200, 77, 'ตารางห้อง', A, S_W480)
add(C4, s, 'ฝ้าภายนอกใต้ bar (ไฟเบอร์ซีเมนต์ 8 มม. + โครง)', 31.1 * 6.25 - 2 * 3.95 * 2.65, 'm2', 280, 99, 'bar 31.1x6.25 - ห้องผู้จัดการใต้ bar', S_SK + ' ไม้อัดซีเมนต์ 8 มม. 427.10/แผ่น + โครง', S_W480)
s = '4.5 งานประตู หน้าต่าง กระจก'
gl = meas['glass_m2']
add(C4, s, 'ผนังกระจก/หน้าต่าง กรอบอลูมิเนียม 2"x4" กระจกเทมเปอร์ใส 6 มม. (รวมหน้าต่างใหม่ rev G)', gl, 'm2', 110 * 10.764 + 900, 400, 'DAE แผ่นกระจก (นับแผ่นละ 1 ด้าน)', S_GL + ' + กรอบอลูมิเนียม 900/ตร.ม. ' + A, A + ' ติดตั้ง 400/ตร.ม.')
add(C4, s, 'ประตูไม้อัดยาง 0.80x2.00 + วงกบไม้เนื้อแข็ง + อุปกรณ์', n_wood, 'ชุด', 887.85 + 1028.04 + 1800, 103 * 1.6 + 77 * 1.6 + 103, 'ตารางประตู (บานจริงใน SketchUp)', S_SK + ' + อุปกรณ์ ' + A, S_W480 + ' 2.5.2-2.5.4')
add(C4, s, 'ประตูกระจกกรอบอลูมิเนียม บานเดี่ยว (ห้องทำงาน)', n_glass_door, 'ชุด', 14000, 1200, 'ตารางประตู (บานจริงใน SketchUp)', A, A)
add(C4, s, 'ประตูกระจกกรอบอลูมิเนียม บานคู่ ภายนอก', n_ext_doors, 'ชุด', 28000, 2000, f'DAE ประตู {n_dae_doors} - ตาราง {len(doors)}', A, A)
s = '4.6 งานสี'
add(C4, s, 'ทาสีน้ำอะครีลิค ภายนอก (รองพื้น + 2 เที่ยว)', wall_ext + 31.1 * 6.25, 'm2', 528.04 / 3.785 / 8 * 3 + 578.50 / 3.785 / 10, 35, 'ผนังนอก + ฝ้าใต้ bar', S_SK + ' TOA E100 ภายนอก', S_W480 + ' 2.8.1')
add(C4, s, 'ทาสีน้ำอะครีลิค ภายใน (ผนัง + ฝ้า)', plaster_in + room1 + room2, 'm2', 383.18 / 3.785 / 8 * 3 + 578.50 / 3.785 / 10, 31, 'ผนังใน + ฝ้า', S_SK + ' TOA E100 ภายใน', S_W480 + ' 2.8.1')
s = '4.7 งานภายนอก'
add(C4, s, 'ทางเท้า ลานหน้าอาคาร ขั้นบันไดหน้า (คอนกรีต + ผิวทรายล้าง)', 11.4 * 2.25 + 60, 'm2', 650, 150, 'params steps_front + ' + A, A, A)
add(C4, s, 'ราวกันตกเหล็ก โถงชั้น 2 + บันไดวน (บันไดหลักไม่มีราว rev G)', 30, 'm', 2500, 400, A, A, A)
add(C4, s, 'ป้ายตัวอักษร S 2000 (5 ตัว สูง 1.6 ม.) + ป้ายผนังท้าย', 1, 'Job.', 150000, 30000, 'params letters', A, A)
add(C4, s, 'จัดสวนภายในอาคาร: ดินปลูก ต้นไม้ กระบะต้นไม้โถงกลาง 1.4x5.2 ม. (ภายนอกไม่ทำ)', 1, 'Job.', 25000, 5000, A, A, A)
add(C4, s, 'รั้วลานถังน้ำ: โครงเหล็ก □50/□40 ทาสี + ตาข่ายถักชุบกัลวาไนซ์ สูง 2.40 ม.', 13.9, 'm', 600, 250, 'DAE arch/water_yard_fence: ด้านหลัง 10.0 - ประตู 1.1 + ข้าง 2.0 x 2', '[ASSUMED] เหล็กกล่อง ~9.5 กก./ม. x 35 + ตาข่ายถัก 2.4 ตร.ม. x 90 (HomePro ตาข่ายทอ 2x10 ม.)', '[ASSUMED]')
add(C4, s, 'ประตูรั้วลานถังน้ำ บานเดี่ยว 1.0 x 2.1 ม. โครงเหล็ก + ตาข่ายถัก พร้อมบานพับ กลอน', 1, 'set', 4500, 1500, 'DAE arch/water_yard_gate', '[ASSUMED]', '[ASSUMED]')
# ---- 5 electrical (no MEP design yet: allowances per m2 GFA)
s = '5.1 ไฟฟ้ากำลังและแสงสว่าง'
add(C5, s, 'ระบบไฟฟ้า แสงสว่าง เต้ารับ ตู้ MDB/DB สายเมน (ไม่รวมหม้อแปลง)', gfa, 'm2', 750, 350, 'GFA', A + ' ยังไม่มีแบบระบบ', A)
add(C5, s, 'ระบบป้องกันฟ้าผ่า + กราวด์', 1, 'Job.', 60000, 25000, A, A, A)
s = '5.2 ปรับอากาศ'
add(C5, s, 'เครื่องปรับอากาศ split type พร้อมท่อน้ำยา ท่อน้ำทิ้ง (ห้องทำงาน ห้องประชุม ห้องผู้บริหาร)', aircon, 'm2', 1100, 250, 'ตารางห้อง (ห้องปรับอากาศ)', A, A)
s = '5.3 ระบบสัญญาณ'
add(C5, s, 'สัญญาณแจ้งเหตุเพลิงไหม้ ถังดับเพลิง ไฟฉุกเฉิน ป้ายทางหนีไฟ', gfa, 'm2', 120, 60, 'GFA', A, A)
add(C5, s, 'ระบบสื่อสาร LAN CCTV โทรศัพท์', gfa, 'm2', 180, 70, 'GFA', A, A)
s = '5.4 ระบบโซลาร์เซลล์'
add(C5, s, f'ระบบโซลาร์ออนกริด {PV["n"]} แผง {PV["kWp"]} kWp (แผง อินเวอร์เตอร์ ราง ติดตั้ง)', PV['kWp'], 'kWp', 26000, 6000, 'pv.json (33 แผง)', S_PV + ' (ใช้ 32,000 รวม)', S_PV)
# ---- 6 plumbing
s = '6.1 ระบบท่อ'
add(C6, s, 'ระบบท่อประปา สุขาภิบาล ระบายน้ำฝน ภายในอาคาร', gfa, 'm2', 300, 150, 'GFA', A, A)
add(C6, s, 'ระบบระบายน้ำรอบอาคาร บ่อพัก ท่อ ถังบำบัด', 1, 'Job.', 150000, 60000, A, A, A)
s = '6.2 สุขภัณฑ์และอุปกรณ์'
add(C6, s, 'สุขภัณฑ์ (โถส้วม 8, โถปัสสาวะ 3, อ่างล้างหน้า 7, อ่างล้างจาน 1) พร้อมอุปกรณ์', 19, 'ชุด', 7500, 900, A + ' ตามขนาดห้องน้ำ 1F 46 + 2F 7 ตร.ม.', A, A)
add(C6, s, 'อุปกรณ์ห้องน้ำ (กระจก ที่ใส่กระดาษ ฟลอร์เดรน ฉากกั้น)', 1, 'Job.', 120000, 25000, A, A, A)
s = '6.3 ถังเก็บน้ำและปั๊ม (ลานถังน้ำ rev G)'
add(C6, s, 'ถังเก็บน้ำสแตนเลส 304 ขนาด 2,000 ลิตร พร้อมลูกลอย', 3, 'ใบ', 15000, 1500, 'rev G 3 ใบ ' + A, S_TANK + ' (ใช้ 15,000)', A)
add(C6, s, 'ฐานรองถัง ค.ส.ล. 1.5x1.5x0.15', 3 * 1.5 * 1.5 * 0.15 + 1.4 * 1.0 * 0.15, 'm3', 2597.20, 522, '3 ถัง + ฐานปั๊ม', S_SK, S_W480)
add(C6, s, 'ชุดปั๊มน้ำเพิ่มแรงดัน ปั๊มคู่สลับทำงาน ถังแรงดัน ตู้ควบคุม', 1, 'ชุด', 65000, 8000, A, A + ' ไม่พบราคาชุดปั๊มคู่ ต้องขอใบเสนอราคา', A)
for x in L: x['mat_amt'] = round(x['qty'] * x['mat'], 2); x['lab_amt'] = round(x['qty'] * x['lab'], 2); x['amt'] = round(x['mat_amt'] + x['lab_amt'], 2)
SEP = [x for x in L if x['sub'].startswith('5.4')]; L = [x for x in L if x not in SEP]       # Surf 3 Dec: solar is a separate budget
for x in SEP: x.update(desc=x['desc'] + ' (งบที่ตั้งไว้)', qty=1, unit='Job.', mat=500000, lab=0, mat_amt=500000, lab_amt=0, amt=500000)   # Surf: budget 500,000
pre = sum(x['amt'] for x in L)
add(C1, '1.1 งานเตรียมพื้นที่', 'ค่าดำเนินการหน้างาน สำนักงานสนาม นั่งร้าน ประกันภัย (6% ของค่างานอื่น)', 1, 'Job.', round(pre * 0.06 * 0.5, 2), round(pre * 0.06 * 0.5, 2), '6% ' + A, A, A)
x = L[-1]; x['mat_amt'] = x['mat']; x['lab_amt'] = x['lab']; x['amt'] = x['mat'] + x['lab']
L.sort(key=lambda x: (x['cat'], x['sub']))
def cap_electrical(L, share=0.15):
    """Surf 3 Dec 2026: electrical <= 15% of the building budget (direct cost): scale the electrical lines down if needed"""
    e = sum(x['amt'] for x in L if x['cat'].startswith('5')); o = sum(x['amt'] for x in L) - e; lim = share / (1 - share) * o
    if e > lim:
        k = lim / e
        for x in L:
            if x['cat'].startswith('5'):
                x['mat'] = round(x['mat'] * k, 2); x['lab'] = round(x['lab'] * k, 2); x['mat_amt'] = round(x['qty'] * x['mat'], 2); x['lab_amt'] = round(x['qty'] * x['lab'], 2); x['amt'] = x['mat_amt'] + x['lab_amt']
                x['l_src'] += f' (ลดตามเพดาน 15% x {k:.3f})'
    return e, lim
cap_electrical(L)
cats = collections.OrderedDict()
for x in L: cats.setdefault(x['cat'], 0.0); cats[x['cat']] += x['amt']
direct = sum(cats.values())
FAC = [('เงินสำรองระยะออกแบบ (Contingency)', 0.05), ('ค่าดำเนินการและกำไร (OH&P)', 0.10)]
run = direct; adds = []
for nm, f in FAC: v = run * f; adds.append((nm, f, v)); run += v
vat = run * 0.07; total = run + vat
# usable area (พื้นที่ใช้สอยรวม) the usual way: every floor under the roof to the outer faces, carports excluded (architect: 863)
UA = dict(f1_rooms=room1 + area(R1['Common Space']) + area(R1['Water System']), f2_bar=31.1 * 6.25, f2_core=(27.05 - 17.35) * (8.10 - 6.25), f1_under_bar=31.1 * 3.6)
usable = sum(UA.values())
SUM = dict(date=datetime.date.today().isoformat(), direct=direct, cats=cats, adds=adds, before_vat=run, vat=vat, total=total, gfa=usable, gfa_rooms=gfa, usable=UA, per_m2=total / usable,
           separate=[dict(desc=x['desc'], amt=x['amt'], mat=x['mat'], lab=x['lab'], qty=x['qty'], unit=x['unit']) for x in SEP],
           steel_kg=BOM['total_kg'])
json.dump(dict(quantities=QS, lines=L, summary=SUM), open(os.path.join(OUT, 'boq.json'), 'w'), ensure_ascii=False, indent=1, default=float)
print(f'usable {usable:.1f} m2 (rooms {gfa:.1f}) direct {direct:,.0f} total incl VAT {total:,.0f} ({total / usable:,.0f} /m2)  separate solar {sum(x["amt"] for x in SEP):,.0f}')
for k, v in cats.items(): print(f'  {k:45s} {v:13,.0f} {v / direct * 100:5.1f}%')
print('quantities', {k: (round(v, 1) if isinstance(v, float) else v) for k, v in QS.items() if k not in ('floor',)}, QS['floor'])
