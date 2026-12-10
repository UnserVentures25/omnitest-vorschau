/* Anfragen speichern und Werkzeuge (Verfahrens-Finder, Zertifikats-Fristen, Prüfkalender, Revision).
   Vorschau: Anfragen landen nur im localStorage dieses Browsers und erscheinen in admin.html.
   Beim Livegang ersetzt ein POST an den Server die Funktion save(). */
(function () {
  var KEY = 'omni-leads';
  var d = document;

  function load() { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { return []; } }
  function save(lead) {
    var all = load();
    lead.id = 'A' + Date.now().toString(36).toUpperCase();
    lead.ts = new Date().toISOString();
    lead.status = 'neu';
    all.unshift(lead);
    try { localStorage.setItem(KEY, JSON.stringify(all)); } catch (e) { /* Speicher voll oder gesperrt: Vorschau läuft weiter */ }
    return lead;
  }
  // Verteilung laut Fragebogen G. Pelz (10.12.2026): ZfP nach Region (Ost: BLOCK Berlin, sonst PELZ Moers),
  // ZP: BLOCK, Personal: ANERGA, Schulung: OATG. Alles andere entscheidet die QS in der Zentrale.
  function ost(plz) { return /^[01]/.test(plz) || /^(39|98|99)/.test(plz); }
  function route(leistung, plz) {
    plz = String(plz || '').replace(/\D/g, '');
    if (leistung === 'zfp') return plz.length >= 2 && ost(plz) ? 'BLOCK' : 'PELZ';
    return { zp: 'BLOCK', personal: 'ANERGA', schulung: 'OATG' }[leistung] || 'OMNITEST';
  }
  window.omniLeads = { load: load, save: save, route: route, key: KEY };

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function validMail(m) { return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(m); }
  function fmt(dt) { return dt.toLocaleDateString('de-DE', { day: '2-digit', month: '2-digit', year: 'numeric' }); }
  function addMonths(dt, n) { var r = new Date(dt); r.setMonth(r.getMonth() + n); return r; }
  function addDays(dt, n) { var r = new Date(dt); r.setDate(r.getDate() + n); return r; }

  var PREVIEW = '<p class="pv">Vorschau: Noch wird keine E-Mail versendet. Die Anfrage erscheint im Admin-Bereich.</p>';

  function gate(id, text, btn) {
    return '<form class="q-gate t-gate" data-gate="' + id + '" novalidate>' +
      '<p class="q-hint">' + text + '</p>' +
      '<div class="t-row"><label>E-Mail-Adresse<input name="mail" type="email" autocomplete="email" required></label>' +
      '<label>Unternehmen (freiwillig)<input name="firma" type="text" autocomplete="organization"></label></div>' +
      '<label class="check"><input name="ok" type="checkbox" required><span>Ich bin einverstanden, dass OMNITEST meine Angaben zur Beantwortung verarbeitet. Hinweise in der <a href="datenschutz.html">Datenschutzerklärung</a>.</span></label>' +
      '<p class="q-err" role="alert" hidden></p>' +
      '<div class="q-nav"><span></span><button class="btn" type="submit">' + btn + ' <span class="arr">→</span></button></div></form>';
  }
  function bindGate(form, onOk) {
    var err = form.querySelector('.q-err');
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var mail = form.mail.value.trim();
      if (!validMail(mail)) { err.textContent = 'Bitte geben Sie eine gültige E-Mail-Adresse ein.'; err.hidden = false; form.mail.focus(); return; }
      if (!form.ok.checked) { err.textContent = 'Bitte bestätigen Sie die Einwilligung.'; err.hidden = false; return; }
      err.hidden = true;
      onOk({ email: mail, unternehmen: form.firma.value.trim() });
    });
  }

  function ics(events, name) {
    var pad = function (n) { return (n < 10 ? '0' : '') + n; };
    var day = function (dt) { return dt.getFullYear() + pad(dt.getMonth() + 1) + pad(dt.getDate()); };
    var lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//OMNITEST//Werkzeuge//DE', 'CALSCALE:GREGORIAN'];
    events.forEach(function (ev, i) {
      lines.push('BEGIN:VEVENT', 'UID:' + Date.now() + '-' + i + '@omnitest.de', 'DTSTAMP:' + day(new Date()) + 'T000000Z',
        'DTSTART;VALUE=DATE:' + day(ev.date), 'DTEND;VALUE=DATE:' + day(addDays(ev.date, 1)),
        'SUMMARY:' + ev.title.replace(/[,;]/g, ' '), 'DESCRIPTION:' + (ev.desc || '').replace(/[,;]/g, ' '), 'END:VEVENT');
    });
    lines.push('END:VCALENDAR');
    var a = d.createElement('a');
    a.href = URL.createObjectURL(new Blob([lines.join('\r\n')], { type: 'text/calendar' }));
    a.download = name;
    d.body.appendChild(a); a.click(); a.remove();
  }

  /* ---------- Verfahrens-Finder ---------- */
  var M = {
    VT: ['VT', 'Sichtprüfung', 'Direkt oder mit Videoendoskop, auch an schwer zugänglichen Stellen.', 'PELZ'],
    MT: ['MT', 'Magnetpulverprüfung', 'Macht Risse an und dicht unter der Oberfläche ferromagnetischer Werkstoffe sichtbar.', 'PELZ'],
    PT: ['PT', 'Eindringprüfung', 'Zeigt Risse und Poren, die zur Oberfläche offen sind, bei fast allen nicht porösen Werkstoffen.', 'PELZ'],
    ET: ['ET', 'Wirbelstromprüfung', 'Für Oberflächenfehler, Schichtdicken und Leitfähigkeit an elektrisch leitenden Werkstoffen.', 'PELZ'],
    UT: ['UT', 'Ultraschallprüfung', 'Findet Fehler im Volumen und misst Wanddicken, auch mit Phased Array und TOFD.', 'PELZ'],
    UTW: ['UT', 'Ultraschall-Wanddickenmessung', 'Misst Restwanddicken, zum Beispiel bei Korrosion und Abtrag.', 'PELZ'],
    RT: ['RT', 'Durchstrahlungsprüfung', 'Bildet Fehler im Inneren von Schweißnähten und Gussteilen ab, analog oder digital.', 'PELZ'],
    CPR: ['RT-CPR', 'Nahradiographie', 'Durchstrahlung mit kleinem Absperrbereich, damit nebenan weitergearbeitet werden kann.', 'PELZ'],
    DR: ['RT-S', 'Radioskopie', 'Digitale Durchstrahlung mit hohem Durchsatz für Serienteile.', 'BLOCK'],
    PMI: ['PMI', 'Verwechslungsprüfung', 'Bestimmt die Legierung vor Ort mit mobiler Spektralanalyse.', 'PELZ'],
    LT: ['LT', 'Dichtheitsprüfung', 'Mit Vakuum, Saugglocke oder Helium-Lecktest.', 'PELZ'],
    HT: ['HT', 'Mobile Härteprüfung', 'Härte am eingebauten Bauteil, ohne Probe zu entnehmen.', 'PELZ'],
    ZP: ['ZP', 'Mechanisch-technologische Prüfung', 'Zug-, Kerbschlagbiege-, Biege- und Härteprüfung an Proben im Labor.', 'BLOCK'],
    SA: ['SA', 'Schadensanalyse', 'Ursachenermittlung mit Metallographie, REM/EDX und Bericht.', 'BLOCK'],
    MG: ['MG', 'Metallographie', 'Gefüge, Korngröße und Schweißnahtaufbau im Schliffbild, auch vor Ort per Replika.', 'BLOCK']
  };
  var FQ = [
    { k: 'ziel', t: 'Was möchten Sie herausfinden?', o: [['riss', 'Risse an der Oberfläche'], ['volumen', 'Fehler im Inneren, z. B. in Schweißnähten'], ['wand', 'Wanddicke, Korrosion, Abtrag'], ['werkstoff', 'Welcher Werkstoff verbaut ist'], ['dicht', 'Ob etwas dicht ist'], ['kennwert', 'Festigkeit, Härte, Kennwerte'], ['schaden', 'Warum ein Bauteil versagt hat']] },
    { k: 'stoff', t: 'Aus welchem Werkstoff ist das Bauteil?', o: [['ferro', 'Magnetischer Stahl'], ['nichtferro', 'Edelstahl, Aluminium oder andere Metalle'], ['egal', 'Weiß ich nicht']] },
    { k: 'ort', t: 'Wo soll geprüft werden?', o: [['betrieb', 'In einer laufenden Anlage'], ['baustelle', 'Auf einer Baustelle oder im Neubau'], ['labor', 'Im Labor, wir schicken Teile ein'], ['serie', 'Viele gleiche Teile in Serie']] },
    { k: 'probe', t: 'Darf eine Probe entnommen werden?', o: [['nein', 'Nein, das Bauteil muss intakt bleiben'], ['ja', 'Ja, eine Probe ist möglich']] }
  ];
  function finderResult(a) {
    var r = [];
    switch (a.ziel) {
      case 'riss': r = a.stoff === 'ferro' ? ['MT', 'PT', 'VT'] : a.stoff === 'nichtferro' ? ['PT', 'ET', 'VT'] : ['PT', 'MT', 'ET']; break;
      case 'volumen': r = a.ort === 'serie' ? ['DR', 'UT', 'RT'] : a.ort === 'baustelle' ? ['UT', 'CPR', 'RT'] : ['UT', 'RT']; break;
      case 'wand': r = ['UTW', 'VT']; break;
      case 'werkstoff': r = a.probe === 'ja' ? ['PMI', 'ZP'] : ['PMI']; break;
      case 'dicht': r = ['LT', 'VT']; break;
      case 'kennwert': r = a.probe === 'ja' ? ['ZP', 'MG'] : ['HT', 'MG']; break;
      case 'schaden': r = ['SA', 'MG', 'VT']; break;
    }
    if (a.ziel !== 'schaden' && a.ziel !== 'kennwert' && a.probe === 'ja' && a.ort === 'labor' && r.indexOf('MG') < 0) r.push('MG');
    return r.map(function (k) { return M[k]; });
  }
  function finder(box) {
    var st = { i: 0, a: {} };
    function step() {
      var q = FQ[st.i];
      box.innerHTML = '<div class="q-prog"><span style="width:' + (st.i / FQ.length * 100) + '%"></span></div><p class="q-count">Frage ' + (st.i + 1) + ' von ' + FQ.length + '</p>' +
        '<h3 class="q-title" tabindex="-1">' + q.t + '</h3><div class="q-opts">' +
        q.o.map(function (o) { return '<button type="button" class="q-opt" aria-pressed="' + (st.a[q.k] === o[0]) + '" data-v="' + o[0] + '"><span class="q-mark"></span>' + o[1] + '</button>'; }).join('') +
        '</div><div class="q-nav">' + (st.i ? '<button type="button" class="q-back">← Zurück</button>' : '<span></span>') + '<span></span></div>';
      box.querySelectorAll('.q-opt').forEach(function (b) {
        b.addEventListener('click', function () { st.a[q.k] = b.dataset.v; st.i++; st.i < FQ.length ? step() : gateStep(); focus(); });
      });
      var back = box.querySelector('.q-back'); if (back) back.addEventListener('click', function () { st.i--; step(); focus(); });
    }
    function gateStep() {
      box.innerHTML = '<div class="q-prog"><span style="width:100%"></span></div><h3 class="q-title" tabindex="-1">Ihr Ergebnis ist fertig</h3>' +
        gate('finder', 'Wohin dürfen wir die Empfehlung mit den passenden Ansprechpartnern schicken?', 'Ergebnis anzeigen');
      bindGate(box.querySelector('form'), function (k) {
        var res = finderResult(st.a);
        save({ typ: 'Verfahrens-Finder', zustaendig: res[0][3], kontakt: k, daten: { Antworten: FQ.map(function (q) { var o = q.o.filter(function (x) { return x[0] === st.a[q.k]; })[0]; return q.t + ' ' + (o ? o[1] : ''); }).join(' | '), Empfehlung: res.map(function (m) { return m[0]; }).join(', ') } });
        result(res);
      });
    }
    function result(res) {
      box.innerHTML = '<p class="eyebrow">Ihre Empfehlung</p><h3 class="q-title" tabindex="-1">Diese Verfahren kommen infrage</h3><div class="q-cards">' +
        res.map(function (m, i) { return '<div class="q-card" style="--d:' + i * 90 + 'ms"><span class="code">' + m[0] + '</span><h4>' + m[1] + '</h4><p>' + m[2] + '</p><p class="q-firm">Zuständig: <strong>' + m[3] + '</strong></p></div>'; }).join('') +
        '</div><p class="q-notes">Erste Orientierung. Welches Verfahren nach Norm und Bauteil gilt, legen unsere Prüfaufsichten mit Ihnen fest.</p>' + PREVIEW +
        '<div class="q-nav"><button type="button" class="q-back">Neu starten</button><a class="btn" href="index.html#kontakt">Prüfung anfragen <span class="arr">→</span></a></div>';
      box.querySelector('.q-back').addEventListener('click', function () { st = { i: 0, a: {} }; step(); focus(); });
    }
    function focus() { var t = box.querySelector('.q-title'); if (t) t.focus({ preventScroll: true }); }
    step();
  }

  /* ---------- Zertifikats-Fristen (ISO 9712, Strahlenschutz, ADR) ---------- */
  var ART = [['UT', 'Ultraschall (UT)'], ['RT', 'Durchstrahlung (RT)'], ['MT', 'Magnetpulver (MT)'], ['PT', 'Eindring (PT)'], ['VT', 'Sichtprüfung (VT)'], ['ET', 'Wirbelstrom (ET)'], ['LT', 'Dichtheit (LT)'], ['SS', 'Fachkunde Strahlenschutz'], ['ADR', 'ADR-Bescheinigung']];
  function fristen(box) {
    var rows = [];
    box.innerHTML = '<form class="fr-add" novalidate><label>Nachweis<select name="art">' + ART.map(function (a) { return '<option value="' + a[0] + '">' + a[1] + '</option>'; }).join('') + '</select></label>' +
      '<label>Stufe<select name="stufe"><option>1</option><option selected>2</option><option>3</option><option value="">entfällt</option></select></label>' +
      '<label>Ausgestellt am<input name="datum" type="date" required></label><button class="btn" type="submit">Hinzufügen</button></form>' +
      '<p class="q-err" role="alert" hidden></p><div class="fr-list"></div><div class="fr-out"></div>';
    var f = box.querySelector('.fr-add'), list = box.querySelector('.fr-list'), out = box.querySelector('.fr-out'), err = box.querySelector('.q-err');
    f.art.addEventListener('change', function () { var iso = ['SS', 'ADR'].indexOf(f.art.value) < 0; f.stufe.disabled = !iso; if (!iso) f.stufe.value = ''; else if (!f.stufe.value) f.stufe.value = '2'; });
    f.addEventListener('submit', function (ev) {
      ev.preventDefault();
      if (!f.datum.value) { err.textContent = 'Bitte das Ausstellungsdatum eintragen.'; err.hidden = false; return; }
      err.hidden = true;
      var start = new Date(f.datum.value + 'T12:00:00'), ende = addMonths(start, 60), iso = ['SS', 'ADR'].indexOf(f.art.value) < 0;
      var name = ART.filter(function (a) { return a[0] === f.art.value; })[0][1] + (iso && f.stufe.value ? ', Stufe ' + f.stufe.value : '');
      rows.push({ name: name, iso: iso, start: start, ende: ende, fenster: addMonths(ende, -6) });
      render();
    });
    function render() {
      var now = new Date();
      rows.sort(function (a, b) { return a.ende - b.ende; });
      list.innerHTML = rows.length ? '<ul class="fr-rows">' + rows.map(function (r, i) {
        var total = r.ende - r.start, pos = Math.min(1, Math.max(0, (now - r.start) / total)), win = (r.fenster - r.start) / total;
        var stat = now > r.ende ? ['abgelaufen', 'Abgelaufen am ' + fmt(r.ende)] : now >= r.fenster ? ['offen', 'Jetzt verlängern, gültig bis ' + fmt(r.ende)] : ['ok', 'Gültig bis ' + fmt(r.ende)];
        return '<li class="' + stat[0] + '"><div class="fr-h"><b>' + esc(r.name) + '</b><span>' + stat[1] + '</span><button type="button" class="fr-del" data-i="' + i + '" aria-label="' + esc(r.name) + ' entfernen">×</button></div>' +
          '<div class="fr-bar" aria-hidden="true"><i class="win" style="left:' + win * 100 + '%"></i><i class="now" style="left:' + pos * 100 + '%"></i></div>' +
          '<p class="fr-meta">' + (r.iso ? 'Antrag möglich ab ' : 'Auffrischung planen ab ') + fmt(r.fenster) + '</p></li>';
      }).join('') + '</ul>' : '';
      list.querySelectorAll('.fr-del').forEach(function (b) { b.addEventListener('click', function () { rows.splice(+b.dataset.i, 1); render(); }); });
      if (!rows.length) { out.innerHTML = ''; return; }
      out.innerHTML = '<div class="fr-cta"><button type="button" class="btn ghost" data-ics>Termine in den Kalender</button><a class="btn ghost" href="https://buchung.oatg.de/" rel="noopener">Kurs bei der Akademie buchen ↗</a></div>' +
        gate('fristen', 'Sollen wir Sie rechtzeitig erinnern und den passenden Kurs vorschlagen?', 'Erinnerung aktivieren');
      out.querySelector('[data-ics]').addEventListener('click', function () {
        ics(rows.map(function (r) { return { date: r.fenster, title: 'Verlängerung vorbereiten: ' + r.name, desc: 'Gültig bis ' + fmt(r.ende) + '. Kurse: buchung.oatg.de' }; }), 'omnitest-fristen.ics');
      });
      bindGate(out.querySelector('form'), function (k) {
        save({ typ: 'Zertifikats-Fristen', zustaendig: 'OATG', kontakt: k, daten: { Nachweise: rows.map(function (r) { return r.name + ' bis ' + fmt(r.ende); }).join(' | ') } });
        out.innerHTML = '<div class="t-done"><h3 class="q-title" tabindex="-1">Erinnerung aktiviert</h3><p>Wir melden uns vor dem ersten Termin am ' + fmt(rows[0].fenster) + ' mit passenden Kursterminen.</p>' + PREVIEW + '</div>';
      });
    }
  }

  /* ---------- Prüfkalender Fahrgeschäfte ---------- */
  function kalender(box) {
    var rows = [];
    box.innerHTML = '<form class="fr-add" novalidate><label class="grow">Fahrgeschäft<input name="name" type="text" placeholder="z. B. Riesenrad, Achterbahn" required></label>' +
      '<label>Nächste Prüfung<input name="datum" type="date" required></label>' +
      '<label>Erinnern<select name="vorlauf"><option value="4">4 Wochen vorher</option><option value="8" selected>8 Wochen vorher</option><option value="12">12 Wochen vorher</option></select></label>' +
      '<button class="btn" type="submit">Hinzufügen</button></form><p class="q-err" role="alert" hidden></p><div class="fr-list"></div><div class="fr-out"></div>';
    var f = box.querySelector('.fr-add'), list = box.querySelector('.fr-list'), out = box.querySelector('.fr-out'), err = box.querySelector('.q-err');
    f.addEventListener('submit', function (ev) {
      ev.preventDefault();
      if (!f.name.value.trim() || !f.datum.value) { err.textContent = 'Bitte Fahrgeschäft und Datum eintragen.'; err.hidden = false; return; }
      err.hidden = true;
      var dt = new Date(f.datum.value + 'T12:00:00');
      rows.push({ name: f.name.value.trim(), datum: dt, erinnerung: addDays(dt, -7 * +f.vorlauf.value) });
      f.name.value = ''; render();
    });
    function render() {
      rows.sort(function (a, b) { return a.datum - b.datum; });
      list.innerHTML = rows.length ? '<ul class="fr-rows">' + rows.map(function (r, i) {
        return '<li class="ok"><div class="fr-h"><b>' + esc(r.name) + '</b><span>Prüfung am ' + fmt(r.datum) + '</span><button type="button" class="fr-del" data-i="' + i + '" aria-label="' + esc(r.name) + ' entfernen">×</button></div><p class="fr-meta">Erinnerung am ' + fmt(r.erinnerung) + '</p></li>';
      }).join('') + '</ul>' : '';
      list.querySelectorAll('.fr-del').forEach(function (b) { b.addEventListener('click', function () { rows.splice(+b.dataset.i, 1); render(); }); });
      if (!rows.length) { out.innerHTML = ''; return; }
      out.innerHTML = '<div class="fr-cta"><button type="button" class="btn ghost" data-ics>Termine in den Kalender</button></div>' +
        gate('kalender', 'Sollen wir Sie erinnern und rechtzeitig einen Prüftermin anbieten?', 'Erinnerung aktivieren');
      out.querySelector('[data-ics]').addEventListener('click', function () {
        var ev = [];
        rows.forEach(function (r) { ev.push({ date: r.erinnerung, title: 'Prüfung vorbereiten: ' + r.name, desc: 'Prüftermin am ' + fmt(r.datum) }); ev.push({ date: r.datum, title: 'Prüfung: ' + r.name, desc: 'OMNITEST Gruppe' }); });
        ics(ev, 'omnitest-pruefkalender.ics');
      });
      bindGate(out.querySelector('form'), function (k) {
        save({ typ: 'Prüfkalender Fahrgeschäfte', zustaendig: 'PELZ', kontakt: k, daten: { Fahrgeschäfte: rows.map(function (r) { return r.name + ' am ' + fmt(r.datum); }).join(' | ') } });
        out.innerHTML = '<div class="t-done"><h3 class="q-title" tabindex="-1">Erinnerung aktiviert</h3><p>Wir melden uns am ' + fmt(rows[0].erinnerung) + ' und bieten Ihnen einen Termin an.</p>' + PREVIEW + '</div>';
      });
    }
  }

  /* ---------- Revision planen ---------- */
  var KOMP = ['Rohrleitungen', 'Kessel', 'Turbinen', 'Wärmetauscher', 'Behälter', 'Kohlemühlen', 'Stahlbau', 'Noch offen'];
  function revision(box) {
    box.innerHTML = '<form class="rev" novalidate>' +
      '<label>Anlage und Standort<input name="anlage" type="text" placeholder="z. B. GuD-Kraftwerk, Ort" required></label>' +
      '<label>Revision ab<input name="ab" type="month" required></label>' +
      '<label>Dauer<select name="dauer"><option>bis 2 Wochen</option><option selected>2 bis 6 Wochen</option><option>länger als 6 Wochen</option><option>noch offen</option></select></label>' +
      '<fieldset class="full"><legend>Komponenten</legend><div class="chips">' + KOMP.map(function (k) { return '<label><input type="checkbox" name="komp" value="' + k + '"><span>' + k + '</span></label>'; }).join('') + '</div></fieldset>' +
      '<label>Ansprechpartner<input name="name" type="text" autocomplete="name" required></label>' +
      '<label>Telefon (für Rückfragen)<input name="tel" type="tel" autocomplete="tel"></label>' +
      '<label class="full">E-Mail-Adresse<input name="mail" type="email" autocomplete="email" required></label>' +
      '<label class="full check"><input name="ok" type="checkbox" required><span>Ich bin einverstanden, dass OMNITEST meine Angaben zur Beantwortung verarbeitet. Hinweise in der <a href="datenschutz.html">Datenschutzerklärung</a>.</span></label>' +
      '<p class="q-err full" role="alert" hidden></p><div class="full"><button class="btn" type="submit">Prüfkonzept anfragen <span class="arr">→</span></button></div></form>';
    var f = box.querySelector('form'), err = f.querySelector('.q-err');
    f.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var miss = !f.anlage.value.trim() ? 'Bitte Anlage und Standort angeben.' : !f.ab.value ? 'Bitte den Beginn der Revision angeben.' : !f.name.value.trim() ? 'Bitte einen Ansprechpartner angeben.' : !validMail(f.mail.value.trim()) ? 'Bitte eine gültige E-Mail-Adresse angeben.' : !f.ok.checked ? 'Bitte bestätigen Sie die Einwilligung.' : '';
      if (miss) { err.textContent = miss; err.hidden = false; return; }
      var komp = [].slice.call(f.querySelectorAll('[name=komp]:checked')).map(function (c) { return c.value; });
      var ab = new Date(f.ab.value + '-01T12:00:00');
      save({ typ: 'Revision planen', zustaendig: 'PELZ', kontakt: { name: f.name.value.trim(), email: f.mail.value.trim(), telefon: f.tel.value.trim() },
        daten: { Anlage: f.anlage.value.trim(), Beginn: ab.toLocaleDateString('de-DE', { month: 'long', year: 'numeric' }), Dauer: f.dauer.value, Komponenten: komp.join(', ') || 'keine Angabe' } });
      var wochen = Math.round((ab - new Date()) / 6048e5);
      box.innerHTML = '<div class="t-done"><h3 class="q-title" tabindex="-1">Danke, Ihre Anfrage ist da</h3><p>' + (wochen > 0 ? 'Bis zum Beginn sind es etwa ' + wochen + ' Wochen. ' : '') + 'Wir melden uns mit einem Vorschlag für Verfahren, Personal und Ablauf.</p>' + PREVIEW + '</div>';
      box.querySelector('.q-title').focus({ preventScroll: true });
    });
  }

  /* ---------- Förder-Check (OATG). Inhalte laut oatg.de/faq ---------- */
  var GQ = [
    { k: 'lage', t: 'Was trifft auf Sie zu?', o: [['arbeitslos', 'Ich bin arbeitslos oder arbeitsuchend gemeldet'], ['beschaeftigt', 'Ich bin angestellt und möchte mich weiterbilden'], ['reha', 'Ich orientiere mich nach Unfall oder Krankheit beruflich neu'], ['firma', 'Ich bin Arbeitgeber und möchte Mitarbeiter qualifizieren']] },
    { k: 'ziel', t: 'Was haben Sie vor?', o: [['umschulung', 'Umschulung zum Werkstoffprüfer (IHK), 28 Monate'], ['euro', 'Weiterbildung zum Euromaterialprüfer, 6 Monate'], ['kurs', 'Einzelkurs, Erneuerung oder Rezertifizierung']] },
    { k: 'vor', t: 'Haben Sie einen Hauptschulabschluss oder einen vergleichbaren Abschluss und sprechen Deutsch in Wort und Schrift?', o: [['ja', 'Ja'], ['unsicher', 'Nicht sicher']] }
  ];
  var WEG = {
    arbeitslos: ['Bildungsgutschein', 'Agentur für Arbeit, Jobcenter und kommunale Träger übernehmen mit einem Bildungsgutschein bis zu 100 % der Kosten. OATG ist nach AZAV zertifiziert und erfüllt damit die Fördervoraussetzung.', 'Vereinbaren Sie einen Termin bei Ihrer Agentur für Arbeit oder Ihrem Jobcenter und nennen Sie die Maßnahme bei OATG.'],
    beschaeftigt: ['WeGebAU, Kurzarbeit und Qualifizierung', 'Sonderprogramme der Bundesagentur für Arbeit und der Bundesregierung zur Förderung von Arbeitnehmern und Unternehmen.', 'Sprechen Sie Ihren Arbeitgeber und die Agentur für Arbeit an. Welche Unterlagen nötig sind, klärt OATG mit Ihnen im Beratungsgespräch.'],
    firma: ['WeGebAU, Kurzarbeit und Qualifizierung', 'Sonderprogramme der Bundesagentur für Arbeit und der Bundesregierung zur Förderung von Arbeitnehmern und Unternehmen.', 'Wenden Sie sich an den Arbeitgeber-Service der Agentur für Arbeit. Welche Maßnahme zu Ihren Mitarbeitern passt, klärt OATG mit Ihnen im Beratungsgespräch.'],
    reha: ['Berufliche Rehabilitation', 'Teilhabe am Arbeitsleben: Förderung durch Berufsgenossenschaften, Unfallversicherungen und Rentenversicherungen möglich.', 'Sprechen Sie Ihren Reha-Träger an, zum Beispiel Berufsgenossenschaft oder Rentenversicherung, und nennen Sie die Maßnahme bei OATG.']
  };
  var ZIEL = {
    umschulung: ['Umschulung Werkstoffprüfer (IHK) Systemtechnik', '28 Monate Vollzeit, je zur Hälfte Theorie und Praxis, mit Praktika in Industrieunternehmen. Abschluss: Facharbeiterbrief der IHK und Prüfungsnachweise nach DIN EN ISO 9712 in PT, MT und VT (Stufe 2) sowie RT, UT und ET (Stufe 1 und 2). Dazu ADR-Schulungsbescheinigung, Fachkunde im Strahlenschutz und SCC-Zertifikat.'],
    euro: ['Weiterbildung Euromaterialprüfer', '6 Monate Vollzeit mit modularem Einstieg. Nach jedem Verfahren eine Qualifizierungsprüfung: PT, MT und VT (Stufe 2) sowie RT, UT und ET (Stufe 1 und 2). Dazu ADR-Schulungsbescheinigung, Fachkunde im Strahlenschutz und SCC-Zertifikat.'],
    kurs: ['Einzelkurse und Rezertifizierungen', 'Ob ein Einzelkurs gefördert werden kann, hängt vom Einzelfall ab und klärt OATG im Beratungsgespräch. Termine und Buchung finden Sie im Buchungsportal.']
  };
  function foerder(box) {
    var st = { i: 0, a: {} };
    function step() {
      var q = GQ[st.i];
      box.innerHTML = '<div class="q-prog"><span style="width:' + (st.i / GQ.length * 100) + '%"></span></div><p class="q-count">Frage ' + (st.i + 1) + ' von ' + GQ.length + '</p>' +
        '<h3 class="q-title" tabindex="-1">' + q.t + '</h3><div class="q-opts">' +
        q.o.map(function (o) { return '<button type="button" class="q-opt" aria-pressed="' + (st.a[q.k] === o[0]) + '" data-v="' + o[0] + '"><span class="q-mark"></span>' + o[1] + '</button>'; }).join('') +
        '</div><div class="q-nav">' + (st.i ? '<button type="button" class="q-back">← Zurück</button>' : '<span></span>') + '<span></span></div>';
      box.querySelectorAll('.q-opt').forEach(function (b) {
        b.addEventListener('click', function () { st.a[q.k] = b.dataset.v; st.i++; st.i < GQ.length ? step() : result(); box.querySelector('.q-title').focus({ preventScroll: true }); });
      });
      var back = box.querySelector('.q-back'); if (back) back.addEventListener('click', function () { st.i--; step(); });
    }
    function result() {
      var w = WEG[st.a.lage], z = ZIEL[st.a.ziel];
      box.innerHTML = '<p class="eyebrow">Ihre Orientierung</p><h3 class="q-title" tabindex="-1">Möglicher Förderweg: ' + w[0] + '</h3><div class="q-cards">' +
        '<div class="q-card"><span class="code">Förderung</span><h4>' + w[0] + '</h4><p>' + w[1] + '</p></div>' +
        '<div class="q-card" style="--d:90ms"><span class="code">Maßnahme</span><h4>' + z[0] + '</h4><p>' + z[1] + (st.a.ziel === 'kurs' ? ' <a href="https://buchung.oatg.de" rel="noopener">buchung.oatg.de ↗</a>' : '') + '</p></div>' +
        '<div class="q-card" style="--d:180ms"><span class="code">Nächster Schritt</span><h4>So geht es weiter</h4><p>' + w[2] + '</p></div></div>' +
        (st.a.vor === 'unsicher' ? '<p class="q-hint">Zugangsvoraussetzungen laut OATG: Hauptschulabschluss oder vergleichbar, Grundkenntnisse in Mathematik, Interesse an Technik, ausreichendes Sehvermögen nach DIN EN ISO 9712, trägerinterner Eignungstest, Deutsch in Wort und Schrift. Offene Fragen klären wir im Gespräch.</p>' : '') +
        '<p class="q-hint">Eine unverbindliche Orientierung. Ob und in welcher Höhe gefördert wird, entscheidet die zuständige Stelle.</p>' +
        '<div class="f-out">' + gate('foerder', 'Sollen wir Sie zu Förderung und Starttermin beraten? OATG meldet sich bei Ihnen.', 'Beratung anfragen') + '</div>' +
        '<div class="q-nav"><button type="button" class="q-back">↺ Neu starten</button><span></span></div>';
      box.querySelector('.q-back').addEventListener('click', function () { st = { i: 0, a: {} }; step(); });
      var out = box.querySelector('.f-out');
      bindGate(out.querySelector('form'), function (k) {
        save({ typ: 'Förder-Check', zustaendig: 'OATG', kontakt: k, daten: { Situation: GQ[0].o.filter(function (o) { return o[0] === st.a.lage; })[0][1], Vorhaben: z[0], 'Förderweg': w[0], Voraussetzungen: st.a.vor === 'ja' ? 'erfüllt' : 'nicht sicher' } });
        out.innerHTML = '<div class="t-done"><h3 class="q-title" tabindex="-1">Anfrage angekommen</h3><p>OATG meldet sich bei Ihnen zu Förderung und Starttermin.</p>' + PREVIEW + '</div>';
      });
    }
    step();
  }

  var TOOLS = { finder: finder, fristen: fristen, kalender: kalender, revision: revision, foerder: foerder };
  function init() {
    d.querySelectorAll('[data-tool]').forEach(function (box) { var fn = TOOLS[box.dataset.tool]; if (fn) fn(box); });
    var kf = d.querySelector('#kontaktformular');
    if (kf) kf.addEventListener('submit', function () {
      var v = function (id) { var el = d.getElementById(id); return el ? el.value.trim() : ''; };
      if (!validMail(v('f-mail')) || !v('f-tel') || !v('f-nachricht') || !d.getElementById('f-ds').checked) return;
      var ls = d.getElementById('f-leistung'), lt = ls && ls.value ? ls.options[ls.selectedIndex].text : 'nicht angegeben';
      save({ typ: 'Kontaktformular', zustaendig: route(ls ? ls.value : '', v('f-plz')), kontakt: { name: (v('f-vorname') + ' ' + v('f-nachname')).trim(), email: v('f-mail'), telefon: v('f-tel') }, daten: { Anliegen: lt, 'PLZ Einsatzort': v('f-plz') || '–', Nachricht: v('f-nachricht'), 'Rückruf': v('f-zeit') || 'egal' } });
    });
  }
  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', init); else init();
})();
