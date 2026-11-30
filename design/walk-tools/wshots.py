"""Walk-mode screenshots: python3 design/walk-tools/wshots.py OUTDIR spot[,spot..]"""
import os, sys, time, threading, http.server, functools
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); out = sys.argv[1]; os.makedirs(out, exist_ok=True)
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT); H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport=dict(width=1200, height=675))
    for s in sys.argv[2].split(','):
        pg.goto(f'http://127.0.0.1:{srv.server_address[1]}/index.html?spot={s}&shot=1'); pg.wait_for_function('window.S2K_READY===true', timeout=180000)
        time.sleep(3); pg.screenshot(path=f'{out}/walk_{s}.png'); print('shot', s)
    b.close()
srv.shutdown()
