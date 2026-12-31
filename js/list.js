/* Work: the name nearest the reading line plays in the window. Only one film exists at a time, and it loads
   after you rest on a name for a moment. Without this file the names are plain links to the case studies. */
(function () {
  'use strict';
  var wk = document.getElementById('work'), D = window.PORTFOLIO;
  if (!wk || !D) return;
  var P = {}, reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches, narrow = matchMedia('(max-width:860px)');
  D.projects.forEach(function (p) { P[p.slug] = p; });
  var li = [].slice.call(wk.querySelectorAll('.wk-n li')), win = wk.querySelector('.wk-w'), pane = wk.querySelector('.wk-p'), txt = wk.querySelector('.wk-d'), cat = wk.querySelector('.wk-c'), all = wk.querySelector('.wk-all');
  var cs = wk.querySelector('[data-k=case]'), go = wk.querySelector('[data-k=go]'), cur = null, vid = null, t = 0, vis = false, lock = 0, open = false;
  function kill() { clearTimeout(t); if (!vid) return; vid.pause(); vid.removeAttribute('src'); vid.load(); vid.remove(); vid = null; }
  function film() {
    kill();
    if (!cur || !vis || open) return;
    var p = P[cur.getAttribute('data-s')];
    if (!p.v || reduce) return;
    t = setTimeout(function () {
      vid = document.createElement('video'); vid.muted = true; vid.loop = true; vid.playsInline = true; vid.setAttribute('playsinline', ''); vid.preload = 'auto'; vid.src = p.v;
      var v = vid; v.addEventListener('timeupdate', function () { if (v.currentTime > 0) v.classList.add('go'); });
      win.appendChild(v); var r = v.play(); if (r && r.catch) r.catch(function () {});
    }, 260);
  }
  function show(el) {
    if (el === cur) return;
    if (cur) cur.classList.remove('on');
    cur = el; el.classList.add('on');
    var p = P[el.getAttribute('data-s')], old = win.querySelectorAll('img');
    kill();
    var q = p.ar.split('/'); win.style.setProperty('--ar', Math.max(1.5, Math.min(1.7778, q[0] / q[1])).toFixed(4));
    var im = new Image(); im.alt = ''; im.className = 'in'; im.src = p.img; win.appendChild(im);
    setTimeout(function () { [].forEach.call(old, function (o) { o.remove(); }); }, reduce ? 0 : 560);
    wk.style.setProperty('--pa', p.pa); wk.style.setProperty('--pon', p.on);
    txt.textContent = p.d; cat.textContent = p.c + (p.k ? ', ' + p.k : ''); win.setAttribute('aria-label', 'Watch ' + p.n + ' big');
    cs.href = 'work/' + p.slug + '/';
    if (p.live) { go.href = p.live; go.target = '_blank'; go.rel = 'noopener'; go.textContent = 'Open the live site'; go.hidden = false; }
    else if (p.x) { go.href = p.x; go.removeAttribute('target'); go.textContent = 'Scroll through it'; go.hidden = false; }
    else go.hidden = true;
    film();
  }
  function line() { return narrow.matches ? pane.getBoundingClientRect().bottom + 70 : innerHeight * .5; }
  function pick() {
    if (!vis || Date.now() < lock) return;
    var y = line(), best = null, bd = 1e9;
    li.forEach(function (l) { if (l.hidden) return; var r = l.getBoundingClientRect(), d = Math.abs((r.top + r.bottom) / 2 - y); if (d < bd) { bd = d; best = l; } });
    if (best) show(best);
  }
  window.addEventListener('scroll', pick, { passive: true });
  // the mouse picks a name only when it really moves, not when the list scrolls away under it
  var px = -1, py = -1;
  document.addEventListener('pointermove', function (e) {
    if (e.pointerType === 'touch' || (e.clientX === px && e.clientY === py)) return;
    px = e.clientX; py = e.clientY;
    var l = vis && e.target.closest && e.target.closest('.wk-n li'); if (l) show(l);
  }, { passive: true });
  li.forEach(function (l) {
    l.firstElementChild.addEventListener('focus', function () { lock = Date.now() + 400; show(l); });
  });
  win.addEventListener('click', function () { if (window.openProject) window.openProject(P[cur.getAttribute('data-s')]); });
  document.addEventListener('room', function (e) { open = e.detail; if (open) kill(); else film(); });

  // my picks first; everything, or one industry, a tap away
  var box = wk.querySelector('.wk-f'), bs = [];
  function only(s) {
    li.forEach(function (l, i) { l.hidden = s === 'picks' ? i >= D.picks : !!s && P[l.getAttribute('data-s')].sectors.indexOf(s) < 0; });
    if (all) all.hidden = s !== 'picks';
  }
  [{ slug: 'picks', short: 'Favourites', count: D.picks }, { slug: '', short: 'All', count: D.projects.length }].concat(D.sectors).forEach(function (s) {
    if (!s.count) return;
    var b = document.createElement('button'); b.type = 'button'; b.textContent = s.short + ' ' + s.count; b.setAttribute('aria-pressed', s.slug === 'picks' ? 'true' : 'false');
    b.addEventListener('click', function () {
      bs.forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      only(s.slug);
      lock = 0; var f = li.filter(function (l) { return !l.hidden; })[0]; show(f); lock = Date.now() + 300;
      if (narrow.matches) { var r = wk.querySelector('.wk-n').getBoundingClientRect(); if (r.top < 0) window.scrollTo({ top: scrollY + pane.getBoundingClientRect().top, behavior: 'auto' }); }
    });
    box.appendChild(b); bs.push(b);
  });
  only('picks');
  if (all) all.addEventListener('click', function () { // the list grows where you are
    only(''); bs.forEach(function (x, i) { x.setAttribute('aria-pressed', i === 1 ? 'true' : 'false'); });
    var n = li[D.picks]; if (n) n.firstElementChild.focus({ preventScroll: true });
  });
  if (window.IntersectionObserver) new IntersectionObserver(function (es) { vis = es[0].isIntersecting; if (vis) { pick(); film(); } else kill(); }, { threshold: .02 }).observe(pane); else vis = true;
  show(li[0]);
})();
