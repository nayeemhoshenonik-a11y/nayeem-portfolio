/* Working samples on sector pages without their own project yet: a gym timetable and a salon booking.
   Nothing is sent anywhere; the green bubble shows the message the owner would get. */
(function () {
  'use strict';
  var box = document.querySelector('[data-try]'), src = document.getElementById('tdata');
  if (!box || !src) return;
  var D = JSON.parse(src.textContent), kind = D.kind;
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function mins(m) { var h = Math.floor(m / 60), r = m % 60; return [h ? h + ' hr' : '', r ? r + ' min' : ''].filter(Boolean).join(' '); }

  var head = el('div', 'try-h');
  head.appendChild(el('b', '', D.title)); head.appendChild(el('span', '', 'Sample'));
  box.appendChild(head);
  var tabs = group('Day'), list = el('div', 'try-list'), times = kind === 'book' ? group('Time') : null;
  var out = el('div', 'try-out'); out.setAttribute('aria-live', 'polite');
  function group(label) { var g = el('div', 'try-tabs'); g.setAttribute('role', 'group'); g.setAttribute('aria-label', label); return g; }
  function chips(g, names, on, pick) {
    g.textContent = '';
    names.forEach(function (t, i) {
      var b = el('button', '', t); b.type = 'button';
      b.setAttribute('aria-pressed', i === on ? 'true' : 'false');
      b.addEventListener('click', function () { pick(i); g.children[i].focus(); });
      g.appendChild(b);
    });
  }
  function row(title, sub, tag, right, on, pick) {
    var b = el('button', 'try-row' + (on ? ' on' : '')); b.type = 'button'; b.setAttribute('aria-pressed', on ? 'true' : 'false');
    var a = el('span', 'l'); a.appendChild(el('b', '', title));
    var s = el('small', '', sub); a.appendChild(s);
    if (tag) s.className = 'tag';
    b.appendChild(a); b.appendChild(el('span', 'r', right));
    b.addEventListener('click', pick);
    return b;
  }
  function message(text) {
    out.textContent = '';
    out.appendChild(el('small', '', 'What lands on your WhatsApp'));
    out.appendChild(el('p', '', text));
  }

  if (kind === 'week') {
    var FULL = { Sat: 'Saturday', Sun: 'Sunday', Mon: 'Monday', Tue: 'Tuesday', Wed: 'Wednesday', Thu: 'Thursday', Fri: 'Friday' };
    var day = 0, women = false, chosen = 0;
    var sw = el('label', 'try-sw'), cb = el('input'); cb.type = 'checkbox';
    sw.appendChild(cb); sw.appendChild(el('span', '', 'Women-only hours'));
    cb.addEventListener('change', function () { women = cb.checked; chosen = -1; draw(); });
    box.appendChild(tabs); box.appendChild(list); box.appendChild(sw); box.appendChild(out);
    var draw = function (focus) {
      chips(tabs, D.days.map(function (x) { return x.d; }), day, function (i) { day = i; chosen = -1; draw(); });
      list.textContent = '';
      D.days[day].c.forEach(function (c, i) {
        if (women && !c[3]) return;
        if (chosen < 0) chosen = i;
        var b = row(c[1], c[2], c[3], c[0], i === chosen, function () { chosen = i; draw(true); });
        list.appendChild(b);
        if (focus && i === chosen) b.focus();
      });
      var k = D.days[day].c[chosen];
      message('Hi, I’d like a free trial: ' + k[1] + ', ' + FULL[D.days[day].d] + ' at ' + k[0] + '.');
    };
    draw();
  } else {
    var picked = D.pick.slice(), d2 = 2, t2 = 2;
    box.appendChild(list); box.appendChild(tabs); box.appendChild(times); box.appendChild(out);
    var draw2 = function (focus) {
      list.textContent = '';
      D.services.forEach(function (s, i) {
        var on = picked.indexOf(i) >= 0;
        var b = row(s[0], mins(s[1]), 0, on ? '✓' : '+', on, function () {
          if (on) picked = picked.filter(function (x) { return x !== i; }); else picked.push(i);
          picked.sort(); draw2(i);
        });
        list.appendChild(b);
        if (focus === i) b.focus();
      });
      chips(tabs, D.days, d2, function (i) { d2 = i; draw2(); });
      chips(times, D.times, t2, function (i) { t2 = i; draw2(); });
      if (!picked.length) { message('Pick a service to see the message.'); return; }
      var total = picked.reduce(function (a, i) { return a + D.services[i][1]; }, 0);
      message('Hi, I’d like to book ' + picked.map(function (i) { return D.services[i][0].toLowerCase(); }).join(' + ') + ', ' +
        (d2 < 2 ? D.days[d2].toLowerCase() : 'on ' + D.days[d2]) + ' at ' + D.times[t2] + '. About ' + mins(total) + '.');
    };
    draw2();
  }
})();
