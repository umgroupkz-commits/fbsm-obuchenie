# -*- coding: utf-8 -*-
"""Снимки шагов курса одним-двумя листами, чтобы просмотреть вид целиком: list_snimkov.py <курс>[-kk] [шаги]."""
import glob, os, sys, tempfile
from PIL import Image
p = os.path.join(tempfile.gettempdir(), 'fbsm-snimki', sys.argv[1])
f = [x for x in sorted(glob.glob(os.path.join(p, '[0-9][0-9]-375.png'))) if len(sys.argv) < 3 or int(os.path.basename(x)[:2]) in map(int, sys.argv[2:])]
kol = []
for x in f:
    im = Image.open(x).convert('RGB')
    im = im.resize((int(im.width * .72), int(im.height * .72)), Image.LANCZOS)
    if kol and kol[-1][0] + im.width + 12 <= 1960:
        kol[-1][1].append(im); kol[-1][0] += im.width + 12
    else:
        kol.append([im.width, [im]])
for n, (w, ims) in enumerate(kol):
    s = Image.new('RGB', (w, max(i.height for i in ims)), '#888'); x = 0
    for i in ims:
        s.paste(i, (x, 0)); x += i.width + 12
    o = os.path.join(p, f'list-{n}.png'); s.save(o); print(o, s.size)
