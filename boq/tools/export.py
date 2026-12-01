"""Write boq/out/S2000_HQ_BOQ.xlsx (ปร.4 detail with live formulas, ปร.5 summary, steel by section, model quantities, sources) and boq/index.html."""
import os, json, html
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
D = json.load(open(os.path.join(ROOT, 'boq', 'out', 'boq.json'))); L = D['lines']; S = D['summary']; Q = D['quantities']
BOM = json.load(open(os.path.join(ROOT, 'structure', 'out', 'bom_summary.json')))
F = 'TH Sarabun New'; thin = Side(style='thin', color='999999'); BD = Border(left=thin, right=thin, top=thin, bottom=thin)
HDR = PatternFill('solid', fgColor='1F3F75'); CAT = PatternFill('solid', fgColor='E8EEF7'); TOT = PatternFill('solid', fgColor='FFF2CC')
def style(ws, widths):
    for i, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = w
def cell(ws, r, c, v, bold=False, fill=None, fmt=None, wrap=False, color=None, size=14, align=None):
    x = ws.cell(r, c, v); x.font = Font(name=F, size=size, bold=bold, color=color); x.border = BD
    if fill: x.fill = fill
    if fmt: x.number_format = fmt
    x.alignment = Alignment(wrap_text=wrap, vertical='top', horizontal=align); return x
wb = Workbook()
# ---------------- ปร.4 detail
ws = wb.active; ws.title = 'ปร.4 BOQ'
ws['A1'] = 'บัญชีแสดงปริมาณวัสดุและราคา (ประมาณการเบื้องต้น) โครงการอาคารสำนักงาน S-2000 Head Office หาดใหญ่ สงขลา'; ws['A1'].font = Font(name=F, size=18, bold=True)
ws['A2'] = (f'ฐานราคา: วัสดุ พาณิชย์จังหวัดสงขลา ส.ค. 2569 / ค่าแรง ว480 (26 มิ.ย. 2569) / ราคาตลาด 2569. ราคาไม่รวม VAT ในแต่ละรายการ. '
            f'ปริมาณจากโมเดล BIM Phase 3 + SketchUp DAE + ตารางห้อง PRELIM 3. [ASSUMED] = สมมติฐาน ต้องยืนยัน. วันที่ {S["date"]}')
ws['A2'].font = Font(name=F, size=13, italic=True); ws.merge_cells('A2:L2'); ws['A2'].alignment = Alignment(wrap_text=True); ws.row_dimensions[2].height = 40
hd = ['ลำดับ', 'รายการ', 'จำนวน', 'หน่วย', 'ค่าวัสดุ/หน่วย', 'ค่าวัสดุ รวม', 'ค่าแรง/หน่วย', 'ค่าแรง รวม', 'รวมค่าวัสดุและค่าแรง', 'ที่มาปริมาณ', 'ที่มาราคาวัสดุ', 'ที่มาค่าแรง']
for c, h in enumerate(hd, 1): cell(ws, 4, c, h, True, HDR, color='FFFFFF', wrap=True, align='center')
r = 5; cat_rows = []; cur = None; n = 0; first = None
def close_cat():
    if cur is None: return
    cell(ws, r, 2, f'รวม {cur}', True, TOT)
    for c in (6, 8, 9): cell(ws, r, c, f'=SUM({get_column_letter(c)}{first}:{get_column_letter(c)}{r - 1})', True, TOT, '#,##0.00')
    cat_rows.append((cur, r))
for x in L:
    if x['cat'] != cur:
        if cur is not None: close_cat(); r += 1
        cur = x['cat']; cell(ws, r, 1, cur.split()[0], True, CAT); cell(ws, r, 2, cur, True, CAT)
        for c in range(3, 13): cell(ws, r, c, None, fill=CAT)
        r += 1; first = r; n = 0
    n += 1
    cell(ws, r, 1, f'{cur.split()[0]}.{n}'); cell(ws, r, 2, x['desc'], wrap=True)
    cell(ws, r, 3, x['qty'], fmt='#,##0.00'); cell(ws, r, 4, x['unit']); cell(ws, r, 5, x['mat'], fmt='#,##0.00')
    cell(ws, r, 6, f'=C{r}*E{r}', fmt='#,##0.00'); cell(ws, r, 7, x['lab'], fmt='#,##0.00'); cell(ws, r, 8, f'=C{r}*G{r}', fmt='#,##0.00')
    cell(ws, r, 9, f'=F{r}+H{r}', fmt='#,##0.00')
    for c, k in ((10, 'q_src'), (11, 'm_src'), (12, 'l_src')): cell(ws, r, c, x[k], wrap=True, size=11, color='C00000' if '[ASSUMED]' in x[k] else '444444')
    r += 1
