# -*- coding: utf-8 -*-
"""Переделка подачи курса конспектом: правила прежние, меняется только вид. Проверяет, что ничего не потерялось и не добавилось.

  python podacha.py bylo   <курс> [шаг]      - прежний шаг (до переделки) читаемым текстом
  python podacha.py sverka <курс>            - было/стало без нейросети: числа, «цитаты», ссылки, видео, окна, полные тексты; вопросы и банк те же
  python podacha.py ai     <курс> [шаг …]    - было/стало моделью (deepseek, копейки): что потеряно, искажено, добавлено; отвечает ли шаг на вопросы банка
  python podacha.py snimki <курс> [шаг …]    - снимки шагов на телефоне (папка SNIMKI), проверка вылета за край на 320, 375 и 1100
       --kk казахская копия, --shir 1100 снимать шире, --tema dark тёмная тема
  python podacha.py perevod <курс>           - перевести новые строки на казахский (gemini) и вычитать другой моделью (gpt), kk-kursy/kk/<курс>.json
  python podacha.py redakciya <курс> …       - поднять редакцию (дата сегодня), прежнюю - в список прежних, отметить «только подача» в oformlenie.json

«Было» - страница из git: последний коммит, где в шагах ещё нет блоков конспекта."""
import collections, difflib, functools, glob, http.server, importlib.util, io, json, os, re, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import date

sys.stdout.reconfigure(encoding='utf-8')
O = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.dirname(O)
PL = os.path.join(O, 'platforma')
SNIMKI = os.path.join(tempfile.gettempdir(), 'fbsm-snimki')
defis = lambda s: s.replace('—', '-').replace('–', '-')
S_NB = lambda s: re.sub(r'(?<=\d) (?=\d{3}(?!\d)|[%₸])', '\u00a0', s)


def razbor(src, nb=False):
    r = subprocess.run(['node', os.path.join(O, 'izmeneniya', 'shagi.js')], input=src.encode('utf-8'), capture_output=True)
    d = json.loads(r.stdout.decode('utf-8') if nb else r.stdout.decode('utf-8').replace('\u00a0', ' '))
    assert not d['error'], d['error']
    return d


def bank(src):
    i = src.index('var BANK = [') + 11
    kod = 'let s="";process.stdin.on("data",c=>s+=c).on("end",()=>{const v=require("vm");const m=s.match(/\\n\\s*\\];/);process.stdout.write(JSON.stringify(v.runInNewContext("("+s.slice(0,m.index+m[0].length-1)+")",{PHONE:""})))})'
    r = subprocess.run(['node', '-e', kod], input=src[i:].encode('utf-8'), capture_output=True)
    return json.loads(r.stdout.decode('utf-8'))


def nyne(k):
    return io.open(os.path.join(PL, 'kurs', k + '.html'), encoding='utf-8').read()


@functools.lru_cache(None)
def bylo(k):
    f = 'platforma/kurs/' + k + '.html'
    g = lambda *a: subprocess.run(['git', '-C', O, *a], capture_output=True, check=True).stdout.decode('utf-8')
    for c in g('log', '--format=%h', '-n', '40', '--', f).split():
        t = g('show', c + ':' + f)
        if 'class=\\"k ' not in t:
            return t
    raise SystemExit('нет прежней редакции без конспекта: ' + k)


def tekst(h):
    h = re.sub(r'<svg.*?</svg>', ' ', h, flags=re.S)
    h = re.sub(r'</(?:p|li|h3|h4|td|th|tr|div|summary|span|button)>|<br>', '\n', h)
    h = re.sub(r'<[^>]+>', '', h).replace('&nbsp;', ' ').replace('\xa0', ' ').replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')
    return '\n'.join(x.strip() for x in defis(h).split('\n') if x.strip())


OCHISTKA = re.compile(r'<details class="docfull".*?</details>', re.S)
CHISLO = re.compile(r'\d+(?:[  ]\d{3})*(?:[.,:]\d+)*')
CITATA = re.compile(r'«[^»]{2,80}»')
MEDIA = re.compile(r'(?:src|href|data-[a-z]+|poster|id)="([^"]+)"')
osn = lambda s: [w[:5] for w in re.findall(r'[а-яёa-z0-9]{4,}', s.lower().replace('ё', 'е'))]


