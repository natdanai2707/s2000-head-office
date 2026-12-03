"""BOQ in S-2000's own quotation format (template: boq/template/S2000_quotation_template.xlsx, from S-2000 quote SA69-10/304-R6):
ปก (cover) -> ใบเสนอราคา (summary of the sections, contingency, OH&P, discount, VAT, BAHTTEXT) -> one BOQ sheet per main section
(งานเตรียมการ+งานดิน, คสล., เหล็ก, สถาปัตย์, ไฟฟ้า, ประปา) with MATERIAL / LABOUR split and live formulas -> sources sheet.
Reads boq/out/boq.json (boq.py). Writes boq/out/S2000_HQ_BOQ.xlsx."""
import os, json, datetime
from copy import copy
import openpyxl
from openpyxl.styles import Font, Alignment
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
IN = os.environ.get('BOQ_IN', os.path.join(ROOT, 'boq', 'out', 'boq.json')); OUTX = os.environ.get('BOQ_OUT', os.path.join(ROOT, 'boq', 'out', 'S2000_HQ_BOQ.xlsx'))
COST = os.environ.get('BOQ_MODE') == 'cost'          # cost budget (S-2000 internal cost rates), cost/tools/cost_budget.py
D = json.load(open(IN)); L = D['lines']; S = D['summary']
wb = openpyxl.load_workbook(os.path.join(ROOT, 'boq', 'template', 'S2000_quotation_template.xlsx'))
bank = wb['_style']; BANK = {bank.cell(i, 12).value: i for i in range(1, bank.max_row + 1)}
def st(ws, r, src_row, cols=range(1, 12)):
    """copy the template style of row src_row (BOQ sheet) onto row r"""
    for c in cols: ws.cell(r, c)._style = copy(bank.cell(BANK[src_row], c)._style)
    ws.row_dimensions[r].height = 24
