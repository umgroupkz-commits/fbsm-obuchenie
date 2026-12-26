# -*- coding: utf-8 -*-
"""Блоки конспекта для шагов курса и памяток: рисунок + короткий текст вместо таблиц и абзацев.

Решение Андрея 26.12.2026: «в целом можно так все курсы переработать… важно также оставить прошлые моменты,
вопросы в конце, мини-экзамен с проверкой… именно представление информации с помощью конспекта - классное».
Поэтому меняется только подача шага: вопрос после шага, кейсы, банк экзамена, ключ прогресса и сертификат остаются.
Факты в шаг не добавляются и не теряются: на каждый вопрос банка ответ должен быть в шаге.

Вид - platforma/konspekt.css (подключается сборщиком, если в шагах есть class="k ). Цвета: ok - можно самому,
st - сначала спросить, ba - нельзя, wa - внимание. Рисунки - RIS, 64x56, цвета классами, чтобы работала тёмная тема.
Перевод - кусками по тегам (kk-kursy/kk_kurs.py), поэтому внутри фразы можно только <strong> и <br>.
"""

_r = lambda s: '<svg viewBox="0 0 64 56" aria-hidden="true">' + s + '</svg>'
RIS = {
    'brak': _r('<path class="g c-st" d="M20 6 6 14l5 11 6-3v28h30V22l6 3 5-11L44 6c-3 6-21 6-24 0Z"/><path class="BA" d="m27 32 4-3 3 3 4-2-1 5 2 4-5-1-3 3-2-4-4-1Z"/>'),
    'akciya': _r('<path class="g c-wa" d="M8 28 26 8h30v40H26Z"/><circle class="g" cx="23" cy="28" r="3.5"/><path class="l" d="M50 17 34 39"/><circle class="l" cx="36" cy="20" r="4"/><circle class="l" cx="48" cy="36" r="4"/>'),
    'sotrudnik': _r('<path class="l" d="M22 3 32 15 42 3"/><rect class="g c-ok" x="14" y="14" width="36" height="38" rx="4"/><circle class="OK" cx="32" cy="27" r="5.5"/><path class="OK" d="M22 43c0-12 20-12 20 0Z"/>'),
    # касса: цену правят рукой
    'rukoy': _r('<rect class="g c-wa" x="6" y="5" width="42" height="28" rx="3"/><path class="l" d="M20 33v8M34 33v8M12 41h30"/><path class="l" d="M13 14h16M13 22h10"/><path class="g" d="m38 50-7-12c-2-4 3-6 5-3l4 6V25c0-4 6-4 6 0v10l8 2c4 1 5 4 4 8l-2 7Z"/>'),
    # касса: скидку поставило правило 1С
    'sama': _r('<rect class="g c-ok" x="8" y="5" width="48" height="32" rx="3"/><path class="l" d="M24 37v8M40 37v8M16 47h32"/><path class="l ol" d="m21 21 8 8 15-17"/>'),
    'monety': _r('<ellipse class="g c-wa" cx="24" cy="42" rx="16" ry="7"/><path class="g c-wa" d="M8 34v8c0 4 7 7 16 7s16-3 16-7v-8"/><ellipse class="g c-wa" cx="24" cy="33" rx="16" ry="7"/><path class="g c-wa" d="M24 16v8c0 4 7 7 16 7s16-3 16-7v-8"/><ellipse class="g c-wa" cx="40" cy="15" rx="16" ry="7"/>'),
    'chat': _r('<path class="g c-ok" d="M10 6h44a5 5 0 0 1 5 5v24a5 5 0 0 1-5 5H28L15 51V40h-5a5 5 0 0 1-5-5V11a5 5 0 0 1 5-5Z"/><path class="l" d="M15 17h34M15 25h24"/>'),
    'chat_net': _r('<path class="g c-ba" d="M10 6h44a5 5 0 0 1 5 5v24a5 5 0 0 1-5 5H28L15 51V40h-5a5 5 0 0 1-5-5V11a5 5 0 0 1 5-5Z"/><path class="l nl" d="m24 15 16 16m0-16L24 31"/>'),
    'vopros': _r('<path class="g c-ba" d="M10 6h44a5 5 0 0 1 5 5v24a5 5 0 0 1-5 5H28L15 51V40h-5a5 5 0 0 1-5-5V11a5 5 0 0 1 5-5Z"/><path class="l" d="M26 18c0-9 13-8 12-1 0 5-6 5-6 10"/><circle class="BA" cx="32" cy="33" r="2.5"/>'),
    'lupa': _r('<path class="g" d="M10 4h30v44l-5-4-5 4-5-4-5 4-5-4-5 4Z"/><path class="l" d="M16 13h18M16 21h10"/><circle class="g c-st" cx="40" cy="30" r="11"/><path class="l wl" d="m48 38 9 10"/>'),
    'zvonok': _r('<path class="g c-st" d="M20 6c-7 2-11 7-9 15 4 15 15 26 29 29 8 1 12-4 13-10l-11-7-6 5c-6-3-11-8-13-14l5-6Z"/><path class="l nl" d="m40 6 16 16m0-16L40 22"/>'),
    'zamok': _r('<path class="l" d="M20 26V17c0-15 24-15 24 0v9"/><rect class="g c-wa" x="13" y="26" width="38" height="26" rx="4"/><circle class="WA" cx="32" cy="36" r="4"/><path class="l wl" d="M32 38v7"/>'),
    'odna': _r('<path class="g c-wa" d="M4 25 16 10h18v30H16Z"/><circle class="g" cx="14" cy="25" r="2.5"/><path class="l" d="M37 25h6"/><path class="g c-ok" d="M46 12h12a3 3 0 0 1 3 3v17a3 3 0 0 1-3 3h-4l-6 7v-7h-2a3 3 0 0 1-3-3V15a3 3 0 0 1 3-3Z"/><path class="l" d="M48 20h8M48 27h5"/>'),
    'glaz': _r('<path class="g c-st" d="M4 28c12-23 44-23 56 0-12 23-44 23-56 0Z"/><circle class="g" cx="32" cy="28" r="11"/><circle class="ST" cx="32" cy="28" r="5"/>'),
    'zapis': _r('<path class="g" d="M8 3h32v46l-5.3-4-5.3 4-5.4-4-5.3 4-5.3-4-5.4 4Z"/><path class="l" d="M15 12h18M15 20h12"/><path class="l sl" d="M15 31c4-5 6 4 10-1"/><path class="g c-wa" d="m31 34 20-24 7 6-20 24-9 3Z"/>'),
    'foto': _r('<path class="g c-st" d="M6 15h12l5-8h18l5 8h12v34H6Z"/><circle class="g" cx="32" cy="31" r="11"/><circle class="ST" cx="32" cy="31" r="5"/>'),
    'zhdat': _r('<path class="g c-wa" d="M16 5h32c0 12-4 16-12 23 8 7 12 11 12 23H16c0-12 4-16 12-23C20 21 16 17 16 5Z"/><path class="WA" d="M23 14h18c-2 5-5 8-9 11-4-3-7-6-9-11ZM21 49c1-8 6-11 11-11s10 3 11 11Z"/><path class="l" d="M12 5h40M12 51h40"/>'),
    'chek_da': _r('<path class="g" d="M12 3h40v48l-5-4-5 4-5-4-5 4-5-4-5 4-5-4-5 4Z"/><path class="l" d="M20 12h24"/><path class="l ol" d="m21 27 8 8 15-17"/>'),
    'ekran0': _r('<rect class="g c-ba" x="8" y="5" width="48" height="32" rx="3"/><path class="l" d="M24 37v8M40 37v8M16 47h32"/><text x="32" y="27">0&nbsp;%</text>'),
    'bolshe': _r('<rect class="g c-ok" x="10" y="26" width="18" height="24" rx="2"/><rect class="g c-ba" x="36" y="6" width="18" height="44" rx="2"/><path class="l" d="M4 50h56"/><path class="l" d="M10 26h50" stroke-dasharray="4 4"/>'),
    'vozvrat': _r('<path class="g c-st" d="M24 17 13 23l4 9 5-2v20h22V30l5 2 4-9-11-6c-3 5-15 5-18 0Z"/><path class="l wl" d="M54 20C50 5 22 0 10 12m0 0 1-9m-1 9 9 1"/>'),
    'prodazha': _r('<path class="g" d="M12 3h40v48l-5-4-5 4-5-4-5 4-5-4-5 4-5-4-5 4Z"/><path class="l" d="M20 12h24M20 20h14"/><path class="l wl" d="M42 25 24 41"/><circle class="l" cx="26" cy="28" r="3.5"/><circle class="l" cx="40" cy="38" r="3.5"/>'),
    'zadacha': _r('<rect class="g c-st" x="8" y="7" width="48" height="44" rx="4"/><path class="l" d="M8 18h48M20 3v9M44 3v9"/><path class="l ol" d="m21 34 7 7 14-15"/>'),
    'rupor': _r('<path class="g c-wa" d="M10 21h12L48 6v42L22 34H10Z"/><path class="l" d="m16 34 4 17h8l-4-16M54 18c4 5 4 13 0 18"/>'),
    'reklama': _r('<rect class="g" x="18" y="3" width="28" height="50" rx="4"/><rect class="g c-st" x="22" y="9" width="20" height="34"/><path class="ST" d="m28 19 10 7-10 7Z"/><path class="l" d="M29 48h6"/>'),
    'zal': _r('<path class="l" d="M6 12h52M12 12v40M52 12v40"/><path class="g c-st" d="M20 12h9v26h-9Z"/><path class="g c-ok" d="M29 12h9v26h-9Z"/><path class="g c-wa" d="M40 20h16v14H40Z"/><path class="l" d="m45 31 6-8"/>'),
    'listok': _r('<rect class="g" x="13" y="3" width="38" height="50" rx="3"/><path class="l" d="M20 12h24M20 19h24"/><rect class="g c-ok" x="20" y="26" width="10" height="9" rx="2"/><rect class="g c-st" x="34" y="26" width="10" height="9" rx="2"/><path class="l" d="M20 42h24"/>'),
}
_m = lambda s: '<svg viewBox="0 0 40 40" aria-hidden="true">' + s + '</svg>'
RIS.update({
    'd0': _m('<path class="l" d="M4 12h32M4 18h32"/><path class="l sl" d="M14 18c0 8 6 6 4 14M25 18c-1 6 5 7 3 12"/>'),
    'd10': _m('<circle cx="20" cy="20" r="13" class="l" stroke-dasharray="4 5"/><path class="l" d="m16 16 8 8m0-8-8 8"/>'),
    'd20': _m('<path class="l" d="M16 4v32M24 4v32M12 8h4M12 14h4M12 20h4M24 8h4M24 14h4M24 20h4"/><rect x="14" y="22" width="12" height="9" rx="2" class="g WA"/><path class="l" d="m13 36 14-16"/>'),
    'd30': _m('<path class="l" d="M20 3v8M20 29v8" stroke-dasharray="4 4"/><ellipse cx="20" cy="20" rx="5" ry="8" class="BA"/><path class="l" d="M6 3v34M34 3v34"/>'),
    'd50': _m('<rect x="4" y="4" width="32" height="32" rx="3" class="l"/><path class="BA" d="m11 17 7-6 4 4 8-3-2 8 3 7-9-1-5 4-3-7-5-1Z"/>'),
})


