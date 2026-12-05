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
Pushing to `main` deploys through Hostinger's Git auto-deploy into
`public_html/noel-bowl/` on noelkhertzog.com. The WordPress site is not touched.
To wipe the leaderboard, delete `scores.json` on the server.

## Run locally
`php -S localhost:8000` in this folder, then open http://localhost:8000/
