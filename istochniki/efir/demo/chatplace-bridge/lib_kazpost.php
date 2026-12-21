<?php
// Демо «Где посылка» (15.12.2026) для тренажёра курса «Окно эфира».
// Настоящий класс KazpostTrack под другим именем: тексты строк, красное и кнопки отбора - из кода окна.
// Казпочту не спрашиваем: статусы демо-посылок выдуманные, время - от момента сборки тренажёра.
$src = file_get_contents('/app/lib_kazpost.php');
$src = preg_replace('/^<\?php/', '', $src);
$src = str_replace('declare(strict_types=1);', '', $src);
$src = str_replace('final class KazpostTrack', 'class KazpostTrackReal', $src);
eval($src);

class KazpostTrack extends KazpostTrackReal
{
    public static function ensure($db): void {}
    public static function save($db, string $track, array $p, int $now): void {}
    public static function fetch(string $track, int $timeout = 6): ?array { return null; }
    public static function refresh($db, array $tracks, float $budget = self::BUDGET, int $timeout = 6): array { return [[], 0]; }

    public static function load($db, array $tracks): array
    {
        $now = time();
        $day = 86400;
        $row = static fn(array $p): array => $p + ['status' => '', 'place' => '', 'at' => 0, 'office' => '', 'office_addr' => '',
            'ready_at' => 0, 'issued_at' => 0, 'storage' => 0, 'checked_at' => $now - 1800];
        $demo = [
            // бланк только что сделан во вкладке «Бланки» (21.12)
            'AP000009566KZ' => $row(['state' => 'none']),
            // ждёт в отделении, хранение кончается через 3 дня - «⏳ кончается хранение», красным
            'AP000008809KZ' => $row(['state' => 'waiting', 'status' => 'Прибыло в отделение', 'office' => 'Шымкент, отделение 160011',
                'office_addr' => 'ул. Тауке хана, 12', 'at' => $now - 12 * $day, 'ready_at' => $now - 12 * $day, 'storage' => 15]),
            // накладная есть, а почта посылку так и не приняла - «⚠ почта не принимала», красным
            'AP000008800KZ' => $row(['state' => 'none']),
            // в пути, последнее место - сортировочный центр
            'AP000006666KZ' => $row(['state' => 'transit', 'status' => 'В пути', 'place' => 'Павлодар, сортировочный центр',
                'at' => $now - $day]),
        ];
        return array_intersect_key($demo, array_flip(array_map('strval', $tracks)));
    }
}
