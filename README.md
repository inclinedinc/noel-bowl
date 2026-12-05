# Noel Bowl

A 16-bit ice cream catching game in memory of Noel K. Hertzog (1944 – 2013).
Live at https://noelkhertzog.com/noel-bowl/

## Files
- `index.html` – the whole game (HTML, CSS and JavaScript in one file)
- `heads.png` – Noel's pixel head, 3 tilt frames facing left
- `portrait.png` – title screen head
- `noel-memorial.jpg` – portrait for the In Memory screen
- `scores.php` – public leaderboard; keeps scores in `scores.json` (not in git)
- `tools/make_head.py` – rebuilds `heads.png` from `tools/noel_head_full.png`

## Deploy
The repo is cloned on Hostinger into `public_html/noel-bowl/` of noelkhertzog.com
(hosting user `u703967031`). After pushing to `main`, run Hostinger's
"Deploy website Git repository" for that directory (or press Deploy in
hPanel → Git) to pull the new commit. Only that folder changes; the
WordPress site is not touched. `scores.json` is not tracked, so pulls keep
the leaderboard. To wipe the leaderboard, delete `scores.json` on the server.

## Run locally
`php -S localhost:8000` in this folder, then open http://localhost:8000/
