"""3D views (walk mode + feng shui layer) for every option: from the road toward the entrance, and in the hall toward the front.
python3 design/fengshui/shots.py  -> design/fengshui/shots/{O,A,B,C}_{ent,hall}.jpg"""
import os, threading, http.server, functools, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); OUT = os.path.join(ROOT, 'design', 'fengshui', 'shots')
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT); H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
VIEWS = {'ent': '15.5,-7.6,0,0.15,4', 'hall': '14.6,21.8,180,0.6,7'}
KEYS = sys.argv[1:] or ['O', 'A', 'B', 'C']
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport=dict(width=1200, height=760)); pg.on('pageerror', lambda e: print('PAGEERR', e))
    for k in KEYS:
        for v, at in VIEWS.items():
            pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html?shot=1&fs={k}&at={at}')
            pg.wait_for_function('window.S2K_READY===true && window.S2K_FS===true', timeout=240000); pg.wait_for_timeout(2500)
            pg.screenshot(path=os.path.join(OUT, f'{k}_{v}.jpg'), quality=82, type='jpeg'); print(k, v)
    b.close()