close_cat(); ws.freeze_panes = 'C5'
style(ws, [7, 58, 11, 8, 12, 15, 11, 14, 17, 34, 34, 30])
# ---------------- ปร.5 summary
w5 = wb.create_sheet('ปร.5 สรุป', 0)
w5['A1'] = 'สรุปราคาค่าก่อสร้าง (ประมาณการเบื้องต้น) S-2000 Head Office'; w5['A1'].font = Font(name=F, size=18, bold=True)
w5['A2'] = f'พื้นที่ใช้สอย (GFA) {S["gfa"]:,.1f} ตร.ม. (ห้องปีก ชั้น 1 + โถงกลาง + ห้องระบบน้ำ + ชั้น 2 bar) · เหล็กโครงสร้าง {S["steel_kg"] / 1000:,.1f} ตัน'
w5['A2'].font = Font(name=F, size=13)
for c, h in enumerate(['หมวด', 'รายการ', 'ค่าวัสดุ', 'ค่าแรง', 'รวม', 'สัดส่วน'], 1): cell(w5, 4, c, h, True, HDR, color='FFFFFF', align='center')
rr = 5; q4 = "'ปร.4 BOQ'"
for i, (cat, row) in enumerate(cat_rows):
    cell(w5, rr, 1, cat.split()[0]); cell(w5, rr, 2, ' '.join(cat.split()[1:]))
    cell(w5, rr, 3, f'={q4}!F{row}', fmt='#,##0'); cell(w5, rr, 4, f'={q4}!H{row}', fmt='#,##0'); cell(w5, rr, 5, f'={q4}!I{row}', fmt='#,##0')
    cell(w5, rr, 6, f'=E{rr}/E${5 + len(cat_rows)}', fmt='0.0%'); rr += 1
d_row = rr
cell(w5, rr, 2, 'รวมค่างานต้นทุน (Direct cost)', True, TOT)
for c in (3, 4, 5): cell(w5, rr, c, f'=SUM({get_column_letter(c)}5:{get_column_letter(c)}{rr - 1})', True, TOT, '#,##0')
cell(w5, rr, 6, f'=E{rr}/E{rr}', True, TOT, '0.0%'); rr += 1
prev = f'E{d_row}'; acc = [f'E{d_row}']
for nm, f, v in S['adds']:
    cell(w5, rr, 2, f'{nm} [ASSUMED]'); cell(w5, rr, 4, f, fmt='0%')
    base = f'E{d_row}' if 'Prelim' in nm else '(' + '+'.join(acc) + ')'
    cell(w5, rr, 5, f'={base}*D{rr}', fmt='#,##0'); acc.append(f'E{rr}'); rr += 1
cell(w5, rr, 2, 'รวมก่อนภาษีมูลค่าเพิ่ม', True, TOT); cell(w5, rr, 5, '=' + '+'.join(acc), True, TOT, '#,##0'); bv = rr; rr += 1
cell(w5, rr, 2, 'ภาษีมูลค่าเพิ่ม 7%'); cell(w5, rr, 5, f'=E{bv}*0.07', fmt='#,##0'); rr += 1
cell(w5, rr, 2, 'รวมทั้งสิ้น', True, TOT, size=16); cell(w5, rr, 5, f'=E{bv}+E{rr - 1}', True, TOT, '#,##0', size=16); tr = rr; rr += 1
cell(w5, rr, 2, 'ราคาต่อตารางเมตร GFA'); cell(w5, rr, 5, f'=E{tr}/{S["gfa"]:.2f}', fmt='#,##0'); rr += 2
for t in ['หมายเหตุ',
          '1. ประมาณการระยะออกแบบเบื้องต้น ความคลาดเคลื่อน ±15-20%. รายการ [ASSUMED] (สีแดงในแผ่น ปร.4) ยังไม่มีแบบ/ราคายืนยัน.',
          '2. ไม่รวม: หม้อแปลงไฟฟ้า, เฟอร์นิเจอร์ลอยตัว, ค่าออกแบบ, ค่าธรรมเนียมขออนุญาต, งานในโรงงานเดิม, ค่าที่ดิน.',
          '3. ฐานรากและโครงสร้าง ค.ส.ล. ของปีกอาคารคิดจากอัตราส่วน (ยังไม่มีผลเจาะสำรวจดินและแบบ ค.ส.ล.).',
          '4. เหล็กโครงสร้างใช้ราคาตลาด 30 บ./กก. + ค่าแรง ว480 16 บ./กก. ถ้า S-2000 ผลิตเองให้แก้ค่าวัสดุ/ค่าแรงในแผ่น ปร.4 สูตรคำนวณใหม่อัตโนมัติ.']:
    w5.cell(rr, 2, t).font = Font(name=F, size=13, bold=(t == 'หมายเหตุ')); rr += 1
