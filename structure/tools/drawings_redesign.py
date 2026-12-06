# Redesign-light shop drawing sheets, executed inside drawings.py (uses its sheet / note / table helpers and SHEETS list).
# S-901.. build-up plate nesting on 5x20 ft plates, S-911 build-up shop splice locations + typical CJP splice, S-921 cellular cutting (KF).
RFD = json.load(open(os.path.join(ROOT, 'structure', 'out', 'redesign_fab.json')))
TF = RFD['totals']

# ----------------------------------------------------------------------------- S-901..: nesting
plates = [(t, i, p) for t, v in RFD['nesting'].items() for i, p in enumerate(v['plates'])]
PER = 15; sc = 1 / 50
for si in range(0, len(plates), PER):
    no = f'S-9{si // PER + 1:02d}'
    fig, bg = sheet(no, f'BUILD-UP PLATE NESTING {si // PER + 1}/{math.ceil(len(plates) / PER)} (STOCK 5x20 FT 1524x6096)', '1:50')
    for k, (t, i, p) in enumerate(plates[si:si + PER]):
        col, row = k % 3, k // 3
        x0 = 18 + col * 132; y0 = 268 - row * 39.5 - p['sw'] * sc
        bg.add_patch(Rectangle((x0, y0), p['sl'] * sc, p['sw'] * sc, fill=False, lw=0.6))
        bg.text(x0, y0 + p['sw'] * sc + 1.2, f"PL{t} · plate {i + 1} · {p['stock']} {p['sw']}x{p['sl']}", fontsize=5.2, weight='bold')
        yy = y0 + p['sw'] * sc - 5 * sc
        for ln in p['lanes']:
            yy -= ln['w'] * sc; xx = x0 + 10 * sc
            for lab, l in ln['pieces']:
                fc = '#bfdbfe' if '-W' in lab else '#fde68a'
                bg.add_patch(Rectangle((xx, yy), l * sc, ln['w'] * sc, fc=fc, ec='k', lw=0.25))
                if ln['w'] * sc > 1.6: bg.text(xx + l * sc / 2, yy + ln['w'] * sc / 2, f'{lab} {l:.0f}', fontsize=3.2 if ln['w'] * sc > 2.4 else 2.4, ha='center', va='center')
                xx += (l + 4) * sc
            yy -= 4 * sc
        used = sum(l * ln['w'] for ln in p['lanes'] for _, l in ln['pieces'])
        bg.text(x0 + p['sl'] * sc, y0 - 2.6, f'use {100 * used / (p["sw"] * p["sl"]):.0f} %', fontsize=4.2, ha='right')
    if si == 0:
        rows = [[f'PL{t}', v['count']['5x20 ft'], v['count']['5x10 ft'], v['count']['4x8 ft'], f"{v['net_kg']:.0f}", f"{v['gross_kg']:.0f}", f"{v['yield_pct']:.0f} %"] for t, v in RFD['nesting'].items()]
        rows.append(['TOTAL', TF['plates']['5x20 ft'], TF['plates']['5x10 ft'], TF['plates']['4x8 ft'], f"{TF['plate_net_kg']:.0f}", f"{TF['plate_gross_kg']:.0f}", f"{100 * TF['plate_net_kg'] / TF['plate_gross_kg']:.0f} %"])
        NEST_TABLE = rows
    if si + PER >= len(plates):
        table(bg, 150, 75, ['Plate', '5x20', '5x10', '4x8', 'Net kg', 'Buy kg', 'Yield'], NEST_TABLE, [20, 12, 12, 12, 18, 18, 14], fs=4.8)
    note(bg, 20, 32, ['Yellow = flange strips (T top, B bottom), blue = web strips. Label: part-strip segment length mm. Lanes run along the 6096 length, kerf 4 mm, edge trim 10 mm.',
                      'Strips longer than 6076 are butt spliced (S-911). Remnants: cut connection plates of the same thickness from them. [ASSUMED] stock 1524x6096 SS400, no 6x20 ft.'], fs=4.6)

# ----------------------------------------------------------------------------- S-911: splices
fig, bg = sheet('S-911', 'BUILD-UP MEMBERS: SHOP CJP SPLICE LOCATIONS, TYPICAL SPLICE', '1:100 / 1:10')
sp = [d for d in RFD['parts'] if d['splice_flange'] or d['splice_web']]
sc = 1 / 100; y = 272
bg.text(20, 278, 'SPLICE MAP (each bar = one part, end A at left; yellow tick = flange CJP both flanges, blue tick = web CJP, 300 stagger)', fontsize=6.5, weight='bold')
for d in sp:
    L = d['L'] * sc
    bg.add_patch(Rectangle((48, y - 1.2), L, 2.4, fc='#e5e7eb', ec='k', lw=0.3))
    bg.text(20, y, f"{d['part']} x{d['qty']}", fontsize=4.8, va='center'); bg.text(49 + L + 1, y, f"{d['profile']}  L {d['L']:.0f}", fontsize=4.4, va='center')
    for x in d['splice_flange']: bg.plot([48 + x * sc] * 2, [y - 2.2, y + 2.2], color='#ca8a04', lw=1.0); bg.text(48 + x * sc, y + 2.4, f'{x:.0f}', fontsize=3.4, ha='center', color='#a16207')
    for x in d['splice_web']: bg.plot([48 + x * sc] * 2, [y - 1.6, y + 1.6], color='#2563eb', lw=1.0); bg.text(48 + x * sc, y - 3.8, f'{x:.0f}', fontsize=3.4, ha='center', color='#1d4ed8')
    y -= 9
