/* Punktwolken-Modelle (Hero, Branchen-Karten, Branchen-Reiter). Orange markiert, wo gerade geprüft wird.
   Große Modelle lassen sich mit Ziehen drehen. Dazu die Reiter unter „Außerdem“. */
(function () {
  var SIG = '#f39200';
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var TAU = Math.PI * 2;

  function ringY(p, x, y, z, r, n, t, o) { for (var j = 0; j < n; j++) { var a = j / n * TAU; p.push(ext({ x: x + r * Math.cos(a), y: y, z: z + r * Math.sin(a), t: t }, o)); } }
  function ringX(p, x, y, z, r, n, t) { for (var j = 0; j < n; j++) { var a = j / n * TAU; p.push({ x: x, y: y + r * Math.cos(a), z: z + r * Math.sin(a), t: t }); } }
  function line(p, a, b, n, t, o) { for (var i = 0; i <= n; i++) { var f = i / n; p.push(ext({ x: a[0] + (b[0] - a[0]) * f, y: a[1] + (b[1] - a[1]) * f, z: a[2] + (b[2] - a[2]) * f, t: t }, o)); } }
  function ext(q, o) { if (o) for (var k in o) q[k] = o[k]; return q; }
  function ground(p, w, y) { for (var j = 0; j <= 60; j++) p.push({ x: -w + j * 2 * w / 60, y: y === undefined ? -1 : y, z: 0, t: 'ground' }); }

  function kuehlturm() {
    var p = [], i, j, y, r, a;
    for (i = 0; i <= 30; i++) {
      y = -1 + i * 1.9 / 30;
      r = 0.38 * Math.sqrt(1 + Math.pow((y - 0.35) / 1.0, 2));
      for (j = 0; j < 64; j++) { a = j / 64 * TAU + (i % 2) * 0.05; p.push({ x: -0.35 + r * Math.cos(a), y: y, z: r * Math.sin(a), t: 'shell' }); }
    }
    for (j = 0; j < 18; j++) { a = j / 18 * TAU; for (i = 0; i < 6; i++) p.push({ x: -0.35 + 0.66 * Math.cos(a), y: -1 - i * 0.02, z: 0.66 * Math.sin(a), t: 'leg' }); }
    [[0.25, -0.62], [-0.15, -0.8]].forEach(function (pp, k) {
      for (var xx = 0.3; xx <= 1.45; xx += 0.035) {
        var weld = Math.abs(((xx - 0.3) % 0.38)) < 0.02;
        for (j = 0; j < 14; j++) { a = j / 14 * TAU; p.push({ x: xx, y: pp[1] + 0.07 * Math.cos(a), z: pp[0] + 0.07 * Math.sin(a), t: weld ? 'weld' : 'pipe', k: k }); }
      }
    });
    for (i = 0; i < 70; i++) p.push({ x: -0.35 + (Math.random() - 0.5) * 0.7, y: 0.9, z: (Math.random() - 0.5) * 0.7, t: 'steam', ph: Math.random() });
    return p;
  }

  function riesenrad() {
    var p = [], i, j, s, a, N = 16;
    for (s = -1; s <= 1; s += 2) {
      for (j = 0; j < 110; j++) { a = j / 110 * TAU; p.push({ a: a, r: 0.82, z: s * 0.12, t: 'rim' }); }
      for (j = 0; j < 40; j++) { a = j / 40 * TAU; p.push({ a: a, r: 0.2, z: s * 0.12, t: 'rim' }); }
      for (i = 0; i < N; i++) for (j = 1; j <= 14; j++) p.push({ a: i / N * TAU, r: 0.2 + j * 0.62 / 14, z: s * 0.12, t: 'spoke', sp: i });
      for (j = 0; j <= 26; j++) {
        var f = j / 26;
        p.push({ x: f * 0.6, y: 0.12 - f * 1.12, z: s * (0.16 + f * 0.22), t: 'leg' });
        p.push({ x: -f * 0.6, y: 0.12 - f * 1.12, z: s * (0.16 + f * 0.22), t: 'leg' });
      }
    }
    for (i = 0; i < N; i++) for (j = 0; j < 12; j++) p.push({ a: i / N * TAU, gx: (j % 4 - 1.5) * 0.035, gy: -0.06 - Math.floor(j / 4) * 0.035, z: 0, t: 'gondel', sp: i });
    for (j = 0; j < 9; j++) p.push({ a: 0, r: 0, z: -0.12 + j * 0.03, t: 'hub' });
    ground(p, 1.1);
    return p;
  }

  function windrad() {
    var p = [], i, j, b;
    for (i = 0; i <= 44; i++) ringY(p, 0, -1 + i * 1.42 / 44, 0, 0.075 - 0.035 * i / 44, 14, 'shell');
    for (i = 0; i <= 6; i++) for (j = 0; j <= 10; j++) { p.push({ x: -0.07, y: 0.4 + i * 0.02, z: -0.22 + j * 0.035, t: 'body' }); p.push({ x: 0.07, y: 0.4 + i * 0.02, z: -0.22 + j * 0.035, t: 'body' }); }
    for (b = 0; b < 3; b++) for (j = 1; j <= 34; j++) {
      var r = 0.06 + j * 0.6 / 34, w = (0.06 * (1 - j / 34) + 0.012) / r;
      p.push({ a: b * TAU / 3 - w, r: r, oy: 0.46, z: 0.16, t: 'blade', sp: b });
      p.push({ a: b * TAU / 3 + w, r: r, oy: 0.46, z: 0.16, t: 'blade', sp: b });
    }
    for (j = 0; j < 16; j++) p.push({ a: j / 16 * TAU, r: 0.05, oy: 0.46, z: 0.18, t: 'hub' });
    ground(p, 0.9);
    return p;
  }

  function bruecke() {
    var p = [], x, c, s, i;
    for (x = -1.4; x <= 1.4; x += 0.028) { p.push({ x: x, y: -0.25, z: -0.13, t: 'deck' }); p.push({ x: x, y: -0.25, z: 0.13, t: 'deck' }); }
    for (x = -1.4; x <= 1.4; x += 0.14) line(p, [x, -0.25, -0.13], [x, -0.25, 0.13], 6, 'deck');
    for (s = -1; s <= 1; s += 2) line(p, [0, -1, s * 0.2], [0, 1.0, s * 0.02], 46, 'shell');
    line(p, [0, -0.25, -0.16], [0, -0.25, 0.16], 8, 'deck');
    for (c = 0; c < 8; c++) for (s = -1; s <= 1; s += 2) {
      var dx = s * (0.22 + c * 0.15), ty = 0.95 - c * 0.055;
      line(p, [0, ty, -0.025], [dx, -0.25, -0.13], 22, 'cable', { sp: c + (s > 0 ? 8 : 0) });
      line(p, [0, ty, 0.025], [dx, -0.25, 0.13], 22, 'cable', { sp: c + (s > 0 ? 8 : 0) });
    }
    [-1.3, -0.8, 0.8, 1.3].forEach(function (px) { for (s = -1; s <= 1; s += 2) line(p, [px, -1, s * 0.08], [px, -0.27, s * 0.08], 16, 'leg'); });
    for (i = 0; i < 3; i++) ground(p, 1.45, -1 - i * 0.025);
    return p;
  }

  function tank() {
    var p = [], i, a, n;
    for (i = 1; i < 26; i++) { var ph = i / 26 * Math.PI; n = Math.round(56 * Math.sin(ph)) + 6; ringY(p, 0, 0.15 + 0.62 * Math.cos(ph), 0, 0.62 * Math.sin(ph), n, 'shell'); }
    for (i = 0; i < 8; i++) { a = i / 8 * TAU; line(p, [0.62 * Math.cos(a), 0.15, 0.62 * Math.sin(a)], [0.66 * Math.cos(a), -1, 0.66 * Math.sin(a)], 24, 'leg'); }
    line(p, [0, 0.77, 0], [0, 0.95, 0], 6, 'pipe'); line(p, [0, 0.95, 0], [0.5, 0.95, 0], 12, 'pipe');
    ground(p, 0.9);
    return p;
  }

  function kolonne() {
    var p = [], y, i;
    for (y = -1; y <= 0.95; y += 0.05) ringY(p, -0.2, y, 0, 0.2, 22, 'shell');
    for (i = 1; i < 6; i++) ringY(p, -0.2, 0.95 + i * 0.03, 0, 0.2 * Math.cos(i / 6 * Math.PI / 2), 18, 'shell');
    [-0.35, 0.25, 0.7].forEach(function (py) { ringY(p, -0.2, py, 0, 0.33, 34, 'deck'); ringY(p, -0.2, py + 0.08, 0, 0.33, 34, 'leg'); });
    for (y = -1; y <= 0.35; y += 0.05) ringY(p, 0.48, y, 0, 0.13, 16, 'shell');
    for (i = 1; i < 5; i++) ringY(p, 0.48, 0.35 + i * 0.025, 0, 0.13 * Math.cos(i / 5 * Math.PI / 2), 12, 'shell');
    for (var x = 0.0; x <= 0.48; x += 0.03) ringX(p, x, 0.82, 0, 0.03, 8, Math.abs(x - 0.24) < 0.02 ? 'weld' : 'pipe');
    for (y = 0.47; y <= 0.82; y += 0.03) ringY(p, 0.48, y, 0, 0.03, 8, 'pipe');
    ground(p, 0.85);
    return p;
  }

  function zahnrad() {
    var p = [], s, i, j, N = 14;
    for (s = -1; s <= 1; s += 2) {
      for (j = 0; j < 40; j++) p.push({ a: j / 40 * TAU, r: 0.2, oy: 0, z: s * 0.12, t: 'disc' });
      for (var r = 0.32; r <= 0.68; r += 0.09) for (j = 0; j < 90 * r; j++) p.push({ a: j / (90 * r) * TAU, r: r, oy: 0, z: s * 0.12, t: 'disc' });
      for (i = 0; i < N; i++) for (j = 0; j <= 8; j++) {
        var base = i / N * TAU, w = 0.09;
        p.push({ a: base - w + j * 2 * w / 8, r: 0.86, oy: 0, z: s * 0.12, t: 'tooth', sp: i });
        p.push({ a: base - w, r: 0.68 + j * 0.18 / 8, oy: 0, z: s * 0.12, t: 'tooth', sp: i });
        p.push({ a: base + w, r: 0.68 + j * 0.18 / 8, oy: 0, z: s * 0.12, t: 'tooth', sp: i });
      }
    }
    for (i = 0; i < N; i++) for (j = 0; j <= 6; j++) p.push({ a: i / N * TAU, r: 0.86, oy: 0, z: -0.12 + j * 0.04, t: 'tooth', sp: i });
    for (j = 0; j <= 12; j++) for (i = 0; i < 12; i++) p.push({ a: i / 12 * TAU, r: 0.1, oy: 0, z: -0.45 + j * 0.075, t: 'hub' });
    return p;
  }

  function turbine() {
    var p = [], i, j, z, N = 20;
    for (i = 0; i <= 22; i++) { z = -0.85 + i * 1.65 / 22; var f = (z + 0.85) / 1.65; ringY2(p, z, 0.52 - 0.14 * f * f, 30); }
    function ringY2(pp, zz, r, n) { for (var k = 0; k < n; k++) { var a = k / n * TAU; pp.push({ x: r * Math.cos(a), y: r * Math.sin(a), z: zz, t: 'shell' }); } }
    for (i = 0; i < N; i++) for (j = 0; j <= 22; j++) { var r = 0.13 + j * 0.36 / 22; p.push({ a: i / N * TAU + (r - 0.13) * 0.7, r: r, oy: 0, z: -0.78, t: 'blade', sp: i }); p.push({ a: i / N * TAU + (r - 0.13) * 0.7 + 0.05, r: r, oy: 0, z: -0.74, t: 'blade', sp: i }); }
    for (i = 0; i <= 8; i++) for (j = 0; j < 14; j++) p.push({ a: j / 14 * TAU, r: 0.13 * i / 8, oy: 0, z: -0.88 + i * 0.02, t: 'hub' });
    for (i = 0; i <= 10; i++) for (j = 0; j < 16; j++) p.push({ a: j / 16 * TAU, r: 0.14, oy: 0, z: 0.55 + i * 0.05, t: 'hub' });
    return p;
  }

  function radsatz() {
    var p = [], s, j, r, i;
    for (var z = -0.62; z <= 0.62; z += 0.025) for (j = 0; j < 12; j++) { var a = j / 12 * TAU; p.push({ x: 0.06 * Math.cos(a), y: 0.06 * Math.sin(a), z: z, t: 'shell' }); }
    for (s = -1; s <= 1; s += 2) {
      for (r = 0.14; r <= 0.46; r += 0.08) for (j = 0; j < 100 * r; j++) p.push({ a: j / (100 * r) * TAU, r: r, oy: 0, z: s * 0.5, t: 'disc' });
      for (j = 0; j < 60; j++) p.push({ a: j / 60 * TAU, r: 0.52, oy: 0, z: s * 0.45, t: 'disc' });
      for (i = 0; i < 6; i++) for (j = 0; j <= 8; j++) p.push({ a: i / 6 * TAU, r: 0.14 + j * 0.3 / 8, oy: 0, z: s * 0.51, t: 'rim' });
      for (var x = -1; x <= 1; x += 0.025) { p.push({ x: x, y: -0.47, z: s * 0.5, t: 'deck' }); p.push({ x: x, y: -0.53, z: s * 0.5, t: 'deck' }); }
    }
    return p;
  }

  function kran() {
    var p = [], y, sx, sz;
    for (sx = -1; sx <= 1; sx += 2) for (sz = -1; sz <= 1; sz += 2) line(p, [sx * 0.08, -1, sz * 0.08], [sx * 0.08, 0.65, sz * 0.08], 44, 'shell');
    for (y = -1; y < 0.6; y += 0.15) {
      line(p, [-0.08, y, 0.08], [0.08, y + 0.15, 0.08], 5, 'shell'); line(p, [-0.08, y, -0.08], [0.08, y + 0.15, -0.08], 5, 'shell');
      line(p, [0.08, y, -0.08], [0.08, y + 0.15, 0.08], 5, 'shell'); line(p, [-0.08, y, -0.08], [-0.08, y + 0.15, 0.08], 5, 'shell');
    }
    line(p, [-0.6, 0.65, -0.06], [1.3, 0.65, -0.06], 64, 'deck'); line(p, [-0.6, 0.65, 0.06], [1.3, 0.65, 0.06], 64, 'deck');
    line(p, [-0.6, 0.8, 0], [1.3, 0.8, 0], 64, 'deck');
    for (var x = -0.6; x < 1.3; x += 0.12) { line(p, [x, 0.65, -0.06], [x + 0.06, 0.8, 0], 5, 'leg'); line(p, [x + 0.06, 0.8, 0], [x + 0.12, 0.65, 0.06], 5, 'leg'); }
    line(p, [0, 0.8, 0], [0, 1.05, 0], 10, 'leg'); line(p, [0, 1.05, 0], [1.0, 0.8, 0], 30, 'cable'); line(p, [0, 1.05, 0], [-0.55, 0.8, 0], 18, 'cable');
    for (y = 0.48; y <= 0.64; y += 0.03) line(p, [-0.58, y, -0.07], [-0.4, y, 0.07], 6, 'body');
    line(p, [0.85, 0.64, 0], [0.85, -0.25, 0], 36, 'leg'); line(p, [0.8, -0.25, 0], [0.9, -0.25, 0], 4, 'body');
    ground(p, 1.0);
    return p;
  }

  function guss() {
    var p = [], x, y, r;
    for (x = -0.74; x <= 0.74; x += 0.035) ringX(p, x, 0, 0, 0.28, 30, 'shell');
    [-0.78, 0.78].forEach(function (fx) { for (r = 0.28; r <= 0.46; r += 0.06) ringX(p, fx, 0, 0, r, Math.round(80 * r), 'flange'); ringX(p, fx + (fx > 0 ? -0.03 : 0.03), 0, 0, 0.46, 36, 'flange'); });
    for (y = 0.24; y <= 0.74; y += 0.035) ringY(p, 0, y, 0, 0.22, 26, 'body');
    for (r = 0.22; r <= 0.38; r += 0.055) ringY(p, 0, 0.78, 0, r, Math.round(80 * r), 'flange');
    return p;
  }

  function schiff() {
    var p = [], x, j, u;
    function beam(x) { var f = (x - 0.05) / 1.32; return 0.3 * Math.max(0, 1 - Math.pow(Math.abs(f), x > 0 ? 2.2 : 6)); }
    for (x = -1.25; x <= 1.37; x += 0.04) {
      var w = beam(x), dep = 0.42 - 0.1 * Math.max(0, x - 0.8), seam = Math.abs(x + 0.53) < 0.02 ? 0 : Math.abs(x - 0.47) < 0.02 ? 1 : -1;
      for (j = 0; j <= 16; j++) { u = j / 16 * Math.PI; var q = { x: x, y: -0.05 - dep * Math.sin(u), z: w * Math.cos(u), t: seam < 0 ? 'shell' : 'weld' }; if (seam >= 0) q.k = seam; p.push(q); }
      p.push({ x: x, y: -0.05, z: w, t: 'deck' }); p.push({ x: x, y: -0.05, z: -w, t: 'deck' });
    }
    for (x = -0.55; x <= 0.25; x += 0.04) { line(p, [x, -0.05, -0.17], [x, 0.25, -0.17], 8, 'body'); line(p, [x, -0.05, 0.17], [x, 0.25, 0.17], 8, 'body'); line(p, [x, 0.25, -0.17], [x, 0.25, 0.17], 8, 'body'); }
    for (x = -0.25; x <= 0.1; x += 0.04) { line(p, [x, 0.25, -0.1], [x, 0.42, -0.1], 5, 'body'); line(p, [x, 0.25, 0.1], [x, 0.42, 0.1], 5, 'body'); }
    line(p, [-0.08, 0.42, 0], [-0.08, 0.85, 0], 22, 'leg'); line(p, [-0.08, 0.68, -0.14], [-0.08, 0.68, 0.14], 8, 'leg');
    ringY(p, 0.62, 0.02, 0, 0.07, 14, 'body'); line(p, [0.62, 0.05, 0], [0.85, 0.08, 0], 10, 'leg');
    for (j = 0; j < 3; j++) for (x = -1.5; x <= 1.6; x += 0.05) p.push({ x: x, y: -0.32 - j * 0.03, z: 0.42 - j * 0.12, t: 'ground' });
    return p;
  }

  var SHAPES = {
    kuehlturm: { f: kuehlturm, hw: 1.45, ox: 0.23 },
    riesenrad: { f: riesenrad, hw: 1.15, yaw: 0.5, spin: 0.16, n: 16 },
    windrad: { f: windrad, hw: 0.85, spin: 0.9, n: 3, slow: 2.2 },
    bruecke: { f: bruecke, hw: 1.45, yaw: -0.2, n: 16 },
    tank: { f: tank, hw: 0.85 },
    kolonne: { f: kolonne, hw: 0.8, ox: 0.12 },
    zahnrad: { f: zahnrad, hw: 0.95, spin: 0.35, n: 14, pitch: 0.25 },
    turbine: { f: turbine, hw: 0.9, spin: 1.6, n: 20, axis: 'z', yaw: -0.7 },
    radsatz: { f: radsatz, hw: 0.95, spin: 0.6, axis: 'z', yaw: -0.8 },
    kran: { f: kran, hw: 1.0, ox: 0.35 },
    guss: { f: guss, hw: 0.95, axis: 'x' },
    schiff: { f: schiff, hw: 1.4, axis: 'x', yaw: -0.55, pitch: 0.22 }
  };

  function Model(cv) {
    var SH = SHAPES[cv.dataset.shape], ctx = cv.getContext('2d'), pts = SH.f();
    var big = cv.classList.contains('big'), col = cv.classList.contains('col'), hcol = cv.closest('.hc');
    var light = cv.dataset.tone === 'light', DOT = light ? [214, 228, 242] : [14, 42, 71];
    var yaw0 = SH.yaw === undefined ? -0.5 : SH.yaw, ox = SH.ox || 0, spin = SH.spin || 0, nIns = SH.n || 16, axis = SH.axis || 'y';
    var W = 0, H = 0, dpr = 1, yaw = yaw0, yawT = yaw0, drag = null, t0 = performance.now() - Math.random() * 4000, visible = false, raf = 0;
    function size() {
      var b = cv.getBoundingClientRect(); dpr = Math.min(window.devicePixelRatio || 1, 2);
      W = b.width; H = b.height; cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    function draw(now) {
      var t = (now - t0) / 1000;
      if (col && !reduce && hcol && !hcol.matches(':hover,.on,:focus-visible')) { raf = visible ? requestAnimationFrame(draw) : 0; return; }
      if (!drag && !reduce) { yawT = yaw0 + Math.sin(t * 0.12) * 0.45; if (!col) { var rb = cv.getBoundingClientRect(); yawT += ((rb.top + rb.height / 2) / window.innerHeight - 0.5) * 1.2; } }
      yaw = reduce ? yawT : yaw + (yawT - yaw) * 0.08;
      ctx.clearRect(0, 0, W, H);
      var S, cx = W / 2, cy;
      if (col) { S = Math.min(W / (2 * SH.hw + 0.2), H * 0.3 / 2.1); cy = 78 + S * 1.12; }
      else { S = Math.min(W / (2 * SH.hw + 0.55), H / 2.9); cy = H / 2 - S * 0.02; }
      var c = Math.cos(yaw), s = Math.sin(yaw), pitch = -(SH.pitch || 0.18), cp = Math.cos(pitch), sp = Math.sin(pitch);
      var rot = reduce ? 0.3 : t * spin, band = -1 + ((t * 0.32) % 2.1), inspect = Math.floor(reduce ? 3 : t / (SH.slow || 1.4)) % nIns, sz = big ? 1.9 : col ? 1.6 : 1.5;
      var hot = [];
      for (var i = 0; i < pts.length; i++) {
        var q = pts[i], x, y, z, h = false, al = 1;
        if (q.a !== undefined) {
          var aa = q.a + rot, oy = q.oy === undefined ? 0.12 : q.oy;
          if (q.t === 'gondel') { x = Math.cos(aa) * 0.82 + q.gx; y = 0.12 + Math.sin(aa) * 0.82 + q.gy; }
          else { x = Math.cos(aa) * q.r; y = oy + Math.sin(aa) * q.r; }
          z = q.z;
        } else {
          x = q.x; y = q.y; z = q.z;
          if (q.t === 'steam') { var ph = (q.ph + t * 0.12) % 1; y = 0.92 + ph * 0.55; x = q.x + Math.sin(ph * 6 + q.ph * 9) * 0.06; al = 1 - ph; }
          if (q.t === 'shell' && Math.abs((axis === 'y' ? y : axis === 'x' ? x : z) - band) < 0.035) h = true;
          if (q.t === 'weld') h = q.k === undefined || Math.floor(t / 0.9) % 2 === q.k;
        }
        if (q.sp === inspect && q.t !== 'gondel') h = true;
        x -= ox;
        var X = x * c - z * s, Z = x * s + z * c;
        var Y = y * cp - Z * sp; Z = y * sp + Z * cp;
        var f = 3.4 / (3.4 + Z), px = cx + X * S * f, py = cy - Y * S * f;
        if (h) { hot.push([px, py, f]); continue; }
        var depth = Math.max(0.12, Math.min(0.9, 0.62 - Z * 0.45)) * al * (q.t === 'steam' ? 0.35 : q.t === 'ground' ? 0.4 : 1) * (light ? 1.05 : 1);
        ctx.fillStyle = 'rgba(' + DOT[0] + ',' + DOT[1] + ',' + DOT[2] + ',' + depth.toFixed(3) + ')';
        var d = sz * f; ctx.fillRect(px - d / 2, py - d / 2, d, d);
      }
      ctx.fillStyle = SIG;
      for (var k = 0; k < hot.length; k++) { var s2 = sz * 1.7 * hot[k][2]; ctx.fillRect(hot[k][0] - s2 / 2, hot[k][1] - s2 / 2, s2, s2); }
      if (visible && !reduce) raf = requestAnimationFrame(draw); else raf = 0;
    }
    function kick() { if (!raf) raf = requestAnimationFrame(draw); }
    size();
    new ResizeObserver(function () { size(); kick(); }).observe(cv);
    new IntersectionObserver(function (en) { visible = en[0].isIntersecting; if (visible) kick(); }).observe(cv);
    if (big) {
      cv.addEventListener('pointerdown', function (e) { drag = { x: e.clientX, y: yawT }; cv.setPointerCapture(e.pointerId); });
      cv.addEventListener('pointermove', function (e) { if (drag) { yawT = drag.y + (e.clientX - drag.x) * 0.008; kick(); } });
      var up = function () { drag = null; t0 = performance.now() - Math.asin(Math.max(-1, Math.min(1, (yawT - yaw0) / 0.45))) / 0.12 * 1000; };
      cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
    }
    kick();
  }

  /* Branchen: Sektor-Reiter zeigen immer einen Sektor, Reiter „Außerdem“ klappen auf und zu. #br-<slug> öffnet direkt. */
  function tabs() {
    var btns = [].slice.call(document.querySelectorAll('#schwerpunkte .br-tabs button'));
    if (!btns.length) return;
    function open(id, scroll) {
      btns.forEach(function (b) {
        var mine = b.getAttribute('aria-controls') === id, toggle = !b.closest('.sek');
        var on = mine && !(toggle && b.getAttribute('aria-expanded') === 'true');
        b.setAttribute('aria-expanded', on ? 'true' : 'false');
        var p = document.getElementById(b.getAttribute('aria-controls'));
        p.hidden = !on;
        if (on && scroll) p.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'center' });
      });
    }
    btns.forEach(function (b) { b.addEventListener('click', function () { open(b.getAttribute('aria-controls'), false); }); });
    function fromHash() { var id = location.hash.slice(1); if (id.indexOf('br-') === 0 && document.getElementById(id)) { btns.forEach(function (b) { b.setAttribute('aria-expanded', 'false'); }); open(id, true); } }
    window.addEventListener('hashchange', fromHash); fromHash();
  }

  /* Hero: Spalten zeigen nacheinander kurz das Modell, solange niemand mit der Maus darauf ist */
  function cycle() {
    var cols = [].slice.call(document.querySelectorAll('.hc'));
    if (!cols.length || reduce) return;
    var i = 0, hover = false, box = cols[0].parentNode;
    box.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') { hover = true; cols.forEach(function (c) { c.classList.remove('on'); }); } });
    box.addEventListener('pointerleave', function () { hover = false; });
    setInterval(function () {
      if (hover || document.hidden) return;
      var vis = cols.filter(function (c) { return heroVisible(c); });
      cols.forEach(function (c) { c.classList.remove('on'); });
      vis[i % vis.length].classList.add('on'); i++;
    }, 3200);
  }

  /* Hero als Laufband: alle paar Sekunden rückt jede Branche einen Platz nach links, die erste geht hinten wieder rein */
  var heroOff = 0, heroSeq = [], heroMq = window.matchMedia('(max-width:760px)');
  function heroSlots() { return heroMq.matches ? 3 : 5; }
  function heroVisible(c) { var n = heroSeq.length; return (heroSeq.indexOf(c) - heroOff + n) % n < heroSlots(); }
  /* Handy: Start mit Gordons Wachstumssektoren Energie, Chemie, Verteidigung (Fragebogen 10.12.), danach alle übrigen */
  function heroOrder(cols) {
    var seq = cols.slice();
    if (heroMq.matches) { var v = seq.filter(function (c) { return c.getAttribute('href') === '#br-verteidigung'; })[0]; if (v) { seq.splice(seq.indexOf(v), 1); seq.splice(2, 0, v); } }
    return seq;
  }
  function rotate() {
    var nav = document.querySelector('.hero-cols');
    if (!nav) return;
    var cols = [].slice.call(nav.querySelectorAll('.hc')), hover = false, busy = false;
    heroSeq = heroOrder(cols); var all = heroSeq;
    function place() { all.forEach(function (c, i) { c.style.order = (i - heroOff + all.length) % all.length; }); }
    if (heroMq.addEventListener) heroMq.addEventListener('change', function () { heroSeq = all = heroOrder(cols); heroOff = 0; place(); });
    nav.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') hover = true; });
    nav.addEventListener('pointerleave', function () { hover = false; });
    place();
    setTimeout(function () { nav.classList.add('ready'); }, 1800);
    if (reduce || all.length <= heroSlots()) return;
    setInterval(function () {
      if (hover || busy || document.hidden) return;
      busy = true;
      all.forEach(function (c) { c.classList.remove('on'); });
      nav.classList.add('go');
      setTimeout(function () {
        nav.classList.remove('go');
        heroOff = (heroOff + 1) % all.length; place();
        busy = false;
      }, 1150);
    }, 4200);
  }

  function init() {
    document.querySelectorAll('canvas.pc3d').forEach(function (cv) { if (SHAPES[cv.dataset.shape]) Model(cv); });
    tabs(); rotate(); cycle();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
