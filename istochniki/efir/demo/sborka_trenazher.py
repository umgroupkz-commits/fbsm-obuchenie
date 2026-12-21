# -*- coding: utf-8 -*-
"""Тренажёр курса «Окно подтверждения заказов с эфира».

Как у тренажёра программы учёта продаж: страницы не рисуются «похожими»,
а снимаются с настоящего окна (live.php из репозитория бота), запущенного на
стенде с выдуманными данными (demo/chatplace-bridge/lib_liveorders.php).
Поменялось окно — прогоните сборку, тренажёр подтянет его сам.

Запуск:  python sborka_trenazher.py <папка php бота> <куда положить efir-tren>
Нужен Docker (образ php:8.3-cli).
"""
import io, json, os, re, shutil, subprocess, sys
from urllib.parse import parse_qs, quote, urlsplit, unquote
import html as H

ZDES = os.path.dirname(os.path.abspath(__file__))
PHP, OUT = sys.argv[1], sys.argv[2]

FILTERS = ['wait', 'kaspi', 'halyk', 'nobank', 'correct', 'attention', 'notmine', 'cancel',
           'pay_kaspi', 'pay_halyk', 'pay_nobank', 'paid', 'ship', 'ship_pickup', 'ship_post', 'ship_nodlv',
           'shipped', 'shipped_pickup', 'shipped_post', 'shipped_nodlv', 'hold',
           'st_ready', 'st_multi', 'st_check', 'st_nowa', 'st_sent', 'st_changed', 'failed', 'st_deleted']
D = '2026-10-14'
urls = {'list': f'?d={D}&s=*', 'open': '?d=open&s=*', 'holds': '?v=holds', 'tracks': '?v=tracks', 'pickup': '?v=pickup',
        # «🏷 Бланки» (21.12): партия до создания бланков и после
        'blanks': '?v=blanks&b=12&m=%s', 'blanks-ok': '?v=blanks&b=12&ok=1&m=%s'}
urls['blanks'] %= quote('Добавлено строк: 2. Проверьте адреса и нажмите «Создать бланки».')
urls['blanks-ok'] %= quote('Создано бланков: 1.')
urls.update({'f-' + f: f'?d={D}&s=*&f={f}' for f in FILTERS})
# «Из чата, нет в 1С» (14.12): окно догружает блок отдельным запросом - снимаем его и вставляем в страницы.
urls['chats'] = f'?d={D}&s=*&chats=1'
io.open(os.path.join(ZDES, 'urls.json'), 'w', encoding='utf-8').write(json.dumps(urls))

def win(p):
    return subprocess.run(['cygpath', '-w', p], capture_output=True, text=True).stdout.strip() if p.startswith('/') else p

raw = os.path.join(ZDES, 'raw')
shutil.rmtree(raw, ignore_errors=True)
PHP_EXE = os.environ.get('PHP_EXE', '')
if PHP_EXE:
    # Без Docker (Acer, 20.10): портативный PHP. Демо-заглушка берёт настоящий класс из
    # /app/lib_liveorders.php — на Windows это C:\app, туда кладём файлы бота.
    import time, urllib.request
    os.makedirs('C:/app', exist_ok=True)
    for fn in os.listdir(PHP):
        if fn.endswith('.php'):
            shutil.copy(os.path.join(PHP, fn), os.path.join('C:/app', fn))
    site = os.path.join(ZDES, 'site', 'orders')
    os.makedirs(site, exist_ok=True)
    shutil.copy(os.path.join(PHP, 'live.php'), os.path.join(site, 'live.php'))
    srv = subprocess.Popen([PHP_EXE, '-S', '127.0.0.1:8090', '-t', os.path.join(ZDES, 'site')],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)  # не PIPE: непрочитанный журнал вешает сервер
    time.sleep(1.5)
    os.makedirs(raw, exist_ok=True)
    bad = []
    try:
        for name, q in urls.items():
            h = urllib.request.urlopen('http://127.0.0.1:8090/orders/live.php' + q.replace('*', '%2A'), timeout=60).read().decode('utf-8')
            io.open(os.path.join(raw, name + '.html'), 'w', encoding='utf-8', newline='\n').write(h)
            if re.search(r'(Warning|Fatal error|Notice|Deprecated)', re.sub(r'<[^>]+>', ' ', h)):
                bad.append(name)
    finally:
        srv.terminate()
    assert not bad, ('ошибки PHP на страницах', bad)
