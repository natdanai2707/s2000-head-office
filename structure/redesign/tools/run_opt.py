"""Search options A-E for every design group (others at baseline), then the combined scheme. -> out/opt_results.json"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opt as O
import xsec as X
S = X.S
LIB = S.LIB
H_ = lambda hmax, bmax=1e9, hmin=0: X.rolled(('H-',), hmax, bmax, hmin)
RHS_ = lambda hmax, bmax=1e9, hmin=0: X.rolled(('RHS-',), hmax, bmax, hmin)
PIPE_ = lambda hmax: X.rolled(('PIPE-',), hmax)
ANG = [k for k in LIB if k.startswith('L-')]

def ring_clear(name):
    s = X.xsec(name); return s['H'] - 2 * s['tf'] - 20

# group -> option -> candidate names (None = not applicable, with reason)
NA = lambda why: ('NA', why)
def spec(fj_hmax):
    sp = {
     'RING': dict(A=H_(400, 300), B=X.cas_names(400), C=X.cel_names(400), D=NA('Surf: top/bottom chord ของ bar ต้องเป็น beam'),
                  E=X.bu_names(300, 400, (150, 175, 200, 250, 300), tws=(4.5, 6, 8), tfs=(8, 9, 10, 12, 16))),
     'FJ': dict(A=H_(fj_hmax), B=X.cas_names(fj_hmax), C=X.cel_names(fj_hmax), D=X.tj_names(fj_hmax, 200),
                E=X.bu_names(150, fj_hmax, (100, 125, 150, 175), tws=(4.5, 6), tfs=(6, 8, 9, 10, 12), hstep=25)),
     'V-F': dict(A=H_(300, 300) + RHS_(300, 300), B=NA('สมาชิกรับแรงตามแกน'), C=NA('สมาชิกรับแรงตามแกน'), D=NA('เป็น truss อยู่แล้ว (แนวทแยงตาม DAE)'),
                 E=X.bu_names(150, 300, (150, 175, 200, 250), tws=(4.5, 6), tfs=(6, 8, 9, 10, 12), hstep=25)),
     'DG-F': dict(A=H_(200, 200) + RHS_(200, 200), E=X.bu_names(125, 200, (125, 150, 175, 200), tws=(4.5, 6), tfs=(6, 8, 9, 10, 12), hstep=25)),
     'PM-B': dict(A=H_(250, 250) + RHS_(250, 250), E=X.bu_names(125, 250, (125, 150, 175, 200), tws=(4.5, 6), tfs=(6, 8, 9, 10, 12), hstep=25)),
     'PS-B': dict(A=H_(250, 250) + RHS_(250, 250), E=X.bu_names(100, 250, (100, 125, 150), tws=(4.5, 6), tfs=(6, 8, 9), hstep=25)),
     'DG-B': dict(A=H_(250, 250) + RHS_(250, 250), E=X.bu_names(100, 250, (100, 125, 150), tws=(4.5, 6), tfs=(6, 8, 9), hstep=25)),
     'PV': dict(A=H_(200, 200) + RHS_(200, 200), E=X.bu_names(100, 200, (100, 125, 150), tws=(4.5, 6), tfs=(6, 8, 9), hstep=25)),
     'IC': dict(A=H_(200, 200) + RHS_(200, 200), E=X.bu_names(100, 200, (100, 125, 150), tws=(4.5, 6), tfs=(6, 8, 9), hstep=25)),
     'PB': dict(A=H_(150) + RHS_(150)), 'DB': dict(A=H_(150) + RHS_(150)),
     'EV': dict(A=ANG), 'RB': dict(A=ANG), 'AD': dict(A=ANG + RHS_(150)), 'AP': dict(A=RHS_(150)),
     'AB': dict(A=H_(fj_hmax), B=X.cas_names(fj_hmax), C=X.cel_names(fj_hmax), E=X.bu_names(100, fj_hmax, (75, 100, 125), tws=(4.5,), tfs=(6, 8, 9), hstep=25)),
     'AE': dict(A=H_(300), B=X.cas_names(300), C=X.cel_names(300), E=X.bu_names(100, 300, (75, 100, 125), tws=(4.5,), tfs=(6, 8, 9), hstep=25)),
     'RJ': dict(A=H_(100), E=X.bu_names(100, 100, (75, 100), tws=(4.5,), tfs=(6, 8), hstep=25), B=NA('ความลึกถูกล็อก 100 มม. (rev E6)'), C=NA('ความลึกถูกล็อก 100 มม.'), D=NA('ความลึกถูกล็อก 100 มม.')),
     'HG': dict(A=RHS_(150)),
     'C12': dict(A=H_(300, 300) + RHS_(300, 300), E=X.bu_names(125, 300, (125, 150, 200), tws=(4.5, 6), tfs=(6, 8, 9, 10), hstep=25), B=NA('เสารับแรงอัด'), C=NA('เสารับแรงอัด'), D=NA('เสาสั้น 2.6 ม. ไม่คุ้มทำโครงถัก')),
     'C3': dict(A=H_(300, 300) + RHS_(300, 300), E=X.bu_names(100, 300, (100, 125, 150), tws=(4.5,), tfs=(6, 8), hstep=25)),
     'C4': dict(A=H_(200, 150) + RHS_(200, 150), E=X.bu_names(100, 200, (100, 125, 150), tws=(4.5,), tfs=(6, 8, 9), hstep=25)),
     'EC': dict(A=H_(200) + RHS_(200) + PIPE_(220), E=X.bu_names(100, 200, (100, 125, 150), tws=(4.5,), tfs=(6, 8, 9), hstep=25)),
     'CP': dict(A=RHS_(250) + H_(250), E=X.bu_names(150, 250, (100, 125, 150), tws=(4.5,), tfs=(6, 8, 9, 10), hstep=25)),
     'CP-R': dict(A=RHS_(150)),
     'G1': dict(A=H_(600, 250), B=X.cas_names(900), C=X.cel_names(900), D=X.tj_names(900, 400),
                E=X.bu_names(400, 900, (125, 150, 175, 200), tws=(4.5, 6), tfs=(6, 8, 9, 10, 12), hstep=50)),
     'B4': dict(A=H_(200, 200) + RHS_(200, 200), E=X.bu_names(150, 200, (100, 125, 150), tws=(4.5,), tfs=(6, 8, 9), hstep=25)),
     'EB': dict(A=H_(390, 200), B=X.cas_names(390), C=X.cel_names(390), E=X.bu_names(150, 390, (75, 100, 125), tws=(4.5,), tfs=(6, 8, 9), hstep=25)),
     'RF-P': dict(A=RHS_(250), E=X.bu_names(150, 250, (75, 100), tws=(4.5,), tfs=(6, 8), hstep=25)),
     'RF-S': dict(A=RHS_(300), E=X.bu_names(150, 300, (75, 100, 125), tws=(4.5,), tfs=(6, 8, 9), hstep=25)),
     'KN': dict(A=RHS_(125)), 'SB': dict(A=RHS_(150)), 'XR': dict(A=ANG), 'XW': dict(A=ANG),
     'KC': dict(A=H_(300) + RHS_(300), E=X.bu_names(150, 300, (100, 125, 150, 175), tws=(4.5, 6), tfs=(6, 8, 9, 10), hstep=25), B=NA('เสายื่น (cantilever) โมเมนต์+แรงอัดที่โคน ไม่เหมาะเจาะ web'), C=NA('เหมือน B')),
     'KF': dict(A=H_(250) + RHS_(250), B=X.cas_names(250), C=X.cel_names(250), D=X.tj_names(250, 200),
                E=X.bu_names(150, 250, (75, 100, 125), tws=(4.5,), tfs=(6, 8, 9), hstep=25)),
     'KK': dict(A=RHS_(150)),
     'MS': dict(A=RHS_(300)), 'MP': dict(A=PIPE_(140)),
     'SO': dict(A=['PL-1470x6'], E=['PL-1470x4.5']), 'SI': dict(A=['PL-1270x6'], E=['PL-1270x4.5']),
    }
    return sp

CAT = {'1 คาน 2F': ['FJ', 'AB', 'AE', 'HG'], '2 chord บน/ล่าง bar (ring)': ['RING'], '3 เสา': ['C12', 'C3', 'C4', 'EC', 'CP', 'CP-R'],
       '4 truss bar': ['V-F', 'PM-B', 'PS-B', 'DG-F', 'DG-B', 'PV', 'IC', 'PB', 'DB', 'EV', 'AD', 'AP'],
       '5 คานหลังคา bar': ['RJ', 'RB'], '6 หลังคาโถงกลาง + girder G1': ['G1', 'B4', 'EB', 'RF-P', 'RF-S', 'KN', 'SB', 'XR', 'XW'],
       '7 โรงจอดรถ': ['KC', 'KF', 'KK'], '8 บันไดวน': ['SO', 'SI'], '9 บันไดหลัก': ['MS', 'MP']}

def main(only=None):
    t0 = time.time(); res = json.load(open(os.path.join(O.OUT, os.environ.get('OPT_FILE', 'opt_results.json')))) if os.path.exists(os.path.join(O.OUT, os.environ.get('OPT_FILE', 'opt_results.json'))) else {}
    res.setdefault('baseline', {g: dict(profile=O.BASE[g], kg=round(O.gweight(g, O.BASE[g]), 1), u=O.BASE_U.get(g, (0, 0))[0], d=O.BASE_U.get(g, (0, 0))[1]) for g in O.BASE})
    res['baseline_vib'] = O.BASE_VIB
    res.setdefault('groups', {})
    ring = O.BASE['RING']
    re_ = res['groups'].get('RING', {}).get('E', {})
    if re_.get('profile'): ring = re_['profile']          # FJ / AB are searched inside the lighter (deeper) build-up ring
    sp = spec(ring_clear(ring)); BASE_U0 = dict(O.BASE_U)
    for g, opts in sp.items():
        if only and g not in only: continue
        if g in ('FJ', 'AB'):
            O.set_list('RING', list(O.CAND['RING'][0]) + [ring], ring); O.run(True)
            O.BASE_U.clear(); O.BASE_U.update({h: (v['u'], v['d']) for h, v in O.run(True).items()})
        else:
            O.set_list('RING', list(O.CAND['RING'][0]) + [O.BASE['RING']], O.BASE['RING']); O.BASE_U.clear(); O.BASE_U.update(BASE_U0)
        out = dict(res['groups'].get(g, {})) if os.environ.get('OPT_OPTS') else {}
        for k in os.environ.get('OPT_OPTS', 'ABCDE'):
            v = opts.get(k)
            if v is None: out[k] = dict(na='ไม่เกี่ยวข้อง / ไม่มีทางเลือกที่ต่างจาก A'); continue
            if isinstance(v, tuple): out[k] = dict(na=v[1]); continue
            best, n = O.search(g, v + [O.BASE[g]] if k == 'A' else v, max_eval=120)
            out[k] = best or dict(none=f'ไม่มีหน้าตัดที่ผ่านใน {n} ตัวที่ลอง')
            print(f'{time.time() - t0:6.0f}s {g:5s} {k}: ', (best or {}).get('profile'), (best or {}).get('kg'), (best or {}).get('u'), (best or {}).get('d'), flush=True)
        res['groups'][g] = out
        json.dump(res, open(os.path.join(O.OUT, os.environ.get('OPT_FILE', 'opt_results.json')), 'w'), indent=1, ensure_ascii=False, default=float)
    return res

if __name__ == '__main__':
    main(sys.argv[1:] or None)
