#!/usr/bin/env python3
"""Erzeugt die statische Vorschau der überarbeiteten omnitest.de. Aufruf: python3 build.py"""
import html, json, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://www.omnitest.de/"
e = html.escape


def ul(items, cls=""):
    return '<ul%s>%s</ul>' % (' class="%s"' % cls if cls else "", "".join("<li>%s</li>" % e(i) for i in items))


SCAN = """<div class="scan" aria-hidden="true"><span><i style="font-style:normal">UT · A-Bild</i><i style="font-style:normal">Rückwandecho</i></span>
<svg viewBox="0 0 320 96"><g stroke="#2b4a6d" stroke-width="1" fill="none"><path d="M0 24H320M0 48H320M0 72H320M40 0V96M80 0V96M120 0V96M160 0V96M200 0V96M240 0V96M280 0V96"/></g>
<rect class="gate" x="146" y="34" width="26" height="3" fill="#7fe0a8"/>
<polyline class="trace" fill="none" stroke="#f7a326" stroke-width="2" stroke-linejoin="round" points="0,88 14,88 18,10 23,88 27,60 31,88 36,78 40,88 118,88 122,84 126,88 150,88 154,52 158,88 162,76 166,88 236,88 240,85 244,88 262,88 266,22 271,88 275,66 279,88 284,80 288,88 320,88"/></svg></div>"""

NAV = [("Bedarfs-Check", "index.html#check"), ("Leistungen", "index.html#leistungen"), ("Unternehmen", "index.html#unternehmen"), ("Märkte", "index.html#maerkte"),
       ("Standorte", "index.html#standorte"), ("Akademie", "ausbildung-weiterbildung.html")]

SERVICES = [
    dict(slug="zerstoerungsfreie-werkstoffpruefung", code="ZfP", name="Zerstörungsfreie Werkstoffprüfung",
         teaser="Ultraschall, Radiographie, Wirbelstrom, Magnetpulver- und Eindringprüfung. Bei Ihnen vor Ort oder in unseren Prüfhallen.",
         title="Zerstörungsfreie Werkstoffprüfung (ZfP) | OMNITEST",
         desc="Zerstörungsfreie Werkstoffprüfung vor Ort oder in Prüfhallen in Moers, Recklinghausen, Köln, Siegen, Spelle und Berlin. Personal zertifiziert nach DIN EN ISO 9712 und ASNT.",
         img=("zfp.jpg", "Prüfer mit Schutzhelm bei einer Prüfung an einer Industrieanlage"),
         paras=["Ob bei Ihnen vor Ort oder in unseren Prüfhallen und Laboren in Moers, Recklinghausen, Köln, Siegen, Spelle und Berlin: Im Bereich der zerstörungsfreien Werkstoffprüfung bieten wir speziell auf Sie zugeschnittene Angebotspakete für ein Höchstmaß an Effizienz und Flexibilität.",
                "Unsere Mitarbeiter sind zertifiziert nach DIN EN ISO 9712 und ASNT sowie nach den Regeln der SCC (Sicherheits Certifikat Contraktoren). Neben den Volumenprüfverfahren wie Ultraschallprüfung und Durchstrahlungsprüfung führen unsere Mitarbeiter Oberflächenprüfverfahren durch, wie zum Beispiel Sichtprüfung, Eindringprüfung und Magnetpulverprüfung."],
         groups=["zfp"], partner="pelz"),
    dict(slug="zerstoerende-werkstoffpruefung", code="ZP", name="Zerstörende Werkstoffprüfung",
         teaser="Zug-, Druck-, Biege- und Kerbschlagbiegeversuch, Härteprüfung und Korrosionsversuche in unseren Laboren.",
         title="Zerstörende Werkstoffprüfung im Labor | OMNITEST",
         desc="Zugversuch, Druckversuch, Biegeversuch, Kerbschlagbiegeversuch, Härteprüfung, Korrosionsversuche und OES. Durchgeführt von Werkstoffwissenschaftlern und Metallographen.",
         img=("zp.jpg", "Turbinenläufer in einer Werkhalle"),
         paras=["Die zerstörende Werkstoffprüfung ermöglicht Einblicke in die grundlegenden Eigenschaften von Materialien und Bauteilen. Alle Prüfungen werden in unseren Laboren durch Werkstoffwissenschaftler und Metallographen durchgeführt und bewertet.",
                "Unsere Labore bieten folgende Untersuchungsmethoden: Zugversuch, Druckversuch, Biegeversuch, Kerbschlagbiegeversuch, Härteprüfungen, Korrosionsversuche sowie die optische Funkenemissionsspektrometrie (OES).",
                "Mit unseren Untersuchungsmöglichkeiten unterstützen wir Sie gerne bei Neuentwicklungen und Serienprüfungen."],
         groups=["zp"], partner="block"),
    dict(slug="schadens-und-werkstoffanalysen", code="SA", name="Schadens- und Werkstoffanalysen",
         teaser="Ursachenforschung bei Bauteil- und Anlagenschäden, vom Prüfplan bis zum Schadensbericht.",
         title="Schadensanalyse und Werkstoffanalyse | OMNITEST",
         desc="Schadens- und Werkstoffanalysen bei Bauteilversagen: Prüfplan, Ermittlung der Schadensursache und Schadensbericht durch erfahrene Werkstoffprüfer und Werkstoffwissenschaftler.",
         img=None,
         paras=["Bei Bauteilversagen ist die Suche nach der Schadensursache der wesentliche Faktor, um zukünftig einen gesicherten Weiterbetrieb der Produktion oder der Anlage zu gewährleisten.",
                "Unser Team aus erfahrenen Werkstoffprüfer:innen und Werkstoffwissenschaftler:innen sowie unser fachliches Netzwerk helfen Ihnen bei der Ursachenforschung im Falle eines Bauteil- oder Anlagenschadens. Zum Einsatz kommen unterstützend die Röntgenfluoreszenzanalyse (REM) und die optische Funkenemissionsspektrometrie (OES)."],
         groups=["analyse"], partner="block"),
    dict(slug="materialographie", code="MG", name="Materialographie",
         teaser="Gefüge- und Strukturuntersuchungen im Labor und mobil mit ambulanter Metallographie.",
         title="Materialographie und Metallographie | OMNITEST",
         desc="Gefüge- und Strukturuntersuchungen an Werkstoffen, Bauteilen und Anlagentechnik: Metallographie im Labor und ambulante Metallographie (Replikatechnik) im Feld.",
         img=None,
         paras=["Mit Hilfe verschiedener Methoden führen wir Gefüge- und Strukturuntersuchungen an Werkstoffen, Bauteilen und Anlagentechnik durch.",
                "Dabei kommen in der Metallographie labortechnische mikroskopische Verfahren inklusive der entsprechenden Probenpräparation zum Einsatz. Im Feld werden mobile Methoden zur Ermittlung von Hinweisen zu Gefügeveränderungen mittels ambulanter Metallographie (Replikatechnik) eingesetzt.",
                "Im Bereich der Materialographie bieten wir speziell auf Sie zugeschnittene Angebotspakete für ein Höchstmaß an Effizienz und Flexibilität. Unsere Labore in Berlin verfügen über ausreichend Serienkapazitäten."],
         groups=["materialographie"], partner="pelz"),
    dict(slug="personaldienstleistungen", code="HR", name="Personaldienstleistungen",
         teaser="Fach- und Führungskräfte zur Festeinstellung oder kurzfristig zum Abbau von Auftragsspitzen.",
         title="Personaldienstleistungen und Recruiting | OMNITEST",
         desc="Rekrutierung von Fach- und Führungskräften, Vermittlung zur Festeinstellung und kurzfristige Unterstützung im gewerblichen, technischen und kaufmännischen Bereich.",
         img=("personal.jpg", "Mitarbeiterin in einem Büro, im Hintergrund ein Team bei der Arbeit"),
         paras=["Wir rekrutieren gezielt Fach- und Führungskräfte und vermitteln Bewerber direkt zur Festeinstellung für Ihr Unternehmen. Sicherheit, Qualität, Professionalität und Diskretion nehmen einen hohen Stellenwert ein. Alle Schritte des Rekrutierungs- und Bewerbermanagements übernehmen wir gerne für Sie: von der Zieldefinition über die Vorauswahl bis hin zur Präsentation des Kandidaten bei Ihnen vor Ort. Sie entscheiden sich für die geeignete Person.",
                "Wir stellen das richtige Talent für Sie, ganz egal, ob Sie strategische Besetzungen tätigen wollen oder die kurzfristige Unterstützung zum Abbau von Auftragsspitzen benötigen. Wir sind flexibel, weil wir auf einen Pool von zuverlässigen und top motivierten Mitarbeitern und auf ein Netzwerk von Experten zurückgreifen können, die Sie gerne unterstützen im gewerblichen, technischen oder im kaufmännischen Bereich."],
         groups=[], partner="anerga"),
    dict(slug="qualifizierung", code="QS", name="Qualifizierung",
         teaser="Geförderte Fortbildungen, modulare Weiterbildungen und IHK-anerkannte Umschulungen in Mülheim an der Ruhr.",
         title="Qualifizierung in der Werkstoffprüfung | OMNITEST",
         desc="OMNITEST Ausbildung und Training GmbH: geförderte Fortbildungen, modulare Weiterbildungen, IHK-anerkannte Umschulungen und Rezertifizierungen nach DIN EN ISO 9712.",
         img=("radioskopie.jpg", "Zwei Prüfer werten ein Durchstrahlungsbild an einer Radioskopieanlage aus"),
         paras=["Die OMNITEST Ausbildung und Training GmbH (OATG) stellt sich vor: Wir sind Ihr praxisnahes Ausbildungszentrum für den Bereich zerstörungsfreie Werkstoffprüfung, zerstörende Werkstoffprüfung und Qualitätssicherung in Mülheim an der Ruhr (NRW).",
                "Mit unseren erfahrenen Dozenten und bestausgestatteten Schulungsräumen bieten wir Ihnen geförderte Fortbildungsmaßnahmen, modulare Weiterbildungen und IHK-anerkannte Umschulungen.",
                "Wir führen auch Rezertifizierungsschulungen und Rezertifizierungsprüfungen nach DIN EN ISO 9712 durch. Bei Bedarf kommen unsere Dozenten auch für In-House-Schulungen zu Ihnen ins Unternehmen."],
         groups=["ausbilden"], partner="oatg"),
    dict(slug="beratung", code="BR", name="Beratung",
         teaser="Zertifizierungs-, Überwachungs- und Wiederholungsaudits als externer Lead- oder Co-Auditor.",
         title="Beratung und Audits in der Qualitätssicherung | OMNITEST",
         desc="Durchführung von Zertifizierungs-, Überwachungs- und Wiederholungsaudits als externer Lead- oder Co-Auditor im Auftrag von Zertifizierungsgesellschaften.",
         img=None,
         paras=["Durchführung von Zertifizierungs-, Überwachungs- und Wiederholungsaudits als externer Lead- oder Co-Auditor im Auftrag von Zertifizierungsgesellschaften.",
                "Im Bereich der zerstörungsfreien Werkstoffprüfung bieten wir speziell auf Sie zugeschnittene Angebotspakete für ein Höchstmaß an Effizienz und Flexibilität."],
         groups=[], partner="pelz"),
]

