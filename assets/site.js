(function () {
  var d = document, root = d.documentElement;
  root.classList.add('js');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  var hdr = d.querySelector('.hdr'), totop = d.querySelector('.totop');
  function onScroll() {
    var y = window.scrollY;
    if (hdr) hdr.classList.toggle('scrolled', y > 12);
    if (totop) totop.classList.toggle('show', y > 700);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
  if (totop) totop.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }); });

  var burger = d.querySelector('.burger'), nav = d.querySelector('.nav');
  if (burger && nav) {
    burger.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      burger.setAttribute('aria-expanded', open);
    });
    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) { nav.classList.remove('open'); burger.setAttribute('aria-expanded', 'false'); }
    });
  }

  // Einblenden beim Scrollen, gestaffelt innerhalb einer Gruppe
  var items = [].slice.call(d.querySelectorAll('.rv'));
  d.querySelectorAll('[data-stagger]').forEach(function (g) {
    [].slice.call(g.children).forEach(function (c, i) { c.style.setProperty('--d', Math.min(i, 8) * 70 + 'ms'); });
  });
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    items.forEach(function (el) { io.observe(el); });
    // Absicherung: spätestens nach vier Sekunden ist alles sichtbar, auch wenn der Browser das Scroll-Signal nicht liefert
    setTimeout(function () { items.forEach(function (el) { el.classList.add('in'); }); }, 4000);
  } else {
    items.forEach(function (el) { el.classList.add('in'); });
  }

  // Kennzahlen hochzählen
  function count(el) {
    var end = parseInt(el.getAttribute('data-count'), 10), pre = el.getAttribute('data-pre') || '', suf = el.getAttribute('data-suf') || '';
    if (reduce) { el.textContent = pre + end + suf; return; }
    var t0 = null;
    function step(t) {
      if (!t0) t0 = t;
      var p = Math.min((t - t0) / 1300, 1), v = Math.round(end * (1 - Math.pow(1 - p, 3)));
      el.textContent = pre + v + suf;
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  var nums = [].slice.call(d.querySelectorAll('[data-count]'));
  if ('IntersectionObserver' in window) {
    var io2 = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { count(e.target); io2.unobserve(e.target); } });
    }, { threshold: 0.6 });
    nums.forEach(function (n) { io2.observe(n); });
  }

  // Reiter
  d.querySelectorAll('[data-tabs]').forEach(function (box) {
    var tabs = [].slice.call(box.querySelectorAll('.tab')), panels = [].slice.call(box.querySelectorAll('.panel'));
    function show(i) {
      tabs.forEach(function (t, k) { t.setAttribute('aria-selected', k === i); t.tabIndex = k === i ? 0 : -1; });
      panels.forEach(function (p, k) { p.hidden = k !== i; });
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { show(i); });
      t.addEventListener('keydown', function (e) {
        if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
        var n = (i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length;
        show(n); tabs[n].focus();
      });
    });
    show(0);
  });

  // Standort-Filter
  d.querySelectorAll('[data-filter]').forEach(function (box) {
    var btns = [].slice.call(box.querySelectorAll('.tab')), cards = [].slice.call(box.querySelectorAll('[data-city]'));
    btns.forEach(function (b) {
      b.addEventListener('click', function () {
        var c = b.getAttribute('data-show');
        btns.forEach(function (x) { x.setAttribute('aria-selected', x === b); });
        cards.forEach(function (card) { card.hidden = c !== 'alle' && card.getAttribute('data-city') !== c; });
      });
    });
  });

  // Kontaktformular: in dieser Vorschau ohne Versand
  var form = d.querySelector('#kontaktformular');
  if (form) form.addEventListener('submit', function (e) {
    e.preventDefault();
    var note = form.querySelector('.form-note');
    note.hidden = false;
    note.focus();
  });

  var y = d.querySelector('[data-year]');
  if (y) y.textContent = new Date().getFullYear();
})();

