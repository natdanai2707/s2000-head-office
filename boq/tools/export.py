"""Write boq/out/S2000_HQ_BOQ.xlsx (S-2000 quotation format, xlsx_s2k.py) and boq/index.html."""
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
import runpy; runpy.run_path(os.path.join(os.path.dirname(__file__), 'xlsx_s2k.py'))           # Excel in S-2000's quotation format
xl = os.path.join(ROOT, 'boq', 'out', 'S2000_HQ_BOQ.xlsx')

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
<div class=card><div class=big>{direct / 1e6:,.2f} ล้าน</div><p>ค่างาน 6 หมวด (ก่อนเงินสำรอง OH&P VAT)</p></div>
<div class=card><div class=big><a href="out/S2000_HQ_BOQ.xlsx">Excel ▸</a></div><p>รูปแบบใบเสนอราคา S-2000 แยก 6 หมวด แก้ราคาได้ สูตรคำนวณใหม่เอง</p></div>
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
