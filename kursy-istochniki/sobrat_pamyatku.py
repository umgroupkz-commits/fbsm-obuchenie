# -*- coding: utf-8 -*-
"""Памятка по регламенту: одна страница platforma/pamyatki/<имя>.html и её казахская копия <имя>.kk.html.

  python sobrat_pamyatku.py skidki   - собрать из pamyatka_skidki.py (ZAG, SHEMA, BLOKI, ISTOCHNIK)

На телефоне сверху схема, ниже конспект; на печати лист 1 - конспект, лист 2 - схема (можно с двух сторон).
Вид блоков - platforma/konspekt.css, цвета светлые: листок печатают. Перевод: словари kk-kursy/kk/<имя>.json (курс)
и kk-kursy/kk/pamyatka_<имя>.json (свои фразы памятки); без перевода хоть одной фразы казахская копия не собирается."""
import hashlib, importlib, io, json, os, re, sys

sys.stdout.reconfigure(encoding='utf-8')
TUT = os.path.dirname(os.path.abspath(__file__))
O = os.path.dirname(TUT)
VYHOD = os.path.join(O, 'platforma', 'pamyatki')
sys.path[:0] = [TUT, os.path.join(O, 'kk-kursy')]
import kk_kurs as K

CSS = """
:root { --ink:#1a1a1a; --panel:#fff; --panel-2:#f0eeea; --muted:#6b6b68; --line:#e0ded8; --line-soft:#ebe9e3; --stamp:#185FA5; --stamp-soft:#E6F1FB; --ok:#3B6D11; --ok-soft:#EAF3DE; --warn:#BA7517; --warn-soft:#FAEEDA; --bad:#A32D2D; --bad-soft:#FCEBEB; --sans:-apple-system,"Segoe UI",Roboto,Arial,sans-serif; }
* { box-sizing:border-box; }
body { margin:0; background:#f5f5f3; color:var(--ink); font:16px/1.45 var(--sans); -webkit-text-size-adjust:100%; -webkit-print-color-adjust:exact; print-color-adjust:exact; }
main { max-width:1000px; margin:0 auto; padding:14px 16px 32px; }
.verh { display:flex; flex-wrap:wrap; justify-content:space-between; gap:8px; margin-bottom:14px; }
.verh a, .verh button { min-height:44px; display:inline-flex; align-items:center; padding:0 16px; border:1px solid var(--line); background:#fff; color:var(--stamp); font:600 15px/1 var(--sans); text-decoration:none; cursor:pointer; }
.verh button { border-radius:10px; background:var(--stamp); border-color:var(--stamp); color:#fff; }
.yaz { display:flex; } .yaz a:first-child { border-radius:10px 0 0 10px; } .yaz a:last-child { border-radius:0 10px 10px 0; border-left:0; } .yaz [aria-current] { background:var(--stamp-soft); }
.verh :focus-visible { outline:2px solid var(--ink); outline-offset:2px; }
h1 { font-size:26px; line-height:1.2; margin:0 0 14px; }
.sh, .bl { background:#fff; border:1px solid var(--line); border-radius:10px; padding:14px; }
.sh { margin-bottom:12px; } .sh .k { margin-top:0; margin-bottom:0; }
.setka { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:12px; }
.shir { grid-column:1/-1; } .vys { grid-row:span 2; }
.bl h2 { font-size:18px; line-height:1.25; margin:0 0 10px; }
.bl > .k { margin:0; } .bl > .k + .k { margin-top:10px; }
.bl .k-tri p, .bl .k-lenta p { font-size:14px; line-height:1.35; }
.bl .k-net { padding:0; background:none; } .bl .k-chek { grid-template-columns:150px minmax(0,1fr); }
.plat { margin:10px 0 0; font-size:15px; line-height:1.42; } .plat + .plat { margin-top:4px; }
.ist { margin:14px 0 0; font-size:13px; color:var(--muted); }
@media screen and (max-width:700px) { .setka { grid-template-columns:minmax(0,1fr); } .vys { grid-row:auto; } h1 { font-size:22px; } }
@media screen and (max-width:480px) { .bl .k-chek { grid-template-columns:minmax(0,1fr); } }
@media print { @page { size:A4; margin:8mm; }
  body { background:#fff; } .verh { display:none; } main { max-width:none; padding:0; display:flex; flex-direction:column; zoom:.82; }
  h1 { order:1; margin-bottom:8px; } .setka { order:2; gap:8px; } .ist { order:3; margin-top:6px; }
  .sh { order:4; break-before:page; border:0; padding:0; zoom:1.45; margin:0; }
  .bl { padding:8px 10px; break-inside:avoid; } .bl h2 { font-size:16px; margin-bottom:5px; } .bl > .k + .k { margin-top:7px; }
  .bl .k-lenta .t { padding-block:4px; } .bl .k-pan { padding:7px 11px; } .bl .k-pan p, .bl .k-chek p, .bl .k-net li, .plat { font-size:14px; line-height:1.36; } .plat { margin-top:7px; }
  .bl .k-tri > li { display:grid; grid-template-columns:48px minmax(0,1fr); gap:8px; } .bl .k-tri svg { width:48px; height:42px; margin:0; } }
"""
NAD = {'ru': dict(pech='Распечатать', drugoy='Қазақша', svoy='Русский'), 'kk': dict(pech='Басып шығару', drugoy='Русский', svoy='Қазақша')}