/* Lesefortschritt, Karten-Neigung mit Lichtpunkt, 3D-Prüfkörper im Seitenkopf */
(function () {
  var d = document, reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches;

  var bar = d.querySelector('.readbar span');
  if (bar) {
    var upd = function () { var h = d.documentElement.scrollHeight - window.innerHeight; bar.style.transform = 'scaleX(' + (h > 0 ? Math.min(window.scrollY / h, 1) : 0) + ')'; };
    window.addEventListener('scroll', upd, { passive: true }); upd();
  }

  if (fine && !reduce) d.querySelectorAll('a.card').forEach(function (c) {
    c.addEventListener('pointermove', function (e) {
      var r = c.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      c.style.setProperty('--mx', x * 100 + '%'); c.style.setProperty('--my', y * 100 + '%');
      c.style.transform = 'perspective(900px) rotateX(' + (0.5 - y) * 6 + 'deg) rotateY(' + (x - 0.5) * 6 + 'deg) translateY(-5px)';
    });
    c.addEventListener('pointerleave', function () { c.style.transform = ''; });
  });

  /* Bühne: ein Prüfkörper durchläuft vier Prüfstationen der Gruppe */
  var cv = d.getElementById('pruefkoerper');
  if (!cv || !cv.getContext) return;
  var ctx = cv.getContext('2d'), W = 0, H = 0, dpr = 1;
  var mv = d.getElementById('messung'), mx = mv && mv.getContext ? mv.getContext('2d') : null, MW = 0, MH = 0, micro = null;
  var ST = [
    { tag: 'Station 01 · Ultraschallprüfung · zerstörungsfrei', l: 'UT · A-Bild', r: 'Zuständig: PELZ', yaw: 0.62 },
    { tag: 'Station 02 · Zugversuch · zerstörend', l: 'Zugversuch · Spannung-Dehnung', r: 'Zuständig: BLOCK', yaw: 0.28 },
    { tag: 'Station 03 · Spektralanalyse (OES)', l: 'OES · Spektrum, schematisch', r: 'Zuständig: BLOCK', yaw: 0.62 },
    { tag: 'Station 04 · Schliffbild · Materialographie', l: 'Gefüge, schematisch', r: 'Zuständig: PELZ', yaw: 1.08 }
  ];
  var R = 0.62, WALL = 0.13, L = 1.75, DEF_X = 0.34, DEF_T = 1.1, CUT = -0.05, SX = -0.9, TAU = 6.2832;
  var pts = [], seeds = [], grain = [], i, k, t, r;
  for (i = 0; i < 1500; i++) pts.push([(Math.random() * 2 - 1) * L, Math.random() * TAU, R, 0]);
  for (i = 0; i < 260; i++) pts.push([(Math.random() - 0.5) * 0.07, Math.random() * TAU, R + 0.025, 1]);
  for (i = 0; i < 220; i++) pts.push([(i % 2 ? L : -L), Math.random() * TAU, R - WALL + Math.random() * WALL, 0]);
  for (i = 0; i < 34; i++) pts.push([DEF_X + (Math.random() - 0.5) * 0.12, DEF_T + (Math.random() - 0.5) * 0.35, R - Math.random() * 0.1, 2]);
  for (i = 0; i < 52; i++) { r = R - WALL + Math.random() * WALL; t = Math.random() * TAU; seeds.push([Math.cos(t) * r, Math.sin(t) * r, Math.random()]); }
  for (i = 0; i < 900; i++) {
    r = R - WALL + Math.random() * WALL; t = Math.random() * TAU;
    var gy = Math.cos(t) * r, gz = Math.sin(t) * r, b1 = 9, b2 = 9, k1 = 0;
    for (k = 0; k < seeds.length; k++) {
      var dd = Math.pow(gy - seeds[k][0], 2) + Math.pow(gz - seeds[k][1], 2);
      if (dd < b1) { b2 = b1; b1 = dd; k1 = k; } else if (dd < b2) b2 = dd;
    }
    grain.push([t, r, seeds[k1][2], Math.sqrt(b2) - Math.sqrt(b1) < 0.011]);
  }
  var noise = []; for (i = 0; i <= 160; i++) noise.push(Math.random());

  var cur = 0, w = [1, 0, 0, 0], auto = !reduce, since = 0, DUR = 6.5;
  var yaw = 0.62, pitch = 0.3, tyaw = yaw, tpitch = pitch, spin = 0, drag = null, vis = true, t0 = 0, last = 0, running = false;
  var cY, sY, cP, sP, S;
  var btns = Array.prototype.slice.call(d.querySelectorAll('.station'));
  var tag = d.getElementById('st-tag'), ml = d.getElementById('mz-l'), mr = d.getElementById('mz-r');

  function setSt(n, user) {
    cur = n; since = 0; tyaw = ST[n].yaw;
    if (user) auto = false;
    btns.forEach(function (b, j) {
      b.setAttribute('aria-selected', j === n ? 'true' : 'false');
      b.tabIndex = j === n ? 0 : -1;
      b.classList.remove('run'); void b.offsetWidth;
      if (j === n && auto) b.classList.add('run');
    });
    if (tag) tag.textContent = ST[n].tag;
    if (ml) ml.textContent = ST[n].l;
    if (mr) mr.textContent = ST[n].r;
    if (reduce) { w = [0, 0, 0, 0]; w[n] = 1; kick(); }
  }
  btns.forEach(function (b, j) {
    b.addEventListener('click', function () { setSt(j, true); });
    b.addEventListener('keydown', function (e) {
      var n = e.key === 'ArrowRight' ? (j + 1) % 4 : e.key === 'ArrowLeft' ? (j + 3) % 4 : -1;
      if (n < 0) return; e.preventDefault(); setSt(n, true); btns[n].focus();
    });
  });

  function size() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    var b = cv.getBoundingClientRect(); W = b.width; H = b.height;
    cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    if (mx) { b = mv.getBoundingClientRect(); MW = b.width; MH = b.height; mv.width = MW * dpr; mv.height = MH * dpr; mx.setTransform(dpr, 0, 0, dpr, 0, 0); micro = null; }
  }
  function proj(px, py, pz) {
    var x1 = px * cY + pz * sY, z1 = -px * sY + pz * cY, y1 = py * cP - z1 * sP, z2 = py * sP + z1 * cP;
    var f = 4.2 / (4.2 + z2);
    return [W / 2 + x1 * f * S, H / 2 + y1 * f * S, z2, f];
  }
  function line(a, b) { ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); }
  function smooth(u) { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); }

  function blueprint(str, al) {
    if (al < 0.02) return;
    var y = R + 0.34, a = proj(-L * str, y, 0), b = proj(L * str, y, 0);
    ctx.strokeStyle = 'rgba(169,191,214,' + 0.45 * al + ')'; ctx.fillStyle = 'rgba(169,191,214,' + 0.7 * al + ')'; ctx.lineWidth = 1;
    ctx.beginPath(); line(a, b);
    line(proj(-L * str, y - 0.08, 0), proj(-L * str, y + 0.08, 0)); line(proj(L * str, y - 0.08, 0), proj(L * str, y + 0.08, 0));
    var dx = -L * str - 0.3; line(proj(dx, -R, 0), proj(dx, R, 0));
    line(proj(dx - 0.07, -R, 0), proj(dx + 0.07, -R, 0)); line(proj(dx - 0.07, R, 0), proj(dx + 0.07, R, 0));
    ctx.stroke();
    ctx.font = '10px ui-monospace,Menlo,monospace'; ctx.textAlign = 'center';
    var m = proj(0, y, 0); ctx.fillText('L', m[0], m[1] - 6);
    m = proj(dx, 0, 0); ctx.fillText('Ø', m[0] - 12, m[1] + 4);
    ctx.textAlign = 'start';
  }

  function frame(now) {
    running = false;
    if (!t0) { t0 = now; last = now; }
    var dt = Math.min(0.05, (now - last) / 1000), time = (now - t0) / 1000, m, p, q, a, col, rad;
    last = now; since += dt;
    if (auto && since > DUR) setSt((cur + 1) % 4, false);
    if (!reduce) for (m = 0; m < 4; m++) w[m] += ((m === cur ? 1 : 0) - w[m]) * Math.min(1, dt * 4);
    if (!reduce) spin = time * 0.3;
    yaw += (tyaw - yaw) * 0.06; pitch += (tpitch - pitch) * 0.06;
    cY = Math.cos(yaw); sY = Math.sin(yaw); cP = Math.cos(pitch); sP = Math.sin(pitch); S = Math.min(W / 3.9, H / 1.9) / (1 + 0.24 * w[1]);

    var ph = reduce ? 0.85 : (since % DUR) / DUR;
    var scanX = reduce ? DEF_X : Math.sin(time * 0.9) * (L - 0.15);
    var hit = w[0] * Math.exp(-Math.pow((scanX - DEF_X) / 0.16, 2));
    var pull = w[1] * smooth(ph / 0.8), str = 1 + 0.16 * pull;
    var cut = w[3], spark = w[2] * (reduce ? 1 : 0.75 + 0.25 * Math.sin(time * 23) * Math.sin(time * 7));

    ctx.clearRect(0, 0, W, H);
    blueprint(str, 1 - cut);
    for (k = 0; k < pts.length; k++) {
      p = pts[k]; a = p[1] + spin;
      var px = p[0], rr = p[2], al = 1;
      if (pull > 0.001) { rr *= 1 - 0.34 * pull * Math.exp(-px * px / 0.078); px *= str; }
      if (cut > 0.001 && p[0] > CUT) { px += 0.55 * cut; al = 1 - 0.82 * cut; }
      var py = Math.cos(a) * rr, pz = Math.sin(a) * rr;
      q = proj(px, py, pz);
      var depth = Math.max(0.18, Math.min(1, 0.62 - q[2] * 0.55)) * al;
      var near = w[0] * Math.exp(-Math.pow((p[0] - scanX) / 0.09, 2));
      var heat = spark > 0.01 ? spark * Math.exp(-(Math.pow(px - SX, 2) + Math.pow(py + R, 2) + pz * pz) / 0.025) : 0;
      if (p[3] === 2) { col = 'rgba(127,224,168,' + (0.15 + 0.85 * hit) * depth + ')'; rad = 1.3 + 2.4 * hit; }
      else if (p[3] === 1) { col = 'rgba(247,163,38,' + Math.min(1, depth * 1.2) + ')'; rad = 1.9 * q[3]; }
      else if (heat > 0.08) { col = 'rgba(255,' + Math.round(200 - 60 * heat) + ',' + Math.round(120 - 80 * heat) + ',' + Math.min(1, depth + heat) + ')'; rad = (1.35 + heat * 1.6) * q[3]; }
      else { col = near > 0.25 ? 'rgba(170,225,255,' + Math.min(1, depth + near * 0.6) + ')' : 'rgba(205,222,240,' + Math.min(1, depth * 1.05) + ')'; rad = (1.35 + near * 0.9) * q[3]; }
      ctx.fillStyle = col; ctx.beginPath(); ctx.arc(q[0], q[1], rad, 0, TAU); ctx.fill();
    }

    // 01 Ultraschall: Prüfkopf-Ring und Anzeige
    if (w[0] > 0.02) {
      ctx.strokeStyle = 'rgba(170,225,255,' + 0.55 * w[0] + ')'; ctx.lineWidth = 1.2; ctx.beginPath();
      for (k = 0; k <= 48; k++) { a = k / 48 * TAU; q = proj(scanX, Math.cos(a) * (R + 0.09), Math.sin(a) * (R + 0.09)); if (k) ctx.lineTo(q[0], q[1]); else ctx.moveTo(q[0], q[1]); }
      ctx.stroke();
      if (hit > 0.35) {
        q = proj(DEF_X, Math.cos(DEF_T + spin) * (R - 0.05), Math.sin(DEF_T + spin) * (R - 0.05));
        ctx.globalAlpha = Math.min(1, (hit - 0.35) * 2.2);
        ctx.strokeStyle = '#7fe0a8'; ctx.lineWidth = 1.4; ctx.beginPath(); ctx.arc(q[0], q[1], 15, 0, TAU); ctx.stroke();
        ctx.font = '600 11px ui-monospace,Menlo,monospace'; ctx.fillStyle = '#7fe0a8'; ctx.fillText('ANZEIGE', q[0] + 21, q[1] + 4);
        ctx.globalAlpha = 1;
      }
    }
    // 02 Zugversuch: Spannbacken und Kraftpfeile
    if (w[1] > 0.02) {
      var bw = R + 0.16;
      ctx.strokeStyle = 'rgba(247,163,38,' + 0.85 * w[1] + ')'; ctx.fillStyle = 'rgba(247,163,38,' + 0.85 * w[1] + ')'; ctx.lineWidth = 1.3;
      [-1, 1].forEach(function (e) {
        var x0 = e * (L * str - 0.32), x1 = e * (L * str + 0.06), c = [[-bw, -bw], [bw, -bw], [bw, bw], [-bw, bw]], A = [], B = [];
        c.forEach(function (v) { A.push(proj(x0, v[0], v[1])); B.push(proj(x1, v[0], v[1])); });
        ctx.beginPath();
        for (var n = 0; n < 4; n++) { line(A[n], A[(n + 1) % 4]); line(B[n], B[(n + 1) % 4]); line(A[n], B[n]); }
        var f0 = proj(x1 + e * 0.05, 0, 0), f1 = proj(x1 + e * (0.3 + 0.12 * pull), 0, 0);
        line(f0, f1); ctx.stroke();
        var ang = Math.atan2(f1[1] - f0[1], f1[0] - f0[0]);
        ctx.beginPath(); ctx.moveTo(f1[0], f1[1]);
        ctx.lineTo(f1[0] - 8 * Math.cos(ang - 0.45), f1[1] - 8 * Math.sin(ang - 0.45));
        ctx.lineTo(f1[0] - 8 * Math.cos(ang + 0.45), f1[1] - 8 * Math.sin(ang + 0.45)); ctx.closePath(); ctx.fill();
        ctx.font = '600 11px ui-monospace,Menlo,monospace'; ctx.fillText('F', f1[0] + (e > 0 ? 6 : -14), f1[1] - 6);
      });
    }
    // 03 Spektralanalyse: Elektrode und Funke
    if (w[2] > 0.02) {
      var sp = proj(SX, -R - 0.02, 0), el = proj(SX, -R - 0.5, 0);
      ctx.strokeStyle = 'rgba(205,222,240,' + 0.8 * w[2] + ')'; ctx.lineWidth = 3; ctx.beginPath(); line(el, proj(SX, -R - 0.1, 0)); ctx.stroke();
      var gr = ctx.createRadialGradient(sp[0], sp[1], 0, sp[0], sp[1], 26 + 10 * spark);
      gr.addColorStop(0, 'rgba(255,240,210,' + 0.95 * spark + ')'); gr.addColorStop(0.35, 'rgba(247,163,38,' + 0.55 * spark + ')'); gr.addColorStop(1, 'rgba(247,163,38,0)');
      ctx.fillStyle = gr; ctx.beginPath(); ctx.arc(sp[0], sp[1], 26 + 10 * spark, 0, TAU); ctx.fill();
    }
    // 04 Schliffbild: Schnittfläche mit Gefüge
    if (cut > 0.02) {
      for (k = 0; k < grain.length; k++) {
        var g = grain[k]; a = g[0] + spin;
        q = proj(CUT, Math.cos(a) * g[1], Math.sin(a) * g[1]);
        ctx.fillStyle = g[3] ? 'rgba(10,31,54,' + cut + ')' : 'rgba(' + Math.round(150 + 97 * g[2]) + ',' + Math.round(175 + 30 * g[2]) + ',' + Math.round(205 - 80 * g[2] * g[2]) + ',' + cut + ')';
        ctx.beginPath(); ctx.arc(q[0], q[1], 2.1 * q[3], 0, TAU); ctx.fill();
      }
    }
    meter(time, ph, hit, pull);
    if (vis && !reduce) kick();
  }
  function kick() { if (!running) { running = true; requestAnimationFrame(frame); } }

  function makeMicro() {
    var c = d.createElement('canvas'), cw = Math.max(1, Math.round(MW * dpr)), ch = Math.max(1, Math.round(MH * dpr)), x2 = c.getContext('2d'), img = x2.createImageData(cw, ch), sd = [], n, px, py;
    c.width = cw; c.height = ch;
    for (n = 0; n < 70; n++) sd.push([Math.random() * cw, Math.random() * ch, Math.random()]);
    for (py = 0; py < ch; py++) for (px = 0; px < cw; px++) {
      var b1 = 1e12, b2 = 1e12, k1 = 0;
      for (n = 0; n < sd.length; n++) { var dd = (px - sd[n][0]) * (px - sd[n][0]) + (py - sd[n][1]) * (py - sd[n][1]); if (dd < b1) { b2 = b1; b1 = dd; k1 = n; } else if (dd < b2) b2 = dd; }
      var edge = Math.sqrt(b2) - Math.sqrt(b1) < 1.6 * dpr, v = sd[k1][2], o = (py * cw + px) * 4;
      img.data[o] = edge ? 12 : 60 + 70 * v; img.data[o + 1] = edge ? 30 : 80 + 70 * v; img.data[o + 2] = edge ? 50 : 105 + 60 * v; img.data[o + 3] = 255;
    }
    x2.putImageData(img, 0, 0); return c;
  }
  function meter(time, ph, hit, pull) {
    if (!mx || !MW) return;
    var u, n, X = function (v) { return v * MW; }, Y = function (v) { return v * MH; };
    mx.clearRect(0, 0, MW, MH);
    mx.strokeStyle = '#2b4a6d'; mx.lineWidth = 1; mx.beginPath();
    for (n = 1; n < 4; n++) { mx.moveTo(0, Y(n / 4)); mx.lineTo(MW, Y(n / 4)); }
    for (n = 1; n < 8; n++) { mx.moveTo(X(n / 8), 0); mx.lineTo(X(n / 8), MH); }
    mx.stroke();
    mx.lineJoin = 'round'; mx.font = '600 10px ui-monospace,Menlo,monospace';
    if (w[0] > 0.02) {
      mx.globalAlpha = w[0]; mx.strokeStyle = '#f7a326'; mx.lineWidth = 2; mx.beginPath();
      for (n = 0; n <= 200; n++) {
        u = n / 200;
        var e = 0.88 * Math.exp(-Math.pow((u - 0.05) / 0.012, 2)) + 0.7 * Math.exp(-Math.pow((u - 0.85) / 0.012, 2)) + 0.55 * hit * Math.exp(-Math.pow((u - 0.49) / 0.01, 2));
        var y = 0.92 - e * Math.abs(Math.cos(u * 380)) - 0.02 * noise[Math.round(u * 160)];
        if (n) mx.lineTo(X(u), Y(y)); else mx.moveTo(X(u), Y(y));
      }
      mx.stroke(); mx.fillStyle = '#7fe0a8'; mx.fillRect(X(0.44), Y(0.36), X(0.1), 3);
    }
    if (w[1] > 0.02) {
      var sig = function (v) { return v < 0.12 ? v / 0.12 * 0.55 : v < 0.8 ? 0.55 + 0.33 * (1 - Math.exp(-(v - 0.12) * 5)) : 0.55 + 0.33 * (1 - Math.exp(-3.4)) - Math.pow((v - 0.8) / 0.2, 2) * 0.18; };
      var end = Math.max(0.01, pull / Math.max(w[1], 0.01)) * 0.98;
      mx.globalAlpha = w[1]; mx.strokeStyle = '#f7a326'; mx.lineWidth = 2; mx.beginPath();
      for (n = 0; n <= 120; n++) { u = n / 120 * end; var yy = 0.9 - sig(u) * 0.95; if (n) mx.lineTo(X(0.04 + u * 0.92), Y(yy)); else mx.moveTo(X(0.04 + u * 0.92), Y(yy)); }
      mx.stroke();
      if (end > 0.8) { mx.fillStyle = '#7fe0a8'; mx.beginPath(); mx.arc(X(0.04 + 0.8 * 0.92), Y(0.9 - sig(0.8) * 0.95), 3.5, 0, TAU); mx.fill(); mx.fillText('Rm', X(0.04 + 0.8 * 0.92) - 8, Y(0.9 - sig(0.8) * 0.95) - 8); }
    }
    if (w[2] > 0.02) {
      var pk = [[0.14, 0.5, 'Mn'], [0.3, 0.88, 'Fe'], [0.47, 0.62, 'Cr'], [0.66, 0.42, 'Ni'], [0.84, 0.3, 'Mo']];
      mx.globalAlpha = w[2]; mx.strokeStyle = '#f7a326'; mx.lineWidth = 1.6; mx.beginPath();
      for (n = 0; n <= 240; n++) {
        u = n / 240; var s = 0.05 * noise[Math.round(u * 160)];
        pk.forEach(function (p) { s += p[1] * w[2] * Math.exp(-Math.pow((u - p[0]) / 0.008, 2)); });
        if (n) mx.lineTo(X(u), Y(0.92 - s * 0.75)); else mx.moveTo(X(u), Y(0.92 - s * 0.75));
      }
      mx.stroke(); mx.fillStyle = '#a9bfd6'; mx.textAlign = 'center';
      pk.forEach(function (p) { mx.fillText(p[2], X(p[0]), Y(0.92 - p[1] * w[2] * 0.75) - 5); });
      mx.textAlign = 'start';
    }
    if (w[3] > 0.02) {
      if (!micro) micro = makeMicro();
      mx.globalAlpha = w[3]; mx.drawImage(micro, 0, 0, MW, MH);
      var lx = 0.5 + 0.38 * Math.sin(time * 0.5), ly = 0.5 + 0.22 * Math.cos(time * 0.7);
      mx.strokeStyle = '#7fe0a8'; mx.lineWidth = 1.2; mx.beginPath(); mx.arc(X(lx), Y(ly), 14, 0, TAU);
      mx.moveTo(X(lx) - 20, Y(ly)); mx.lineTo(X(lx) - 8, Y(ly)); mx.moveTo(X(lx) + 8, Y(ly)); mx.lineTo(X(lx) + 20, Y(ly)); mx.stroke();
    }
    mx.globalAlpha = 1;
  }

  size(); setSt(0, false); kick();
  window.addEventListener('resize', function () { size(); kick(); });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (es) {
    vis = es[0].isIntersecting; if (vis) kick();
  }).observe(cv);
  cv.addEventListener('pointerdown', function (e) { drag = [e.clientX, e.clientY, tyaw, tpitch]; cv.setPointerCapture(e.pointerId); });
  cv.addEventListener('pointermove', function (e) {
    if (drag) { tyaw = drag[2] + (e.clientX - drag[0]) * 0.01; tpitch = Math.max(-0.9, Math.min(0.9, drag[3] + (e.clientY - drag[1]) * 0.008)); if (reduce) kick(); }
    else if (fine) { var b = cv.getBoundingClientRect(); tyaw = ST[cur].yaw + ((e.clientX - b.left) / b.width - 0.5) * 0.7; tpitch = 0.3 + ((e.clientY - b.top) / b.height - 0.5) * 0.4; }
  });
  cv.addEventListener('pointerup', function () { drag = null; });
  cv.addEventListener('pointerleave', function () { if (!drag) { tyaw = ST[cur].yaw; tpitch = 0.3; } });

  /* Gruppen-Netz: Logo-Karte hebt das Unternehmen im Netz hervor */
  var netz = d.querySelector('.netz');
  if (netz) d.querySelectorAll('[data-firm]').forEach(function (el) {
    var f = el.getAttribute('data-firm');
    var on = function () { netz.classList.add('focus'); netz.querySelectorAll('.nd').forEach(function (n) { n.classList.toggle('on', n.getAttribute('data-firm') === f); }); };
    var off = function () { netz.classList.remove('focus'); };
    el.addEventListener('pointerenter', on); el.addEventListener('pointerleave', off);
    el.addEventListener('focus', on); el.addEventListener('blur', off);
  });
})();