PARTNER = {
    "pelz": dict(name="PELZ GmbH & Co. KG", logo="logo-pelz.png", url="https://www.pelz.de", www="www.pelz.de",
                 sub="Moers 2 x, Recklinghausen, Köln-Godorf, Köln-Wesseling, Köln-Berzdorf, Siegen, Spelle"),
    "block": dict(name="BLOCK Materialprüfungsgesellschaft mbH", logo="logo-block.png", url="https://www.block-quality.com", www="www.block-quality.com", sub="Berlin"),
    "anerga": dict(name="ANERGA GmbH", logo="logo-anerga.png", url="https://www.anerga.de", www="www.anerga.de", sub="Moers"),
    "oatg": dict(name="OMNITEST Ausbildung & Training GmbH", logo="logo-oatg.png", url="https://www.oatg.de", www="www.oatg.de", sub="Mülheim an der Ruhr"),
}

# Prüfverfahren, wörtlich von der bisherigen Startseite
VERFAHREN = {
    "zfp": ("Zerstörungsfreie Werkstoffprüfungen", [
        ("UT", "Ultraschall", ["Manuelle Prüftechnik", "Phased-Array-Prüftechnik", "TOFD", "Tauchtechnik-Prüfungen", "Mechanisierte Ultraschallprüfungen"]),
        ("PMI", "Positive Material Identifizierung", ["Optische Funken-Emissions-Spektroskopie (OES)", "Röntgenfluoreszenzanalyse (RFA)"]),
        ("ET", "Wirbelstrom", ["Manuelle Wirbelstromprüfung", "Mechanisierte Wirbelstromprüfung", "Schichtdickenmessungen", "Leitfähigkeitsmessungen"]),
        ("VT", "Sichtprüfung", ["Direkte Sichtprüfungen", "Indirekte Sichtprüfungen, Endoskopie", "Video-Endoskopie, 3 m, 6 m, 10 m, 15 m Sonden", "Optische Vermessung"]),
        ("RT", "Radiographie (RT-F / RT-D / RT-S)", ["Mobile und stationäre Radiographie (Se75, Ir192, Röntgenröhren, Röntgenräume, Laborfahrzeuge, ADR)", "Mobile Digitale Radiographie (Speicherfolien, Detektoren und analog/digital Filmscanner)", "Mobile Röntgenanlagen (160 kV, 200 kV, 300 kV)", "Stationäre Digitale Radioskopieanlagen (Vollschutzanlagen 160 kV und 220 kV, mit Flachbilddetektoren und Bildverstärkern)"]),
        ("MT", "Magnetpulverprüfung", ["Mobile MT-Prüfungen (Jochmagnete, Hochstromerzeuger, Klappspulen)", "Mobile Prüfbänke, 3000 A, 300 AW / 2 Kreismagnetisierung mit Rotationseinrichtung", "Stationäre MT-Prüfanlagen für Serienprüfung", "Kettenprüfung"]),
        ("PT", "Farbeindringprüfung", ["Mobile PT-Prüfungen (rot-weiß / fluoreszierend)", "Stationäre PT-Prüfungen (PT-Prüfanlagen)", "Mobile Prüfanlagen, Tauchtechnik, Trockenofen"]),
        ("LT", "Dichtheitsprüfung", ["Saugglocken, Vakuumprüfung C3", "Helium-Lecktests für Klein- und Großkomponenten"]),
        ("MK", "Maßkontrolle", ["Ovalitäten und Umfänge von Rohrleitungen", "Wandstärkenmessungen", "Schichtdickenbestimmungen"]),
    ]),
    "zp": ("Zerstörende Werkstoffprüfungen", [
        ("ZP", "Mechanisch-technologische Prüfungen", ["Zugversuch", "Kerbschlagbiegeversuch", "Stationäre, automatisierte Härteprüfungen: Brinell, Vickers, Rockwell", "Mobile Härteprüfungen: UCI", "Rauhigkeitsmessungen", "Druckversuch", "Biegeversuch"]),
    ]),
    "analyse": ("Schadens- und Werkstoffanalysen", [
        ("MG", "Materialographie-Dienstleistungen", ["Metallographielabor", "Mikro/Makro-Schliffherstellung", "Lichtmikroskopie mit automatischem XYZ-Scanner", "Gefügebeurteilung", "Korngrößenbestimmung", "Schichtdickenmessung", "Bauteilmetallographie", "Mikrostruktur von Graphit", "Schweißverfahrensprüfungen"]),
        ("REM", "Raster-Elektronen-Mikroskopie", ["EDX (Energiedispersive Röntgenspektroskopie)", "Topographieuntersuchung"]),
        ("OES", "Stationäre Analytik", ["Optische Funken-Emissions-Spektroskopie (OES)"]),
        ("RFA", "Mobile Analytik", ["Optische Funken-Emissions-Spektroskopie (OES)", "Röntgenfluoreszenzanalyse (RFA)"]),
        ("SA", "Schadensanalytik", ["Beratung und Erstellung eines Prüfplans", "Ermittlung der möglichen Schadensursachen", "Zusammenführen der Ergebnisse in einem Schadensbericht"]),
    ]),
}
VERFAHREN["materialographie"] = ("Materialographie", [VERFAHREN["analyse"][1][0], VERFAHREN["analyse"][1][1]])
AUSBILDEN = ["Modulare Weiterbildung zum Euromaterialprüfer", "Berufsanschlussfähige Teilqualifizierung SYTEC-TQ (IHK)",
             "Umschulung zum Facharbeiter (m/w/d) Werkstoffprüfung Systemtechnik (IHK)", "Einzelseminare ZfP (zerstörungsfreie Werkstoffprüfung)",
             "Einzelseminare ZP (zerstörende Prüfung)", "Strahlenschutzkurse", "ADR-Kurse (Gefahrgutfahrerschulung Basis und Klasse 7)"]
