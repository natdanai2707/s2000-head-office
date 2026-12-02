"""Walk-mode bot test. Serves the repo root, drives window.S2K_WALK in headless Chrome.
Checks: every door can be walked through, both stairs climbed to +3.70, guards stop the walker at every open edge tested.
Writes design/walk-tools/BOT_REPORT.md. Usage: python3 design/walk-tools/bot_test.py"""
import os, json, math, threading, http.server, functools, yaml
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
P = yaml.safe_load(open(os.path.join(ROOT, 'design', 'params.yaml')))
objs = json.load(open(os.path.join(ROOT, 'model', 'objects.json')))['objects']
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT); H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
rows = []; fails = 0
def rec(name, ok, detail):
    global fails; fails += not ok; rows.append(f"| {name} | {'ผ่าน' if ok else 'ไม่ผ่าน'} | {detail} |")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport=dict(width=640, height=360)); pg.on('pageerror', lambda e: print('PAGEERR', e))
    pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html?noshadow=1&shot=1'); pg.wait_for_function('window.S2K_READY===true', timeout=180000)
    def run(js): return pg.evaluate(js)
    # 1. doors
    for o in objs:
        if o['type'] != 'door': continue
        bb = o['bbox']; z = o['z'][0]; off = 0.75
        if 'axis' in o: ax, cc, (a, c) = o['axis'], o['c'], o['s']
        elif bb[3] - bb[0] < bb[4] - bb[1]: ax, cc, a, c = 'x', (bb[0] + bb[3]) / 2, bb[1], bb[4]
        else: ax, cc, a, c = 'y', (bb[1] + bb[4]) / 2, bb[0], bb[3]
        m = (a + c) / 2
        st, en = ((cc - off, m), (cc + off, m)) if ax == 'x' else ((m, cc - off), (m, cc + off))
        r1 = run(f"S2K_WALK.teleport({st[0]},{st[1]},0,{z}); S2K_WALK.walkTo({en[0]},{en[1]})")
        r2 = run(f"S2K_WALK.teleport({en[0]},{en[1]},0,{z}); S2K_WALK.walkTo({st[0]},{st[1]})")
        ok = math.hypot(r1[0] - en[0], r1[1] - en[1]) < 0.2 and math.hypot(r2[0] - st[0], r2[1] - st[1]) < 0.2
        rec(f"ประตู {o['name'][-22:]} (กว้าง {o['clear_w']:.2f})", ok, f"ไป ({r1[0]:.2f},{r1[1]:.2f}) กลับ ({r2[0]:.2f},{r2[1]:.2f})")
    # 2. stairs (positions measured on the SketchUp model: 2F floor +3.59)
    F2 = 3.69; xm = 10.6
    r = run(f"S2K_WALK.teleport({xm},16.0,0,0.6); S2K_WALK.walkTo({xm},6.0); S2K_WALK.walkTo({xm},3.0)")
    rec('บันไดในโถง ขึ้นถึงชั้น 2', abs(r[2] - F2) < 0.05, f"จบที่ y {r[1]:.2f} ระดับ +{r[2]:.2f}")
    r = run(f"S2K_WALK.teleport({xm},3.0,0,3.6); S2K_WALK.walkTo({xm},6.0); S2K_WALK.walkTo({xm},16.0)")
    rec('บันไดในโถง ลง', r[2] < 0.7, f"จบที่ y {r[1]:.2f} ระดับ +{r[2]:.2f}")
    cx, cy, rw = 12.75, -1.15, 2.1
    js = f"S2K_WALK.teleport({cx + rw},0.4,0,0.2);"
    for a in range(0, -181, -10):
        js += f"S2K_WALK.walkTo({cx + rw * math.cos(math.radians(a))},{cy + rw * math.sin(math.radians(a))});"
    js += f"S2K_WALK.walkTo({cx - rw},0.4); S2K_WALK.walkTo({xm},2.5)"
    r = run(js); rec('บันไดวน ถึงชั้น 2', abs(r[2] - F2) < 0.05, f"จบที่ ({r[0]:.2f},{r[1]:.2f}) ระดับ +{r[2]:.2f}")
    r = run(f"S2K_WALK.teleport({cx},-2.55,0,3.2); S2K_WALK.walkTo({cx},{cy - 6})")
    rec("ราวนอกบันไดวน (เริ่มกลางบันได)", r[1] > -2.9 and r[2] > 1.0, f"หยุดที่ ({r[0]:.2f},{r[1]:.2f}) ระดับ +{r[2]:.2f}")
    # 3. every room can be entered: flood fill from the main entrance with the walker's collision (both floors, stairs, outside)
    import yaml
    P_ = yaml.safe_load(open(os.path.join(ROOT, 'design', 'params.yaml')))
    pts = run("S2K_WALK.reach(13.6, 2.2, 0.15, [-9, 37, -9, 34], 0.35)")
    for fl, rooms, zf in (('1F', P_['rooms_1f'], 0.59), ('2F', P_['rooms_2f'], 3.69)):
        for nm, r_ in rooms.items():
            x0, x1, y0, y1 = r_[0] + 0.4, r_[1] - 0.4, r_[2] + 0.4, r_[3] - 0.4
            hit = [q for q in pts if x0 <= q[0] <= x1 and y0 <= q[1] <= y1 and zf - 0.75 < q[2] < zf + 0.45]   # 1F rooms sit on +0.59 slab or +0.00 concrete (Water System)
            rec(f"เข้าห้อง {nm} ({fl})", len(hit) > 0, f"{len(hit)} จุดในห้อง จาก {len(pts)} จุดที่เดินถึง")
    b.close()
srv.shutdown()
rep = f"# BOT REPORT (walk mode)\n\nสรุป: {'ผ่านทุกข้อ' if not fails else f'ไม่ผ่าน {fails} ข้อ'} จาก {len(rows)} ข้อ\n\n| ทดสอบ | ผล | รายละเอียด |\n|---|---|---|\n" + '\n'.join(rows) + '\n'
open(os.path.join(ROOT, 'design', 'walk-tools', 'BOT_REPORT.md'), 'w').write(rep); print(rep)