def _t(zag, *teksty):
    return ('<h4>' + zag + '</h4>' if zag else '') + ''.join('<p>' + x + '</p>' for x in teksty if x)


def _ul(p):
    return '<ul>' + ''.join('<li>' + x + '</li>' for x in p) + '</ul>'


def _c(cls):
    """Цвет - класс с приставкой: просто .wa или .ok у курсов уже заняты (окно WhatsApp, верный ответ)."""
    return 'c-' + cls if cls in ('ok', 'st', 'wa', 'ba') else cls


def ZN(cls, t):
    """Метка-пилюля: ZN('ok', 'порядок А')."""
    return '<span class="zn ' + _c(cls) + '">' + t + '</span>'


def TRI(*punkty):
    """Рисунки с подписью в ряд: (рисунок, заголовок, текст…). Два пункта - в две колонки."""
    return ('<ul class="k k-tri' + (' dva' if len(punkty) in (2, 4) else '') + '">'
            + ''.join('<li>' + RIS[p[0]] + '<div>' + _t(*p[1:]) + '</div></li>' for p in punkty) + '</ul>')


def PAN(cls, zag, *teksty, spisok=(), ris=None, vnutri=False, ramka=False):
    """Цветная плашка: ok / st / ba / wa / '' (серая)."""
    return ('<div class="' + ('' if vnutri else 'k ') + 'k-pan' + (' ' + _c(cls) if cls else '') + (' ram' if ramka else '') + '">'
            + (RIS[ris] if ris else '') + _t(zag, *teksty) + (_ul(spisok) if spisok else '') + '</div>')


