# -*- coding: utf-8 -*-
"""Сборщик курсов-страниц из содержания (модуль с SHAGI и BANK) по шаблону platforma/kurs/uvolnenie.html.

  python sobrat_kurs.py materialy        - собрать курс из materialy_soderzhanie.py

Что делает со шаблоном (как у «Стандарта продаж»): шаги и банк - из содержания (JSON), трудный
экзамен по кругу из всех шагов, при незачёте верные ответы не раскрываются, пауза-совет после
ZA_RAZ новых шагов подряд, блоки «Пример» / «Кейс» / «Разбор». Код сертификата считается
шаблоном из имени, даты, балла и VERSION - при новой редакции старую добавлять в VERSION_PREV.
Раньше сборщики лежали во временной папке и пропали при переезде - теперь живут здесь."""
import importlib, io, json, os, re, sys

sys.stdout.reconfigure(encoding='utf-8')
TUT = os.path.dirname(os.path.abspath(__file__))
KURSY = os.path.normpath(os.path.join(TUT, '..', 'platforma', 'kurs'))
sys.path.insert(0, TUT)

KURSY_META = {
    # Андрей 17.12.2026: «окно эфиров - чисто техническая часть, а проведение эфиров надо было в отдельный курс,
    # как у нас по технике продаж отдельно». Шаги и вопросы перенесены из «Окна эфира» ред.28 (шаги 11-15).
    'efir-vedenie': dict(
        modul='efir_vedenie_soderzhanie', fail='efir-vedenie.html', key='fbsm-efir-vedenie-v1', video=True,
        version='ред.1 · 17.12.2026', version_prev=[],
        title='Как вести эфир', eyebrow='FBSM · эфиры · техника продаж в прямом эфире',
        podpis='Как вести эфир', nazv='Продажа голосом, подготовка и разгон, показ вещи, честная продажа, ажиотаж и чат',
        tekst_kurs='Обучение «Как вести эфир» пройдено.\\n', tekst_prog='Программа: как вести эфир, ',
        exam=10, pass_=8, za_raz=5, min_v=4,
        lede='шагов о том, как продавать в прямом эфире: вы продаёте, а не показываете, подготовка, разгон и повторы, '
             'как показать вещь (замеры, ткань, швы, фурнитура), честная продажа и закадровая работа, ажиотаж и работа с чатом. '
             'В каждом шаге - видео основателя сети и вопрос. Как оформлять заказы в окне «Заказы» - отдельный курс «Окно подтверждения заказов с эфира». '
             'В конце экзамен: 10 вопросов, зачёт от 8, и сертификат.'),
    'materialy': dict(
        modul='materialy_soderzhanie', fail='materialy.html', key='fbsm-materialy-v1', video=True,
        version='ред.3 · 17.12.2026', version_prev=['ред.2 · 05.11.2026', 'ред.1 · 20.10.2026'],
        title='Материалы и одежда: что мы продаём', eyebrow='FBSM · товар · ткани и модели',
        podpis='Материалы и одежда', nazv='Волокна, полотна, модели, посадка, корейская бирка, уход, брак и наши бренды',
        tekst_kurs='Обучение «Материалы и одежда» пройдено.\\n', tekst_prog='Программа: материалы и одежда, ',
        exam=30, pass_=27, za_raz=5,
        lede='шагов о том, что мы продаём: волокна и полотна (двухнитка, трёхнитка, холодок, флис), модели и посадка, '
             'как читать корейскую бирку и значки ухода, зачем в составе синтетика, как говорить о бирке в эфире и в зале (с видео), пух, брак до продажи, уход и наши бренды. В каждом шаге - примеры '
             'и кейсы с разбором, после шага - вопрос. В конце трудный экзамен: 30 вопросов, зачёт от 27, и сертификат. '
             '<strong>Проходите частями, не больше 5 шагов за раз</strong>: курс запоминает, где вы остановились.'),
    'zarplata-upr': dict(
        modul='zarplata_upr_soderzhanie', fail='zarplata-upr.html', key='fbsm-zarplata-upr-v1',
        version='ред.7 · 17.12.2026', version_prev=['ред.6 · 10.12.2026', 'ред.5 · 26.11.2026', 'ред.1 · 22.10.2026', 'ред.2 · 02.11.2026', 'ред.3 · 03.11.2026', 'ред.4 · 10.11.2026'],
        title='Как считается зарплата управляющего', eyebrow='FBSM · деньги · управляющий',
        podpis='Зарплата управляющего', nazv='Оклад за смену, процент от выручки магазина, ступени плана, бонусы за чек и UPT',
        tekst_kurs='Обучение «Зарплата управляющего» пройдено.\\n', tekst_prog='Программа: зарплата управляющего, ',
        exam=10, pass_=8, za_raz=10,
        lede='шагов о том, как считается ваша зарплата: оклад за смену и отметка выхода, процент от выручки магазина и ступени плана, '
             'бонусы за средний чек и UPT, пример расчёта, где всё это видно в программе (с историей расчётного листа) и какие сообщения о плане присылает бот. После каждого шага - вопрос. '
             'В конце экзамен: 10 вопросов, зачёт от 8, и сертификат.'),
    'upravlyayushchiy': dict(
        modul='upravlyayushchiy_soderzhanie', fail='upravlyayushchiy.html', key='fbsm-upravlyayushchiy-v1',
        version='ред.39 · 17.12.2026', version_prev=['ред.38 · 17.12.2026', 'ред.37 · 15.12.2026', 'ред.36 · 15.12.2026', 'ред.35 · 15.12.2026', 'ред.34 · 15.12.2026', 'ред.33 · 14.12.2026', 'ред.32 · 10.12.2026', 'ред.31 · 10.12.2026', 'ред.30 · 10.12.2026', 'ред.29 · 10.12.2026', 'ред.28 · 10.12.2026', 'ред.27 · 10.12.2026', 'ред.26 · 10.12.2026', 'ред.25 · 10.12.2026', 'ред.24 · 10.12.2026', 'ред.23 · 09.12.2026', 'ред.22 · 09.12.2026', 'ред.21 · 08.12.2026', 'ред.20 · 08.12.2026', 'ред.19 · 03.12.2026', 'ред.18 · 03.12.2026', 'ред.17 · 03.12.2026', 'ред.16 · 26.11.2026', 'ред.15 · 24.11.2026', 'ред.14 · 22.11.2026', 'ред.13 · 19.11.2026', 'ред.12 · 19.11.2026', 'ред.11 · 17.11.2026', 'ред.10 · 11.11.2026', 'ред.9 · 11.11.2026', 'ред.8 · 10.11.2026', 'ред.7 · 10.11.2026', 'ред.1 · 27.10.2026', 'ред.2 · 02.11.2026', 'ред.3 · 03.11.2026', 'ред.4 · 05.11.2026', 'ред.5 · 10.11.2026', 'ред.6 · 10.11.2026'],
        title='Управляющий магазином FBSM', eyebrow='FBSM · регламент · управляющий',
        podpis='Управляющий магазином', nazv='Регламент работы управляющего магазином: роль, распорядок, контроль, команда, деньги, товар, покупатели, хозяйство, офис',
        tekst_kurs='Обучение «Управляющий магазином FBSM» пройдено.\\n', tekst_prog='Программа: регламент управляющего магазином, ',
        exam=30, pass_=27, za_raz=5,
        lede='шагов по регламенту работы управляющего магазином: роль и ответственный за день, утро и вечер, неделя и месяц, '
             'что контролировать, команда, скидки и товар, покупатели и жалобы клиентов, хозяйство и задания офиса, нештатные ситуации, права и допуск к работе, сообщения бота о плане. '
             'В шагах - кейсы с разбором и ссылки на обучалки, где показано, как делать. После шага - вопрос. В конце трудный экзамен: '
             '30 вопросов из всех тем, зачёт от 27, и сертификат. Экзамен - обязательное условие самостоятельной работы управляющего. '
             '<strong>Проходите частями, не больше 5 шагов за раз</strong>: курс запоминает, где вы остановились.'),
    'dostizheniya': dict(
        modul='dostizheniya_soderzhanie', fail='dostizheniya.html', key='fbsm-dostizheniya-v1', video=True,
        version='ред.9 · 24.11.2026', version_prev=['ред.8 · 24.11.2026', 'ред.7 · 12.11.2026', 'ред.6 · 10.11.2026', 'ред.5 · 10.11.2026', 'ред.4 · 10.11.2026', 'ред.3 · 10.11.2026', 'ред.2 · 03.11.2026', 'ред.1 · 29.10.2026'],
        title='Достижения и фибсимики', eyebrow='FBSM · программа достижений · бонусы',
        podpis='Достижения и фибсимики', nazv='Награды и антикубки, погода антирейтинга, фибсимики, скидка сотрудника, где всё смотреть',
        tekst_kurs='Обучение «Достижения и фибсимики» пройдено.\\n', tekst_prog='Программа: достижения и фибсимики, ',
        exam=15, pass_=12, za_raz=7,
        lede='шагов о программе достижений: какие бывают награды и сколько они приносят, антикубки и погода антирейтинга, '
             'фибсимики (1 фибсимик = 1 ₸ на покупку в магазинах FBSM), скидка сотрудника по погоде, где смотреть свой счёт '
             'и как собрать больше. После шага - вопрос. В конце экзамен: 15 вопросов, зачёт от 12, и сертификат.'),
    # Редакция регламента, по которой собран курс, - REGLAMENT в skidki_soderzhanie.py; там же порядок обновления.
    'skidki': dict(
        modul='skidki_soderzhanie', fail='skidki.html', key='fbsm-skidki-v1',
        version='ред.8 · 15.12.2026', version_prev=['ред.7 · 03.12.2026', 'ред.6 · 12.11.2026', 'ред.5 · 05.11.2026', 'ред.4 · 05.11.2026', 'ред.3 · 05.11.2026', 'ред.1 · 27.10.2026', 'ред.2 · 03.11.2026'],
        title='Ручные скидки FBSM', eyebrow='FBSM · регламент · касса',
        podpis='Ручные скидки', nazv='Регламент ручных скидок: три случая, чат «Ручные скидки», порядки А и Б, сбой акции, линейка брака, ответственность, акции и снижение цен',
        tekst_kurs='Обучение «Ручные скидки FBSM» пройдено.\\n', tekst_prog='Программа: регламент ручных скидок, ',
        exam=20, pass_=18, za_raz=5,
        lede='шагов по регламенту ручных скидок (ред. 6 от 12.11.2026) и регламенту акций и снижения цен: когда скидку можно дать, как записать её в чат «Ручные скидки», '
             'что делать самому, а что только после утверждения, сбой акции, линейка брака от 0 до 50 %, брак после покупки (жалоба клиента), кто платит за неправильную скидку и откуда вы узнаёте об акциях. '
             'В шагах - случаи из магазина с разбором, после шага - вопрос. В конце экзамен: 20 вопросов из всех тем, зачёт от 18, и сертификат. '
             '<strong>Проходите частями, не больше 5 шагов за раз</strong>: курс запоминает, где вы остановились.'),
    # Содержание и банк (26) - из документа «Курс «Списание товара» - содержание и назначения (29.10.2026)»; в шагах 2 и 6 банка по 3 вопроса (min_v).
    'spisanie': dict(
        modul='spisanie_soderzhanie', fail='spisanie.html', key='fbsm-spisanie-v1',
        version='ред.1 · 03.11.2026', version_prev=[],
        title='Списание товара', eyebrow='FBSM · регламент · товар',
        podpis='Списание товара', nazv='Списание, недостача и уценка, шесть видов списания, брак по шагам, карточка в Битрикс24, ответственность',
        tekst_kurs='Обучение «Списание товара» пройдено.\\n', tekst_prog='Программа: регламент списания товара, ',
        exam=10, pass_=8, za_raz=10, min_v=3,
        lede='шагов по регламенту списания: чем списание отличается от недостачи и уценки, шесть видов и кто подаёт заявку, '
             'брак по шагам, кража, маркетинг, нужды и порча, карточка в Битрикс24 и ответственность. После шага - вопрос. '
             'В конце экзамен: 10 вопросов, зачёт от 8, и сертификат. '
             'В магазинах Астаны управляющих нет: там, где написано «управляющий», это продавец на смене.'),
    'zayavka-tovar': dict(
        modul='zayavka_tovar_soderzhanie', fail='zayavka-tovar.html', key='fbsm-zayavka-tovar-v1',
        version='ред.15 · 17.12.2026', version_prev=['ред.14 · 15.12.2026', 'ред.13 · 08.12.2026', 'ред.12 · 08.12.2026', 'ред.11 · 03.12.2026', 'ред.10 · 01.12.2026', 'ред.9 · 01.12.2026', 'ред.8 · 01.12.2026', 'ред.7 · 26.11.2026', 'ред.6 · 26.11.2026', 'ред.5 · 24.11.2026', 'ред.4 · 19.11.2026', 'ред.3 · 19.11.2026', 'ред.2 · 19.11.2026', 'ред.1 · 19.11.2026'],
        title='Заявка на товар со склада', eyebrow='FBSM · программа · склад',
        podpis='Заявка на товар со склада', nazv='Заявка магазина на склад в программе: расчёт, правка, отправка, срок и балл, работа склада',
        tekst_kurs='Обучение «Заявка на товар со склада» пройдено.\\n', tekst_prog='Программа: заявка на товар со склада, ',
        exam=10, pass_=8, za_raz=10, min_v=3,
        lede='шагов по инструкции «Заявка на товар со склада»: как программа считает заявку, как её проверить и поправить, '
             'отправить или вернуть, срок до конца понедельника и балл, что делает склад. После шага - вопрос. '
             'В конце экзамен: 10 вопросов, зачёт от 8, и сертификат.'),
    'naiti-veshch': dict(
        modul='naiti_veshch_soderzhanie', fail='naiti-veshch.html', key='fbsm-naiti-veshch-v1',
        version='ред.6 · 17.12.2026', version_prev=['ред.5 · 03.12.2026', 'ред.4 · 01.12.2026', 'ред.3 · 26.11.2026', 'ред.2 · 26.11.2026', 'ред.1 · 26.11.2026'],
        title='Найти вещь', eyebrow='FBSM · программа · товар',
        podpis='Найти вещь', nazv='Экран «Найти вещь»: поиск по бирке и названию, цена и скидка 1С, наличие по размерам на складе и в магазинах',
        tekst_kurs='Обучение «Найти вещь» пройдено.\\n', tekst_prog='Программа: найти вещь, ',
        exam=10, pass_=8, za_raz=10, min_v=3,
        lede='шага по экрану «Найти вещь»: зачем он и где, как найти вещь по бирке, штрихкоду, артикулу или названию, '
             'как читать цену, скидку и таблицу наличия по размерам, фото, цену в Корее, продажи, приход и описание с сайта. После шага - вопрос. '
             'В конце экзамен: 10 вопросов, зачёт от 8, и сертификат.'),
    'zal-sklad': dict(
        modul='zal_sklad_soderzhanie', fail='zal-sklad.html', key='fbsm-zal-sklad-v1',
        version='ред.4 · 06.12.2026', version_prev=['ред.3 · 06.12.2026', 'ред.2 · 03.12.2026', 'ред.1 · 03.12.2026'],
        title='Зал и склад магазина', eyebrow='FBSM · магазин · порядок и продажи',
        podpis='Зал и склад магазина', nazv='Выкладка в зале, витрина, корзины, таблички, обход зала и порядок на складе магазина',
        tekst_kurs='Обучение «Зал и склад магазина» пройдено.\\n', tekst_prog='Программа: зал и склад магазина, ',
        exam=18, pass_=15, za_raz=5,
        lede='коротких шагов со схемами: план зала, рейлы, стопки и столы, витрина и манекены, корзины и вещи с дефектом, '
             'ценники и таблички, приход и обход зала, склад магазина. Правила действуют с 14 декабря 2026 года. '
             'В шагах - случаи с разбором, после шага - вопрос. В конце экзамен: 18 вопросов, зачёт от 15, и сертификат. '
             '<strong>Проходите частями, не больше 5 шагов за раз</strong>: курс запоминает, где вы остановились.'),
    # Руководителю АХО (должность 185): Андрей 8.12.2026 «поставить все документы с его участием на изучение и экзамен Владиславу».
    'aho': dict(
        modul='aho_soderzhanie', fail='aho.html', key='fbsm-aho-v1',
        version='ред.4 · 08.12.2026', version_prev=['ред.3 · 08.12.2026', 'ред.2 · 08.12.2026', 'ред.1 · 08.12.2026'],
        title='Руководитель АХО', eyebrow='FBSM · АХО · ревизор сети',
        podpis='Руководитель АХО', nazv='Инструкция руководителя АХО: день, проверка точек, ревизии, списание, хоз. заявки, склад и транспорт, права, документы',
        tekst_kurs='Обучение «Руководитель АХО» пройдено.\\n', tekst_prog='Программа: инструкция руководителя АХО, ',
        exam=15, pass_=12, za_raz=8, min_v=3,
        lede='шагов по инструкции руководителя АХО (ред. 1 от 08.12.2026) и его части в регламентах ревизий, списания, выкладки, склада, '
             'управляющего, кассы и объяснительных. После шага - вопрос. В конце экзамен: 15 вопросов, зачёт от 12, и сертификат. '
             'Документы целиком - по ссылкам в шагах и в курсах «Ревизии товара», «Списание товара», «Зал и склад магазина».'),
    # Назначается списком троим старшим Астаны (Андрей 19.11 «да»), не по должности.
    'starshiy-prodavec': dict(
        modul='starshiy_soderzhanie', fail='starshiy-prodavec.html', key='fbsm-starshiy-prodavec-v1',
        version='ред.27 · 17.12.2026', version_prev=['ред.26 · 15.12.2026', 'ред.25 · 15.12.2026', 'ред.24 · 15.12.2026', 'ред.23 · 15.12.2026', 'ред.22 · 14.12.2026', 'ред.21 · 10.12.2026', 'ред.20 · 10.12.2026', 'ред.19 · 10.12.2026', 'ред.18 · 10.12.2026', 'ред.17 · 10.12.2026', 'ред.16 · 10.12.2026', 'ред.15 · 10.12.2026', 'ред.14 · 10.12.2026', 'ред.13 · 09.12.2026', 'ред.12 · 09.12.2026', 'ред.11 · 08.12.2026', 'ред.10 · 03.12.2026', 'ред.9 · 03.12.2026', 'ред.8 · 26.11.2026', 'ред.7 · 26.11.2026', 'ред.6 · 26.11.2026', 'ред.5 · 26.11.2026', 'ред.4 · 22.11.2026', 'ред.3 · 19.11.2026', 'ред.2 · 19.11.2026', 'ред.1 · 19.11.2026'],
        title='Старший продавец-кассир', eyebrow='FBSM · Астана · старший продавец',
        podpis='Старший продавец-кассир', nazv='Положение о старшем продавце-кассире: роль, оплата, обязанности, отчёт и самопроверка, продажи, баллы, сторис',
        tekst_kurs='Обучение «Старший продавец-кассир» пройдено.\\n', tekst_prog='Программа: положение о старшем продавце-кассире, ',
        exam=10, pass_=8, za_raz=10, min_v=3,
        lede='шагов по положению о старшем продавце-кассире (ред. 9 от 15.12.2026, действует с 1 декабря 2026 года): '
             'роль, оплата, обязанности, отчёт магазина и самопроверка, продажи с эфиров и «каждый продаёт на себя», баллы и жалобы, сторис магазина для Instagram Астаны. '
             'После шага - вопрос. В конце экзамен: 10 вопросов, зачёт от 8, и сертификат. Курс заменяет знакомство с положением под подпись.'),
    # Цифры условий - из настроек аттестации (att_nastroiki); поменяли условия - новая редакция курса.
    'poyasa': dict(
        modul='poyasa_soderzhanie', fail='poyasa.html', key='fbsm-poyasa-v1',
        version='ред.7 · 08.12.2026', version_prev=['ред.6 · 03.12.2026', 'ред.5 · 03.12.2026', 'ред.4 · 03.12.2026', 'ред.3 · 24.11.2026', 'ред.2 · 11.11.2026', 'ред.1 · 30.10.2026'],
        title='Пояса и аттестация', eyebrow='FBSM · продавец · рост и надбавка',
        podpis='Пояса и аттестация', nazv='Пять поясов и надбавка за смену, аттестация раз в три месяца, условия поясов, письменный и устный экзамен',
        tekst_kurs='Обучение «Пояса и аттестация» пройдено.\\n', tekst_prog='Программа: пояса продавцов и аттестация, ',
        exam=16, pass_=13, za_raz=4,
        lede='шагов о поясах продавцов: сколько добавляет к смене каждый пояс, как проходит аттестация раз в три месяца, '
             'что считается за три месяца перед ней, условия каждого пояса и как его удержать, письменный экзамен на платформе '
             'и устный с Андреем, кто и как принимает решение. В шагах - случаи с разбором, после шага - вопрос. '
             'В конце экзамен: 16 вопросов, зачёт от 13, и сертификат. '
             '<strong>Проходите частями, не больше 4 шагов за раз</strong>: курс запоминает, где вы остановились.'),
}