VERFAHREN["ausbilden"] = ("Kurse und Abschlüsse", [("OATG", "Angebote der Akademie", AUSBILDEN)])

DIENST = [
    ("Prüfen", ["Zerstörungsfreie Werkstoffprüfungen", "Zerstörende Werkstoffprüfung / Mechanisch-technologische Werkstoffprüfungen", "Metallographie"]),
    ("Analysieren", ["Schadensanalysen", "Werkstoffanalytik, Bauteilmetallographie / Replikatechnik"]),
    ("Inspizieren", ["Industrielle technische Inspektionen", "QM/QS, Expediting, Abnahmeprüfungen, Fertigungsüberwachung", "Seilzugangs- und Ferninspektionen", "Inspektions- und Qualitätskontrollen, Outsourcing"]),
    ("Ausbilden", AUSBILDEN),
    ("Unterstützen", ["Prüf-, Sortier- und Nacharbeiten, Feld- und Rückrufaktionen", "Personaldienstleistungen", "Outsourcing, Beratung und Training", "Prüfgeräte, technische Chemie"]),
]
MAERKTE = [
    ("Mobilität und Infrastruktur", ["Automotive, Bahnwesen, Brückenbau, Luftfahrt, Schiffsbau"]),
    ("Chemische Industrie", ["Chemische Betriebe (Kunststoffe, Coatings, Pharma, Agrochemie, Teer)"]),
    ("Öl & Gas", ["Raffinerien, Leitungsnetze, Gasspeicher, Chemische Industrie"]),
    ("Energie", ["Energieerzeugung (Braunkohle, Steinkohle, Gas, GuD, Kernenergie)", "Thermische Abfallverwertung", "Erneuerbare Energie (Windkraft, Photovoltaik, BHKW)"]),
    ("Allgemeine Industrie", ["Anlagenbau, Maschinen- und Stahlbau", "Gießereien und Schmieden", "Hoch- und Tiefbau, Industriebau", "Zellstoff- und Papierindustrie", "Medizintechnik", "Verteidigung"]),
]
ASSETS = [
    ("Nach Märkten", ["Automotive und Transport", "Chemie und Petrochemie", "Öl und Gas", "Luftfahrt", "Konventionelle Energieerzeugung", "Erneuerbare Energie", "Hoch- und Tiefbau", "Industriebau", "Metalle und Bergbau", "Zellstoff und Papierindustrie", "Thermische Abfallverwertung", "Verteidigung"]),
    ("Industrieanlagen", ["Inspektionen im Rahmen von Neubauprojekten", "Shutdown, Turnaround and Outage Inspektionen", "On-Stream Inspektionen (OSI)"]),
    ("Industrieanlagentechnik", ["Gas- und Dampfturbinen", "Druckbehälter, Druckrohrleitungen ND, MD, HD", "Pipelines", "Kessel und Öfen", "Wärmetauscher", "Reaktoren", "Kohlemühlen", "Kolonnen", "Lagertanks", "Rohrbrücken"]),
    ("Hoch- und Tiefbau", ["Schornsteine und Kühltürme", "Tanks und Silos", "Industriebauten", "Stahlkonstruktionen", "Gebäude", "Telekommunikationsmasten und Freileitungsmasten", "Kulturgüter und Kunstschätze", "Brücken, Tunnel und Viadukte", "Förder- und Produktionsausrüstungen", "Fracking- und Bohrausrüstungen"]),
    ("Hebezeuge und Baumaschinen", ["Turm- und Mobilkrane", "Brücken- und Portalkrane", "Hebebrücken", "Gerüstbauequipment", "Tunnelbohrmaschinen", "Baumaschinen", "Lifte und Rolltreppen", "Automobilindustrie", "Guss- und Schmiedeprodukte"]),
]
# Standorte, wörtlich von der bisherigen Startseite
ORTE = [
    ("Moers", "PELZ GmbH & Co. KG", "Verwaltung und Prüfzentrum 1", "Otto-Lilienthal-Str. 4", "47445 Moers", "+49-2841-16940-40", "+49-2841-16940-49", "info@pelz.de", "pelz", ["moers-1.jpg"]),
    ("Moers", "ANERGA GmbH", "", "Otto-Lilienthal-Str. 4", "47445 Moers", "+49-2841-6078070", "", "jobs@anerga.de", "anerga", []),
    ("Moers", "PELZ GmbH & Co. KG", "Prüfzentrum 2", "Carl-Zeiss-Str. 37", "47445 Moers", "+49-2841-16940-40", "+49-2841-16940-49", "info@pelz.de", "pelz", ["moers-3.jpg"]),
    ("Spelle", "PELZ GmbH & Co. KG", "Prüfzentrum 3", "Dreierwalder Straße 10", "48480 Spelle", "+49-5977-20461 64", "+49-5977-20461 65", "info@pelz.de", "pelz", ["spelle-1.jpg"]),
    ("Wesseling / Köln", "PELZ GmbH & Co. KG", "@Basell", "Brühler Straße 60", "50389 Wesseling", "+49-2236-72120 1", "", "marcel.wilken@lyondellbasell.com", "", []),
    ("Wesseling / Köln", "PELZ GmbH & Co. KG", "@Altrad Kiel", "Hans-Sachs-Straße 24-26", "50389 Wesseling", "+49-2232-4118-108", "", "wesseling@pelz.de", "", []),
    ("Wesseling / Köln", "PELZ GmbH & Co. KG", "@Shell Energy and Chemicals Park Rheinland", "Godorfer Haupttrasse 150", "50597 Köln", "+49-2841 16940 39", "", "shell.wesseling@pelz.de", "", []),
    ("Recklinghausen", "PELZ GmbH & Co. KG", "Recklinghausen", "Friedrich-Ebert-Straße 33", "45659 Recklinghausen", "+49-2361-4879-200", "", "recklinghausen@pelz.de", "", []),
    ("Berlin", "BLOCK Materialprüfungsgesellschaft mbH", "", "Meeraner Straße 19", "12681 Berlin", "+49-3035-1255-300", "+49-30351-2553-99", "info@block-quality.com", "block", ["berlin.jpg"]),
    ("Mülheim an der Ruhr", "OMNITEST Ausbildung & Training GmbH", "Bildungsstätte", "Gewerbeallee 20 und 22", "45478 Mülheim an der Ruhr", "+49 208 3025 21 0", "+49 208 3025 21 222", "info@omnitest.com", "oatg", ["muelheim.jpg"]),
]


