/* Menu on phones: a <details>, so it opens without this file. This closes it after a tap on a link, a tap outside or Esc. */
(function () {
  'use strict';
  var m = document.querySelector('.mm');
  if (!m) return;
  document.addEventListener('click', function (e) {
    if (m.open && (!m.contains(e.target) || (e.target.closest && e.target.closest('.mm nav a')))) m.open = false;
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && m.open) { m.open = false; m.querySelector('summary').focus(); }
  });
})();
