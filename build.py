#!/usr/bin/env python3
"""Erzeugt die statische Vorschau der überarbeiteten omnitest.de. Aufruf: python3 build.py"""
import html, json, os, re, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://www.omnitest.de/"
e = html.escape


def ul(items, cls=""):
    return '<ul%s>%s</ul>' % (' class="%s"' % cls if cls else "", "".join("<li>%s</li>" % e(i) for i in items))


NAV = [("Leistungen", "index.html#leistungen"), ("Branchen", "index.html#schwerpunkte"), ("Unternehmen", "unternehmen.html"),
       ("Standorte", "standorte.html"), ("Werkzeuge", "werkzeuge.html"), ("Akademie", "ausbildung-weiterbildung.html")]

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
         img=("schadensanalyse.jpg", "Prüferin untersucht eine Probe am Mikroskop"),
         paras=["Bei Bauteilversagen ist die Suche nach der Schadensursache der wesentliche Faktor, um zukünftig einen gesicherten Weiterbetrieb der Produktion oder der Anlage zu gewährleisten.",
                "Unser Team aus erfahrenen Werkstoffprüfer:innen und Werkstoffwissenschaftler:innen sowie unser fachliches Netzwerk helfen Ihnen bei der Ursachenforschung im Falle eines Bauteil- oder Anlagenschadens. Zum Einsatz kommen unterstützend die Röntgenfluoreszenzanalyse (RFA) und die optische Funkenemissionsspektrometrie (OES)."],
         groups=["analyse"], partner="block"),
    dict(slug="materialographie", code="MG", name="Materialographie",
         teaser="Gefüge- und Strukturuntersuchungen im Labor und mobil mit ambulanter Metallographie.",
         title="Materialographie und Metallographie | OMNITEST",
         desc="Gefüge- und Strukturuntersuchungen an Werkstoffen, Bauteilen und Anlagentechnik: Metallographie im Labor und ambulante Metallographie (Replikatechnik) im Feld.",
         img=("materialographie.jpg", "Auflichtmikroskop für Gefügeuntersuchungen"),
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
         img=("beratung.jpg", "Zwei Prüfer mit Schutzhelm besprechen Unterlagen in einer Industriehalle"),
         paras=["Durchführung von Zertifizierungs-, Überwachungs- und Wiederholungsaudits als externer Lead- oder Co-Auditor im Auftrag von Zertifizierungsgesellschaften.",
                "Im Bereich der zerstörungsfreien Werkstoffprüfung bieten wir speziell auf Sie zugeschnittene Angebotspakete für ein Höchstmaß an Effizienz und Flexibilität."],
         groups=[], partner="pelz"),
]

