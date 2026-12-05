<?php
// Contact form handler for /about-the-fund/contact-us/
// The recipient address lives in contact-config.php on the server (not in git):
//   <?php return ['to' => 'someone@example.com', 'from' => 'website@noelkhertzog.com'];
declare(strict_types=1);

$back = '/about-the-fund/contact-us/';
function go(string $url, string $status): void {
    header('Location: ' . $url . '?status=' . $status . '#form', true, 303);
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') { go($back, 'error'); }

// Spam checks: hidden honeypot field must stay empty, and the form must not be sent instantly.
if (!empty($_POST['website'])) { go($back, 'sent'); }
$started = (int)($_POST['t'] ?? 0);
if ($started > 0 && time() - $started < 3) { go($back, 'sent'); }

$name    = trim(strip_tags((string)($_POST['name'] ?? '')));
$email   = trim((string)($_POST['email'] ?? ''));
$subject = trim(strip_tags((string)($_POST['subject'] ?? '')));
$message = trim(strip_tags((string)($_POST['message'] ?? '')));

if ($name === '' || !filter_var($email, FILTER_VALIDATE_EMAIL) || $message === '') { go($back, 'invalid'); }
foreach ([$name, $email, $subject] as $v) { if (preg_match('/[\r\n]/', $v)) { go($back, 'invalid'); } }
if (mb_strlen($message) > 5000 || mb_strlen($name) > 200 || mb_strlen($subject) > 200) { go($back, 'invalid'); }

$cfgFile = __DIR__ . '/contact-config.php';
$cfg = is_file($cfgFile) ? include $cfgFile : null;
if (!is_array($cfg) || empty($cfg['to'])) { go($back, 'setup'); }

$from = $cfg['from'] ?? ('website@' . preg_replace('/^(www|staging)\./', '', $_SERVER['HTTP_HOST'] ?? 'noelkhertzog.com'));
$body = "Name: $name\nEmail: $email\nSubject: $subject\n\n$message\n\n-- \nSent from the contact form on " . ($_SERVER['HTTP_HOST'] ?? 'the website') . "\n";
$headers = [
    'From: Noel K. Hertzog Memorial Scholarship Fund <' . $from . '>',
    'Reply-To: ' . $name . ' <' . $email . '>',
    'Content-Type: text/plain; charset=UTF-8',
];
$ok = mail($cfg['to'], '=?UTF-8?B?' . base64_encode('Website message: ' . ($subject !== '' ? $subject : 'from ' . $name)) . '?=', $body, implode("\r\n", $headers));
go($back, $ok ? 'sent' : 'error');