style(w5, [7, 62, 16, 16, 18, 10])
# ---------------- steel by section
w3 = wb.create_sheet('เหล็กโครงสร้าง')
for c, h in enumerate(['หน้าตัด', 'ความยาวรวม (ม.)', 'น้ำหนัก (กก.)'], 1): cell(w3, 1, c, h, True, HDR, color='FFFFFF')
for i, s in enumerate(BOM['by_section'], 2):
    cell(w3, i, 1, s['section']); cell(w3, i, 2, s['L'], fmt='#,##0.0'); cell(w3, i, 3, s['kg'], fmt='#,##0.0')
n3 = len(BOM['by_section']) + 2
cell(w3, n3, 1, 'รวมเหล็กรูปพรรณ', True, TOT); cell(w3, n3, 3, f'=SUM(C2:C{n3 - 1})', True, TOT, '#,##0')
cell(w3, n3 + 1, 1, 'เพลทต่อ'); cell(w3, n3 + 1, 3, BOM['plates_kg'], fmt='#,##0')
cell(w3, n3 + 2, 1, 'สลักเกลียว (ชุด)'); cell(w3, n3 + 2, 3, BOM['n_bolts'], fmt='#,##0')
cell(w3, n3 + 3, 1, 'งานเชื่อม (ม.)'); cell(w3, n3 + 3, 3, BOM['weld_m'], fmt='#,##0')
cell(w3, n3 + 4, 1, 'พื้นที่ทาสี (ตร.ม.)'); cell(w3, n3 + 4, 3, BOM['paint_m2'], fmt='#,##0')
style(w3, [26, 18, 16])
# ---------------- model quantities
wq = wb.create_sheet('ปริมาณจากโมเดล')
labels = dict(gfa='GFA (ตร.ม.)', rooms_1f='ห้องปีกชั้น 1', rooms_2f='ห้องชั้น 2 bar', common_space='โถงกลาง', wet='พื้นที่เปียก (ห้องน้ำ ทางเดินบริการ)', aircon='พื้นที่ปรับอากาศ',
              wing_roof='หลังคา ค.ส.ล. ปีก', slab_on_grade='พื้นวางบนดิน', wall_ext='ผนังภายนอก', wall_int='ผนังภายใน', ext_len='เส้นรอบปีก (ม.)', bar_roof='หลังคา bar (ลาด 5 องศา)',
              cr_roof='หลังคาโถงกลาง (ลาด 5 องศา)', deck_m2='metal deck ชั้น 2', battens_kg='ระแนง (กก.)', n_steel_bases='ฐานเสาเหล็ก + ตอม่อ (จุด)', plaster_faces='ผิวฉาบผนัง DAE (2 ด้าน)',
              glass_faces='ผิวกระจก DAE (2 ด้าน)', glass_m2='กระจก (ตร.ม.)', bar_cladding_m2='แผงผนังนอก bar', bar_partition_m2='ผนังเบา bar', carport_sheet_m2='หลังคาโรงจอดรถ')
