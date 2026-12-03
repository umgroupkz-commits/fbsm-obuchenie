# -*- coding: utf-8 -*-
"""Схемы регламентов выкладки и склада для сайта обучения, на русском и казахском.

  python kursy-istochniki/shemy_zal_sklad.py          - нарисовать platforma/shemy/<имя>.png и <имя>.kk.png
  python kursy-istochniki/shemy_zal_sklad.py nadpisi  - надписи без казахского перевода

Рисуют скрипты чата «Регламент расположения товара в зале» из папки «Инструкции FBSM»: их не копируем, а запускаем,
подменив папку вывода и (для казахского) надписи. Перевод надписей - kk-kursy/kk/_shemy_zal_sklad.json.
Поменялась схема у владельца - запустить этот файл ещё раз."""
import io, json, os, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.axes import Axes

TUT = os.path.dirname(os.path.abspath(__file__))
OB = os.path.normpath(os.path.join(TUT, '..'))
VYHOD = os.path.join(OB, 'platforma', 'shemy')
SLOVAR = os.path.join(OB, 'kk-kursy', 'kk', '_shemy_zal_sklad.json')
PAPKA = r'C:\Работа\Fractional CEO - клиенты\FBSM\Инструкции FBSM'
SKRIPTY = [('Регламент выкладки - схемы.py', 'zal'), ('Регламент склада - схемы.py', 'sklad')]
kk = json.load(io.open(SLOVAR, encoding='utf-8')) if os.path.exists(SLOVAR) else {}
net = {}
yaz = 'ru'
_text = Axes.text


def text(self, x, y, s, *a, **k):
    if isinstance(s, str) and any('а' <= c.lower() <= 'я' or c in 'ёЁ' for c in s):
        if s not in kk:
            net[s] = 1
        elif yaz == 'kk':
            s = kk[s]
    return _text(self, x, y, s, *a, **k)


Axes.text = text
os.makedirs(VYHOD, exist_ok=True)
for yaz in ('ru', 'kk'):
    for fail, pre in SKRIPTY:
        kod = io.open(os.path.join(PAPKA, fail), encoding='utf-8').read()
        # вывод печатаем сами: скрипт владельца перенастраивает stdout и создаёт свою папку
        kod = kod.replace('sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")', '').replace('os.makedirs(OUT, exist_ok=True)', '')
        g = {'__name__': 'shemy', '__file__': os.path.join(PAPKA, fail)}
        exec(compile(kod, fail, 'exec'), g)

        def save(fig, name, _y=yaz, _p=pre):
            n = _p + '-' + name[:2] + ('.kk' if _y == 'kk' else '') + '.png'
            if len(sys.argv) < 2:
                fig.savefig(os.path.join(VYHOD, n), dpi=150, bbox_inches='tight', facecolor='white')
            plt.close(fig)
        g['save'] = save
        # порядок функций - как в блоке __main__ файла владельца
        for f in [l.strip()[:-2] for l in kod.split('if __name__ == "__main__":')[1].splitlines() if l.strip().endswith('()')]:
            g[f]()
sys.stdout.reconfigure(encoding='utf-8')
if len(sys.argv) > 1:
    print(json.dumps(list(net), ensure_ascii=False, indent=0))
else:
    print('схем:', len([f for f in os.listdir(VYHOD) if f.endswith('.png')]), '; надписей без перевода:', len(net))