def sobrat(imya):
    m = KURSY_META[imya]
    sod = importlib.import_module(m['modul'])
    SHAGI, BANK = sod.SHAGI, sod.BANK
    assert all(0 <= b['s'] < len(SHAGI) for b in BANK)
    assert all(0 <= b['r'] < len(b['o']) for b in BANK)
    assert all(0 <= s['check']['right'] < len(s['check']['opts']) for s in SHAGI)
    assert len({b['q'] for b in BANK}) == len(BANK), 'повтор вопроса в банке'
    for i in range(len(SHAGI)):
        assert sum(1 for b in BANK if b['s'] == i) >= m.get('min_v', 4), ('мало вопросов по шагу', i, SHAGI[i]['rail'])
    # Верный вариант в вопросе после шага - на разных местах (иначе запоминается «всегда Б»).
    for n, s in enumerate(SHAGI):
        c = s['check']
        verno = c['opts'][c['right']]
        ost = [o for i, o in enumerate(c['opts']) if i != c['right']]
        # при трёх вариантах (n * 3 + 1) % 3 всегда 1, поэтому там просто n % 3
        mesto = (n % 3) if len(c['opts']) == 3 else (n * 3 + 1) % len(c['opts'])
        c['opts'] = ost[:mesto] + [verno] + ost[mesto:]
        c['right'] = mesto
    vse_teksty = json.dumps([SHAGI, BANK], ensure_ascii=False)
    assert '—' not in vse_teksty and '–' not in vse_teksty, 'в текстах длинное или среднее тире - только дефис'

    t = io.open(os.path.join(KURSY, 'uvolnenie.html'), encoding='utf-8').read()
    t = t.replace('<script src="../kurs-start.js"></script>\n', '', 1)
    js = lambda x: json.dumps(x, ensure_ascii=False, indent=1)
    i = t.index('var STEPS = ['); j = t.index('\n  ];', i)
    t = t[:i] + 'var STEPS = ' + js(SHAGI) + ';' + t[j + len('\n  ];'):]
    i = t.index('var BANK = ['); j = t.index('\n  ];', i)
    t = t[:i] + 'var BANK = ' + js(BANK) + ';' + t[j + len('\n  ];'):]

    def rep(a, b):
        nonlocal t
        assert t.count(a) == 1, ('вхождений ' + str(t.count(a)) + ': ' + a[:70])
        t = t.replace(a, b)

    rep('<title>Тренажёр увольнения сотрудника</title>', '<title>' + m['title'] + '</title>')
    rep('<h1>Увольнение сотрудника: тренажёр</h1>', '<h1>' + m['title'] + '</h1>')
    rep('<div class="eyebrow">FBSM · Битрикс24 · HR-процессы</div>', '<div class="eyebrow">' + m['eyebrow'] + '</div>')
    # версия шаблона (uvolnenie.html) меняется своими редакциями - заменяем по образцу, а не по точному тексту
    t, n1 = re.subn(r'var VERSION = "[^"]*"', lambda _m: 'var VERSION = "' + m['version'] + '"', t, count=1)
    t, n2 = re.subn(r'var VERSION_PREV = \[[^\]]*\];', lambda _m: 'var VERSION_PREV = ' + json.dumps(m['version_prev'], ensure_ascii=False) + ';', t, count=1)
    assert n1 == 1 and n2 == 1, 'в шаблоне нет строк VERSION / VERSION_PREV'
    rep('var KEY = "fbsm-uvolnenie-v1"', 'var KEY = "' + m['key'] + '"')
    rep('var CERT_PODPIS = "Увольнение сотрудника"', 'var CERT_PODPIS = "' + m['podpis'] + '"')
    rep('var KURS_NAZV = "Стадия «Увольнение» в смарт-процессе найма"', 'var KURS_NAZV = "' + m['nazv'] + '"')
    rep('"Обучение по HR-процессу пройдено.\\n"', '"' + m['tekst_kurs'] + '"')
    rep('"Программа: увольнение сотрудника, "', '"' + m['tekst_prog'] + '"')
    rep('var DWELL = 12000;', 'var DWELL = 20000;')
    rep('var EXAM_SIZE = 10;', 'var EXAM_SIZE = ' + str(m['exam']) + ';')
    rep('var PASS = 8;', 'var PASS = ' + str(m['pass_']) + ';')
    rep('card.appendChild(el("h2", null, "Десять вопросов по процессу"));',
        'card.appendChild(el("h2", null, "Экзамен: ' + str(m['exam']) + ' вопросов"));')
    rep('"Проходной результат - " + PASS + " из " + EXAM_SIZE + ". Вопросы и варианты каждый раз перемешиваются, так что подсмотреть чужие ответы не выйдет."'.replace(' - ', ' — '),
        '"Зачёт - " + PASS + " из " + EXAM_SIZE + ", то есть не больше " + (EXAM_SIZE - PASS) + " ошибок. Вопросы берутся из каждой темы курса, каждый раз новые и в новом порядке. Если не сдали - увидите, где ошиблись, но не правильные ответы: перечитайте эти шаги и пробуйте снова."')
    # вопросы экзамена - по кругу из каждого шага
    rep('''    var picked = shuffle(BANK).slice(0, EXAM_SIZE);''', '''    var gruppy = {};
    shuffle(BANK).forEach(function (q) { (gruppy[q.s] = gruppy[q.s] || []).push(q); });
    var kluchi = shuffle(Object.keys(gruppy));
    var picked = [];
    while (picked.length < EXAM_SIZE) {
      var bylo = picked.length;
      kluchi.forEach(function (k) { if (picked.length < EXAM_SIZE && gruppy[k].length) picked.push(gruppy[k].shift()); });
      if (picked.length === bylo) break;
    }
    picked = shuffle(picked);''')
    # при незачёте верные ответы не раскрываются
    rep('''        if (state.done) {
          if (o.right) b.classList.add("right");
          else if (state.answers[qi] === oi) b.classList.add("wrong");''', '''        if (state.done) {
          var sdal = state.exam.filter(function (x, xi) { return x.o[state.answers[xi]] && x.o[state.answers[xi]].right; }).length >= PASS;
          if (o.right && (sdal || state.answers[qi] === oi)) b.classList.add("right");
          else if (state.answers[qi] === oi) b.classList.add("wrong");''')
    # пауза-совет после ZA_RAZ новых шагов подряд
    rep('''          if (state.unlocked === state.step) { state.unlocked = state.step + 1; save(); }''',
        '''          if (state.unlocked === state.step) { state.unlocked = state.step + 1; save(); zaRaz++; }''')
    rep('''    next.addEventListener("click", function () {
      state.step = state.step + 1;
      save();
      draw();''', '''    next.addEventListener("click", function () {
      state.step = state.step + 1;
      save();
      if (zaRaz >= ZA_RAZ) { drawPauza(); window.scrollTo({ top: 0, behavior: "smooth" }); return; }
      draw();''')
    if m.get('video'):
        # видео курса лежит в закрытом хранилище obuchenie-video и отдаётся функцией по пропуску
        rep('    body.innerHTML = step.html;', '    body.innerHTML = step.html;\n    videoPodklyuchit(body);')
        rep('</style>', '  .video-glavy { display: flex; flex-wrap: wrap; gap: 6px; margin: 10px 0 18px; }\n  .video-glavy .btn { padding: 8px 12px; font-size: 13px; }\n' + '</style>')
        rep('  function shuffle(a) {', '  /* ─── видео курса: лежит закрыто, отдаётся функцией обучения по пропуску ─── */\n  function videoPodklyuchit(koren) {\n    var s = "";\n    try { s = new URLSearchParams(location.search).get("s") || ""; } catch (e) {}\n    var est = /^[0-9a-f-]{36}$/i.test(s);\n    koren.querySelectorAll("video[data-vid]").forEach(function (v) {\n      if (!est) {\n        v.hidden = true;\n        var n = v.parentNode.querySelector(".video-net"); if (n) n.hidden = false;\n        return;\n      }\n      v.src = "https://qeehxcnnuzuwskznhdyg.supabase.co/functions/v1/obuchenie/api/video?f=" +\n        encodeURIComponent(v.getAttribute("data-vid")) + "&s=" + encodeURIComponent(s) + "&forceFunctionRegion=ap-northeast-2";\n    });\n    koren.querySelectorAll(".video-glavy [data-t]").forEach(function (b) {\n      b.addEventListener("click", function () {\n        var v = koren.querySelector("video[data-vid]");\n        if (!v || v.hidden) return;\n        v.currentTime = +b.getAttribute("data-t"); v.play();\n      });\n    });\n  }\n' + '\n  function shuffle(a) {')
    rep('''  function shuffle(a) {''', '''  /* Пауза после ZA_RAZ новых шагов подряд: совет, а не запрет - прогресс уже сохранён. */
  var ZA_RAZ = ''' + str(m['za_raz']) + ''', zaRaz = 0;
  function drawPauza() {
    var card = el("div", "card");
    card.appendChild(el("div", "eyebrow", "Пауза"));
    card.appendChild(el("h2", null, "Вы прошли " + zaRaz + " шагов подряд - хорошая порция"));
    card.appendChild(el("p", null, "Чтобы запомнилось, лучше остановиться здесь и вернуться позже - например, завтра. " +
      (state.step >= STEPS.length ? "Экзамен трудный: сдавайте его отдельным заходом, на свежую голову. " : "") +
      "Прогресс сохранён: когда откроете курс снова из раздела «Обучение», он продолжится с этого места - даже на другом телефоне или компьютере."));
    var foot = el("div", "foot");
    var dalshe = el("button", "btn ghost");
    dalshe.type = "button";
    dalshe.textContent = state.step >= STEPS.length ? "Всё равно к экзамену" : "Всё равно продолжить";
    dalshe.addEventListener("click", function () { zaRaz = 0; draw(); window.scrollTo({ top: 0, behavior: "smooth" }); });
    foot.appendChild(dalshe);
    card.appendChild(foot);
    stageEl.textContent = "";
    stageEl.appendChild(card);
  }

  function shuffle(a) {''')
    lede = re.search(r'<p class="lede">.*?</p>', t, re.S).group(0)
    t = t.replace(lede, '<p class="lede">' + str(len(SHAGI)) + ' ' + m['lede'] + '</p>')
    rep('</style>', '''  .primer, .keis { margin: 14px 0; padding: 12px 14px; border-radius: 8px; border-left: 3px solid var(--ok); background: var(--ok-soft); }
  .keis { border-left-color: var(--stamp); background: var(--stamp-soft); }
  .primer .tag, .keis .tag { display: block; font-size: 11px; letter-spacing: .09em; text-transform: uppercase; font-weight: 600; margin-bottom: 6px; color: var(--ok); }
  .keis .tag { color: var(--stamp); }
  .primer p, .keis p { margin: 0 0 6px; max-width: 62ch; }
  .keis details, details.razbor { margin-top: 6px; }
  .keis summary, details.razbor summary { cursor: pointer; font-weight: 600; color: var(--stamp); }
  details.razbor { padding: 10px 14px; border: 1px dashed var(--line); border-radius: 8px; margin: 12px 0; }
  .hangyl { font-size: 1.08em; }
</style>''')
    assert 'Увольнен' not in t.split('<script>')[0] and 'увольнен' not in t.split('<script>')[0]
    # правило Андрея: в текстах только дефис - и в надписях самого шаблона
    t = t.replace('—', '-').replace('–', '-')
    put = os.path.join(KURSY, m['fail'])
    io.open(put, 'w', encoding='utf-8', newline='\n').write(t.replace('<head>', '<head>\n<script src="../kurs-start.js"></script>', 1))
    print('курс собран:', m['fail'], len(t), 'символов,', len(SHAGI), 'шагов,', len(BANK), 'вопросов в банке')


if __name__ == '__main__':
    sobrat(sys.argv[1])