for c, h in enumerate(['ปริมาณ', 'ค่า', 'ที่มา'], 1): cell(wq, 1, c, h, True, HDR, color='FFFFFF')
src = dict(plaster_faces='DAE', glass_faces='DAE', glass_m2='DAE', bar_cladding_m2='DAE', bar_partition_m2='DAE', carport_sheet_m2='DAE', deck_m2='BIM', battens_kg='BIM', n_steel_bases='BIM')
i = 2
for k, lab in labels.items():
    cell(wq, i, 1, lab); cell(wq, i, 2, Q[k] if not isinstance(Q[k], dict) else str(Q[k]), fmt='#,##0.0'); cell(wq, i, 3, src.get(k, 'ตารางห้อง PRELIM 3 / params')); i += 1
for k, v in Q['floor'].items(): cell(wq, i, 1, f'พื้น {k}'); cell(wq, i, 2, v, fmt='#,##0.0'); cell(wq, i, 3, 'ตารางห้อง PRELIM 3'); i += 1
cell(wq, i, 1, 'ประตู'); cell(wq, i, 2, str(Q['doors'])); cell(wq, i, 3, 'ตารางประตู + DAE')
style(wq, [40, 18, 30])
# ---------------- sources
wsrc = wb.create_sheet('ที่มาราคา')
srcs = [('ราคาวัสดุก่อสร้าง จ.สงขลา ส.ค. 2569 (สำนักงานพาณิชย์จังหวัด, ไม่รวม VAT)', 'https://www.yotathai.com/material-prices/สงขลา'),
        ('บัญชีค่าแรงงาน ว480 กรมบัญชีกลาง 26 มิ.ย. 2569', 'https://www.yotathai.com/labor-rates/structure , https://www.yotathai.com/labor-rates/architecture'),
        ('ราคาเหล็ก H-beam 2569 (22-34 บ./กก.)', 'https://steeldee.com/h-beam-wide-flange-price-today-2026/ , https://www.steellead.com/h-beam-price.html'),
        ('ราคาหลังคาเมทัลชีท 2569', 'https://www.phetmetalsheet.com , https://www.sangthaimetalsheet.com/post/construction-material-prices-2026-update'),
        ('ราคาประตูหน้าต่างอลูมิเนียม 2569', 'https://smartglassquality.com/2026/04/16/aluminum-door-window-price/'),
        ('ราคาโซลาร์ 2569', 'https://www.naewna.com/n/?p=75152'),
        ('รายการ [ASSUMED]', 'ไม่มีแหล่งราคาที่ยืนยันได้ในการค้นหา ต้องขอใบเสนอราคาจริง')]
for c, h in enumerate(['แหล่ง', 'URL'], 1): cell(wsrc, 1, c, h, True, HDR, color='FFFFFF')
for i, (a, b) in enumerate(srcs, 2): cell(wsrc, i, 1, a, wrap=True); cell(wsrc, i, 2, b, wrap=True)
style(wsrc, [60, 90])
xl = os.path.join(ROOT, 'boq', 'out', 'S2000_HQ_BOQ.xlsx'); wb.save(xl)

# ---------------- web page
fmt = lambda v: f'{v:,.0f}'
cats = S['cats']; direct = S['direct']
rows = ''.join(f'<tr><td>{html.escape(k)}</td><td class=n>{fmt(v)}</td><td class=n>{v / direct * 100:.1f}%</td></tr>' for k, v in cats.items())
adds = ''.join(f'<tr><td>{html.escape(n)} {f * 100:.0f}% <span class=a>[ASSUMED]</span></td><td class=n>{fmt(v)}</td><td></td></tr>' for n, f, v in S['adds'])
det = ''
cur = None
for x in L:
    if x['cat'] != cur:
        cur = x['cat']; det += f'<tr class=c><td colspan=6>{html.escape(cur)}</td></tr>'
    a = ' <span class=a>[ASSUMED]</span>' if '[ASSUMED]' in (x['q_src'] + x['m_src'] + x['l_src']) else ''
    det += (f'<tr><td>{html.escape(x["desc"])}{a}</td><td class=n>{x["qty"]:,.1f}</td><td>{x["unit"]}</td><td class=n>{x["mat"]:,.0f}</td>'
            f'<td class=n>{x["lab"]:,.0f}</td><td class=n>{fmt(x["amt"])}</td></tr>')
