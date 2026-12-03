"""S-2000 HQ cost budget (งบประมาณต้นทุน): the HQ quantities of boq/out/boq.json priced with S-2000's own INTERNAL cost unit rates
(columns "ต้นทุนวัสดุ /หน่วย", "ต้นทุนค่าแรง/หน่วย" behind the quotes) taken from 10 past S-2000 BOQs (Surf, 2 Dec 2026).
cost/library.json = every priced line of those BOQs (extracted by cost/tools/extract.py). For each HQ line a rule picks the matching
library lines and takes the median cost; lines with no equivalent in past jobs keep the market rate ("ตลาด"), MEP allowances get the
cost/sell ratio of S-2000's past electrical / plumbing sheets. Own building: no OH&P; contingency 5% and VAT 7% stay.
Writes cost/out/cost_budget.json and cost/out/S2000_HQ_cost_budget.xlsx (S-2000 quotation format + cost library sheet).
INTERNAL: cost/ is excluded from the public Vercel site (.vercelignore)."""
import os, re, json, statistics as st, subprocess, collections
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
B = json.load(open(os.path.join(ROOT, 'boq', 'out', 'boq.json'))); LIB = json.load(open(os.path.join(ROOT, 'cost', 'library.json')))
CODE = {'45dcb815': 'P1', '891923b6': 'P2', 'f69bb1fd': 'P3', '1c2f5d8f': 'P4', 'e665535c': 'P5', 'f82c3c50': 'P6', '62f039b9': 'P7',
        '187db963': 'P8', '126ac44f': 'P9', '6127c326': 'P10'}
for r in LIB: r['code'] = CODE.get(r['file'], r['file'])
def lib(pat, unit=None, files=None, mat=True, lab=True):
    """median internal cost of the library lines whose description matches pat -> (mat, lab, 'P1,P3 (n)')"""
    rows = [r for r in LIB if re.search(pat, r['desc']) and (unit is None or re.search(unit, r['unit'])) and (files is None or r['code'] in files)]
    cm = [r['cost_mat'] for r in rows if isinstance(r['cost_mat'], (int, float)) and r['cost_mat'] > 0]
    cl = [r['cost_lab'] for r in rows if isinstance(r['cost_lab'], (int, float)) and r['cost_lab'] > 0]
    if not rows: raise SystemExit(f'no library line for {pat}')
    codes = ','.join(sorted({r['code'] for r in rows}, key=lambda c: int(c[1:])))
    return (round(st.median(cm), 2) if cm and mat else 0.0, round(st.median(cl), 2) if cl and lab else 0.0, f'{codes}', rows)
RATIO = {}
for key in ('งานไฟฟ้า', 'ระบบสุขาภิบาล'):
    s = c = 0
    for r in LIB:
        if r['sheet'] != key: continue
        sm = (r['sell_mat'] or 0) + (r['sell_lab'] or 0); cm = (r['cost_mat'] or 0) + (r['cost_lab'] or 0)
        if sm > 0 and cm > 0 and cm < sm * 1.5: s += sm * r['qty']; c += cm * r['qty']
    RATIO[key] = c / s
out = []; used = collections.Counter()
def put(x, m, l, ref, note):
    y = dict(x); y.update(mat=round(m, 2), lab=round(l, 2), ref=ref, m_src=note, l_src=note); out.append(y)
