/* Sector pages: project deck, lazy videos, reveals and the project viewer. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var reduce = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  var saveData = !!(navigator.connection && navigator.connection.saveData);
  var autoVideo = !reduce && !saveData;
  var root = document.body.getAttribute('data-root') || '';
  var dataEl = $('#sdata');
  var P = dataEl ? JSON.parse(dataEl.textContent) : [];
  var bySlug = {}; P.forEach(function (p) { bySlug[p.slug] = p; });
  var url = function (u) { return /^https?:/.test(u) ? u : root + u; };

  // ------------------------------------------------------------ videos: load near the viewport, play only while visible
  function mkVideo(p, cls) {
    var v = document.createElement('video');
    v.muted = true; v.defaultMuted = true; v.loop = true; v.playsInline = true; v.preload = 'none';
    v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); v.setAttribute('aria-hidden', 'true');
    v.poster = url(p.img); if (cls) v.className = cls;
    v.__src = url(p.v);
    return v;
  }
  function play(v) {
    if (!v || !autoVideo) return;
    if (!v.src) v.src = v.__src;
    var r = v.play(); if (r && r.catch) r.catch(function () {});
    v.classList.add('on');
  }
  function pause(v) { if (v && !v.paused) v.pause(); }
  var vio = window.IntersectionObserver ? new IntersectionObserver(function (es) {
    es.forEach(function (e) { var v = e.target.__video; if (!v) return; if (e.isIntersecting) play(v); else pause(v); });
  }, { threshold: 0.25 }) : null;
  $$('[data-media]').forEach(function (m) {
    var p = bySlug[m.getAttribute('data-media')];
    if (!p || !p.v) return;
    var v = mkVideo(p);
    m.appendChild(v); m.__video = v;
    if (vio) vio.observe(m);
  });

  // ------------------------------------------------------------ reveals
  var rio = window.IntersectionObserver ? new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      var el = e.target; rio.unobserve(el);
      var d = +(el.getAttribute('data-d') || 0);
      setTimeout(function () { el.classList.add('in'); }, reduce ? 0 : d);
    });
  }, { threshold: 0.15, rootMargin: '0px 0px -6% 0px' }) : null;
  $$('.reveal,.inc li,.step').forEach(function (el, i) {
    if (el.matches('.inc li')) el.setAttribute('data-d', (Array.prototype.indexOf.call(el.parentNode.children, el) % 8) * 70);
    if (el.matches('.step')) el.setAttribute('data-d', (Array.prototype.indexOf.call(el.parentNode.children, el)) * 160);
    if (rio && !reduce) rio.observe(el); else el.classList.add('in');
  });

  // ------------------------------------------------------------ project viewer
  var KIND = { concept: 'Concept', unofficial: 'Unofficial concept' };
  var room = $('#room'), lastFocus = null;
  function openRoom(p) {
    if (!room || !p) return;
    lastFocus = document.activeElement;
    $('#rName').textContent = p.n;
    $('#rCat').textContent = p.c + (KIND[p.type] ? ' · ' + KIND[p.type] : '');
    $('#rDesc').textContent = p.d;
    var live = $('#rLive');
    if (p.live) { live.href = url(p.live); live.target = '_blank'; live.textContent = 'Open live site ↗'; live.hidden = false; }
    else if (p.x) { live.href = url(p.x); live.removeAttribute('target'); live.textContent = 'Explore the site ↗'; live.hidden = false; }
    else live.hidden = true;
    var m = $('#rMedia'); m.innerHTML = '';
    if (p.v) {
      var v = document.createElement('video');
      v.src = url(p.v); v.poster = url(p.img); v.controls = true; v.muted = true; v.loop = true; v.playsInline = true; v.autoplay = !reduce;
      v.setAttribute('playsinline', '');
      m.appendChild(v);
    } else {
      var im = document.createElement('img'); im.src = url(p.img); im.alt = p.n + ' screen'; m.appendChild(im);
    }
    room.querySelector('.fr').style.boxShadow = '0 60px 120px -40px ' + (p.acc || '#000') + '80';
    room.hidden = false; document.documentElement.style.overflow = 'hidden';
    deckPause = true; $$('video').forEach(function (v) { if (!room.contains(v)) pause(v); });
    $('#rClose').focus({ preventScroll: true });
  }
  function closeRoom() {
    if (!room || room.hidden) return;
    room.hidden = true; $('#rMedia').innerHTML = ''; document.documentElement.style.overflow = '';
    deckPause = false; setFront(cur, true);
    $$('[data-media]').forEach(function (m) { var r = m.getBoundingClientRect(); if (m.__video && r.bottom > 0 && r.top < innerHeight) play(m.__video); });
    if (lastFocus && lastFocus.focus) lastFocus.focus({ preventScroll: true });
  }
  document.addEventListener('click', function (e) {
    var o = e.target.closest('[data-open]');
    if (o) { e.preventDefault(); openRoom(bySlug[o.getAttribute('data-open')]); return; }
    if (e.target.closest('[data-close]')) closeRoom();
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closeRoom();
    if (e.key === 'Tab' && room && !room.hidden) { // keep focus inside the viewer
      var f = $$('a[href]:not([hidden]),button:not([hidden])', room).filter(function (x) { return x.offsetParent !== null; });
      if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
  });

  // ------------------------------------------------------------ hero deck: projects fanned in 3D, the front one plays
  var deck = $('[data-deck]'), cards = [], dots = [], cur = 0, deckPause = false, hover = false, lastTurn = Date.now();
  if (deck && P.length) {
    var inner = document.createElement('div'); inner.className = 'deck-in'; deck.appendChild(inner);
    cards = P.map(function (p, i) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'dcard'; b.style.setProperty('--pa', p.acc);
      b.setAttribute('aria-label', 'Watch ' + p.n);
      b.innerHTML = '<span class="fr"><img alt="" draggable="false" src="' + url(p.img) + '" style="object-position:' + p.pos + '"></span><span class="lab"><i></i></span>';
      b.querySelector('.lab').appendChild(document.createTextNode(p.n));
      if (p.v) { var v = mkVideo(p); b.querySelector('.fr').appendChild(v); b.__video = v; }
      b.addEventListener('click', function () { if (dragged) return; if (i === cur) openRoom(p); else setFront(i); });
      inner.appendChild(b);
      return b;
    });
    if (P.length > 1) {
      var nav = document.createElement('div'); nav.className = 'dnav';
      dots = P.map(function (p, i) {
        var d = document.createElement('button'); d.type = 'button'; d.setAttribute('aria-label', 'Show ' + p.n);
        d.innerHTML = '<span></span>'; d.addEventListener('click', function () { setFront(i); });
        nav.appendChild(d); return d;
      });
      deck.appendChild(nav);
    }
    setFront(0, true);
    deck.addEventListener('pointerenter', function () { hover = true; });
    deck.addEventListener('pointerleave', function () { hover = false; inner.style.transform = ''; });
    deck.addEventListener('pointermove', function (e) {
      if (reduce || e.pointerType !== 'mouse') return;
      var r = deck.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
      inner.style.transform = 'rotateY(' + (x * 10).toFixed(2) + 'deg) rotateX(' + (-y * 8).toFixed(2) + 'deg)';
    });
    // swipe or drag to turn
    var sx = 0, dragged = false, down = false;
    deck.addEventListener('pointerdown', function (e) { down = true; dragged = false; sx = e.clientX; });
    window.addEventListener('pointerup', function (e) {
      if (!down) return; down = false;
      var dx = e.clientX - sx;
      if (Math.abs(dx) > 40 && P.length > 1) { dragged = true; setFront((cur + (dx < 0 ? 1 : -1) + P.length) % P.length); setTimeout(function () { dragged = false; }, 60); }
    });
    deck.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { setFront((cur + 1) % P.length); e.preventDefault(); }
      if (e.key === 'ArrowLeft') { setFront((cur - 1 + P.length) % P.length); e.preventDefault(); }
    });
    var deckVis = true;
    if (window.IntersectionObserver) new IntersectionObserver(function (es) {
      deckVis = es[0].isIntersecting;
      var c = cards[cur]; if (c && c.__video) { if (deckVis && !deckPause) play(c.__video); else pause(c.__video); }
    }).observe(deck);
    if (!reduce && P.length > 1) setInterval(function () {
      if (hover || deckPause || !deckVis || document.hidden || Date.now() - lastTurn < 4200) return;
      setFront((cur + 1) % P.length);
    }, 600);
  }
  function setFront(i, quiet) {
    if (!cards.length) return;
    var n = cards.length, old = cards[cur];
    if (old && old !== cards[i] && old.__video) pause(old.__video);
    cur = i; lastTurn = Date.now();
    var mob = innerWidth < 600;
    cards.forEach(function (c, j) {
      var k = j - i; if (k > n / 2) k -= n; if (k < -n / 2) k += n;
      var a = Math.abs(k), vis = a <= 2;
      var tx = k * (mob ? 15 : 21), tz = -a * (mob ? 110 : 150), ry = -k * 16, s = 1 - a * .07;
      c.style.transform = 'translate(-50%,-50%) translateX(' + tx + '%) translateZ(' + tz + 'px) rotateY(' + ry + 'deg) scale(' + s + ')';
      c.style.opacity = vis ? (1 - a * .22).toFixed(2) : '0';
      c.style.filter = a ? 'brightness(' + (1 - a * .25).toFixed(2) + ') saturate(.8)' : 'none';
      c.style.zIndex = String(10 - a);
      c.style.pointerEvents = vis ? '' : 'none';
      c.classList.toggle('front', !a);
      c.tabIndex = a ? -1 : 0;
    });
    dots.forEach(function (d, j) { d.setAttribute('aria-current', j === i ? 'true' : 'false'); });
    var f = cards[i];
    if (f.__video && !deckPause && !quiet) play(f.__video);
    else if (f.__video && quiet && !deckPause) setTimeout(function () { play(f.__video); }, 900);
  }
})();
