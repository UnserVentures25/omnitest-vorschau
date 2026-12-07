/* Punktwolken-Modelle für die Branchenseiten: Kühlturm mit Rohrleitung und Riesenrad.
   Ein orangefarbener Prüfpunkt bzw. ein Prüfband zeigt, wo gerade geprüft wird. Ziehen dreht das Modell. */
(function () {
  var NAVY = [14, 42, 71], SIG = '#f39200';
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function kuehlturm() {
    var p = [], i, j, y, r, a;
    for (i = 0; i <= 30; i++) {
      y = -1 + i * 1.9 / 30;
      r = 0.38 * Math.sqrt(1 + Math.pow((y - 0.35) / 1.0, 2));
      for (j = 0; j < 64; j++) { a = j / 64 * Math.PI * 2 + (i % 2) * 0.05; p.push({ x: -0.35 + r * Math.cos(a), y: y, z: r * Math.sin(a), t: 'shell' }); }
    }
    for (j = 0; j < 18; j++) { a = j / 18 * Math.PI * 2; for (i = 0; i < 6; i++) p.push({ x: -0.35 + 0.66 * Math.cos(a), y: -1 - i * 0.02, z: 0.66 * Math.sin(a), t: 'leg' }); }
    [[0.25, -0.62], [-0.15, -0.8]].forEach(function (pp, k) {
      for (var xx = 0.3; xx <= 1.45; xx += 0.035) {
        var weld = Math.abs(((xx - 0.3) % 0.38)) < 0.02;
        for (j = 0; j < 14; j++) { a = j / 14 * Math.PI * 2; p.push({ x: xx, y: pp[1] + 0.07 * Math.cos(a), z: pp[0] + 0.07 * Math.sin(a), t: weld ? 'weld' : 'pipe', k: k }); }
      }
    });
    for (i = 0; i < 70; i++) p.push({ x: -0.35 + (Math.random() - 0.5) * 0.7, y: 0.9, z: (Math.random() - 0.5) * 0.7, t: 'steam', ph: Math.random() });
    return p;
  }

  function riesenrad() {
    var p = [], i, j, s, a, N = 16;
    for (s = -1; s <= 1; s += 2) {
      for (j = 0; j < 110; j++) { a = j / 110 * Math.PI * 2; p.push({ a: a, r: 0.82, z: s * 0.12, t: 'rim' }); }
      for (j = 0; j < 40; j++) { a = j / 40 * Math.PI * 2; p.push({ a: a, r: 0.2, z: s * 0.12, t: 'rim' }); }
      for (i = 0; i < N; i++) for (j = 1; j <= 14; j++) p.push({ a: i / N * Math.PI * 2, r: 0.2 + j * 0.62 / 14, z: s * 0.12, t: 'spoke', sp: i });
      for (j = 0; j <= 26; j++) {
        var f = j / 26;
        p.push({ x: 0 + f * 0.6, y: 0.12 - f * 1.12, z: s * (0.16 + f * 0.22), t: 'leg' });
        p.push({ x: 0 - f * 0.6, y: 0.12 - f * 1.12, z: s * (0.16 + f * 0.22), t: 'leg' });
      }
    }
    for (i = 0; i < N; i++) for (j = 0; j < 12; j++) p.push({ a: i / N * Math.PI * 2, gx: (j % 4 - 1.5) * 0.035, gy: -0.06 - Math.floor(j / 4) * 0.035, z: 0, t: 'gondel', sp: i });
    for (j = 0; j < 9; j++) p.push({ a: 0, r: 0, z: -0.12 + j * 0.03, t: 'hub' });
    for (j = 0; j < 60; j++) p.push({ x: -1.1 + j * 2.2 / 60, y: -1.0, z: 0, t: 'ground' });
    return p;
  }

  var SHAPES = { kuehlturm: kuehlturm, riesenrad: riesenrad };

  function Model(cv) {
    var ctx = cv.getContext('2d'), pts = SHAPES[cv.dataset.shape](), big = cv.classList.contains('big');
    var W = 0, H = 0, dpr = 1, yaw = cv.dataset.shape === 'riesenrad' ? 0.5 : -0.5, yawT = yaw, drag = null, t0 = performance.now(), visible = false, raf = 0;
    function size() {
      var b = cv.getBoundingClientRect(); dpr = Math.min(window.devicePixelRatio || 1, 2);
      W = b.width; H = b.height; cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    function draw(now) {
      var t = (now - t0) / 1000;
      if (!drag && !reduce) yawT = (cv.dataset.shape === 'riesenrad' ? 0.5 : -0.5) + Math.sin(t * 0.12) * 0.45;
      yaw = reduce ? yawT : yaw + (yawT - yaw) * 0.08;
      ctx.clearRect(0, 0, W, H);
      var S = Math.min(W / 3.1, H / 2.9), cx = W / 2, cy = H / 2 - S * 0.02, cy_ = Math.cos(yaw), sy = Math.sin(yaw), pitch = -0.18, cp = Math.cos(pitch), sp = Math.sin(pitch);
      var wheelRot = reduce ? 0.3 : t * 0.16, band = -1 + ((t * 0.32) % 2.1), inspect = Math.floor(reduce ? 3 : t / 1.4) % 16, sz = big ? 1.9 : 1.5;
      var hot = [];
      for (var i = 0; i < pts.length; i++) {
        var q = pts[i], x, y, z, h = false, al = 1;
        if (q.a !== undefined) {
          var aa = q.a + wheelRot;
          if (q.t === 'gondel') { x = Math.cos(aa) * 0.82 + q.gx; y = 0.12 + Math.sin(aa) * 0.82 + q.gy; z = q.z; }
          else { x = Math.cos(aa) * q.r; y = 0.12 + Math.sin(aa) * q.r; z = q.z; }
          if (q.t === 'spoke' && q.sp === inspect) h = true;
        } else {
          x = q.x; y = q.y; z = q.z;
          if (q.t === 'steam') { var ph = (q.ph + t * 0.12) % 1; y = 0.92 + ph * 0.55; x = q.x + Math.sin(ph * 6 + q.ph * 9) * 0.06; al = 1 - ph; }
          if (q.t === 'shell' && Math.abs(y - band) < 0.035) h = true;
          if (q.t === 'weld') h = Math.floor(t / 0.9) % 2 === q.k;
        }
        var X = x * cy_ - z * sy, Z = x * sy + z * cy_;
        var Y = y * cp - Z * sp; Z = y * sp + Z * cp;
        var f = 3.4 / (3.4 + Z), px = cx + X * S * f, py = cy - Y * S * f;
        if (h) { hot.push([px, py, f]); continue; }
        var depth = Math.max(0.12, Math.min(0.9, 0.62 - Z * 0.45)) * al * (q.t === 'steam' ? 0.35 : q.t === 'ground' ? 0.4 : 1);
        ctx.fillStyle = 'rgba(' + NAVY[0] + ',' + NAVY[1] + ',' + NAVY[2] + ',' + depth.toFixed(3) + ')';
        var s = sz * f; ctx.fillRect(px - s / 2, py - s / 2, s, s);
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
      var up = function () { drag = null; t0 = performance.now() - Math.asin(Math.max(-1, Math.min(1, (yawT - (cv.dataset.shape === 'riesenrad' ? 0.5 : -0.5)) / 0.45))) / 0.12 * 1000; };
      cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
    }
    kick();
  }

  function init() { document.querySelectorAll('canvas.pc3d').forEach(function (cv) { if (SHAPES[cv.dataset.shape]) Model(cv); }); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