def DVA(levo, pravo):
    """Две плашки рядом: каждая - словарь аргументов PAN."""
    f = lambda d: PAN(d['cls'], d['zag'], *d.get('teksty', ()), spisok=d.get('spisok', ()), ris=d.get('ris'), vnutri=True, ramka=d.get('ramka', False))
    return '<div class="k k-dva">' + f(levo) + f(pravo) + '</div>'


def PUT(cls, *shagi):
    """Путь по шагам с номерами: (рисунок, заголовок, текст…)."""
    return ('<ol class="k k-put ' + _c(cls) + '">'
            + ''.join('<li>' + (RIS[s[0]] if s[0] else '') + '<div>' + _t(*s[1:]) + '</div></li>' for s in shagi) + '</ol>')


def LENTA(*stupeni):
    """Портновская лента: (метка, рисунок, заголовок, пилюля, примеры)."""
    return ('<ul class="k k-lenta">'
            + ''.join('<li><span class="m">' + m + '</span>' + RIS[r] + '<div class="t"><h4>' + z + '</h4>' + zn + '<p>' + t + '</p></div></li>'
                      for m, r, z, zn, t in stupeni) + '</ul>')


def SHKALA(*otrezki):
    """Отрезки срока или процента по порядку: (цвет, метка, текст…)."""
    return ('<ul class="k k-shkala">'
            + ''.join('<li class="' + _c(o[0]) + '"><span class="n">' + o[1] + '</span>' + _t('', *o[2:]) + '</li>' for o in otrezki) + '</ul>')