H_SMALL = lib(r'H -Beam 150'); H_BIG = lib(r'^เหล็ก WF-'); RHS = lib(r'^(แป๊บสี่เหลี่ยม|แป๊บแบน|เหล็กกล่อง) \d'); CCH = lib(r'^(แป)?เหล็กตัวซี C-')
PLT = lib(r'^เหล็กแผ่นดำ'); LBAR = lib(r'^เหล็ก(ฉาก|แบน) ')
for x in B['lines']:
    d = x['desc']; mkt = (x['mat'], x['lab'])
    def L_(pat, note, unit=None, files=None, k_m=1.0, k_l=1.0, add_m=0.0, add_l=0.0, keep_m=False, keep_l=False):
        m, l, ref, rows = lib(pat, unit, files); used.update(r['code'] for r in rows)
        put(x, (mkt[0] if keep_m else m * k_m) + add_m, (mkt[1] if keep_l else l * k_l) + add_l, ref + (' +ตลาด' if keep_m or keep_l else ''), note)
    def MK(note): put(x, mkt[0], mkt[1], 'ตลาด', note + ' (ไม่มีในงานเดิม ใช้ราคาตลาด/สมมติฐานเดิม)')
    # ---- 1
    if d.startswith('งานวางผังอาคาร ป้าย'): L_(r'^งานวางผังอาคาร$', 'วางผัง (งาน)', unit='งาน', add_m=35000, add_l=15000) ; out[-1]['m_src'] += ' + ป้าย/รั้วชั่วคราว 50,000 [ASSUMED]'
    elif d.startswith('ค่าดำเนินการหน้างาน'):
        a = lib(r'สำนักงานสนาม')[0] + lib(r'ไฟฟ้าชั่วคราว')[0] + lib(r'^นั่งร้าน$')[0] + lib(r'^ค่าเครื่องจักร$', files={'P3'})[0] + lib(r'^ค่าขนส่ง$', files={'P3'})[0]
        x = dict(x, desc='สำนักงานสนาม ที่พักคนงาน ไฟฟ้า-น้ำชั่วคราว นั่งร้าน ค่าเครื่องจักร ค่าขนส่ง')
        put(x, a, 0, 'P3,P5', 'ผลรวมต้นทุนงานเดิม: สำนักงานสนาม 50,000 + ไฟ/น้ำชั่วคราว 50,000 + นั่งร้าน + เครื่องจักร/ขนส่ง (อาคาร 3)')
    elif d.startswith('ขุดดินฐานราก'): L_(r'^ดินขุด-ดินถม$', 'ดินขุด-ดินถม', unit='คิว')
    elif d.startswith('ถมดินกลับ'): L_(r'^งานถม$', 'งานถม (ใช้ดินเดิม: ค่าแรงอย่างเดียว)', k_m=0)
    elif d.startswith('ทรายถมใต้พื้น') or d.startswith('ทรายหยาบรอง'): L_(r'^ทรายหยาบ', 'ทรายหยาบ', unit='คิว')
    # ---- 2
    elif d.startswith('เสาเข็ม'): L_(r'เสาเข็ม I-0\.22 เมตร x 0\.22 เมตร ยาว 15', 'เข็ม I-0.22 ยาว 15 ม. (งานเสาเข็ม ม.อ.ก.)')
    elif d.startswith('ตัดหัวเสาเข็ม'): L_(r'^ตัดเสาเข็ม$', 'ตัดเสาเข็ม')
    elif d.startswith('คอนกรีตหยาบ'): L_(r'^คอนกรีตหยาบ', 'คอนกรีตหยาบ')
    elif d.startswith('คอนกรีตโครงสร้าง 240') or d.startswith('คอนกรีต 240'): L_(r'^คอนกรีตโครงสร้าง St\. ?280 Ksc$', 'คอนกรีต 280 ksc (งานเดิมใช้ 280 ไม่มี 240)')
    elif d.startswith('แบบหล่อ'): L_(r'^แบบหล่อคอนกรีต$', 'แบบหล่อคอนกรีต')
    elif d.startswith('ตะปู'): L_(r'^ตะปู$', 'ตะปู')
    elif d.startswith('เหล็กเสริม SD40'): L_(r'^เหล็กข้ออ้อย DB(12|16|20)', 'DB12-DB20 SD40')
    elif d.startswith('ลวดผูกเหล็ก'): L_(r'^ลวดผูกเหล็ก$', 'ลวดผูกเหล็ก')
    elif d.startswith('แผ่นพื้น metal deck'): L_(r'Decking 3W', 'LYSAGHT Decking 3W 1.20 มม. (ตลาดพลาซ่าหาดใหญ่; HQ ระบุ 0.9 มม. [ASSUMED] ราคาจริงต่ำกว่านี้)')
    elif d.startswith('ตะแกรงเหล็ก wire mesh'): L_(r'ไวเมส Ø 6', 'ไวเมส Ø6 @0.20')
    # ---- 3
    elif x['sub'].startswith('3.1'):
        sec = d.split()[0]
        if sec.startswith('H-'): t = H_SMALL if int(sec.split('-')[1].split('x')[0]) <= 200 else H_BIG; nm = 'H-Beam' if t is H_SMALL else 'WF'
        elif sec.startswith(('RHS', 'PIPE')): t = RHS; nm = 'แป๊บ/เหล็กกล่อง'
        elif sec.startswith('C-'): t = CCH; nm = 'เหล็กตัวซี'
        elif sec.startswith('L-'): t = LBAR; nm = 'เหล็กฉาก/แบน'
        else: t = PLT; nm = 'เหล็กแผ่นดำ (พับ)'
        used.update(r['code'] for r in t[3]); put(x, t[0], t[1], t[2], f'{nm} ต้นทุน/กก. (ค่าแรงประกอบ+ติดตั้ง/กก.)')
    elif d.startswith('เหล็กแผ่นต่อเชื่อม'): used.update(r['code'] for r in PLT[3]); put(x, PLT[0], PLT[1], PLT[2], 'เหล็กแผ่นดำ ต้นทุน/กก.')
    elif d.startswith('สลักเกลียว'): MK('สลักเกลียว 8.8')
    elif d.startswith('ระแนง C-100'): used.update(r['code'] for r in CCH[3]); put(x, CCH[0], CCH[1], CCH[2], 'เหล็กตัวซี ต้นทุน/กก.')
    elif d.startswith('ทาสีรองพื้นกันสนิม'): L_(r'^งานสีรองพื้น 1 เที่ยว สีจริง 2 เที่ยว TOA$', 'สีรองพื้น+สีจริง 2 เที่ยว TOA (งานเดิมเป็นสีอัลคิด; HQ ระบุ epoxy/PU ต้องเพิ่ม)')
    elif d.startswith('ค่าขนส่ง + เครน'): put(x, 0, lib(r'^ค่าเครนติดตั้ง$', files={'P2'})[0] + lib(r'ค่าขนส่งงานโครงสร้างเหล็กและแผ่นหลังคา', files={'P2'})[0], 'P2', 'เครน 180,000 + ขนส่ง 36,600 (อาคาร 4 ศูนย์บริการ)')
    # ---- 4
    elif d.startswith('หลังคาเมทัลชีท 0.47 มม. + ฉนวน PU'): L_(r'PU RIB 29-760', 'Lysaght PU RIB 0.50 + PU 25 มม.')
    elif d.startswith('หลังคาเมทัลชีท 0.47 มม. โรงจอดรถ'): L_(r'TRIMDEK 760', 'Lysaght TRIMDEK 760')
    elif d.startswith('รางน้ำซ่อน'): L_(r'รางน้ำสแตนเลส', 'ค่าแรงประกอบรางน้ำสแตนเลส (อาคาร 1)', keep_m=True)
    elif d.startswith('louver เมทัลชีท'):
        t = lib(r'TRIMDEK 760'); c = CCH; used.update(r['code'] for r in t[3] + c[3])
        put(x, t[0] * 1.4 + 5 * c[0], t[1] * 1.4 + 5 * c[1], t[2] + ',' + c[2], 'TRIMDEK x 1.4 (ระยะพับเกล็ด Z) + โครงเหล็กตัวซี 5 กก./ตร.ม. [ASSUMED]')
    elif d.startswith('ผนังก่ออิฐมวลเบา 0.20'): L_(r'ผนังก่ออิฐมวลเบาชั้นเดียว', 'ค่าแรงก่ออิฐมวลเบา (อาคาร 3); วัสดุบล็อก 20 ซม. ตลาด', keep_m=True)
    elif d.startswith('ผนังก่ออิฐมวลเบา 0.10'): L_(r'ผนังก่ออิฐมวลเบาชั้นเดียว', 'ผนังก่ออิฐมวลเบา (อาคาร 3)')
    elif d.startswith('เสาเอ็น'): L_(r'^เสาเอ็นและทับหลัง$', 'เสาเอ็นและทับหลัง')
    elif d.startswith('ฉาบปูนภายนอก'): L_(r'^งานฉาบผนังเรียบภายนอก$', 'ฉาบผนังเรียบภายนอก')
    elif d.startswith('ฉาบปูนภายใน'): L_(r'^งานฉาบผนังเรียบ(ภายใน)?$', 'ฉาบผนังเรียบภายใน')
    elif d.startswith('ผนังห้องน้ำบุกระเบื้อง'): L_(r'^งานผนังปุกระเบื้อง', 'ผนังบุกระเบื้องห้องน้ำ')
    elif d.startswith('ผนังภายนอกชั้น 2 bar'):
        p = lib(r'PANELRIB'); c = CCH; used.update(r['code'] for r in p[3] + c[3])
        put(x, p[0] + 8 * c[0], p[1] + 8 * c[1], p[2] + ',' + c[2], 'PANELRIB ColorBond + โครงคร่าวเหล็กตัวซี 8 กก./ตร.ม. [ASSUMED]')
    elif d.startswith('ผนังเบา ยิปซัม'): L_(r'^C1-ฝ้าเพดาน ยิปซัมบอร์ด', 'ยิปซัม+โครง C-LINE ฉาบเรียบ x 2 ด้าน', k_m=2, k_l=2)
    elif d.startswith('ผนังตะแกรงเหล็กฉีก'): L_(r'ค่าแรงประกอบติดตั้งราวกันตก', 'ค่าแรงประกอบราวกันตก/ม. ใช้ต่อ ตร.ม.; วัสดุตลาด', keep_m=True)
    elif d.startswith('พื้นกระเบื้องแกรนิตโต้'): L_(r'^F\d-ปูกระเบื้องแกรนิตโต้ \((SUPER WHITE|GREY)\)', 'แกรนิตโต้ 60x60')
    elif d.startswith('พื้นกระเบื้องเซรามิคกันลื่น'): L_(r'^F7-ปูกระเบื้องแกรนิตโต้ ผิวหยาบ ขนาด 0\.60x0\.60 (m|เมตร)', 'แกรนิตโต้ผิวหยาบ (พื้นห้องน้ำ)')
    elif d.startswith('พื้นโถงกลาง'): L_(r'^F\d-ปูกระเบื้องแกรนิตโต้ \((SUPER WHITE|GREY)\)', 'แกรนิตโต้ 60x60')
    elif d.startswith('พื้นขัดมัน'): L_(r'^F1 พื้นขัดเรียบ$', 'พื้นขัดเรียบ (ค่าแรง)')
    elif d.startswith('ฝ้ายิปซัม 9 มม. ฉาบเรียบ'): L_(r'^C1-ฝ้าเพดาน ยิปซัมบอร์ด', 'ฝ้า C1 ยิปซัม C-LINE')
    elif d.startswith('ฝ้ายิปซัมกันชื้น'): L_(r'^C2-ฝ้าเพดาน ยิปซัมบอร์ด กันน้ำ', 'ฝ้า C2 ยิปซัมกันน้ำ')
    elif d.startswith('ฝ้าภายนอกใต้ bar'): L_(r'สมาร์ทบอร์ด', 'ฝ้าโครงเหล็ก/สมาร์ทบอร์ด')
    elif d.startswith('ผนังกระจก/หน้าต่าง'): put(x, mkt[0], mkt[1], 'ตลาด', 'เทมเปอร์ใส 6 มม. 110 บ./ตร.ฟุต ก่อน VAT + กรอบอลูมิเนียม 900 + ติดตั้ง 400 [ASSUMED] (งานเดิมมีแต่เทมเปอร์ 10 มม.)')
    elif d.startswith('ประตูไม้อัดยาง'): L_(r'^D5-ประตูบานเปิดเดี่ยว ไม้เนื้อแข็ง', 'D5 ประตูไม้เนื้อแข็ง 0.90x2.00')
    elif d.startswith('ประตูกระจกกรอบอลูมิเนียม บานเดี่ยว'): L_(r'^D3-ประตูบานบานเปิดเดี่ยว ,กรอบอลูมิเนียม', 'D3 ประตูบานเปิดเดี่ยว อลูมิเนียม กระจก')
    elif d.startswith('ประตูกระจกกรอบอลูมิเนียม บานคู่'): L_(r'^D[13]-ประตูบานเปิดคู่อลูมิเนียม', 'ประตูบานเปิดคู่ อลูมิเนียม (อาคาร 3)')
    elif d.startswith('ทาสีน้ำอะครีลิค ภายนอก'): L_(r'สีอะคริลิครองพื้น.*ภายนอก', 'สีอะคริลิค TOA ภายนอก')
    elif d.startswith('ทาสีน้ำอะครีลิค ภายใน'): L_(r'สีอะคริลิครองพื้น.*ภายใน', 'สีอะคริลิค TOA ภายใน')
    elif d.startswith('ราวกันตกเหล็ก'): L_(r'ค่าแรงประกอบติดตั้งราว(กันตก|บันได)$', 'ค่าแรงประกอบราว; วัสดุตลาด', keep_m=True)
    # ---- 5 electrical: market allowance x S-2000 cost/sell ratio of past electrical sheets (no HQ electrical design yet)
    elif x['cat'].startswith('5') and not d.startswith(('ระบบโซลาร์', 'เครื่องปรับอากาศ')):
        k = RATIO['งานไฟฟ้า']; put(x, mkt[0] * k, mkt[1] * k, 'P1-P3 ratio', f'ค่าเผื่อ x {k:.3f} (ต้นทุน/ขาย ของงานไฟฟ้าเดิม 148 รายการ) ยังไม่มีแบบไฟฟ้า')
    # ---- 6 plumbing
    elif d.startswith('ระบบท่อประปา'):
        k = RATIO['ระบบสุขาภิบาล']; put(x, mkt[0] * k, mkt[1] * k, 'P1-P2 ratio', f'ค่าเผื่อ x {k:.3f} (ต้นทุน/ขาย ของงานสุขาภิบาลเดิม 97 รายการ)')
    elif d.startswith('ระบบระบายน้ำรอบอาคาร'):
        mh = lib(r'^บ่อพัก คสล\.'); sp = lib(r'ถังบำบัดน้ำเสีย แบบเติมอากาศ'); lb = lib(r'ค่าแรงติดตั้งระบบระบายน้ำเสียภายใน')
        used.update(r['code'] for r in mh[3] + sp[3] + lb[3])
        put(x, 10 * mh[0] + sp[0] + 40000, 10 * mh[1] + sp[1] + lb[1], mh[2] + ',' + sp[2], 'บ่อพัก คสล. 10 ลูก + ถังบำบัดเติมอากาศ 2,000 ลิตร + ค่าแรงระบบระบายน้ำ + ท่อ 40,000 [ASSUMED]')
    elif d.startswith('สุขภัณฑ์'):
        wc = lib(r'^โถสุขภัณฑ์ C-105607'); ur = lib(r'^โถปัสสวะชาย C-307'); bs = lib(r'^อ่างล้างหน้า C-007'); fc = lib(r'^ก๊อกอ่างล้างหน้า')
        used.update(r['code'] for r in wc[3] + ur[3] + bs[3] + fc[3])
        m = (8 * wc[0] + 3 * ur[0] + 8 * (bs[0] + fc[0])) / 19; l = (8 * wc[1] + 3 * ur[1] + 8 * (bs[1] + fc[1])) / 19
        put(x, m, l, wc[2], 'เฉลี่ย: โถส้วม COTTO วิสต้า 8 + โถปัสสาวะ วีนัส 3 + อ่าง C-007 + ก๊อก 8')
    elif d.startswith('อุปกรณ์ห้องน้ำ'):
        pt = lib(r'ผนังห้องน้ำสำเร็ปรูปพร้อมประตู'); mi = lib(r'^กระจกเงา'); ti = lib(r'ที่ใส่กระดาษทิชชู่'); fd = lib(r'Floor Drain')
        used.update(r['code'] for r in pt[3] + mi[3] + ti[3] + fd[3])
        put(x, 8 * pt[0] + 7 * mi[0] + 8 * ti[0] + 10 * fd[0], 8 * pt[1] + 7 * mi[1] + 8 * ti[1], pt[2] + ',' + mi[2], 'ผนังห้องน้ำสำเร็จรูป 8 ชุด + กระจกเงา 7 + ที่ใส่กระดาษ 8 + floor drain 10')
    elif d.startswith('ถังเก็บน้ำสแตนเลส'): L_(r'ถังเก็บน้ำไฟเบอร์กลาสปริมาตร 1\.5', 'ค่าแรงติดตั้งถัง (งานเดิม); ถังสแตนเลสราคาตลาด', keep_m=True)
    elif d.startswith('ฐานรองถัง'): L_(r'^คอนกรีตโครงสร้าง St\. ?280 Ksc$', 'คอนกรีต 280 ksc')
    elif d.startswith('ชุดปั๊มน้ำ'):
        p = lib(r'เครื่องสูบน้ำแรงดัน'); used.update(r['code'] for r in p[3])
        put(x, 2 * p[0] + 8000, p[1], p[2] + ' +ตลาด', 'ปั๊มแรงดัน 300 W x 2 (งานเดิม) + ตู้ควบคุม/ถังแรงดัน 8,000 [ASSUMED]')
    else: MK(d.split()[0])
