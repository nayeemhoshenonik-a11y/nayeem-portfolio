/* Recorded walkthrough: the recording plays on its own, and scrolling, swiping, dragging or the arrow keys
   move through it like scrolling the real site. Used by work/<slug>/explore/ only. */
(function () {
  'use strict';
  var d = document, W = window;
  var v = d.getElementById('v'), win = d.getElementById('win'), view = win.querySelector('.xview');
  var tl = d.getElementById('tl'), sb = d.getElementById('sb'), timeEl = d.getElementById('time');
  var playBtn = d.getElementById('play'), hint = d.getElementById('hint');
  var data = {};
  try { data = JSON.parse(d.getElementById('xdata').textContent); } catch (e) {}
  var chs = data.chapters || [], chips = [].slice.call(d.querySelectorAll('.xc'));
  var reduce = !!(W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var dur = 0, target = 0, shown = 0, want = 0, seeking = false, scrubbing = false, raf = 0, playRaf = 0;

  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function fmt(t) { t = Math.max(0, Math.floor(t || 0)); return Math.floor(t / 60) + ':' + pad(t % 60); }
  function clamp(t) { return Math.min(Math.max(0, t), Math.max(0, dur - 0.05)); }

  function paint(t) {
    var p = dur ? Math.min(1, Math.max(0, t / dur)) : 0;
    d.body.style.setProperty('--p', p.toFixed(4));
    timeEl.textContent = fmt(t) + ' / ' + fmt(dur);
    tl.setAttribute('aria-valuenow', String(Math.round(p * 100)));
    tl.setAttribute('aria-valuetext', fmt(t) + ' of ' + fmt(dur));
    var k = -1;
    for (var i = 0; i < chs.length; i++) if (t >= chs[i].t - 0.2) k = i;
    chips.forEach(function (c, i) { c.classList.toggle('on', i === k); });
  }
  function setPaused(p) {
    d.body.classList.toggle('paused', p);
    playBtn.setAttribute('aria-label', p ? 'Play' : 'Pause');
  }
  function hideHint() { if (hint) hint.classList.add('off'); }

  // one seek in flight at a time; the newest wish wins
  function seekTo(t) { want = clamp(t); if (!seeking) go(); }
  function go() {
    seeking = true;
    if (v.fastSeek && Math.abs(v.currentTime - want) > 1.5) v.fastSeek(want);
    else v.currentTime = want;
  }
  v.addEventListener('seeked', function () {
    seeking = false;
    if (scrubbing && Math.abs(v.currentTime - want) > 0.04) go();
  });

  function holdStill() {
    if (scrubbing) return;
    scrubbing = true;
    W.cancelAnimationFrame(playRaf);
    v.pause(); setPaused(true);
    target = shown = v.currentTime;
  }
  // how far a finger or the wheel travels to cross the whole recording
  function span(touch) { return touch ? Math.min(2600, Math.max(1500, dur * 130)) : Math.min(6000, Math.max(3600, dur * 300)); }
  // relative moves (wheel, swipe, keys) glide towards their target
  function nudge(dt) {
    if (!dur) return;
    holdStill(); hideHint();
    target = clamp(target + dt);
    if (!raf) raf = W.requestAnimationFrame(step);
  }
  function step() {
    raf = 0;
    if (!scrubbing) return;
    shown += (target - shown) * (reduce ? 1 : 0.3);
    if (Math.abs(target - shown) < 0.01) shown = target;
    seekTo(shown); paint(shown);
    if (shown !== target) raf = W.requestAnimationFrame(step);
  }
  // absolute moves (timeline, scrollbar, moments) land straight away
  function jump(t) {
    if (!dur) return;
    holdStill(); hideHint();
    target = shown = clamp(t);
    seekTo(shown); paint(shown);
  }

  function play() {
    W.cancelAnimationFrame(raf); raf = 0;
    scrubbing = false;
    var pr = v.play();
    if (pr && pr.catch) pr.catch(function () { setPaused(true); });
    setPaused(false);
    tick();
  }
  function tick() {
    W.cancelAnimationFrame(playRaf);
    (function loop() {
      if (v.paused || scrubbing) return;
      paint(v.currentTime);
      playRaf = W.requestAnimationFrame(loop);
    })();
  }
  playBtn.addEventListener('click', function () { hideHint(); if (v.paused || scrubbing) play(); else holdStill(); });
  v.addEventListener('pause', function () { if (!scrubbing) setPaused(true); });
  v.addEventListener('play', function () { if (!scrubbing) { setPaused(false); tick(); } });

  // wheel: over the window, or anywhere while the page itself has nothing to scroll
  function pageScrolls() { return d.documentElement.scrollHeight > W.innerHeight + 2; }
  W.addEventListener('wheel', function (e) {
    if (!dur || e.ctrlKey || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
    if (pageScrolls() && !win.contains(e.target)) return;
    e.preventDefault();
    var px = e.deltaY * (e.deltaMode === 1 ? 32 : e.deltaMode === 2 ? W.innerHeight : 1);
    nudge(px * dur / span(false));
  }, { passive: false });

  // swipe inside the window
  var ty = null;
  view.addEventListener('touchstart', function (e) { ty = e.touches.length === 1 ? e.touches[0].clientY : null; }, { passive: true });
  view.addEventListener('touchmove', function (e) {
    if (ty === null || !dur) return;
    var y = e.touches[0].clientY, dy = ty - y;
    ty = y;
    e.preventDefault();
    nudge(dy * dur / span(true));
  }, { passive: false });
  view.addEventListener('touchend', function () { ty = null; }, { passive: true });

  // drag the timeline, or the scrollbar inside the window
  function drag(el, at) {
    var on = false;
    el.addEventListener('pointerdown', function (e) {
      if (!dur || e.button > 0) return;
      on = true; el.classList.add('drag');
      try { el.setPointerCapture(e.pointerId); } catch (x) {}
      jump(at(e) * dur); e.preventDefault();
    });
    el.addEventListener('pointermove', function (e) { if (on) jump(at(e) * dur); });
    function end() { on = false; el.classList.remove('drag'); }
    el.addEventListener('pointerup', end);
    el.addEventListener('pointercancel', end);
  }
  drag(tl, function (e) { var r = tl.getBoundingClientRect(); return Math.min(1, Math.max(0, (e.clientX - r.left) / r.width)); });
  drag(sb, function (e) { var r = sb.getBoundingClientRect(); return Math.min(1, Math.max(0, (e.clientY - r.top) / r.height)); });

  chips.forEach(function (c, i) {
    c.addEventListener('click', function () {
      if (!dur || !chs[i]) return;
      if (v.paused || scrubbing) jump(chs[i].t);
      else { v.currentTime = chs[i].t; paint(chs[i].t); }
    });
  });

  // keys: arrows and page keys move, Home and End jump, space plays or pauses
  d.addEventListener('keydown', function (e) {
    if (!dur || e.altKey || e.ctrlKey || e.metaKey) return;
    var tag = (e.target.tagName || '').toLowerCase(), k = e.key;
    var small = Math.max(0.5, dur / 40), page = Math.max(2, dur / 8);
    if (k === ' ' || k === 'k') {
      if (tag === 'button' || tag === 'a') return;
      e.preventDefault();
      if (v.paused || scrubbing) play(); else holdStill();
      return;
    }
    var map = { ArrowDown: small, ArrowRight: small, ArrowUp: -small, ArrowLeft: -small, PageDown: page, PageUp: -page };
    if (k in map) {
      if ((k === 'ArrowLeft' || k === 'ArrowRight') && tag === 'button') return;
      e.preventDefault(); nudge(map[k]);
    } else if (k === 'Home') { e.preventDefault(); jump(0); }
    else if (k === 'End') { e.preventDefault(); jump(dur); }
  });

  function ready() {
    if (dur) return;
    var t = v.duration;
    if (!t || !isFinite(t)) return;
    dur = t;
    chs.forEach(function (c) {
      var i = d.createElement('i');
      i.className = 'xtick'; i.style.left = (Math.min(1, c.t / dur) * 100).toFixed(2) + '%';
      tl.appendChild(i);
    });
    paint(0);
    if (reduce) return;
    play();
    W.setTimeout(hideHint, 6000);
  }
  setPaused(true);
  v.addEventListener('loadedmetadata', ready);
  v.addEventListener('durationchange', ready);
  if (v.readyState >= 1) ready();
})();