# typical CJP splice detail (1:10) for the deepest spliced profile
d0 = max(sp, key=lambda d: d['H']) if sp else None
if d0:
    s10 = 1 / 10 * 1.0; x0, yb = 250, 60
    Hh, B, tf, tw = d0['H'] * s10, d0['B'] * s10, d0['tf'] * s10, d0['tw'] * s10
    bg.text(x0, yb + Hh + 14, f"TYPICAL SHOP SPLICE {d0['profile']} (elevation 1:10)", fontsize=6.5, weight='bold')
    bg.add_patch(Rectangle((x0, yb), 120, Hh, fill=False, lw=0.5))
    for yy in (yb, yb + Hh - max(tf, 0.8)): bg.add_patch(Rectangle((x0, yy), 120, max(tf, 0.8), color='#9ca3af'))
    xf, xw = x0 + 45, x0 + 75
    for yy in (yb, yb + Hh): bg.plot([xf, xf], [yy - 2, yy + 2], color='#ca8a04', lw=2.0); bg.text(xf, yb + Hh + 3, 'flange CJP (top + bottom)', fontsize=4.8, ha='center', color='#a16207')
    bg.text(xw + 2, yb + Hh / 2, 'web CJP', fontsize=4.8, color='#1d4ed8')
    bg.plot([xw, xw], [yb + tf + 3, yb + Hh - tf - 3], color='#2563eb', lw=1.4)
    for yy in (yb + tf, yb + Hh - tf - 3): bg.add_patch(Rectangle((xw - 1.5, yy), 3, 3, fill=False, lw=0.3))
    bg.annotate('', (xf, yb - 4), (xw, yb - 4), arrowprops=dict(arrowstyle='<|-|>', lw=0.35, mutation_scale=4)); bg.text((xf + xw) / 2, yb - 3.4, '300', fontsize=5, ha='center')
    note(bg, x0, yb - 8, ['Flange: CJP single-V 60 deg, backing removed, UT 100 % (AWS D1.1 cl. 6).', 'Web: CJP, 300 mm from the flange splice; weld access hole R30 (AISC J1.6).',
                          'Splice >= 300 mm from any connection plate / stiffener; grind flush where visible.', f"Shop splices total: {TF['shop_splices_flange']} flange, {TF['shop_splices_web']} web; BU fillet welds {TF['bu_fillet_m']:.0f} m (4 runs, a = 4 mm)."], fs=4.8)

