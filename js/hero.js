/* Home page first screen: it builds itself on arrival, layer by layer. Only touches .hx elements. */
(function () {
  'use strict';
  var d = document, root = d.documentElement, W = window;
  var hero = d.querySelector('.hx');
  if (!hero) return;
  function $(s, c) { return (c || d).querySelector(s); }
  function $$(s, c) { return [].slice.call((c || d).querySelectorAll(s)); }
  var reduce = W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var COLORS = ['#FF5A3C', '#3B5BFF', '#7C5CFF', '#1FA971', '#F59E0B', '#EC4899'];
  var ROLES = ['design', '3D', 'motion', 'code', 'Shopify', 'Laravel'];
  var CURSOR = '<svg class="hx-cu" viewBox="0 0 18 18" aria-hidden="true"><path d="M2.2 1.6 15.6 8.1 9.3 9.7 6.7 15.9z"/></svg>';
  function store(k, v) { try { if (v === undefined) return sessionStorage.getItem(k); sessionStorage.setItem(k, v); } catch (e) { return null; } }

  /* status pill */
  var st = $('.hx-status'), stTxt = st && $('.hx-st', st), stBar = st && $('.hx-bar i', st), stTimer;
  function status(text, p, ok) {
    if (!st) return;
    clearTimeout(stTimer);
    stTxt.textContent = text;
    stBar.style.width = Math.round(Math.min(1, p) * 100) + '%';
    st.classList.toggle('ok', !!ok);
    st.classList.add('show');
  }
  function statusHide(ms) { clearTimeout(stTimer); stTimer = setTimeout(function () { if (st) st.classList.remove('show'); }, ms || 0); }
  // the pill belongs to the first screen: once you scroll on, it steps out of the way
  function away() { root.classList.toggle('hx-away', W.scrollY > W.innerHeight * 0.6); }
  W.addEventListener('scroll', away, { passive: true });
  away();

  /* local time in Bangladesh */
  var fmt = null;
  try { fmt = new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Dhaka', hour: '2-digit', minute: '2-digit' }); } catch (e) {}
  function tick() { if (fmt) $$('[data-clock]', hero).forEach(function (el) { el.textContent = fmt.format(new Date()); }); }
  tick();
  setInterval(tick, 15000);

  /* the build */
  var replay = $('.hx-replay', hero), run = null;
  var STEPS = [['.hx-nav .hx-brand', 950], ['.hx-nav .hx-menu', 1080], ['.hx-nav .hx-talk', 1200], ['.hx-name', 1400],
    ['.hx-me', 2150], ['.hx-hi', 2650], ['.hx h1', 2800], ['.hx-lede', 3100], ['.hx-btns', 3300], ['.hx-open', 3500],
    ['.hx-stats li', 3600, 110], ['.hx-chip', 3900, 140]];
  function visible(el) { var r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; }

  function build() {
    if (run) finish(true);
    root.classList.add('hx-building');
    $$('.hx-ly', hero).forEach(function (el) { el.classList.remove('on'); });
    if (replay) replay.hidden = true;

    // where every layer will land (measured without the build offsets)
    root.classList.add('hx-measure');
    var hr = hero.getBoundingClientRect(), items = [];
    STEPS.forEach(function (s) {
      $$(s[0], hero).forEach(function (el, i) {
        if (!visible(el)) return;
        var r = el.getBoundingClientRect();
        items.push({ el: el, at: s[1] + (s[2] || 0) * i, x: r.left - hr.left, y: r.top - hr.top, w: r.width, h: r.height,
          name: el.getAttribute('data-l') || 'Layer', weight: 1 + el.querySelectorAll('*').length });
      });
    });
    root.classList.remove('hx-measure');

    var total = hero.querySelectorAll('*').length;
    var weight = items.reduce(function (a, it) { return a + it.weight; }, 0), doneW = 0;
    var ov = d.createElement('div');
    ov.className = 'hx-build';
    ov.setAttribute('aria-hidden', 'true');
    hero.appendChild(ov);
    var timers = [];
    run = { ov: ov, timers: timers, items: items, total: total, t0: performance.now() };
    function at(ms, fn) { timers.push(setTimeout(fn, ms)); }

    // six cursors, every one of them is me
    var W0 = hero.clientWidth, H0 = Math.min(hero.clientHeight, W.innerHeight);
    var curs = COLORS.map(function (c, i) {
      var el = d.createElement('div');
      el.className = 'hx-cur';
      el.style.setProperty('--c', c);
      el.innerHTML = CURSOR + '<span>Nayeem · ' + ROLES[i] + '</span>';
      var edge = [[-60, H0 * 0.3], [W0 + 20, H0 * 0.2], [W0 * 0.3, -40], [W0 * 0.8, H0 + 20], [-60, H0 * 0.8], [W0 + 20, H0 * 0.7]][i];
      el.style.transform = 'translate3d(' + edge[0] + 'px,' + edge[1] + 'px,0)';
      ov.appendChild(el);
      return el;
    });
    function move(el, x, y) { el.style.transform = 'translate3d(' + Math.round(x) + 'px,' + Math.round(y) + 'px,0)'; }

    status('Nayeem is joining…', 0);
    at(120, function () {
      curs.forEach(function (el, i) {
        var a = i / curs.length * Math.PI * 2;
        move(el, W0 * 0.5 + Math.cos(a) * W0 * 0.12, H0 * 0.42 + Math.sin(a) * H0 * 0.12);
      });
    });
    at(600, function () { status('1 person · 6 cursors · 0/' + total + ' layers', 0.02); });

    // layout guides along the layer edges
    at(760, function () {
      var xs = [], ys = [], k = 0;
      function add(list, v) { if (v > 2 && list.every(function (u) { return Math.abs(u - v) > 8; })) list.push(v); }
      items.forEach(function (it) { add(xs, it.x); add(xs, it.x + it.w); add(ys, it.y); add(ys, it.y + it.h); });
      function guide(kind, v) {
        var g = d.createElement('i');
        g.className = 'hx-gl ' + kind;
        g.style.setProperty('--c', COLORS[k++ % COLORS.length]);
        g.style[kind === 'v' ? 'left' : 'top'] = Math.round(v) + 'px';
        g.style.transitionDelay = (Math.random() * 0.45).toFixed(2) + 's';
        ov.appendChild(g);
      }
      xs.slice(0, 16).forEach(function (x) { guide('v', x); });
      ys.slice(0, 14).forEach(function (y) { guide('h', y); });
      requestAnimationFrame(function () { requestAnimationFrame(function () { ov.classList.add('g'); }); });
    });

    // each layer: a cursor grabs it, its frame appears, the layer drops in
    items.forEach(function (it, n) {
      var c = COLORS[n % COLORS.length], cur = curs[n % curs.length], bx;
      at(it.at - 420, function () {
        move(cur, it.x + Math.min(it.w * 0.32, 90), it.y + Math.min(it.h * 0.42, 60));
        bx = d.createElement('div');
        bx.className = 'hx-bx' + (it.el.classList.contains('hx-me') ? ' ck' : '');
        bx.style.cssText = 'left:' + it.x + 'px;top:' + it.y + 'px;width:' + it.w + 'px;height:' + it.h + 'px;--c:' + c;
        bx.innerHTML = '<b>' + it.name + ' · ' + Math.round(it.w) + '×' + Math.round(it.h) + '</b>';
        ov.appendChild(bx);
      });
      at(it.at - 300, function () { bx.classList.add('on'); });
      at(it.at, function () {
        it.el.classList.add('on');
        doneW += it.weight;
        status('Nayeem is building · ' + Math.round(total * doneW / weight) + '/' + total + ' layers', doneW / weight);
        at(500, function () { bx.classList.add('set'); });
      });
    });
    var end = items.reduce(function (a, it) { return Math.max(a, it.at); }, 0) + 650;
    at(end, function () { finish(false); });
  }

  function finish(skipped) {
    if (!run) return;
    var r = run;
    run = null;
    r.timers.forEach(clearTimeout);
    r.items.forEach(function (it) { it.el.classList.add('on'); });
    var secs = ((performance.now() - r.t0) / 1000).toFixed(1);
    status(skipped ? 'Built solo · ' + r.total + ' layers' : 'Built solo in ' + secs + 's · ' + r.total + ' layers', 1, true);
    statusHide(skipped ? 1800 : 4200);
    r.ov.classList.add('out');
    setTimeout(function () {
      if (r.ov.parentNode) r.ov.parentNode.removeChild(r.ov);
      root.classList.remove('hx-building');
    }, skipped ? 50 : 700);
    store('nh-built', '1');
    if (replay) replay.hidden = false;
  }

  // a tap, Escape or Enter skips straight to the finished page
  function skip(e) {
    if (!run) return;
    if (e.type === 'keydown' && e.key !== 'Escape' && e.key !== 'Enter' && e.key !== ' ') return;
    finish(true);
  }
  d.addEventListener('pointerdown', skip);
  d.addEventListener('keydown', skip);

  if (replay) replay.addEventListener('click', function (e) {
    e.stopPropagation();
    W.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
    setTimeout(build, W.scrollY > 10 ? 450 : 30);
  });

  if (root.classList.contains('hx-building')) {
    var started = false;
    var go = function () { if (!started) { started = true; build(); } };
    if (d.fonts && d.fonts.ready) d.fonts.ready.then(go);
    setTimeout(go, 1200);
  } else if (replay && !reduce) {
    replay.hidden = false;
  }
})();