_SIZES = {}


def size(name):
    """Bildmaße aus der Datei lesen, damit der Browser den Platz vorab reserviert."""
    if name not in _SIZES:
        out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", os.path.join(HERE, "assets", "img", name)], capture_output=True, text=True).stdout
        _SIZES[name] = tuple(int(v) for v in re.findall(r"pixel(?:Width|Height): (\d+)", out))
    return _SIZES[name]


def tel(n):
    return "tel:" + re.sub(r"[^\d+]", "", n)


def page(fn, title, desc, body, current="", extra=""):
    nav = "".join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if h == current else "", e(t)) for t, h in NAV)
    canon = SITE + ("" if fn == "index.html" else fn[:-5])
    ld = {"@context": "https://schema.org", "@type": "Organization", "name": "OMNITEST GmbH", "alternateName": "OMNITEST Quality Alliance",
          "url": SITE, "logo": SITE + "assets/img/logo-omnitest.png", "email": "info@omnitest.de", "telephone": "+492841173660",
          "address": {"@type": "PostalAddress", "streetAddress": "Otto-Lilienthal-Str. 4", "postalCode": "47445", "addressLocality": "Moers", "addressCountry": "DE"}}
    doc = """<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="%(canon)s">
<meta property="og:type" content="website">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:image" content="%(site)sassets/img/zfp.jpg">
<link rel="icon" href="assets/img/favicon.png">
<link rel="stylesheet" href="assets/site.css">
<script type="application/ld+json">%(ld)s</script>
</head>
<body>
<a class="skip" href="#inhalt">Zum Inhalt springen</a>
<header class="hdr"><div class="wrap">
<a class="logo" href="index.html"><img src="assets/img/logo-omnitest.png" alt="OMNITEST Quality Alliance, zur Startseite" width="736" height="274"></a>
<button class="burger" aria-label="Menü öffnen" aria-expanded="false" aria-controls="hauptmenue"><span></span><span></span><span></span></button>
<nav class="nav" id="hauptmenue" aria-label="Hauptmenü">%(nav)s<a class="btn" href="index.html#kontakt">Prüfung anfragen</a></nav>
</div><div class="readbar" aria-hidden="true"><span></span></div></header>
<main id="inhalt">
%(body)s
</main>
<footer class="ftr"><div class="wrap">
<div class="cols">
<div><span class="brand"><img src="assets/img/logo-omnitest.png" alt="OMNITEST Quality Alliance" width="736" height="274" loading="lazy"></span>
<p>OMNITEST GmbH<br>Otto-Lilienthal-Str. 4<br>47445 Moers</p>
<p style="margin-top:10px"><a href="tel:+492841173660">+49 2841 173660</a><br><a href="mailto:info@omnitest.de">info@omnitest.de</a></p></div>
<div><h4>Leistungen</h4><ul>%(fserv)s</ul></div>
<div><h4>Gruppe</h4><ul>%(fgrp)s</ul></div>
<div><h4>Rechtliches</h4><ul><li><a href="impressum.html">Impressum</a></li><li><a href="datenschutz.html">Datenschutz</a></li><li><a href="cookie-hinweise.html">Cookie-Hinweise</a></li><li><a href="index.html#kontakt">Kontakt</a></li></ul></div>
</div>
<div class="bottom"><span>© <span data-year>2026</span> OMNITEST GmbH</span><span>Testing · Inspection · Qualification · Personnel Services</span></div>
</div></footer>
<button class="totop" aria-label="Nach oben">↑</button>
%(extra)s<script src="assets/site.js" defer></script>
</body>
</html>
""" % dict(title=e(title), desc=e(desc), canon=canon, site=SITE, nav=nav, body=body, extra=extra, ld=json.dumps(ld, ensure_ascii=False),
           fserv="".join('<li><a href="%s.html">%s</a></li>' % (s["slug"], e(s["name"])) for s in SERVICES),
           fgrp="".join('<li><a href="%s" rel="noopener">%s</a></li>' % (p["url"], e(p["name"])) for p in PARTNER.values()))
    doc = re.sub(r'<img src="assets/img/([^"]+)"(?![^>]*\bwidth=)', lambda m: '<img src="assets/img/%s" width="%d" height="%d"' % ((m.group(1),) + size(m.group(1))), doc)
    # Kleine Logos und Standortfotos sofort laden: sie werden per CSS skaliert, verzögertes Laden bringt dort nichts.
    doc = re.sub(r'(<img src="assets/img/(?!karte)[^>]*?) loading="lazy"', r"\1", doc)
    with open(os.path.join(HERE, fn), "w", encoding="utf-8") as f:
        f.write(doc)


