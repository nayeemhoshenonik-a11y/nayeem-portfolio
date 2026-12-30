/* The cinema hall in "Work that speaks" (used by js/main.js).
   Two renders of the same room are mixed live: one with the house lights on, one lit only by the screen.
   The second is tinted with the colours of the film that is playing, so the film lights the seats and the curtains.
   The canvas lies over the film and leaves a hole where the screen is, so the curtain can really close in front of it. */
window.makeHall = function (cv, dir, onReady) {
  'use strict';
  var gl = cv.getContext('webgl', { alpha: true, premultipliedAlpha: true, antialias: false });
  if (!gl) return null;
  var FS = [
    'precision highp float;',
    'uniform sampler2D A,L,M,V,D;uniform vec2 R;uniform float O,T,B,E;uniform vec3 C0,C1,C2;',
    'const vec4 S=vec4(.22,.10387,.78,.59683);const vec4 K=vec4(.10375,.01937,.90125,.66725);const float AR=1.40845;',
    'float hash(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}',
    'float mote(vec2 p,float s,float v){vec2 q=p*s;q.y+=T*v;q.x+=sin(T*.13+q.y*.7)*.25;vec2 i=floor(q),f=fract(q)-.5;float h=hash(i);vec2 o=(vec2(hash(i+7.1),hash(i+13.7))-.5)*.7;',
    ' return step(.6,h)*smoothstep(.035+.05*fract(h*9.),.0,length(f-o))*(.45+.55*sin(T*(.4+h)+h*40.));}',
    'void main(){',
    ' vec2 u=gl_FragCoord.xy/R;u.y=1.-u.y;',
    ' vec3 a=pow(texture2D(A,u).rgb,vec3(2.2)),l=pow(texture2D(L,u).rgb,vec3(2.2)),w=texture2D(M,u).rgb;',
    ' vec3 cl=w.r*C0+w.g*C1+w.b*C2;',
    ' vec3 c=a*B+l*cl*E;',
    // light spilling off the screen into the air around it
    ' vec2 q=vec2(u.x*AR,u.y),lo=vec2(S.x*AR,S.y),hi=vec2(S.z*AR,S.w);vec2 dd=max(max(lo-q,q-hi),0.);float d=length(dd);',
    ' float sx=clamp((u.x-S.x)/(S.z-S.x),0.,1.);vec3 near=mix(mix(C0,C1,smoothstep(.1,.5,sx)),C2,smoothstep(.5,.9,sx));',
    ' c+=near*E*(.055*exp(-d*22.)+.020*exp(-d*5.));',
    // the hole for the film
    ' vec2 px=1.2/R;float sc=smoothstep(S.x-px.x,S.x+px.x,u.x)*smoothstep(S.z+px.x,S.z-px.x,u.x)*smoothstep(S.y-px.y,S.y+px.y,u.y)*smoothstep(S.w+px.y,S.w-px.y,u.y);',
    ' float al=1.-sc;c*=al;',
    // the curtain: each half gathers towards its own side, the hem trailing a little behind
    ' if(O<.999){',
    '  float k=mix(1.,.10,O)+.13*sin(3.14159*O)*(u.y-.36);bool lf=u.x<.5;',
    '  float hw=lf?.5-K.x:K.z-.5,s=(lf?u.x-K.x:K.z-u.x)/(hw*k);',
    '  s+=.006*sin(u.y*9.+T*1.3+s*20.)*(1.-abs(2.*O-1.)*.7);',
    '  vec2 t=vec2(lf?s*hw/(K.z-K.x):1.-s*hw/(K.z-K.x),(u.y-K.y)/(K.w-K.y));',
    '  if(s>0.&&s<1.&&t.y>0.&&t.y<1.){',
    '   vec4 e=texture2D(D,t);float v=u.y<.0845?texture2D(V,vec2(u.x,u.y/.0845)).r:0.;',
    '   float m=e.a*(1.-smoothstep(.35,.65,v))*(1.-smoothstep(.78,1.,O));',
    '   vec3 f=pow(e.rgb,vec3(2.0))*1.55;',
    '   vec2 sp=vec2((u.x-.5)*AR/.46,(u.y-.36)/.27);float r=length(sp);',
    '   f*=.62+1.9*smoothstep(1.15,.35,r)*(1.-O*.8);',
    '   f+=pow(e.rgb,vec3(1.6))*near*E*.9*smoothstep(.72,1.,s)*step(.02,O);',
    '   f*=1.-.35*smoothstep(.97,1.,s)*step(.02,O);',
    '   c=mix(c,f,m);al=mix(al,1.,m);',
    '  }',
    ' }',
    // dust in the light
    ' float du=mote(q,26.,.05)+mote(q+3.7,41.,.08)*.7;c+=near*E*du*.17*exp(-d*3.)*smoothstep(.72,.5,u.y)*(1.-sc*.85);',
    ' c=c/(1.+.28*c);c=pow(max(c,0.),vec3(1./2.2));',
    ' c+=(hash(gl_FragCoord.xy+fract(T)*61.)-.5)*.014*al;',
    ' gl_FragColor=vec4(c,al);',
    '}'
  ].join('\n');
  function sh(t, s) { var o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return gl.getShaderParameter(o, gl.COMPILE_STATUS) ? o : (window.console && console.warn(gl.getShaderInfoLog(o)), null); }
  var vs = sh(gl.VERTEX_SHADER, 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}'), fs = sh(gl.FRAGMENT_SHADER, FS);
  if (!vs || !fs) return null;
  var pr = gl.createProgram();
  gl.attachShader(pr, vs); gl.attachShader(pr, fs); gl.linkProgram(pr);
  if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return null;
  gl.useProgram(pr);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  var loc = gl.getAttribLocation(pr, 'p');
  gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
  var U = {}; ['A', 'L', 'M', 'V', 'D', 'R', 'O', 'T', 'B', 'E', 'C0', 'C1', 'C2'].forEach(function (n) { U[n] = gl.getUniformLocation(pr, n); });
  var FILES = ['amb', 'light', 'mix', 'val', 'drape'], left = FILES.length, ready = false;
  FILES.forEach(function (f, i) {
    var im = new Image();
    im.onload = function () {
      gl.activeTexture(gl.TEXTURE0 + i);
      gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, f === 'drape');
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
      [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]].forEach(function (a) { gl.texParameteri(gl.TEXTURE_2D, a[0], a[1]); });
      gl.uniform1i(U['ALMVD'.charAt(i)], i);
      if (!--left) { ready = true; cv.classList.add('on'); if (onReady) onReady(true); }
    };
    im.onerror = function () { if (onReady) { onReady(false); onReady = null; } };
    im.src = dir + f + '.webp';
  });
  cv.addEventListener('webglcontextlost', function (e) { e.preventDefault(); ready = false; cv.classList.remove('on'); if (onReady) onReady(false); });
  return {
    // st: open 0..1, house lights, screen light, three linear colours (left, middle, right of the screen)
    draw: function (sec, st) {
      if (!ready) return;
      var dpr = Math.min(window.devicePixelRatio || 1, 1.5), w = Math.round(cv.clientWidth * dpr), h = Math.round(cv.clientHeight * dpr);
      if (!w || !h) return;
      var cap = 2100 / Math.max(w, 1); if (cap < 1) { w = Math.round(w * cap); h = Math.round(h * cap); }
      if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
      gl.viewport(0, 0, w, h);
      gl.uniform2f(U.R, w, h); gl.uniform1f(U.O, st.open); gl.uniform1f(U.T, sec); gl.uniform1f(U.B, st.house); gl.uniform1f(U.E, st.beam);
      for (var i = 0; i < 3; i++) gl.uniform3f(U['C' + i], st.c[i][0], st.c[i][1], st.c[i][2]);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
  };
};