NUM = '_-* #,##0.00_-;\\-* #,##0.00_-;_-* "-"??_-;_-@_-'
TITLE = 'อาคารสำนักงานใหญ่ S-2000 Head Office'
OWNER = 'บริษัท เอส-2000 สตีล แฟบริเคท จำกัด'
SITE = 'ถนนสายเอเชีย (ติดโรงงาน S-2000) จ.สงขลา'
JOB = 'S2K-HQ-COST-R0' if COST else 'S2K-HQ-BOQ-R0'; TODAY = datetime.date.today()
# ---------------- cover
cv = wb['ปก']; cv['A8'] = TITLE; cv['A10'] = OWNER; cv['A17'] = SITE
# ---------------- one sheet per main section, cloned from the template BOQ sheet
tpl = wb['BOQคสล.']
SHEETS = {'1': 'BOQ เตรียมการ', '2': 'BOQ คสล.', '3': 'BOQ เหล็ก', '4': 'BOQ สถาปัตย์', '5': 'BOQ ไฟฟ้า', '6': 'BOQ ประปา'}
cats = list(dict.fromkeys(x['cat'] for x in L)); out = []
for cat in cats:
    key = cat.split()[0]; title = ' '.join(cat.split()[1:])
    ws = wb.copy_worksheet(tpl); ws.title = SHEETS[key]
    ws['E1'] = TITLE; ws['E2'] = SITE; ws['E3'] = OWNER; ws['J1'] = JOB; ws['J2'] = 'S-2000 BIM takeoff'; ws['J3'] = None; ws['K3'] = TODAY
    ws['K3'].number_format = 'd mmm yyyy'
    lines = [x for x in L if x['cat'] == cat]; subs = list(dict.fromkeys(x['sub'] for x in lines))
    # summary block
    st(ws, 6, 6); ws['B6'] = 'SUMMARY'; ws['C6'] = 'PROJECT'
    st(ws, 7, 7); ws['B7'] = f'{key}. {title}'
    r = 8; sum_rows = {}
    for i, sb in enumerate(subs):
        st(ws, r, 8); ws.cell(r, 1, sb.split()[0]); ws.cell(r, 3, 1); ws.cell(r, 4, 'L/S'); sum_rows[sb] = r; r += 1
    first_sum, last_sum = 8, r - 1
    st(ws, r, 24); ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=9)
    ws.cell(r, 1, '="Sub Total "&$B$7'); ws.cell(r, 10, f'=SUM(J{first_sum}:J{last_sum})'); sub_total = r; r += 1
    st(ws, r, 25); ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=9)
    ws.cell(r, 1, '="Total "&B7'); ws.cell(r, 10, f'=SUM(J{sub_total}:J{sub_total})'); ws.cell(r, 11, 'ไม่รวม VAT'); total_row = r; r += 1
    st(ws, r, 26); ws.merge_cells(start_row=r, start_column=6, end_row=r, end_column=10); ws.cell(r, 6, f'=BAHTTEXT(J{total_row})'); r += 2
    notes = ['หมายเหตุ', '1. งบประมาณต้นทุน (ราคาต่อหน่วย = ต้นทุน S-2000 จาก BOQ งานเดิม) ระยะออกแบบเบื้องต้น ±15-20% ไม่รวม VAT' if COST else '1. ประมาณการระยะออกแบบเบื้องต้น ความคลาดเคลื่อน ±15-20% ราคาไม่รวม VAT',
             '2. ปริมาณจากโมเดล BIM Phase 3 + SketchUp DAE + ตารางห้อง PRELIM 3; [ASSUMED] = สมมติฐาน ต้องยืนยัน (ที่มาทุกรายการในชีท ที่มาราคา)',
             '3. ช่อง REMARK = รหัสงานเดิมที่ใช้ต้นทุน (รายชื่อในชีท คลังต้นทุน); "ตลาด" = ไม่มีในงานเดิม ใช้ราคาตลาด' if COST else '3. ราคาวัสดุ พาณิชย์จังหวัดสงขลา ส.ค. 2569 / ค่าแรง ว480 กรมบัญชีกลาง / ราคาตลาด 2569 / อัตรา S-2000']
    for t in notes:
        st(ws, r, 28); ws.cell(r, 2, t); r += 1
    r += 1
    # detail
    st(ws, r, 36); ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=11)
    ws.cell(r, 1, 'A'); ws.cell(r, 2, f'หมวด{title}'); head = r; r += 1
    sub_tot = []
    for sb in subs:
        st(ws, r, 37); ws.cell(r, 1, int(sb.split('.')[1].split()[0])); ws.cell(r, 2, ' '.join(sb.split()[1:])); h = r; r += 1
        f0 = r
        for x in (x for x in lines if x['sub'] == sb):
            st(ws, r, 38)
            ws.cell(r, 2, x['desc']); ws.cell(r, 3, x['qty']); ws.cell(r, 4, x['unit'])
            ws.cell(r, 5, x['mat'] or None); ws.cell(r, 6, f'=C{r}*E{r}'); ws.cell(r, 7, x['lab'] or None); ws.cell(r, 8, f'=C{r}*G{r}')
            ws.cell(r, 9, f'=G{r}+E{r}'); ws.cell(r, 10, f'=I{r}*C{r}')
            if COST:
                ws.cell(r, 11, x.get('ref', '')).font = Font(name='Angsana New', size=13, color='C00000' if x.get('ref', '').startswith('ตลาด') else '1F3F75')
            elif '[ASSUMED]' in x['q_src'] + x['m_src'] + x['l_src']:
                ws.cell(r, 11, '[ASSUMED]').font = Font(name='Angsana New', size=14, color='C00000')
            ws.cell(r, 2).alignment = Alignment(wrap_text=True, vertical='center')
            if len(x['desc']) > 70: ws.row_dimensions[r].height = 44
            r += 1
        st(ws, r, 39); ws.cell(r, 9, f'="Total "&B{h}'); ws.cell(r, 10, f'=SUM(J{f0}:J{r - 1})'); sub_tot.append(r)
        sr = sum_rows[sb]; ws.cell(sr, 2, f'=B{h}'); ws.cell(sr, 9, f'=J{r}'); ws.cell(sr, 10, f'=I{sr}*C{sr}'); r += 1
    st(ws, r, 71); ws.cell(r, 9, f'="Total "&B{head}'); ws.cell(r, 10, '=' + '+'.join(f'J{t}' for t in sub_tot)); r += 2
    st(ws, r, 83, range(5, 9)); ws.cell(r, 5, 'ต้นทุนวัสดุ' if COST else 'ราคาขายวัสดุ'); ws.cell(r, 6, f'=SUM(F{head}:F{r - 1})'); ws.cell(r, 7, 'ต้นทุนค่าแรงรวม' if COST else 'ราคาค่าแรงรวม'); ws.cell(r, 8, f'=SUM(H{head}:H{r - 1})')
    ws.print_area = f'A1:K{r}'; ws.page_setup.orientation = 'landscape'; ws.page_setup.paperSize = 9
    ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = '4:5'; ws.freeze_panes = 'A6'
    for c, w in (('E', 15), ('F', 17), ('G', 15), ('H', 17), ('I', 17), ('J', 19)): ws.column_dimensions[c].width = w
    out.append((ws.title, total_row, r))
