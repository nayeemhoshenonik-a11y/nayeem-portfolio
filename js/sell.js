/* The industries (home page), and the one look on top of a sector page (data-one).
   A look: k slug, n name, t line, i picture, r its width / height, h or w its size in screen heights or widths, x y offset,
   o rotation, a "top" (hangs from the top) or "floor" (fills the bottom), sky the empty part above a floor picture, word, f font, cap, bg, ink, on, nc, sh, c chip, pr project. */
(function () {
  'use strict';
  var st = document.querySelector('.sl');
  if (!st) return;
  var W = JSON.parse(document.getElementById('slData').textContent), one = st.hasAttribute('data-one'), root = st.getAttribute('data-root') || '';
  var $ = function (s) { return st.querySelector(s); }, reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var tall = matchMedia('(max-width:760px),(max-aspect-ratio:1/1)'), cv = document.createElement('canvas').getContext('2d');
  var h = $('.sl-t h3'), p = $('.sl-t p'), go = $('.sl-t .b'), cr = $('.sl-c'), chips = [].slice.call(st.querySelectorAll('.sl-n a'));
  var cur = -1, z = 1, mx = 0, my = 0, sx = 0, sy = 0, vis = false, held = false, tm = 0, ph = false, vw = 0, vh = 0;
  function make(w) {
    if (w.e) return;
    var e = document.createElement('div'); e.className = 'wd'; e.setAttribute('aria-hidden', 'true'); e.style.cssText = '--kb:' + w.bg + ';--kw:' + w.nc;
    e.innerHTML = '<div class="wd-w" style="font-family:' + w.f + '">' + w.word.split('').map(function (c) { return '<i>' + c + '</i>'; }).join('') + '</div>';
    st.insertBefore(e, st.firstChild); w.e = e; w.w_ = e.firstChild;
    var t = document.createElement('div'); t.className = 'th' + (w.a ? ' flat' : ''); t.style.cssText = '--ks:' + w.sh; t.setAttribute('aria-hidden', 'true');
    var u = root + 'assets/things/' + w.i + '.webp';
    t.innerHTML = '<div><img src="' + u + '" alt=""><i style="-webkit-mask-image:url(' + u + ');mask-image:url(' + u + ')"></i></div>';
    st.appendChild(t); w.el = t; w.in = t.firstChild; fit(w);
  }
  function fit(w) {
    if (!w.e) return;
    var s = w.w_.style; s.fontSize = '100px'; var wd = w.w_.offsetWidth || 1; cv.font = '100px ' + w.f;
    var g = cv.measureText(w.word), c = cv.measureText(w.word.replace(/[yjgpq]/g, '') || 'x').actualBoundingBoxAscent, A = g.fontBoundingBoxAscent, D = g.fontBoundingBoxDescent;
    var txt = one ? st.querySelector('.on-t').offsetTop : 0, low = one && ph; // on a sector page the word stands right on top of the text
    var base = low ? txt * .43 / vh : ph ? .3 : one ? (txt - 26) / vh : w.bl || .6, k = Math.min(vw * .93 / wd, vh * (low ? txt * .2 / vh : ph ? .16 : one ? Math.min(.44, base - 92 / vh) : w.cap || .4) / c);
    s.fontSize = 100 * k + 'px'; s.top = vh * base - (50 - (A + D) / 2 + A) * k + 'px';
    var hh, ww, x = 0, y = 0;
    if (low && w.a === 'floor') { hh = Math.max((vh - txt * .5) / (.98 - (w.sky || .24)), vw * 1.04 / w.r); ww = hh * w.r; y = txt * .5 + hh * (.5 - (w.sky || .24)) - vh * .5; x = ww * .12; }
    else if (low && w.a === 'top') { hh = txt * .86; ww = hh * w.r; y = hh / 2 - vh * .5 - 4; x = vw * .16; }
    else if (low) { hh = Math.min(txt * .54, vw * .86 / w.r); ww = hh * w.r; y = txt * .67 - vh * .5; }
    else if (w.a === 'floor') { ww = Math.max(vw * 1.04, vh * (ph ? .96 : w.h || .9) * w.r); hh = ww / w.r; y = vh * (ph ? .3 : one ? .42 : .47 + (w.y || 0)) - hh * .24 + hh / 2 - vh * .5; if (ph) x = ww * .12; }
    else if (w.a === 'top') { hh = vh * (ph ? .5 : .74); ww = hh * w.r; y = hh / 2 - vh * .5 - 4; if (ph) x = vw * .16; }
    else if (ph) { hh = Math.min(vh * .37, vw * .88 / w.r); ww = hh * w.r; y = -vh * .04; }
    else { hh = w.h ? vh * w.h : Math.min(vw * w.w, vh * 1.1) / w.r; ww = hh * w.r; x = (w.x || 0) * vw; y = (w.y || 0) * vh; }
    if (one && !ph && w.a !== 'floor') x += vw * .2;
    w.in.style.width = ww + 'px'; w.in.style.height = hh + 'px'; w.X = x; w.Y = y;
  }
  function size() { vw = st.clientWidth; vh = st.clientHeight; ph = tall.matches; W.forEach(fit); }
  function show(i, from) {
    if (i === cur) return;
    var a = W[cur], b = W[i], first = cur < 0; cur = i; make(b);
    var q = st.getBoundingClientRect(), r = from ? from.getBoundingClientRect() : null, x = r ? r.left - q.left + r.width / 2 : vw / 2, y = r ? r.top - q.top + r.height / 2 : vh / 2;
    var R = Math.hypot(Math.max(x, vw - x), Math.max(y, vh - y)) + 4, quick = first || reduce;
    if (++z > 4) { W.forEach(function (w) { if (w.e) w.e.style.zIndex = w === a ? 1 : 0; }); z = 2; }
    b.e.style.zIndex = z; b.e.classList.add('on'); b.e.getAnimations().forEach(function (n) { n.cancel(); }); b.e.style.clipPath = '';
    var an = b.e.animate([{ clipPath: 'circle(0px at ' + x + 'px ' + y + 'px)' }, { clipPath: 'circle(' + R + 'px at ' + x + 'px ' + y + 'px)' }], { duration: quick ? 1 : 950, easing: 'cubic-bezier(.65,0,.2,1)', fill: 'forwards' });
    an.onfinish = function () { if (W[cur] !== b) return; b.e.style.clipPath = 'none'; an.cancel(); W.forEach(function (w) { if (w !== b && w.e) { w.e.classList.remove('on'); w.e.style.clipPath = ''; } }); };
    if (!reduce) [].forEach.call(b.w_.children, function (m, j) { m.animate([{ transform: 'translateY(70%) rotate(8deg)', opacity: 0 }, { transform: 'none', opacity: 1 }], { duration: 760, delay: (first ? 80 : 260) + j * 55, easing: 'cubic-bezier(.2,.9,.25,1)', fill: 'backwards' }); });
    if (a) { var o = a.el, k = o.animate([{ transform: 'none', opacity: 1 }, a.a ? { transform: 'translateY(' + (a.a === 'top' ? -60 : 40) + 'vh)', opacity: 0 } : { transform: 'translate(-34vw,-26vh) rotate(-28deg) scale(.72)', opacity: 0 }], { duration: reduce ? 1 : 520, easing: 'cubic-bezier(.6,0,.9,.5)', fill: 'forwards' }); k.onfinish = function () { if (W[cur] !== a) o.classList.remove('on'); k.cancel(); }; }
    b.el.getAnimations().forEach(function (n) { n.cancel(); }); b.el.classList.add('on');
    if (!reduce) b.el.animate(b.a ? [{ transform: 'translateY(' + (b.a === 'top' ? -80 : 60) + 'vh)' }, { transform: 'none' }] : [{ transform: 'translate(38vw,52vh) rotate(34deg) scale(.7)', opacity: 0 }, { opacity: 1, offset: .25 }, { transform: 'translate(-1.2vw,-2vh) rotate(-3deg) scale(1.03)', offset: .68 }, { transform: 'none' }], { duration: 1150, delay: first ? 100 : 180, easing: 'cubic-bezier(.2,.75,.25,1)', fill: 'backwards' });
    st.style.setProperty('--ki', b.ink); st.style.setProperty('--ko', b.on);
    if (one) return;
    var T = [h, p, cr]; T.forEach(function (n) { n.classList.add('sw'); });
    setTimeout(function () { if (W[cur] !== b) return; h.textContent = b.n; p.textContent = b.t; go.href = 'sectors/' + b.k + '/'; go.textContent = b.go; cr.innerHTML = '<b></b>'; cr.firstChild.textContent = b.pr[0]; cr.appendChild(document.createTextNode(', ' + b.pr[1])); T.forEach(function (n) { n.classList.remove('sw'); }); }, quick ? 0 : 300);
    chips.forEach(function (c, j) { c.setAttribute('aria-current', j === i ? 'true' : 'false'); });
    if (ph && chips[i] && !first) { var l = chips[i].parentNode; l.scrollTo({ left: chips[i].offsetLeft - l.clientWidth / 2 + 37, behavior: 'smooth' }); }
    var nx = W[(i + 1) % W.length]; if (!nx.e) (window.requestIdleCallback || setTimeout)(function () { if (vw) make(nx); });
  }
  function stop() { held = true; clearInterval(tm); }
  chips.forEach(function (c, i) {
    c.addEventListener('click', function (e) { if (i === cur && !c.__fresh) return; e.preventDefault(); c.__fresh = false; stop(); show(i, c); });
    c.addEventListener('focus', function () { if (c.matches(':focus-visible')) { stop(); show(i, c); } });
  });
  function tick(t) {
    requestAnimationFrame(tick);
    if (!vis || cur < 0) return;
    sx += (mx - sx) * .07; sy += (my - sy) * .07;
    var w = W[cur], f = reduce ? 0 : Math.sin(t / 1500) * 7;
    if (w.a) w.in.style.transform = 'translate(-50%,-50%) translate(' + (w.X + sx * vw * .006) + 'px,' + (w.Y + (w.a === 'top' ? f * .8 - 10 : 0)) + 'px)' + (w.a === 'floor' ? ' scale(1.03)' : '');
    else w.in.style.transform = 'translate(-50%,-50%) translate(' + (w.X + sx * vw * .01) + 'px,' + (w.Y + f + sy * 10) + 'px) perspective(1100px) rotateY(' + sx * 11 + 'deg) rotateX(' + -sy * 8 + 'deg) rotate(' + ((w.o || 0) + sx * 1.5) + 'deg)';
    w.in.style.setProperty('--sx', 50 + sx * 55 + '%'); w.in.style.setProperty('--sy', 26 + sy * 50 + '%');
    w.w_.style.transform = 'translate(-50%,0) translate(' + -sx * vw * .014 + 'px,' + -sy * 10 + 'px)';
  }
  st.addEventListener('pointermove', function (e) { if (e.pointerType === 'touch') return; var r = st.getBoundingClientRect(); mx = (e.clientX - r.left) / r.width * 2 - 1; my = (e.clientY - r.top) / r.height * 2 - 1; });
  st.addEventListener('pointerleave', function () { mx = my = 0; });
  if (!one) {
    var tx = null, ty = 0;
    st.addEventListener('touchstart', function (e) { tx = e.target.closest('.sl-n') ? null : e.touches[0].clientX; ty = e.touches[0].clientY; }, { passive: true });
    st.addEventListener('touchend', function (e) { if (tx === null) return; var d = e.changedTouches[0].clientX - tx, dy = e.changedTouches[0].clientY - ty; tx = null; if (Math.abs(d) > 50 && Math.abs(d) > Math.abs(dy)) { stop(); show((cur + (d < 0 ? 1 : W.length - 1)) % W.length); } });
  }
  window.addEventListener('resize', size);
  function start() { size(); show(0); requestAnimationFrame(tick); if (!one && !reduce) tm = setInterval(function () { if (vis && !document.hidden && !held && mx === 0) { var n = (cur + 1) % W.length; show(n, chips[n]); } }, 4600); }
  var fonts = Promise.all(W.map(function (w) { return document.fonts.load('80px ' + w.f, w.word); })).catch(function () {}), begun = false;
  function begin() { if (begun) return; begun = true; Promise.race([fonts, new Promise(function (r) { setTimeout(r, 2500); })]).then(start); }
  if (window.IntersectionObserver) {
    new IntersectionObserver(function (es) { if (es[0].isIntersecting) begin(); }, { rootMargin: '900px 0px' }).observe(st);
    new IntersectionObserver(function (es) { vis = es[0].isIntersecting; }, { threshold: .02 }).observe(st);
  } else { vis = true; begin(); }
  fonts.then(size);
})();
