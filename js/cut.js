/* The loupe on the light table: it slides from the first frame to today, then follows your pointer.
   Under its glass is a second copy of the film, drawn larger. */
(function () {
  'use strict';
  var t = document.querySelector('.ct-table');
  if (!t) return;
  var track = t.querySelector('.ct-track'), film = t.querySelector('.ct-film'), lens = t.querySelector('.ct-loupe'), glass = t.querySelector('.ct-glass');
  var notes = [].slice.call(t.querySelectorAll('.ct-notes li')), Z = 1.55;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var big = film.cloneNode(true); glass.insertBefore(big, glass.firstChild);
  var fx = 0, fy = 0, fw = 0, fh = 0, x = -1, goal = 0, y = 0, raf = 0, phone = false, intro = false, done = false;
  function centre(i) { var c = film.children[i]; return fx + c.offsetLeft + c.offsetWidth / 2; }
  function size() {
    phone = matchMedia('(max-width: 820px)').matches;
    Z = phone ? 1.22 : 1.55;
    fx = track.offsetLeft + film.offsetLeft; fy = track.offsetTop + film.offsetTop; fw = film.offsetWidth; fh = film.offsetHeight; y = fy + fh / 2;
    big.style.width = fw + 'px'; big.style.boxSizing = 'border-box';
    if (x < 0 || !done) { x = centre(0); goal = x; }
    if (done) goal = phone ? goal : centre(3);
    draw();
  }
  function draw() {
    var p = phone ? t.clientWidth / 2 : x, on = phone ? p + track.scrollLeft : x, r = glass.offsetWidth / 2;
    lens.style.transform = 'translate3d(' + p.toFixed(1) + 'px,' + y.toFixed(1) + 'px,0)';
    big.style.transform = 'translate3d(' + (r - (on - fx) * Z).toFixed(1) + 'px,' + (r - fh / 2 * Z).toFixed(1) + 'px,0) scale(' + Z + ')';
    var best = 0, bd = 1e9;
    notes.forEach(function (n, i) { var d = Math.abs(centre(i) - on); if (d < bd) { bd = d; best = i; } });
    notes.forEach(function (n, i) { n.classList.toggle('on', i === best); });
  }
  function run() {
    raf = 0;
    var d = goal - x;
    x += intro ? Math.sign(d) * Math.min(Math.abs(d), Math.max(0.6, Math.min(Math.abs(d) * 0.045, fw * 0.0065))) : d * 0.14;
    if (Math.abs(goal - x) < 0.4) { x = goal; intro = false; }
    draw();
    if (x !== goal) raf = requestAnimationFrame(run);
  }
  function go(g) { goal = Math.max(centre(0), Math.min(centre(3), g)); if (!raf) raf = requestAnimationFrame(run); }
  t.addEventListener('pointermove', function (e) { if (phone || e.pointerType === 'touch') return; done = true; intro = false; go(e.clientX - t.getBoundingClientRect().left); });
  track.addEventListener('scroll', function () { if (phone) draw(); }, { passive: true });
  window.addEventListener('resize', size);
  window.addEventListener('load', size);
  size();
  if (!window.IntersectionObserver) return;
  var o = new IntersectionObserver(function (es) {
    if (!es[0].isIntersecting) return;
    o.disconnect(); size(); done = true;
    if (phone) { if (!reduce) setTimeout(function () { track.scrollTo({ left: track.scrollWidth, behavior: 'smooth' }); }, 900); else track.scrollLeft = track.scrollWidth; return; }
    if (reduce) { x = goal = centre(3); draw(); } else { intro = true; setTimeout(function () { if (intro) go(centre(3)); }, 700); }
  }, { threshold: 0.5 });
  o.observe(t);
})();
