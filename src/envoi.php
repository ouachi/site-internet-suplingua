<?php
// Reçoit les formulaires du site et les envoie par email à SupLingua.
// Les demandes ne sont pas enregistrées sur le serveur.
const DESTINATAIRE = 'support@suplingua.com';
const EXPEDITEUR   = 'support@suplingua.com';   // doit être une adresse de votre domaine
const LIMITE = 5;                               // envois par visiteur toutes les 10 minutes

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
function fin(int $code, bool $ok): never { http_response_code($code); echo json_encode(['ok' => $ok]); exit; }

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') fin(405, false);
$origine = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origine !== '' && preg_replace('#^https?://#', '', $origine) !== ($_SERVER['HTTP_HOST'] ?? '')) fin(403, false);

// Champ invisible : seul un robot le remplit
if (trim((string)($_POST['Site_web'] ?? '')) !== '') fin(200, true);

// PHP remplace les espaces des noms de champs par _
$champs = ['Sujet', 'Langue', 'Formation', 'Niveau', 'Nom', 'Email', 'Contact', 'Téléphone', 'Délai', 'Source', 'Disponibilités', 'Objectif', 'Message', 'Langue_du_site'];
$v = [];
foreach ($champs as $c) {
    $x = $_POST[$c] ?? '';
    if (!is_string($x) || !preg_match('//u', $x) || strlen($x) > 8000) fin(422, false);
    $x = trim(str_replace("\r", '', $x));
    if (!in_array($c, ['Objectif', 'Message'], true)) $x = preg_replace('/\s+/u', ' ', $x);
    if ($x !== '') $v[$c] = $x;
}
// Le formulaire court accepte un email ou un numéro dans le champ Contact
$email = $v['Email'] ?? $v['Contact'] ?? '';
$numero = !isset($v['Email']) && preg_match('/^\+?[0-9 .()\-]{8,20}$/', $email);
if (empty($v['Nom']) || (!$numero && !filter_var($email, FILTER_VALIDATE_EMAIL))) fin(422, false);
if (empty($v['Message']) && empty($v['Formation'])) fin(422, false);

// Limite les envois répétés : seule une empreinte de l'adresse IP est gardée, brièvement
$f = sys_get_temp_dir() . '/suplingua-' . hash('sha256', __DIR__ . ($_SERVER['REMOTE_ADDR'] ?? ''));
$passes = is_file($f) ? array_filter(explode(' ', (string)file_get_contents($f)), fn($t) => (int)$t > time() - 600) : [];
if (count($passes) >= LIMITE) fin(429, false);
@file_put_contents($f, implode(' ', [...$passes, time()]), LOCK_EX);

$type = isset($v['Message']) ? 'Message depuis le site' : (isset($v['Contact']) ? 'Bilan gratuit' : "Demande d'inscription");
$sujet = $type . ' - ' . mb_strimwidth($v['Nom'], 0, 80, '…', 'UTF-8');
$texte = '';
foreach ($v as $c => $x) $texte .= str_replace('_', ' ', $c) . ' : ' . $x . "\n";

$entetes = [
    'From' => 'Site SupLingua <' . EXPEDITEUR . '>',
    'MIME-Version' => '1.0',
    'Content-Type' => 'text/plain; charset=utf-8',
    'Content-Transfer-Encoding' => 'base64',
];
if (!$numero) $entetes['Reply-To'] = $email;
$ok = mail(DESTINATAIRE, mb_encode_mimeheader($sujet, 'UTF-8', 'B'), chunk_split(base64_encode($texte)), $entetes, '-f' . EXPEDITEUR);
fin($ok ? 200 : 500, $ok);
