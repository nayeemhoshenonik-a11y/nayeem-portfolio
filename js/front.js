/* The first screen: the cinema front at dusk. Four renders of the same street, one per group of lamps, are added up
   on a canvas, so the lobby, the marquee and each letter of the name can be switched on in turn. */
(function () {
  'use strict';
  var d = document, W = window, hx = d.querySelector('.fr');
  if (!hx) return;
  var $ = function (s) { return hx.querySelector(s); };
  var reduce = W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var cv = $('.fr-cv'), still = $('.fr-still'), set = $('.fr-set'), me = $('.fr-me');
  var seen = false;
  try { seen = !!sessionStorage.getItem('nh-open'); sessionStorage.setItem('nh-open', '1'); } catch (e) {}
  var quick = seen || reduce;

  function ready() { hx.classList.add('on'); }
  function plain() { // no WebGL: the finished picture, lights on
    still.src = still.getAttribute('data-lit');
    if (cv) cv.style.display = 'none';
    hx.style.setProperty('--lit', 1);
    ready();
  }
  var gl = cv && cv.getContext('webgl', { antialias: false, alpha: false });
  if (!gl) { plain(); return; }
  var FS = [
    'precision highp float;uniform sampler2D A,S,M,P,B;uniform vec2 R;uniform float T,m,p;uniform vec3 c;uniform float L[6];',
    'float h(vec2 q){return fract(sin(dot(q,vec2(12.9898,78.233)))*43758.5453);}',
    'vec3 g(sampler2D t,vec2 u){vec3 q=texture2D(t,u).rgb;return q*q*(.7*q+.3);}', // close to sRGB decoding, cheap
    'void main(){vec2 u=gl_FragCoord.xy/R;u.y=1.-u.y;',
    // the wet road moves a little
    ' vec2 r=u;float w=smoothstep(.80,.86,u.y);r.x+=w*(.0011*sin(u.y*260.+T*1.4)+.0007*sin(u.y*610.-T*2.1+u.x*30.));',
    ' float n=u.x<.283?L[0]:u.x<.3451?L[1]:u.x<.4094?L[2]:u.x<.4674?L[3]:u.x<.5269?L[4]:L[5];',
    ' float all=(L[0]+L[1]+L[2]+L[3]+L[4]+L[5])/6.;n=mix(n,all,smoothstep(.33,.42,u.y));',
    ' vec3 o=g(A,r)*mix(1.25,1.,max(m,all))+g(S,r)*n+g(M,r)*m+g(P,r)*p;',
    // the bulbs around the marquee run after each other: every third one is dimmed in turn
    ' vec3 b=texture2D(B,r).rgb;o*=1.-clamp(dot(b,c)*1.8,0.,1.)*m*vec3(.38,.62,.80);',
    ' o=o/(1.+.25*o);o=pow(o,vec3(1./2.2));o+=(h(gl_FragCoord.xy+fract(T)*61.)-.5)*.012;gl_FragColor=vec4(o,1.);}'
  ].join('\n');
  function sh(t, s) { var o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) { if (W.console) console.warn(gl.getShaderInfoLog(o)); return null; } return o; }
  var a = sh(gl.VERTEX_SHADER, 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}'), f = sh(gl.FRAGMENT_SHADER, FS), pr = gl.createProgram();
  if (!a || !f) { plain(); return; }
  gl.attachShader(pr, a); gl.attachShader(pr, f); gl.linkProgram(pr);
  if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) { plain(); return; }
  gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(gl.getAttribLocation(pr, 'p')); gl.vertexAttribPointer(gl.getAttribLocation(pr, 'p'), 2, gl.FLOAT, false, 0, 0);
  var U = {}; ['R', 'T', 'm', 'p', 'c', 'L', 'A', 'S', 'M', 'P', 'B'].forEach(function (k) { U[k] = gl.getUniformLocation(pr, k); });

  var t0 = 0, left = 5, vis = true, last = 0, L = new Float32Array(6);
  ['amb', 'sign', 'marq', 'post', 'bulb'].forEach(function (n, i) {
    var im = new Image();
    im.onload = function () {
      gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, im);
      [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]].forEach(function (q) { gl.texParameteri(gl.TEXTURE_2D, q[0], q[1]); });
      gl.uniform1i(U['ASMPB'.charAt(i)], i);
      if (!--left) { t0 = performance.now(); requestAnimationFrame(loop); }
    };
    im.onerror = plain;
    im.src = set.getAttribute('data-src') + n + '.webp';
  });
  cv.addEventListener('webglcontextlost', function (e) { e.preventDefault(); left = 9; plain(); });

  // a tube warming up: a few false starts, then it holds
  function strike(t, seed) {
    if (t <= 0) return 0;
    if (t > 0.75) return 1;
    var k = Math.sin(t * 61 + seed * 7) + Math.sin(t * 23 + seed * 3);
    return Math.min(1, (k > 0.35 - t ? 1 : 0.06) * (0.35 + t));
  }
  var on = false, tx = 0, ty = 0, mx = 0, my = 0;
  W.addEventListener('pointermove', function (e) { tx = e.clientX / W.innerWidth * 2 - 1; ty = e.clientY / W.innerHeight * 2 - 1; }, { passive: true });
  function loop(now) {
    if (left) return;
    requestAnimationFrame(loop);
    if (!vis || d.hidden || now - last < 31) return;
    last = now;
    var t = quick ? 99 : (now - t0) / 1000, sec = now / 1000;
    var p = Math.min(1, Math.max(0, (t - 0.25) / 0.9)), m = strike(t - 0.85, 1);
    for (var i = 0; i < 6; i++) L[i] = strike(t - 1.35 - i * 0.2, i + 2);
    if (!reduce && t > 8) { var q = (sec + 3) % 13; if (q < 0.5) L[2] = strike(q * 1.4, 4); } // the y is an old tube
    if (!on && t > (quick ? 0 : 0.1)) { on = true; still.classList.add('off'); cv.classList.add('on'); }
    if (t > 2.3) ready();
    hx.style.setProperty('--lit', (0.25 * p + 0.35 * m + 0.4 * (L[0] + L[3] + L[5]) / 3).toFixed(3));
    if (!reduce) {
      mx += (tx - mx) * 0.07; my += (ty - my) * 0.07;
      set.style.transform = 'translate3d(' + (-mx * 7).toFixed(2) + 'px,' + (-my * 3).toFixed(2) + 'px,0)';
      me.style.transform = 'translate3d(' + (mx * 10).toFixed(2) + 'px,' + (my * 3).toFixed(2) + 'px,0)';
    }
    var dpr = Math.min(W.devicePixelRatio || 1, 1.5), w = Math.min(2200, Math.round(cv.clientWidth * dpr)), h = Math.round(w * cv.clientHeight / Math.max(1, cv.clientWidth));
    if (!w || !h) return;
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    gl.viewport(0, 0, w, h);
    gl.uniform2f(U.R, w, h); gl.uniform1f(U.T, reduce ? 2 : sec % 600); gl.uniform1f(U.m, m); gl.uniform1f(U.p, p); gl.uniform1fv(U.L, L);
    var c = [0, 1, 2].map(function (k) { return reduce ? 0 : Math.pow(Math.max(0, Math.cos((sec * 0.95 - k / 3) * 6.2832)), 2); });
    gl.uniform3f(U.c, c[0], c[1], c[2]);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  }
  if (W.IntersectionObserver) new IntersectionObserver(function (es) { vis = es[0].isIntersecting; }).observe(hx);
})();
