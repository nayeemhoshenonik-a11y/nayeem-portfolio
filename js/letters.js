/* The closing letters. The letterform is live text over a film (white over it, blended away inside the letter), so it can
   get wider: point at a letter, or wait, and it opens. Films load only when the letters are about to be seen. */
(function () {
  'use strict';
  var st = document.querySelector('.lt'), box = st && st.querySelector('.lt-b');
  if (!box) return;
  var L = JSON.parse(box.getAttribute('data-l')), root = box.getAttribute('data-root') || '', reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var tall = matchMedia('(max-width:760px),(max-aspect-ratio:1/1)'), S = [50, 60, 70, 80, 90, 100, 110, 120, 130, 140, 150], it = [], rows = [], act = 0, auto = true, last = 0, vis = false, cap, base;
  function met(ch) { var s = document.createElement('span'); s.style.cssText = 'position:absolute;visibility:hidden;font:680 200px/1 Anybody'; s.textContent = ch; box.appendChild(s); var w = S.map(function (v) { s.style.fontStretch = v + '%'; return s.getBoundingClientRect().width / 200; }); s.remove(); return w; }
  function at(w, v) { var k = Math.min(S.length - 2, Math.max(0, (v - 50) / 10 | 0)), f = (v - S[k]) / 10; return w[k] + (w[k + 1] - w[k]) * f; }
  function build() {
    var c = document.createElement('canvas').getContext('2d'); c.font = '680 200px Anybody'; var m = c.measureText('E'), A = m.fontBoundingBoxAscent / 200, D = m.fontBoundingBoxDescent / 200;
    cap = m.actualBoundingBoxAscent / 200; base = .5 - (A + D) / 2 + A;
    L.forEach(function (q, i) {
      var a = document.createElement('a'); a.className = 'lt-l'; a.href = root + 'work/' + q.s + '/'; a.setAttribute('aria-label', q.n + ', ' + q.c);
      a.innerHTML = '<img src="' + root + 'assets/letters/' + q.s + '.webp" alt="" loading="lazy" draggable="false"><i aria-hidden="true"><span>' + q.l + '</span></i>';
      var g = document.createElement('div'); g.className = 'lt-g'; g.setAttribute('aria-hidden', 'true'); g.innerHTML = '<b></b><span></span>'; g.firstChild.textContent = q.n; g.lastChild.textContent = q.c;
      var o = { a: a, g: g, q: q, e: 0, w: met(q.l), m: [a.firstChild], s: a.querySelector('span'), i: i }; it.push(o);
      a.addEventListener('pointerenter', function (e) { if (e.pointerType !== 'touch') { auto = false; act = i; } });
      a.addEventListener('focus', function () { auto = false; act = i; });
    });
    st.addEventListener('pointerleave', function () { auto = true; });
    lay(); window.addEventListener('resize', lay);
  }
  function lay() {
    box.textContent = ''; rows = [];
    var W = box.clientWidth, ph = tall.matches, n = ph ? 2 : 1, H = Math.round(ph ? Math.min(W * .62, innerHeight * .3) : Math.min(W * .3, innerHeight * .62));
    for (var k = 0; k < n; k++) { var el = document.createElement('div'); el.className = 'lt-r'; el.style.setProperty('--h', H + 'px'); box.appendChild(el); var own = ph ? it.slice(k * 3, k * 3 + 3) : it; own.forEach(function (o) { el.appendChild(o.a); el.appendChild(o.g); o.tw = o.g.firstChild.offsetWidth; }); rows.push({ own: own, H: H, W: W, gap: ph ? 8 : 12 }); }
    draw();
  }
  function draw() {
    rows.forEach(function (r) {
      var fs = r.H / cap, W = r.W - (r.own.length - 1) * r.gap, lo = 50, hi = 150;
      function wide(o, u) { return u + o.e * (Math.min(150, u + 58) - u); }
      function tot(u) { return r.own.reduce(function (s, o) { return s + at(o.w, wide(o, u)) * fs; }, 0); }
      for (var k = 0; k < 18; k++) { var m = (lo + hi) / 2; if (tot(m) > W) hi = m; else lo = m; }
      var sc = Math.min(1.4, Math.max(.4, W / tot(lo))), x = 0;
      r.own.forEach(function (o) {
        var v = wide(o, lo), w = at(o.w, v) * fs * sc, X = Math.round(x), s = o.s.style, vw = r.H * 1.6;
        o.a.style.transform = 'translateX(' + X + 'px)'; o.a.style.width = Math.round(x + w) - X + 'px';
        s.fontSize = fs + 'px'; s.fontStretch = v + '%'; s.left = '2px'; s.top = 2 + r.H - base * fs + 'px'; s.transform = 'scaleX(' + sc + ')';
        o.m.forEach(function (n) { n.style.transform = 'translateX(' + -o.q.x * vw + 'px) scale(' + (1.02 + o.e * .06) + ')'; n.style.transformOrigin = o.q.x * 100 + '% 50%'; });
        o.g.style.transform = 'translateX(' + (x + ('AY'.indexOf(o.q.l) < 0 ? w * .032 : 0)) + 'px)'; o.g.classList.toggle('on', o.e > .6); o.g.style.opacity = o.e > .5 || o.tw < w - 4 ? 1 : 0;
        x += w + r.gap;
      });
    });
  }
  var idle = false;
  function tick(t) {
    if (!vis) { idle = true; return; }
    requestAnimationFrame(tick);
    if (auto && !reduce && t - last > 2600) { last = t; act = (act + 1) % 6; }
    if (!auto) last = t;
    var mv = 0; it.forEach(function (o) { var d = (o.i === act ? 1 : 0) - o.e; if (Math.abs(d) < .002) { if (d) { o.e += d; mv = 1; } } else { o.e += d * (reduce ? 1 : .085); mv = 1; } });
    if (mv) draw();
  }
  function films(on) {
    if (reduce || (navigator.connection && navigator.connection.saveData)) return;
    it.forEach(function (o) {
      if (on && !o.m[1]) { var v = document.createElement('video'); v.muted = true; v.loop = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.preload = 'auto'; v.src = root + 'assets/letters/' + o.q.s + '.mp4'; o.a.insertBefore(v, o.a.lastChild); o.m.push(v); draw(); }
      if (o.m[1]) { if (on) { var p = o.m[1].play(); if (p && p.catch) p.catch(function () {}); } else o.m[1].pause(); }
    });
  }
  function go() { document.fonts.load('680 100px Anybody', 'NAYEEM').then(function () { build(); seen(); }); }
  function seen() {
    if (!window.IntersectionObserver) { vis = true; films(true); requestAnimationFrame(tick); return; }
    new IntersectionObserver(function (es) { vis = es[0].isIntersecting; films(vis); if (vis) requestAnimationFrame(tick); }, { rootMargin: '200px 0px' }).observe(box);
  }
  if (window.IntersectionObserver) { var o = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { o.disconnect(); go(); } }, { rootMargin: '1200px 0px' }); o.observe(box); } else go();
})();