def sverka(k):
    a, b = bylo(k), nyne(k)
    A, B, plohо = razbor(a), razbor(b), 0
    if len(A['steps']) != len(B['steps']):
        print('✗ шагов было', len(A['steps']), 'стало', len(B['steps'])); plohо += 1
    if A['key'] != B['key']:
        print('✗ ключ прогресса другой'); plohо += 1
    na, nb = json.loads(defis(json.dumps(bank(a), ensure_ascii=False))), bank(b)
    if na != nb:
        print('✗ банк экзамена изменился: было', len(na), 'стало', len(nb)); plohо += 1
    vse_stalo = ' '.join(tekst(s['html']) for s in B['steps'])
    for n, (x, y) in enumerate(zip(A['steps'], B['steps'])):
        zam = []
        for p in ('rail', 'title', 'q'):
            if defis(x[p]) != y[p]:
                zam.append('изменилось поле ' + p)
        for m, kto in ((OCHISTKA, 'полный текст (docfull)'), (re.compile(r'<iframe.*?</iframe>', re.S), 'окно iframe'), (re.compile(r'<video.*?</video>', re.S), 'видео')):
            if [defis(z) for z in m.findall(x['html'])] != m.findall(y['html']):
                zam.append('изменился или пропал: ' + kto)
        hx, hy = OCHISTKA.sub('', x['html']), OCHISTKA.sub('', y['html'])
        net = collections.Counter(MEDIA.findall(hx)) - collections.Counter(MEDIA.findall(hy))
        if net:
            zam.append('нет ссылок/медиа: ' + ', '.join(net))
        tx, ty = tekst(hx), tekst(hy)
        nr = lambda s: s.replace(' ', '').replace(' ', '')
        for r, kto in ((CHISLO, 'числа'), (CITATA, 'цитаты')):
            ux, uy = {nr(z) for z in r.findall(tx)}, {nr(z) for z in r.findall(ty)}
            if ux - uy:
                zam.append('ПРОПАЛИ ' + kto + ': ' + ', '.join(sorted(ux - uy)))
            if uy - ux:
                zam.append('появились ' + kto + ': ' + ', '.join(sorted(uy - ux)))
        est, slabo = set(osn(ty)), []
        for f in re.split(r'(?<=[.!?;:])\s+|\n', tx):
            w = osn(f)
            if len(w) >= 3 and sum(z in est for z in w) / len(w) < .6:
                slabo.append(f)
        print(f'--- шаг {n} «{y["rail"]}»: знаков {len(tx)} → {len(ty)}, блоков конспекта {y["html"].count(chr(34) + "k ")}, таблиц {hy.count("<table")}')
        for z in zam:
            print('  ✗', z); plohо += 1
        for f in slabo:
            print('  ? почти нет в новом шаге:', f[:220])
    print('ИТОГ:', 'замечаний нет' if not plohо else f'замечаний {plohо}')
    return plohо


def shlyuz():
    p = os.path.join(R, 'supabase', 'functions', 'attestaciya', 'bank_ekzamen_sobrat.py')
    s = importlib.util.spec_from_file_location('b', p)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


SYS_AI = """Ты проверяешь переделку шага учебного курса для сотрудников магазина одежды: БЫЛО (сплошной текст) и СТАЛО (короткий конспект, рисунков в тексте не видно). Правила должны остаться прежними.
Найди только существенное:
- poteryano: правило, условие, срок, сумма, исключение, запрет, кто отвечает - было, а в СТАЛО этого нет ни в каком виде;
- iskazheno: в СТАЛО смысл другой (другое условие, другой срок, другой ответственный, перепутано можно и нельзя, порядок действий);
- dobavleno: в СТАЛО есть правило или факт, которого не было в БЫЛО;
- bez_otveta: номера вопросов, на которые по тексту СТАЛО нельзя ответить верно указанным ответом (а по БЫЛО можно).
Сокращение слов, перестановка, другой заголовок, убранные повторы и вводные фразы - НЕ ошибка, о них не пиши. Не уверен - не пиши.
Ответ - только JSON-массив из одного объекта: [{"poteryano":["..."],"iskazheno":["..."],"dobavleno":["..."],"bez_otveta":[1,2]}], пустые списки, если всё в порядке. В каждом замечании - короткая цитата."""


