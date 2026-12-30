/* Turning objects: each film loads when it comes near the screen and runs only while you can see it. */
(function () {
  'use strict';
  var v = [].slice.call(document.querySelectorAll('video[data-turn]'));
  if (!v.length || !window.IntersectionObserver || (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches)) return;
  var o = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      var x = e.target;
      if (e.isIntersecting) { if (!x.getAttribute('src')) { x.muted = true; x.src = x.getAttribute('data-turn'); } var p = x.play(); if (p && p.catch) p.catch(function () {}); }
      else if (!x.paused) x.pause();
    });
  }, { rootMargin: '120px 0px' });
  v.forEach(function (x) { o.observe(x); });
})();
(function () {
  'use strict';
  var end = document.querySelector('.end-pic');
  if (!end) return;
  var on = function () { end.parentNode.classList.add('on'); };
  if (!window.IntersectionObserver) return on();
  var o = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { o.disconnect(); on(); } }, { threshold: 0.45 });
  o.observe(end);
})();
