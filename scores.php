<?php
// Noel Bowl leaderboard: GET returns the top 10, POST {"n":"ABC","s":1234} saves a score.
// Scores live in scores.json beside this file. The folder must be writable by the web server.
header('Content-Type: application/json');
header('Cache-Control: no-store');
$file = __DIR__ . '/scores.json';
$keep = 100;          // how many scores to keep on file
$maxScore = 1000000;  // reject obviously fake scores

function load($f) {
  if (!file_exists($f)) return [];
  $d = json_decode(file_get_contents($f), true);
  return is_array($d) ? $d : [];
}
function top($rows) {
  usort($rows, fn($a, $b) => $b['s'] <=> $a['s']);
  return array_slice(array_map(fn($r) => ['id' => $r['id'], 'n' => $r['n'], 's' => $r['s']], $rows), 0, 10);
}

if ($_SERVER['REQUEST_METHOD'] === 'GET') {
  echo json_encode(['rows' => top(load($file))]);
  exit;
}
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { http_response_code(405); echo '{"error":"method"}'; exit; }

$in = json_decode(file_get_contents('php://input'), true);
$n = strtoupper(preg_replace('/[^A-Za-z0-9]/', '', (string)($in['n'] ?? '')));
$n = substr($n, 0, 3);
$s = (int)($in['s'] ?? -1);
$id = preg_replace('/[^a-z0-9]/', '', (string)($in['id'] ?? ''));
if ($n === '' || $s < 0 || $s > $maxScore || $s % 5 !== 0 || $id === '') { http_response_code(400); echo '{"error":"bad score"}'; exit; }

// one save every 10 seconds per visitor address
$ipFile = sys_get_temp_dir() . '/noelbowl_' . md5($_SERVER['REMOTE_ADDR'] ?? 'x');
if (file_exists($ipFile) && time() - filemtime($ipFile) < 10) { http_response_code(429); echo '{"error":"slow down"}'; exit; }
@touch($ipFile);

$fp = fopen($file, 'c+');
if (!$fp || !flock($fp, LOCK_EX)) { http_response_code(500); echo '{"error":"storage"}'; exit; }
$raw = stream_get_contents($fp);
$rows = json_decode($raw ?: '[]', true);
if (!is_array($rows)) $rows = [];
$rows[] = ['id' => substr($id, 0, 24), 'n' => $n, 's' => $s, 't' => time()];
usort($rows, fn($a, $b) => $b['s'] <=> $a['s']);
$rows = array_slice($rows, 0, $keep);
ftruncate($fp, 0); rewind($fp);
fwrite($fp, json_encode($rows));
fflush($fp); flock($fp, LOCK_UN); fclose($fp);
echo json_encode(['ok' => true, 'rows' => top($rows)]);