def ai(k, shagi):
    S, A, B = shlyuz(), razbor(bylo(k))['steps'], razbor(nyne(k))['steps']
    bk = bank(nyne(k))

    def odin(n):
        vop = [{'n': i, 'vopros': q['q'], 'vernyy_otvet': q['o'][q['r']]} for i, q in enumerate(bk) if q['s'] == n]
        c = lambda h: tekst(OCHISTKA.sub('', h))
        zad = 'БЫЛО:\n' + c(A[n]['html']) + '\n\nСТАЛО:\n' + c(B[n]['html']) + '\n\nВОПРОСЫ ЭКЗАМЕНА ПО ШАГУ:\n' + json.dumps(vop, ensure_ascii=False)
        for popytka in range(4):
            try:
                o, _, _ = S.ask_model({'prompt': zad, 'system': SYS_AI, 'provider': 'deepseek', 'model': 'deepseek-chat', 'temperature': 0, 'max_tokens': 3000,
                                       'note': 'Обучение FBSM: конспект против прежнего шага, курс ' + k, 'project': 'FBSM'})
                return n, S.json_iz(o)[0]
            except Exception as e:
                time.sleep(8 * (popytka + 1)); osh = str(e)[:150]
        return n, {'sboy': osh}
    plohie = 0
    with ThreadPoolExecutor(4) as p:
        for n, r in p.map(odin, shagi or range(len(B))):
            z = {a: b for a, b in r.items() if b}
            print(f'шаг {n} «{B[n]["rail"]}»:', 'чисто' if not z else '')
            for a, b in z.items():
                plohie += 1
                for x in (b if isinstance(b, list) else [b]):
                    print('   ', a + ':', (str(x) + ' ' + bk[x]['q'] + ' → ' + bk[x]['o'][bk[x]['r']]) if a == 'bez_otveta' and isinstance(x, int) and x < len(bk) else x)
    return plohie


def ochered(mest=3):
    """Не больше трёх браузеров со снимками одновременно на весь ноутбук. Замок снимает сама Windows,
    когда процесс закончился, поэтому после сбоя он не остаётся."""
    import msvcrt
    os.makedirs(SNIMKI, exist_ok=True)
    while True:
        for i in range(mest):
            z = open(os.path.join(SNIMKI, f'.zamok{i}'), 'a+')
            try:
                z.seek(0); msvcrt.locking(z.fileno(), msvcrt.LK_NBLCK, 1); return z
            except OSError:
                z.close()
        time.sleep(0.5)


