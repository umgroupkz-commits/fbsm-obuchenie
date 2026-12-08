<?php
if (!class_exists('Db')) { final class Db { static function release(): void {} } }
class Logger { function __construct($c) {} function info(...$a) {} function warn(...$a) {} }
class State { function __construct($c) {} function getMeta($k) { return $k === 'ol_bot_id' ? '7067' : null; } }
class BitrixApp { function __construct($c, $s, $l) {} }
// С 8.12.2026 окно само читает базу (самовывоз, примечания, адреса): на стенде - пустая база в памяти.
if (!class_exists('DbHandle')) {
    final class DbHandle
    {
        private static ?PDO $pdo = null;
        function __construct($c = []) {}
        function pdo(): PDO
        {
            if (self::$pdo === null) {
                self::$pdo = new PDO('sqlite::memory:');
                self::$pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
                self::$pdo->setAttribute(PDO::ATTR_DEFAULT_FETCH_MODE, PDO::FETCH_ASSOC);
                foreach (['CREATE TABLE live_contacts (dialog_id TEXT, name TEXT)',
                          'CREATE TABLE live_sends (id INTEGER, efir_date TEXT, tail TEXT, seller TEXT)',
                          'CREATE TABLE live_notes (send_id INTEGER, ok INTEGER, stage TEXT, sent_at INTEGER)',
                          'CREATE TABLE live_delivery (send_id INTEGER, pay_phone TEXT, method TEXT)'] as $q) {
                    self::$pdo->exec($q);
                }
            }
            return self::$pdo;
        }
        function __call(string $n, array $a) { return $this->pdo()->$n(...$a); }
    }
}
// Функции окна из настоящего lib_common.php (live_filter_city и др., 2026-12): классы стенда свои,
// а функции верхнего уровня и константы берём как есть.
(static function (): void {
    $src = file_get_contents('/app/lib_common.php');
    if (preg_match_all('/^const [A-Z_0-9]+ = .*?;\s*$/m', $src, $m)) {
        foreach ($m[0] as $c) { $n = preg_replace('/^const ([A-Z_0-9]+).*/s', '$1', $c); if (!defined($n)) eval($c); }
    }
    if (preg_match_all('/^function (\w+)\(.*?^}\s*$/ms', $src, $m, PREG_SET_ORDER)) {
        foreach ($m as $f) { if (!function_exists($f[1])) eval($f[0]); }
    }
})();
