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
import re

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
# Рисунки для остальных курсов (26.12.2026): люди, товар, время, деньги, программа, документы.
RIS.update({
    'chelovek': _r('<circle class="g c-st" cx="32" cy="15" r="10"/><path class="g c-st" d="M12 52c0-26 40-26 40 0Z"/>'),
    'dvoe': _r('<circle class="g c-ok" cx="19" cy="17" r="8"/><path class="g c-ok" d="M4 50c0-24 30-24 30 0Z"/><circle class="g c-st" cx="45" cy="17" r="8"/><path class="g c-st" d="M30 50c0-24 30-24 30 0Z"/>'),
    'serdit': _r('<circle class="g c-ba" cx="24" cy="28" r="20"/><path class="l" d="m12 20 8 4m16-4-8 4"/><circle cx="18" cy="28" r="1.5" class="l"/><circle cx="30" cy="28" r="1.5" class="l"/><path class="l" d="M16 40c3-6 13-6 16 0"/><path class="l nl" d="M54 6v18"/><circle class="BA" cx="54" cy="33" r="3"/>'),
    'ulybka': _r('<circle class="g c-ok" cx="32" cy="28" r="23"/><circle cx="24" cy="22" r="2" class="l"/><circle cx="40" cy="22" r="2" class="l"/><path class="l" d="M20 33c5 11 19 11 24 0"/>'),
    'shchit': _r('<path class="g c-ok" d="M32 3c7 5 14 7 22 7 0 21-6 35-22 43C16 45 10 31 10 10c8 0 15-2 22-7Z"/><path class="l ol" d="m21 27 8 8 15-17"/>'),
    'chasy': _r('<circle class="g c-wa" cx="32" cy="28" r="23"/><path class="l" d="M32 12v16l11 7"/><path class="l" d="M32 5v3M32 48v3M9 28h3M52 28h3"/>'),
    'kalendar': _r('<rect class="g c-st" x="8" y="8" width="48" height="43" rx="4"/><path class="l" d="M8 19h48M20 3v10M44 3v10"/><path class="ST" d="M16 26h7v6h-7ZM29 26h7v6h-7ZM42 26h7v6h-7ZM16 38h7v6h-7ZM29 38h7v6h-7Z"/>'),
    'telefon': _r('<rect class="g c-ok" x="19" y="3" width="26" height="50" rx="5"/><path class="l" d="M27 9h10"/><circle class="OK" cx="32" cy="45" r="3"/><path class="l" d="M10 17c-4 6-4 14 0 20M54 17c4 6 4 14 0 20"/>'),
    'korobka': _r('<path class="g c-wa" d="M7 17h50v35H7Z"/><path class="g" d="M7 17 15 5h34l8 12Z"/><path class="l" d="M32 5v24M25 29h14V17H25Z"/>'),
    'gruzovik': _r('<path class="g c-st" d="M3 11h34v31H3Z"/><path class="g" d="M37 21h13l10 11v10H37Z"/><path class="l" d="M45 21v11h15"/><circle class="g c-wa" cx="15" cy="44" r="6.5"/><circle class="g c-wa" cx="48" cy="44" r="6.5"/>'),
    'polka': _r('<path class="l" d="M6 3v50M58 3v50M6 24h52M6 47h52"/><rect class="g c-st" x="12" y="17" width="18" height="7" rx="2"/><rect class="g c-ok" x="12" y="10" width="18" height="7" rx="2"/><rect class="g c-wa" x="36" y="17" width="16" height="7" rx="2"/><rect class="g c-wa" x="12" y="40" width="16" height="7" rx="2"/><rect class="g c-st" x="34" y="40" width="18" height="7" rx="2"/><rect class="g c-ba" x="34" y="33" width="18" height="7" rx="2"/>'),
    'veshalka': _r('<path class="l" d="M32 14V9c0-7 10-6 8 0"/><path class="g c-st" d="M32 14 8 28l6 6 6-3v21h24V31l6 3 6-6Z"/><path class="l" d="M26 18c2 5 10 5 12 0"/>'),
    'birka': _r('<path class="g c-wa" d="M18 4h28l8 10v38H10V14Z"/><circle class="g" cx="32" cy="13" r="3.5"/><path class="l" d="M18 26v16M23 26v16M27 26v16M33 26v16M37 26v16M42 26v16M46 26v16"/>'),
    'skaner': _r('<path class="g c-st" d="M8 6h28l6 14H22l-4 26a5 5 0 0 1-10 0Z"/><path class="l nl" d="M46 13h13"/><path class="l" d="M50 26v20M55 26v20M60 26v20M45 26v20" /><path class="l" d="M21 26h6l-2 7"/>'),
    'poyas': _r('<path class="g c-wa" d="M3 17h58v12H3Z"/><path class="g c-wa" d="m27 28-9 23 9 2 7-22ZM37 28l9 23-9 2-7-22Z"/><rect class="g" x="24" y="13" width="16" height="20" rx="4"/>'),
    'tkan': _r('<path class="g c-st" d="M12 12h36c8 0 8 16 0 16H12Z"/><ellipse class="g" cx="12" cy="20" rx="5" ry="8"/><path class="g c-st" d="M20 28h32v22c-5-5-8 3-13-1s-7 4-19 0Z"/><path class="l" d="M27 35h18M27 42h18" stroke-dasharray="4 4"/>'),
    'stirka': _r('<path class="g c-st" d="M5 18h54l-6 33H11Z"/><path class="l" d="M7 26c6-5 9 5 16 0s11 5 17 0 11 5 17 0"/><path class="l" d="M18 10V5M32 10V3M46 10V5"/>'),
    'kubok': _r('<path class="g c-wa" d="M18 4h28v16c0 18-28 18-28 0Z"/><path class="l" d="M18 9H7c0 11 4 15 12 15M46 9h11c0 11-4 15-12 15M32 34v10"/><path class="g c-wa" d="M19 44h26v8H19Z"/>'),
    'medal': _r('<path class="g c-st" d="m18 3 10 20 8-3L28 3ZM46 3 36 23l-8-3 8-17Z"/><circle class="g c-wa" cx="32" cy="37" r="15"/><path class="l wl" d="m25 37 5 5 9-10"/>'),
    'banknota': _r('<rect class="g c-ok" x="4" y="12" width="56" height="32" rx="4"/><circle class="g" cx="32" cy="28" r="10"/><path class="l ol" d="M26 24h12M26 28h12M32 28v7"/><path class="l" d="M11 19h4M49 37h4"/>'),
    'fibsimik': _r('<circle class="g c-wa" cx="32" cy="28" r="24"/><circle class="l wl" cx="32" cy="28" r="18"/><path class="l" d="M27 39V18h12M27 28h9"/>'),
    'grafik': _r('<path class="l" d="M7 4v47h52"/><rect class="g c-st" x="14" y="33" width="10" height="18"/><rect class="g c-st" x="29" y="23" width="10" height="28"/><rect class="g c-ok" x="44" y="11" width="10" height="40"/>'),
    'spisok': _r('<rect class="g" x="11" y="7" width="42" height="46" rx="4"/><rect class="g c-wa" x="23" y="2" width="18" height="10" rx="3"/><path class="l ol" d="m17 21 3 3 6-6M17 32l3 3 6-6M17 43l3 3 6-6"/><path class="l" d="M32 22h14M32 33h14M32 44h14"/>'),
    'klyuch': _r('<circle class="g c-wa" cx="18" cy="28" r="13"/><circle class="g" cx="18" cy="28" r="5"/><path class="l wl" d="M31 28h28v10M48 28v8"/>'),
    'komp': _r('<rect class="g c-st" x="6" y="4" width="52" height="35" rx="3"/><rect class="g" x="12" y="10" width="40" height="23"/><path class="ST" d="M12 10h40v6H12Z"/><path class="l" d="M18 22h20M18 28h12M25 39v9M39 39v9M17 51h30"/>'),
    'knopka': _r('<rect class="g c-ok" x="5" y="7" width="54" height="23" rx="8"/><path class="l ol" d="m15 18 5 5 9-10"/><path class="g" d="m40 53-8-11c-2-4 2-6 5-3l3 4V23c0-4 6-4 6 0v12l8 2c4 1 5 4 4 8l-2 8Z"/>'),
    'telegram': _r('<path class="g c-st" d="M4 28 60 5 50 50 33 38l-9 11-3-16Z"/><path class="l" d="M21 33 60 5 33 38"/>'),
    'kolokol': _r('<path class="g c-wa" d="M32 5c-11 0-16 8-16 18 0 12-4 15-8 20h48c-4-5-8-8-8-20 0-10-5-18-16-18Z"/><path class="g" d="M25 43c0 11 14 11 14 0Z"/>'),
    'efir': _r('<rect class="g c-st" x="4" y="13" width="39" height="30" rx="5"/><path class="g c-st" d="m43 24 17-9v26l-17-9Z"/><circle class="BA" cx="15" cy="23" r="4.5"/><path class="l" d="M24 23h12M12 34h24"/>'),
    'mikrofon': _r('<rect class="g c-ba" x="23" y="3" width="18" height="30" rx="9"/><path class="l" d="M14 24c0 23 36 23 36 0M32 42v10M21 52h22"/>'),
    'zvezda': _r('<path class="g c-wa" d="m32 3 8 17 19 2-14 13 4 18-17-9-17 9 4-18L5 22l19-2Z"/>'),
    'dokument': _r('<path class="g" d="M12 3h28l12 12v38H12Z"/><path class="l" d="M40 3v12h12M20 22h24M20 30h24"/><path class="l sl" d="M20 44c4-7 6 5 10-1s5 2 12-2"/>'),
    'pasport': _r('<rect class="g c-st" x="4" y="9" width="56" height="38" rx="5"/><circle class="g" cx="19" cy="23" r="6"/><path class="g" d="M9 41c0-14 20-14 20 0Z"/><path class="l" d="M36 21h17M36 29h17M36 37h10"/>'),
    'dver': _r('<path class="l" d="M4 52h56"/><path class="g c-wa" d="M14 4h27v48H14Z"/><circle class="WA" cx="35" cy="29" r="2.5"/><path class="l wl" d="M46 28h14m-6-7 7 7-7 7"/>'),
    'vnimanie': _r('<path class="g c-wa" d="M32 4 61 51H3Z"/><path class="l wl" d="M32 21v14"/><circle class="WA" cx="32" cy="43" r="2.8"/>'),
    'korzina': _r('<path class="g c-ba" d="M13 15h38l-4 38H17Z"/><path class="l" d="M7 15h50M24 15V6h16v9M26 24l1 20M38 24l-1 20"/>'),
    'schet': _r('<rect class="g c-st" x="13" y="3" width="38" height="50" rx="4"/><rect class="g" x="19" y="9" width="26" height="10"/><path class="ST" d="M19 25h6v6h-6ZM29 25h6v6h-6ZM39 25h6v6h-6ZM19 35h6v6h-6ZM29 35h6v6h-6ZM39 35h6v12h-6ZM19 45h16v3H19Z"/>'),
    'tochka': _r('<path class="g c-ba" d="M32 53C18 35 14 30 14 21c0-24 36-24 36 0 0 9-4 14-18 32Z"/><circle class="g" cx="32" cy="21" r="7"/>'),
    'pochta': _r('<rect class="g c-wa" x="5" y="10" width="54" height="37" rx="3"/><path class="l" d="m5 13 27 21 27-21"/>'),
    'qr': _r('<rect class="g" x="9" y="4" width="46" height="48" rx="4"/><path class="l wl" d="M16 11h12v12H16ZM36 11h12v12H36ZM16 32h12v12H16Z"/><path class="WA" d="M36 32h5v5h-5ZM43 38h5v6h-5ZM36 40h4v4h-4Z"/>'),
    'karta': _r('<rect class="g c-st" x="4" y="10" width="56" height="36" rx="5"/><path class="ST" d="M4 18h56v7H4Z"/><path class="l" d="M11 37h14M44 37h9"/>'),
    'kassa': _r('<path class="g c-st" d="M10 26h44l6 26H4Z"/><rect class="g c-ok" x="14" y="5" width="26" height="13" rx="2"/><path class="l" d="M27 18v8M17 34h4M26 34h4M35 34h4M44 34h4M16 42h4M26 42h4M35 42h4M45 42h4"/>'),
    'serdce': _r('<path class="g c-ba" d="M32 52C8 36 3 26 5 16 8 2 26 1 32 14 38 1 56 2 59 16c2 10-3 20-27 36Z"/>'),
    'zerkalo': _r('<rect class="g c-st" x="6" y="3" width="26" height="46" rx="13"/><path class="l" d="M13 20l9-9M13 30l13-13M11 53h16M19 49v4"/><circle class="g c-ok" cx="48" cy="18" r="6"/><path class="g c-ok" d="M38 51V37c0-14 20-14 20 0v14Z"/>'),
    'kniga': _r('<path class="g c-st" d="M32 12C24 5 14 5 5 7v40c9-2 19-2 27 5 8-7 18-7 27-5V7c-9-2-19-2-27 5Z"/><path class="l" d="M32 12v40M12 18h12M12 26h12M40 18h12M40 26h12"/>'),
    'lampa': _r('<path class="g c-wa" d="M32 3c-22 0-24 22-10 32v7h20v-7C56 25 54 3 32 3Z"/><path class="l" d="M23 47h18M26 53h12M27 24l5 5 5-5M32 29v13"/>'),
    'metla': _r('<path class="l" d="M50 3 31 28"/><path class="g c-wa" d="m24 23 15 11-6 18H7c8-6 12-15 17-29Z"/><path class="l" d="m18 52 8-12M27 52l5-9"/><path class="l sl" d="M48 41v8M44 45h8"/>'),
    'magazin': _r('<path class="g" d="M9 24h46v28H9Z"/><path class="g c-ba" d="M11 5h42l7 17c-4 7-12 5-14 0-3 6-11 6-14 0-3 6-11 6-14 0-2 5-10 7-14 0Z"/><rect class="g c-st" x="15" y="33" width="16" height="12"/><path class="g c-wa" d="M38 32h11v20H38Z"/>'),
    'sklad': _r('<path class="g c-st" d="M4 21 32 4l28 17v31H4Z"/><path class="g" d="M14 28h36v24H14Z"/><path class="g c-wa" d="M19 40h12v12H19ZM33 40h12v12H33ZM26 29h12v11H26Z"/>'),
    'instrument': _r('<path class="g c-wa" d="M41 4c-11 1-15 11-11 19L6 45c-3 5 3 11 8 7l23-23c8 3 18-2 18-13l-9 8-9-3-2-9Z"/><circle class="g" cx="12" cy="46" r="2"/>'),
    'santimetr': _r('<path class="g c-wa" d="M4 36h56v14H4Z"/><path class="l" d="M12 36v7M20 36v5M28 36v7M36 36v5M44 36v7M52 36v5"/><circle class="g c-wa" cx="18" cy="21" r="14"/><circle class="g" cx="18" cy="21" r="5"/>'),
    'podarok': _r('<path class="g c-ba" d="M8 25h48v27H8Z"/><path class="g c-ba" d="M4 15h56v11H4Z"/><path class="g c-wa" d="M27 15h10v37H27Z"/><path class="l" d="M32 15C20 13 17 2 25 3c5 1 7 6 7 12 0-6 2-11 7-12 8-1 5 10-7 12Z"/>'),
    'vesy': _r('<path class="l" d="M32 5v45M20 51h24M9 13h46"/><path class="g c-st" d="M2 32 10 13l8 19c-2 9-14 9-16 0Z"/><path class="g c-ok" d="M46 32l8-19 8 19c-2 9-14 9-16 0Z"/>'),
    'povtor': _r('<path class="l wl" d="M52 21C47 4 20 2 12 19m0 0-2-11m2 11 11-2M12 35c5 17 32 19 40 2m0 0 2 11m-2-11-11 2"/>'),
    'lestnica': _r('<path class="g c-ok" d="M5 51V39h13V28h13V17h13V6h15v45Z"/><path class="l" d="M7 27 26 9m0 0-9 1m9-1-1 9"/>'),
    'manekeny': _r('<path class="l" d="M19 40v12M12 52h14M45 40v12M38 52h14"/><path class="g c-st" d="M14 6h10l5 8-3 11 2 15H10l2-15-3-11Z"/><path class="g c-wa" d="M40 6h10l5 8-3 11 2 15H36l2-15-3-11Z"/>'),
    'obuv': _r('<path class="g c-st" d="M6 9c6 5 11 5 17 0l6 15c4 6 12 7 22 9 6 1 8 5 7 12H5Z"/><path class="g" d="M5 43h54v7H5Z"/><path class="l" d="m27 22-6 3M31 28l-5 5"/>'),
    'net': _r('<circle class="g c-ba" cx="32" cy="28" r="23"/><path class="l nl" d="m22 18 20 20m0-20L22 38"/>'),
    'da': _r('<circle class="g c-ok" cx="32" cy="28" r="23"/><path class="l ol" d="m20 28 9 9 16-19"/>'),
})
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


