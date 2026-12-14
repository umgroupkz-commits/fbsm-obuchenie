<?php
if (!class_exists("BotData")) { class BotData { function __construct($c = []) {} function settings(): array { return []; } function saveSetting($k, $v): void {}
    // «Из чата, нет в 1С» (с 14.12.2026): заказы, надиктованные боту. Клиенты и слова выдуманные.
    function chatOrdersOpen($lo, $st, string $a, string $z): array
    {
        $r = static function (string $d, string $ch, string $city, array $tails, string $tm, array $items): array {
            static $id = 900;
            $at = strtotime(DEMO_DATE . ' ' . $tm);
            $out = [];
            foreach ($items as $i) { $out[] = ['color' => $i[0], 'size' => $i[1], 'raw' => $i[2], 'at' => $at]; }
            return ['dialog_id' => $d, 'chat_id' => $d, 'channel' => $ch, 'city' => $city, 'day' => DEMO_DATE, 'tails' => $tails,
                'ids' => [++$id], 'first' => $at, 'last' => $at, 'items' => $out];
        };
        return [
            $r('chat201', 'WhatsApp', 'Астана', ['4417'], '17:20', [['серый', 'M', 'Костюм серый с капюшоном, размер M, 4417']]),
            $r('chat202', 'Instagram Direct', '', ['3308'], '17:45', [['молочный', 'S', 'Хочу кардиган молочный S, мои цифры 3308']]),
            $r('chat203', 'WhatsApp', 'Астана', ['6620'], '18:10', [['чёрный', 'L', 'Брюки чёрные L, последние цифры 6620']]),
            $r('chat204', 'WhatsApp', 'Астана', [], '18:30', [['белая', '', 'Запишите мне белую футболку, как на ведущей']]),
        ];
    }
} }
