<?php
// Donne au site les avis validés et les dates d'examen, lus dans le tableau Google de SupLingua.
// SOURCE : lien « Application Web » du script avis-et-dates.gs. Vide : le site garde les dates écrites dans la page.
const SOURCE = '';
const DUREE = 1800;   // une nouvelle lecture du tableau toutes les 30 minutes

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-cache');
header('X-Robots-Tag: noindex');
const VIDE = '{"avis":[],"dates":[]}';
if (!preg_match('#^https://script\.google\.com/macros/s/[\w-]+/exec$#', SOURCE)) exit(VIDE);

$f = sys_get_temp_dir() . '/suplingua-donnees-' . hash('sha256', __DIR__ . SOURCE) . '.json';
$copie = is_file($f) ? (string)file_get_contents($f) : '';
if ($copie !== '' && filemtime($f) > time() - DUREE) exit($copie);
@touch($f);   // pendant la lecture, les autres visiteurs reçoivent la copie précédente

$x = @file_get_contents(SOURCE, false, stream_context_create(['http' => ['timeout' => 8]]), 0, 500000);
$d = is_string($x) ? json_decode($x, true) : null;
if (!is_array($d) || !is_array($d['avis'] ?? null) || !is_array($d['dates'] ?? null)) {
    if ($copie === '') @unlink($f);
    exit($copie !== '' ? $copie : VIDE);
}
// Seuls ces champs peuvent sortir, même si le tableau change
$garde = fn(array $l, array $c) => array_map(fn($v) => array_map(fn($y) => is_scalar($y) ? mb_substr((string)$y, 0, 1500) : '', array_intersect_key($v, array_flip($c))), array_values(array_filter($l, 'is_array')));
$r = json_encode([
    'avis' => $garde($d['avis'], ['prenom', 'note', 'texte', 'formation', 'langue', 'publie', 'experience']),
    'dates' => $garde($d['dates'], ['jour', 'heure', 'examen', 'ville', 'centre', 'prix', 'lien']),
], JSON_UNESCAPED_UNICODE);
if ($r === false) exit($copie !== '' ? $copie : VIDE);
@file_put_contents($f, $r, LOCK_EX);
echo $r;
