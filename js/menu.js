/* The menu: steps aside while you scroll down, comes back when you scroll up. On phones it is a <details>, so it opens
   without this file; this closes it after a tap on a link, a tap outside or Esc. */
(function () {
  'use strict';
  var n = document.querySelector('.nv'), m = document.querySelector('.mm'), y = 0;
  if (n) window.addEventListener('scroll', function () {
    var s = Math.max(0, window.scrollY);
    if (Math.abs(s - y) < 6) return;
    n.classList.toggle('up', s > y && s > 160 && !(m && m.open)); y = s;
  }, { passive: true });
  if (!m) return;
  document.addEventListener('click', function (e) { if (m.open && (!m.contains(e.target) || (e.target.closest && e.target.closest('.mm nav a')))) m.open = false; });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && m.open) { m.open = false; m.querySelector('summary').focus(); } });
})();