def PARY(*stroki, shapka=None):
    """Две колонки «что - значение» вместо таблицы на две колонки: (слева, справа). shapka - подписи колонок."""
    return ('<div class="k k-pary">' + ('<p class="sh"><span>' + shapka[0] + '</span><span>' + shapka[1] + '</span></p>' if shapka else '')
            + '<ul>' + ''.join('<li><div>' + a + '</div><div>' + b + '</div></li>' for a, b in stroki) + '</ul></div>')


def CIFRY(*punkty):
    """Крупные числа в ряд: (цвет, число, подпись)."""
    return '<ul class="k k-cif">' + ''.join('<li class="' + _c(c) + '"><span class="n">' + n + '</span><p>' + t + '</p></li>' for c, n, t in punkty) + '</ul>'



def NB(h):
    """Неразрывный пробел внутри чисел и перед % и ₸: «20 000 ₸» не рвётся между строками (ставится при сборке, в источниках - обычный)."""
    return re.sub(r'(?<=\d) (?=\d{3}(?!\d)|[%₸])', '\u00a0', h)


def P(*abzacy):
    return ''.join('<p>' + a + '</p>' for a in abzacy)


def H(t):
    return '<h3>' + t + '</h3>'


def ROBOT(tag, *teksty):
    """Прежняя рамка «что делает программа» (класс robot)."""
    return '<div class="robot"><span class="tag">' + tag + '</span>' + P(*teksty) + '</div>'


def NELZYA(*teksty, tag='Так делать нельзя'):
    """Прежняя рамка «так делать нельзя» (класс pitfall)."""
    return '<div class="pitfall"><span class="tag">' + tag + '</span>' + P(*teksty) + '</div>'


def KEIS(situaciya, razbor):
    return '<div class="keis"><span class="tag">Кейс</span><p>' + situaciya + '</p><details><summary>Разбор</summary><p>' + razbor + '</p></details></div>'


def PAMYATKA_SSYLKA(imya, zag, tekst):
    """Карточка-ссылка из курса на памятку platforma/pamyatki/<имя>.html (язык подставляет сборка казахской копии)."""
    return ('<a class="k k-pamyatka" href="../pamyatki/' + imya + '.html" target="_blank" rel="noopener">' + RIS['listok'].replace('0 0 64 56', '10 0 44 56')
            + '<div>' + _t(zag, tekst) + '</div></a>')