def CHAT(zag, *msg, shablon=''):
    """Переписка: (чьё: 'ya' - пишете вы, '' - вам, текст, с фото или без)."""
    return ('<div class="k k-chat"><p class="kto">' + zag + '</p>'
            + ''.join('<div class="k-msg' + (' ' + k if k else '') + '"><p>' + t + '</p>' + (RIS['foto'] if f else '') + '</div>' for k, t, f in msg)
            + ('<p class="k-shab">' + shablon + '</p>' if shablon else '') + '</div>')


def CHEK(rukoy, *teksty):
    """Чек с записью от руки и пояснение рядом."""
    return ('<div class="k k-chek"><div class="bum"><i></i><i></i><i></i>' + ''.join('<p>' + r + '</p>' for r in rukoy)
            + '</div><div>' + ''.join('<p>' + t + '</p>' for t in teksty) + '</div></div>')


def RAS(*stroki):
    """Разбор примеров: (что нашли, как считаем, итог, пилюля)."""
    return ('<ul class="k k-ras">' + ''.join('<li><div>' + _t(a, b) + '</div><div class="it"><span>' + i + '</span>' + zn + '</div></li>'
                                             for a, b, i, zn in stroki) + '</ul>')


def NET(zag, *punkty):
    return '<div class="k k-net c-ba"><h4>' + zag + '</h4>' + _ul(punkty) + '</div>'


