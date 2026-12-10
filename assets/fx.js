/* Runde 15: 3D-Effekte beim Scrollen. Alles aus bei prefers-reduced-motion. */
(function () {
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var d = document, root = d.documentElement, fine = window.matchMedia('(hover:hover) and (pointer:fine)').matches;
  root.classList.add('fx');

  // Überschriften: Wörter klappen nacheinander in 3D auf
  var heads = [].slice.call(d.querySelectorAll('.sh h2, .stage-l h2, .page-head h1'));
  heads.forEach(function (h) {
    if (h.querySelector('*')) return;
    var words = h.textContent.trim().split(/\s+/);
    h.setAttribute('aria-label', h.textContent.trim());
    h.innerHTML = words.map(function (w, i) { return '<span class="w" aria-hidden="true"><span style="--i:' + i + '">' + w.replace(/&/g, '&amp;').replace(/</g, '&lt;') + '</span></span>'; }).join(' ');
    h.classList.add('split');
  });
  d.querySelectorAll('.index').forEach(function (ol) { [].slice.call(ol.children).forEach(function (li, i) { li.style.setProperty('--i', i); }); });
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('up'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -10% 0px', threshold: 0.15 });
  heads.concat([].slice.call(d.querySelectorAll('.index'))).forEach(function (el) { io.observe(el); });
  setTimeout(function () { heads.forEach(function (h) { h.classList.add('up'); }); }, 5000);

  // Scroll-gekoppelt: Fortschrittsbalken, Hero kippt nach hinten weg, Flächen richten sich beim Hereinscrollen auf, Logos laufen über einen Zylinder
  var bar = d.createElement('div'); bar.className = 'fx-bar'; bar.setAttribute('aria-hidden', 'true'); d.body.appendChild(bar);
  var hero = d.querySelector('.hero'), heroIn = hero && hero.querySelector('.wrap'), heroCols = hero && hero.querySelector('.hero-cols');
  var rise = [].slice.call(d.querySelectorAll('.stage-grid, .br-panels, .check-grid, #kontakt .split, .certs, .loc-list, .page-head + section .wrap > .grid'));
  rise.forEach(function (el) { el.classList.add('rise'); });
  var cards = [].slice.call(d.querySelectorAll('.mq-track li'));
  var ticking = false;
  function frame() {
    ticking = false;
    var y = window.scrollY, vh = window.innerHeight, max = root.scrollHeight - vh;
    bar.style.transform = 'scaleX(' + (max > 0 ? y / max : 0).toFixed(4) + ')';
    if (hero) {
      var hp = Math.min(1, Math.max(0, y / hero.offsetHeight));
      if (heroIn) heroIn.style.transform = 'perspective(1200px) translate3d(0,' + (-hp * 70).toFixed(1) + 'px,' + (-hp * 160).toFixed(1) + 'px) rotateX(' + (hp * 14).toFixed(2) + 'deg)';
      if (heroIn) heroIn.style.opacity = (1 - hp * 0.9).toFixed(3);
      if (heroCols) heroCols.style.transform = 'translateY(' + (hp * 90).toFixed(1) + 'px) scale(' + (1 + hp * 0.08).toFixed(4) + ')';
    }
    rise.forEach(function (el) {
      var r = el.getBoundingClientRect(); if (r.top > vh || r.bottom < 0) return;
      var p = Math.min(1, Math.max(0, (r.top - vh * 0.35) / (vh * 0.6)));
      el.style.transform = 'perspective(1600px) rotateX(' + (p * 16).toFixed(2) + 'deg) translateY(' + (p * 40).toFixed(1) + 'px) scale(' + (1 - p * 0.05).toFixed(4) + ')';
    });
  }
  function req() { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }
  window.addEventListener('scroll', req, { passive: true });
  window.addEventListener('resize', req);
  frame();

  if (cards.length) {
    var mq = cards[0].closest('.marquee'), on = false;
    new IntersectionObserver(function (e) { on = e[0].isIntersecting; if (on) requestAnimationFrame(cyl); }).observe(mq);
    function cyl() {
      var b = mq.getBoundingClientRect(), cx = b.left + b.width / 2, half = b.width / 2;
      cards.forEach(function (li) {
        var r = li.getBoundingClientRect(), o = Math.max(-1.2, Math.min(1.2, (r.left + r.width / 2 - cx) / half));
        li.style.transform = 'perspective(900px) translateZ(' + (-Math.abs(o) * 120).toFixed(1) + 'px) rotateY(' + (-o * 38).toFixed(2) + 'deg)';
      });
      if (on) requestAnimationFrame(cyl);
    }
  }

  // Karten neigen sich zur Maus
  if (fine) d.querySelectorAll('.br-p figure, .kontakt-box, .certs li, .tool-box').forEach(function (el) {
    el.classList.add('tilt');
    el.addEventListener('pointermove', function (e) {
      var r = el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - 0.5, yy = (e.clientY - r.top) / r.height - 0.5;
      el.style.setProperty('--rx', (-yy * 7).toFixed(2) + 'deg'); el.style.setProperty('--ry', (x * 9).toFixed(2) + 'deg');
      el.style.setProperty('--gx', ((x + 0.5) * 100).toFixed(1) + '%'); el.style.setProperty('--gy', ((yy + 0.5) * 100).toFixed(1) + '%');
    });
    el.addEventListener('pointerleave', function () { el.style.setProperty('--rx', '0deg'); el.style.setProperty('--ry', '0deg'); });
  });
})();
