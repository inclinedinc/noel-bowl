// Mobile menu + photo lightbox. Works without JS too (links open the photo).
(function () {
  var btn = document.querySelector('.nav-toggle');
  var nav = document.getElementById('main-nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  var links = Array.prototype.slice.call(document.querySelectorAll('[data-lightbox] a'));
  if (!links.length || typeof HTMLDialogElement === 'undefined') return;
  var dlg = document.createElement('dialog');
  dlg.className = 'lightbox';
  dlg.setAttribute('aria-label', 'Photo viewer');
  dlg.innerHTML = '<figure><img alt=""></figure>' +
    '<button class="lb-close" aria-label="Close">&times;</button>' +
    '<button class="lb-prev" aria-label="Previous photo">&#8249;</button>' +
    '<button class="lb-next" aria-label="Next photo">&#8250;</button>' +
    '<div class="lb-count" aria-live="polite"></div>';
  document.body.appendChild(dlg);
  var img = dlg.querySelector('img'), count = dlg.querySelector('.lb-count');
  var group = [], idx = 0;
  function show(i) {
    idx = (i + group.length) % group.length;
    var a = group[idx], t = a.querySelector('img');
    img.src = a.href;
    img.alt = t ? t.alt : '';
    count.textContent = (idx + 1) + ' of ' + group.length;
  }
  links.forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      group = Array.prototype.slice.call(a.closest('[data-lightbox]').querySelectorAll('a'));
      show(group.indexOf(a));
      dlg.showModal();
    });
  });
  dlg.querySelector('.lb-close').onclick = function () { dlg.close(); };
  dlg.querySelector('.lb-prev').onclick = function () { show(idx - 1); };
  dlg.querySelector('.lb-next').onclick = function () { show(idx + 1); };
  dlg.addEventListener('click', function (e) { if (e.target === dlg || e.target.tagName === 'FIGURE') dlg.close(); });
  dlg.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft') show(idx - 1);
    if (e.key === 'ArrowRight') show(idx + 1);
  });
  var x0 = null;
  dlg.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
  dlg.addEventListener('touchend', function (e) {
    if (x0 === null) return;
    var dx = e.changedTouches[0].clientX - x0;
    if (Math.abs(dx) > 40) show(idx + (dx < 0 ? 1 : -1));
    x0 = null;
  });
})();