def accordion(key, open_first=False):
    title, groups = VERFAHREN[key]
    out = ['<div class="acc rv">']
    for i, (code, name, items) in enumerate(groups):
        out.append('<details%s><summary><span class="code">%s</span>%s</summary><div class="body">%s</div></details>'
                   % (" open" if open_first and i == 0 else "", e(code), e(name), ul(items)))
    out.append("</div>")
    return title, "".join(out)


def cta_band(text="Sie möchten mehr über unser Leistungsspektrum erfahren oder haben ein konkretes Anliegen?"):
    return '<div class="cta-band"><div class="wrap"><h2>%s</h2><a class="btn" href="index.html#kontakt">Unverbindlich anfragen <span class="arr">→</span></a></div></div>' % e(text)


def netz():
    pos = {"pelz": (150, 70), "block": (570, 70), "anerga": (150, 330), "oatg": (570, 330)}
    short = {"pelz": "PELZ", "block": "BLOCK", "anerga": "ANERGA", "oatg": "OATG"}
    g = []
    for k, (x, y) in pos.items():
        leist = [sv["name"] for sv in SERVICES if sv["partner"] == k]
        lines = "".join('<tspan x="%d" dy="%s">%s</tspan>' % (x, "1.35em", e(t)) for t in leist)
        g.append('<g class="nd" data-firm="%s"><path class="ln" d="M360 200 L%d %d"/><circle cx="%d" cy="%d" r="7"/><text x="%d" y="%d" class="nm">%s</text><text x="%d" y="%d" class="ls">%s</text></g>'
                 % (k, x, y, x, y, x, y - 18, short[k], x, y + 8, lines))
    return ('<svg class="netz rv" viewBox="0 0 720 420" role="img" aria-label="OMNITEST in der Mitte, verbunden mit den vier Mitgliedsunternehmen PELZ, BLOCK, ANERGA und OATG">%s'
            '<g class="core"><circle cx="360" cy="200" r="50"/><circle class="pulse" cx="360" cy="200" r="50"/><text x="360" y="197">OMNITEST</text><text x="360" y="215" class="sub">Quality Alliance</text></g></svg>') % "".join(g)