# logo: re-anchor the template's logo image on every section sheet
from openpyxl.drawing.image import Image as XLImage
import io
logo = tpl._images[0]; data = logo._data()
for name, _, _ in out:
    im = XLImage(io.BytesIO(data)); im.anchor = copy(logo.anchor); im.width, im.height = logo.width, logo.height; wb[name].add_image(im)
del wb['BOQคสล.']; del wb['_style']
# ---------------- quotation (summary)
q = wb['ใบเสนอราคา']
q['D8'] = 'ผู้บริหาร ' + OWNER; q['D9'] = OWNER; q['D10'] = '1 หมู่ 1 ถ.ชุมแสง ต.บ้านพรุ อ.หาดใหญ่ จ.สงขลา 90110'
q['K9'] = JOB; q['K10'] = TODAY; q['K10'].number_format = 'd mmm yyyy'; q['K11'] = None
q['D11'] = '=ปก!A8'; q['D12'] = '=ปก!A17'
q['B13'] = ('งบประมาณต้นทุนค่าก่อสร้าง (ต้นทุน S-2000 จาก BOQ งานเดิม 10 โครงการ, ก่อสร้างเอง ไม่คิดกำไร) แยกตามหมวดงานหลัก' if COST else
            'ประมาณการราคาค่าก่อสร้าง (BOQ เบื้องต้น ระยะออกแบบ ±15-20%) แยกตามหมวดงานหลัก ดังรายการต่อไปนี้')
if COST: q['J8'] = 'งบประมาณต้นทุน'
for i, (name, tr, _) in enumerate(out):
    r = 15 + i
    for c in range(2, 14): q.cell(r, c)._style = copy(q.cell(15, c)._style)
    q.cell(r, 2, i + 1); q.cell(r, 4, f"='{name}'!B7"); q.cell(r, 10, 1); q.cell(r, 11, 'L/S'); q.cell(r, 12, f"='{name}'!J{tr}"); q.cell(r, 13, f'=L{r}')
    q.cell(r, 12).number_format = NUM; q.cell(r, 13).number_format = NUM
r = 15 + len(out)
for c in range(2, 14): q.cell(r, c)._style = copy(q.cell(15, c)._style)
q.cell(r, 2, len(out) + 1); q.cell(r, 4, 'เงินสำรองระยะออกแบบ (Contingency) 5% [ASSUMED]'); q.cell(r, 10, 1); q.cell(r, 11, 'L/S')
q.cell(r, 13, f'=SUM(M15:M{r - 1})*0.05'); q.cell(r, 13).number_format = NUM
q['M23'] = '=SUM(M15:M22)'; q['J24'] = ' ค่าดำเนินการ+กำไร (ก่อสร้างเอง: 0) ' if COST else ' ค่าดำเนินการ+กำไร 10% '; q['M24'] = 0 if COST else '=M23*0.1'; q['M26'] = 0
q['B31'] = 'หมายเหตุ'
q['B32'] = 'ข้อ 1'; q['D32'] = 'ไม่รวม หม้อแปลงไฟฟ้า เฟอร์นิเจอร์ลอยตัว ค่าออกแบบ ค่าธรรมเนียมขออนุญาต'
q['B33'] = 'ข้อ 2'; q['D33'] = 'ฐานรากและ ค.ส.ล. ปีกอาคาร ระบบไฟฟ้า ประปา คิดจากอัตราส่วน (ยังไม่มีแบบ/ผลเจาะสำรวจดิน)'
UA = S.get('usable') or {}; ua = sum(UA.values()) if UA else S['gfa']
sep = S.get('separate') or []
if sep:
    q['B34'] = 'ข้อ 3'; q['D34'] = 'งบแยก ไม่รวมในยอดนี้: ' + '; '.join(f"{x['desc'][:45]} {x['amt']:,.0f} บาท (ไม่รวม VAT)" for x in sep)
