/* Vorschau des Admin-Bereichs: liest Anfragen aus localStorage (siehe leads.js). */
(function () {
  var L = window.omniLeads, app = document.getElementById('admin-app');
  if (!L || !app) return;
  var STATUS = [['neu', 'Neu'], ['bearbeitung', 'In Bearbeitung'], ['erledigt', 'Erledigt']];
  var FIRMEN = ['OMNITEST', 'PELZ', 'BLOCK', 'ANERGA', 'OATG'];
  var TEAM = ['Nicht zugewiesen', 'Vertrieb', 'Marketing', 'Niederlassung'];
  var filt = { firma: '', status: '' };
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function store(all) { localStorage.setItem(L.key, JSON.stringify(all)); }
  function when(iso) { var d = new Date(iso); return d.toLocaleDateString('de-DE') + ' ' + d.toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' }); }

  function render() {
    var all = L.load(), rows = all.filter(function (l) { return (!filt.firma || l.zustaendig === filt.firma) && (!filt.status || l.status === filt.status); });
    var count = function (st) { return all.filter(function (l) { return l.status === st; }).length; };
    app.innerHTML = '<div class="adm-kpi">' + STATUS.map(function (s) { return '<div><b>' + count(s[0]) + '</b><span>' + s[1] + '</span></div>'; }).join('') + '<div><b>' + all.length + '</b><span>Gesamt</span></div></div>' +
      '<div class="adm-filter"><label>Firma<select data-f="firma"><option value="">Alle</option>' + FIRMEN.map(function (f) { return '<option' + (filt.firma === f ? ' selected' : '') + '>' + f + '</option>'; }).join('') + '</select></label>' +
      '<label>Status<select data-f="status"><option value="">Alle</option>' + STATUS.map(function (s) { return '<option value="' + s[0] + '"' + (filt.status === s[0] ? ' selected' : '') + '>' + s[1] + '</option>'; }).join('') + '</select></label></div>' +
      (rows.length ? '<ul class="adm-list">' + rows.map(function (l) {
        var k = l.kontakt || {}, dat = l.daten || {};
        return '<li class="st-' + l.status + '"><div class="adm-top"><span class="adm-typ">' + esc(l.typ) + '</span><span class="adm-firm">' + esc(l.zustaendig) + '</span><time>' + when(l.ts) + '</time></div>' +
          '<div class="adm-body"><div class="adm-who"><b>' + esc(k.name || k.unternehmen || 'Ohne Namen') + '</b>' + (k.unternehmen && k.name ? '<span>' + esc(k.unternehmen) + '</span>' : '') +
          '<a href="mailto:' + esc(k.email) + '">' + esc(k.email) + '</a>' + (k.telefon ? '<a href="tel:' + esc(k.telefon.replace(/[^\d+]/g, '')) + '">' + esc(k.telefon) + '</a>' : '') + '</div>' +
          '<dl>' + Object.keys(dat).filter(function (x) { return x !== 'Antworten' || l.typ !== 'Bedarfs-Check'; }).map(function (x) { return '<dt>' + esc(x) + '</dt><dd>' + esc(dat[x]) + '</dd>'; }).join('') + '</dl>' +
          '<div class="adm-ctl"><label>Status<select data-id="' + l.id + '" data-k="status">' + STATUS.map(function (s) { return '<option value="' + s[0] + '"' + (l.status === s[0] ? ' selected' : '') + '>' + s[1] + '</option>'; }).join('') + '</select></label>' +
          '<label>Zugewiesen<select data-id="' + l.id + '" data-k="team">' + TEAM.map(function (t) { return '<option' + ((l.team || TEAM[0]) === t ? ' selected' : '') + '>' + t + '</option>'; }).join('') + '</select></label></div></div></li>';
      }).join('') + '</ul>' : '<p class="adm-empty">Noch keine Anfragen. Schicken Sie auf der Website den Bedarfs-Check, ein Werkzeug oder das Kontaktformular ab, oder laden Sie die Beispieldaten.</p>');
    app.querySelectorAll('[data-f]').forEach(function (s) { s.addEventListener('change', function () { filt[s.dataset.f] = s.value; render(); }); });
    app.querySelectorAll('[data-id]').forEach(function (s) {
      s.addEventListener('change', function () { var a = L.load(); a.forEach(function (l) { if (l.id === s.dataset.id) l[s.dataset.k] = s.value; }); store(a); render(); });
    });
  }

  document.querySelector('[data-demo]').addEventListener('click', function () {
    var now = Date.now(), demo = [
      { typ: 'Revision planen', zustaendig: 'PELZ', kontakt: { name: 'Beispiel: Max Muster', email: 'max@beispiel.de', telefon: '+49 000 000000' }, daten: { Anlage: 'Beispiel-Kraftwerk', Beginn: 'März 2027', Dauer: '2 bis 6 Wochen', Komponenten: 'Rohrleitungen, Kessel' } },
      { typ: 'Prüfkalender Fahrgeschäfte', zustaendig: 'PELZ', kontakt: { email: 'park@beispiel.de', unternehmen: 'Beispiel-Freizeitpark' }, daten: { Fahrgeschäfte: 'Riesenrad am 15.03.2027 | Achterbahn am 01.04.2027' } },
      { typ: 'Zertifikats-Fristen', zustaendig: 'OATG', kontakt: { email: 'pruefer@beispiel.de' }, daten: { Nachweise: 'Ultraschall (UT), Stufe 2 bis 12.05.2027' } },
      { typ: 'Bedarfs-Check', zustaendig: 'BLOCK', kontakt: { email: 'qs@beispiel.de', unternehmen: 'Beispiel GmbH' }, daten: { Bedarf: 'Schadens- und Werkstoffanalysen' } }
    ].map(function (l, i) { l.id = 'B' + i + now.toString(36).toUpperCase(); l.ts = new Date(now - i * 52e5).toISOString(); l.status = i === 3 ? 'bearbeitung' : 'neu'; return l; });
    store(demo.concat(L.load())); render();
  });
  document.querySelector('[data-csv]').addEventListener('click', function () {
    var q = function (v) { return '"' + String(v == null ? '' : v).replace(/"/g, '""') + '"'; };
    var lines = [['Datum', 'Quelle', 'Firma', 'Status', 'Zugewiesen', 'Name', 'Unternehmen', 'E-Mail', 'Telefon', 'Details'].map(q).join(';')];
    L.load().forEach(function (l) { var k = l.kontakt || {}; lines.push([new Date(l.ts).toLocaleString('de-DE'), l.typ, l.zustaendig, l.status, l.team || '', k.name, k.unternehmen, k.email, k.telefon, Object.keys(l.daten || {}).map(function (x) { return x + ': ' + l.daten[x]; }).join(' | ')].map(q).join(';')); });
    var a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(['﻿' + lines.join('\r\n')], { type: 'text/csv' })); a.download = 'omnitest-anfragen.csv'; document.body.appendChild(a); a.click(); a.remove();
  });
  render();
})();
