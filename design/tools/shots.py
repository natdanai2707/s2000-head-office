"""Render viewer screenshots headless. Usage: python3 design/tools/shots.py OUTDIR view[,view..] [extra query]
Serves model/ on a local port, opens model/index.html?view=..&shot=1 in Chrome (SwiftShader WebGL)."""
import sys, os, threading, http.server, functools, time
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
out = sys.argv[1]; views = sys.argv[2].split(','); extra = sys.argv[3] if len(sys.argv) > 3 else ''
os.makedirs(out, exist_ok=True)
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=os.path.join(ROOT, 'model'))
H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport=dict(width=1400, height=788))
    pg.on('pageerror', lambda e: print('PAGEERR', e))
    for v in views:
        name = v.split(':')[0]; q = v.split(':')[1] if ':' in v else ''
        pg.goto(f'http://127.0.0.1:{port}/index.html?view={name}&shot=1&{extra}&{q}')
        pg.wait_for_function('window.S2K_READY===true', timeout=120000); time.sleep(2.5)
        pg.screenshot(path=os.path.join(out, f'{name}{q.replace("=", "").replace("&", "_")}.png'))
        print('shot', name)
    b.close()
srv.shutdown()