def home():
    b = []
    b.append("""<div class="hero"><div class="wrap">
<div><p class="eyebrow">Testing · Inspection · Qualification · Personnel Services</p>
<h1>Werkstoffprüfung, Inspektion und Qualifizierung <em>aus einer Hand.</em></h1>
<p class="lead">OMNITEST QUALITY ALLIANCE ist eine Gruppe von international tätigen, mittelständischen Qualitätsdienstleistern. Von zehn Standorten aus bedienen wir das gesamte Industriespektrum.</p>
<div class="cta"><a class="btn" href="#check">Bedarf in 1 Minute klären <span class="arr">→</span></a><a class="btn ghost" href="#leistungen">Leistungen ansehen</a></div></div>
<div class="stage"><div class="stage-head"><span class="tag" id="st-tag">Prüfkörper · Rohr mit Schweißnaht</span><span class="hintline">ziehen zum Drehen</span></div>
<canvas id="pruefkoerper" role="img" aria-label="Drehbares 3D-Modell eines Rohrs mit Schweißnaht, das nacheinander vier Prüfstationen der Gruppe durchläuft."></canvas>
<div class="scan" aria-hidden="true"><span><i id="mz-l">UT · A-Bild</i><i id="mz-r">Zuständig: PELZ</i></span><canvas id="messung"></canvas></div>
<div class="stations" role="tablist" aria-label="Prüfstationen"><button class="station" type="button" role="tab" aria-selected="true" data-st="0"><span class="n">01</span><b>Ultraschall</b><small>PELZ</small><i class="prog"></i></button><button class="station" type="button" role="tab" aria-selected="false" data-st="1"><span class="n">02</span><b>Zugversuch</b><small>BLOCK</small><i class="prog"></i></button><button class="station" type="button" role="tab" aria-selected="false" data-st="2"><span class="n">03</span><b>Spektral&shy;analyse</b><small>BLOCK</small><i class="prog"></i></button><button class="station" type="button" role="tab" aria-selected="false" data-st="3"><span class="n">04</span><b>Schliffbild</b><small>PELZ</small><i class="prog"></i></button></div></div>
</div></div>""")
    b.append("""<div class="stats"><div class="wrap">
<div class="stat"><b data-count="30" data-suf="+">30+</b><span>Jahre Erfahrung in Qualitätssicherung und Prüfdienstleistung</span></div>
<div class="stat"><b data-count="10">10</b><span>Standorte, dazu weltweit im Einsatz</span></div>
<div class="stat"><b data-count="4">4</b><span>Mitgliedsunternehmen in einer Gruppe</span></div>
<div class="stat"><b>ISO/IEC 17025</b><span>akkreditierte Prüflabore</span></div>
</div></div>""")
    band = ["DIN EN ISO / IEC 17025:2018", "DIN EN ISO 9712", "ASNT", "SCC**", "Korporatives Mitglied der DGZfP", "Rolls Royce approved supplier", "Siemens approved supplier", "Anerkannte Ausbildungsstätte der DGZfP"]
    b.append('<div class="band" aria-label="Zertifizierungen und Approvals"><div class="track">%s%s</div></div>' % ("".join("<span>%s</span>" % e(x) for x in band), "".join('<span class="dup" aria-hidden="true">%s</span>' % e(x) for x in band)))
    b.append("""<section class="bedarf" id="check"><div class="wrap"><div class="check-grid">
<div class="check-intro rv"><p class="eyebrow">Bedarfs-Check</p><h2>Finden Sie in einer Minute heraus, wer Ihnen in der Gruppe hilft</h2>
<p>OMNITEST vereint vier Unternehmen und sieben Leistungsbereiche. Fünf kurze Fragen zeigen, welche Leistung zu Ihrem Anliegen passt und wer dafür zuständig ist.</p>
%s</div>
<div id="check-app" class="rv" aria-live="polite"><noscript><p>Der Bedarfs-Check benötigt JavaScript. Sie erreichen uns auch direkt über das <a href="#kontakt">Kontaktformular</a>.</p></noscript></div>
</div></div></section>""" % ul(["Fünf Fragen, keine Fachbegriffe nötig", "Auswertung mit passender Leistung, Verfahren und Standort", "Ein Ansprechpartner für alle Anliegen"], "ticks"))
    cards = "".join('<a class="card" href="%s.html"><span class="code">%s</span><h3>%s</h3><p>%s</p><span class="more">Mehr erfahren →</span></a>'
                    % (s["slug"], s["code"], e(s["name"]), e(s["teaser"])) for s in SERVICES)
    b.append("""<section id="leistungen"><div class="wrap">
<div class="sec-head rv"><p class="eyebrow">Leistungen</p><h2>Wie können wir Ihnen helfen?</h2><p>Sieben Leistungsbereiche, die sich einzeln oder kombiniert beauftragen lassen.</p></div>
<div class="grid g3 rv" data-stagger>%s</div></div></section>""" % cards)
    b.append("""<section class="soft" id="ueber-omnitest"><div class="wrap"><div class="split">
<div class="txt rv"><p class="eyebrow">Über OMNITEST</p><h2>Eine Gruppe mittelständischer Qualitätsdienstleister</h2>
<p>OMNITEST QUALITY ALLIANCE ist eine Gruppe von international tätigen, mittelständischen Qualitätsdienstleistern. Mit der Kombination aus Erfahrung, Flexibilität und Leistungsfähigkeit schaffen wir einen Mehrwert zum Vorteil unserer Kunden.</p>
<p>Von zehn Standorten aus bedienen wir das gesamte Industriespektrum und sind darüber hinaus für unsere Kunden weltweit im Einsatz. Nutzen Sie unsere Expertise und mehr als 30 Jahre Erfahrung in den verschiedenen Bereichen der Qualitätssicherung und Prüfdienstleistung.</p>
<h3 style="margin-top:8px">Unser Portfolio</h3>%s</div>
<div class="map rv"><img src="assets/img/karte.jpg" alt="Weltkarte mit den Ländern, in denen OMNITEST für Kunden im Einsatz ist" width="1100" height="620" loading="lazy"></div>
</div></div></section>""" % ul(["Zerstörungsfreie Werkstoffprüfung", "Zerstörende Werkstoffprüfung", "Materialographie & Schadenanalysen", "Personaldienstleistung, Recruiting, Executive Search", "Aus-, Fort- und Weiterbildung", "Beratung"], "ticks"))
    pc = "".join('<a class="card logo-card" data-firm="%s" href="%s" rel="noopener"><span class="lg"><img src="assets/img/%s" alt="Logo %s" loading="lazy"></span><h3>%s</h3><p>%s</p><span class="more">%s →</span></a>'
                 % (k, p["url"], p["logo"], e(p["name"]), e(p["name"]), e(p["sub"]), p["www"]) for k, p in PARTNER.items())
    b.append("""<section id="unternehmen"><div class="wrap">
<div class="gruppe"><div class="sec-head rv"><p class="eyebrow">Unternehmen</p><h2>Vier Unternehmen, eine Anfrage</h2><p>Sie wenden sich an OMNITEST, wir verteilen Ihr Anliegen an das zuständige Mitgliedsunternehmen. Fahren Sie über ein Unternehmen, um seine Leistungen zu sehen.</p></div>
%s</div>
<div class="grid g4 rv" data-stagger>%s</div></div></section>""" % (netz(), pc))
    mc = "".join('<div class="card"><h3>%s</h3>%s</div>' % (e(n), ul(i)) for n, i in MAERKTE)
    b.append("""<section class="soft" id="maerkte"><div class="wrap">
<div class="sec-head rv"><p class="eyebrow">Märkte</p><h2>Branchen, in denen wir prüfen</h2></div>
<div class="grid g3 rv" data-stagger>%s</div></div></section>""" % mc)
    tabs = "".join('<button class="tab" role="tab" type="button" id="dl-tab-%d" aria-controls="dl-p-%d">%s</button>' % (i, i, e(n)) for i, (n, _) in enumerate(DIENST))
    panels = "".join('<div class="panel card" role="tabpanel" id="dl-p-%d" aria-labelledby="dl-tab-%d"><h3>%s</h3>%s</div>' % (i, i, e(n), ul(it)) for i, (n, it) in enumerate(DIENST))
    b.append("""<section class="dark" id="dienstleistungen"><div class="wrap">
<div class="sec-head rv"><p class="eyebrow">Dienstleistungen</p><h2>Prüfen, analysieren, inspizieren, ausbilden, unterstützen</h2></div>
<div class="rv" data-tabs><div class="tabs" role="tablist" aria-label="Dienstleistungen">%s</div>%s</div></div></section>""" % (tabs, panels))
    acc = []
    for k in ("zfp", "zp", "analyse"):
        t, a = accordion(k, open_first=(k == "zfp"))
        acc.append('<div class="acc-group"><h3>%s</h3>%s</div>' % (e(t), a))
    b.append("""<section id="pruefverfahren"><div class="wrap">
<div class="sec-head rv"><p class="eyebrow">Prüfverfahren</p><h2>Prüfverfahren und Leistungen der OMNITEST Gruppe</h2><p>Jedes Verfahren lässt sich aufklappen.</p></div>
%s</div></section>""" % "".join(acc))
    asset_acc = "".join('<details><summary>%s</summary><div class="body" style="padding-left:4px">%s</div></details>' % (e(n), ul(i)) for n, i in ASSETS)
    b.append("""<section class="soft" id="qualifizierung"><div class="wrap"><div class="split top">
<div class="txt rv"><p class="eyebrow">Akademie</p><h2>Qualifizierung, Aus-, Fort- und Weiterbildung</h2>%s
<p><a class="btn" href="ausbildung-weiterbildung.html">Zur Akademie <span class="arr">→</span></a></p></div>
<div class="rv"><h3 style="margin-bottom:14px">Einsatzbereiche nach Märkten und Assets (Auszug)</h3><div class="acc">%s</div></div>
</div></div></section>""" % (ul(["Praxisnahes Ausbildungszentrum für zerstörungsfreie Werkstoffprüfung, zerstörende Werkstoffprüfung und Qualitätssicherung", "Anerkannte Ausbildungsstätte (ANAS) der DGZfP (Deutsche Gesellschaft für zerstörungsfreie Prüfung e.V.)", "Anerkanntes Prüfungszentrum (DPZ)"], "ticks"), asset_acc))
    cities = []
    for o in ORTE:
        if o[0] not in cities:
            cities.append(o[0])
    fbtn = '<button class="tab" type="button" data-show="alle" aria-selected="true">Alle</button>' + "".join('<button class="tab" type="button" data-show="%s" aria-selected="false">%s</button>' % (e(c), e(c)) for c in cities)
    lc = []
    for city, firm, sub, street, plz, t, fax, mail, pk, imgs in ORTE:
        ph = '<div class="ph">%s</div>' % "".join('<img src="assets/img/%s" alt="Gebäude am Standort %s" loading="lazy">' % (i, e(city)) for i in imgs) if imgs else ""
        www = '<a href="%s" rel="noopener">%s</a>' % (PARTNER[pk]["url"], PARTNER[pk]["www"]) if pk else ""
        lc.append('<div class="card" data-city="%s">%s<span class="city">%s</span><h3>%s</h3>%s<address>%s<br>%s</address><div class="contact"><span>Tel.: <a href="%s">%s</a></span>%s<a href="mailto:%s">%s</a>%s</div></div>'
                  % (e(city), ph, e(city), e(firm), "<p>%s</p>" % e(sub) if sub else "", e(street), e(plz), tel(t), e(t), "<span>Fax: %s</span>" % e(fax) if fax else "", mail, mail, www))
    b.append("""<section id="standorte"><div class="wrap">
<div class="sec-head rv"><p class="eyebrow">Standorte</p><h2>In Ihrer Nähe und weltweit im Einsatz</h2><p>Wählen Sie einen Ort, um die Ansprechpartner zu sehen.</p></div>
<div data-filter><div class="tabs rv" role="group" aria-label="Standorte filtern">%s</div><div class="loc rv">%s</div></div></div></section>""" % (fbtn, "".join(lc)))
    b.append("""<section class="soft" id="zertifikate"><div class="wrap">
<div class="sec-head rv"><p class="eyebrow">Nachweise</p><h2>Akkreditierung &amp; Zertifikate der Mitgliedsfirmen</h2></div>
<div class="grid g3 rv" data-stagger>
<div class="card"><h3>Zertifizierungen, Akkreditierungen</h3>%s</div>
<div class="card"><h3>Genehmigungen</h3>%s</div>
<div class="card"><h3>Approvals</h3>%s</div>
</div></div></section>""" % (
        ul(["Die PELZ GmbH & Co. KG und die BLOCK Materialprüfungsgesellschaft GmbH sind akkreditierte Prüflabore nach DIN EN ISO / IEC 17025:2018", "Die PELZ GmbH & Co. KG und die BLOCK Materialprüfungsgesellschaft GmbH haben eine Zertifizierung nach dem Regelwerk Sicherheits Certifikat Contraktoren (SCC**)", "Personalzertifizierungen nach ISO 9712 und ASNT"]),
        ul(["Umgangs- und Transportgenehmigungen für radioaktive Nuklide sowie Röntgengenehmigungen für Deutschland, die Niederlande und Belgien", "Genehmigungen nach § 25 StrSchV: Arbeiten in fremden Kontrollbereichen", "Erlaubnis gewerbsmäßiger Arbeitnehmerüberlassung (AÜG)", "Beauftragung nach § 6 Absatz 1 Nr. 2 Coronavirus-Testverordnung"]),
        ul(["Rolls Royce approved supplier for UT, PT, ET inklusive der SABRe 2 Bestimmungen", "Rolls Royce approved supervisor Level 3 für ET und PT", "Siemens approved supplier für Gas- und Dampfturbinen / Großantriebe"])))
    b.append("""<section id="verbaende"><div class="wrap">
<div class="sec-head rv"><p class="eyebrow">Verbände</p><h2>Mitgliedschaften</h2></div>
<div class="grid g2 rv" data-stagger>
<div class="card logo-card"><span class="lg"><img src="assets/img/logo-dgzfp.png" alt="Logo DGZfP" width="240" height="64" loading="lazy"></span><p>PELZ GmbH &amp; Co. KG und BLOCK Materialprüfungsgesellschaft mbH sind korporative Mitglieder der DGZfP. Die DGZfP ist die Deutsche Gesellschaft für Zerstörungsfreie Prüfung e.V.</p></div>
<div class="card logo-card"><span class="lg"><img src="assets/img/logo-igz.jpg" alt="Logo Mitglied im iGZ" loading="lazy"></span><p>ANERGA GmbH ist Mitglied im iGZ, dem Interessenverband Deutscher Zeitarbeitsunternehmen e.V.</p></div>
</div></div></section>""")
    b.append("""<section class="soft" id="kontakt"><div class="wrap"><div class="split top">
<div class="txt rv"><p class="eyebrow">Kontakt</p><h2>Senden Sie uns eine Nachricht</h2>
<p>Sie haben eine Frage? Wir sind für Sie da. Senden Sie uns eine Nachricht und wir melden uns bei Ihnen.</p>
<div class="kontakt-box"><strong>OMNITEST GmbH</strong><span>Otto-Lilienthal-Str. 4<br>47445 Moers</span>
<span>Tel.: <a href="tel:+492841173660">+49 2841 173660</a></span><span>Mail: <a href="mailto:info@omnitest.de">info@omnitest.de</a></span></div></div>
<form class="form rv" id="kontaktformular" novalidate>
<label>Vorname<input id="f-vorname" name="vorname" type="text" autocomplete="given-name" required></label>
<label>Nachname<input id="f-nachname" name="nachname" type="text" autocomplete="family-name" required></label>
<label>E-Mail-Adresse<input id="f-mail" name="email" type="email" autocomplete="email" required></label>
<label>Telefonnummer<input id="f-tel" name="telefon" type="tel" autocomplete="tel"></label>
<label class="full">Nachricht<textarea id="f-nachricht" name="nachricht" rows="5" required></textarea></label>
<label class="full check"><input id="f-ds" type="checkbox" required><span>Ich habe die <a href="datenschutz.html">Datenschutzerklärung</a> gelesen und bin mit der Verarbeitung meiner Angaben zur Beantwortung der Anfrage einverstanden.</span></label>
<div class="full"><button class="btn" type="submit">Nachricht senden <span class="arr">→</span></button></div>
<p class="form-note" tabindex="-1" hidden>Vorschau: In dieser Fassung wird noch nichts versendet. Der Versand wird beim Livegang angebunden.</p>
</form></div></div></section>""")
    def methods(s):
        if not s["groups"]:
            return []
        groups = VERFAHREN[s["groups"][0]][1]
        return [g[1] for g in groups] if len(groups) > 1 else groups[0][2][:6]
    omni = {"maerkte": [m[0] for m in MAERKTE],
            "services": {s["slug"]: {"slug": s["slug"], "code": s["code"], "name": s["name"], "teaser": s["teaser"], "methods": methods(s),
                                     "partner": {"name": PARTNER[s["partner"]]["name"]}} for s in SERVICES}}
    extra = '<script>window.OMNI=%s;</script><script src="assets/quiz.js" defer></script>' % json.dumps(omni, ensure_ascii=False).replace("</", "<\\/")
    body = "\n".join(b)
    parts = body.split('<p class="eyebrow">')
    body = parts[0] + "".join('<p class="eyebrow">' + (('<span class="ctr">%02d</span>' % (i - 1)) if i > 1 else "") + x for i, x in enumerate(parts[1:], 1))
    page("index.html", "OMNITEST Quality Alliance | Werkstoffprüfung, Inspektion, Qualifizierung",
         "Zerstörungsfreie und zerstörende Werkstoffprüfung, Schadensanalyse, Materialographie, Personaldienstleistungen und Weiterbildung. Mehr als 30 Jahre Erfahrung, zehn Standorte.", body, extra=extra)