PARTNER = {
    "pelz": dict(name="PELZ GmbH & Co. KG", logo="logo-pelz.png", url="https://www.pelz.de", www="www.pelz.de",
                 sub="Moers 2 x, Spelle, Mainaschaff, Recklinghausen, Oberhausen, Köln-Godorf, Köln-Wesseling, Köln-Berzdorf, Siegen"),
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
    ("Öl, Gas & Wasserstoff", ["Raffinerien, Leitungsnetze, Gasspeicher, Wasserstoff"]),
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
# Standorte: Adressen von der bisherigen Startseite, Art und Ausstattung laut Mail Gordon Pelz vom 08.12.2026
# Felder: Ort, Firma, Zusatz (@ = dauerhaft beim Kunden), Straße, PLZ Ort, Telefon, Fax, E-Mail, Partner, Bilder, Art, Ausstattung
ORTE = [
    ("Moers", "PELZ GmbH & Co. KG", "Hauptsitz, Verwaltung und Prüfzentrum 1", "Otto-Lilienthal-Str. 4", "47445 Moers", "+49-2841-16940-40", "+49-2841-16940-49", "info@pelz.de", "pelz", ["moers-1.jpg"], "Standort",
     "Prüfzentrum für MT, PT, VT, UT, ET, HT und PMI, Prüf-, Sortier- und Nacharbeiten. Startpunkt für Einsätze in NRW und Westdeutschland."),
    ("Moers", "ANERGA GmbH", "", "Otto-Lilienthal-Str. 4", "47445 Moers", "+49-2841-6078070", "", "jobs@anerga.de", "anerga", [], "", ""),
    ("Moers", "PELZ GmbH & Co. KG", "Prüfzentrum 2, Röntgencenter", "Carl-Zeiss-Str. 37", "47445 Moers", "+49-2841-16940-40", "+49-2841-16940-49", "info@pelz.de", "pelz", ["moers-3.jpg"], "Standort",
     "Durchstrahlungsprüfung RT-F, RT-D und RT-S. Röntgenraum, Filmentwicklungslabor, Büro, 5-t-Kran."),
    ("Spelle", "PELZ GmbH & Co. KG", "Prüfzentrum 3", "Dreierwalder Straße 10", "48480 Spelle", "+49-5977-20461 64", "+49-5977-20461 65", "info@pelz.de", "pelz", ["spelle-1.jpg"], "Standort",
     "Prüfzentrum für MT, PT, VT, UT, ET, HT und PMI, Prüf-, Sortier- und Nacharbeiten, Röntgenraum und Filmentwicklungslabor. Startpunkt für Einsätze in Niedersachsen und Norddeutschland."),
    ("Mainaschaff", "PELZ GmbH & Co. KG", "Standort Bayern", "", "63814 Mainaschaff", "", "", "info@pelz.de", "pelz", [], "Standort",
     "Büro, Filmentwicklungslabor und Röntgenplatz. Startpunkt für Einsätze in Bayern und Süddeutschland."),
    ("Recklinghausen", "PELZ GmbH & Co. KG", "@WVV", "Friedrich-Ebert-Straße 33", "45659 Recklinghausen", "+49-2361-4879-200", "", "recklinghausen@pelz.de", "", [], "Stützpunkt",
     "Büro, Filmentwicklungslabor und zwei Röntgenräume."),
    ("Oberhausen", "PELZ GmbH & Co. KG", "@Chemiepark OXEA", "", "Oberhausen", "", "", "info@pelz.de", "", [], "Stützpunkt",
     "Büro, Filmentwicklungslabor und Röntgenraum."),
    ("Köln / Wesseling", "PELZ GmbH & Co. KG", "@Chemiepark ALTRAD", "Hans-Sachs-Straße 24-26", "50389 Wesseling-Berzdorf", "+49-2232-4118-108", "", "wesseling@pelz.de", "", [], "Stützpunkt",
     "Büro, Filmentwicklungslabor und Röntgenraum."),
    ("Köln / Wesseling", "PELZ GmbH & Co. KG", "@Shell Rheinland Raffinerie", "Godorfer Haupttrasse 150", "50997 Köln-Godorf", "+49-2841 16940 39", "", "shell.wesseling@pelz.de", "", [], "Stützpunkt",
     "Büro und Filmentwicklungslabor."),
    ("Köln / Wesseling", "PELZ GmbH & Co. KG", "@Chemiepark Basell", "Brühler Straße 60", "50389 Wesseling", "+49-2236-72120 1", "", "info@pelz.de", "", [], "Stützpunkt",
     "Büro und Filmentwicklungslabor."),
    ("Siegen", "PELZ GmbH & Co. KG", "@Alstom", "", "Siegen", "", "", "info@pelz.de", "", [], "Stützpunkt",
     "Büro, Filmentwicklungslabor und Röntgenraum."),
    ("Berlin", "BLOCK Materialprüfungsgesellschaft mbH", "", "Meeraner Straße 19", "12681 Berlin-Marzahn", "+49-3035-1255-300", "+49-30351-2553-99", "info@block-quality.com", "block", ["berlin.jpg"], "Standort",
     "Prüfzentrum für RT-F, RT-S, MT, PT, VT, UT, ET, HT und PMI, Prüf-, Sortier- und Nacharbeiten. Startpunkt für Einsätze in Berlin und Ostdeutschland."),
    ("Mülheim an der Ruhr", "OMNITEST Ausbildung & Training GmbH", "Bildungsstätte", "Gewerbeallee 20 und 22", "45478 Mülheim an der Ruhr", "+49 208 3025 21 0", "+49 208 3025 21 222", "info@oatg.de", "oatg", ["muelheim.jpg"], "Standort",
     "Ausbildungsstätte mit Büros, Filmentwicklungslabor und drei Röntgenräumen."),
]


_SIZES = {}


def size(name):
    """Bildmaße aus der Datei lesen, damit der Browser den Platz vorab reserviert."""
    if name not in _SIZES:
        out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", os.path.join(HERE, "assets", "img", name)], capture_output=True, text=True).stdout
        _SIZES[name] = tuple(int(v) for v in re.findall(r"pixel(?:Width|Height): (\d+)", out))
    return _SIZES[name]


def mb(f):
    kb = os.path.getsize(os.path.join(HERE, "assets", "docs", f)) / 1024
    return ("%.1f MB" % (kb / 1024)).replace(".", ",") if kb > 1000 else "%d KB" % kb


def tel(n):
    return "tel:" + re.sub(r"[^\d+]", "", n)


ZERT = ["Die PELZ GmbH & Co. KG und die BLOCK Materialprüfungsgesellschaft GmbH sind akkreditierte Prüflabore nach DIN EN ISO / IEC 17025:2018", "Die PELZ GmbH & Co. KG und die BLOCK Materialprüfungsgesellschaft GmbH haben eine Zertifizierung nach dem Regelwerk Sicherheits Certifikat Contraktoren (SCC**)", "Personalzertifizierungen nach ISO 9712 und ASNT"]
CERTS = [
    ("DAkkS-Akkreditierung", "DIN EN ISO/IEC 17025:2018", "PELZ GmbH & Co. KG, Moers", "D-PL-17177-01-00", "gültig ab 28.05.2024",
     "Manuelle zerstörungsfreie Prüfung (Durchstrahlung, Ultraschall, Eindring-, Sicht- und Magnetpulverprüfung), digitale Radiographie mit Speicherfolien, Radioskopie, mobile Härteprüfung und Materialverwechslungsprüfung mit Röntgenfluoreszenzanalyse.",
     "pelz-dakks-akkreditierung.pdf"),
    ("SCC**-Zertifikat", "SCC-VAZ 2021, uneingeschränkt", "PELZ GmbH & Co. KG, Moers", "SCC-260622-01545", "gültig bis 23.06.2029",
     "Qualitätssicherung und Werkstoffprüfung an den Standorten Otto-Lilienthal-Str. 4 und Carl-Zeiss-Str. 37 in Moers. Zertifiziert durch MSzert GmbH.",
     "pelz-scc-zertifikat.pdf"),
    ("DAkkS-Akkreditierung", "DIN EN ISO/IEC 17025:2018", "BLOCK Materialprüfungsgesellschaft mbH, Berlin", "D-PL-18198-01-00", "ausgestellt 02.03.2026",
     "Zerstörungsfreie Prüfung (Durchstrahlung, Ultraschall, Eindring-, Magnetpulver- und Sichtprüfung), digitale Radiographie, Metallographie, Härteprüfung, Zug- und Biegeversuch sowie Materialanalytik.",
     "block-dakks-akkreditierung.pdf"),
]
GENEHM = ["Umgangs- und Transportgenehmigungen für radioaktive Nuklide sowie Röntgengenehmigungen für Deutschland, die Niederlande und Belgien", "Genehmigungen nach § 25 StrSchV: Arbeiten in fremden Kontrollbereichen", "Erlaubnis gewerbsmäßiger Arbeitnehmerüberlassung (AÜG)"]
APPROV = ["Rolls Royce approved supplier for UT, PT, ET inklusive der SABRe 2 Bestimmungen", "Rolls Royce approved supervisor Level 3 für ET und PT", "Siemens approved supplier für Gas- und Dampfturbinen / Großantriebe"]


def page(fn, title, desc, body, current="", extra="", dark_head=False):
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
<meta property="og:image" content="%(site)sassets/img/radioskopie.jpg">
<meta name="theme-color" content="#0b1724">
<link rel="icon" href="assets/img/favicon.png">
<link rel="preload" href="assets/fonts/hanken-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css?v=21">
<script type="application/ld+json">%(ld)s</script>
</head>
<body%(bcls)s>
<a class="skip" href="#inhalt">Zum Inhalt springen</a>
<header class="hdr"><div class="wrap">
<a class="logo" href="index.html"><img src="assets/img/logo-omnitest.png?v=21" alt="OMNITEST Quality Alliance, zur Startseite" width="725" height="261"></a>
<button class="burger" aria-label="Menü öffnen" aria-expanded="false" aria-controls="hauptmenue"><span></span><span></span></button>
<nav class="nav" id="hauptmenue" aria-label="Hauptmenü">%(nav)s<a class="btn sm" href="index.html#kontakt">Prüfung anfragen</a></nav>
</div></header>
<main id="inhalt">
%%BODY%%
</main>
<footer class="ftr"><div class="wrap">
<p class="ftr-claim">Testing · Inspection · Qualification · Personnel Services</p>
<div class="cols">
<div><h4>OMNITEST GmbH</h4><p>Otto-Lilienthal-Str. 4<br>47445 Moers</p><p><a href="tel:+492841173660">+49 2841 173660</a><br><a href="mailto:info@omnitest.de">info@omnitest.de</a></p></div>
<div><h4>Leistungen</h4><ul>%(fserv)s</ul></div>
<div><h4>Gruppe</h4><ul>%(fgrp)s</ul></div>
<div><h4>Rechtliches</h4><ul><li><a href="impressum.html">Impressum</a></li><li><a href="datenschutz.html">Datenschutz</a></li><li><a href="cookie-hinweise.html">Cookie-Hinweise</a></li><li><a href="index.html#kontakt">Kontakt</a></li></ul></div>
</div>
<div class="bottom"><span>© <span data-year>2026</span> OMNITEST GmbH</span><a href="#inhalt">Nach oben ↑</a></div>
</div></footer>
<script src="assets/leads.js?v=21" defer></script>
%(extra)s<script src="assets/site.js?v=21" defer></script><script src="assets/fx.js?v=21" defer></script>
</body>
</html>
""" % dict(title=e(title), desc=e(desc), canon=canon, site=SITE, nav=nav, extra=extra, ld=json.dumps(ld, ensure_ascii=False),
           bcls=' class="dark-head"' if dark_head else "",
           fserv="".join('<li><a href="%s.html">%s</a></li>' % (s["slug"], e(s["name"])) for s in SERVICES),
           fgrp="".join('<li><a href="%s" rel="noopener">%s</a></li>' % (p["url"], e(p["name"])) for p in PARTNER.values()))
    n = iter(range(1, 100))
    body = re.sub(r'<p class="idx"><span>\d+</span>', lambda m: '<p class="idx"><span>%02d</span>' % next(n), body)
    doc = doc.replace("%BODY%", body)
    doc = re.sub(r'<img src="assets/img/([^"]+)"(?![^>]*\bwidth=)', lambda m: '<img src="assets/img/%s" width="%d" height="%d"' % ((m.group(1),) + size(m.group(1))), doc)
    with open(os.path.join(HERE, fn), "w", encoding="utf-8") as f:
        f.write(doc)


FIRM = {"pelz": "PELZ", "block": "BLOCK", "anerga": "ANERGA", "oatg": "OATG"}


def head(idx, label, h2, p="", hid=""):
    return '<div class="sh rv"><p class="idx"><span>%s</span>%s</p><div><h2%s>%s</h2>%s</div></div>' % (
        idx, e(label), ' id="%s"' % hid if hid else "", e(h2), "<p>%s</p>" % e(p) if p else "")


def accordion(key, open_first=False):
    title, groups = VERFAHREN[key]
    out = ['<div class="acc rv">']
    for i, (code, name, items) in enumerate(groups):
        out.append('<details%s><summary><span class="code">%s</span><span class="nm">%s</span><span class="pm" aria-hidden="true"></span></summary><div class="body">%s</div></details>'
                   % (" open" if open_first and i == 0 else "", e(code), e(name), ul(items, "cols2")))
    out.append("</div>")
    return title, "".join(out)


def index_list(items, peek=True):
    rows = []
    for n, s in enumerate(items, 1):
        img = ' data-img="assets/img/%s"' % s["img"][0] if peek and s["img"] else ""
        rows.append('<li><a href="%s.html"%s><span class="n">%02d</span><span class="t">%s</span><span class="d">%s</span><span class="f">%s</span><span class="ar" aria-hidden="true">→</span></a></li>'
                    % (s["slug"], img, n, e(s["name"]), e(s["teaser"]), FIRM[s["partner"]]))
    return '<ol class="index rv">%s</ol>' % "".join(rows)


def cta_band(text="Sie möchten mehr über unser Leistungsspektrum erfahren oder haben ein konkretes Anliegen?"):
    return '<section class="void band"><div class="wrap"><h2>%s</h2><a class="btn light" href="index.html#kontakt">Unverbindlich anfragen</a></div></section>' % e(text)


STATIONS = [("Ultraschall", "PELZ"), ("Zugversuch", "BLOCK"), ("Spektral&shy;analyse", "BLOCK"), ("Schliffbild", "PELZ")]


# Fotos: Unsplash-Lizenz (kommerziell frei, keine Namensnennung nötig), Quellen in docs/runde-6-umsetzung.md
# Laufband: alle Branchen rücken alle paar Sekunden einen Platz nach links, rechts kommt die nächste nach (pc3d.js, rotate)
HERO_COLS = [("Energie", "kuehlturm", "#br-energie", "Zum Sektor", "kraftwerk"),
             ("Chemie", "kolonne", "#br-chemie", "Zum Sektor", "chemie"),
             ("Öl und Gas", "tank", "#br-oel-gas", "Zum Sektor", "wasserstoff"),
             ("Mobilität und Infrastruktur", "bruecke", "#br-mobilitaet", "Zum Sektor", "bruecke"),
             ("Verteidigung", "schiff", "#br-verteidigung", "Zum Sektor", "verteidigung"),
             ("Freizeitparks und Fahrgeschäfte", "riesenrad", "freizeitparks-fahrgeschaefte.html", "Zur Branche", "riesenrad"),
             ("Luftfahrt", "turbine", "#br-luftfahrt", "Beispiel", "luftfahrt"),
             ("Behälter- und Kranbau", "kran", "#br-behaelter-kran", "Beispiel", "kran"),
             ("Gießereien und Schmieden", "guss", "#br-guss-schmiede", "Beispiel", "guss")]

HOME_EXTRA = {}


def home():
    B = {}
    cols = "".join('<a class="hc" href="%s" style="--i:%d"%s><img class="hc-img" src="assets/img/hero/%s.webp" alt="" width="600" height="1400"%s><canvas class="pc3d col" data-shape="%s" data-tone="light" aria-hidden="true"></canvas><span class="hc-k">%02d</span><span class="hc-n">%s</span><span class="hc-go">%s <span aria-hidden="true">→</span></span></a>'
                   % (h, min(i, 4), "", img, ' fetchpriority="high"' if i == 0 else "", sh, i + 1, e(n), e(g)) for i, (n, sh, h, g, img) in enumerate(HERO_COLS))
    B['hero'] = ("""<section class="hero hero-cols-on">
<nav class="hero-cols" aria-label="Branchen">%s</nav>
<div class="wrap hero-in">
<p class="claim">Testing · Inspection · Qualification · Personnel Services</p>
<h1>Werkstoffprüfung, Inspektion und Qualifizierung aus einer Hand.</h1>
<div class="hero-foot"><p class="lead">Zerstörungsfreie und zerstörende Prüfung, Analytik, Personal und Ausbildung. Vier Unternehmen, ein Ansprechpartner.</p>
<div class="cta"><a class="btn light" href="#check">Bedarf in einer Minute klären</a><a class="btn ghost-l" href="#leistungen">Leistungen ansehen</a></div></div>
</div>
<div class="wrap hero-meta"><span>Über ein Bild fahren zeigt das Modell, <i class="sig-dot"></i> Orange die Prüfstelle</span><a class="scroll" href="#schwerpunkte">Weiter<span class="sq" aria-hidden="true">↓</span></a></div>
</section>""" % cols)
    B['intro'] = ("""<section class="intro" id="gruppe"><div class="wrap">
<div class="sh rv"><p class="idx"><span>01</span>Gruppe</p><div>
<p class="statement">OMNITEST QUALITY ALLIANCE ist eine Gruppe von international tätigen, mittelständischen Qualitätsdienstleistern. Von zwölf Standorten und Stützpunkten aus bedienen wir das gesamte Industriespektrum und sind darüber hinaus weltweit im Einsatz.</p>
<dl class="spec">
<div><dt>Erfahrung</dt><dd>seit 1987</dd></div>
<div><dt>Standorte und Stützpunkte</dt><dd>12</dd></div>
<div><dt>Unternehmen</dt><dd>4</dd></div>
<div><dt>Akkreditiert</dt><dd>ISO/IEC 17025</dd></div>
</dl></div></div></div></section>""")
    st = "".join('<button class="station" type="button" role="tab" aria-selected="%s" data-st="%d"><span class="n">0%d</span><b>%s</b><small>%s</small><i class="prog"></i></button>'
                 % ("true" if i == 0 else "false", i, i + 1, n, f) for i, (n, f) in enumerate(STATIONS))
    B['stage'] = ("""<section class="void stage-sec" id="pruefstationen" aria-labelledby="st-h"><div class="wrap stage-grid">
<div class="stage-l"><p class="idx"><span>02</span>Prüfstationen</p><h2 id="st-h">Ein Bauteil. Vier Prüfungen. Eine Gruppe.</h2>
<p>Ein Rohr mit Schweißnaht durchläuft die Stationen der Gruppe. Jede Station zeigt, welches Unternehmen dafür zuständig ist.</p></div>
<div class="stage-c"><canvas id="pruefkoerper" role="img" aria-label="Drehbares 3D-Modell eines Rohrs mit Schweißnaht, das nacheinander vier Prüfstationen der Gruppe durchläuft."></canvas>
<p class="hint"><span id="st-tag">Station 01 · Ultraschallprüfung</span><span>Ziehen zum Drehen</span></p></div>
<div class="stage-r"><div class="stations" role="tablist" aria-label="Prüfstationen">%s</div>
<div class="scan" aria-hidden="true"><span><i id="mz-l">UT · A-Bild</i><i id="mz-r">Zuständig: PELZ</i></span><canvas id="messung"></canvas></div></div>
</div><p class="serial" aria-hidden="true">OMNITEST Quality Alliance · Prüfkörper 01</p></section>""" % st)
    B['branchen'] = (schwerpunkte_sec("03"))
    B['leistungen'] = ("""<section id="leistungen"><div class="wrap">%s%s<p class="tool-links deeper"><span>Tiefer einsteigen</span><a href="unternehmen.html#pruefverfahren">Alle Prüfverfahren</a><a href="unternehmen.html#dienstleistungen">Dienstleistungen im Detail</a><a href="ausbildung-weiterbildung.html">Akademie und Kurse</a></p></div><img class="peek" alt="" aria-hidden="true" hidden></section>"""
             % (head("04", "Leistungen", "Wie können wir Ihnen helfen?", "Sieben Leistungsbereiche, die sich einzeln oder kombiniert beauftragen lassen."), index_list(SERVICES)))
    B['referenzen'] = (referenzen_sec("05"))
    B['check'] = ("""<section class="mist" id="check"><div class="wrap">%s
<div class="check-grid"><ul class="lines rv"><li>Fünf Fragen, keine Fachbegriffe nötig</li><li>Auswertung mit passender Leistung, Verfahren und Standort</li><li>Ein Ansprechpartner für alle Anliegen</li></ul>
<div id="check-app" class="rv" aria-live="polite"><noscript><p>Der Bedarfs-Check benötigt JavaScript. Sie erreichen uns auch direkt über das <a href="#kontakt">Kontaktformular</a>.</p></noscript></div></div></div></section>"""
             % head("06", "Bedarfs-Check", "Wer in der Gruppe hilft Ihnen? Fünf Fragen, eine Minute.", "OMNITEST vereint vier Unternehmen und sieben Leistungsbereiche. Die Auswertung zeigt, welche Leistung passt und wer dafür zuständig ist."))
    B['werkzeuge'] = (werkzeuge_teaser("07"))
    rows = []
    for k, p in PARTNER.items():
        leist = ", ".join(sv["name"] for sv in SERVICES if sv["partner"] == k)
        rows.append('<li><a href="%s" rel="noopener"><span class="lg"><img src="assets/img/%s" alt="Logo %s"></span><span class="t">%s<small>%s</small></span><span class="d">%s</span><span class="ar">%s ↗</span></a></li>'
                    % (p["url"], p["logo"], e(p["name"]), e(p["name"]), e(p["sub"]), e(leist), p["www"]))
    B['firms'] = ("""<section id="unternehmen"><div class="wrap">%s<ul class="firms rv">%s</ul></div></section>"""
             % (head("08", "Unternehmen", "Vier Unternehmen, eine Anfrage.", "Sie wenden sich an OMNITEST, wir geben Ihr Anliegen an das zuständige Mitgliedsunternehmen weiter."), "".join(rows)))
    mc = "".join('<div><h3>%s</h3><p>%s</p></div>' % (e(n), e(" · ".join(i))) for n, i in MAERKTE)
    B['maerkte'] = ('<section class="void navy" id="maerkte"><div class="wrap">%s<div class="cols5 rv">%s</div></div></section>' % (head("09", "Märkte", "Branchen, in denen wir prüfen."), mc))
    tabs = "".join('<button class="tab" role="tab" type="button" id="dl-tab-%d" aria-controls="dl-p-%d">%s</button>' % (i, i, e(n)) for i, (n, _) in enumerate(DIENST))
    panels = "".join('<div class="panel" role="tabpanel" id="dl-p-%d" aria-labelledby="dl-tab-%d">%s</div>' % (i, i, ul(it, "lines cols2")) for i, (n, it) in enumerate(DIENST))
    B['dienst'] = ('<section id="dienstleistungen"><div class="wrap">%s<div class="rv tabbox" data-tabs><div class="tabs" role="tablist" aria-label="Dienstleistungen">%s</div>%s</div></div></section>'
             % (head("10", "Dienstleistungen", "Prüfen, analysieren, inspizieren, ausbilden, unterstützen."), tabs, panels))
    acc = []
    for k in ("zfp", "zp", "analyse"):
        t, a = accordion(k, open_first=(k == "zfp"))
        acc.append('<div class="acc-group"><h3>%s</h3>%s</div>' % (e(t), a))
    B['verfahren'] = ('<section class="mist" id="pruefverfahren"><div class="wrap">%s%s</div></section>' % (head("11", "Prüfverfahren", "Prüfverfahren der OMNITEST Gruppe.", "Jedes Verfahren lässt sich aufklappen."), "".join(acc)))
    asset_acc = "".join('<details><summary><span class="nm">%s</span><span class="pm" aria-hidden="true"></span></summary><div class="body">%s</div></details>' % (e(n), ul(i, "cols2")) for n, i in ASSETS)
    B['quali'] = ("""<section id="qualifizierung"><div class="wrap">%s
<div class="split"><div class="rv"><ul class="lines">%s</ul><p><a class="btn" href="ausbildung-weiterbildung.html">Zur Akademie</a></p></div>
<div class="rv"><h3 class="sub-h">Einsatzbereiche nach Märkten und Assets (Auszug)</h3><div class="acc">%s</div></div></div></div></section>"""
             % (head("12", "Akademie", "Qualifizierung, Aus-, Fort- und Weiterbildung."),
                "".join("<li>%s</li>" % e(x) for x in ["Praxisnahes Ausbildungszentrum für zerstörungsfreie Werkstoffprüfung, zerstörende Werkstoffprüfung und Qualitätssicherung", "Anerkannte Ausbildungsstätte (ANAS) der DGZfP (Deutsche Gesellschaft für zerstörungsfreie Prüfung e.V.)", "Anerkanntes Prüfungszentrum (DPZ)"]),
                asset_acc))
    cities = []
    for o in ORTE:
        if o[0] not in cities:
            cities.append(o[0])
    fbtn = '<button class="tab" type="button" data-show="alle" aria-selected="true">Alle</button>' + "".join('<button class="tab" type="button" data-show="%s" aria-selected="false">%s</button>' % (e(c), e(c)) for c in cities)
    lc = []
    for city, firm, sub, street, plz, t, fax, mail, pk, imgs, kind, info in ORTE:
        lc.append('<li data-city="%s"><span class="city">%s%s</span><span class="who"><b>%s</b>%s%s</span><address>%s%s</address><span class="contact">%s<a href="mailto:%s">%s</a></span></li>'
                  % (e(city), e(city), '<i class="kind">%s</i>' % e(kind) if kind else "", e(firm), "<small>%s</small>" % e(sub.lstrip("@")) if sub else "",
                     '<span class="equip">%s</span>' % e(info) if info else "", e(street) + "<br>" if street else "", e(plz),
                     '<a href="%s">%s</a>' % (tel(t), e(t)) if t else "", mail, mail))
    B['standorte'] = ("""<section class="mist" id="standorte"><div class="wrap">%s<div data-filter><div class="tabs rv" role="group" aria-label="Standorte filtern">%s</div><ul class="loc rv">%s</ul></div></div></section>"""
             % (head("13", "Standorte", "In Ihrer Nähe und weltweit im Einsatz.", "Wählen Sie einen Ort, um die Ansprechpartner zu sehen."), fbtn, "".join(lc)))
    B['zert'] = ("""<section id="zertifikate"><div class="wrap">%s<div class="cols3 rv">
<div><h3>Zertifizierungen, Akkreditierungen</h3>%s</div><div><h3>Genehmigungen</h3>%s</div><div><h3>Approvals</h3>%s</div></div>
<div class="members rv"><div><img src="assets/img/logo-dgzfp.png" alt="Logo DGZfP" width="240" height="64"><p>PELZ GmbH &amp; Co. KG und BLOCK Materialprüfungsgesellschaft mbH sind korporative Mitglieder der DGZfP. Die DGZfP ist die Deutsche Gesellschaft für Zerstörungsfreie Prüfung e.V.</p></div>
<div><img src="assets/img/logo-igz.jpg" alt="Logo Mitglied im iGZ"><p>ANERGA GmbH ist Mitglied im iGZ, dem Interessenverband Deutscher Zeitarbeitsunternehmen e.V.</p></div></div></div></section>"""
             % (head("14", "Nachweise", "Akkreditierung, Zertifikate und Mitgliedschaften.", "Die Urkunden stehen als PDF zum Herunterladen bereit. Den jeweils aktuellen Stand einer Akkreditierung zeigt die Datenbank der DAkkS."), ul(ZERT, "lines"), ul(GENEHM, "lines"), ul(APPROV, "lines")))
    B['zert'] = B['zert'].replace('<div class="cols3 rv">', '<ul class="certs rv">%s</ul><div class="cols3 rv">' % "".join(
        '<li><span class="c-k">%s<small>%s</small></span><span class="c-w"><b>%s</b>%s</span><span class="c-n">%s<small>%s</small></span><a class="c-dl" href="assets/docs/%s" download>PDF, %s <span aria-hidden="true">↓</span><span class="sr">%s %s herunterladen</span></a></li>'
        % (e(k), e(n), e(w), "<small>%s</small>" % e(g), e(nr), e(v), f, mb(f), e(k), e(w)) for k, n, w, nr, v, g, f in CERTS), 1)
    B['kontakt'] = ("""<section class="void" id="kontakt"><div class="wrap">%s<div class="split">
<div class="rv kontakt-box"><p>Sie haben eine Frage? Senden Sie uns eine Nachricht, wir melden uns bei Ihnen.</p>
<address><b>OMNITEST GmbH</b><br>Otto-Lilienthal-Str. 4<br>47445 Moers</address>
<p><a href="tel:+492841173660">+49 2841 173660</a><br><a href="mailto:info@omnitest.de">info@omnitest.de</a></p></div>
<form class="form rv" id="kontaktformular" novalidate>
<label>Vorname<input id="f-vorname" name="vorname" type="text" autocomplete="given-name" required></label>
<label>Nachname<input id="f-nachname" name="nachname" type="text" autocomplete="family-name" required></label>
<label>E-Mail-Adresse<input id="f-mail" name="email" type="email" autocomplete="email" required></label>
<label>Telefonnummer<input id="f-tel" name="telefon" type="tel" autocomplete="tel" required></label>
<label>Worum geht es?<select id="f-leistung" name="anliegen"><option value="">bitte wählen</option><option value="zfp">Zerstörungsfreie Prüfung (ZfP)</option><option value="zp">Zerstörende Prüfung im Labor</option><option value="analyse">Schadens- und Werkstoffanalyse</option><option value="materialographie">Materialographie</option><option value="personal">Personal</option><option value="schulung">Aus- und Weiterbildung</option><option value="sonstiges">Etwas anderes</option></select></label>
<label>PLZ des Einsatzorts<input id="f-plz" name="plz" type="text" inputmode="numeric" autocomplete="postal-code" maxlength="5"></label>
<label class="full">Rückruf am liebsten<select id="f-zeit" name="rueckruf"><option value="">egal</option><option>vormittags (8 bis 12 Uhr)</option><option>mittags (12 bis 14 Uhr)</option><option>nachmittags (14 bis 17 Uhr)</option></select></label>
<label class="full">Nachricht<textarea id="f-nachricht" name="nachricht" rows="4" required></textarea></label>
<label class="full check"><input id="f-ds" type="checkbox" required><span>Ich habe die <a href="datenschutz.html">Datenschutzerklärung</a> gelesen und bin mit der Verarbeitung meiner Angaben zur Beantwortung der Anfrage einverstanden.</span></label>
<div class="full"><button class="btn light" type="submit">Nachricht senden</button></div>
<p class="form-note" tabindex="-1" hidden>Vorschau: In dieser Fassung wird noch nichts versendet. Der Versand wird beim Livegang angebunden.</p>
</form></div></div></section>""" % head("15", "Kontakt", "Sprechen Sie mit uns."))

    tools = "".join('<a href="%s">%s</a>' % (hh, e(n)) for _, n, _, hh in TOOLS)
    head_, tail_ = B["check"].rsplit('</div></section>', 1)
    B["check"] = head_ + '<p class="tool-links rv"><span>Weitere Werkzeuge</span>%s</p></div></section>' % tools + tail_
    orte = " · ".join(dict.fromkeys(o[0] for o in ORTE))
    B["kontakt"] = B["kontakt"].replace('<p><a href="tel:+492841173660">', '<p class="orte">Standorte: %s<br><a href="standorte.html">Alle Standorte und Ansprechpartner →</a></p>\n<p><a href="tel:+492841173660">' % e(orte), 1)
    spec = re.search(r'<dl class="spec">.*?</dl>', B["intro"], re.S).group(0)
    B["stage"] = B["stage"].replace('Jede Station zeigt, welches Unternehmen dafür zuständig ist.</p></div>', 'Jede Station zeigt, welches Unternehmen dafür zuständig ist.</p>%s<p><a class="lnk" href="unternehmen.html">Die Unternehmen der Gruppe →</a></p></div>' % spec, 1)
    HOME_EXTRA.update(B)
    b = [B[k] for k in ("hero", "branchen", "leistungen", "stage", "referenzen", "check", "kontakt")]

    def methods(s):
        if not s["groups"]:
            return []
        groups = VERFAHREN[s["groups"][0]][1]
        return [g[1] for g in groups] if len(groups) > 1 else groups[0][2][:6]
    omni = {"maerkte": [m[0] for m in MAERKTE],
            "services": {s["slug"]: {"slug": s["slug"], "code": s["code"], "name": s["name"], "teaser": s["teaser"], "methods": methods(s),
                                     "partner": {"name": PARTNER[s["partner"]]["name"]}} for s in SERVICES}}
    extra = '<script>window.OMNI=%s;</script><script src="assets/quiz.js?v=21" defer></script><script src="assets/pc3d.js?v=21" defer></script>' % json.dumps(omni, ensure_ascii=False).replace("</", "<\\/")
    page("index.html", "OMNITEST Quality Alliance | Werkstoffprüfung, Inspektion, Qualifizierung",
         "Zerstörungsfreie und zerstörende Werkstoffprüfung, Schadensanalyse, Materialographie, Personaldienstleistungen und Weiterbildung. Seit 1987, zwölf Standorte und Stützpunkte.",
         "\n".join(b), extra=extra, dark_head=True)


def aside(pk):
    p = PARTNER[pk]
    return '<aside class="aside rv"><p class="idx">Zuständig in der Gruppe</p><img src="assets/img/%s" alt="Logo %s"><h3>%s</h3><p>%s</p><p><a href="%s" rel="noopener">%s ↗</a><br><a href="standorte.html">Alle Standorte und Kontaktdaten</a></p></aside>' % (p["logo"], e(p["name"]), e(p["name"]), e(p["sub"]), p["url"], p["www"])


def page_head(crumb, h1, lead="", cta="", img=None):
    fig = '<figure class="lead-fig rv"><img src="assets/img/%s" alt="%s" fetchpriority="high"></figure>' % img if img else ""
    return '<section class="page-head"><div class="wrap"><div class="sh"><p class="idx crumb">%s</p><div><h1>%s</h1>%s%s</div></div>%s</div></section>' % (
        crumb, e(h1), '<p class="lead">%s</p>' % e(lead) if lead else "", '<div class="cta">%s</div>' % cta if cta else "", fig)


def service(s):
    b = [page_head('<a href="index.html">Startseite</a> / <a href="index.html#leistungen">Leistungen</a>', s["name"], s["teaser"],
                   '<a class="btn" href="index.html#kontakt">Unverbindlich anfragen</a>', s["img"] if s["img"] else None)]
    b.append('<section><div class="wrap"><div class="sh"><p class="idx"><span>01</span>Überblick</p><div class="split narrow"><div class="prose rv">%s</div>%s</div></div></div></section>'
             % ("".join("<p>%s</p>" % e(p) for p in s["paras"]), aside(s["partner"])))
    for g in s["groups"]:
        t, a = accordion(g, open_first=True)
        b.append('<section class="mist"><div class="wrap">%s%s</div></section>' % (head("02", "Im Detail", t), a))
    b.append(cta_band())
    b.append('<section><div class="wrap">%s%s</div><img class="peek" alt="" aria-hidden="true" hidden></section>' % (head("03", "Weitere Leistungen", "Das bietet die Gruppe außerdem."), index_list([o for o in SERVICES if o is not s])))
    page(s["slug"] + ".html", s["title"], s["desc"], "\n".join(b))


def akademie():
    b = [page_head('<a href="index.html">Startseite</a> / Akademie', "Schulungszentrum für zerstörungsfreie und zerstörende Werkstoffprüfung",
                   "Die OMNITEST Ausbildung und Training GmbH ist Ihr praxisnahes Ausbildungszentrum in Mülheim an der Ruhr.",
                   '<a class="btn" href="https://www.oatg.de" rel="noopener">Kursangebot auf oatg.de ↗</a><a class="btn ghost" href="werkzeuge.html#foerder">Förder-Check</a>')]
    b.append("""<section><div class="wrap"><div class="sh"><p class="idx"><span>01</span>Überblick</p><div class="split narrow"><div class="prose rv">
<p>Die OMNITEST Ausbildung und Training GmbH (OATG) stellt sich vor: Wir sind Ihr praxisnahes Ausbildungszentrum für den Bereich zerstörungsfreie Werkstoffprüfung, zerstörende Werkstoffprüfung und Qualitätssicherung in Mülheim an der Ruhr (NRW).</p>
<p>Mit unseren erfahrenen Dozenten und bestausgestatteten Schulungsräumen bieten wir Ihnen geförderte Fortbildungsmaßnahmen, modulare Weiterbildungen und IHK-anerkannte Umschulungen. Als anerkannte Ausbildungsstätte (ANAS) der DGZfP (Deutsche Gesellschaft für zerstörungsfreie Prüfung) führen wir auch Rezertifizierungsschulungen und Rezertifizierungsprüfungen nach DIN EN ISO 9712 durch.</p>
<p>Bei Bedarf kommen unsere Dozenten auch für In-House-Schulungen zu Ihnen ins Unternehmen.</p></div>
<aside class="aside rv"><p class="idx">Kontakt zur Akademie</p><img src="assets/img/logo-oatg.png" alt="Logo OMNITEST Ausbildung und Training GmbH">
<h3>OMNITEST Ausbildung &amp; Training GmbH</h3><address>Gewerbeallee 20 und 22<br>45478 Mülheim an der Ruhr</address>
<p><a href="tel:+492083025210">+49 208 3025 21 0</a><br>Fax: +49 208 3025 21 222<br><a href="mailto:info@oatg.de">info@oatg.de</a></p>
<p>Mo. bis Fr. 08:00 bis 16:00 Uhr<br><a href="https://www.oatg.de" rel="noopener">www.oatg.de ↗</a></p></aside></div></div></div></section>""")
    t, a = accordion("ausbilden", open_first=True)
    b.append('<section class="mist"><div class="wrap">%s%s</div></section>' % (head("02", "Angebot", t), a))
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
    note = '<div class="note"><p><strong>Hinweis zur Vorschau:</strong> Dieser Text ist unverändert von der bisherigen Website übernommen. Er wird vor dem Livegang durch eine geprüfte Fassung ersetzt.</p></div>'
    body = page_head('<a href="index.html">Startseite</a>', h1) + '<section class="legal"><div class="wrap"><div class="sh"><p class="idx">Text</p><div class="prose">%s%s</div></div></div></section>' % (note, "".join(blocks))
    page(fn, title, desc, body)


# ---------- Runde 6: Schwerpunkte, Referenzen, Werkzeuge, Admin-Vorschau ----------
SCHWERPUNKTE = [
    {"slug": "kraftwerke-energie", "name": "Kraftwerke und Energie", "kicker": "Neubau · Revision · Ausfall", "shape": "kuehlturm", "partner": "pelz",
     "teaser": "Prüftechnische Begleitung im Kraftwerksneubau, bei Revisionen und bei ungeplanten Ausfällen.",
     "title": "Werkstoffprüfung für Kraftwerke: Neubau, Revision, Ausfall | OMNITEST",
     "desc": "Zerstörungsfreie Prüfung für Kraftwerke: prüftechnische Begleitung im Neubau, Revisionen, On-Stream-Inspektionen und Einsätze bei ungeplanten Ausfällen. DAkkS-akkreditiert, SCC**.",
     "h1": "Werkstoffprüfung für Kraftwerke, vom Neubau bis zur Revision.",
     "lead": "Wir begleiten Kraftwerksprojekte prüftechnisch über Jahre und sind da, wenn eine Revision ansteht oder eine Anlage unerwartet stillsteht.",
     "paras": ["Kraftwerke laufen über Jahrzehnte, und jede Revision ist ein enges Zeitfenster. PELZ, Mitglied der OMNITEST Gruppe, hat zahlreiche Kraftwerksprojekte während der Errichtungsphase über Jahre prüftechnisch begleitet. Bei Revisionen und ungeplanten Ausfällen unterstützen wir Kraftwerksbetreiber und Instandhaltungsbetriebe seit Jahren regelmäßig.",
               "Geprüft werden Rohrleitungen und Komponenten, sorgfältig und zügig, mit lückenloser Dokumentation nach Norm und Kundenvorgabe. PELZ ist nach DIN EN ISO/IEC 17025 durch die DAkkS akkreditiert und nach SCC** zertifiziert."],
     "phasen": [("Neubau", "Prüftechnische Begleitung während der Errichtung, auch über mehrere Jahre."),
                ("Revision", "Shutdown-, Turnaround- und Outage-Inspektionen mit enger Terminabstimmung und klaren Freigabeprozessen."),
                ("Betrieb und Ausfall", "On-Stream-Inspektionen im laufenden Betrieb. Bei ungeplanten Ausfällen sind wir ad hoc innerhalb weniger Stunden vor Ort.")],
     "listen": [("Anlagen", ["Braunkohle und Steinkohle", "Gas und GuD", "Kernenergie", "Thermische Abfallverwertung", "Windkraft, Photovoltaik, BHKW", "Wasserstoff"]),
                ("Komponenten", ["Gas- und Dampfturbinen", "Kessel und Öfen", "Druckrohrleitungen ND, MD, HD", "Wärmetauscher", "Kohlemühlen", "Schornsteine und Kühltürme"]),
                ("Verfahren", ["Ultraschall mit Phased Array und TOFD", "Durchstrahlung, auch digital", "Nahradiographie RT-CPR", "Magnetpulver- und Eindringprüfung", "Videoendoskopie", "PMI, mobile Härteprüfung, Replikatechnik"])],
     "usp": ("Nahradiographie RT-CPR", "Durchstrahlungsprüfung mit deutlich kleinerem Absperrbereich. Dadurch kann direkt neben der Prüfung weitergeschweißt werden, die Baustelle steht nicht still."),
     "beleg": "Begleitete Kraftwerksneubauten, unter anderem Neurath BoA 2 und 3, Wilhelmshaven, Rotterdam, Maasvlakte und das GuD-Kraftwerk Lausward. Siemens approved supplier für Gas- und Dampfturbinen sowie Großantriebe.",
     "tool": "revision"},
    {"slug": "freizeitparks-fahrgeschaefte", "name": "Freizeitparks und Fahrgeschäfte", "kicker": "Parks · Schausteller", "shape": "riesenrad", "partner": "pelz",
     "teaser": "Zerstörungsfreie Prüfung von Fahrgeschäften und Freizeitparkanlagen, mit sorgfältiger Dokumentation.",
     "title": "Prüfung von Fahrgeschäften und Freizeitparks | OMNITEST",
     "desc": "Zerstörungsfreie Werkstoffprüfung für Freizeitparks und Schausteller: Prüfung von Fahrgeschäften und Anlagen mit modernem Equipment und sorgfältiger Dokumentation.",
     "h1": "Prüfung von Fahrgeschäften, damit sich jeder Gast sicher fühlt.",
     "lead": "Für Freizeitparks und Schausteller: Wir finden auch kleinste Anzeigen und dokumentieren jedes Ergebnis nachvollziehbar.",
     "paras": ["Ihre Gäste sollen das gute Gefühl haben, dass jedes Fahrgeschäft einwandfrei ist. PELZ, Mitglied der OMNITEST Gruppe, bringt langjährige Erfahrung in der Prüfung von Freizeitparkanlagen und Fahrgeschäften mit.",
               "Geprüft werden vor allem Schweißnähte, Achsen und Bolzen. Mit modernem Equipment finden unsere Prüfer auch kleinste Anzeigen. Umfang und Ablauf stimmen wir eng mit Ihnen ab, mit ZfP-technischer Beratung und einer sorgfältigen Dokumentation der Ergebnisse."],
     "phasen": [("Abstimmen", "Gemeinsam legen wir fest, welche Bauteile mit welchem Verfahren geprüft werden. Die meisten Prüfungen liegen in der Winterpause, frühzeitig planen lohnt sich."),
                ("Prüfen", "Zertifizierte Prüfer nach DIN EN ISO 9712 prüfen vor Ort, mit modernem Equipment."),
                ("Dokumentieren", "Sie erhalten nachvollziehbare Prüfberichte für Ihre Unterlagen.")],
     "listen": [("Für wen", ["Parkbetreiber", "Schausteller", "Betreiber von Fahrgeschäften"]),
                ("Verfahren der Gruppe", ["Sichtprüfung, auch mit Videoendoskop", "Magnetpulverprüfung", "Eindringprüfung", "Ultraschallprüfung", "Wirbelstromprüfung"]),
                ("Ihr Vorteil", ["Ein Ansprechpartner für alle Verfahren", "Zwölf Standorte und Stützpunkte, kurze Wege", "Akkreditiert nach DIN EN ISO/IEC 17025"])],
     "usp": None, "beleg": "", "tool": "kalender"},
]
# Texte nur aus pelz.de/branchen, den Märkten, Standorten und Approvals der Gruppe
# Sektoren laut Fragebogen G. Pelz (10.12.2026). Texte aus pelz.de/branchen, Fragebogen, Standorten und Approvals der Gruppe.
# Felder: Slug, Name, Modell, Bildunterschrift, Text, Verfahren/Leistungen, Link (Ziel, Text) oder None
SEKTOREN = [
    ("energie", "Energie", "kuehlturm", "Kühlturm, Prüfband läuft über die Schale",
     "Neue Kraftwerke entstehen, und jede Revision ist ein enges Zeitfenster. PELZ hat Kraftwerksneubauten über Jahre prüftechnisch begleitet, unter anderem Neurath BoA 2 und 3, Wilhelmshaven, Rotterdam, Maasvlakte und das GuD-Kraftwerk Lausward. Bei Revisionen und ungeplanten Ausfällen sind wir ad hoc innerhalb weniger Stunden vor Ort.",
     ["Durchstrahlung (RT)", "Ultraschall (UT)", "Magnetpulver (MT)", "Eindringprüfung (PT)", "Sichtprüfung (VT)"], ("kraftwerke-energie.html", "Mehr zu Kraftwerken")),
    ("chemie", "Chemie", "kolonne", "Kolonne mit Rohrleitung, Schweißnaht leuchtet",
     "Im laufenden Betrieb, bei Revisionen und bei ungeplanten Betriebsunterbrechungen. In mehreren Chemieparks ist PELZ dauerhaft vor Ort, mit eigenem Büro, Filmentwicklungslabor und Röntgenraum: bei OXEA in Oberhausen, bei ALTRAD und bei Basell in Wesseling. SCC**-zertifiziert.",
     ["Revision und Shutdown", "On-Stream-Inspektion", "Einsätze im Rahmenvertrag", "ZfP-Beratung"], None),
    ("oel-gas", "Öl und Gas", "tank", "Kugelbehälter, Prüfband läuft über die Schale",
     "Raffinerien, Leitungsnetze, Gasspeicher und Wasserstoff. In der Rheinland Raffinerie von Shell in Köln-Godorf hat PELZ einen eigenen Stützpunkt. Aktuell prüft PELZ beim Bau des Wasserstoff-Kernnetzes die Rundnähte im Pipelinebau mit Durchstrahlung. Druckbehälter, Kessel und andere Behälter prüfen wir nach den Anforderungen der Druckbehälterrichtlinien.",
     ["Durchstrahlung im Pipelinebau", "Ultraschall", "Magnetpulver", "Eindringprüfung", "Leckageprüfung"], None),
    ("mobilitaet", "Mobilität und Infrastruktur", "bruecke", "Schrägseilbrücke, Seil für Seil geprüft",
     "Beim Neubau einer der weltweit größten Hubbrücken und bei der Instandhaltung der höchsten Eisenbahnbrücke Deutschlands haben die Spezialisten von PELZ lückenlos geprüft. Dazu kommen Bahn, Automobil und Luftfahrt: sicherheitsrelevante Bauteile in Serien- oder Einzelprüfung, als Rolls Royce approved supplier für UT, PT und ET.",
     ["Brücken und Stahlbau", "Bahn", "Automobil", "Luftfahrt", "Prüf-, Sortier- und Nacharbeit"], None),
    ("verteidigung", "Verteidigung", "schiff", "Schiffsrumpf, Prüfband läuft über die Schweißnähte",
     "Verteidigung gehört zu den Märkten der Gruppe. Für Hersteller und Zulieferer prüfen wir Schweißverbindungen, Guss- und Schmiedeteile mit den Verfahren der Gruppe, akkreditiert nach DIN EN ISO/IEC 17025 und mit lückenloser Dokumentation. Welche Bauteile und Verfahren für Ihr Vorhaben passen, klären wir im Gespräch.",
     ["Durchstrahlung", "Ultraschall", "Magnetpulver", "Eindringprüfung", "Sichtprüfung"], None),
]
WEITERE_BRANCHEN = [
    ("luftfahrt", "Luftfahrt", "turbine", "Triebwerk, Schaufel für Schaufel geprüft",
     "Rolls Royce approved supplier für UT, PT und ET inklusive der SABRe 2 Bestimmungen, dazu Rolls Royce approved supervisor Level 3 für ET und PT.",
     ["Ultraschall (UT)", "Eindringprüfung (PT)", "Wirbelstrom (ET)"], None),
    ("behaelter-kran", "Behälter- und Kranbau", "kran", "Turmdrehkran, Prüfband läuft über den Mast",
     "Druckbehälter und Kessel nach den Druckbehälterrichtlinien. Bei Krananlagen finden die Prüfer bautechnische Fehler, Korrosion oder Abnutzung in der Struktur, nach aktuellem Normenstand und Kundenvorgaben.",
     ["Durchstrahlung", "Ultraschall", "Magnetpulver", "Eindringprüfung", "Leckageprüfung"], None),
    ("guss-schmiede", "Gießereien und Schmieden", "guss", "Guss-T-Stück, Prüfband läuft durch das Bauteil",
     "Gussstücke auf Volumenfehler und Einschlüsse, Schmiedestücke auf Schmiedefalten, Risse oder Kerben. Oberflächenfehler arbeitet PELZ auf Wunsch mechanisch aus, zum Beispiel durch Schleifen.",
     ["Durchstrahlung", "Ultraschall", "Magnetpulver", "Farbeindringprüfung"], None),
]
REFERENZ_LOGOS = [("Vattenfall", "vattenfall.svg", 3.0), ("Siemens", "siemens.svg", 4.2), ("GE", "ge.svg", 1.0), ("Deutsche Bahn", "deutsche-bahn.svg", 1.43), ("Brose", "brose.svg", 3.7)]


def schwerpunkte_sec(idx):
    def btn(sl, n, on, num=""):
        return '<button type="button" aria-expanded="%s" aria-controls="br-%s">%s%s</button>' % ("true" if on else "false", sl, '<span class="n">%s</span>' % num if num else "", e(n))

    def pan(sl, n, sh, cap, t, vs, lnk, on, kick):
        more = '<a class="btn ghost" href="%s">%s</a>' % (lnk[0], e(lnk[1])) if lnk else ""
        return ('<div class="br-p" id="br-%s"%s><figure><canvas class="pc3d" data-shape="%s" aria-hidden="true"></canvas><figcaption>%s</figcaption></figure>'
                '<div><p class="k">%s</p><h3>%s</h3><p>%s</p><ul class="br-v">%s</ul><p class="br-cta"><a class="btn" href="#check">Prüfbedarf klären</a>%s</p></div></div>'
                % (sl, "" if on else " hidden", sh, e(cap), kick, e(n), e(t), "".join("<li>%s</li>" % e(v) for v in vs), more))
    sek_btns = "".join(btn(x[0], x[1], i == 0, "%02d" % (i + 1)) for i, x in enumerate(SEKTOREN))
    more_btns = "".join(btn(x[0], x[1], False) for x in WEITERE_BRANCHEN)
    pans = "".join(pan(*x, on=(i == 0), kick="Sektor %02d" % (i + 1)) for i, x in enumerate(SEKTOREN)) + "".join(pan(*x, on=False, kick="Beispiel") for x in WEITERE_BRANCHEN)
    return ('<section class="mist" id="schwerpunkte"><div class="wrap">%s<div class="br-tabs sek rv" role="group" aria-label="Sektoren">%s</div><div class="br-panels">%s</div>'
            '<div class="more-br rv"><p class="idx">Außerdem</p><div class="br-tabs">%s</div><a href="freizeitparks-fahrgeschaefte.html">Freizeitparks und Fahrgeschäfte</a><a href="unternehmen.html#maerkte">Alle Märkte</a></div></div></section>'
            % (head(idx, "Branchen", "Fünf Sektoren, ein Ansprechpartner.", "In diesen Sektoren prüft die Gruppe am meisten und wächst weiter. Wählen Sie einen Sektor für Beispiele und Verfahren."), sek_btns, pans, more_btns))


def referenzen_sec(idx):
    def tile(n, f, r, hide):
        return '<li%s><img src="assets/img/ref/%s" alt="%s" width="%d" height="48" loading="lazy" style="--r:%s"></li>' % (' aria-hidden="true"' if hide else "", f, "" if hide else "Logo " + e(n), round(48 * r), r)
    # Band = Satz zweimal hintereinander, die Animation verschiebt um genau einen Satz
    one = [tile(n, f, r, False) for n, f, r in REFERENZ_LOGOS] + [tile(n, f, r, True) for n, f, r in REFERENZ_LOGOS]
    names = '<div class="marquee" role="region" aria-label="Kunden (Auswahl)"><ul class="mq-track">%s%s</ul></div>' % ("".join(one), "".join(o.replace("<li>", '<li aria-hidden="true">').replace('alt="Logo ', 'data-a="') for o in one))
    vor_ort = [o for o in ORTE if o[2].startswith("@")]
    vo = "".join("<li><b>%s</b><span>%s</span></li>" % (e(o[2][1:]), e(o[0])) for o in vor_ort)
    return """<section class="void" id="referenzen"><div class="wrap">%s
<div class="rv">%s</div><p class="wm-cap rv">Auswahl aus Kunden der BLOCK Materialprüfungsgesellschaft</p>
<div class="ref-grid rv">
<div><h3>Approvals</h3><ul class="lines">%s</ul></div>
<div><h3>Dauerhaft vor Ort bei Kunden</h3><ul class="lines onsite">%s</ul></div>
<div><h3>Kraftwerksneubauten (Auswahl)</h3><ul class="lines"><li>Kraftwerk Neurath, BoA 2 und 3</li><li>Kraftwerk Wilhelmshaven</li><li>Kraftwerk Rotterdam</li><li>Kraftwerk Maasvlakte</li><li>GuD-Kraftwerk Lausward</li></ul></div>
</div><p class="tool-links deeper on-dark rv"><span>Tiefer einsteigen</span><a href="unternehmen.html#zertifikate">Zertifikate und Genehmigungen</a><a href="unternehmen.html#unternehmen">Die vier Unternehmen</a><a href="standorte.html">Alle Standorte</a></p></div></section>""" % (head(idx, "Referenzen", "Für wen wir prüfen.", "Konzerne, Betreiber und Mittelstand vertrauen seit Jahrzehnten auf die Unternehmen der Gruppe."), names, "".join("<li>%s</li>" % e(a) for a in APPROV), vo)


TOOLS = [("finder", "Verfahrens-Finder", "Welches Prüfverfahren passt zu meinem Bauteil? Vier Fragen, sofort ein Ergebnis.", "werkzeuge.html#finder"),
         ("fristen", "Zertifikats-Fristen", "Wann läuft meine Qualifikation nach ISO 9712 ab? Fristen berechnen und in den Kalender übernehmen.", "werkzeuge.html#fristen"),
         ("kalender", "Prüfkalender Fahrgeschäfte", "Nächste Prüfung eintragen, rechtzeitig erinnert werden.", "freizeitparks-fahrgeschaefte.html#werkzeug"),
         ("revision", "Revision planen", "Revisionstermin und Komponenten angeben, wir melden uns mit einem Prüfkonzept.", "kraftwerke-energie.html#werkzeug"),
         ("foerder", "Förder-Check", "Wird meine Umschulung oder Weiterbildung gefördert? Drei Fragen, sofort eine Orientierung.", "werkzeuge.html#foerder")]


def werkzeuge_teaser(idx):
    cards = "".join('<a class="tool-card rv" href="%s"><span class="n">%02d</span><h3>%s</h3><p>%s</p><span class="ar" aria-hidden="true">→</span></a>' % (h, i + 1, e(n), e(t)) for i, (_, n, t, h) in enumerate(TOOLS))
    return '<section id="werkzeuge"><div class="wrap">%s<div class="tool-grid">%s</div></div></section>' % (
        head(idx, "Werkzeuge", "Kostenlose Werkzeuge für Ihren Prüfalltag.", "Kleine Helfer aus der Praxis unserer Prüfer. Ergebnis sofort, auf Wunsch per E-Mail."), cards)


def tool_box(kind):
    """Platzhalter, den leads.js mit dem jeweiligen Werkzeug füllt."""
    return '<div class="tool-app" data-tool="%s" aria-live="polite"><noscript><p>Dieses Werkzeug benötigt JavaScript. Sie erreichen uns auch über das <a href="index.html#kontakt">Kontaktformular</a>.</p></noscript></div>' % kind


def branche(sp):
    fig = '<figure class="lead-fig pc-fig rv"><canvas class="pc3d big" data-shape="%s" role="img" aria-label="Drehbares 3D-Modell: %s"></canvas><figcaption><span>Ziehen zum Drehen</span><span>%s</span></figcaption></figure>' % (
        sp["shape"], "Kühlturm mit Rohrleitung, ein Prüfband läuft über die Schale" if sp["shape"] == "kuehlturm" else "Riesenrad, ein Prüfpunkt wandert über die Schweißverbindungen", e(sp["kicker"]))
    b = [page_head('<a href="index.html">Startseite</a> / <a href="index.html#schwerpunkte">Branchen</a>', sp["h1"], sp["lead"],
                   '<a class="btn" href="#werkzeug">%s</a><a class="btn ghost" href="index.html#kontakt">Unverbindlich anfragen</a>' % ("Revision planen" if sp["tool"] == "revision" else "Prüfkalender anlegen"), None).replace("</div></section>", fig + "</div></section>", 1)]
    b.append('<section><div class="wrap"><div class="sh"><p class="idx"><span>01</span>Überblick</p><div class="split narrow"><div class="prose rv">%s</div>%s</div></div></div></section>'
             % ("".join("<p>%s</p>" % e(p) for p in sp["paras"]), aside(sp["partner"])))
    ph = "".join('<div><span class="n">%02d</span><h3>%s</h3><p>%s</p></div>' % (i + 1, e(n), e(t)) for i, (n, t) in enumerate(sp["phasen"]))
    b.append('<section class="void"><div class="wrap">%s<div class="phasen rv">%s</div></div></section>' % (head("02", "Ablauf", "So arbeiten wir.") , ph))
    li = "".join('<div><h3>%s</h3>%s</div>' % (e(n), ul(it, "lines")) for n, it in sp["listen"])
    usp = ""
    if sp["usp"]:
        usp = '<div class="usp rv"><p class="idx">Unser Vorteil</p><h3>%s</h3><p>%s</p>%s</div>' % (e(sp["usp"][0]), e(sp["usp"][1]), "<p class=\"beleg\">%s</p>" % e(sp["beleg"]) if sp["beleg"] else "")
    b.append('<section class="mist"><div class="wrap">%s<div class="cols3 rv">%s</div>%s</div></section>' % (head("03", "Im Detail", "Anlagen, Bauteile und Verfahren."), li, usp))
    b.append('<section class="void"><div class="wrap">%s<div class="ref-slot wide rv"><p>Hier zeigen wir ausgewählte Projekte mit Kunde, Anlage, Zeitraum und Leistung.</p><p class="pv">Vorschau: Die Referenzen werden nach Freigabe durch die Kunden ergänzt.</p></div></div></section>'
             % head("04", "Referenzen", "Projekte aus dieser Branche."))
    t = {"revision": ("Revision planen", "Nennen Sie uns Zeitraum und Komponenten. Wir melden uns mit einem Vorschlag für Verfahren, Personal und Ablauf."),
         "kalender": ("Prüfkalender", "Tragen Sie Ihre Fahrgeschäfte und den nächsten Prüftermin ein. Sie erhalten den Termin für Ihren Kalender und auf Wunsch eine Erinnerung per E-Mail.")}[sp["tool"]]
    b.append('<section class="mist" id="werkzeug"><div class="wrap">%s%s</div></section>' % (head("05", "Werkzeug", t[0], t[1]), tool_box(sp["tool"])))
    b.append(cta_band())
    page(sp["slug"] + ".html", sp["title"], sp["desc"], "\n".join(b), extra='<script src="assets/pc3d.js?v=21" defer></script>')


def werkzeuge():
    b = [page_head('<a href="index.html">Startseite</a> / Werkzeuge', "Werkzeuge für Ihren Prüfalltag.",
                   "Kostenlos und ohne Anmeldung nutzbar. Das Ergebnis sehen Sie sofort, auf Wunsch schicken wir es Ihnen per E-Mail.")]
    b.append('<section id="finder"><div class="wrap">%s%s</div></section>' % (head("01", "Verfahrens-Finder", "Welches Prüfverfahren passt?", "Vier Fragen zu Bauteil und Fragestellung. Das Ergebnis ist eine erste Orientierung, das endgültige Verfahren legen unsere Prüfaufsichten nach Norm und Bauteil fest."), tool_box("finder")))
    b.append('<section class="mist" id="fristen"><div class="wrap">%s%s</div></section>' % (head("02", "Zertifikats-Fristen", "Wann läuft Ihre Qualifikation ab?", "Für Prüfpersonal nach DIN EN ISO 9712, Strahlenschutz und ADR. Laut unserer Akademie gelten diese Nachweise fünf Jahre, die Verlängerung nach ISO 9712 wird innerhalb von sechs Monaten vor Ablauf beantragt."), tool_box("fristen")))
    b.append('<section id="foerder"><div class="wrap">%s%s</div></section>' % (head("03", "Förder-Check", "Wird Ihre Aus- oder Weiterbildung gefördert?", "Für Umschulung, Weiterbildung und Kurse bei der OMNITEST Ausbildung und Training GmbH. Drei Fragen, die Angaben stammen von oatg.de."), tool_box("foerder")))
    rest = "".join('<a class="tool-card rv" href="%s"><span class="n">%02d</span><h3>%s</h3><p>%s</p><span class="ar" aria-hidden="true">→</span></a>' % (h, i + 4, e(n), e(t)) for i, (_, n, t, h) in enumerate(TOOLS[2:4]))
    b.append('<section class="mist"><div class="wrap">%s<div class="tool-grid two">%s</div></div></section>' % (head("04", "Für Ihre Branche", "Weitere Werkzeuge."), rest))
    b.append(cta_band())
    page("werkzeuge.html", "Werkzeuge: Verfahrens-Finder, Zertifikats-Fristen, Förder-Check | OMNITEST",
         "Kostenlose Werkzeuge für Prüfpraxis: Welches ZfP-Verfahren passt zu meinem Bauteil? Wann läuft meine Qualifikation nach ISO 9712 ab?", "\n".join(b), current="werkzeuge.html")


def admin():
    b = ['<section class="admin"><div class="wrap"><div class="adm-head"><div><p class="idx">Interner Bereich</p><h1>Anfragen</h1></div><div class="adm-act"><button class="btn ghost sm" type="button" data-demo>Beispieldaten laden</button><button class="btn sm" type="button" data-csv>Als CSV exportieren</button></div></div>'
         '<div class="note"><p><strong>Vorschau des Admin-Bereichs.</strong> Beim Livegang läuft er mit Login und Server, und jede Anfrage löst eine E-Mail an die zuständige Firma aus. In dieser Vorschau sehen Sie nur Anfragen, die in diesem Browser abgeschickt wurden, sowie Beispieldaten.</p></div>'
         '<div id="admin-app" aria-live="polite"></div></div></section>']
    page("admin.html", "Anfragen | OMNITEST intern", "Interner Bereich: Anfragen aus Website, Bedarfs-Check und Werkzeugen.", "\n".join(b), extra='<script src="assets/admin.js?v=21" defer></script>')


def unternehmen():
    B = HOME_EXTRA
    intro = B["intro"].replace('<p class="idx"><span>01</span>Gruppe</p>', '<p class="idx"><span>01</span>Gruppe</p>')
    b = [page_head('<a href="index.html">Startseite</a> / Unternehmen', "Vier Unternehmen, eine Anfrage.",
                   "OMNITEST Quality Alliance bündelt Prüfung, Analytik, Personal und Ausbildung. Sie wenden sich an uns, wir geben Ihr Anliegen an das zuständige Unternehmen weiter.",
                   '<a class="btn" href="index.html#kontakt">Prüfung anfragen</a><a class="btn ghost" href="standorte.html">Standorte</a>'),
         intro, B["firms"], B["maerkte"], B["dienst"], B["verfahren"], B["zert"], cta_band()]
    page("unternehmen.html", "Unternehmen der OMNITEST Gruppe: PELZ, BLOCK, ANERGA, OATG | OMNITEST",
         "Die OMNITEST Quality Alliance: PELZ, BLOCK, ANERGA und OATG. Märkte, Dienstleistungen, Prüfverfahren, Akkreditierungen und Zertifikate.", "\n".join(b), current="unternehmen.html")


def standorte():
    B = HOME_EXTRA
    b = [page_head('<a href="index.html">Startseite</a> / Standorte', "Zwölf Standorte und Stützpunkte, weltweit im Einsatz.",
                   "Standorte mit eigenem Prüfzentrum und Stützpunkte direkt in den Werken unserer Kunden. Für alle Anliegen genügt eine Anfrage an OMNITEST.",
                   '<a class="btn" href="index.html#kontakt">Prüfung anfragen</a>'),
         B["standorte"], cta_band()]
    page("standorte.html", "Standorte der OMNITEST Gruppe | OMNITEST",
         "Standorte und Stützpunkte der OMNITEST Gruppe in Moers, Spelle, Mainaschaff, Berlin, Mülheim an der Ruhr, Recklinghausen, Oberhausen, Köln, Wesseling und Siegen.", "\n".join(b), current="standorte.html")


home()
unternehmen()
standorte()
for sp in SCHWERPUNKTE:
    branche(sp)
werkzeuge()
admin()
for s in SERVICES:
    service(s)
akademie()
legal("impressum.html", "impressum.txt", "Impressum", "Impressum | OMNITEST", "Impressum der OMNITEST GmbH, Otto-Lilienthal-Str. 4, 47445 Moers.")
legal("datenschutz.html", "datenschutz.txt", "Datenschutz", "Datenschutz | OMNITEST", "Datenschutzhinweise der OMNITEST GmbH.")
legal("cookie-hinweise.html", "cookie-hinweise.txt", "Cookie-Hinweise", "Cookie-Hinweise | OMNITEST", "Hinweise zur Verwendung von Cookies durch die OMNITEST GmbH.")
print("ok:", sorted(f for f in os.listdir(HERE) if f.endswith(".html")))