else:
    r = subprocess.run(['docker', 'run', '--rm', '--network', 'none', '-v', win(PHP) + ':/app', '-v', win(ZDES) + ':/d',
                        'php:8.3-cli', 'sh', '/d/snap.sh'], capture_output=True, text=True, encoding='utf-8',
                       env=dict(os.environ, MSYS_NO_PATHCONV='1'))
    bad = [l for l in r.stdout.splitlines() if 'ОШИБКИ' in l]
    assert r.returncode == 0 and not bad, (r.stdout[-2000:], r.stderr[-2000:])
del urls['chats']
names = set(urls)
CHATS = io.open(os.path.join(raw, 'chats.html'), encoding='utf-8').read()
assert CHATS.count('class="chr"') == 4, 'блок «Из чата, нет в 1С» не снялся'


def target(q):
    """Ссылка окна «?…» → файл тренажёра (или '' — такой страницы нет)."""
    p = {k: v[0] for k, v in parse_qs(q.lstrip('?')).items()}
    if 'receipt' in p:
        return 'chek.svg'
    if 'export' in p or 'join' in p:
        return ''
    if p.get('v') == 'blanks':
        if 'pdf' in p or 'one' in p:
            return '#pdf'
        return '' if 'xl' in p or 'b' in p else 'blanks.html'
    if p.get('v') in ('holds', 'tracks', 'pickup'):
        return p['v'] + '.html'
    if p.get('d') == 'open':
        return 'open.html'
    f = p.get('f', '')
    if f:
        return 'f-' + f + '.html' if ('f-' + f) in names else ''
    return 'list.html'


def fix(page, h):
    # другое имя блока: иначе скрипт окна попробует догрузить его с сервера
    h = re.sub(r'<div id="chatsBox"[^>]*></div>', lambda m: '<div id="chatsTren">' + CHATS + '</div>', h)
    def href(m):
        q = H.unescape(m.group(1))
        t = target(q)
        if t == '#pdf':
            return 'href="#" data-tren="pdf"'
        return 'href="%s"' % t if t else 'href="#" data-tren="none"'
    h = re.sub(r'href="(\?[^"]*)"', href, h)
    # переписка в Битриксе и ссылки «диалог» — в тренажёре не открываются
    h = re.sub(r'href="https?://[^"]*(?:IM_DIALOG|open\.php)[^"]*"', 'href="#" data-tren="dialog"', h)
    # «Кто» — уже вписан
    h = re.sub(r'(name="who"[^>]*value=")(")', r'\1Ученик\2', h)
    # автообновление сбросило бы задание: без отпечатка окно не опрашивает сервер (22.10),
    # старая перезагрузка раз в 2 минуты - для страниц, снятых до 22.10
    h = re.sub(r' data-stamp="[^"]*"', '', h)
    h = h.replace('}, 120000);', '}, 864000000);')
    # файл для post-blank: в тренажёре скачивать нечего, остальная проверка кнопки настоящая
    h = h.replace("location.href = u.toString();\n});\n['dlvpick'", "alert('Здесь в настоящем окне начнётся загрузка файла для post-blank.');\n});\n['dlvpick'")
    if page.startswith('blanks'):
        # подключение к Казпочте видит только полный доступ - ученику оно не нужно
        h, n = re.subn(r'<details class="filters"[^>]*>\s*<summary>⚙ Подключение к Казпочте.*?</details>', '', h, flags=re.S)
        assert n == 1, 'настройки Казпочты не вырезались'
        a = 'location.replace(u.toString());\n    }\n    (function step()'
        assert h.count(a) == 1, 'переход после создания бланков не найден'
        h = h.replace(a, a.replace('u.toString()', "'blanks-ok.html' + location.search"))
    inj = '<link rel="stylesheet" href="tren.css">\n'
    h = h.replace('</head>', inj + '</head>', 1)
    h = h.replace('</body>', '<script>window.TREN_PAGE=%s;</script>\n<script src="tren.js"></script>\n</body>'
                  % json.dumps(page), 1)
    return h


os.makedirs(OUT, exist_ok=True)
for page in urls:
    h = io.open(os.path.join(raw, page + '.html'), encoding='utf-8').read()
    io.open(os.path.join(OUT, page + '.html'), 'w', encoding='utf-8', newline='\n').write(fix(page, h))
for f in ('tren.js', 'tren.css', 'chek.svg'):
    shutil.copy(os.path.join(ZDES, 'tren', f), os.path.join(OUT, f))
print('тренажёр собран:', OUT, len(urls), 'страниц')
