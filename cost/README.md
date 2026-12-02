# S-2000 HQ cost budget (INTERNAL, not deployed: cost/ is in .vercelignore)

- `library.json`: 1,382 priced lines from 10 past S-2000 BOQs with their internal cost unit rates (ต้นทุนวัสดุ/หน่วย, ต้นทุนค่าแรง/หน่วย). Rebuild: `python3 cost/tools/extract.py <folder of xlsx>`.
- Project codes: P1 อาคาร 10 อาคารรับรอง, P2 อาคาร 4 ศูนย์บริการ, P3 อาคาร 3 สำนักงานอะไหล่, P4 อาคาร 1 โชว์รูม + 6 ที่จอดรถ (เหล็ก), P5 อาคาร 1 + 6 (ค.ส.ล.), P6 โรงจอดรถ, P7 ทางเชื่อมทางเข้าโครงการ, P8 งานเสาเข็ม, P9 งานเพิ่ม-ลด ประตูหน้าต่าง อาคาร 4, P10 ตลาดพลาซ่าหาดใหญ่ (W-deck).
- `tools/cost_budget.py`: HQ quantities (boq/out/boq.json) x median internal cost of the matching library lines; REMARK column = project codes; "ตลาด" = no equivalent in past jobs (market rate kept). MEP allowances x cost/sell ratio of past electrical (0.905) / plumbing (0.770) sheets. Own building: no OH&P; contingency 5%, VAT 7%.
- Output: `out/S2000_HQ_cost_budget.xlsx` (S-2000 quotation format + sheet คลังต้นทุน with the whole library, filterable).
