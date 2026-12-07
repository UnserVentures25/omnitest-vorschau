/* Bedarfs-Check: fünf Fragen, E-Mail-Schritt, Auswertung. Leistungsdaten kommen aus build.py (window.OMNI). */
(function () {
  var box = document.getElementById('check-app');
  if (!box || !window.OMNI) return;
  var D = window.OMNI;

  var STEPS = [
    { key: 'bedarf', multi: true, q: 'Worum geht es bei Ihnen?', hint: 'Mehrfachauswahl möglich.',
      opts: [
        ['zerstoerungsfreie-werkstoffpruefung', 'Bauteil oder Anlage prüfen, ohne sie zu beschädigen'],
        ['zerstoerende-werkstoffpruefung', 'Werkstoffkennwerte im Labor ermitteln'],
        ['schadens-und-werkstoffanalysen', 'Einen Schaden aufklären'],
        ['materialographie', 'Gefüge und Struktur untersuchen'],
        ['personaldienstleistungen', 'Fach- oder Führungskräfte finden'],
        ['qualifizierung', 'Mitarbeiter aus- oder weiterbilden'],
        ['beratung', 'Audit oder Beratung']
      ] },
    { key: 'branche', q: 'In welcher Branche sind Sie tätig?',
      opts: D.maerkte.map(function (m) { return [m, m]; }).concat([['Andere Branche', 'Andere Branche']]) },
    { key: 'objekt', q: 'Worum geht es konkret?',
      opts: [
        ['Industrieanlagen', 'Industrieanlage (Neubau, Stillstand, laufender Betrieb)'],
        ['Industrieanlagentechnik', 'Anlagentechnik: Druckbehälter, Rohrleitungen, Turbinen, Tanks'],
        ['Hoch- und Tiefbau', 'Bauwerk: Brücke, Stahlkonstruktion, Schornstein, Silo'],
        ['Hebezeuge und Baumaschinen', 'Hebezeug, Baumaschine, Guss- oder Schmiedeteil'],
        ['Kein Bauteil', 'Kein Bauteil, es geht um Personal, Schulung oder Audit']
      ] },
    { key: 'ort', q: 'Wo sitzen Sie oder wo steht die Anlage?',
      opts: [
        ['nrw', 'Nordrhein-Westfalen, Rheinland, Ruhrgebiet'],
        ['nordwest', 'Nordwesten, Raum Emsland'],
        ['berlin', 'Berlin und Ostdeutschland'],
        ['welt', 'Anderswo in Deutschland oder international']
      ] },
    { key: 'zeit', q: 'Wie dringend ist es?',
      opts: [
        ['sofort', 'Sofort, es eilt'],
        ['wochen', 'In den nächsten Wochen'],
        ['planbar', 'Planbar, zum Beispiel zum nächsten Stillstand'],
        ['info', 'Ich informiere mich erst']
      ] }
  ];
  var ORT = {
    nrw: 'Moers, Recklinghausen, Wesseling, Köln und Mülheim an der Ruhr liegen in Ihrer Region.',
    nordwest: 'Das Prüfzentrum in Spelle liegt in Ihrer Region.',
    berlin: 'Der Standort Berlin liegt in Ihrer Region.',
    welt: 'Die Gruppe ist für ihre Kunden weltweit im Einsatz und prüft auch bei Ihnen vor Ort.'
  };
  var ZEIT = {
    sofort: 'Wenn es eilt, rufen Sie am besten direkt an:',
    wochen: 'Für einen Termin in den nächsten Wochen genügt eine kurze Anfrage.',
    planbar: 'Für planbare Einsätze wie Stillstände lohnt sich eine frühe Abstimmung.',
    info: 'Sie können sich in Ruhe einlesen. Die Leistungsseiten sind unten verlinkt.'
  };

  var state = { i: 0, a: {} };
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function label(step, v) { for (var k = 0; k < step.opts.length; k++) if (step.opts[k][0] === v) return step.opts[k][1]; return v; }

  function progress(n) {
    var total = STEPS.length + 1;
    return '<div class="q-prog" role="progressbar" aria-valuemin="0" aria-valuemax="' + total + '" aria-valuenow="' + n + '" aria-label="Fortschritt"><span style="width:' + Math.round(n / total * 100) + '%"></span></div>' +
      '<p class="q-count">Schritt ' + Math.min(n + 1, total) + ' von ' + total + '</p>';
  }

  function renderStep() {
    var s = STEPS[state.i], cur = state.a[s.key] || (s.multi ? [] : null);
    var h = progress(state.i) + '<h3 class="q-title" tabindex="-1">' + esc(s.q) + '</h3>' + (s.hint ? '<p class="q-hint">' + esc(s.hint) + '</p>' : '') + '<div class="q-opts">';
    s.opts.forEach(function (o) {
      var on = s.multi ? cur.indexOf(o[0]) > -1 : cur === o[0];
      h += '<button type="button" class="q-opt" data-v="' + esc(o[0]) + '" aria-pressed="' + on + '"><span class="q-mark" aria-hidden="true"></span>' + esc(o[1]) + '</button>';
    });
    h += '</div><div class="q-nav">' + (state.i ? '<button type="button" class="q-back">← Zurück</button>' : '<span></span>') +
      (s.multi ? '<button type="button" class="btn q-next"' + (cur.length ? '' : ' disabled') + '>Weiter <span class="arr">→</span></button>' : '') + '</div>';
    box.innerHTML = h;
    box.querySelectorAll('.q-opt').forEach(function (b) {
      b.addEventListener('click', function () {
        var v = b.getAttribute('data-v');
        if (s.multi) {
          var arr = state.a[s.key] || []; var k = arr.indexOf(v);
          if (k > -1) arr.splice(k, 1); else arr.push(v);
          state.a[s.key] = arr; b.setAttribute('aria-pressed', k === -1);
          box.querySelector('.q-next').disabled = !arr.length;
        } else { state.a[s.key] = v; next(); }
      });
    });
    var n = box.querySelector('.q-next'); if (n) n.addEventListener('click', next);
    var bk = box.querySelector('.q-back'); if (bk) bk.addEventListener('click', function () { state.i--; renderStep(); focusTitle(); });
  }
  function focusTitle() { var t = box.querySelector('.q-title'); if (t) t.focus({ preventScroll: true }); }
  function next() { state.i++; if (state.i < STEPS.length) renderStep(); else renderGate(); focusTitle(); }

  function renderGate() {
    var n = state.a.bedarf.length;
    box.innerHTML = progress(STEPS.length) +
      '<h3 class="q-title" tabindex="-1">Ihre Auswertung ist fertig</h3>' +
      '<p class="q-hint">' + (n > 1 ? 'Für Ihre ' + n + ' Anliegen haben wir die passenden Leistungen und Ansprechpartner in der Gruppe zusammengestellt.' : 'Wir haben die passende Leistung und den Ansprechpartner in der Gruppe zusammengestellt.') + ' Wohin dürfen wir die Auswertung schicken?</p>' +
      '<form class="q-gate" novalidate>' +
      '<label>E-Mail-Adresse<input id="q-mail" type="email" autocomplete="email" required></label>' +
      '<label>Unternehmen (freiwillig)<input id="q-firma" type="text" autocomplete="organization"></label>' +
      '<label class="check"><input id="q-ok" type="checkbox" required><span>Ich bin einverstanden, dass OMNITEST meine Angaben zur Beantwortung dieser Anfrage verarbeitet. Hinweise in der <a href="datenschutz.html">Datenschutzerklärung</a>.</span></label>' +
      '<p class="q-err" role="alert" hidden></p>' +
      '<div class="q-nav"><button type="button" class="q-back">← Zurück</button><button class="btn" type="submit">Auswertung anzeigen <span class="arr">→</span></button></div></form>';
    var f = box.querySelector('form'), err = box.querySelector('.q-err');
    box.querySelector('.q-back').addEventListener('click', function () { state.i = STEPS.length - 1; renderStep(); focusTitle(); });
    f.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var mail = f.querySelector('#q-mail').value.trim();
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(mail)) { err.textContent = 'Bitte geben Sie eine gültige E-Mail-Adresse ein.'; err.hidden = false; f.querySelector('#q-mail').focus(); return; }
      if (!f.querySelector('#q-ok').checked) { err.textContent = 'Bitte bestätigen Sie die Einwilligung.'; err.hidden = false; return; }
      state.mail = mail; state.firma = f.querySelector('#q-firma').value.trim();
      if (window.omniLeads) {
        var pk = state.a.bedarf.map(function (slug) { return D.services[slug]; });
        window.omniLeads.save({ typ: 'Bedarfs-Check', zustaendig: pk.length ? (/Ausbildung/.test(pk[0].partner.name) ? 'OATG' : pk[0].partner.name.split(' ')[0]) : 'OMNITEST', kontakt: { email: mail, unternehmen: state.firma },
          daten: { Bedarf: pk.map(function (x) { return x.name; }).join(', '), Antworten: JSON.stringify(state.a) } });
      }
      renderResult(); focusTitle();
    });
  }

  function renderResult() {
    var picks = state.a.bedarf.map(function (slug) { return D.services[slug]; });
    var firms = []; picks.forEach(function (p) { if (firms.indexOf(p.partner.name) < 0) firms.push(p.partner.name); });
    var h = '<div class="q-res">' +
      '<p class="eyebrow">Ihre Auswertung</p>' +
      '<h3 class="q-title" tabindex="-1">' + (picks.length > 1 ? 'Alle ' + picks.length + ' Anliegen deckt die Gruppe ab' : 'Dafür ist die Gruppe aufgestellt') + '</h3>' +
      '<div class="q-sum">' +
      '<div><b>' + picks.length + '</b><span>' + (picks.length > 1 ? 'Leistungsbereiche' : 'Leistungsbereich') + '</span></div>' +
      '<div><b>' + firms.length + '</b><span>' + (firms.length > 1 ? 'Unternehmen der Gruppe' : 'Unternehmen der Gruppe') + '</span></div>' +
      '<div><b>1</b><span>Anfrage genügt</span></div></div>' +
      '<div class="q-cards">';
    picks.forEach(function (p, k) {
      h += '<div class="q-card" style="--d:' + k * 90 + 'ms"><span class="code">' + esc(p.code) + '</span><h4>' + esc(p.name) + '</h4><p>' + esc(p.teaser) + '</p>' +
        (p.methods.length ? '<ul>' + p.methods.map(function (m) { return '<li>' + esc(m) + '</li>'; }).join('') + '</ul>' : '') +
        '<p class="q-firm">Zuständig in der Gruppe: <strong>' + esc(p.partner.name) + '</strong></p>' +
        '<a href="' + p.slug + '.html">Zur Leistungsseite →</a></div>';
    });
    h += '</div><div class="q-notes">' +
      '<p><strong>Standort:</strong> ' + esc(ORT[state.a.ort]) + ' <a href="standorte.html">Standorte ansehen</a></p>' +
      '<p><strong>Zeitplan:</strong> ' + esc(ZEIT[state.a.zeit]) + (state.a.zeit === 'sofort' ? ' <a href="tel:+492841173660">+49 2841 173660</a>' : '') + '</p>' +
      '<p><strong>Ihre Angaben:</strong> ' + esc(state.a.branche) + ' · ' + esc(label(STEPS[2], state.a.objekt)) + '</p></div>' +
      '<p class="q-demo">Vorschau: In dieser Fassung wird noch nichts versendet oder gespeichert. Beim Livegang geht die Auswertung an ' + esc(state.mail) + ' und die Anfrage an OMNITEST.</p>' +
      '<div class="q-nav"><button type="button" class="q-back q-again">Neu starten</button><a class="btn" href="#kontakt" id="q-to-form">Mit diesen Angaben anfragen <span class="arr">→</span></a></div></div>';
    box.innerHTML = h;
    box.querySelector('.q-again').addEventListener('click', function () { state = { i: 0, a: {} }; renderStep(); focusTitle(); });
    box.querySelector('#q-to-form').addEventListener('click', function () {
      var ta = document.getElementById('f-nachricht'), m = document.getElementById('f-mail');
      if (m && !m.value) m.value = state.mail;
      if (ta && !ta.value) ta.value = 'Anfrage aus dem Bedarfs-Check\n' +
        'Anliegen: ' + picks.map(function (p) { return p.name; }).join(', ') + '\n' +
        'Branche: ' + state.a.branche + '\nGegenstand: ' + label(STEPS[2], state.a.objekt) + '\n' +
        'Region: ' + label(STEPS[3], state.a.ort) + '\nDringlichkeit: ' + label(STEPS[4], state.a.zeit) +
        (state.firma ? '\nUnternehmen: ' + state.firma : '');
    });
  }

  renderStep();
})();