L = out
for x in L: x['mat_amt'] = round(x['qty'] * x['mat'], 2); x['lab_amt'] = round(x['qty'] * x['lab'], 2); x['amt'] = round(x['mat_amt'] + x['lab_amt'], 2)
import importlib.util as _u
e5 = sum(x['amt'] for x in L if x['cat'].startswith('5')); o5 = sum(x['amt'] for x in L) - e5; lim5 = 0.15 / 0.85 * o5
if e5 > lim5:                                                     # Surf 3 Dec 2026: electrical <= 15% of the building budget
    for x in L:
        if x['cat'].startswith('5'):
            k = lim5 / e5; x['mat'] *= k; x['lab'] *= k; x['m_src'] += f' (ลดตามเพดาน 15% x {k:.3f})'
    for x in L: x['mat_amt'] = round(x['qty'] * x['mat'], 2); x['lab_amt'] = round(x['qty'] * x['lab'], 2); x['amt'] = round(x['mat_amt'] + x['lab_amt'], 2)
cats = collections.OrderedDict()
for x in L: cats.setdefault(x['cat'], 0.0); cats[x['cat']] += x['amt']
direct = sum(cats.values()); cont = direct * 0.05; vat = (direct + cont) * 0.07; total = direct + cont + vat
sep = [dict(desc=x['desc'], amt=x['amt']) for x in B['lines'] if False] + B['summary'].get('separate', [])
sell = B['summary']; libout = [dict(r, file=r['code']) for r in LIB]
SUM = dict(direct=direct, cats=cats, contingency=cont, vat=vat, total=total, ratio=RATIO, used=dict(used), sell_total=sell['total'], sell_cats=sell['cats'],
           adds=[('เงินสำรองระยะออกแบบ (Contingency)', 0.05, cont)], before_vat=direct + cont, gfa=sell['gfa'], usable=sell.get('usable'), date=sell['date'], separate=sep)