def aside(pk):
    p = PARTNER[pk]
    return '<div class="aside rv"><p class="eyebrow">Ihr Ansprechpartner in der Gruppe</p><img src="assets/img/%s" alt="Logo %s" loading="lazy"><h3>%s</h3><p>%s</p><p><a href="%s" rel="noopener">%s</a></p><p><a href="index.html#standorte">Alle Standorte und Kontaktdaten</a></p></div>' % (p["logo"], e(p["name"]), e(p["name"]), e(p["sub"]), p["url"], p["www"])


def service(s):
    fig = '<div class="hero-fig"><img src="assets/img/%s" alt="%s" fetchpriority="high">%s</div>' % (s["img"][0], e(s["img"][1]), SCAN) if s["img"] else ""
    b = ['<div class="hero sub%s"><div class="wrap"><div><p class="crumb"><a href="index.html">Startseite</a> / <a href="index.html#leistungen">Leistungen</a></p><p class="eyebrow">%s</p><h1>%s</h1><p class="lead">%s</p><div class="cta"><a class="btn" href="index.html#kontakt">Unverbindlich anfragen <span class="arr">→</span></a></div></div>%s</div></div>'
         % ("" if s["img"] else " plain", s["code"], e(s["name"]), e(s["teaser"]), fig)]
    b.append('<section><div class="wrap"><div class="split top"><div class="prose rv">%s</div>%s</div></div></section>'
             % ("".join("<p>%s</p>" % e(p) for p in s["paras"]), aside(s["partner"])))
    for g in s["groups"]:
        t, a = accordion(g, open_first=True)
        b.append('<section class="soft"><div class="wrap"><div class="sec-head rv"><p class="eyebrow">Im Detail</p><h2>%s</h2></div>%s</div></section>' % (e(t), a))
    b.append(cta_band())
    others = "".join('<a class="card" href="%s.html"><span class="code">%s</span><h3>%s</h3><span class="more">Mehr erfahren →</span></a>' % (o["slug"], o["code"], e(o["name"])) for o in SERVICES if o is not s)
    b.append('<section><div class="wrap"><div class="sec-head rv"><p class="eyebrow">Weitere Leistungen</p><h2>Das bietet die Gruppe außerdem</h2></div><div class="grid g3 rv" data-stagger>%s</div></div></section>' % others)
    page(s["slug"] + ".html", s["title"], s["desc"], "\n".join(b))