def snimki(k, shagi, kk=False, shir=375, tema='light'):
    from PIL import Image
    from playwright.sync_api import sync_playwright
    zamok = ochered()   # держится до конца работы скрипта

    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=PL))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    put = os.path.join(SNIMKI, k + ('-kk' if kk else '')); os.makedirs(put, exist_ok=True)
    d = razbor(nyne(k + ('.kk' if kk else '')), nb=True); key, H = d['key'], d['steps']; vsego = len(H)
    u = f'http://127.0.0.1:{srv.server_port}/kurs/{k}{".kk" if kk else ""}.html?l={"kk" if kk else "ru"}'
    plohо = 0

    with sync_playwright() as p:   # один браузер на все ширины: памяти втрое меньше
        b = p.chromium.launch()
        for w in dict.fromkeys((320, 375, 1100, shir)):
            c = b.new_context(viewport={'width': w, 'height': 800}, color_scheme=tema, device_scale_factor=1.3 if w < 500 else 1); g = c.new_page()
            g.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url else r.abort())
            g.on('pageerror', lambda e: print('  ✗ ошибка страницы:', str(e)[:160]))
            g.goto(u)   # страница открывается один раз, шаги подставляются в её же карточку: вид тот же, а быстро
            g.evaluate("([k])=>localStorage.setItem(k,JSON.stringify({step:0,unlocked:0,exam:null,answers:[],done:false,cert:null,name:''}))", [key])
            g.goto(u, wait_until='domcontentloaded')
            g.add_style_tag(content='#stage .check,#stage .check~*{display:none!important}')
            for i in (shagi or range(vsego)):
                g.evaluate("([z,h])=>{const c=document.querySelector('#stage .card');c.querySelector('h2').textContent=z;c.querySelector('h2').nextElementSibling.innerHTML=h}", [H[i]['title'], H[i]['html']])
                g.wait_for_timeout(400 if '<iframe' in H[i]['html'] else 30)
                m = g.evaluate("()=>({sw:document.documentElement.scrollWidth,o:[...document.querySelectorAll('#stage .k, #stage .k *')].filter(e=>e.scrollWidth>e.clientWidth+1&&getComputedStyle(e).display!=='inline'&&!e.closest('svg')&&!e.matches('.k-put, .k-put > li')).map(e=>e.className+': '+e.textContent.slice(0,50))})")
                if m['sw'] > w or m['o']:
                    plohо += 1; print(f'  ✗ ширина {w}, шаг {i}: не помещается', m)
                if w == shir:
                    f = os.path.join(put, f'{i:02d}-{w}{"-dark" if tema == "dark" else ""}.png')
                    g.locator('#stage').screenshot(path=f)
                    im = Image.open(f).convert('RGB')   # длинный снимок телефона - колонками, чтобы читалось
                    if w < 500 and im.height > 1300:
                        kol = -(-im.height // 1300); s = Image.new('RGB', (kol * (im.width + 14), 1300), '#888')
                        for q in range(kol):
                            s.paste(im.crop((0, q * 1300, im.width, min(im.height, (q + 1) * 1300))), (q * (im.width + 14), 0))
                        s.save(f)
            c.close()
        b.close()
    print('снимки:', put, '| не помещается:', plohо)
    return plohо


SYS_KK = """Переведи с русского на казахский строки учебного курса для сотрудников сети магазинов одежды FBSM (Казахстан). Простой живой литературный казахский, понятный продавцу, обращение на «сіз», смысл один в один: сроки, суммы, условия, кто отвечает.
Теги <strong>, </strong>, <br>, <a …>, </a> и сущности &nbsp; оставь на своих местах без изменений. Бренды, адреса, числа, названия программ, названия кнопок и чатов, которые в примерах оставлены по-русски, - оставь так же. Строка - кусок экрана: заголовок остаётся коротким. Только дефис «-», без длинных тире. Кавычки внутри - только «». Знак ₸ пишется после числа.
К строкам приложены примеры прежнего перевода этого же курса - держись их слов и названий.
Ответ - только JSON-массив без пояснений: [{"id":1,"kk":"..."}]"""
SYS_KK2 = """Ты редактор казахского языка. Даны строки учебного курса для продавцов магазина одежды: русский текст ru и казахский перевод kk. Проверь точность смысла (сроки, суммы, условия, отрицания, кто что делает) и грамотность. Стиль не переписывай: исправляй только ошибки смысла, грамматики и явно неестественные слова. Теги <strong>, <br>, &nbsp; и названия на русском в кавычках сохраняй.
Ответ - только JSON-массив без пояснений и только по строкам с ошибкой: [{"id":1,"kk":"исправленный перевод"}]. Ошибок нет - []"""


def perevod(k):
    S = shlyuz()
    kkp = os.path.join(O, 'kk-kursy', 'kk', k + '.json')
    PY = [sys.executable, '-X', 'utf8', os.path.join(O, 'kk-kursy', 'kk_kurs.py')]
    staryy = json.load(io.open(kkp, encoding='utf-8'))
    subprocess.run(PY + ['perenesti', k], check=True)
    subprocess.run(PY + ['izvlech', k], check=True)
    nov = json.load(io.open(os.path.join(O, 'kk-kursy', 'ru', k + '.json'), encoding='utf-8')) + json.load(io.open(os.path.join(O, 'kk-kursy', 'ru', '_obshchie.json'), encoding='utf-8'))
    if not nov:
        print('новых строк нет'); return 0
    sp = importlib.util.spec_from_file_location('kk', PY[-1]); KK = importlib.util.module_from_spec(sp); sp.loader.exec_module(KK)
    pary = {}
    for a, b in {**staryy, **json.load(io.open(kkp, encoding='utf-8'))}.items():
        try:
            x, y = KK.TEG.split(defis(KK.raz(a))), KK.TEG.split(defis(KK.raz(b)))
        except ValueError:
            continue
        if len(x) == len(y):
            pary.update({p.strip(): q.strip() for p, q in zip(x[::2], y[::2]) if KK.KIR.search(p)})
    kl = [(p, set(osn(p))) for p in pary]

    def primery(stroka):
        w = set(osn(stroka))
        r = sorted(((len(w & o) / (1 + len(o)) ** .5, p) for p, o in kl if w & o), reverse=True)[:2]
        return [p for s, p in r if s > .4]
    kod = {i: s for i, s in enumerate(nov)}
    gotovo, pravok, st = {}, [], {'usd': 0.0, 'vyzovov': {}}

    def partiya(ids):
        pr = list(dict.fromkeys(p for i in ids for p in primery(kod[i])))[:40]
        zad = 'ПРИМЕРЫ ПРЕЖНЕГО ПЕРЕВОДА:\n' + '\n'.join(p + ' => ' + pary[p] for p in pr) + '\n\nСТРОКИ:\n' + json.dumps([{'id': i, 'ru': kod[i]} for i in ids], ensure_ascii=False)
        for popytka in range(6):
            try:
                o = S.gemini({'prompt': zad, 'system': SYS_KK, 'temperature': .1, 'max_tokens': 8000, 'note': 'Обучение FBSM: казахский конспекта, курс ' + k, 'project': 'FBSM'})
                return {x['id']: defis(x['kk']).strip() for x in S.json_iz(o) if x.get('id') in ids and x.get('kk')}
            except Exception as e:
                print('  перевод, повтор:', str(e)[:100], flush=True); time.sleep(10 * (popytka + 1))
        return {}
    teg = lambda s: re.findall(r'</?strong>|<br>|</?a\b[^>]*>|\d+', s)
    for krug in range(3):
        ost = [i for i in kod if i not in gotovo]
        gr = [ost[a:a + 25] for a in range(0, len(ost), 25)]
        with ThreadPoolExecutor(3) as p:
            for r in p.map(partiya, gr):
                gotovo.update({i: S_NB(v) for i, v in r.items() if collections.Counter(teg(v)) == collections.Counter(teg(kod[i])) or krug == 2})
    chisla = [i for i in gotovo if collections.Counter(teg(gotovo[i])) != collections.Counter(teg(kod[i]))]

    ne_vychitano, deneg_net = [], []

    def vychitka(ids):
        for popytka in range(0 if deneg_net else 4):
            try:
                return S.json_iz(S.platnyy(st, {'prompt': json.dumps([{'id': i, 'ru': kod[i], 'kk': gotovo[i]} for i in ids], ensure_ascii=False), 'system': SYS_KK2, 'provider': 'openai', 'model': 'gpt-5.6-sol',
                                                'max_tokens': 8000, 'extra': {'reasoning_effort': 'low'}, 'note': 'Обучение FBSM: вычитка казахского конспекта, курс ' + k, 'project': 'FBSM'}, 'gpt-5.6-sol'))
            except Exception as e:
                if 'openai вернул 429' in str(e) or 'дневной потолок' in str(e).lower():
                    deneg_net.append(1); break
                print('  вычитка, повтор:', str(e)[:100], flush=True); time.sleep(10 * (popytka + 1))
        ne_vychitano.extend(ids); return []
    ids = sorted(gotovo)
    with ThreadPoolExecutor(3) as p:
        for r in p.map(vychitka, [ids[a:a + 40] for a in range(0, len(ids), 40)]):
            for x in r:
                i = x.get('id')
                if i in gotovo and x.get('kk') and collections.Counter(teg(x['kk'])) == collections.Counter(teg(kod[i])):
                    pravok.append((kod[i], gotovo[i], defis(x['kk']).strip(), x.get('pochemu', ''))); gotovo[i] = defis(x['kk']).strip()
    d = json.load(io.open(kkp, encoding='utf-8'))
    d.update({kod[i]: S_NB(v) for i, v in gotovo.items()})
    io.open(kkp, 'w', encoding='utf-8', newline='\n').write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')
    # в словаре курса - только строки, которые есть в курсе сейчас (прежние остались в истории git)
    sl, ob = KK.slovar(k), KK.slovar('_')
    d = {s: sl[s] for s in dict.fromkeys(KK.stroki(KK.chitat(k))) if s in sl and sl[s] != ob.get(s)}
    io.open(kkp, 'w', encoding='utf-8', newline='\n').write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')
    io.open(os.path.join(SNIMKI, 'kk-pravki-' + k + '.txt'), 'w', encoding='utf-8').write('\n\n'.join('\n'.join(x) for x in pravok))
    f = os.path.join(SNIMKI, 'vychitka-' + k + '.json')   # вычитка у OpenAI не вышла (деньги, лимит): вычитывает Claude, потом «vychitano»
    if ne_vychitano:
        io.open(f, 'w', encoding='utf-8').write('[\n' + ',\n'.join(json.dumps({'id': i, 'ru': kod[i], 'kk': gotovo[i]}, ensure_ascii=False) for i in sorted(ne_vychitano)) + '\n]\n')
        print('  не вычитано строк:', len(ne_vychitano), '- в', f)
    net = [kod[i] for i in kod if i not in gotovo]
    print(f'{k}: новых строк {len(kod)}, переведено {len(gotovo)}, исправлено вычиткой {len(pravok)}, без перевода {len(net)}, расход {st["usd"]:.3f} $')
    for i in chisla:
        print('  ? числа или теги разошлись:', kod[i][:90], '=>', gotovo[i][:90])
    return len(net)


def vychitano(k):
    """Принять вычитку Claude: vychitka-<курс>-pravki*.json, список {id, kk} только исправленных строк; числа и теги - как в русской строке."""
    kkp = os.path.join(O, 'kk-kursy', 'kk', k + '.json'); d = json.load(io.open(kkp, encoding='utf-8'))
    bylo = {x['id']: x for x in json.load(io.open(os.path.join(SNIMKI, 'vychitka-' + k + '.json'), encoding='utf-8'))}
    teg = lambda s: collections.Counter(re.findall(r'</?strong>|<br>|</?a\b[^>]*>|\d+', s)); n = 0
    for f in sorted(glob.glob(os.path.join(SNIMKI, 'vychitka-' + k + '-pravki*.json'))):
        for x in json.load(io.open(f, encoding='utf-8')):
            b = bylo.get(x['id']); s = defis(x['kk']).strip()
            if b is None or (teg(s) != teg(b['ru']) and teg(s) != teg(b['kk'])):
                print('  ? не принято:', x['id'], s[:100]); continue
            if b['ru'] in d:
                d[b['ru']] = S_NB(s); n += 1
            else:
                print('  ? строки нет в словаре:', b['ru'][:80])
    io.open(kkp, 'w', encoding='utf-8', newline='\n').write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')
    print(f'{k}: строк на вычитке {len(bylo)}, исправлено {n}')
    return 0


def server():
    """Сайт обучения на своём порту; /bylo/kurs/… - та же страница до конспекта."""
    class T(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass

        def do_GET(self):
            if self.path.startswith('/bylo/'):
                self.path = self.path[5:]
                m = re.match(r'/kurs/([\w.-]+)\.html', self.path)
                if m:
                    b = bylo(m.group(1)).encode('utf-8')
                    self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8')
                    self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b); return
            super().do_GET()
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(T, directory=PL))
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    return srv


