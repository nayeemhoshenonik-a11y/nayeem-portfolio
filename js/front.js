/* The first screen: the name, the portrait, the laptop and the phone each follow a mouse by a different amount, so the
   picture has depth. Touch screens and reduced motion keep it still; the slow float of the devices is CSS. */
(function () {
  'use strict';
  var s = document.querySelector('.fr');
  if (!s || !window.matchMedia || !matchMedia('(hover:hover) and (pointer:fine)').matches || matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  var mx = 0, my = 0, x = 0, y = 0, on = 0;
  function step() {
    x += (mx - x) * .07; y += (my - y) * .07; s.style.setProperty('--x', x.toFixed(4)); s.style.setProperty('--y', y.toFixed(4));
    on = Math.abs(mx - x) + Math.abs(my - y) > .002 ? requestAnimationFrame(step) : 0;
  }
  s.addEventListener('pointermove', function (e) {
    if (e.pointerType !== 'mouse') return;
    mx = e.clientX / innerWidth * 2 - 1; my = e.clientY / innerHeight * 2 - 1; if (!on) on = requestAnimationFrame(step);
  }, { passive: true });
})();
