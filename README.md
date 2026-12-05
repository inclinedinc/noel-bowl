# noelkhertzog.com (redesign, staging build)

Static HTML/CSS/JS rebuild of the Noel K. Hertzog Memorial Scholarship Fund website.
This branch is the website only (not the Noel Bowl game, which lives on `main`). Never merge it into `main`.

- Pages keep the old WordPress URLs (`/about-the-fund/`, `/events/2014-golf-tournament/`, ...).
- Images: WebP at 320/480/768/1024/1440 px wide in `images/`, served with `srcset` and lazy loading.
- Contact form posts to `contact.php`; the recipient address goes in `contact-config.php` on the server (not in git).
- This build carries `noindex` meta tags for staging; the production build drops them.
