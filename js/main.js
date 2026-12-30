/* Nayeem Hoshen — portfolio interactions */
(function () {
  'use strict';

  var ACCENT = '#3B5BFF';
  var I = 'assets/img/', V = 'assets/video/';
  var reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var pad = function (n) { return (n < 10 ? '0' : '') + n; };
  var esc = function (t) { return String(t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var mix = function (a, b, t) {
    var p = function (h) { return [1, 3, 5].map(function (i) { return parseInt(h.slice(i, i + 2), 16); }); };
    var x = p(a), y = p(b);
    return '#' + x.map(function (v, i) { return Math.round(v + (y[i] - v) * t).toString(16).padStart(2, '0'); }).join('');
  };

  // ---------------------------------------------------------------- projects and sectors (js/data.js, built from data/portfolio.json)
  var DATA = window.PORTFOLIO || { sectors: [], projects: [] };
  var ALL = DATA.projects, SEC = {};
  DATA.sectors.forEach(function (x) { SEC[x.slug] = x; });
  var P = ALL.slice(), N = P.length;
  var secOf = function (p) { return SEC[p.sectors && p.sectors[0]]; };

  // ---------------------------------------------------------------- videos
  // Muted, inline, and only playing while visible.
  var roomOpen = false;
  var io = window.IntersectionObserver ? new IntersectionObserver(function (es) {
    es.forEach(function (e) { e.target.__vis = e.isIntersecting; sync(e.target); });
  }, { threshold: 0.15 }) : null;
  function sync(v) {
    var play = v.__vis !== false && !reduce && (v.getAttribute('data-v') === 'room' || !roomOpen);
    if (play) { v.muted = true; var p = v.play(); if (p && p.catch) p.catch(function () {}); }
    else if (!v.paused) v.pause();
  }
  function prepVideo(v) {
    v.muted = true; v.defaultMuted = true; v.loop = true; v.playsInline = true;
    v.setAttribute('muted', ''); v.setAttribute('playsinline', '');
    if (reduce && v.getAttribute('data-v') !== 'room') v.controls = true;
    if (io) io.observe(v); else sync(v);
  }
  function makeVideo(p, kind, fit, v) {
    var had = !!v;
    v = v || document.createElement('video');
    v.setAttribute('data-v', kind);
    if (!had) v.src = p.v;
    v.poster = p.img; v.preload = 'auto'; v.autoplay = true;
    v.style.cssText = 'position: absolute; inset: 0; width: 100%; height: 100%; object-fit: ' + (fit || 'cover') + '; display: block';
    prepVideo(v);
    return v;
  }
  // Taking a video off the page does not stop its download. Emptying it does, so the next one gets the connection.
  function freeVideo(v) {
    if (!v) return;
    if (io) io.unobserve(v);
    v.pause(); v.removeAttribute('src'); v.load();
  }
  function makeImg(p, alt, fit) {
    var im = document.createElement('img');
    im.src = p.img; im.alt = alt || ''; im.draggable = false; im.loading = 'lazy';
    im.style.cssText = 'position: absolute; inset: 0; width: 100%; height: 100%; object-fit: ' + (fit || 'cover') + '; object-position: ' + (fit === 'contain' ? '50% 50%' : p.pos) + '; display: block';
    return im;
  }
  Array.prototype.forEach.call(document.querySelectorAll('video[data-v]'), prepVideo);

  // the second way in, next to the case study: the live demo (new tab), or the recorded walkthrough
  var KIND = { concept: 'Concept', unofficial: 'Unofficial concept' };
  function goLink(a, p, liveLabel) {
    if (p.live) { a.href = p.live; a.target = '_blank'; a.rel = 'noopener'; a.textContent = liveLabel; a.hidden = false; }
    else if (p.x) { a.href = p.x; a.removeAttribute('target'); a.textContent = 'Explore the site ↗'; a.hidden = false; }
    else a.hidden = true;
  }

  // ---------------------------------------------------------------- project viewer
  var room = $('#room'), roomMedia = $('#roomMedia');
  function openRoom(p) {
    if (!p) return;
    $('#roomName').textContent = p.n;
    $('#roomCat').textContent = p.c + (KIND[p.type] ? ' · ' + KIND[p.type] : '');
    goLink($('#roomLive'), p, 'Open live site ↗');
    $('#roomCase').href = 'work/' + p.slug + '/';
    var sc = secOf(p), rs = $('#roomSector');
    if (sc) { rs.href = 'sectors/' + sc.slug + '/'; rs.textContent = sc.name + ' ↗'; rs.hidden = false; } else rs.hidden = true;
    $('#roomDesc').textContent = p.d;
    $('#roomFrame').style.boxShadow = '0 60px 120px -40px ' + p.acc + '80';
    freeVideo($('video', roomMedia)); roomMedia.innerHTML = '';
    if (p.v) { var v = makeVideo(p, 'room', 'contain'); v.controls = true; roomMedia.appendChild(v); }
    else roomMedia.appendChild(makeImg(p, p.n + ' screen', 'contain'));
    room.hidden = false; roomOpen = true;
    Array.prototype.forEach.call(document.querySelectorAll('video[data-v]'), sync);
    var c = room.querySelector('[data-act="close"]:not([aria-label])') || room.querySelector('[data-act="close"]');
    if (c) c.focus({ preventScroll: true });
  }
  function closeRoom() {
    room.hidden = true; roomOpen = false; freeVideo($('video', roomMedia)); roomMedia.innerHTML = '';
    Array.prototype.forEach.call(document.querySelectorAll('video[data-v]'), sync);
  }
  room.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeRoom(); });

  // ---------------------------------------------------------------- 3D showroom ring
  var ringEl = $('[data-ring]'), stage = $('[data-stage]');
  var step = 360 / N, ang = 0, vel = 0, target = null, drag = false, hover = false, hold = 0, front = -1, suppress = false, ringVis = !window.IntersectionObserver;
  var cards = [];
  // Small sectors repeat their projects around the ring so every filter fills the stage;
  // the ring is moved in depth so the front card always sits at the same size, however many projects there are.
  var slots = 0, dz = 0, ringR = function (k) { return k < 2 ? 0 : Math.max(0.6, 0.53 / Math.sin(Math.PI / k)); };
  var RMAX = 2.72; // depth of the front card, in card widths
  function buildRing(list) {
    if (front >= 0) ringStop();
    P = list; N = P.length;
    slots = N < 2 || N >= 10 ? N : N * Math.ceil(10 / N);
    step = 360 / Math.max(1, slots);
    ringEl.innerHTML = ''; front = -1; ang = 0; vel = 0; target = null; hold = Date.now();
    var rr = ringR(slots);
    dz = RMAX - rr;
    ringEl.style.setProperty('--r', 'calc(var(--cw) * ' + rr.toFixed(3) + ')');
    cards = [];
    for (var j = 0; j < slots; j++) cards.push(makeCard(P[j % N], j));
    ringTick();
  }
  function makeCard(p, i) {
    var b = document.createElement('button');
    b.type = 'button';
    b.setAttribute('aria-label', 'Open ' + p.n);
    b.style.cssText = 'position: absolute; left: calc(var(--cw) / -2); top: calc(var(--cw) * -0.42); width: var(--cw); padding: 0; border: 0; background: transparent; cursor: pointer; font: inherit; color: inherit; transform: rotateY(' + (i * step).toFixed(3) + 'deg) translateZ(var(--r)); backface-visibility: hidden; -webkit-backface-visibility: hidden; -webkit-box-reflect: below 10px linear-gradient(transparent 58%, #FFFFFF26)';
    b.innerHTML = '<span data-frame style="display: block; padding: 7px; border-radius: 16px; background: #FFFFFF; border: 1px solid #12183F26; box-shadow: 0 30px 50px -30px #12183F99">' +
      '<span data-media style="position: relative; display: block; aspect-ratio: 16 / 10; overflow: hidden; border-radius: 10px; background: #000000"></span>' +
      '<span style="display: flex; justify-content: space-between; gap: 8px; padding: 9px 4px 2px; text-align: left"><span style="font-family: \'Bricolage Grotesque\', sans-serif; font-weight: 700; font-size: clamp(13px, 1.1vw, 16px); color: var(--ink)">' + esc(p.n) + '</span><span style="font-family: \'JetBrains Mono\', monospace; font-size: 10px; color: var(--mut2)">' + pad(i % N + 1) + '</span></span></span>';
    b.querySelector('[data-media]').appendChild(makeImg(p));
    b.addEventListener('click', function () { if (suppress) return; if (i === front) openRoom(p); else goTo(i); });
    ringEl.appendChild(b);
    return b;
  }
  var ringT = 0;
  function ringStop() {
    clearTimeout(ringT);
    var c = cards[front], v = c && $('video', c);
    if (v) { freeVideo(v); v.parentNode.removeChild(v); }
  }
  function ringPlay() {
    clearTimeout(ringT);
    ringT = setTimeout(function () {
      var p = P[front % N], m = cards[front] && $('[data-media]', cards[front]);
      if (!p || !p.v || !m || !ringVis || $('video', m)) return;
      var v = makeVideo(p, 'ring'); // laid over the still, and shown once it moves
      v.removeAttribute('poster'); v.style.opacity = '0'; v.style.transition = 'opacity .3s';
      v.addEventListener('timeupdate', function () { if (v.currentTime > 0) v.style.opacity = '1'; });
      if (reduce) v.style.opacity = '1';
      m.appendChild(v);
    }, 350);
  }
  function setFront(i) {
    if (i === front) return;
    if (front >= 0) {
      var old = cards[front];
      old.querySelector('[data-frame]').style.borderColor = '#12183F26';
      ringStop();
    }
    front = i;
    var p = P[i % N], c = cards[i];
    c.querySelector('[data-frame]').style.borderColor = ACCENT;
    ringPlay();
    $('#spNum').textContent = pad(i % N + 1) + ' / ' + pad(N);
    $('#spNum').style.color = p.at;
    $('#spName').textContent = p.n;
    $('#spCat').textContent = p.c;
    $('#spDesc').textContent = p.d;
    var tp = $('#spType'); tp.hidden = !KIND[p.type]; tp.textContent = KIND[p.type] || '';
    var sc = secOf(p), sl = $('#spSector');
    if (sc) { sl.href = 'sectors/' + sc.slug + '/'; sl.textContent = 'More ' + sc.name.toLowerCase() + ' work ↗'; sl.style.color = sc.at; sl.hidden = false; } else sl.hidden = true;
    goLink($('#spLive'), p, 'Live site ↗');
    $('#spCase').href = 'work/' + p.slug + '/';
    $('#spFeat').innerHTML = p.f.map(function (f) { return '<span style="padding: 6px 11px; border-radius: 999px; border: 1px solid #12183F33; font-size: 12px; color: var(--body)">' + esc(f) + '</span>'; }).join('');
    $('#spGlow').style.background = 'radial-gradient(closest-side, ' + p.acc + '33, transparent)';
    var info = $('#spInfo');
    info.style.animation = 'none'; void info.offsetWidth; info.style.animation = 'swap .5s ease both';
  }
  function goTo(i) {
    hold = Date.now();
    var d = ((-i * step - ang) % 360 + 540) % 360 - 180;
    target = ang + d;
  }
  function nudge(dir) { hold = Date.now(); target = Math.round(ang / step) * step + dir * step; }
  function ringTick() {
    if (!drag) {
      if (target !== null) {
        var diff = target - ang;
        ang += diff * 0.09; vel = 0;
        if (Math.abs(diff) < 0.05) { ang = target; target = null; }
      } else {
        var idle = !reduce && !hover && slots > 2 && Date.now() - hold > 2500;
        vel += ((idle ? -0.06 : 0) - vel) * 0.03;
        ang += vel;
      }
    }
    ringEl.style.transform = 'rotateX(-7deg) translateZ(calc(var(--cw) * ' + dz.toFixed(3) + ')) rotateY(' + ang.toFixed(3) + 'deg)';
    if (slots) setFront(((Math.round(-ang / step) % slots) + slots) % slots);
  }
  (function bindStage() {
    var lastX = 0, moved = 0;
    stage.addEventListener('pointerdown', function (e) { drag = true; lastX = e.clientX; moved = 0; target = null; vel = 0; stage.style.cursor = 'grabbing'; });
    window.addEventListener('pointermove', function (e) {
      if (!drag) return;
      var dx = e.clientX - lastX; lastX = e.clientX; moved += Math.abs(dx);
      ang += dx * 0.2; vel = dx * 0.2;
      if (moved > 6) suppress = true;
    }, { passive: true });
    var up = function () { if (!drag) return; drag = false; hold = Date.now(); stage.style.cursor = 'grab'; setTimeout(function () { suppress = false; }, 50); };
    window.addEventListener('pointerup', up);
    window.addEventListener('pointercancel', up);
    stage.addEventListener('pointerenter', function () { hover = true; });
    stage.addEventListener('pointerleave', function () { hover = false; });
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { ringVis = es[0].isIntersecting; if (ringVis) ringPlay(); else ringStop(); }).observe(stage);
  })();

  document.addEventListener('click', function (e) {
    var a = e.target.closest('[data-act]');
    if (!a) return;
    var act = a.getAttribute('data-act');
    if (act === 'prev') nudge(1);
    else if (act === 'next') nudge(-1);
    else if (act === 'open') openRoom(P[front % N]);
    else if (act === 'close') closeRoom();
  });

  // ---------------------------------------------------------------- sector chips: rebuild the ring for one sector
  var chipsEl = $('#spChips'), chipBtns = [];
  var chipCss = function (on, acc) {
    return 'display: inline-flex; align-items: center; gap: 8px; height: 40px; padding: 0 15px; border-radius: 999px; cursor: pointer; font: 500 14px Inter, sans-serif; transition: background-color .3s, color .3s, border-color .3s; ' +
      (on ? 'background: var(--ink); color: #FFFFFF; border: 1px solid var(--ink)' : 'background: transparent; color: var(--body); border: 1px solid #12183F40') +
      '; --dot: ' + acc;
  };
  var secLink = document.createElement('a');
  secLink.style.cssText = 'margin-left: 6px; font-size: 14px; font-weight: 600; text-decoration: none; color: var(--hi)';
  function setFilter(slug) {
    buildRing(slug === 'all' ? ALL.slice() : ALL.filter(function (p) { return p.sectors.indexOf(slug) >= 0; }));
    chipBtns.forEach(function (b) {
      var on = b.getAttribute('data-f') === slug;
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.style.cssText = chipCss(on, b.getAttribute('data-acc'));
    });
    var sc = SEC[slug];
    if (sc) { secLink.href = 'sectors/' + sc.slug + '/'; secLink.textContent = 'Open the ' + sc.short.toLowerCase() + ' page ↗'; secLink.style.color = sc.at; }
    else { secLink.href = '#sectors'; secLink.textContent = 'All sectors ↓'; secLink.style.color = 'var(--hi)'; }
  }
  if (chipsEl) {
    [{ slug: 'all', short: 'All work', count: ALL.length, acc: '#3B5BFF' }].concat(DATA.sectors).forEach(function (c) {
      if (!c.count) return;
      var b = document.createElement('button');
      b.type = 'button'; b.setAttribute('data-f', c.slug); b.setAttribute('data-acc', c.acc);
      b.innerHTML = '<span aria-hidden="true" style="width: 7px; height: 7px; border-radius: 50%; background: ' + c.acc + '"></span>' + esc(c.short) +
        ' <span style="font-family: \'JetBrains Mono\', monospace; font-size: 11px; opacity: .6">' + c.count + '</span>';
      b.addEventListener('click', function () { setFilter(c.slug); });
      chipsEl.appendChild(b); chipBtns.push(b);
    });
    chipsEl.appendChild(secLink);
  }
  setFilter('all');

  // ---------------------------------------------------------------- 03 what I do: one site, pulled apart into six layers
  // Scrolling drives it: --e goes from 0 (one flat site) to 1 (layers apart), then the stack opens over each service in turn.
  var lyTick = null;
  (function () {
    var sec = $('#services');
    if (!sec || reduce) return;
    var layers = Array.prototype.slice.call(sec.querySelectorAll('.ly-l')).sort(function (a, b) {
      return parseFloat(b.style.getPropertyValue('--i')) - parseFloat(a.style.getPropertyValue('--i'));
    }); // [0] is the top layer: service 01
    var items = Array.prototype.slice.call(sec.querySelectorAll('.ly-list li'));
    var bars = Array.prototype.slice.call(sec.querySelectorAll('.ly-bars i'));
    var count = $('.ly-count b', sec);
    var TINT = ['#E4EAFF', '#FFE6DC', '#FFF1C7', '#ECE5FF', '#DAF3E8', '#EDF3CF'];
    var A = 0.04, B = 0.27, C = 0.94; // apart between A and B; six services between B and C
    var vis = false, shown = -1, cur = -1, focus = null, gap = layers.map(function () { return -0.5; });
    sec.classList.add('live');
    // the top layer is a real site in motion: its loop loads when the section comes near, and only plays while it's on screen
    var loop = $('video[data-src]', sec);
    function playLoop(on) {
      if (!loop) return;
      if (on && !loop.getAttribute('src')) { loop.muted = true; loop.src = loop.getAttribute('data-src'); }
      if (on) { var pr = loop.play(); if (pr && pr.catch) pr.catch(function () {}); } else if (!loop.paused) loop.pause();
    }
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { vis = es[0].isIntersecting; playLoop(vis); }, { rootMargin: '240px 0px' }).observe(sec);
    else { vis = true; playLoop(true); }
    function progress() {
      var r = sec.getBoundingClientRect(), span = r.height - window.innerHeight;
      return span > 0 ? Math.min(1, Math.max(0, -r.top / span)) : 0;
    }
    function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
    function set(el, k, v) { el.__s = el.__s || {}; if (el.__s[k] !== v) { el.__s[k] = v; el.style.setProperty(k, v); } }
    function activate(j) {
      if (j === cur) return;
      cur = j;
      items.forEach(function (li, k) { li.classList.toggle('on', k === j); });
      layers.forEach(function (l, k) { l.classList.toggle('on', k === j); });
      focus = null;
      bars.forEach(function (b, k) { b.classList.toggle('on', k <= j); });
      count.textContent = pad(j + 1);
      sec.style.setProperty('--tint', TINT[j]);
    }
    items.forEach(function (li, j) {
      li.querySelector('button').addEventListener('click', function () {
        var r = sec.getBoundingClientRect(), span = r.height - window.innerHeight;
        window.scrollTo({ top: window.scrollY + r.top + (B + (j + 0.5) / 6 * (C - B)) * span, behavior: 'smooth' });
      });
    });
    lyTick = function (force) {
      if (!vis && !force) return;
      var p = progress();
      shown = shown < 0 || force ? p : shown + (p - shown) * 0.16;
      if (Math.abs(p - shown) < 0.0004) shown = p;
      var e = ease(Math.min(1, Math.max(0, (shown - A) / (B - A))));
      var j = Math.min(5, Math.max(0, Math.floor((shown - B) / (C - B) * 6)));
      activate(j);
      set(sec, '--e', e.toFixed(4));
      // the others fade back once the services start coming out one by one
      var f = shown > B - 0.02;
      if (f !== focus) { focus = f; layers.forEach(function (l, k) { l.classList.toggle('dim', f && k !== j); }); }
      // the layers above the active one rise and the rest settle, so a gap opens over it
      layers.forEach(function (l, k) {
        var want = k < j ? 0.5 : -0.5;
        gap[k] += (want - gap[k]) * 0.14;
        if (Math.abs(want - gap[k]) < 0.003) gap[k] = want;
        set(l, '--k', gap[k].toFixed(3));
      });
    };
    lyTick(true);
  })();

  // ---------------------------------------------------------------- 04 now showing: every project on the big screen
  // The curtain opens when you arrive. One film at a time: a title card, then the film, and the hall takes its light
  // from what is on the screen (js/hall.js). The frames along the stage hold every project; swipe, drag, arrows or a tap
  // change the film, and when one ends and nobody has touched anything for a while, the next one rolls.
  var hallTick = null;
  (function () {
    var cn = $('#rack'), strip = $('#cnStrip');
    if (!cn || !strip || !ALL.length) return;
    var film = $('#cnFilm'), card = $('#cnCard'), screen = $('#cnScreen'), set = $('.cn-set', cn), info = $('.cn-info', cn);
    var M = ALL.length, ci = -1, lastUser = 0, frames = [], seen = false, vis = false, settle = 0, cur = null, next = null, waitT = 0, cardT = 0;
    var dragging = false, dragged = false, sx = 0, sl = 0, opened = false;
    // the row is laid out three times, so it never runs out on either side; at rest we are always in the middle copy
    var at = M;
    for (var fi = 0; fi < 3 * M; fi++) (function (k) {
      var p = ALL[k % M], b = document.createElement('button');
      b.type = 'button'; b.className = 'cn-fr';
      if (k >= M && k < 2 * M) b.setAttribute('aria-label', p.n + ', ' + p.c);
      else { b.tabIndex = -1; b.setAttribute('aria-hidden', 'true'); }
      var im = makeImg(p, '');
      im.onerror = function () { im.onerror = null; im.src = p.img; };
      im.src = p.img.replace(/img\/([^\/]+)\.\w+$/, 'img/thumb/$1.webp');
      b.appendChild(im);
      b.addEventListener('click', function () { if (dragged) return; lastUser = Date.now(); show(k, true); });
      strip.appendChild(b); frames.push(b);
    })(fi);
    function mid(k) { var f = frames[k]; return f.offsetLeft + f.offsetWidth / 2 - strip.clientWidth / 2; }
    function nearest() {
      var x = strip.scrollLeft, best = at, bd = Infinity;
      frames.forEach(function (f, k) { var d = Math.abs(mid(k) - x); if (d < bd) { bd = d; best = k; } });
      return best;
    }
    function center(k, smooth) { strip.scrollTo({ left: mid(k), behavior: smooth && !reduce ? 'smooth' : 'auto' }); }
    function home() { // back to the same frame in the middle copy, without anyone seeing it
      var k = M + at % M;
      if (k !== at) { strip.scrollLeft += mid(k) - mid(at); at = k; mark(); }
    }
    function mark() { frames.forEach(function (f, k) { f.classList.toggle('on', k === at); if (k === at) f.setAttribute('aria-current', 'true'); else f.removeAttribute('aria-current'); }); }
    function show(k, scroll, auto) { // k counts frames, not projects
      var i = ((k % M) + M) % M;
      if (at >= 0) frames[at].style.removeProperty('--pr');
      at = Math.min(3 * M - 1, Math.max(0, k)); mark();
      info.setAttribute('aria-live', auto ? 'off' : 'polite'); // announce what you chose, not every film that rolls on by itself
      if (scroll) center(at, true);
      if (i === ci) return;
      ci = i;
      var p = ALL[i];
      cn.style.setProperty('--acc', p.acc);
      $('#cnNum').textContent = pad(i + 1) + ' / ' + pad(M);
      $('#cnCat').textContent = p.c + (KIND[p.type] ? ', ' + KIND[p.type].toLowerCase() : '');
      $('#cnName').textContent = p.n;
      $('#cnDesc').textContent = p.d;
      $('#cnCase').href = 'work/' + p.slug + '/';
      goLink($('#cnGo'), p, 'Open live site ↗');
      screen.setAttribute('aria-label', 'Watch ' + p.n + ' big');
      if (rolled) roll(p);
      else { film.textContent = ''; film.appendChild(makeImg(p, '')); }
    }
    // fetch the next film only once this one has all it needs
    function ready(n) {
      n = n || ALL[(ci + 1) % M];
      if (!n.v || reduce || (next && next.__p === n)) return;
      freeVideo(next);
      next = document.createElement('video'); next.__p = n;
      next.muted = true; next.playsInline = true; next.preload = 'auto'; next.src = n.v;
    }
    // the title card stays up until the film is really moving
    function roll(p) {
      clearTimeout(waitT); clearTimeout(cardT);
      Array.prototype.slice.call(film.children).forEach(function (c) { if (c.tagName === 'VIDEO') freeVideo(c); film.removeChild(c); });
      $('b', card).textContent = p.n; $('em', card).textContent = p.c;
      card.classList.remove('on', 'wait'); void card.offsetWidth; card.classList.add('on');
      var t0 = Date.now(), v = null, up = false;
      function lift() { if (up || cur !== v) return; up = true; clearTimeout(waitT); card.classList.remove('wait'); cardT = setTimeout(function () { opened = true; card.classList.remove('on'); }, Math.max(0, (reduce ? 0 : opened ? 1150 : 2600) - (Date.now() - t0))); }
      if (!p.v) { v = makeImg(p, ''); film.appendChild(v); cur = v; lift(); return; }
      if (next && next.__p !== p) { freeVideo(next); next = null; } // you picked another film: give it the whole connection
      v = makeVideo(p, 'cinema', 'cover', next); next = null;
      if (reduce) { v.autoplay = false; v.removeAttribute('autoplay'); v.controls = false; } // the viewer has the controls
      v.loop = false;
      v.addEventListener('ended', function () {
        if (cur !== v) return;
        if (vis && !roomOpen && Date.now() - lastUser > 8000) show(at + 1, true, true);
        else { v.currentTime = 0; sync(v); }
      });
      v.addEventListener('timeupdate', function () {
        if (cur !== v || !v.duration) return;
        frames[at].style.setProperty('--pr', (v.currentTime / v.duration).toFixed(4));
        if (v.currentTime > 0.05) lift();
        if (v.buffered.length && v.buffered.end(v.buffered.length - 1) >= v.duration - 0.3) ready();
      });
      v.addEventListener('error', function () { if (cur === v) { v.style.display = 'none'; film.appendChild(makeImg(p, '')); lift(); } });
      film.appendChild(v); cur = v;
      if (reduce) lift();
      else waitT = setTimeout(function () { if (!up && cur === v) card.classList.add('wait'); }, 1500);
    }
    strip.addEventListener('scroll', function () {
      clearTimeout(settle);
      settle = setTimeout(function () {
        if (dragging) return;
        var k = nearest();
        if (k !== at) { lastUser = Date.now(); show(k, false); }
        home();
      }, 160);
    }, { passive: true });
    // drag the strip with a mouse; fingers and trackpads scroll it natively
    strip.addEventListener('pointerdown', function (e) {
      if (e.pointerType !== 'mouse' || e.button !== 0) return;
      dragging = true; dragged = false; sx = e.clientX; sl = strip.scrollLeft;
    });
    window.addEventListener('pointermove', function (e) {
      if (!dragging) return;
      var dx = e.clientX - sx;
      if (!dragged && Math.abs(dx) > 5) { dragged = true; strip.classList.add('drag'); }
      if (dragged) strip.scrollLeft = sl - dx;
    });
    window.addEventListener('pointerup', function () {
      if (!dragging) return;
      dragging = false;
      if (!dragged) return;
      strip.classList.remove('drag');
      lastUser = Date.now(); show(nearest(), true);
      setTimeout(function () { dragged = false; }, 0);
    });
    strip.addEventListener('keydown', function (e) {
      var d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (!d) return;
      e.preventDefault(); lastUser = Date.now(); show(at + d, true);
      frames[M + ci].focus({ preventScroll: true });
    });
    Array.prototype.forEach.call(cn.querySelectorAll('.cn-arrow'), function (b) {
      b.addEventListener('click', function () { lastUser = Date.now(); show(at + Number(b.getAttribute('data-d')), true); });
    });
    screen.addEventListener('click', function () { openRoom(ALL[ci]); });
    $('#cnBig').addEventListener('click', function () { openRoom(ALL[ci]); });
    var rt = 0;
    window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { center(at, false); }, 150); });

    // the hall: curtain, house lights, and light from the film
    var title = $('.cn-title', cn), half = null, hall = null, openAt = 0, open = reduce ? 1 : 0, lit = false, last = 0, lastS = 0, now0 = 0;
    var want = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], got = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], want3 = 0;
    var sm = document.createElement('canvas'), sc = null;
    sm.width = 12; sm.height = 8;
    try { sc = sm.getContext('2d', { willReadFrequently: true }); } catch (e) {}
    function noHall() { set.classList.add('still', 'ready'); hall = null; open = 1; title.classList.add('gone'); if (half) half.classList.add('gone'); if (seen && !rolled) first(); }
    var rolled = false;
    function first() { rolled = true; roll(ALL[ci]); }
    if (reduce) title.classList.add('gone');
    else { half = title.cloneNode(true); half.setAttribute('aria-hidden', 'true'); half.classList.add('r'); $('h2', half).removeAttribute('id'); title.classList.add('l'); set.insertBefore(half, title.nextSibling); }
    function start() {
      if (hall || !window.makeHall) { if (!hall) noHall(); return; }
      hall = window.makeHall($('#cnGL'), 'assets/hall/', function (ok) {
        if (!ok) { noHall(); return; }
        lit = true; // the room is there: only now may the curtain move
        setTimeout(function () { set.classList.add('ready'); }, 650);
        if (openAt) openAt = Math.max(openAt, performance.now() + 900);
      });
      if (!hall) noHall();
    }
    function hex(h) { return [1, 3, 5].map(function (i) { return Math.pow(parseInt(h.slice(i, i + 2), 16) / 255, 2.2); }); }
    function sample() {
      var on = card.classList.contains('on');
      if (on || !cur || !sc) { var a = hex(ALL[ci].acc); want = [0, 1, 2].map(function (k) { var g = k === 1 ? 1.1 : 0.8; return a.map(function (x) { return x * g + 0.03; }); }); return; }
      if (cur.tagName === 'VIDEO' && cur.readyState < 2) return; // no picture yet: keep the light we have
      var d;
      try { sc.drawImage(cur, 0, 0, 12, 8); d = sc.getImageData(0, 0, 12, 8).data; } catch (e) { return; }
      for (var k = 0; k < 3; k++) {
        var r = 0, g = 0, b = 0;
        for (var y = 0; y < 8; y++) for (var x = k * 4; x < k * 4 + 4; x++) { var o = (y * 12 + x) * 4; r += Math.pow(d[o] / 255, 2.2); g += Math.pow(d[o + 1] / 255, 2.2); b += Math.pow(d[o + 2] / 255, 2.2); }
        var l = (r * 0.25 + g * 0.6 + b * 0.15), s = 1.55;
        want[k] = [r, g, b].map(function (c) { return Math.max(0, l + (c - l) * s) / 32; });
      }
    }
    var ease = function (t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
    hallTick = function (now) {
      if (!hall || !vis || now - last < 30) return;
      var dt = Math.min(0.1, (now - last) / 1000); last = now;
      if (openAt && lit && !rolled && now > openAt - 100) first();
      if (openAt && lit && open < 1) {
        open = Math.min(1, Math.max(0, (now - openAt) / 2300));
        var e = ease(open), k = 1 + (0.10 - 1) * e, o = 1 - Math.max(0, (e - 0.55) / 0.35);
        [title, half].forEach(function (t) { if (!t) return; t.style.setProperty('--k', k.toFixed(4)); t.style.setProperty('--o', Math.max(0, o).toFixed(3)); if (open === 1) t.classList.add('gone'); });
      }
      if (now - lastS > 110) { lastS = now; sample(); }
      var f = 1 - Math.exp(-dt * 5);
      for (var i = 0; i < 3; i++) for (var j = 0; j < 3; j++) got[i][j] += (want[i][j] - got[i][j]) * f;
      var q = ease(open);
      hall.draw(reduce ? 3 : now / 1000, { open: q, house: 1.15 - 0.62 * q, beam: 1.9 * Math.min(1, q * 1.6), c: got });
    };
    if (window.IntersectionObserver) {
      new IntersectionObserver(function (es) {
        vis = es[0].isIntersecting;
        if (vis && !hall && !set.classList.contains('still')) { start(); ready(ALL[ci]); }
        else if (!vis) { freeVideo(next); next = null; }
      }, { rootMargin: '300px 0px' }).observe(set);
      new IntersectionObserver(function (es) {
        if (es[0].isIntersecting && !seen) { seen = true; openAt = performance.now() + 700; if (!hall && set.classList.contains('still')) first(); }
      }, { threshold: 0.55 }).observe(screen);
    } else { seen = vis = opened = true; noHall(); }
    show(M, false);
    if (!window.IntersectionObserver) first();
    requestAnimationFrame(function () { center(at, false); });
  })();

  // ---------------------------------------------------------------- 06 one page at four stages
  // At rest each stage has a quarter of the frame, over its own step. Point at, focus or tap a step to see more of it.
  (function () {
    var f = $('#pcFrame'), ol = $('#pcSteps');
    if (!f || !ol) return;
    var v = $('video', f), li = Array.prototype.slice.call(ol.children), pinned = -1;
    function cut(k) { // the three cuts between the four stages, in %
      var w = k < 0 ? [25, 25, 25, 25] : [0, 1, 2, 3].map(function (i) { return i === k ? 70 : 10; }), x = 0;
      for (var i = 0; i < 3; i++) { x += w[i]; f.style.setProperty('--c' + (i + 1), x + '%'); }
      li.forEach(function (l, i) { l.classList.toggle('on', i === k); l.firstElementChild.setAttribute('aria-pressed', i === k ? 'true' : 'false'); });
    }
    li.forEach(function (l, i) {
      var b = l.firstElementChild;
      if (window.matchMedia && matchMedia('(hover: hover)').matches) {
        l.addEventListener('pointerenter', function () { cut(i); });
        l.addEventListener('pointerleave', function () { cut(pinned); });
      }
      b.addEventListener('focus', function () { if (b.matches(':focus-visible')) cut(i); });
      b.addEventListener('blur', function () { cut(pinned); });
      b.addEventListener('click', function () { pinned = pinned === i ? -1 : i; cut(pinned); });
    });
    if (!window.IntersectionObserver) { cut(-1); return; }
    new IntersectionObserver(function (es) {
      var on = es[0].isIntersecting;
      if (on && !v.getAttribute('src') && !reduce) { v.muted = true; v.src = v.getAttribute('data-src'); }
      if (on && !reduce) { var pr = v.play(); if (pr && pr.catch) pr.catch(function () {}); } else if (!v.paused) v.pause();
    }, { rootMargin: '200px 0px' }).observe(f);
    if (reduce) { cut(-1); return; }
    var o = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { o.disconnect(); cut(-1); } }, { threshold: 0.45 }); // arrives as a sketch, then gets built
    o.observe(f);
  })();

  // ---------------------------------------------------------------- hero: live 3D liquid chrome
  var cv = $('canvas[data-gl]'), nameEl = $('[data-px="name"]'), porEl = $('[data-px="por"]');
  var tx = 0, ty = 0, mx = 0, my = 0;
  window.addEventListener('pointermove', function (e) {
    var w = window.innerWidth || 1, h = window.innerHeight || 1;
    tx = (e.clientX / w) * 2 - 1; ty = (e.clientY / h) * 2 - 1;
  }, { passive: true });
  var draw = null;
  (function initGL() {
    var gl = cv && cv.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false });
    var fail = function () { var f = $('#glFallback'); if (f) f.style.display = 'block'; if (cv) cv.style.display = 'none'; };
    if (!gl) return fail();
    var vs = 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
    var fs = [
      'precision highp float;',
      'uniform vec2 R;uniform float T;uniform vec2 M;uniform vec3 A;uniform float S;',
      'mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}',
      'float smin(float a,float b,float k){float h=clamp(.5+.5*(b-a)/k,0.,1.);return mix(b,a,h)-k*h*(1.-h);}',
      'float map(vec3 p){',
      ' p.xz*=rot(T*.22+M.x*.8+S*2.2);',
      ' p.yz*=rot(.25+M.y*.5);',
      ' float d=length(p)-.8;',
      ' d+=.06*sin(3.1*p.x+T*1.3)*sin(2.7*p.y+T*1.1)*sin(3.3*p.z+T*.9);',
      ' vec3 o1=vec3(sin(T*.9)*.85,cos(T*.7)*.38,cos(T*.9)*.5);',
      ' vec3 o2=vec3(cos(T*.6+2.)*.75,sin(T*.8+1.)*.55,sin(T*.6)*.45);',
      ' vec3 o3=vec3(sin(T*.5+4.)*.45,cos(T*1.1+3.)*.75,cos(T*.5)*.4);',
      ' d=smin(d,length(p-o1)-.25,.4);',
      ' d=smin(d,length(p-o2)-.19,.35);',
      ' d=smin(d,length(p-o3)-.15,.3);',
      ' return d;',
      '}',
      'vec3 nor(vec3 p){vec2 e=vec2(.0015,-.0015);return normalize(e.xyy*map(p+e.xyy)+e.yyx*map(p+e.yyx)+e.yxy*map(p+e.yxy)+e.xxx*map(p+e.xxx));}',
      'vec3 env(vec3 r){',
      ' vec3 c=vec3(.012,.014,.022);',
      ' c+=vec3(1.)*smoothstep(.5,.95,r.y)*1.3;',
      ' c+=vec3(.55,.58,.7)*exp(-abs(r.y+.05)*10.)*.7;',
      ' c+=A*smoothstep(.15,.85,-r.x)*1.8;',
      ' c+=vec3(.95,.6,1.)*pow(max(dot(r,normalize(vec3(.85,.15,.5))),0.),10.)*1.6;',
      ' c+=vec3(1.)*smoothstep(.97,1.,sin(r.x*4.+r.z*3.))*smoothstep(-.1,.5,r.y)*.5;',
      ' return c;',
      '}',
      'float hash(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}',
      'void main(){',
      ' vec2 uv=(gl_FragCoord.xy-.5*R)/R.y;',
      ' vec3 ro=vec3(0.,0.,4.);',
      ' vec3 rd=normalize(vec3(uv,-1.6));',
      ' float t=0.;float d=1.;float md=9.;',
      ' for(int i=0;i<70;i++){d=map(ro+rd*t);md=min(md,d);if(d<.0015||t>8.)break;t+=d*.9;}',
      ' float fade=smoothstep(.5,.34,length(uv));',
      ' float g=exp(-md*6.)*.6*fade;',
      ' vec4 o=vec4(A*g,g);',
      ' if(d<.0015){',
      '  vec3 p=ro+rd*t;',
      '  vec3 n=nor(p);',
      '  vec3 r=reflect(rd,n);',
      '  float fr=pow(1.-max(dot(n,-rd),0.),3.);',
      '  vec3 ir=.5+.5*cos(6.2831*(fr*1.3+dot(n,vec3(.3,.5,.2))*.5+T*.04+vec3(0.,.33,.67)));',
      '  vec3 c=env(r)*mix(vec3(.9),ir,.42)+A*fr*.8;',
      '  c+=pow(max(dot(r,normalize(vec3(-.4,.8,.5))),0.),48.)*1.5;',
      '  c=c/(1.+c);c=pow(c,vec3(.82));',
      '  c+=(hash(gl_FragCoord.xy+T)-.5)*.035;',
      '  o=vec4(c,1.);',
      ' }',
      ' gl_FragColor=o;',
      '}'
    ].join('\n');
    var mk = function (type, src) {
      var s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
      return gl.getShaderParameter(s, gl.COMPILE_STATUS) ? s : null;
    };
    var vsh = mk(gl.VERTEX_SHADER, vs), fsh = mk(gl.FRAGMENT_SHADER, fs);
    if (!vsh || !fsh) return fail();
    var pr = gl.createProgram();
    gl.attachShader(pr, vsh); gl.attachShader(pr, fsh); gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return fail();
    gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    var loc = gl.getAttribLocation(pr, 'p');
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    var uR = gl.getUniformLocation(pr, 'R'), uT = gl.getUniformLocation(pr, 'T'), uM = gl.getUniformLocation(pr, 'M'),
      uA = gl.getUniformLocation(pr, 'A'), uS = gl.getUniformLocation(pr, 'S');
    var vis = true;
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { vis = es[0].isIntersecting; }).observe(cv);
    var acc = [1, 3, 5].map(function (i) { return parseInt(ACCENT.slice(i, i + 2), 16) / 255; });
    var t0 = performance.now();
    draw = function (now) {
      if (!vis || document.hidden) return;
      var cw = cv.clientWidth, ch = cv.clientHeight;
      var dpr = Math.min(window.devicePixelRatio || 1, cw > 600 ? 1.2 : 1.5);
      var w = Math.max(2, Math.round(cw * dpr)), h = Math.max(2, Math.round(ch * dpr));
      if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
      gl.viewport(0, 0, w, h);
      gl.uniform2f(uR, w, h);
      gl.uniform1f(uT, reduce ? 3.0 : (now - t0) / 1000);
      gl.uniform2f(uM, mx, -my);
      gl.uniform3f(uA, acc[0], acc[1], acc[2]);
      gl.uniform1f(uS, Math.min((window.scrollY || 0) / 900, 1.5));
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    };
  })();

  // ---------------------------------------------------------------- frame loop
  function loop(now) {
    requestAnimationFrame(loop);
    mx += (tx - mx) * 0.05; my += (ty - my) * 0.05;
    if ((window.scrollY || 0) < 1400) {
      if (nameEl) nameEl.style.transform = 'translate3d(' + (-mx * 22).toFixed(2) + 'px,' + (-my * 12).toFixed(2) + 'px,0)';
      if (porEl) porEl.style.transform = 'translate3d(' + (mx * 12).toFixed(2) + 'px,' + (my * 6).toFixed(2) + 'px,0)';
    }
    if (ringVis) ringTick();
    if (lyTick) lyTick();
    if (hallTick) hallTick(now);
    if (draw) draw(now);
  }
  ringTick();
  requestAnimationFrame(loop);
})();
