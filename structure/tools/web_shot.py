"""Screenshots of the /model/ viewer with the steel BIM layer + a click test. Usage: python3 web_shot.py OUTDIR"""
import os, sys, threading, http.server, functools
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
SD = os.path.join(ROOT, 'structure', 'c') if os.environ.get('S2K_OPT') == 'C' else os.path.join(ROOT, 'structure')   # option C writes to structure/c
MD = os.path.join(ROOT, 'model_c' if os.environ.get('S2K_OPT') == 'C' else 'model')
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT); H.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{srv.server_address[1]}/model/index.html'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = b.new_page(viewport=dict(width=1280, height=800)); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    for name, q in (('steel_obl', 'steel&view=obl&noshadow&hide=glass'), ('steel_util', 'steel=util&view=p11&noshadow&hide=glass,roof,wall,tree,fence'), ):
        pg.goto(f'{base}?{q}'); pg.wait_for_function('window.S2K_READY===true', timeout=180000); pg.wait_for_timeout(6000)
        pg.screenshot(path=os.path.join(OUT, name + '.png'))
    # click test: centre of the screen in the bar view should hit a steel member
    pg.goto(f'{base}?steel&view=bar&noshadow&hide=glass'); pg.wait_for_function('window.S2K_READY===true', timeout=180000); pg.wait_for_timeout(6000)
    hit = None
    for x in range(200, 1100, 37):
        for y in range(250, 560, 41):
            pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(150)
            t = pg.inner_text('#info')
            if 'ความยาว' in t and 'part' in t: hit = t; break
        if hit: break
    pg.screenshot(path=os.path.join(OUT, 'steel_click.png'))
    print('CLICK INFO:', hit.replace('\n', ' | ') if hit else 'none'); print('ERRORS:', errs)
    b.close()
srv.shutdown()
