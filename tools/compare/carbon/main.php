<?php
/*
  What Carbon writes, for tests/carbon_test.bx to compare with.

    composer install
    php main.php 10 > ../../../tests/data/carbon.txt     10 pairs of dates for each language
    php main.php 3000 7 > /somewhere/big.txt             many more, with another seed

  A line is: language, kind, two moments in seconds, what Carbon writes. Tabs are
  between them.
*/

require getenv('CARBON_VENDOR') ?: __DIR__.'/vendor/autoload.php';

use Carbon\Carbon;
use Carbon\CarbonInterface as C;

$count = (int) ($argv[1] ?? 10);
mt_srand((int) ($argv[2] ?? 1));

echo "# Written by tools/compare/carbon with Carbon 3.17 and PHP ".PHP_VERSION.".\n";
foreach (['en', 'fr', 'fr_CA', 'pt_BR', 'pt', 'es', 'de', 'it'] as $locale) {
    for ($i = 0; $i < $count; $i++) {
        // Of every length, from a second to 30 years.
        $a = mt_rand(0, 1_800_000_000);
        $b = $a + (int) (10 ** (mt_rand() / mt_getrandmax() * 9));
        $from = Carbon::createFromTimestampUTC($a)->locale($locale);
        $to = Carbon::createFromTimestampUTC($b)->locale($locale);
        $say = fn (string $kind, string $text) => print implode("\t", [str_replace('_', '-', $locale), $kind, $a, $b, $text])."\n";

        $say('ago', $from->diffForHumans($to, ['syntax' => C::DIFF_RELATIVE_TO_NOW]));
        $say('ahead', $to->diffForHumans($from, ['syntax' => C::DIFF_RELATIVE_TO_NOW]));
        $say('parts3', $from->diffForHumans($to, ['syntax' => C::DIFF_ABSOLUTE, 'parts' => 3]));
        $say('all', $from->diffForHumans($to, ['syntax' => C::DIFF_ABSOLUTE, 'parts' => 7]));
        $say('joined', $from->diffForHumans($to, ['syntax' => C::DIFF_ABSOLUTE, 'parts' => 3, 'join' => true]));
        $say('short', $from->diffForHumans($to, ['syntax' => C::DIFF_RELATIVE_TO_NOW, 'short' => true]));
        $say('before', $from->diffForHumans($to, ['syntax' => C::DIFF_RELATIVE_TO_OTHER]));
    }
}