def sdavshiy(imena):
    """Сдал прежнюю редакцию - открыл новую: сертификат на месте, заново сдавать не просят
    (код в нём свой у каждой редакции, прежние коды остаются верными по VERSION_PREV)."""
    from playwright.sync_api import sync_playwright
    zamok = ochered()   # держится до конца работы скрипта
    srv = server(); plohо = 0
    with sync_playwright() as p:
        b = p.chromium.launch()
        for k in imena:
            for h in ('', '.kk'):
                key = razbor(nyne(k + h))['key']
                c = b.new_context(viewport={'width': 390, 'height': 800}); g = c.new_page()
                g.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url else r.abort())
                u = lambda ot: f'http://127.0.0.1:{srv.server_port}{ot}/kurs/{k}{h}.html?l={"kk" if h else "ru"}'
                g.goto(u('/bylo')); n = len(razbor(bylo(k + h))['steps'])
                g.evaluate("([k,n])=>localStorage.setItem(k,JSON.stringify({step:n,unlocked:n,exam:null,answers:[],done:false,cert:null,name:''}))", [key, n])
                g.goto(u('/bylo')); g.wait_for_selector('.qbox')
                g.evaluate("""k=>{const st=JSON.parse(localStorage.getItem(k));st.exam.forEach((q,i)=>document.querySelectorAll('.qbox')[i].querySelectorAll('button.opt')[q.o.findIndex(o=>o.right)].click());
                  [...document.querySelectorAll('#stage button')].find(b=>/Проверить ответы|Жауаптарды тексеру/.test(b.textContent)).click()}""", key)
                g.fill('#stage input[type=text]', 'Проверка Стенда'); g.wait_for_timeout(900)
                kod = lambda: g.evaluate("()=>[(document.querySelector('.codebox')||{}).textContent, !!document.querySelector('canvas.certimg'), JSON.parse(localStorage.getItem(Object.keys(localStorage).find(k=>/^fbsm-.*-v/.test(k)))).done]")
                do = kod(); g.goto(u('')); g.wait_for_timeout(700); po = kod()
                ok = all(do) and all(po); plohо += not ok
                print('✓' if ok else '✗', k + h, do, '→', po, flush=True); g.unroute_all(behavior='ignoreErrors'); c.close()
        b.close()
    print('сдавшие: страниц', 2 * len(imena), '| потеряли сертификат', plohо)
    return plohо


