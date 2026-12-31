/* Sector pages and case studies: films that load near the screen and play only while visible, reveals, the project viewer. */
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
    var p = bySlug[m.getAttribute('data-media')], card = m.closest('.gi');
    if (!p || !p.v) return;
    var v = mkVideo(p);
    m.insertBefore(v, m.querySelector('.open')); m.__video = v;
    if (card) { // the grid of a long list: a film plays while you point at it
      card.addEventListener('pointerenter', function (e) { if (e.pointerType !== 'touch') play(v); });
      card.addEventListener('pointerleave', function () { pause(v); v.classList.remove('on'); });
    } else if (vio) vio.observe(m);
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
  $$('.reveal').forEach(function (el) {
    if (rio && !reduce) rio.observe(el); else el.classList.add('in');
  });

  // ------------------------------------------------------------ project viewer
  var room = $('#room'), lastFocus = null;
  function openRoom(p) {
    if (!room || !p) return;
    lastFocus = document.activeElement;
    $('#rName').textContent = p.n;
    $('#rCat').textContent = p.c + (p.k ? ', ' + p.k : '');
    $('#rDesc').textContent = p.d;
    var live = $('#rLive');
    if (p.live) { live.href = url(p.live); live.target = '_blank'; live.textContent = 'Open the live site'; live.hidden = false; }
    else if (p.x) { live.href = url(p.x); live.removeAttribute('target'); live.textContent = 'Scroll through it'; live.hidden = false; }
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
    room.hidden = false; document.documentElement.style.overflow = 'hidden';
    $$('video').forEach(function (v) { if (!room.contains(v)) pause(v); });
    $('#rClose').focus({ preventScroll: true });
  }
  function closeRoom() {
    if (!room || room.hidden) return;
    room.hidden = true; $('#rMedia').innerHTML = ''; document.documentElement.style.overflow = '';
    $$('[data-media]').forEach(function (m) { var r = m.getBoundingClientRect(); if (m.__video && !m.closest('.gi') && r.bottom > 0 && r.top < innerHeight) play(m.__video); });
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

})();
