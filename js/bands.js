/* The first screen: one band of colour per website, in the order of the colour wheel. The band under the pointer opens and
   shows the site; the ones next to it lean open. Left alone, it travels from site to site by itself.
   Colours come first and need no download; then the picture sheet (assets/bands, made by tools/bands.py); a film only for the
   band that stays open. On a tall screen the bands lie down, so the open one still has the full width. */
(function () {
  'use strict';
  var st = document.getElementById('top'), box = st && st.querySelector('.bn-c'), D = window.PORTFOLIO;
  if (!box || !D) return;
  var cv = box.querySelector('canvas'), X = cv.getContext('2d'), tag = box.querySelector('.bn-l'), LOOP = JSON.parse(box.getAttribute('data-loops'));
  if (!X) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches, save = navigator.connection && navigator.connection.saveData;
  var N = box.getAttribute('data-order').split(',').map(function (k) { var p = D.projects[+k], a = p.ar.split('/'); return { k: +k, p: p, im: null, r: Math.min(1.78, Math.max(1.5, a[0] / a[1])) }; }), M = N.length;
  var AUTO = Object.keys(LOOP).map(function (s) { for (var i = 0; i < M; i++) if (N[i].p.slug === s) return i; return -1; }).filter(function (i) { return i >= 0; });
  var COLS = 8, sheet = null, W = 0, H = 0, L = 0, C = 0, dpr = 1, lie = false, open = 0, f = AUTO[0], to = f, from = f, t0 = 0, run = 0, auto = 0, nextAt = 0, held = false, vis = true, dirty = true, born = 0, ready = 0, w = [], q = [], P = [];
  var film = null, rest = 0, tagI = -1;
  function ss(a, b, x) { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); }

  // widths of all bands when the focus is at f (a position between two bands is fine)
  function widths(f) {
    var sum = 0, i, r = [], d, lo = Math.floor(f), hi = Math.min(M - 1, lo + 1), rr = N[lo].r + (N[hi].r - N[lo].r) * (f - lo);
    open = Math.min(lie ? C / rr : C * rr, L * .66);
    for (i = 0; i < M; i++) { d = (i - f) / 1.9; r[i] = 1 + 5.5 * Math.exp(-d * d); sum += r[i]; }
    var b = (L - open) / sum, x = 0;
    for (i = 0; i < M; i++) { w[i] = b * r[i] + open * ss(0, 1, 1 - Math.abs(i - f)); q[i] = x; x += w[i]; }
    return b;
  }
  function size() {
    var nw = box.clientWidth, nh = box.clientHeight;
    if (!nw || !nh || (nw === W && nh === H)) return;
    W = nw; H = nh; dpr = Math.min(window.devicePixelRatio || 1, 2); cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    lie = H > W * .85; L = lie ? H : W; C = lie ? W : H;
    for (var i = 0; i < M; i++) { widths(i); P[i] = q[i] + w[i] * i / (M - 1); } // where the pointer is when band i is the open one
    dirty = true;
  }
  function under(x) { for (var i = 0; i < M - 1; i++) if (x < P[i + 1]) return Math.max(0, i + (x - P[i]) / (P[i + 1] - P[i])); return M - 1; }
  function cover(src, sw, sh, r, x, y, ww, hh) { // the middle of a picture, as much of it as the band shows
    var fw = lie ? C : C * r, fh = lie ? C / r : C, k = Math.max(1, ww / fw, hh / fh), s = Math.max(fw * k / sw, fh * k / sh), cw = ww / s, ch = hh / s;
    X.drawImage(src, (sw - cw) / 2, (sh - ch) / 2, cw, ch, x, y, ww, hh);
  }
  function tile(n, x, y, ww, hh) {
    var cw = sheet.width / COLS, ch = cw * 9 / 16, fw = lie ? C : C * n.r, fh = lie ? C / n.r : C, k = Math.max(1, ww / fw, hh / fh), s = fh * k / ch, a = ww / s, b = hh / s;
    X.drawImage(sheet, n.k % COLS * cw + (cw - a) / 2, (n.k / COLS | 0) * ch + (ch - b) / 2, a, b, x, y, ww, hh);
  }
  function draw(now) {
    var b = widths(f), i, n, x, e, a, len, rx, ry, rw, rh, age = now - born;
    X.setTransform(dpr, 0, 0, dpr, 0, 0); X.clearRect(0, 0, W, H);
    var img = ready ? Math.min(1, (now - ready) / 500) : 0;
    for (i = 0; i < M; i++) {
      n = N[i]; x = q[i]; e = reduce ? 1 : 1 - Math.pow(1 - Math.min(1, Math.max(0, (age - Math.abs(i - f) * 16) / 900)), 4); len = C * e;
      if (lie) { rx = 0; ry = x; rw = len; rh = w[i] + .6; } else { rx = x; ry = C - len; rw = w[i] + .6; rh = len; }
      X.globalAlpha = 1; X.fillStyle = n.p.acc; X.fillRect(rx, ry, rw, rh);
      a = ss(b * 2.7, b * 2.7 + (lie ? 12 : 22), w[i]) * e * img;
      if (a > .01 && sheet) {
        X.save(); X.beginPath(); X.rect(rx, ry, rw, rh); X.clip();
        X.globalAlpha = a; tile(n, lie ? 0 : x, lie ? x : 0, lie ? C : w[i] + .6, lie ? w[i] + .6 : C);
        if (n.im && n.im.complete && n.im.naturalWidth && w[i] > open * .5) { X.globalAlpha = a * ss(open * .5, open * .9, w[i]); cover(n.im, n.im.naturalWidth, n.im.naturalHeight, n.r, lie ? 0 : x, lie ? x : 0, lie ? C : w[i], lie ? w[i] : C); }
        if (film && film.i === i && film.on) { X.globalAlpha = Math.min(1, (now - film.on) / 350) * a; cover(film.e, film.e.videoWidth, film.e.videoHeight, n.r, lie ? 0 : x, lie ? x : 0, lie ? C : w[i], lie ? w[i] : C); }
        X.restore();
      }
    }
    X.globalAlpha = 1;
  }
  function label(now) {
    var i = Math.round(f), still = Math.abs(f - i) < .12 && now - born > 900;
    tag.classList.toggle('on', still);
    if (!still) return;
    if (i !== tagI) { tagI = i; var p = N[i].p; tag.innerHTML = '<b></b><span></span>'; tag.firstChild.textContent = p.n; tag.lastChild.textContent = p.c; tag.href = 'work/' + p.slug + '/'; tag.removeAttribute('aria-label'); tag.w = tag.offsetWidth; tag.h = tag.offsetHeight; }
    var x = lie ? 14 : Math.max(14, Math.min(W - tag.w - 14, q[i] + 16)), y = lie ? q[i] + w[i] - tag.h - 14 : H - tag.h - 16;
    tag.style.transform = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px)';
  }
  function stop() { if (!film) return; film.e.pause(); film.e.removeAttribute('src'); film.e.load(); film.e.remove(); film = null; }
  function settle(now) { // the focus has come to rest on a band: its large picture, then its film
    var i = Math.round(f), n = N[i];
    if (!n.im) { n.im = new Image(); n.im.onload = function () { dirty = true; }; n.im.src = n.p.img; }
    if (reduce || save || (film && film.i === i)) return;
    if (now - rest < (LOOP[n.p.slug] ? 60 : 420)) return;
    stop();
    var v = document.createElement('video'), o = film = { e: v, i: i, on: 0 };
    v.muted = true; v.loop = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.preload = 'auto'; v.src = LOOP[n.p.slug] || n.p.v; v.setAttribute('aria-hidden', 'true'); v.tabIndex = -1;
    v.style.cssText = 'position:absolute;width:2px;height:2px;opacity:0;pointer-events:none'; box.appendChild(v);
    v.addEventListener('timeupdate', function () { if (film === o && !o.on && v.currentTime > 0) o.on = performance.now(); });
    var r = v.play(); if (r && r.catch) r.catch(function () {});
  }
  function go(i, ms, now) { from = f; to = i; t0 = now; run = ms; }
  function tick(now) {
    if (!vis) return;
    requestAnimationFrame(tick);
    if (!W) return;
    if (run) { var k = Math.min(1, (now - t0) / run); k = k < .5 ? 16 * Math.pow(k, 5) : 1 - Math.pow(-2 * k + 2, 5) / 2; f = from + (to - from) * k; if (k === 1) { run = 0; nextAt = now + 3200; } dirty = true; }
    else if (Math.abs(to - f) > .002) { f += (to - f) * (reduce ? 1 : .16); dirty = true; }
    else if (f !== to) { f = to; dirty = true; }
    if (held && now - held > 180 && to !== Math.round(to)) to = Math.round(to);
    if (Math.abs(f - Math.round(f)) < .05 && !run) { if (!rest) rest = now; if (now - born > 700) settle(now); } else { rest = 0; if (film && Math.abs(film.i - f) > .6) stop(); }
    if (!held && !run && !reduce && now > nextAt && now - born > 1500 && !document.hidden) { auto = (auto + 1) % AUTO.length; go(AUTO[auto], 1700, now); }
    if (dirty || film || now - born < 2200 || (ready && now - ready < 600)) { dirty = false; draw(now); }
    label(now);
  }
  function at(e) { var r = box.getBoundingClientRect(); return lie ? e.clientY - r.top : e.clientX - r.left; }
  function hit(x) { for (var i = M - 1; i >= 0; i--) if (x >= q[i]) return i; return 0; }
  box.addEventListener('pointermove', function (e) {
    if (e.target.closest('.bn-l') || (e.pointerType === 'touch' && lie)) return;
    held = performance.now(); run = 0; to = under(at(e));
  });
  box.addEventListener('pointerleave', function (e) { if (e.pointerType === 'touch') return; to = Math.round(to); held = 0; nextAt = performance.now() + 2600; });
  box.addEventListener('pointerup', function (e) { if (e.pointerType === 'touch' && !lie) { to = Math.round(to); held = 0; nextAt = performance.now() + 5200; } });
  box.addEventListener('click', function (e) {
    if (e.target.closest('.bn-l')) return;
    var i = hit(at(e)), now = performance.now();
    if (i === Math.round(f) && Math.abs(f - i) < .2) { tag.click(); return; }
    run = 0; go(i, 700, now); held = 0; nextAt = now + 6500;
  });
  tag.addEventListener('focus', function () { held = Infinity; }); tag.addEventListener('blur', function () { held = 0; nextAt = performance.now() + 2000; });
  var im = new Image();
  im.onload = function () { sheet = im; ready = performance.now() || 1; dirty = true; };
  size(); born = performance.now(); nextAt = born + 4200; box.classList.add('on');
  im.src = 'assets/bands/sheet' + (Math.min(W, H) * dpr < 700 ? '-s' : '') + '.webp';
  if (window.ResizeObserver) new ResizeObserver(size).observe(box); else window.addEventListener('resize', size);
  if (window.IntersectionObserver) new IntersectionObserver(function (es) { var was = vis; vis = es[0].isIntersecting; if (film) { if (vis) film.e.play().catch(function () {}); else film.e.pause(); } if (vis && !was) requestAnimationFrame(tick); }).observe(box);
  requestAnimationFrame(tick);
})();