def proverka(imena):
    """Прохождение курса до сертификата (proverka_kursa.js), русская и казахская страницы, по четыре сразу.
    Красная строка сверяется с прежней страницей курса: «так было» - особенность старого движка, а не переделки."""
    srv = server()

    def progon(f, otkuda):
        key = razbor(io.open(os.path.join(PL, 'kurs', f), encoding='utf-8').read())['key']
        r = subprocess.run(['node', os.path.join(O, 'proverki', 'proverka_kursa.js'), f'http://127.0.0.1:{srv.server_port}{otkuda}/kurs/', f, key],
                           capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=300)
        v = (r.stdout + r.stderr).strip()
        return v, {re.sub(r'\d+', 'N', x.split('{')[0].split('[')[0]).strip() for x in v.split('\n') if x.startswith('✗')}, r.returncode

    def odin(f):
        v, kr, kod = progon(f, '')
        novoe = set(kr)
        for _ in range(3):   # вопросы экзамена случайные: прежнюю страницу проходим до трёх раз
            novoe -= progon(f, '/bylo')[1] if novoe else set()
        return f, kod == 0 or (kod == 1 and kr and not novoe), kr, v
    zad = [k + h for k in imena for h in ('.html', '.kk.html') if os.path.exists(os.path.join(PL, 'kurs', k + h))]
    plohо = 0
    with ThreadPoolExecutor(4) as p:
        for f, horosho, kr, v in p.map(odin, zad):
            plohо += not horosho
            print('✓' if horosho else '✗', f, '| строк с ✓:', v.count('✓'), '| так было и раньше: ' + '; '.join(kr) if horosho and kr else '')
            if not horosho:
                print(v[-1500:])
    print('прохождение: страниц', len(zad), '| с ошибкой', plohо)
    return plohо


