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
        a, c = o['s']; m = (a + c) / 2; z = o['z'][0]; off = 0.75
        st, en = ((o['c'] - off, m), (o['c'] + off, m)) if o['axis'] == 'x' else ((m, o['c'] - off), (m, o['c'] + off))
        r1 = run(f"S2K_WALK.teleport({st[0]},{st[1]},0,{z}); S2K_WALK.walkTo({en[0]},{en[1]})")
        r2 = run(f"S2K_WALK.teleport({en[0]},{en[1]},0,{z}); S2K_WALK.walkTo({st[0]},{st[1]})")
        ok = math.hypot(r1[0] - en[0], r1[1] - en[1]) < 0.2 and math.hypot(r2[0] - st[0], r2[1] - st[1]) < 0.2
        rec(f"ประตู {o['room']} ({o['kind']}, {o['clear_w']:.2f})", ok, f"ไป ({r1[0]:.2f},{r1[1]:.2f}) กลับ ({r2[0]:.2f},{r2[1]:.2f})")
    # 2. main stair
    S = P['stair_main']; xm = (S['x0'] + S['x1']) / 2
    r = run(f"S2K_WALK.teleport({xm},13.2,0,0.6); S2K_WALK.walkTo({xm},12.4); S2K_WALK.walkTo({xm},6.8); S2K_WALK.walkTo({xm},3.0)")
    rec('บันไดในโถง +0.60 ถึง +3.70', abs(r[2] - 3.70) < 0.03 and r[1] < 3.5, f"จบที่ y {r[1]:.2f} ระดับ +{r[2]:.2f}")
    r = run(f"S2K_WALK.teleport({xm},3.0,0,3.7); S2K_WALK.walkTo({xm},6.8); S2K_WALK.walkTo({xm},13.5)")
    rec('บันไดในโถง ลง', abs(r[2] - 0.60) < 0.03, f"จบที่ y {r[1]:.2f} ระดับ +{r[2]:.2f}")
    # 3. spiral (foot on the west side -> through the front -> landing on the west side)
    SP = P['spiral']; cx, cy = SP['cx'], SP['cy']; rw = (SP['r_in'] + SP['r_out']) / 2
    js = f"S2K_WALK.teleport({cx + rw},{cy + 1.0},0,0.2);"
    for a in range(0, -181, -10):
        js += f"S2K_WALK.walkTo({cx + rw * math.cos(math.radians(a))},{cy + rw * math.sin(math.radians(a))});"
    js += f"S2K_WALK.walkTo({cx - rw},{cy + 0.7}); S2K_WALK.walkTo({xm},2.5)"
    r = run(js); rec('บันไดวน ขึ้นจากฝั่งตะวันตก ถึงชานชั้น 2', abs(r[2] - 3.70) < 0.03 and r[1] > 1.5, f"จบที่ ({r[0]:.2f},{r[1]:.2f}) ระดับ +{r[2]:.2f}")
    # 4. guards: walk straight at the edge, must stay on the level
    tests = [('ราวริม void ชั้น 2', (14.0, 5.4, 3.7), (14.0, 9.5), lambda r: r[1] < 6.4 and abs(r[2] - 3.7) < 0.03),
             ('ราวข้างชานพักบันไดโถง', (xm, 9.1, 2.15), (13.5, 9.1), lambda r: r[0] < S['x1'] + 0.05 and r[2] > 2.0),
             ('ราวข้างชานบันไดวน (ฝั่งสะเดา)', (10.7, 0.3, 3.7), (8.0, 0.3), lambda r: r[0] > cx - SP['r_out'] - 0.05 and abs(r[2] - 3.7) < 0.03),
             ('ราวนอกบันไดวน กลางทาง', (cx, cy - rw, 1.9), (cx, cy - 5.0), lambda r: r[1] > cy - SP['r_out'] - 0.05 and r[2] > 1.0),
             ('ราวข้างบันไดโถง ช่วงบน', (xm, 7.2, 3.4), (8.5, 7.2), lambda r: r[0] > S['x0'] - 0.05 and r[2] > 3.0)]
    for name, st, en, cond in tests:
        r = run(f"S2K_WALK.teleport({st[0]},{st[1]},0,{st[2]}); S2K_WALK.walkTo({en[0]},{en[1]})")
        rec(name, cond(r), f"หยุดที่ ({r[0]:.2f},{r[1]:.2f}) ระดับ +{r[2]:.2f}")
    b.close()
srv.shutdown()
rep = f"# BOT REPORT (walk mode)\n\nสรุป: {'ผ่านทุกข้อ' if not fails else f'ไม่ผ่าน {fails} ข้อ'} จาก {len(rows)} ข้อ\n\n| ทดสอบ | ผล | รายละเอียด |\n|---|---|---|\n" + '\n'.join(rows) + '\n'
open(os.path.join(ROOT, 'design', 'walk-tools', 'BOT_REPORT.md'), 'w').write(rep); print(rep)
