/* The closing letters: the name in one line, on every screen. Each letter is a window onto a site that is running: the film is
   cut to the letter's own outline, so nothing shows past its edge. A letter can get wider: point at one, or wait, and it opens.
   G holds the outlines, contour by contour: x at the narrowest, x at the widest, y (cap height 1350). They come from Anybody (OFL). */
(function () {
  'use strict';
  var st = document.querySelector('.lt'), box = st && st.querySelector('.lt-b');
  if (!box) return;
  var G = {N: [[0, 0, 0, 248, 406, 0, 248, 406, 1165, 255, 409, 1165, 305, 1371, 0, 702, 2008, 0, 702, 2008, 1350, 454, 1602, 1350, 448, 1601.5, 193, 444, 1601, 193, 391, 655, 1350, 0, 0, 1350]], A: [[0, 0, 0, 253, 425, 0, 261, 606, 351, 294, 1502, 351, 302, 1682, 0, 555, 2107, 0, 475, 1321, 1350, 76, 788, 1350], [260, 714, 536, 274, 1054, 1167, 280, 1056, 1167, 294, 1396, 536]], Y: [[172, 849, 0, 424, 1253, 0, 424, 1253, 441, 596, 2102, 1350, 342, 1644, 1350, 300, 1053, 730, 298, 1052, 730, 254, 458, 1350, 0, 0, 1350, 172, 849, 443]], E: [[0, 0, 0, 361, 1601, 0, 361, 1601, 186, 252, 406, 186, 252, 406, 595, 360, 1508, 595, 360, 1508, 778, 252, 406, 778, 252, 406, 1164, 361, 1601, 1164, 361, 1601, 1350, 0, 0, 1350]], M: [[0, 0, 0, 248, 402, 0, 248, 402, 1167, 255, 405, 1167, 311, 907, 37, 588, 1399, 37, 646, 1902, 1167, 652, 1905, 1167, 652, 1905, 0, 900, 2307, 0, 900, 2307, 1350, 495, 1647, 1350, 452, 1155, 231, 448, 1153, 231, 404, 660, 1350, 0, 0, 1350]]};
  var L = JSON.parse(box.getAttribute('data-l')), root = box.getAttribute('data-root') || '', reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var tall = matchMedia('(max-width:760px),(max-aspect-ratio:1/1)'), CAP = 1350, it = [], row, act = 0, auto = true, last = 0, vis = false, W = 0, H = 0, gap = 0, grow = 0, ph = false;
  // how wide a letter is at its narrowest and its widest, in cap heights
  function ends(c) { var a = 0, b = 0; G[c].forEach(function (k) { for (var i = 0; i < k.length; i += 3) { a = Math.max(a, k[i]); b = Math.max(b, k[i + 1]); } }); return [a / CAP, b / CAP]; }
  function at(o, v) { return o.w[0] + (o.w[1] - o.w[0]) * v; }
  function outline(c, v, sx) {
    var s = H / CAP;
    return G[c].map(function (k) { var d = ''; for (var i = 0; i < k.length; i += 3) d += (i ? 'L' : 'M') + ((k[i] + (k[i + 1] - k[i]) * v) * s * sx).toFixed(2) + ' ' + ((CAP - k[i + 2]) * s).toFixed(2); return d + 'Z'; }).join('');
  }
  function build() {
    row = document.createElement('div'); row.className = 'lt-r'; box.textContent = ''; box.appendChild(row);
    L.forEach(function (q, i) {
      var a = document.createElement('a'); a.className = 'lt-l'; a.href = root + 'work/' + q.s + '/'; a.setAttribute('aria-label', q.n + ', ' + q.c);
      a.innerHTML = '<img src="' + root + 'assets/letters/' + q.s + '.webp" alt="" draggable="false">';
      var g = document.createElement('div'); g.className = 'lt-g'; g.setAttribute('aria-hidden', 'true'); g.innerHTML = '<b></b><span></span>'; g.firstChild.textContent = q.n; g.lastChild.textContent = q.c;
      var o = { a: a, g: g, q: q, e: 0, w: ends(q.l), m: [a.firstChild], i: i }; it.push(o); row.appendChild(a); row.appendChild(g);
      a.addEventListener('pointerenter', function (e) { if (e.pointerType !== 'touch') { auto = false; act = i; } });
      a.addEventListener('focus', function () { auto = false; act = i; });
    });
    st.addEventListener('pointerleave', function () { auto = true; });
    lay(); window.addEventListener('resize', lay);
  }
  function lay() {
    W = box.clientWidth; ph = tall.matches; H = Math.round(ph ? Math.min(W * .3, innerHeight * .4) : Math.min(W * .3, innerHeight * .62));
    gap = Math.max(4, Math.round(W * (ph ? .014 : .0095))); grow = ph ? .34 : .58;
    row.style.setProperty('--h', H + 'px');
    it.forEach(function (o) { o.tw = o.g.firstChild.offsetWidth; o.gw = o.g.offsetWidth; });
    draw();
  }
  function draw() {
    var free = W - (it.length - 1) * gap, lo = 0, hi = 1, x = 0, sx;
    function v(o, u) { return u + o.e * (Math.min(1, u + grow) - u); }
    function sum(u) { return it.reduce(function (s, o) { return s + at(o, v(o, u)) * H; }, 0); }
    for (var k = 0; k < 18; k++) { var m = (lo + hi) / 2; if (sum(m) > free) hi = m; else lo = m; }
    sx = free / sum(lo); // the last bit is a stretch, so the line always fills the width
    it.forEach(function (o) {
      var u = v(o, lo), w = at(o, u) * H * sx, vw = H * 1.6, s = o.a.style, p = 'path("' + outline(o.q.l, u, sx) + '")', on = o.e > .6;
      s.transform = 'translateX(' + x.toFixed(2) + 'px)'; s.width = Math.ceil(w) + 'px'; s.webkitClipPath = p; s.clipPath = p;
      o.m.forEach(function (n) { n.style.transform = 'translateX(' + (w / 2 - o.q.x * vw).toFixed(2) + 'px) scale(' + Math.max(1.02 + o.e * .06, w / vw + .05).toFixed(3) + ')'; n.style.transformOrigin = o.q.x * 100 + '% 50%'; });
      o.g.classList.toggle('on', on); o.g.style.opacity = on || (!ph && o.tw < w - 4) ? 1 : 0;
      o.g.style.transform = 'translateX(' + (ph ? Math.max(0, Math.min(W - o.gw, x)) : x) + 'px)';
      x += w + gap;
    });
  }
  function tick(t) {
    if (!vis) return;
    requestAnimationFrame(tick);
    if (auto && !reduce && t - last > 2600) { last = t; act = (act + 1) % it.length; }
    if (!auto) last = t;
    var mv = 0; it.forEach(function (o) { var d = (o.i === act ? 1 : 0) - o.e; if (Math.abs(d) < .002) { if (d) { o.e += d; mv = 1; } } else { o.e += d * (reduce ? 1 : .085); mv = 1; } });
    if (mv) draw();
  }
  function films(on) {
    if (reduce || (navigator.connection && navigator.connection.saveData)) return;
    it.forEach(function (o) {
      if (on && !o.m[1]) { var v = document.createElement('video'); v.muted = true; v.loop = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.preload = 'auto'; v.src = root + 'assets/letters/' + o.q.s + '.mp4'; o.a.appendChild(v); o.m.push(v); draw(); }
      if (o.m[1]) { if (on) { var p = o.m[1].play(); if (p && p.catch) p.catch(function () {}); } else o.m[1].pause(); }
    });
  }
  function start(on) { var was = vis; vis = on; films(on); if (on && !was) requestAnimationFrame(tick); }
  if (!window.IntersectionObserver) { build(); start(true); return; }
  var near = new IntersectionObserver(function (es) {
    if (!es[0].isIntersecting) return;
    near.disconnect(); build();
    new IntersectionObserver(function (e) { start(e[0].isIntersecting); }, { rootMargin: '200px 0px' }).observe(box);
  }, { rootMargin: '1200px 0px' });
  near.observe(box);
})();