q['B35'] = 'ข้อ ' + ('4' if sep else '3')
q['D35'] = f'="พื้นที่ใช้สอยรวม {ua:,.1f} ตร.ม. (ชั้น 1 ภายใน + ใต้ bar, ชั้น 2 bar + core; ไม่รวมโรงจอดรถ) = "&TEXT(M29/{ua:.2f},"#,##0")&" บาท/ตร.ม. รวม VAT"'
q['E36'] = ':   ระยะเวลาในการดำเนินการ ………….วัน'; q['E37'] = ':   ราคาอ้างอิง ส.ค.-พ.ย. 2569'
q['B43'] = '(……………………………………….)'
q.column_dimensions['L'].width = 18; q.column_dimensions['M'].width = 19
q.print_area = 'A1:N47'; q.page_setup.fitToWidth = 1; q.page_setup.fitToHeight = 1; q.sheet_properties.pageSetUpPr.fitToPage = True
cv['A10'].value = OWNER + ' (อาคารใหม่ โรงจอดรถ งานภายนอก)' if False else OWNER
# ---------------- sources sheet (every line: quantity, material and labour source)
src = wb.create_sheet('ที่มาราคา')
hd = ['หมวด', 'รายการ', 'ที่มาปริมาณ', 'ที่มาต้นทุนวัสดุ' if COST else 'ที่มาราคาวัสดุ', 'ที่มาต้นทุนค่าแรง' if COST else 'ที่มาค่าแรง']
for c, h in enumerate(hd, 1):
    x = src.cell(1, c, h); x.font = Font(name='Angsana New', size=16, bold=True)
for i, x in enumerate(L, 2):
    for c, v in enumerate([x['sub'], x['desc'], x['q_src'], x['m_src'], x['l_src']], 1):
        y = src.cell(i, c, v); y.font = Font(name='Angsana New', size=14, color='C00000' if '[ASSUMED]' in str(v) else None); y.alignment = Alignment(wrap_text=True, vertical='top')
for c, w in zip('ABCDE', (26, 60, 40, 50, 40)): src.column_dimensions[c].width = w
if COST and D.get('library'):
    lib = wb.create_sheet('คลังต้นทุน'); H = ['รหัส', 'งาน', 'ชีท', 'รายการ', 'หน่วย', 'ขาย วัสดุ', 'ขาย ค่าแรง', 'ต้นทุน วัสดุ', 'ต้นทุน ค่าแรง']
    for c, h in enumerate(H, 1): lib.cell(1, c, h).font = Font(name='Angsana New', size=16, bold=True)
    for i, x in enumerate(D['library'], 2):
        for c, k in enumerate(['file', 'proj', 'sheet', 'desc', 'unit', 'sell_mat', 'sell_lab', 'cost_mat', 'cost_lab'], 1):
            y = lib.cell(i, c, x.get(k)); y.font = Font(name='Angsana New', size=14)
            if c > 5: y.number_format = '#,##0.00'
    for c, w in zip('ABCDEFGHI', (10, 34, 16, 70, 8, 12, 12, 12, 12)): lib.column_dimensions[c].width = w
    lib.auto_filter.ref = f'A1:I{len(D["library"]) + 1}'
xl = OUTX; wb.save(xl); print('xlsx', xl, wb.sheetnames)
