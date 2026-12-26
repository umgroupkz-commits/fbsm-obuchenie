# -*- coding: utf-8 -*-
"""Снимки страниц библиотеки инструкций, где текст взят из курса (блоки конспекта): влезает ли на телефон.

  python -X utf8 proverki/snimok_instrukciy.py [id ...]   - без имён: все страницы с блоками, оба языка, 320/375/900
"""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright

OB = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
PL = os.path.join(OB, 'platforma'); I = os.path.join(PL, 'instrukcii')
PUT = os.path.join(os.environ.get('TEMP', '.'), 'fbsm-snimki', 'instrukcii'); os.makedirs(PUT, exist_ok=True)


class Tih(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Tih, directory=PL))
threading.Thread(target=srv.serve_forever, daemon=True).start()
str_ = [f[:-5] for f in sorted(os.listdir(I)) if f.endswith('.html') and 'konspekt.css' in open(os.path.join(I, f), encoding='utf-8').read()]
if sys.argv[1:]:
    str_ = [s for s in str_ if s.split('.')[0] in sys.argv[1:]]
ploho = 0
with sync_playwright() as p:
    b = p.chromium.launch()
    for w in (320, 375, 900):
        g = b.new_page(viewport={'width': w, 'height': 900})
        g.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url else r.abort())
        for s in str_:
            g.goto(f'http://127.0.0.1:{srv.server_port}/instrukcii/{s}.html?l={"kk" if s.endswith(".kk") else "ru"}', wait_until='load')
            m = g.evaluate("()=>({sw:document.documentElement.scrollWidth,o:[...document.querySelectorAll('.k, .k *')].filter(e=>e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline'&&!e.closest('svg')&&!e.matches('.k-put, .k-put > li')).map(e=>e.className+': '+e.textContent.slice(0,50))})")
            if m['sw'] > w or m['o']:
                ploho += 1; print('  ✗', s, w, m)
            if w != 320:
                g.screenshot(path=os.path.join(PUT, f'{s}-{w}.png'), full_page=True)
    b.close()
print('страниц', len(str_), '| не помещается', ploho, '| снимки', PUT)
sys.exit(1 if ploho else 0)
