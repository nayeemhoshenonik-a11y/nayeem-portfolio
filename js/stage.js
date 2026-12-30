/* Case studies: the project's film in the theatre of the home page. The curtain opens, the hall takes its light from the film. */
(function () {
  'use strict';
  var set = document.querySelector('[data-hall]');
  if (!set) return;
  var cv = set.querySelector('canvas'), film = set.querySelector('.cn-film'), src = film.getAttribute('data-v');
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches, cur = film.querySelector('img');
  var acc = set.getAttribute('data-acc'), base = [1, 3, 5].map(function (i) { return Math.pow(parseInt(acc.slice(i, i + 2), 16) / 255, 2.2) * 0.8 + 0.03; });
  var want = [base, base, base], got = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], vis = true, last = 0, lastS = 0, t0 = 0, hall = null;
  function plain() { hall = null; set.classList.add('still', 'ready'); }
  if (src) {
    var v = document.createElement('video');
    v.muted = true; v.defaultMuted = true; v.loop = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.preload = 'auto'; v.poster = cur.src; v.src = src;
    film.appendChild(v); cur = v;
  }
  function run() { if (!src || reduce) return; if (vis && !document.hidden) { var p = cur.play(); if (p && p.catch) p.catch(function () {}); } else if (!cur.paused) cur.pause(); }
  var sm = document.createElement('canvas'), sc = null; sm.width = 12; sm.height = 8;
  try { sc = sm.getContext('2d', { willReadFrequently: true }); } catch (e) {}
  function sample() {
    if (!sc || (cur.tagName === 'VIDEO' && cur.readyState < 2)) return;
    var d;
    try { sc.drawImage(cur, 0, 0, 12, 8); d = sc.getImageData(0, 0, 12, 8).data; } catch (e) { return; }
    want = [0, 1, 2].map(function (k) {
      var a = [0, 0, 0];
      for (var y = 0; y < 8; y++) for (var x = k * 4; x < k * 4 + 4; x++) for (var c = 0; c < 3; c++) a[c] += Math.pow(d[(y * 12 + x) * 4 + c] / 255, 2.2);
      var l = a[0] * 0.25 + a[1] * 0.6 + a[2] * 0.15;
      return a.map(function (q) { return Math.max(0, l + (q - l) * 1.55) / 32; });
    });
  }
  hall = window.makeHall && window.makeHall(cv, set.getAttribute('data-hall'), function (ok) { if (!ok) { plain(); return; } t0 = performance.now() + (reduce ? -9e4 : 500); setTimeout(function () { set.classList.add('ready'); }, 650); });
  if (!hall) plain();
  function loop(now) {
    if (!hall) return;
    requestAnimationFrame(loop);
    if (!vis || document.hidden || !t0 || now - last < 30) return;
    var dt = Math.min(0.1, (now - last) / 1000); last = now;
    if (now - lastS > 120) { lastS = now; sample(); }
    var f = 1 - Math.exp(-dt * 5), o = Math.min(1, Math.max(0, (now - t0) / 1900));
    o = o < 0.5 ? 4 * o * o * o : 1 - Math.pow(-2 * o + 2, 3) / 2;
    for (var i = 0; i < 3; i++) for (var j = 0; j < 3; j++) got[i][j] += (want[i][j] - got[i][j]) * f;
    hall.draw(reduce ? 3 : now / 1000, { open: o, house: 1.15 - 0.62 * o, beam: 1.9 * Math.min(1, o * 1.6), c: got });
  }
  requestAnimationFrame(loop);
  if (window.IntersectionObserver) new IntersectionObserver(function (es) { vis = es[0].isIntersecting; run(); }).observe(set); else run();
  document.addEventListener('visibilitychange', run);
})();
