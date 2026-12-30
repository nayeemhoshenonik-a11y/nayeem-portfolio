/* The first screen: 26 real sites on the outside of a barrel, two rows above the headline and two below.
   One picture sheet holds the stills (assets/wall, made by tools/wall.py); six of them play as films.
   Data: #wlData, written by tools/build.py. Drag to push the rows; point at a site for its name, click to open it. */
(function () {
  'use strict';
  var st = document.getElementById('top'), cv = st && st.querySelector('canvas');
  if (!cv) return;
  var N = JSON.parse(document.getElementById('wlData').textContent), tip = st.querySelector('.wl-i');
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var gl = !reduce && cv.getContext('webgl', { antialias: true, alpha: true, premultipliedAlpha: true });
  if (!gl) return; // the still picture stays
  var COLS = 4, ROWS = 7, small = matchMedia('(max-width:760px)').matches, tall = matchMedia('(max-width:760px),(max-aspect-ratio:1/1)');
  var VS = 'attribute vec2 p;uniform vec4 q;uniform vec4 cam;uniform vec3 sz;uniform float hov;varying vec2 u;varying float sh;varying float fr;' +
    'void main(){u=p;float R=cam.x,D=cam.y,a=q.x+(p.x-.5)*sz.x,r=R+hov*.09;vec3 P=vec3(r*sin(a),q.y+(.5-p.y)*sz.y,-D+r*cos(a));fr=cos(a)-R/D;sh=cos(a);' +
    'float f=cam.z,z=-P.z;gl_Position=vec4(P.x*f/cam.w,P.y*f,(z-1.)*.5,z);}';
  var FS = 'precision highp float;varying vec2 u;varying float sh;varying float fr;uniform sampler2D t;uniform vec4 uv;uniform float asp,px;' +
    'void main(){if(fr<0.)discard;vec2 s=vec2(asp,1.),d=abs((u-.5)*s)-(s*.5-.055);float e=length(max(d,0.))+min(max(d.x,d.y),0.)-.055,al=1.-smoothstep(-px,px*.2,e);' +
    'vec3 c=texture2D(t,uv.xy+u*uv.zw).rgb;float k=smoothstep(.0,.62,fr/.55);c=mix(vec3(.80,.84,.89),c,.68+.32*k);c*=.86+.14*smoothstep(.55,1.,sh);gl_FragColor=vec4(c*al,al);}';
  function mk(t, s) { var o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; }
  var pr = gl.createProgram(); gl.attachShader(pr, mk(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, mk(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
  if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return;
  gl.useProgram(pr);
  var U = {}; ['q', 'cam', 'sz', 'hov', 'uv', 'asp', 'px'].forEach(function (k) { U[k] = gl.getUniformLocation(pr, k); });
  var v = [], G = 24; for (var i = 0; i < G; i++) { var a0 = i / G, b0 = (i + 1) / G; v.push(a0, 0, b0, 0, a0, 1, a0, 1, b0, 0, b0, 1); }
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(v), gl.STATIC_DRAW);
  var pl = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(pl); gl.vertexAttribPointer(pl, 2, gl.FLOAT, false, 0, 0);
  gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
  var an = gl.getExtension('EXT_texture_filter_anisotropic');
  function tex() { var t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR]].forEach(function (x) { gl.texParameteri(gl.TEXTURE_2D, x[0], x[1]); }); return t; }

  var atlas = null, films = {}, W, H, dpr, R, D, F = 2, rows = [], off = 0, vel = 0, mx = -1, my = -1, dr = null, moved = 0, hv = null, vis = true, t0 = 0, last = 0, lift = {};
  var im = new Image();
  im.onload = function () {
    var w = small ? 1024 : 2048, c = document.createElement('canvas'), x = c.getContext('2d'); c.width = c.height = w; x.imageSmoothingQuality = 'high'; x.drawImage(im, 0, 0, w, w);
    var t = tex(); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, c); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    if (an) gl.texParameterf(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, 8);
    atlas = t; t0 = performance.now(); st.classList.add('on');
    if (!(navigator.connection && navigator.connection.saveData)) setTimeout(loadFilms, 1600);
  };
  im.src = 'assets/wall/' + (small ? 'wall-s' : 'wall') + '.webp';
  function loadFilms() {
    var list = N.map(function (p, k) { return p.f ? k : -1; }).filter(function (k) { return k >= 0; }).slice(0, small ? 3 : 6);
    function next() { // one after another, so they never fight over the connection
      if (!list.length) return;
      if (!vis) { setTimeout(next, 800); return; }
      var k = list.shift(), e = document.createElement('video');
      e.muted = true; e.loop = true; e.playsInline = true; e.setAttribute('playsinline', ''); e.preload = 'auto'; e.src = N[k].f;
      e.style.cssText = 'position:absolute;width:2px;height:2px;opacity:0;pointer-events:none'; e.setAttribute('aria-hidden', 'true'); e.tabIndex = -1; st.appendChild(e);
      e.addEventListener('canplaythrough', next, { once: true });
      films[k] = { e: e, t: tex(), ok: false }; play(e, true);
    }
    next();
  }
  function play(e, on) { if (on) { var p = e.play(); if (p && p.catch) p.catch(function () {}); } else e.pause(); }

  function size() {
    dpr = Math.min(window.devicePixelRatio || 1, 1.75); W = st.clientWidth; H = st.clientHeight; cv.width = W * dpr; cv.height = H * dpr; gl.viewport(0, 0, cv.width, cv.height);
    var ph = tall.matches, asp = W / H, hh = ph ? .17 : .31, gap = ph ? .018 : .026, open = ph ? .34 : .43, n = ph ? 26 : asp > 2.3 ? 52 : 39, sa = Math.PI * 2 / n;
    if (ph && asp > .62) { hh = .2; }
    R = (hh * 1.6 + gap) / sa; D = R + 1; rows = [];
    for (var s = -1; s <= 1; s += 2) for (var k = 0; k < 2; k++) rows.push({ y: s * (open / 2 + hh / 2 + k * (hh + gap)), dir: (k % 2 ? -1 : 1) * (s > 0 ? 1 : -1), n: n, sa: sa, hh: hh, wA: sa - gap / R, ph: (k * .5 + (s > 0 ? .25 : 0)) * sa, seed: (s > 0 ? 13 : 0) + k * 7 });
  }
  function ang(r, i) { return i * r.sa + r.ph + off * r.dir; }
  function idx(r, i) { return ((i * 5 + r.seed) % 26 + 26) % 26; }
  function wrap(a) { return Math.atan2(Math.sin(a), Math.cos(a)); }
  function hit(x, y) { // which site is under this point: a ray against the barrel
    var cx = (x / W * 2 - 1) * W / H / F, cy = -(y / H * 2 - 1) / F, a = cx * cx + 1, b = -2 * D, q = b * b - 4 * a * (D * D - R * R);
    if (q < 0) return null;
    var z = (-b - Math.sqrt(q)) / (2 * a), A = Math.atan2(cx * z, D - z), Y = cy * z;
    for (var j = 0; j < rows.length; j++) { var r = rows[j]; if (Math.abs(Y - r.y) > r.hh / 2) continue; for (var i = 0; i < r.n; i++) if (Math.abs(wrap(ang(r, i) - A)) < r.wA / 2) return { r: r, i: i, p: idx(r, i) }; }
    return null;
  }
  function tick(t) {
    requestAnimationFrame(tick);
    if (!vis || !atlas) return;
    var dt = Math.min(50, t - last || 16); last = t;
    if (!dr) { vel *= Math.pow(.95, dt / 16); off += vel + (hv ? .00018 : .0009) * dt / 16; }
    for (var k in films) { var q = films[k]; if (q.e.readyState >= 2 && !q.e.paused) { gl.bindTexture(gl.TEXTURE_2D, q.t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, q.e); q.ok = true; } }
    gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    hv = mx < 0 || dr ? null : hit(mx, my);
    var es = 1 - Math.pow(1 - Math.min(1, (t - t0) / 1500), 3), lim = Math.acos(R / D) + .12;
    gl.uniform4f(U.cam, R, D, F, W / H);
    rows.forEach(function (r, j) {
      var asp = r.wA * R / r.hh; gl.uniform3f(U.sz, r.wA, r.hh, 1); gl.uniform1f(U.asp, asp); gl.uniform1f(U.px, 1.6 / (r.hh * F * H * dpr / 2));
      for (var i = 0; i < r.n; i++) {
        var a = wrap(ang(r, i)); if (Math.abs(a) > lim + r.wA / 2) continue;
        var p = idx(r, i), id = j * 100 + i, h = lift[id] || 0; h += ((hv && hv.r === r && hv.i === i ? 1 : 0) - h) * .14; lift[id] = h;
        var fl = films[p] && films[p].ok, z = .012; gl.bindTexture(gl.TEXTURE_2D, fl ? films[p].t : atlas);
        if (fl) gl.uniform4f(U.uv, z, z, 1 - 2 * z, 1 - 2 * z); else gl.uniform4f(U.uv, (p % COLS + z) / COLS, ((p / COLS | 0) + z) / ROWS, (1 - 2 * z) / COLS, (1 - 2 * z) / ROWS);
        gl.uniform4f(U.q, a + (1 - es) * r.dir * .5, r.y * (1 + (1 - es) * .5), 0, 0); gl.uniform1f(U.hov, h); gl.drawArrays(gl.TRIANGLES, 0, v.length / 2);
      }
    });
    if (hv) { var n = N[hv.p]; if (tip.__p !== hv.p) { tip.__p = hv.p; tip.innerHTML = '<b></b>'; tip.firstChild.textContent = n.n; tip.appendChild(document.createTextNode(n.c)); } tip.style.opacity = 1; tip.style.transform = 'translate(' + Math.min(W - tip.offsetWidth - 12, mx + 16) + 'px,' + Math.min(H - 70, my + 18) + 'px)'; st.style.cursor = 'pointer'; }
    else { tip.style.opacity = 0; st.style.cursor = ''; }
  }
  st.addEventListener('pointermove', function (e) {
    var b = st.getBoundingClientRect();
    if (e.pointerType !== 'touch') { var over = e.target.closest('a,button'); mx = over ? -1 : e.clientX - b.left; my = e.clientY - b.top; }
    if (dr) { var d = (e.clientX - dr.x) / W * 1.5 * dr.s; moved += Math.abs(e.clientX - dr.x); off += d; vel = d; dr.x = e.clientX; }
  });
  st.addEventListener('pointerdown', function (e) {
    if (e.target.closest('a,button') || e.button) return;
    var y = -((e.clientY - st.getBoundingClientRect().top) / H * 2 - 1) / F, r = rows.reduce(function (a, b) { return Math.abs(b.y - y) < Math.abs(a.y - y) ? b : a; });
    dr = { x: e.clientX, s: r.dir }; moved = 0; st.classList.add('d');
    if (e.pointerType !== 'touch') st.setPointerCapture(e.pointerId);
  });
  function up() { dr = null; st.classList.remove('d'); }
  window.addEventListener('pointerup', up); window.addEventListener('pointercancel', up);
  st.addEventListener('pointerleave', function () { mx = -1; });
  st.addEventListener('click', function (e) { if (e.target.closest('a,button') || moved > 8) return; var b = st.getBoundingClientRect(), h = hit(e.clientX - b.left, e.clientY - b.top); if (h) location.href = 'work/' + N[h.p].s + '/'; });
  cv.addEventListener('webglcontextlost', function (e) { e.preventDefault(); atlas = null; st.classList.remove('on'); });
  if (window.IntersectionObserver) new IntersectionObserver(function (es) { vis = es[0].isIntersecting; for (var k in films) play(films[k].e, vis); }).observe(st);
  window.addEventListener('resize', size); size(); requestAnimationFrame(tick);
})();