def DA(zag, *punkty):
    return '<div class="k k-da c-ok"><h4>' + zag + '</h4>' + _ul(punkty) + '</div>'


def LESTNICA(*pravila):
    """Ступени 10-20-30-50 и стрелка на одну вверх; рядом правила (заголовок, текст)."""
    st = ''.join('<rect class="g ' + _c(c) + '" x="' + str(6 + i * 62) + '" y="' + str(y) + '" width="58" height="' + str(150 - y) + '" rx="3"/><text x="' + str(35 + i * 62) + '" y="' + str(y + 24) + '">' + p + '</text>'
                 for i, (p, y, c) in enumerate((('10&nbsp;%', 112, 'ok'), ('20&nbsp;%', 84, 'ok'), ('30&nbsp;%', 56, 'st'), ('50&nbsp;%', 28, 'st'))))
    return ('<div class="k k-lest"><svg viewBox="0 0 258 156" aria-hidden="true">' + st
            + '<path class="l wl" d="M95 76C98 42 118 30 150 42m0 0-9-8m9 8-11 5"/><text x="112" y="24">+1</text></svg><div>' + ''.join('<div class="pr">' + _t(*p) + '</div>' for p in pravila) + '</div></div>')


def SHEMA(start, vetki, dorA, dorB, obshchee='', stop=''):
    """Схема «что делать, если»: ветки (заголовок, пояснение, 'A' | 'B' | метка без дороги), две дороги внизу."""
    v, byloA, byloB = '', False, False
    for z, p, k in vetki:
        cl = []
        if k == 'A' and not byloA:
            cl, byloA = ['a1'], True
        elif byloA:
            cl = ['a']
        if k == 'B' and not byloB:
            cl, byloB = cl + ['b1'], True
        elif byloB:
            cl = cl + ['b']
        zn = '<em class="c-ok">А</em>' if k == 'A' else '<em class="c-st">Б</em>' if k == 'B' else '<em class="nol">' + k + '</em>'
        v += '<li' + (' class="' + ' '.join(cl) + '"' if cl else '') + '><div>' + _t(z, p) + '</div>' + zn + '</li>'
    dor = lambda c, d: '<div class="' + _c(c) + '"><h4>' + d[0] + '</h4><ol>' + ''.join('<li>' + x + '</li>' for x in d[1:]) + '</ol></div>'
    return ('<div class="k k-shema"><p class="start">' + start + '</p><ul class="vet">' + v + '</ul>'
            '<div class="lin"><i class="la"></i><i class="la2"></i><i class="lb"></i><i class="lb2"></i></div>'
            '<div class="dor">' + dor('ok', dorA) + dor('st', dorB) + '</div>'
            + ('<p class="obsh">' + obshchee + '</p>' if obshchee else '') + ('<p class="stop">' + stop + '</p>' if stop else '') + '</div>')


def PAMYATKA_SSYLKA(imya, zag, tekst):
    """Карточка-ссылка из курса на памятку platforma/pamyatki/<имя>.html (язык подставляет сборка казахской копии)."""
    return ('<a class="k k-pamyatka" href="../pamyatki/' + imya + '.html" target="_blank" rel="noopener">' + RIS['listok'].replace('0 0 64 56', '10 0 44 56')
            + '<div>' + _t(zag, tekst) + '</div></a>')