def redakciya(imena):
    segodnya = date.today().strftime('%d.%m.%Y')
    sk = os.path.join(O, 'kursy-istochniki', 'sobrat_kurs.py'); ofo = os.path.join(O, 'izmeneniya', 'oformlenie.json')
    s = io.open(sk, encoding='utf-8', newline='').read(); of = json.load(io.open(ofo, encoding='utf-8'))
    for k in imena:
        m = re.search(r"\n    '" + re.escape(k) + r"': dict\(.*?version='(ред\.(\d+) · [\d.]+)', version_prev=\[", s, re.S)
        svoy = os.path.join(O, 'kursy-istochniki', k.replace('-', '_') + '_soderzhanie.py')   # META в самом модуле (жалобы, возвраты)
        if not m and os.path.exists(svoy):
            t = io.open(svoy, encoding='utf-8', newline='').read()
            m = re.search(r"version='(ред\.(\d+) · [\d.]+)',\s*version_prev=\[", t); assert m, svoy
            nov = f'ред.{int(m.group(2)) + 1} · {segodnya}'
            blok = m.group(0).replace(m.group(1), nov, 1) + "'" + m.group(1) + "'" + ('' if t[m.end()] == ']' else ', ')
            io.open(svoy, 'w', encoding='utf-8', newline='').write(t[:m.start()] + blok + t[m.end():])
        elif m:
            nov = f'ред.{int(m.group(2)) + 1} · {segodnya}'
            blok = m.group(0).replace("version='" + m.group(1) + "', version_prev=[", "version='" + nov + "', version_prev=['" + m.group(1) + "'" + ('' if s[m.end()] == ']' else ', '))
            s = s[:m.start()] + blok + s[m.end():]
        else:
            p = os.path.join(PL, 'kurs', k + '.html'); t = io.open(p, encoding='utf-8', newline='').read()
            m = re.search(r'var VERSION = "(ред\.(\d+) · [\d.]+)"', t); nov = f'ред.{int(m.group(2)) + 1} · {segodnya}'
            t = t.replace(m.group(0), 'var VERSION = "' + nov + '"', 1)
            t, n = re.subn(r'var VERSION_PREV = \[("?)', lambda x: 'var VERSION_PREV = ["' + m.group(1) + '"' + (', "' if x.group(1) else ''), t, count=1)
            assert n == 1
            io.open(p, 'w', encoding='utf-8', newline='').write(t)
        of.setdefault(k, [])
        if nov.split(' ')[0] not in of[k]:
            of[k].append(nov.split(' ')[0])
        print(k, m.group(1), '→', nov)
    io.open(sk, 'w', encoding='utf-8', newline='').write(s)
    io.open(ofo, 'w', encoding='utf-8', newline='\n').write('{\n' + ',\n'.join(' ' + json.dumps(a, ensure_ascii=False) + ': ' + json.dumps(b, ensure_ascii=False) for a, b in of.items()) + '\n}\n')


