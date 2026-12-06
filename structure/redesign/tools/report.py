"""STOP sheet: comparison table (PNG via Chrome, Thai text) + 3D baseline vs lightest scheme (matplotlib) + markdown.
Reads out/opt_results.json and out/schemes.json -> out/STOP_COMPARE.png, out/STOP_3D.png, out/STOP_COMPARE.md"""
import os, sys, json, html
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
import xsec as X
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'out')
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
RES = json.load(open(os.path.join(OUT, 'opt_results.json'))); SCH = json.load(open(os.path.join(OUT, 'schemes.json')))
M = json.load(open(os.path.join(ROOT, 'structure', 'redesign', 'out', 'members_baseline.json')))['members']   # baseline geometry (no XC)
G = RES['groups']; B = RES['baseline']
CAT = {'1 คาน 2F (FJ, annex)': ['FJ', 'AB', 'AE', 'HG'], '2 chord บน/ล่าง bar (ring)': ['RING'], '3 เสา': ['C12', 'C3', 'C4', 'EC', 'CP', 'CP-R'],
       '4 truss bar (post, diagonal, door-head, brace)': ['V-F', 'PM-B', 'PS-B', 'DG-F', 'DG-B', 'PV', 'IC', 'PB', 'DB', 'EV', 'AD', 'AP'],
       '5 คานหลังคา bar': ['RJ', 'RB'], '6 หลังคาโถงกลาง + girder G1': ['G1', 'B4', 'EB', 'RF-P', 'RF-S', 'KN', 'SB', 'XR', 'XW'],
       '7 โรงจอดรถ': ['KC', 'KF', 'KK'], '8 บันไดวน': ['SO', 'SI'], '9 บันไดหลัก': ['MS', 'MP']}
OPTN = dict(A='A รีดร้อน', B='B castellated', C='C cellular', D='D โครงถัก', E='E build-up')
def nm(p):
    if p.startswith('BU:'): return 'BU ' + p[3:]
    if p.startswith('CAS:'): return 'CAS ' + p.split(':')[1] + ' (x1.5)'
    if p.startswith('CEL:'): _, q, k, a, b = p.split(':'); return f'CEL {q} h{k}H d0 {a}h'
    if p.startswith('TJ:'): _, h, c, w = p.split(':'); return f'TJ h{h} {c} / {w}'
    return p

def cat_rows():
    rows = []
    for cat, gs in CAT.items():
        gs = [g for g in gs if g in G or g in B]
        base_kg = sum(B[g]['kg'] for g in gs)
        for k in 'ABCDE':
            kg = 0; u = 0; d = 0; cut = weld = 0; used = []; fb = []; na = None
            for g in gs:
                o = G.get(g, {}).get(k, {})
                if o.get('profile'): kg += o['kg']; u = max(u, o['u']); d = max(d, o['d']); cut += o['fab'][0]; weld += o['fab'][1]; used.append(f'{g}: {nm(o["profile"])}')
                else:
                    a = G.get(g, {}).get('A', {}) if G.get(g, {}).get('A', {}).get('profile') else dict(B[g], fab=[0, 0])
                    kg += a['kg']; u = max(u, a['u']); d = max(d, a['d']); fb.append(g)
                    if o.get('na') and na is None and g == gs[0]: na = o['na']
            if not used: rows.append(dict(cat=cat, opt=k, na=na or 'ไม่มีหน้าตัดที่ผ่าน / ไม่เกี่ยวข้อง', base=base_kg)); continue
            vib = None
            if 'FJ' in gs and G.get('FJ', {}).get(k, {}).get('vib'): vib = G['FJ'][k]['vib']
            rows.append(dict(cat=cat, opt=k, sec='; '.join(used), fb=fb, kg=kg, base=base_kg, u=u, d=d, cut=cut, weld=weld, vib=vib))
    return rows

