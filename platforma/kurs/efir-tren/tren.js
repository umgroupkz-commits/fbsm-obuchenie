/* Тренажёр курса «Окно подтверждения заказов с эфира».
 * Страницы — копии настоящего окна (live.php) на выдуманных данных, снятые
 * со стенда сборщиком sborka_trenazher.py. Этот скрипт:
 *  — ведёт по шагу курса (?z=номер шага) цепочкой заданий — по одному на
 *    каждую кнопку темы: подсвечивает, что нажать, и засчитывает сделанное;
 *  — перехватывает всё, что в жизни ушло бы на сервер: ни один клик никуда
 *    не уходит, клиентам ничего не отправляется;
 *  — когда вся цепочка пройдена, сообщает курсу (postMessage) — шаг засчитан.
 * Ред. 20.10.2026: по просьбе Андрея обучалка показывает каждую возможность окна.
 */
(function () {
  'use strict';
  var params = new URLSearchParams(location.search);
  var Z = params.get('z') || '';
  var PAGE = window.TREN_PAGE || '';
  var IDX_KEY = 'efirTren.i.' + Z;

  // ── поиск элементов окна ──
  function $(sel) { return document.querySelector(sel); }
  function row(tail) { return $('tr[data-tail="' + tail + '"]'); }
  function inRow(tail, sel) { var r = row(tail); return r ? r.querySelector(sel) : null; }
  function link(file) { return $('a[href^="' + file + '"]'); }
  function tab(file) { return $('.tabs a[href^="' + file + '"]') || link(file); }
  function sellerPill() {
    return Array.prototype.slice.call(document.querySelectorAll('.bar a.pill'))
      .filter(function (x) { return x.textContent.indexOf('Бектемирова') >= 0; })[0] || null;
  }
  function chatRowEl(tail) {
    return Array.prototype.slice.call(document.querySelectorAll('.chr'))
      .filter(function (x) { return x.querySelector('b').textContent.indexOf(tail) >= 0; })[0] || null;
  }
  function chatRow(tail, sel) { var r = chatRowEl(tail); return r ? r.querySelector(sel) : null; }
  function chatLink(e, tail) { var a = inside(e, '.chr a'); return !!a && a.closest('.chr') === chatRowEl(tail); }
  function pickedN() { return document.querySelectorAll('.pick:checked').length; }
  function pfBtn(lbl) { return Array.prototype.slice.call(document.querySelectorAll('#pf .pfb')).filter(function (x) { return x.textContent.indexOf(lbl) === 0; })[0] || null; }
  function on(page, el, nav) { return PAGE === page ? el() : nav(); }
  function has(e, t) { return (e.orders || []).join(',').indexOf(t) >= 0; }
  function keyHas(e, tail) { return (e.keys || []).join(',').indexOf('t' + tail) >= 0; }
  function blVoid(tail) {
    return Array.prototype.slice.call(document.querySelectorAll('tr[data-id] button.blvoid'))
      .filter(function (x) { return x.closest('tr').dataset.label.indexOf(tail) === 0; })[0] || null;
  }
  function inside(e, sel) { return e.t === 'click' && e.el.closest && e.el.closest(sel); }

  // ── задания: шаг курса → цепочка ──
  var TASKS = {
    '0': [
      { zad: 'Нажмите своё имя «Бектемирова Аида…» в строке «Продавец» — в окне останутся только ваши заказы.',
        tyk: function () { return on('list', sellerPill, function () { return tab('list.html'); }); },
        ok: function (e) { return inside(e, 'a.pill') && e.el.closest('a.pill').textContent.indexOf('Бектемирова') >= 0; } },
      { zad: 'Откройте вкладку «Все незакрытые» — там карточки всех эфиров за месяц, которые ещё в работе.',
        tyk: function () { return tab('open.html'); },
        ok: function (e) { return e.t === 'page' && e.page === 'open'; } },
      { zad: 'Вернитесь на вкладку «Эфир за дату».',
        tyk: function () { return tab('list.html'); },
        ok: function (e) { return e.t === 'page' && e.page === 'list'; } }
    ],
    '1': [
      { zad: 'У 2742 двое покупателей на одни цифры. Под первым заказом в списке «чей:» выберите номер, чей это заказ.',
        tyk: function () { return on('list', function () { return inRow('2742', 'select.whose'); }, function () { return tab('list.html'); }); },
        ok: function (e) { return e.t === 'fetch' && e.act === 'assign' && e.phone && (e.orders || []).length === 1 && (has(e, 'demo-1101') || has(e, 'demo-1102')); } },
      { zad: 'Можно и проще — выбрать номер кружком: у 2742 нажмите на кружок у номера. Окно его запомнит.',
        tyk: function () { return inRow('2742', 'input.phpick'); },
        ok: function (e) { return e.t === 'fetch' && e.act === 'assign' && (e.orders || []).length === 2; } },
      { zad: 'Клиент 6203 не писал в WhatsApp, но вы знаете его номер: нажмите у него «✎ номер вручную» и впишите 8 701 000 62 03.',
        tyk: function () { return inRow('6203', 'a.setph'); },
        ok: function (e) { return e.t === 'fetch' && e.act === 'assign' && has(e, 'demo-1105') && /^\d{11}$/.test((e.phone || '').replace(/\D/g, '')); } }
    ],
    '2': [
      { zad: 'Раскройте «текст сообщения» у клиента 5101 — так клиент увидит состав заказа.',
        tyk: function () { return inRow('5101', 'details:not(.more) summary'); },
        ok: function (e) { return inside(e, 'tr[data-tail="5101"] details:not(.more) summary'); } },
      { zad: 'Посмотрите на 9344: «⚠ с клиентом уже работает…» — такого «выбрать всех» не отмечает. Нажмите «☑ выбрать всех, кому можно отправить».',
        tyk: function () { return $('#pickready'); },
        ok: function (e) { return inside(e, '#pickready'); } },
      { zad: 'Нажмите «Отправить отмеченным» и подтвердите. Сообщения уходят по одному, с паузами — дождитесь конца.',
        tyk: function () { return $('button[value="send"]'); },
        ok: function (e) { return e.t === 'send' && e.act === 'send'; } }
    ],
    '3': [
      { zad: 'Откройте «подробнее» у 7405 — там ответ клиентки, банк и что она дописала после.',
        tyk: function () { return on('list', function () { return inRow('7405', 'details.more summary'); }, function () { return tab('list.html'); }); },
        ok: function (e) { return inside(e, 'tr[data-tail="7405"] details.more summary'); } },
      { zad: 'Откройте фильтр «⚠ заказ не его» в «Фильтре по статусу».',
        tyk: function () { return link('f-notmine.html'); },
        ok: function (e) { return e.t === 'page' && e.page === 'f-notmine'; } },
      { zad: 'Клиентка 9233 ответила «это не мой заказ». Нажмите у неё «✎ другой номер» и впишите номер настоящей покупательницы, например 8 705 000 92 33.',
        tyk: function () { return inRow('9233', 'a.setph'); },
        ok: function (e) { return e.t === 'fetch' && e.act === 'assign' && has(e, 'demo-1115'); } }
    ],
    '4': [
      { zad: 'Клиентка 7506 прислала чек: нажмите у неё «📎 чек — открыть». Чек откроется сразу, без входа в диалог.',
        tyk: function () { return on('list', function () { return inRow('7506', 'a.rc'); }, function () { return tab('list.html'); }); },
        ok: function (e) { return inside(e, 'tr[data-tail="7506"] a.rc'); } },
      { zad: 'Сумма сходится. В строке 7506 выберите в списке «поставить статус…» → «оплачено».',
        tyk: function () { return inRow('7506', 'select.rowmk'); },
        ok: function (e) { return e.t === 'fetch' && e.act === 'mark:paid' && keyHas(e, '7506'); } },
      { zad: 'Нескольким сразу: отметьте галочкой 7607, вверху выберите «Статус выбранным…» → «готово к отправке» и нажмите «Поставить».',
        tyk: function () {
          var c = inRow('7607', '.pick');
          if (c && !c.checked) return c;
          return $('#mk') && !$('#mk').value ? $('#mk') : $('#mkgo');
        },
        ok: function (e) { return e.t === 'fetch' && e.act === 'mark:ship' && keyHas(e, '7607'); } }
    ],
    '5': [
      { zad: 'Клиентка 7304 просит отложить заказ до следующего эфира: нажмите у неё «📦 в отложку».',
        tyk: function () { return on('list', function () { return inRow('7304', '.holdbtn'); }, function () { return tab('list.html'); }); },
        ok: function (e) { return e.t === 'fetch' && e.act === 'mark:hold_on' && keyHas(e, '7304'); } },
      { zad: 'Откройте вкладку «📦 Отложки» — все, кто копит заказы.',
        tyk: function () { return tab('holds.html'); },
        ok: function (e) { return e.t === 'page' && e.page === 'holds'; } },
      { zad: 'Найдите клиентку по последним цифрам: впишите 9122 в поле «Поиск».',
        tyk: function () { return on('holds', function () { return $('#q'); }, function () { return tab('holds.html'); }); },
        ok: function (e) { return e.t === 'input' && e.el.id === 'q' && e.el.value.indexOf('9122') >= 0 && PAGE === 'holds'; } },
      { zad: 'Раскройте «состав» — что лежит в её отложке и с каких эфиров.',
        tyk: function () { return $('#hf table details summary'); },
        ok: function (e) { return inside(e, '#hf table details summary'); } },
      { zad: 'Отметьте её галочкой и нажмите «Отправить это сообщение отмеченным» — напоминание с составом и суммой.',
        tyk: function () { var c = $('#hf .pick'); return c && !c.checked ? c : $('button[value="hold_note"]'); },
        ok: function (e) { return e.t === 'send' && e.act === 'hold_note'; } },
      { zad: 'Клиентка 9122 просит отправить её отложку: отметьте её галочкой и нажмите «🚚 На отправку» (с 8.12.2026).',
        tyk: function () {
          if (PAGE !== 'holds') return tab('holds.html');
          var c = $('#hf .pick'); return c && !c.checked ? c : $('button[value="hold_ship"]');
        },
        ok: function (e) { return e.t === 'submit' && e.act === 'hold_ship'; } }
    ],
    '6': [
      { zad: 'Клиентка 7405 заберёт сама: в её строке нажмите «🏬 самовывоз».',
        tyk: function () { return on('list', function () { return inRow('7405', 'a.dlv[data-v="dlv_pickup"]'); }, function () { return tab('list.html'); }); },
        ok: function (e) { return e.t === 'fetch' && e.act === 'mark:dlv_pickup' && keyHas(e, '7405'); } },
      { zad: 'Откройте фильтр «отправлено» → «↳ самовывоз».',
        tyk: function () { return link('f-shipped_pickup.html'); },
        ok: function (e) { return e.t === 'page' && e.page === 'f-shipped_pickup'; } },
      { zad: 'Отметьте всех галочкой в заголовке, оставьте «и завершить их чаты» и нажмите «Отправить это сообщение отмеченным».',
        tyk: function () { return pickedN() ? $('button[value="note"]') : $('#all'); },
        ok: function (e) { return e.t === 'send' && e.act === 'note' && PAGE === 'f-shipped_pickup'; } },
      { zad: 'Вернитесь в «Эфир за дату», отметьте 8900 и нажмите «✅ Завершить чаты» — диалог закроется, переписка останется.',
        tyk: function () {
          if (PAGE !== 'list') return tab('list.html');
          var c = inRow('8900', '.pick');
          return c && !c.checked ? c : $('button[value="close_chats"]');
        },
        ok: function (e) { return e.t === 'submit' && e.act === 'close_chats'; } },
      { zad: 'Откройте вкладку «🏬 Самовывоз» (с 8.12.2026) - кто забирает заказы в магазине, со всех эфиров.',
        tyk: function () { return tab('pickup.html'); },
        ok: function (e) { return e.t === 'page' && e.page === 'pickup'; } },
      { zad: 'Клиентка 8708 забрала заказ: найдите её поиском по цифрам 8708.',
        tyk: function () { return on('pickup', function () { return $('#q'); }, function () { return tab('pickup.html'); }); },
        ok: function (e) { return e.t === 'input' && e.el.id === 'q' && e.el.value.indexOf('8708') >= 0 && PAGE === 'pickup'; } },
      { zad: 'Отметьте её галочкой и нажмите «✅ Выдано - отмеченным». Клиенту ничего не уходит.',
        tyk: function () {
          if (PAGE !== 'pickup') return tab('pickup.html');
          var c = $('tr[data-label="8708"] .pick'); return c && !c.checked ? c : $('button[value="pickup_issue"]');
        },
        ok: function (e) { return e.t === 'submit' && e.act === 'pickup_issue'; } }
    ],
    '7': [
      { zad: 'Откройте фильтр «ждём ответа» — кому состав ушёл, а ответа ещё нет.',
        tyk: function () { return link('f-wait.html'); },
        ok: function (e) { return e.t === 'page' && e.page === 'f-wait'; } },
      { zad: 'Нажмите «все» рядом с «Фильтр по статусу» — фильтр сбросится.',
        tyk: function () { return link('list.html'); },
        ok: function (e) { return e.t === 'page' && e.page === 'list'; } },
      { zad: 'Найдите клиентку по последним цифрам: впишите 9455 в поле «Поиск».',
        tyk: function () { return $('#q'); },
        ok: function (e) { return e.t === 'input' && e.el.id === 'q' && e.el.value.indexOf('9455') >= 0; } },
      { zad: 'Очистите поиск и в «Сортировке» выберите «по сумме ↓».',
        tyk: function () { return $('#sort'); },
        ok: function (e) { return e.t === 'change' && e.el.id === 'sort' && e.el.value === 'sum'; } },
      { zad: 'Калькулятор 🧮: наберите 7395+2000 — окно посчитает сумму для клиента.',
        tyk: function () { return $('#calc'); },
        ok: function (e) { return e.t === 'input' && e.el.id === 'calc' && e.el.value.replace(/\s/g, '').indexOf('7395+2000') >= 0; } }
    ],
    '8': [
      { zad: 'Бланки Казпочты (с 21.12.2026): отметьте галочками 9566 и 9011 - у них готов адрес - и нажмите вверху «🏷 Бланки Казпочты».',
        tyk: function () {
          return on('list', function () {
            var a = inRow('9566', '.pick'), b = inRow('9011', '.pick');
            return a && !a.checked ? a : (b && !b.checked ? b : $('#blgo'));
          }, function () { return tab('list.html'); });
        },
        ok: function (e) { return e.t === 'post' && e.act === 'bl_cards' && keyHas(e, '9566') && keyHas(e, '9011'); } },
      { zad: 'Проверьте адреса. У 9011 оранжевая строка: на этот номер и индекс бланк уже был, посылка ей уже ушла. Нажмите у неё «✕ убрать» и подтвердите.',
        tyk: function () { return on('blanks', function () { return blVoid('9011'); }, function () { return tab('blanks.html'); }); },
        ok: function (e) { return e.t === 'post' && e.act === 'bl_void' && e.id === '122'; } },
      { zad: 'Адрес 9566 верный. Нажмите «Создать бланки» и не закрывайте страницу: в работе один бланк готовится около 13 секунд.',
        tyk: function () { return on('blanks', function () { return $('#blmake'); }, function () { return tab('blanks.html'); }); },
        ok: function (e) { return e.t === 'page' && e.page === 'blanks-ok'; } },
      { zad: 'Бланк готов, у клиентки есть трек-код. Нажмите «🖨 PDF для печати».',
        tyk: function () { return on('blanks-ok', function () { return $('#blbar a[data-tren="pdf"]'); }, function () { return tab('blanks.html'); }); },
        ok: function (e) { return inside(e, 'a[data-tren="pdf"]'); } },
      { zad: 'Клиентке трек-код ещё не ушёл. Нажмите «📮 Отправить трек-коды клиентам».',
        tyk: function () { return on('blanks-ok', function () { return $('#blbar a[href^="tracks.html"]'); }, function () { return tab('tracks.html'); }); },
        ok: function (e) { return e.t === 'page' && e.page === 'tracks'; } },
      { zad: 'Трек-код 9566 уже здесь: он появился сам, файл загружать не нужно. Нажмите «☑ отметить уверенные из сегодняшней загрузки».',
        tyk: function () { return on('tracks', function () { return $('#pickok'); }, function () { return tab('tracks.html'); }); },
        ok: function (e) { return inside(e, '#pickok'); } },
      { zad: 'Ниже посылки из прежнего файла Excel. У AP000008800KZ две подходящие карточки: выберите кружком, чья она, и отметьте её галочкой слева.',
        tyk: function () {
          var r = $('input[name="to[AP000008800KZ]"]:checked');
          return r ? $('input[name="sel[AP000008800KZ]"]') : $('input[name="to[AP000008800KZ]"]');
        },
        ok: function () {
          var r = $('input[name="to[AP000008800KZ]"]:checked'), c = $('input[name="sel[AP000008800KZ]"]');
          return !!(r && c && c.checked);
        } },
      { zad: 'Нажмите «Отправить трек-коды отмеченным» — клиентам уйдут трек-коды, карточки станут «отправлено».',
        tyk: function () { return $('button[value="track_send"]'); },
        ok: function (e) { return e.t === 'send' && e.act === 'track_send'; } },
      { zad: 'Колонка «Где посылка» - что о посылке знает Казпочта. Нажмите сверху «⚠ почта не принимала»: накладная есть, а посылку почта так и не приняла. Выясните, отправлена ли она.',
        tyk: function () { return on('tracks', function () { return pfBtn('⚠ почта не принимала'); }, function () { return tab('tracks.html'); }); },
        ok: function (e) { var b = inside(e, '#pf .pfb'); return !!b && b.textContent.indexOf('⚠ почта не принимала') === 0; } },
      { zad: 'Нажмите «⏳ кончается хранение»: посылка ждёт в отделении, срок хранения скоро кончится. Напомните клиенту забрать её.',
        tyk: function () { return on('tracks', function () { return pfBtn('⏳ кончается хранение'); }, function () { return tab('tracks.html'); }); },
        ok: function (e) { var b = inside(e, '#pf .pfb'); return !!b && b.textContent.indexOf('⏳ кончается хранение') === 0; } },
      { zad: 'Эти два отбора открывайте раз в день. Нажмите «все», чтобы снова видеть все посылки.',
        tyk: function () { return on('tracks', function () { return pfBtn('все'); }, function () { return tab('tracks.html'); }); },
        ok: function (e) { var b = inside(e, '#pf .pfb'); return !!b && b.textContent.indexOf('все') === 0; } }
    ],
    '9': [
      { zad: 'Блок «💬 Из чата, нет в 1С» - под фильтрами по статусу. Клиентка 4417 продиктовала заказ боту, в 1С его нет, ей никто не ответил. Откройте у неё «диалог».',
        tyk: function () { return on('list', function () { return chatRow('4417', 'a'); }, function () { return tab('list.html'); }); },
        ok: function (e) { return chatLink(e, '4417'); } },
      { zad: 'У 3308 пометка «город не ясен»: такую строку видят все города. Откройте и её «диалог» - понять, чей это клиент.',
        tyk: function () { return on('list', function () { return chatRow('3308', 'a'); }, function () { return tab('list.html'); }); },
        ok: function (e) { return chatLink(e, '3308'); } },
      { zad: 'Клиентка 6620 в переписке пишет: «Я передумала, не нужно». Больше делать нечего - нажмите у неё «Разобрано» и подтвердите.',
        tyk: function () { return on('list', function () { return chatRow('6620', 'button'); }, function () { return tab('list.html'); }); },
        ok: function (e) { return e.t === 'fetch' && e.act === 'chat_done' && e.tail === '6620'; } }
    ]
  };
  var list = TASKS[Z] || null;

  // ── ход по цепочке ──
  function idx() { try { return +(sessionStorage.getItem(IDX_KEY) || 0); } catch (e) { return 0; } }
  function setIdx(i) { try { sessionStorage.setItem(IDX_KEY, String(i)); } catch (e) {} }
  function done() { return !!list && idx() >= list.length; }
  function cur() { return list && !done() ? list[idx()] : null; }

  // ── связь с курсом ──
  function tell(msg) {
    msg.type = 'efir-tren'; msg.z = Z;
    try { if (window.parent && window.parent !== window) window.parent.postMessage(msg, '*'); } catch (e) {}
    try { if (window.opener) window.opener.postMessage(msg, '*'); } catch (e) {}
  }

  // ── плашка задания ──
  var bar = document.createElement('div');
  bar.className = 'tren-bar';
  function esc(s) { var x = document.createElement('div'); x.textContent = s; return x.innerHTML; }
  function drawBar() {
    if (!list) {
      bar.innerHTML = '<b>Тренажёр</b> — копия окна на выдуманных данных. Нажимайте что угодно: клиентам ничего не уходит.';
      return;
    }
    var i = idx(), n = list.length, dots = '';
    for (var k = 0; k < n; k++) dots += '<i class="' + (k < i ? 'ok' : (k === i ? 'now' : '')) + '"></i>';
    if (done()) {
      bar.className = 'tren-bar ok';
      bar.innerHTML = '<span class="tren-dots">' + dots + '</span><b>✓ Все задания выполнены</b> '
        + '<span class="tren-next">Вернитесь в курс и нажмите «Дальше».</span>';
      return;
    }
    bar.className = 'tren-bar';
    bar.innerHTML = '<span class="tren-dots">' + dots + '</span><b>Задание ' + (i + 1) + ' из ' + n + '</b> ' + esc(list[i].zad);
  }
  document.body.insertBefore(bar, document.body.firstChild);
  drawBar();

  function lightUp() {
    document.querySelectorAll('.tren-tyk').forEach(function (x) { x.classList.remove('tren-tyk'); });
    var t = cur();
    if (!t) return;
    var el = t.tyk();
    if (el) {
      el.classList.add('tren-tyk');
      var d = el.closest('details'); if (d && el.tagName !== 'SUMMARY') d.open = true;
    }
  }
  setTimeout(lightUp, 60);

  function event(e) {
    var t = cur();
    if (t && t.ok(e)) {
      setIdx(idx() + 1);
      drawBar();
      if (done()) { tell({ done: true }); note('✓ Все задания шага выполнены — вернитесь в курс и нажмите «Дальше».'); }
      else note('✓ Готово. Задание ' + (idx() + 1) + ' из ' + list.length + ' — в жёлтой плашке сверху.');
    }
    setTimeout(lightUp, 40);
  }
  if (done()) tell({ done: true });

  function note(t) {
    if (typeof window.toast === 'function' && $('#toast')) { window.toast(t); return; }
    var n = document.createElement('div'); n.className = 'tren-note'; n.textContent = t;
    document.body.appendChild(n); setTimeout(function () { n.remove(); }, 4000);
  }

  // В тренажёре паузы между сообщениями не нужны: клиентам ничего не уходит.
  window.pause = function () { return 250; };

  // ── «🏷 Бланки»: окно переходит на свою страницу формой - ведём по страницам тренажёра ──
  function idi(file) { location.href = file + (Z !== '' ? '?z=' + encodeURIComponent(Z) : ''); }
  window.postForm = function (url, fields) {
    var act = '', id = '', keys = [];
    fields.forEach(function (p) {
      if (p[0] === 'act') act = p[1];
      if (p[0] === 'id') id = String(p[1]);
      if (p[0] === 'k[]') keys.push(p[1]);
    });
    if (act === 'bl_cards') {
      var t0 = cur();
      event({ t: 'post', act: act, keys: keys });
      if (t0 && t0 === cur()) { var bg = $('#blgo'); if (bg) bg.disabled = false; note('В задании отметьте 9566 и 9011.'); return; }
      idi('blanks.html');
      return;
    }
    if (act === 'bl_void') {
      var tr = $('tr[data-id="' + id + '"]');
      if (PAGE === 'blanks' && id !== '122') { note('Рано: у этой строки адрес верный, бланк ей нужен.'); return; }
      if (PAGE === 'blanks-ok') { note('Тренажёр: бланк и трек-код были бы убраны. В задании этот бланк нужен.'); return; }
      if (tr) tr.remove();
      var mk = $('#blmake'); if (mk) mk.textContent = 'Создать бланки (1)';
      note('Тренажёр: строка убрана, бланка по ней не будет.');
      event({ t: 'post', act: act, id: id, keys: [] });
    }
  };
  // Второй бланк той же посылке - лишний трек: сначала убрать строку, потом создавать.
  document.addEventListener('click', function (ev) {
    if (ev.target.id !== 'blmake' || !blVoid('9011')) return;
    ev.preventDefault(); ev.stopImmediatePropagation();
    note('Рано: у 9011 бланк уже был. Сначала уберите эту строку - «✕ убрать».');
  }, true);

  // ── ссылки: страницы тренажёра — с номером шага; остальное — подсказка ──
  document.addEventListener('click', function (ev) {
    var el = ev.target;
    if (el.closest) event({ t: 'click', el: el });
    var a = el.closest ? el.closest('a') : null;
    if (!a) return;
    var tren = a.getAttribute('data-tren');
    if (tren === 'dialog') { ev.preventDefault(); note('В тренажёре чат не открывается. В работе здесь откроется переписка с клиентом в Битриксе.'); return; }
    if (tren === 'pdf') { ev.preventDefault(); note('В работе откроется PDF со всеми бланками партии: распечатайте и наклейте на посылки.'); return; }
    if (tren === 'none') { ev.preventDefault(); note('В тренажёре эта ссылка не открывается.'); return; }
    var href = a.getAttribute('href') || '';
    if (/^[a-z0-9_-]+\.html/i.test(href) && Z !== '') {
      ev.preventDefault();
      location.href = href.split('?')[0] + '?z=' + encodeURIComponent(Z);
    }
  }, true);
  document.addEventListener('input', function (ev) { event({ t: 'input', el: ev.target }); }, true);
  document.addEventListener('change', function (ev) { event({ t: 'change', el: ev.target }); setTimeout(lightUp, 40); }, true);

  // ── обычные формы (завершить чаты, отложки): в жизни уходят на сервер ──
  var SAY = {
    send: 'клиенту ушёл бы состав заказа в WhatsApp',
    note: 'клиенту ушло бы это сообщение',
    close_chats: 'диалоги в Битриксе были бы завершены (переписка осталась бы)',
    track_send: 'клиенту ушёл бы трек-код, карточка стала бы «отправлено»',
    hold_note: 'клиенту ушло бы напоминание об отложке',
    hold_sent: 'отложки были бы закрыты, карточки — «отправлено»',
    hold_off: 'клиенты были бы убраны из отложки',
    track_load: 'выгрузка была бы загружена — в тренажёре она уже загружена',
    hold_ship: 'у клиентов появилась бы пометка «🚚 на отправку», им ничего не уходит',
    hold_unship: 'пометка «на отправку» была бы снята, клиентам ничего не уходит',
    pickup_issue: 'заказы были бы отмечены «✅ выдано», клиентам ничего не уходит',
    pickup_unissue: 'отметка «выдано» была бы снята, клиентам ничего не уходит'
  };
  document.addEventListener('submit', function (ev) {
    if (ev.defaultPrevented) return;          // окно само отменило или шлёт по одному запросами
    ev.preventDefault();
    var sb = ev.submitter || (ev.target && ev.target._btn) || null;
    var act = sb ? sb.value : '';
    var n = pickedN();
    if (!act) { note('В тренажёре дата одна — 14.10.2026.'); return; }
    document.querySelectorAll('.pick:checked').forEach(function (c) { c.checked = false; });
    if (typeof window.upd === 'function') window.upd();
    note('Тренажёр: ' + (n ? n + ' — ' : '') + (SAY[act] || 'действие выполнено') + '. На самом деле ничего не отправлено.');
    event({ t: 'submit', act: act, n: n });
  }, false);

  // ── запросы окна (статусы, отложка, «чей», номер, отправка по одному) ──
  var BOARD = {
    paid: ['оплачено', '#0c8599', 'paid'], wait_pay: ['ожидание платежа', '#7048e8', 'pay_nobank'],
    ship: ['готово к отправке', '#0c8599', 'ship'], sent_out: ['отправлено', '#2b8a3e', 'shipped'],
    confirm_kaspi: ['подтвердили — Kaspi', '#2f9e44', 'kaspi'], confirm_halyk: ['подтвердили — Halyk', '#2f9e44', 'halyk'],
    correct: ['корректировка', '#d9480f', 'correct'], manager: ['⚠ нужен менеджер', '#c92a2a', 'attention'],
    cancel: ['отменили', '#868e96', 'cancel'], clear: ['', '', '']
  };
  function reply(obj) { return Promise.resolve({ json: function () { return Promise.resolve(obj); } }); }
  var realFetch = window.fetch;
  window.fetch = function (url, opt) {
    var body = opt && opt.body;
    if (!(body instanceof FormData)) return realFetch ? realFetch.apply(this, arguments) : Promise.reject(new Error('нет'));
    var act = String(body.get('act') || ''), keys = [], orders = body.getAll('orders[]').map(String);
    body.forEach(function (v, k) { var m = /^sel\[(.*)\]$/.exec(k); if (m) keys.push(m[1]); });
    // «Разобрано» в блоке «Из чата»: в задании рано убирать тех, кому ещё не ответили.
    if (act === 'chat_done') {
      var bt = $('button[data-chat="' + String(body.get('key') || '').replace(/"/g, '\\"') + '"]');
      var tl = bt ? bt.closest('.chr').querySelector('b').textContent.trim() : '';
      if (Z === '9' && tl !== '6620') return reply({ ok: false,
        msg: 'Рано: заказа в 1С нет, и клиент ждёт ответа. Сначала заведите заказ в 1С или ответьте в чате - строка уйдёт сама.' });
      setTimeout(function () { event({ t: 'fetch', act: act, tail: tl, keys: [], orders: [] }); }, 0);
      return reply({ ok: true, msg: 'Убрано из списка.' });
    }
    if (act === 'bl_make') {
      return new Promise(function (r) { setTimeout(function () { r({ json: function () {
        return Promise.resolve({ ok: true, msg: '', track: 'AP000009566KZ', stop: false, busy: false }); } }); }, 900); });
    }
    if (act === 'assign') {
      var ph = String(body.get('phone') || '');
      event({ t: 'fetch', act: act, phone: ph, keys: keys, orders: orders });
      return reply({ ok: false,                 // окно не перезагружаем — задание видно
        msg: ph ? 'Тренажёр: номер был бы записан — ' + ph + '. В работе окно запомнит его у карточки.'
                : 'Тренажёр: заказ вернулся бы в общую карточку.' });
    }
    // Отправка по одному клиенту за запрос (состав, рассылка, трек-коды, напоминания).
    if (SAY[act] && act !== 'close_chats' && act !== 'hold_sent' && act !== 'hold_off' && act !== 'track_load') {
      if (act === 'send') keys.forEach(function (k) {
        var c = $('.pick[name="sel[' + k.replace(/"/g, '\\"') + ']"]');
        var tr = c && c.closest('tr'), st = tr && tr.querySelector('.st');
        if (st) { st.textContent = 'отправлено'; st.style.color = '#2f6fed'; }
      });
      note('Тренажёр: ' + SAY[act] + '. На самом деле ничего не отправлено.');
      event({ t: 'send', act: act, keys: keys });
      return reply({ ok: true, sent: 1, bad: [] });
    }
    var code = act.replace(/^mark:/, ''), rows = {};
    keys.forEach(function (k) {
      var b = BOARD[code];
      rows[k] = { board: b ? b[2] : null, label: b ? b[0] : '', color: b ? b[1] : '',
        hold: code === 'hold_on' ? 1 : (code === 'hold_off' || code === 'sent_out' ? 0 : null),
        dlv: code === 'dlv_pickup' ? 'самовывоз' : (code === 'dlv_post' ? 'доставка' : null) };
    });
    event({ t: 'fetch', act: act, keys: keys });
    return reply({ ok: true, rows: rows, sent: 1, bad: [],
      msg: 'Тренажёр: готово. Клиенту ничего не уходит' + (code === 'wait_pay' ? ' (в работе один раз уйдёт «счёт выставлен»)' : '') + '.' });
  };

  event({ t: 'page', page: PAGE });
})();