if __name__ == '__main__':
    a = sys.argv[1:]
    fl = {x for x in a if x.startswith('--')}
    zn = lambda f, d: a[a.index(f) + 1] if f in a else d
    shir, tema = int(zn('--shir', 375)), zn('--tema', 'light')
    p = [x for i, x in enumerate(a) if not x.startswith('--') and not (i and a[i - 1] in ('--shir', '--tema'))]
    os.makedirs(SNIMKI, exist_ok=True)
    if p[0] == 'bylo':
        for n, s in enumerate(razbor(bylo(p[1]))['steps']):
            if len(p) < 3 or n in map(int, p[2:]):
                print(f'\n===== шаг {n} · {s["rail"]} · {s["title"]}\n' + re.sub(r'(</(?:p|ul|ol|div|h3|table|tr|details)>)', r'\1\n', OCHISTKA.sub('<!-- docfull: не трогать -->', s['html'])))
    elif p[0] == 'sverka':
        sys.exit(1 if sverka(p[1]) else 0)
    elif p[0] == 'ai':
        ai(p[1], [int(x) for x in p[2:]])
    elif p[0] == 'snimki':
        sys.exit(1 if snimki(p[1], [int(x) for x in p[2:]], '--kk' in fl, shir, tema) else 0)
    elif p[0] == 'perevod':
        sys.exit(1 if perevod(p[1]) else 0)
    elif p[0] == 'vychitano':
        vychitano(p[1])
    elif p[0] == 'sdavshiy':
        sys.exit(1 if sdavshiy(p[1:]) else 0)
    elif p[0] == 'proverka':
        sys.exit(1 if proverka(p[1:]) else 0)
    elif p[0] == 'redakciya':
        redakciya(p[1:])