def akademie():
    b = ["""<div class="hero sub"><div class="wrap"><div><p class="crumb"><a href="index.html">Startseite</a> / Akademie</p><p class="eyebrow">OATG</p>
<h1>Schulungszentrum für zerstörungsfreie und zerstörende Werkstoffprüfung</h1>
<p class="lead">Die OMNITEST Ausbildung und Training GmbH ist Ihr praxisnahes Ausbildungszentrum in Mülheim an der Ruhr.</p>
<div class="cta"><a class="btn" href="https://www.oatg.de" rel="noopener">Kursangebot auf oatg.de <span class="arr">→</span></a><a class="btn ghost" href="index.html#kontakt">Kontakt aufnehmen</a></div></div>
<div class="hero-fig"><img src="assets/img/radioskopie.jpg" alt="Zwei Prüfer werten ein Durchstrahlungsbild an einer Radioskopieanlage aus" fetchpriority="high">%s</div></div></div>""" % SCAN]
    b.append("""<section><div class="wrap"><div class="split top"><div class="prose rv">
<p>Die OMNITEST Ausbildung und Training GmbH (OATG) stellt sich vor: Wir sind Ihr praxisnahes Ausbildungszentrum für den Bereich zerstörungsfreie Werkstoffprüfung, zerstörende Werkstoffprüfung und Qualitätssicherung in Mülheim an der Ruhr (NRW).</p>
<p>Mit unseren erfahrenen Dozenten und bestausgestatteten Schulungsräumen bieten wir Ihnen geförderte Fortbildungsmaßnahmen, modulare Weiterbildungen und IHK-anerkannte Umschulungen. Als anerkannte Ausbildungsstätte (ANAS) der DGZfP (Deutsche Gesellschaft für zerstörungsfreie Prüfung) führen wir auch Rezertifizierungsschulungen und Rezertifizierungsprüfungen nach DIN EN ISO 9712 durch.</p>
<p>Bei Bedarf kommen unsere Dozenten auch für In-House-Schulungen zu Ihnen ins Unternehmen.</p></div>
<div class="aside rv"><p class="eyebrow">Kontakt zur Akademie</p><img src="assets/img/logo-oatg.png" alt="Logo OMNITEST Ausbildung und Training GmbH" loading="lazy">
<h3>OMNITEST Ausbildung &amp; Training GmbH</h3><address>Gewerbeallee 20 und 22<br>45478 Mülheim an der Ruhr</address>
<p>Tel.: <a href="tel:+492083025210">+49 208 3025 21 0</a><br>Fax: +49 208 3025 21 222<br>E-Mail: <a href="mailto:info@oatg.de">info@oatg.de</a></p>
<p>Sie erreichen uns: Mo. bis Fr. 08:00 bis 16:00 Uhr</p><p><a href="https://www.oatg.de" rel="noopener">www.oatg.de</a></p></div></div></div></section>""")
    t, a = accordion("ausbilden", open_first=True)
    b.append('<section class="soft"><div class="wrap"><div class="sec-head rv"><p class="eyebrow">Angebot</p><h2>%s</h2></div>%s</div></section>' % (e(t), a))
    b.append(cta_band("Fragen zu Kursen oder individuellen Firmenangeboten?"))
    page("ausbildung-weiterbildung.html", "Akademie: Ausbildung und Weiterbildung Werkstoffprüfung | OMNITEST",
         "Schulungszentrum der OMNITEST Ausbildung und Training GmbH in Mülheim an der Ruhr: Fortbildungen, Umschulungen (IHK) und Rezertifizierungen nach DIN EN ISO 9712.", "\n".join(b), current="ausbildung-weiterbildung.html")


def legal(fn, src, h1, title, desc):
    blocks = []
    for line in open(os.path.join(HERE, "content", src), encoding="utf-8"):
        tag, _, txt = line.strip().partition(": ")
        if tag == "txt":
            continue
        txt = re.sub(r"\[[^\]]*\]", "", txt).replace("​", "").replace("﻿", "")
        for part in re.split(r"\s/\s+/\s", " " + txt + " "):
            part = re.sub(r"\s+", " ", part.replace(" / ", "\n")).strip() if False else "<br>".join(x.strip() for x in part.split(" / ") if x.strip())
            if not part or re.sub("<br>", "", part).strip() == h1:
                continue
            plain = re.sub("<br>", " ", part)
            if len(plain) < 60 and not re.search(r"[.:@\d]", plain):
                blocks.append("<h2>%s</h2>" % e(plain))
            else:
                blocks.append("<p>%s</p>" % "<br>".join(e(x) for x in part.split("<br>")))
    note = '<div class="aside" style="margin-bottom:8px"><p><strong>Hinweis zur Vorschau:</strong> Dieser Text ist unverändert von der bisherigen Website übernommen. Er wird vor dem Livegang durch eine geprüfte Fassung ersetzt.</p></div>'
    body = '<div class="hero sub plain"><div class="wrap"><div><p class="crumb"><a href="index.html">Startseite</a></p><h1>%s</h1></div></div></div><section><div class="wrap"><div class="prose">%s%s</div></div></section>' % (e(h1), note, "".join(blocks))
    page(fn, title, desc, body)


home()
for s in SERVICES:
    service(s)
akademie()
legal("impressum.html", "impressum.txt", "Impressum", "Impressum | OMNITEST", "Impressum der OMNITEST GmbH, Otto-Lilienthal-Str. 4, 47445 Moers.")
legal("datenschutz.html", "datenschutz.txt", "Datenschutz", "Datenschutz | OMNITEST", "Datenschutzhinweise der OMNITEST GmbH.")
legal("cookie-hinweise.html", "cookie-hinweise.txt", "Cookie-Hinweise", "Cookie-Hinweise | OMNITEST", "Hinweise zur Verwendung von Cookies durch die OMNITEST GmbH.")
print("ok:", sorted(f for f in os.listdir(HERE) if f.endswith(".html")))