def stranica(imya, m, yaz, per):
    n = NAD[yaz]
    t = lambda s: per(s.replace(' %', '&nbsp;%')).replace('[% ', '[%&nbsp;')
    ru, kk = imya + '.html', imya + '.kk.html'
    tek = lambda y: ' aria-current="page"' if y == yaz else ''
    otp = hashlib.sha1(io.open(os.path.join(O, 'platforma', 'konspekt.css'), encoding='utf-8').read().encode('utf-8')).hexdigest()[:8]
    return ('<!doctype html>\n<html lang="' + yaz + '"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>' + t(m.ZAG) + ' - FBSM</title><meta name="robots" content="noindex">\n<style>' + CSS + '</style>\n'
            '<link rel="stylesheet" href="../konspekt.css?v=' + otp + '"></head><body><main>\n'
            '<div class="verh"><div class="yaz"><a lang="kk" href="' + kk + '"' + tek('kk') + '>Қаз</a><a lang="ru" href="' + ru + '"' + tek('ru') + '>Рус</a></div>'
            '<button type="button" onclick="print()">' + n['pech'] + '</button></div>\n'
            '<h1>' + t(m.ZAG) + '</h1>\n<section class="sh">' + t(m.SHEMA) + '</section>\n<div class="setka">\n'
            + '\n'.join('<section class="bl ' + v + '"><h2>' + t(z) + '</h2>' + t(h) + '</section>' for v, z, h in m.BLOKI)
            + '\n</div>\n<p class="ist">' + t(m.ISTOCHNIK) + '</p>\n</main></body></html>\n')


def sobrat(imya):
    m = importlib.import_module('pamyatka_' + imya)
    os.makedirs(VYHOD, exist_ok=True)
    fraz = []
    ru = stranica(imya, m, 'ru', lambda s: (fraz.extend(K.kuski(s)), s)[1])
    assert '—' not in ru and '–' not in ru, 'в текстах только дефис'
    io.open(os.path.join(VYHOD, imya + '.html'), 'w', encoding='utf-8', newline='\n').write(ru)
    d = {k.replace('\u00a0', '&nbsp;'): v.replace('\u00a0', '&nbsp;') for f in (imya, 'pamyatka_' + imya) for k, v in K.slovar(f).items()}
    net = [x for x in dict.fromkeys(fraz) if x not in d]
    if net:
        print('✗ нет перевода у', len(net), 'фраз (kk-kursy/kk/pamyatka_' + imya + '.json):')
        print('\n'.join(net))
        return 1
    io.open(os.path.join(VYHOD, imya + '.kk.html'), 'w', encoding='utf-8', newline='\n').write(stranica(imya, m, 'kk', lambda s: K.po_kuskam(s, d)))
    print('памятка собрана:', imya + '.html и', imya + '.kk.html')
    return 0


if __name__ == '__main__':
    sys.exit(sobrat(sys.argv[1]))