def table_html(rows):
    tot_b = SCH['light']['kg_groups_base']; L = SCH['light']; Ez = SCH['rolled']
    css = """body{font-family:'Noto Sans Thai','Sarabun',sans-serif;margin:18px;color:#111;background:#fff;font-size:12px}
    h1{font-size:19px;margin:0 0 4px} .sub{color:#555;margin:0 0 10px} table{border-collapse:collapse;width:100%}
    th,td{border:1px solid #c9c9c9;padding:3px 5px;vertical-align:top} th{background:#1f2a37;color:#fff;font-weight:600;text-align:left}
    td.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap} tr.cat td{background:#eef2f6;font-weight:700}
    .best{background:#fff3c4} .na{color:#888} .sec{font-size:10.5px;color:#333;max-width:520px} .pos{color:#0a7a2f;font-weight:600} .neg{color:#b42318}
    .kpi{display:flex;gap:14px;margin:8px 0 12px} .k{border:1px solid #ccc;border-radius:6px;padding:8px 12px} .k b{font-size:18px;display:block}"""
    h = [f'<html><head><meta charset="utf-8"><style>{css}</style></head><body>',
         '<h1>S-2000 HQ โครงเหล็ก redesign-light: เทียบทางเลือก A ถึง E (STOP)</h1>',
         '<p class="sub">น้ำหนักชิ้นส่วนหลัก (ไม่รวมเพลทต่อ bolt และแป C ที่ไม่เปลี่ยน) · u = utilisation สูงสุด (เกณฑ์ 0.90) · defl = อัตราส่วนต่อเกณฑ์ (≤ 1.00) · '
         'งานตัด/เชื่อม = เมตรที่เพิ่มจากเหล็กรีด · ทางเลือกที่ไม่มีผลในกลุ่มย่อยใช้ A แทน (+A)</p>',
         '<div class="kpi">',
         f'<div class="k">baseline rev F<b>{tot_b:,.0f} kg</b></div>',
         f'<div class="k">scheme เบาสุด<b>{L["kg_groups"]:,.0f} kg</b><span class="pos">−{tot_b - L["kg_groups"]:,.0f} kg ({(tot_b - L["kg_groups"]) / tot_b * 100:.1f} %)</span></div>',
         f'<div class="k">scheme รีดร้อนล้วน (ผลิตง่าย)<b>{Ez["kg_groups"]:,.0f} kg</b><span class="pos">−{tot_b - Ez["kg_groups"]:,.0f} kg ({(tot_b - Ez["kg_groups"]) / tot_b * 100:.1f} %)</span></div>',
         f'<div class="k">พื้น 2F สั่น (scheme เบาสุด)<b>{L["vib"]["ap_g"] * 100:.2f} %g</b>fn {L["vib"]["fn"]} Hz · เกณฑ์ 0.50 %g</div></div>',
         '<table><tr><th>กลุ่ม</th><th>ทาง เลือก</th><th>หน้าตัด</th><th>kg</th><th>เทียบ base</th><th>u max</th><th>defl</th><th>vibration</th><th>ตัด m</th><th>เชื่อม m</th></tr>']
    cur = None
    for r in rows:
        if r['cat'] != cur:
            cur = r['cat']; h.append(f'<tr class="cat"><td colspan="10">{html.escape(cur)} · baseline {r["base"]:,.0f} kg</td></tr>')
        if 'na' in r:
            h.append(f'<tr><td></td><td>{OPTN[r["opt"]]}</td><td class="na" colspan="8">{html.escape(r["na"])}</td></tr>'); continue
        best = min((x for x in rows if x['cat'] == cur and 'kg' in x), key=lambda x: x['kg'])
        dk = r['kg'] - r['base']; cls = ' class="best"' if r is best else ''
        vib = f'{r["vib"]["ap_g"] * 100:.2f} %g · {r["vib"]["fn"]} Hz' if r.get('vib') else ''
        fb = f' <span class="na">(+A: {", ".join(r["fb"])})</span>' if r['fb'] else ''
        h.append(f'<tr{cls}><td></td><td>{OPTN[r["opt"]]}</td><td class="sec">{html.escape(r["sec"])}{fb}</td><td class="n">{r["kg"]:,.0f}</td>'
                 f'<td class="n {"pos" if dk < 0 else "neg" if dk > 0 else ""}">{dk:+,.0f} ({dk / r["base"] * 100:+.0f} %)</td><td class="n">{r["u"]:.2f}</td><td class="n">{r["d"]:.2f}</td>'
                 f'<td class="n">{vib}</td><td class="n">{r["cut"]:,.0f}</td><td class="n">{r["weld"]:,.0f}</td></tr>')
    h.append('</table>')
    h.append('<p class="sub" style="margin-top:8px">[ASSUMED] SS400 Fy 245 MPa · โหลดตาม structure/ASSUMPTIONS.md · deflection L/360 live, L/240 total, cantilever 2L · '
             'vibration AISC DG11 β 0.03, Po 0.29 kN, ≤ 0.5 %g · castellated/cellular ตาม DG31/SCI P355 แบบย่อ (ช่องแรกห่างจุดรองรับ 1.5 d0) · '
             'build-up จาก plate 5x20 ft ต่อชนทุก 6.0 ม. · หน้าตัดรีดร้อน SYS/มอก. ที่มีขายในไทย</p>'
             '<p class="sub"><b>นอกตาราง:</b> บันไดวน ลูกขั้น ST PL8 → PL6 (u 0.04) ลดได้อีก 298 kg (ยังไม่รวมในตัวเลขด้านบน) · คาน 2F ทุกทางเลือกคิดในริง build-up ลึก 350 (ช่องใน web 312 มม.) ถ้าริงยังเป็น H-294 คาน FJ ใช้ได้ไม่เกินลึก 250 · '
             '<b>ปัญหาเดิมใน baseline:</b> ปลาย bracket annex (AD/AB) แอ่น 19.3 มม. เกิน 16.7 มม. (bar racking) ทั้ง baseline และ redesign ต้องแก้ตอนทำ BIM '
             '(เช่น ต่อ AB แบบ moment หรือเพิ่ม bracing ในระนาบหน้าตัด bar)</p></body></html>')
    return '\n'.join(h)

