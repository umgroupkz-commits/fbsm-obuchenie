<?php
// Демо «🏷 Бланки» (21.12.2026) для тренажёра курса «Окно эфира».
// Настоящий класс KazpostBlank под другим именем: статусы, адрес строкой и проверка строк - из кода окна.
// Казпочту и базу не спрашиваем: партия, люди, адреса и трек-коды выдуманные.
$src = file_get_contents('/app/lib_kazpost_blank.php');
$src = preg_replace('/^<\?php/', '', $src);
$src = str_replace('declare(strict_types=1);', '', $src);
$src = str_replace('final class KazpostBlank', 'class KazpostBlankReal', $src);
eval($src);

class KazpostBlank extends KazpostBlankReal
{
    function __construct($db = null, ?array $conf = null) {}
    public static function loadConf(?string $path = null): ?array { return ['key' => 'demo']; }
    public static function confDraft(?string $path = null): array { return []; }
    public function newParcels(): array { return []; }
    public function parcelsDone(array $tracks): void {}

    /** Партия до создания: одна строка в порядке, на вторую бланк уже был. ?ok=1 - та же партия после создания. */
    public function rows(int $batch): array
    {
        $ok = isset($_GET['ok']);
        $at = strtotime(DEMO_DATE . ' 19:40');
        $r = static fn(int $id, int $send, string $tail, string $fio, string $ph, string $ind, string $city, string $str, string $dom, array $x = []): array
            => $x + ['id' => $id, 'batch' => 12, 'send_id' => $send, 'seq' => 1, 'tail' => $tail, 'fio' => $fio, 'phone' => $ph,
                'country' => 'Қазақстан', 'index' => $ind, 'rayon' => $city, 'naspunkt' => '-', 'street' => $str, 'house' => $dom,
                'state' => 'new', 'track' => null, 'error' => null, 'bad' => '', 'twin' => '', 'done_at' => null, 'done_by' => null];
        $roza = $r(121, 43, '9566', 'Роза Ибраева', '77010009566', '010000', 'г. Астана', 'ул. Учебная', '4',
            $ok ? ['state' => 'ok', 'track' => 'AP000009566KZ', 'done_at' => $at, 'done_by' => 'Ученик'] : []);
        return $ok ? [$roza] : [$roza, $r(122, 38, '9011', 'Алия Сарсенова', '77010009011', '050000', 'г. Алматы', 'ул. Тестовая', '3',
            ['twin' => 'AP000009011KZ 13.10 17:20, Аида'])];
    }

    public function batches(int $limit = 30): array
    {
        $ok = isset($_GET['ok']);
        return [
            ['batch' => 12, 'at' => strtotime(DEMO_DATE . ' 19:35'), 'by' => 'Ученик', 'n' => $ok ? 1 : 2, 'done' => $ok ? 1 : 0],
            ['batch' => 8, 'at' => strtotime('2026-10-13 17:20'), 'by' => 'Аида', 'n' => 4, 'done' => 4],
        ];
    }
}