# ----------------------------------------------------------------------------- S-921: cellular
for name, c in RFD['cellular'].items():
    fig, bg = sheet('S-921', f"CELLULAR BEAM {c['members'][0].upper()[:2]}: CUTTING AND ASSEMBLY ({c['parent']} -> h {c['h']:.0f})", '1:5')
    s5 = 1 / 5; H0, h, d0, p, ht, r = c['parent_H'], c['h'], c['d0'], c['pitch'], c['ht'], c['d0'] / 2
    seg = 3 * p
    def yu(x):          # upper tee web edge, depth from the top flange face; opening centres at 0, p, 2p ...
        xm = x % p - p / 2                 # opening centres at p/2, 3p/2 ...: the drawn segment starts and ends at a post centre
        return h / 2 - math.sqrt(max(r * r - xm * xm, 0)) if abs(xm) < r else h / 2
    xs = np.linspace(0, seg, 600)
    # parent with the 2 cuts
    x0, y0 = 30, 190
    bg.text(x0, y0 + H0 * s5 + 8, f"1  PARENT {c['parent']}: TWO CNC CUTS (thermal, kerf <= 3)", fontsize=6.5, weight='bold')
    bg.add_patch(Rectangle((x0, y0), seg * s5, H0 * s5, fill=False, lw=0.6))
    bg.plot([x0, x0 + seg * s5], [y0 + c['tf'] * s5] * 2, 'k-', lw=0.3); bg.plot([x0, x0 + seg * s5], [y0 + (H0 - c['tf']) * s5] * 2, 'k-', lw=0.3)
    bg.plot(x0 + xs * s5, y0 + (H0 - np.array([yu(x) for x in xs])) * s5, color='#dc2626', lw=0.8, label='cut 1')
    bg.plot(x0 + xs * s5, y0 + np.array([yu(x - p / 2) for x in xs]) * s5, color='#2563eb', lw=0.8)
    bg.text(x0 + seg * s5 + 3, y0 + H0 * s5 * 0.7, 'cut 1 (red): upper tee\ncut 2 (blue): lower tee,\nshifted p/2\nscrap between cuts\nmin ' + f"{c['scrap_min']:.1f} mm", fontsize=4.8, va='center')
    # assembled beam
    x0, y0 = 30, 75
    bg.text(x0, y0 + h * s5 + 8, f"2  ASSEMBLED: lower tee shifted p/2 and moved down, posts CJP at mid-depth, h {h:.0f}", fontsize=6.5, weight='bold')
    bg.add_patch(Rectangle((x0, y0), seg * s5, h * s5, fill=False, lw=0.6))
    for yy in (c['tf'], h - c['tf']): bg.plot([x0, x0 + seg * s5], [y0 + yy * s5] * 2, 'k-', lw=0.3)
    for k in range(3):
        bg.add_patch(Circle((x0 + (k + 0.5) * p * s5, y0 + h / 2 * s5), r * s5, fill=False, lw=0.6, clip_on=False))
    for k in range(4): bg.plot([x0 + max(0, (k - 0.5) * p + r) * s5, x0 + min(seg, (k + 0.5) * p - r) * s5], [y0 + h / 2 * s5] * 2, color='#16a34a', lw=1.2)
    bg.annotate('', (x0, y0 - 5), (x0 + p * s5, y0 - 5), arrowprops=dict(arrowstyle='<|-|>', lw=0.35, mutation_scale=4)); bg.text(x0 + p * s5 / 2, y0 - 4.4, f'pitch {p:.1f}', fontsize=5, ha='center')
    bg.annotate('', (x0 + 1.5 * p * s5 - r * s5, y0 + h / 2 * s5 - r * s5 - 3), (x0 + 1.5 * p * s5 + r * s5, y0 + h / 2 * s5 - r * s5 - 3), arrowprops=dict(arrowstyle='<|-|>', lw=0.35, mutation_scale=4))
    bg.text(x0 + 1.5 * p * s5, y0 + h / 2 * s5 - r * s5 - 2.4, f'd0 {d0:.0f}', fontsize=5, ha='center')
    bg.text(x0 + seg * s5 + 3, y0 + h * s5 / 2, f"green = post CJP weld\npost width {c['post']:.1f}\ntee depth {ht:.0f}", fontsize=4.8, va='center')
    # sections
    for k, (Hs, lab, xx) in enumerate(((H0, 'PARENT', 300), (h, 'CELLULAR (at post)', 345))):
        yy = 190 if k == 0 else 150
        bg.text(xx - 5, yy + Hs * s5 + 4, lab, fontsize=5.5, weight='bold')
        bg.add_patch(Rectangle((xx - c['B'] / 2 * s5, yy), c['B'] * s5, c['tf'] * s5, color='k')); bg.add_patch(Rectangle((xx - c['B'] / 2 * s5, yy + (Hs - c['tf']) * s5), c['B'] * s5, c['tf'] * s5, color='k'))
        bg.add_patch(Rectangle((xx - c['tw'] / 2 * s5, yy), c['tw'] * s5, Hs * s5, color='k'))
        bg.text(xx + c['B'] / 2 * s5 + 2, yy + Hs * s5 / 2, f"{Hs:.0f}", fontsize=5, va='center')
    rows = [['Section', name.split(':', 1)[1]], ['Members', ', '.join(c['members']) + f" (qty {c['qty']})"], ['Length', f"{c['L']:.0f}"], ['Openings / beam', f"{c['n_open']} x d0 {d0:.0f} @ {p:.1f}"],
            ['1st / last centre from end', f"{c['x1']:.0f} (>= 1.5 d0 = {1.5 * d0:.0f})"], ['End half-cells', 'infill PL5, CJP (solid web at the supports)'], ['Cut / weld per beam', f"{c['cut_m']:.1f} m / {c['weld_m']:.1f} m"],
            ['Checks', 'AISC DG31 / SCI P355: tee C+Vierendeel, web post shear, bending, buckling (calc sheet)']]
    table(bg, 255, 125, ['Item', 'Value'], rows, [42, 108], fs=4.8)
    note(bg, 255, 78, ['Cut sequence: 1) cut 1, 2) cut 2 on the same CNC program offset p/2, 3) separate tees, remove scrap,',
                       '4) shift lower tee p/2, align on a jig at h, tack, 5) CJP posts both sides, 6) trim ends at a post centre,', '7) infill end half-cells, 8) camber none (span 5.9 m), straighten to L/1000.'], fs=4.8, title='FABRICATION')
    break