def shot(htmlfile, png, width=1500):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = b.new_page(viewport=dict(width=width, height=800), device_scale_factor=2)
        pg.goto('file://' + os.path.abspath(htmlfile)); pg.wait_for_timeout(500)
        pg.screenshot(path=png, full_page=True); b.close()

def dgroup_of(m):
    return m.get('dgroup')

def plot3d(png):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Line3DCollection
    ch = SCH['light']['choice']
    col = dict(R='#5b7896', BU='#e8871e', CAS='#2a9d55', CEL='#2a9d55', TJ='#8e44ad', PL='#999999')
    fig = plt.figure(figsize=(16, 7.2), dpi=130)
    tb = SCH['light']['kg_groups_base']; tl = SCH['light']['kg_groups']
    for i, (title, use) in enumerate(((f'Baseline rev F  {tb:,.0f} kg', False), (f'Lightest scheme  {tl:,.0f} kg  (-{(tb - tl) / tb * 100:.1f} %)', True))):
        ax = fig.add_subplot(1, 2, i + 1, projection='3d'); segs = []; cs = []; lw = []
        for m in M:
            if m.get('nonstructural') or m['role'] in ('deck',) or m['group'] == 'SS' and m['L'] < 0.6: continue
            g = m.get('dgroup'); p = m['profile']
            if use and g in ch: p = ch[g]['profile']
            try: s = X.xsec(p)
            except Exception: s = dict(kind='PL', H=10, kgm=10)
            k = s.get('kind', 'R') if not p.startswith('PL') else 'PL'
            if use is False: k = 'R' if k != 'PL' else 'PL'
            segs.append([m['a'], m['b']]); cs.append(col[k]); lw.append(0.4 + s['kgm'] / 18)
        ax.add_collection3d(Line3DCollection(segs, colors=cs, linewidths=lw))
        ax.set_xlim(-7, 31); ax.set_ylim(-4, 34); ax.set_zlim(0, 10); ax.set_box_aspect((38, 38, 10), zoom=1.35)
        ax.view_init(elev=24, azim=-58); ax.set_axis_off(); ax.set_title(title, fontsize=13)
    from matplotlib.lines import Line2D
    fig.legend([Line2D([0], [0], color=c, lw=4) for c in ('#5b7896', '#e8871e', '#2a9d55', '#8e44ad')],
               ['rolled (A)', 'build-up plate girder (E)', 'castellated / cellular (B/C)', 'truss joist (D)'], loc='lower center', ncol=4, fontsize=11, frameon=False)
    fig.text(0.5, 0.94, 'line width ~ kg/m', ha='center', fontsize=9, color='#555')
    plt.tight_layout(rect=(0, 0.05, 1, 0.96)); fig.savefig(png); plt.close(fig)

def detail_md():
    L = ['| กลุ่มย่อย | baseline | ' + ' | '.join(OPTN[k] for k in 'ABCDE') + ' | เบาสุด | รีดร้อนล้วน |', '|' + '---|' * 9]
    for cat, gs in CAT.items():
        for g in gs:
            if g not in G: continue
            cells = []
            for k in 'ABCDE':
                o = G[g].get(k, {})
                cells.append(f'{nm(o["profile"])} {o["kg"]:,.0f} kg u {o["u"]:.2f}' if o.get('profile') else ('-' if o.get('na') else 'ไม่ผ่าน'))
            l = SCH['light']['choice'][g]; e = SCH['rolled']['choice'][g]
            L.append(f'| {g} | {nm(B[g]["profile"])} {B[g]["kg"]:,.0f} kg | ' + ' | '.join(cells) + f' | {l["opt"]} {nm(l["profile"])} | {e["opt"]} {nm(e["profile"])} |')
    return '\n'.join(L)

if __name__ == '__main__':
    rows = cat_rows()
    hf = os.path.join(OUT, 'STOP_COMPARE.html'); open(hf, 'w').write(table_html(rows))
    shot(hf, os.path.join(OUT, 'STOP_COMPARE.png'))
    plot3d(os.path.join(OUT, 'STOP_3D.png'))
    open(os.path.join(OUT, 'STOP_DETAIL.md'), 'w').write(detail_md())
    print('ok')
