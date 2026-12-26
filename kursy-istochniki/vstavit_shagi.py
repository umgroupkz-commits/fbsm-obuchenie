# -*- coding: utf-8 -*-
"""Шаги курсов, которые написаны прямо в странице (без файла содержания): источник шагов - <имя>_shagi.py рядом.

  python vstavit_shagi.py --vynut <имя>   - один раз: достать нынешние шаги страницы в <имя>_shagi.py (дальше правим там)
  python vstavit_shagi.py <имя>           - вставить шаги из <имя>_shagi.py в platforma/kurs/<имя>.html

В <имя>_shagi.py - список HTML: по одной строке html на шаг, собирается блоками konspekt.py. Вопрос после шага, банк экзамена,
название шага и редакция остаются в самой странице. Тире в шагах и вопросах заменяются на дефис (правило Андрея)."""
import hashlib, importlib, io, json, os, re, subprocess, sys

sys.stdout.reconfigure(encoding='utf-8')
TUT = os.path.dirname(os.path.abspath(__file__))
KURSY = os.path.normpath(os.path.join(TUT, '..', 'platforma', 'kurs'))
SHAGI_JS = os.path.normpath(os.path.join(TUT, '..', 'izmeneniya', 'shagi.js'))
SHAG = re.compile(r'(\n\s*"?html"?:)(.*?)(,\n(?:\s*"?tren"?:\s*"[^"\n]*",\n)?\s*"?check"?:\s*\{)', re.S)
sys.path.insert(0, TUT)
from konspekt import NB
defis = lambda s: s.replace('—', '-').replace('–', '-')


def massiv(t, imya):
    i = t.index('var ' + imya + ' = [')
    j = re.compile(r'\n\s*\];').search(t, i)
    return i, j.end()


def vynut(k):
    put = os.path.join(TUT, k.replace('-', '_') + '_shagi.py')
    assert not os.path.exists(put), 'уже есть: ' + put
    r = subprocess.run(['node', SHAGI_JS], input=io.open(os.path.join(KURSY, k + '.html'), 'rb').read(), capture_output=True)
    d = json.loads(r.stdout)
    assert not d['error'], d['error']
    out = ['# -*- coding: utf-8 -*-', '"""Шаги курса «' + k + '» (platforma/kurs/' + k + '.html): вставляет vstavit_shagi.py. Вопросы и экзамен - в странице."""',
           'from konspekt import *  # блоки конспекта', '', 'HTML = []', '']
    for n, s in enumerate(d['steps']):
        h = re.sub(r'(</(?:p|ul|ol|div|h3|table|details)>)(?=<)', r'\1\n', defis(s['html']))
        assert "'''" not in h and '\\' not in h, n
        out += ['# %d · %s · %s' % (n, defis(s['rail']), defis(s['title'])), "HTML.append('''" + h + "''')", '']
    io.open(put, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
    print('шаги в', os.path.basename(put), len(d['steps']))


def vstavit(k):
    H = importlib.import_module(k.replace('-', '_') + '_shagi').HTML
    H = [NB(re.sub(r'>\s*\n\s*<', '><', h).replace('\n', ' ').strip()) for h in H]
    assert '—' not in ''.join(H) and '–' not in ''.join(H), 'в текстах только дефис'
    put = os.path.join(KURSY, k + '.html')
    t = io.open(put, encoding='utf-8', newline='').read()
    assert '\r\n' not in t
    i, j = massiv(t, 'STEPS')
    kusok = t[i:j]
    assert len(SHAG.findall(kusok)) == len(H), ('шагов в странице', len(SHAG.findall(kusok)), 'в источнике', len(H))
    it = iter(H)
    kusok = SHAG.sub(lambda m: m.group(1) + ' ' + json.dumps(next(it), ensure_ascii=False) + m.group(3), kusok)
    kusok = re.sub(r'("?title"?:\s*")((?:[^"\\]|\\.)*)"', lambda m: m.group(1) + NB(m.group(2)) + '"', kusok)   # «50 %» и в названии шага не рвётся
    t = t[:i] + defis(kusok) + t[j:]
    i, j = massiv(t, 'BANK')
    t = t[:i] + defis(t[i:j]) + t[j:]
    # тире в вопросах заменены, а сдавший хранит у себя прежний текст вопроса: сертификат ему не сбрасываем
    t = t.replace('if (o.exam && !o.exam.every(', 'if (o.exam && !o.cert && !o.exam.every(')
    assert t.count('if (o.exam && !o.cert && !o.exam.every(') == 1, 'нет защиты сертификата сдавших'
    t = re.sub(r'<link rel="stylesheet" href="\.\./konspekt\.css[^>]*>\n', '', t)
    if any('class="k ' in h for h in H):
        otp = hashlib.sha1(io.open(os.path.join(KURSY, '..', 'konspekt.css'), encoding='utf-8').read().encode('utf-8')).hexdigest()[:8]
        assert t.count('</head>') == 1
        t = t.replace('</head>', '<link rel="stylesheet" href="../konspekt.css?v=' + otp + '">\n</head>')
    io.open(put, 'w', encoding='utf-8', newline='').write(t)
    print('шаги вставлены:', k, len(H))


if __name__ == '__main__':
    if sys.argv[1] == '--vynut':
        vynut(sys.argv[2])
    else:
        vstavit(sys.argv[1])
