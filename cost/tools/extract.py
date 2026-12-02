"""Extract S-2000's internal cost unit rates from past BOQ workbooks -> cost/library.json.
Usage: python3 cost/tools/extract.py <folder with .xlsx>. Every item row (description, qty, unit) under a header that has
"ต้นทุนวัสดุ /หน่วย" and "ต้นทุนค่าแรง/หน่วย" (first occurrence per row) is kept with its sell rates (E, G) and cost rates."""
import sys, glob, os, re, json, openpyxl
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
rows = []
for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.xlsx'))):
    wb = openpyxl.load_workbook(f, data_only=True)
    proj = str((wb['ปก']['A8'].value if 'ปก' in wb.sheetnames else None) or os.path.basename(f)).strip()
    for ws in wb.worksheets:
        if ws.title in ('ปก', 'ใบเสนอราคา') or ws.title.startswith('แบบ'): continue
        mc = lc = None; sub = None
        for r in range(1, ws.max_row + 1):
            v = {c: ws.cell(r, c).value for c in range(1, min(ws.max_column, 40) + 1)}
            hm = hl = None
            for c, s in sorted(v.items()):
                if isinstance(s, str):
                    t = re.sub(r'\s+', '', s)
                    if t.startswith('ต้นทุนวัสดุ/หน่วย') and hm is None: hm = c
                    if t.startswith('ต้นทุนค่าแรง/หน่วย') and hl is None: hl = c
            mc = hm or mc; lc = hl or lc
            b, q, u = v.get(2), v.get(3), v.get(4)
            if isinstance(b, str) and not isinstance(q, (int, float)) and v.get(1) is not None: sub = b
            if mc and isinstance(b, str) and isinstance(q, (int, float)) and isinstance(u, str):
                num = lambda z: z if isinstance(z, (int, float)) else None
                rows.append(dict(file=os.path.basename(f)[:8], proj=proj, sheet=ws.title, row=r, sub=sub, desc=re.sub(r'\s+', ' ', b).strip(), qty=q, unit=u.strip(),
                                 sell_mat=num(v.get(5)), sell_lab=num(v.get(7)), cost_mat=num(v.get(mc)), cost_lab=num(v.get(lc)) if lc else None))
json.dump(rows, open(os.path.join(ROOT, 'cost', 'library.json'), 'w'), ensure_ascii=False, default=str); print(len(rows), 'lines')
