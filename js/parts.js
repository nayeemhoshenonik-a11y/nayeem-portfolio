/* What I do: the sample shop and its six switches. When the section comes into view the shop is put together job by job;
   after that the switches are yours. The shop really works: with software behind it an order is saved, stock goes down and
   shows up on "Your side"; without it the button has nobody to talk to. */
(function () {
  'use strict';
  var sec = document.getElementById('services'), pw = document.getElementById('ptSite');
  if (!sec || !pw) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches, $ = function (s) { return pw.querySelector(s); };
  var sw = [].slice.call(sec.querySelectorAll('[data-part]')), stock = { 40: 4, 41: 5, 42: 3, 43: 5, 44: 1 }, size = 42, bag = 0, no = 27, auto = 0, busy = false;
  var orders = [['Order 26', 'size 41'], ['Order 25', 'size 44']];
  function set(k, on) {
    pw.classList.toggle(k, on); sw.forEach(function (b) { if (b.getAttribute('data-part') === k) b.setAttribute('aria-checked', on ? 'true' : 'false'); });
    if (k === 'motion') { pw.classList.remove('pop'); if (on) { void pw.offsetWidth; pw.classList.add('pop'); } }
    if (k === 'soft' || k === 'store') say('');
  }
  function say(t) { $('.pw-say').textContent = t; }
  function paint(fresh) {
    var box = $('.pw-size'), st = $('.pw-st'); box.textContent = ''; st.textContent = '';
    Object.keys(stock).forEach(function (s) {
      var b = document.createElement('button'), i = document.createElement('i'); b.type = 'button'; b.textContent = s; b.setAttribute('aria-pressed', +s === size ? 'true' : 'false'); b.disabled = !stock[s] && pw.classList.contains('soft');
      b.addEventListener('click', function () { size = +s; say(''); paint(); box.querySelector('[aria-pressed=true]').focus({ preventScroll: true }); }); box.appendChild(b);
      i.style.setProperty('--n', stock[s]); i.className = !stock[s] ? 'no' : stock[s] < 2 ? 'low' : ''; st.appendChild(i);
    });
    $('.pw-left').textContent = stock[size] ? stock[size] + ' left' : 'Sold out'; $('.pw-bag u').textContent = bag;
    var ul = $('.pw-o'); ul.textContent = '';
    orders.slice(0, 3).forEach(function (o, i) { var li = document.createElement('li'); if (fresh && !i) li.className = 'new'; li.innerHTML = '<span></span><span></span>'; li.firstChild.textContent = o[0]; li.lastChild.textContent = o[1]; ul.appendChild(li); });
  }
  function fly() {
    var a = $('.pw-shoe img').getBoundingClientRect(), b = $('.pw-bag').getBoundingClientRect(), r = pw.getBoundingClientRect();
    if (reduce || !b.width) return;
    var im = $('.pw-shoe img').cloneNode(); im.className = 'pw-fly'; im.alt = ''; im.style.cssText = 'left:' + (a.left - r.left) + 'px;top:' + (a.top - r.top) + 'px;width:' + a.width + 'px;height:auto;margin:0'; pw.appendChild(im);
    im.animate([{ transform: 'none', opacity: .9 }, { transform: 'translate(' + (b.left + b.width / 2 - a.left - a.width / 2) + 'px,' + (b.top + b.height / 2 - a.top - a.height / 2) + 'px) scale(.05) rotate(-40deg)', opacity: 1 }], { duration: 720, easing: 'cubic-bezier(.5,-.2,.6,1)' }).onfinish = function () { im.remove(); };
  }
  $('.pw-add').addEventListener('click', function () {
    hands();
    if (!pw.classList.contains('soft')) { say('Something went wrong. Please try again.'); if (!reduce) $('.pw-add').animate([{ transform: 'translateX(0)' }, { transform: 'translateX(-5px)' }, { transform: 'translateX(5px)' }, { transform: 'translateX(0)' }], { duration: 260 }); return; }
    if (busy) return; if (!stock[size]) { say('Size ' + size + ' is sold out.'); return; }
    busy = true; fly();
    setTimeout(function () { stock[size]--; bag++; orders.unshift(['Order ' + no, 'size ' + size]); say('Order ' + no + ' is saved.'); no++; busy = false; paint(true); }, reduce ? 0 : 640);
  });
  function hands() { clearTimeout(auto); auto = -1; } // you took over
  sw.forEach(function (b) { b.addEventListener('click', function () { if (auto !== -1) { hands(); } var k = b.getAttribute('data-part'); set(k, !pw.classList.contains(k)); paint(); }); });
  paint();

  // the shoe turns towards the pointer
  sec.addEventListener('pointermove', function (e) {
    if (e.pointerType === 'touch' || reduce) return;
    var r = pw.getBoundingClientRect(), x = Math.max(-1, Math.min(1, (e.clientX - r.left) / r.width * 2 - 1)), y = Math.max(-1, Math.min(1, (e.clientY - r.top) / r.height * 2 - 1)), s = pw.style;
    s.setProperty('--ry', (x * 16).toFixed(1) + 'deg'); s.setProperty('--rx', (-y * 11).toFixed(1) + 'deg'); s.setProperty('--sx', (50 + x * 50).toFixed(0) + '%'); s.setProperty('--sy', (30 + y * 45).toFixed(0) + '%');
  });

  // put together, one job at a time
  if (reduce || !window.IntersectionObserver) return;
  var order = ['design', 'motion', 'store', 'soft', 'tools', 'care'];
  order.forEach(function (k) { set(k, false); });
  function next(i) { if (auto === -1 || i >= order.length) return; set(order[i], true); auto = setTimeout(function () { next(i + 1); }, 950); }
  var io = new IntersectionObserver(function (es) { if (!es[0].isIntersecting) return; io.disconnect(); if (auto !== -1) auto = setTimeout(function () { next(0); }, 1100); }, { threshold: .45 });
  io.observe(pw);
})();
