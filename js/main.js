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
  function makeVideo(p, kind, fit) {
    var v = document.createElement('video');
    v.setAttribute('data-v', kind);
    v.src = p.v; v.poster = p.img; v.preload = 'auto'; v.autoplay = true;
    v.style.cssText = 'position: absolute; inset: 0; width: 100%; height: 100%; object-fit: ' + (fit || 'cover') + '; display: block';
    prepVideo(v);
    return v;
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
    roomMedia.innerHTML = '';
    if (p.v) { var v = makeVideo(p, 'room', 'contain'); v.controls = true; roomMedia.appendChild(v); }
    else roomMedia.appendChild(makeImg(p, p.n + ' screen', 'contain'));
    room.hidden = false; roomOpen = true;
    Array.prototype.forEach.call(document.querySelectorAll('video[data-v]'), sync);
    var c = room.querySelector('[data-act="close"]:not([aria-label])') || room.querySelector('[data-act="close"]');
    if (c) c.focus({ preventScroll: true });
  }
  function closeRoom() {
    room.hidden = true; roomOpen = false; roomMedia.innerHTML = '';
    Array.prototype.forEach.call(document.querySelectorAll('video[data-v]'), sync);
  }
  room.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeRoom(); });

  // ---------------------------------------------------------------- 3D showroom ring
  var ringEl = $('[data-ring]'), stage = $('[data-stage]');
  var step = 360 / N, ang = 0, vel = 0, target = null, drag = false, hover = false, hold = 0, front = -1, suppress = false, ringVis = true;
  var cards = [];
  // Small sectors repeat their projects around the ring so every filter fills the stage;
  // the ring is moved in depth so the front card always sits at the same size, however many projects there are.
  var slots = 0, dz = 0, ringR = function (k) { return k < 2 ? 0 : Math.max(0.6, 0.53 / Math.sin(Math.PI / k)); };
  var RMAX = 2.72; // depth of the front card, in card widths
  function buildRing(list) {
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
  function setFront(i) {
    if (i === front) return;
    if (front >= 0) {
      var old = cards[front];
      old.querySelector('[data-frame]').style.borderColor = '#12183F26';
      var om = old.querySelector('[data-media]');
      om.innerHTML = ''; om.appendChild(makeImg(P[front % N]));
    }
    front = i;
    var p = P[i % N], c = cards[i];
    c.querySelector('[data-frame]').style.borderColor = ACCENT;
    if (p.v) { var m = c.querySelector('[data-media]'); m.innerHTML = ''; m.appendChild(makeVideo(p, 'ring')); }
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
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { ringVis = es[0].isIntersecting; }).observe(stage);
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
  // One film at a time on the screen; the strip below holds every project. Swipe, drag, the arrows or a tap
  // change the film; when a film ends and nobody has touched anything for a while, the next one rolls.
  var dustTick = null;
  (function () {
    var cn = $('#rack'), strip = $('#cnStrip');
    if (!cn || !strip || !ALL.length) return;
    var film = $('#cnFilm'), leader = $('#cnLeader'), tiles = $('#cnTiles'), screen = $('#cnScreen');
    var M = ALL.length, ci = -1, lastUser = 0, frames = [], seen = false, vis = false, settle = 0, cur = null;
    var dragging = false, dragged = false, sx = 0, sl = 0;
    ALL.forEach(function (p, i) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'cn-fr';
      b.setAttribute('aria-label', p.n + ', ' + p.c);
      b.appendChild(makeImg(p, ''));
      var s = document.createElement('span');
      s.textContent = 'NH ' + pad(i + 1);
      b.appendChild(s);
      b.addEventListener('click', function () { if (dragged) return; lastUser = Date.now(); show(i, true); });
      strip.appendChild(b); frames.push(b);
    });
    function nearest() {
      var mid = strip.scrollLeft + strip.clientWidth / 2, best = ci, bd = Infinity;
      frames.forEach(function (f, k) { var d = Math.abs(f.offsetLeft + f.offsetWidth / 2 - mid); if (d < bd) { bd = d; best = k; } });
      return best;
    }
    function center(i, smooth) {
      var f = frames[i];
      strip.scrollTo({ left: f.offsetLeft + f.offsetWidth / 2 - strip.clientWidth / 2, behavior: smooth && !reduce ? 'smooth' : 'auto' });
    }
    function board(name) {
      tiles.textContent = '';
      Array.from(name.toUpperCase()).forEach(function (ch, n) {
        var t = document.createElement('i');
        if (ch === ' ') t.className = 'sp'; else t.textContent = ch;
        t.style.setProperty('--n', n);
        tiles.appendChild(t);
      });
    }
    var info = $('.cn-info', cn);
    function show(i, scroll, auto) {
      i = ((i % M) + M) % M;
      info.setAttribute('aria-live', auto ? 'off' : 'polite'); // announce what you chose, not every film that rolls on by itself
      if (scroll) center(i, true);
      if (i === ci) return;
      ci = i;
      var p = ALL[i];
      frames.forEach(function (f, k) { f.classList.toggle('on', k === i); if (k === i) f.setAttribute('aria-current', 'true'); else f.removeAttribute('aria-current'); });
      cn.style.setProperty('--acc', p.acc);
      board(p.n);
      $('#cnNum').textContent = 'Reel ' + pad(i + 1) + ' / ' + pad(M);
      $('#cnCat').textContent = p.c + (KIND[p.type] ? ' · ' + KIND[p.type] : '');
      $('#cnName').textContent = p.n;
      $('#cnDesc').textContent = p.d;
      $('#cnCase').href = 'work/' + p.slug + '/';
      goLink($('#cnGo'), p, 'Open live site ↗');
      screen.setAttribute('aria-label', 'Watch ' + p.n + ' big');
      if (seen) roll(p, i);
      else { film.textContent = ''; film.appendChild(makeImg(p, '', 'contain')); }
    }
    // a leader frame with the reel number, then the new film
    function roll(p, i) {
      $('b', leader).textContent = pad(i + 1);
      if (!reduce) { leader.classList.remove('go'); void leader.offsetWidth; leader.classList.add('go'); }
      var v = p.v ? makeVideo(p, 'cinema', 'contain') : makeImg(p, '', 'contain');
      if (reduce && p.v) { v.autoplay = false; v.removeAttribute('autoplay'); v.controls = false; } // the viewer has the controls
      if (p.v) {
        v.loop = false;
        v.addEventListener('ended', function () {
          if (cur !== v) return;
          if (vis && !roomOpen && Date.now() - lastUser > 8000) show(ci + 1, true, true);
          else { v.currentTime = 0; sync(v); }
        });
      }
      v.style.opacity = '0';
      v.style.transition = 'opacity .35s ease';
      film.appendChild(v);
      cur = v;
      setTimeout(function () {
        if (cur !== v) return;
        v.style.opacity = '1';
        Array.prototype.slice.call(film.children).forEach(function (c) {
          if (c === v) return;
          if (c.tagName === 'VIDEO') { if (io) io.unobserve(c); c.pause(); }
          film.removeChild(c);
        });
      }, reduce ? 0 : 360);
    }
    strip.addEventListener('scroll', function () {
      clearTimeout(settle);
      settle = setTimeout(function () {
        if (dragging) return;
        var k = nearest();
        if (k !== ci) { lastUser = Date.now(); show(k, false); }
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
      e.preventDefault(); lastUser = Date.now(); show(ci + d, true);
      frames[ci].focus({ preventScroll: true });
    });
    Array.prototype.forEach.call(cn.querySelectorAll('.cn-arrow'), function (b) {
      b.addEventListener('click', function () { lastUser = Date.now(); show(ci + Number(b.getAttribute('data-d')), true); });
    });
    screen.addEventListener('click', function () { openRoom(ALL[ci]); });
    $('#cnBig').addEventListener('click', function () { openRoom(ALL[ci]); });
    var rt = 0;
    window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { center(ci, false); }, 150); });
    if (window.IntersectionObserver) {
      new IntersectionObserver(function (es) {
        vis = es[0].isIntersecting;
        if (vis && !seen) { seen = true; roll(ALL[ci], ci); }
      }, { rootMargin: '300px 0px' }).observe(screen);
    } else { seen = vis = true; }
    show(0, false);
    requestAnimationFrame(function () { center(0, false); });

    // dust in the projector light
    var cv = $('#cnDust'), ctx = cv && cv.getContext && cv.getContext('2d'), motes = [], dw = 0, dh = 0, lastD = 0;
    if (!ctx || reduce) return;
    for (var m = 0; m < 46; m++) {
      motes.push({ x: Math.random(), y: Math.random(), r: 0.5 + Math.random() * 1.3, vx: (Math.random() - 0.5) * 0.0005, vy: -0.0004 - Math.random() * 0.0008, a: 0.2 + Math.random() * 0.55, t: Math.random() * 6.3 });
    }
    dustTick = function (now) {
      if (!vis || now - lastD < 33) return;
      lastD = now;
      var w = cv.clientWidth, h = cv.clientHeight;
      if (!w || !h) return;
      var dpr = Math.min(2, window.devicePixelRatio || 1);
      if (dw !== w || dh !== h) { dw = w; dh = h; cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); }
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, w, h);
      ctx.fillStyle = '#FFF3DC';
      motes.forEach(function (o) {
        o.x += o.vx; o.y += o.vy; o.t += 0.04;
        if (o.y < -0.05) { o.y = 1.05; o.x = Math.random(); }
        if (o.x < -0.05) o.x = 1.05; else if (o.x > 1.05) o.x = -0.05;
        ctx.globalAlpha = o.a * (0.55 + 0.45 * Math.sin(o.t));
        ctx.beginPath(); ctx.arc(o.x * w, o.y * h, o.r, 0, 6.2832); ctx.fill();
      });
      ctx.globalAlpha = 1;
    };
  })();

  // ---------------------------------------------------------------- studio shelf
  var T = [
    { n: 'HTML', g: 'fe', bg: '#D63C17', fg: '#FFFFFF' }, { n: 'CSS', g: 'fe', bg: '#2965F1', fg: '#FFFFFF' },
    { n: 'JavaScript', g: 'fe', bg: '#F7DF1E', fg: '#15171C' }, { n: 'React', g: 'fe', bg: '#61DAFB', fg: '#15171C' },
    { n: 'PHP', g: 'be', bg: '#5F639E', fg: '#FFFFFF' }, { n: 'Laravel', g: 'be', bg: '#E0261A', fg: '#FFFFFF' },
    { n: 'MySQL', g: 'be', bg: '#00758F', fg: '#FFFFFF' }, { n: 'WordPress', g: 'cms', bg: '#21759B', fg: '#FFFFFF' },
    { n: 'Three.js', g: 'cms', bg: '#15171C', fg: '#FFFFFF' }
  ];
  var grid = $('#shelfGrid'), pills = $('#shelfPills');
  var blocks = T.map(function (t) {
    var cell = document.createElement('div');
    cell.style.cssText = 'height: clamp(100px, 9.5vw, 136px); border-right: 6px solid #34373D; border-bottom: 7px solid #34373D; display: flex; align-items: flex-end; justify-content: center';
    cell.innerHTML = '<div class="tb" style="position: relative; width: 64%; height: 56%; border-radius: 6px 6px 2px 2px; background: ' + t.bg + '; color: ' + t.fg + '; display: flex; align-items: center; justify-content: center; font-family: \'JetBrains Mono\', monospace; font-weight: 600; font-size: clamp(10px, 0.95vw, 13px); box-shadow: inset -10px 0 0 #00000024, 0 16px 18px -10px #00000073"><span aria-hidden="true" style="position: absolute; left: 6px; right: -6px; top: -9px; height: 9px; border-radius: 3px 3px 0 0; background: ' + mix(t.bg, '#FFFFFF', 0.35) + '; transform: skewX(-40deg); transform-origin: 0 100%"></span>' + esc(t.n) + '</div>';
    grid.appendChild(cell);
    return cell.firstChild;
  });
  var PILLS = [['All', 'all'], ['Frontend', 'fe'], ['Backend', 'be'], ['CMS & 3D', 'cms']];
  function setShelf(g) {
    T.forEach(function (t, k) { var on = g === 'all' || g === t.g; blocks[k].style.opacity = on ? 1 : 0.2; blocks[k].style.transform = 'translateY(' + (on ? 0 : 8) + 'px)'; });
    Array.prototype.forEach.call(pills.children, function (b) {
      var on = b.getAttribute('data-g') === g;
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.style.cssText = on
        ? 'height: 44px; padding: 0 18px; border: 0; border-radius: 999px; background: var(--ink); color: #FFFFFF; font: 600 14px Inter, sans-serif; cursor: pointer'
        : 'height: 44px; padding: 0 16px; border: 0; border-radius: 999px; background: transparent; color: var(--body); font: 500 14px Inter, sans-serif; cursor: pointer';
    });
  }
  PILLS.forEach(function (q) {
    var b = document.createElement('button');
    b.type = 'button'; b.textContent = q[0]; b.setAttribute('data-g', q[1]);
    b.addEventListener('click', function () { setShelf(q[1]); });
    pills.appendChild(b);
  });
  setShelf('all');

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
    if (dustTick) dustTick(now);
    if (draw) draw(now);
  }
  ringTick();
  requestAnimationFrame(loop);
})();
