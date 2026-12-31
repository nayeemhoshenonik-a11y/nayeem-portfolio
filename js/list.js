/* Work: a wheel of names. Scrolling turns it one name at a time; the name in front gives the screen its colour and plays its film.
   Only one film exists at a time, and it loads after a name has been in front for a moment. The order and the first names shown
   (site.picks) come from data/portfolio.json. Without this file the names are plain links to the case studies. */
(function () {
  'use strict';
  var wk = document.getElementById('work'), D = window.PORTFOLIO;
  if (!wk || !D) return;
  var $ = function (s) { return wk.querySelector(s); }, reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var track = $('.wk-t'), stage = $('.wk-s'), ul = $('.wk-n'), win = $('.wk-w'), txt = $('.wk-d'), cat = $('.wk-c'), cs = $('[data-k=case]'), go = $('[data-k=go]'), bg = $('.wk-b'), all = $('.wk-all');
  var P = {}; D.projects.forEach(function (p) { P[p.slug] = p; });
  var IT = [].map.call(ul.children, function (li) { return { li: li, a: li.firstElementChild, p: P[li.getAttribute('data-s')], w: 0 }; }), on = [], cur = null, vid = null, t = 0, vis = false, open = false;
  var f = 0, to = 0, step = 90, F = 90, room = 0, z = .42, y1 = 0, y2 = 0, sh = 0, loop = false;
  wk.classList.add('js');

  function kill() { clearTimeout(t); if (!vid) return; vid.pause(); vid.removeAttribute('src'); vid.load(); vid.remove(); vid = null; }
  function film() {
    kill();
    if (!cur || !vis || open || !cur.p.v || reduce) return;
    var p = cur.p;
    t = setTimeout(function () {
      vid = document.createElement('video'); vid.muted = true; vid.loop = true; vid.playsInline = true; vid.setAttribute('playsinline', ''); vid.preload = 'auto'; vid.src = p.v;
      var v = vid; v.addEventListener('timeupdate', function () { if (v.currentTime > 0) v.classList.add('go'); });
      win.appendChild(v); var r = v.play(); if (r && r.catch) r.catch(function () {});
    }, 300);
  }
  function show(o) {
    if (o === cur) return;
    var first = !cur; if (cur) cur.a.removeAttribute('aria-current');
    cur = o; o.a.setAttribute('aria-current', 'true'); kill();
    var p = o.p, old = win.querySelectorAll('img'), im = new Image(), q = p.ar.split('/');
    win.style.setProperty('--ar', Math.max(1.5, Math.min(1.7778, q[0] / q[1])).toFixed(4));
    im.alt = ''; if (!first) im.className = 'in'; im.src = p.img; win.appendChild(im);
    setTimeout(function () { [].forEach.call(old, function (x) { x.remove(); }); }, reduce ? 0 : 620);
    // the new colour opens from the middle, where the name stands
    var c = document.createElement('i'); c.style.setProperty('--c', p.pa); bg.appendChild(c);
    if (first || reduce || !c.animate) while (bg.children.length > 1) bg.firstChild.remove();
    else c.animate([{ clipPath: 'inset(50% 0)' }, { clipPath: 'inset(0)' }], { duration: 560, easing: 'cubic-bezier(.3,.8,.2,1)' }).onfinish = function () { while (bg.firstChild !== c && bg.contains(c)) bg.firstChild.remove(); };
    wk.style.setProperty('--pa', p.pa); wk.style.setProperty('--pon', p.on);
    txt.textContent = p.d; cat.textContent = p.c + (p.k ? ', ' + p.k : ''); win.setAttribute('aria-label', 'Watch ' + p.n + ' big');
    cs.href = 'work/' + p.slug + '/';
    if (p.live) { go.href = p.live; go.target = '_blank'; go.rel = 'noopener'; go.textContent = 'Open the live site'; go.hidden = false; }
    else if (p.x) { go.href = p.x; go.removeAttribute('target'); go.textContent = 'Scroll through it'; go.hidden = false; }
    else go.hidden = true;
    film();
  }

  function measure() {
    var tall = innerWidth <= innerHeight, W = ul.clientWidth, H = ul.clientHeight, pad = parseFloat(getComputedStyle(wk.querySelector('.wk-h')).paddingLeft);
    if (!W) return;
    room = W - pad - (tall ? pad : 26); sh = stage.offsetHeight; z = tall ? .5 : .42;
    F = Math.round(tall ? Math.min(W * .17, H * .24) : Math.min(W * .2, H * .2)); ul.style.setProperty('--f', F + 'px');
    IT.forEach(function (o) { o.w = o.li.hidden ? o.w : o.a.offsetWidth; });
    y1 = F * (.5 + z * .5) + F * .1; y2 = F * z * 1.2; step = Math.max(64, Math.min(112, innerHeight * .12));
    track.style.height = sh + (on.length - 1) * step + 'px';
    place(); read(true);
  }
  function place() {
    var n = on.length, ring = n > 14; // a long list goes round: before the first name come the last ones
    on.forEach(function (o, i) {
      var d = i - f; if (ring) d = ((d + n / 2) % n + n) % n - n / 2;
      var k = Math.min(1, Math.abs(d)), e = k * k * (3 - 2 * k), s = Math.min(1, room / o.w) * (1 - e) + z * e, y = (d < 0 ? -1 : 1) * (y1 * k + y2 * Math.max(0, Math.abs(d) - 1)), far = Math.abs(d) > 7;
      o.li.style.visibility = far ? 'hidden' : ''; if (far) return;
      o.li.style.transform = 'translateY(-50%) translateY(' + y.toFixed(1) + 'px) scale(' + s.toFixed(4) + ')'; o.li.style.transformOrigin = '0 50%';
      o.li.style.opacity = (1 - e * .42 - Math.max(0, Math.abs(d) - 1) * .06).toFixed(3);
    });
  }
  function read(jump) {
    var i = Math.round(Math.min(on.length - 1, Math.max(0, -track.getBoundingClientRect().top / step)));
    to = i; if (jump || reduce) { f = to; place(); }
    if (on[i]) show(on[i]);
    if (!loop && Math.abs(to - f) > .001) { loop = true; requestAnimationFrame(tick); }
  }
  function tick() {
    f += (to - f) * .2; if (Math.abs(to - f) < .004) f = to;
    place(); if (f !== to) requestAnimationFrame(tick); else loop = false;
  }
  function top() { return track.getBoundingClientRect().top + scrollY; }
  function goTo(i, smooth) { window.scrollTo({ top: top() + i * step + 1, behavior: smooth && !reduce ? 'smooth' : 'instant' }); }
  window.addEventListener('scroll', function () { if (vis) read(); }, { passive: true });
  IT.forEach(function (o) { // a name that isn't in front comes to the front; the one in front opens its case study
    o.a.addEventListener('click', function (e) { if (o === cur || e.metaKey || e.ctrlKey) return; e.preventDefault(); goTo(on.indexOf(o), true); });
    o.a.addEventListener('focus', function () { if (o !== cur && o.a.matches(':focus-visible')) goTo(on.indexOf(o)); });
  });
  win.addEventListener('click', function () { if (window.openProject) window.openProject(cur.p); });
  document.addEventListener('room', function (e) { open = e.detail; if (open) kill(); else film(); });

  // my picks first; everything, or one industry, a tap away
  var bs = [];
  function only(s) {
    IT.forEach(function (o, i) { o.li.hidden = s === 'picks' ? i >= D.picks : !!s && o.p.sectors.indexOf(s) < 0; });
    on = IT.filter(function (o) { return !o.li.hidden; }); if (all) all.hidden = s !== 'picks';
    bs.forEach(function (b) { b.setAttribute('aria-pressed', b.s === s ? 'true' : 'false'); });
  }
  [{ slug: 'picks', short: 'Favourites', count: D.picks }, { slug: '', short: 'All', count: D.projects.length }].concat(D.sectors).forEach(function (s) {
    if (!s.count) return;
    var b = document.createElement('button'); b.type = 'button'; b.s = s.slug; b.textContent = s.short + ' ' + s.count;
    b.addEventListener('click', function () { only(s.slug); f = 0; measure(); goTo(0); b.scrollIntoView({ inline: 'center', block: 'nearest', behavior: reduce ? 'auto' : 'smooth' }); });
    $('.wk-f').appendChild(b); bs.push(b);
  });
  only('picks');
  if (all) all.addEventListener('click', function () { only(''); measure(); goTo(D.picks); on[D.picks].a.focus({ preventScroll: true }); });
  if (window.IntersectionObserver) new IntersectionObserver(function (es) { var was = vis; vis = es[0].isIntersecting; if (vis && !was) { read(true); film(); } else if (!vis) kill(); }, { threshold: .02 }).observe(stage); else vis = true;
  measure(); if (document.fonts && document.fonts.ready) document.fonts.ready.then(measure);
  if (window.ResizeObserver) new ResizeObserver(measure).observe(stage); else window.addEventListener('resize', measure);
})();