page = f"""<!doctype html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>S-2000 HQ BOQ</title><style>
:root{{--bg:#f6f7f9;--fg:#111827;--mut:#6b7280;--card:#fff;--line:#e5e7eb;--acc:#1f3f75;--warn:#b91c1c}}
@media (prefers-color-scheme:dark){{:root{{--bg:#0f141c;--fg:#e5e7eb;--mut:#9ca3af;--card:#171e29;--line:#2a3443;--acc:#8fb3e8;--warn:#f87171}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,"Noto Sans Thai",sans-serif}} main{{max-width:1100px;margin:0 auto;padding:24px 16px}}
h1{{font-size:22px;margin:0 0 4px}} h2{{font-size:17px;margin:28px 0 10px}} p{{margin:4px 0;color:var(--mut)}} a{{color:var(--acc)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px;margin-top:16px}} .card{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px}}
.big{{font-size:26px;font-weight:700}} .tw{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;font-size:14px}} td,th{{border-bottom:1px solid var(--line);padding:6px;text-align:left;vertical-align:top}}
.n{{text-align:right;white-space:nowrap}} tr.c td{{font-weight:700;background:var(--card)}} .a{{color:var(--warn);font-size:12px}} tr.t td{{font-weight:700}}
</style></head><body><main>
<h1>S-2000 Head Office · ประมาณการราคาค่าก่อสร้าง (Phase 4 BOQ)</h1>
<p>ประมาณการเบื้องต้น ±15-20% · {S['date']} · วัสดุ: พาณิชย์จังหวัดสงขลา ส.ค. 2569 · ค่าแรง: ว480 (26 มิ.ย. 2569) · เหล็กโครงสร้างจาก BIM Phase 3 (rev E6)</p>
<div class=grid>
<div class=card><div class=big>{S['total'] / 1e6:,.2f} ล้านบาท</div><p>รวมทั้งสิ้น รวม VAT 7%</p></div>
<div class=card><div class=big>{S['per_m2']:,.0f}</div><p>บาท/ตร.ม. GFA {S['gfa']:,.0f} ตร.ม.</p></div>
<div class=card><div class=big>{direct / 1e6:,.2f} ล้าน</div><p>ค่างานต้นทุน (ก่อน OH&P และ VAT)</p></div>
<div class=card><div class=big><a href="out/S2000_HQ_BOQ.xlsx">Excel ▸</a></div><p>ปร.4 / ปร.5 แก้ราคาได้ สูตรคำนวณใหม่เอง</p></div>
</div>
<h2>สรุปตามหมวด</h2><div class=tw><table><tr><th>หมวด</th><th class=n>บาท</th><th class=n>%</th></tr>{rows}
<tr class=t><td>รวมค่างานต้นทุน</td><td class=n>{fmt(direct)}</td><td></td></tr>{adds}
<tr class=t><td>รวมก่อน VAT</td><td class=n>{fmt(S['before_vat'])}</td><td></td></tr><tr><td>VAT 7%</td><td class=n>{fmt(S['vat'])}</td><td></td></tr>
<tr class=t><td>รวมทั้งสิ้น</td><td class=n>{fmt(S['total'])}</td><td></td></tr></table></div>
<h2>รายการ</h2><div class=tw><table><tr><th>รายการ</th><th class=n>จำนวน</th><th>หน่วย</th><th class=n>วัสดุ/หน่วย</th><th class=n>แรง/หน่วย</th><th class=n>รวม</th></tr>{det}</table></div>
<h2>หมายเหตุ</h2><p>[ASSUMED] = ยังไม่มีแบบหรือแหล่งราคาที่ยืนยันได้ ต้องขอใบเสนอราคา. ไม่รวมหม้อแปลง เฟอร์นิเจอร์ลอยตัว ค่าออกแบบ ค่าขออนุญาต งานในโรงงานเดิม.
ฐานรากและ ค.ส.ล. ปีกคิดจากอัตราส่วน (ยังไม่มีผลเจาะสำรวจดิน). ที่มาทุกรายการอยู่ในไฟล์ Excel.</p>
<p><a href="../structure/">Steel BIM (Phase 3)</a> · <a href="../model/">3D</a></p>
</main></body></html>"""
open(os.path.join(ROOT, 'boq', 'index.html'), 'w').write(page)
print('xlsx', xl, 'html ok')