json.dump(dict(lines=L, summary=SUM, library=libout), open(os.path.join(ROOT, 'cost', 'out', 'cost_budget.json'), 'w'), ensure_ascii=False, indent=1, default=float)
xl = os.path.join(ROOT, 'cost', 'out', 'S2000_HQ_cost_budget.xlsx')
subprocess.run(['python3', os.path.join(ROOT, 'boq', 'tools', 'xlsx_s2k.py')], check=True,
               env=dict(os.environ, BOQ_IN=os.path.join(ROOT, 'cost', 'out', 'cost_budget.json'), BOQ_OUT=xl, BOQ_MODE='cost'))
print('electrical share', round(sum(x['amt'] for x in L if x['cat'].startswith('5')) / direct * 100, 1), '%')
print('separate (not in total):', [(x['desc'][:30], round(x['amt'])) for x in sep])
print(f'cost direct {direct:,.0f}  contingency {cont:,.0f}  VAT {vat:,.0f}  total {total:,.0f}  ({total / sell["gfa"]:,.0f} /m2)  vs sell estimate {sell["total"]:,.0f}')
for k, v in cats.items(): print(f'  {k:40s} cost {v:13,.0f}   sell-estimate {sell["cats"][k]:13,.0f}  {v / sell["cats"][k] * 100:5.1f}%')
mk = [x for x in L if x['ref'] == 'ตลาด']; print('market-rate lines', len(mk), f'{sum(x["amt"] for x in mk):,.0f}')
for x in mk: print('   ', x['desc'][:70], f'{x["amt"]:,.0f}')
