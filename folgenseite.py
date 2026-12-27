#!/usr/bin/env python3
"""Folgenseite bauen: folge/<nr>.html und en/folge/<nr>.html aus einer Inhaltsdatei.

Warum (19.12.2026): Der Generator vom 13.12.2026 lag nur in einer Cloud-Umgebung
und war danach weg. Dieser hier liegt im Repo. Vorlage ist die fertige Seite 193
(DE und EN); ersetzt werden Kopf, JSON-LD und die Inhaltsbloecke. Der Kapitelblock
wird entfernt (kapitel.py setzt ihn spaeter), der Kasten „Weitere Folgen" wird
von folgennav.py neu geschrieben.

  python3 folgenseite.py docs/folgenseiten/194.json [weitere.json ...]
  python3 folgennav.py          # danach, fuer Vor/Zurueck
  python3 sitemap_teile.py      # falls die Sitemap neue Seiten braucht

Inhaltsdatei (JSON):
  nr, datum (ISO), spotify (Folgen-ID), ziel {art: thema|tipp, id} oder null,
  link {href, de [grund, name], en [grund, name]} (nur ohne ziel, z. B. ein Evidenzreport),
  de {titel, beschr (110-155 Zeichen), lead, worum, kern [..], grenzen [..]}, en {dieselben Felder}

Das Skript bricht ab, wenn Reste der Vorlage uebrig bleiben.
"""
import datetime, html, json, os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
VORLAGE = 193
V_SPOTIFY = '1koik71mQkCfd1d9Qflxcw'
V_RESTE = ['Muskelerhalt', 'Preserving muscle', 'STEP 1', 'glp1-muskel', V_SPOTIFY, 'Bimagrumab']
MONATE_DE = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni', 'Juli', 'August', 'September',
             'Oktober', 'November', 'Dezember']
MONATE_EN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September',
             'October', 'November', 'December']
HEUTE = datetime.date.today().isoformat()


def e(t):
    return html.escape(t, quote=False)


def ea(t):
    return html.escape(t, quote=True)


def kappen(t, n):
    """Auf n Zeichen kuerzen, an einer Wortgrenze, mit Auslassungszeichen."""
    if len(t) <= n:
        return t
    return t[:n - 1].rsplit(' ', 1)[0].rstrip(' –-,:;') + '…'


def erster_satz(t, n=200):
    """Erster ganzer Satz; Abkuerzungen wie „vs.", „z. B." beenden keinen Satz."""
    abk = ('vs', 'z', 'B', 'ca', 'bzw', 'u', 'a', 'e.g', 'i.e', 'etc', 'Dr', 'St', 'Nr', 'No', 'approx')
    for m in re.finditer(r'[.!?](?=\s|$)', t):
        davor = t[:m.start()].rsplit(' ', 1)[-1]
        if m.group(0) == '.' and (davor in abk or re.fullmatch(r'\d+', davor)):
            continue
        s = t[:m.end()]
        if len(s) >= 40:
            return s if len(s) <= n else kappen(s, n)
    return t if len(t) <= n else kappen(t, n)


def datum_text(iso, en):
    d = datetime.date.fromisoformat(iso)
    return '%s %d, %d' % (MONATE_EN[d.month - 1], d.day, d.year) if en else \
        '%d. %s %d' % (d.day, MONATE_DE[d.month - 1], d.year)


def ersetze(s, muster, neu, anzahl=1, flags=re.S):
    s2, n = re.subn(muster, lambda m: neu, s, flags=flags)
    if n != anzahl:
        raise SystemExit('Vorlage passt nicht: %r gefunden %d, erwartet %d' % (muster[:60], n, anzahl))
    return s2


def themenkasten(ziel, en):
    """(grund, name, href) aus der Themen- oder Tippseite, oder None."""
    if not ziel:
        return None
    pfad = '%s%s/%s.html' % ('en/' if en else '', ziel['art'], ziel['id'])
    if not os.path.exists(pfad):
        return None
    s = open(pfad, encoding='utf-8').read()
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    name = html.unescape(re.sub(r'<[^>]+>', '', h1.group(1))).strip() if h1 else ziel['id']
    md = re.search(r'<meta name="description" content="([^"]*)"', s)
    grund = erster_satz(html.unescape(md.group(1)).strip(), 220) if md else ''
    grund = grund.rstrip()
    return grund, name, '/' + pfad


def bauen(inh, en):
    nr = int(inh['nr'])
    t = inh['en' if en else 'de']
    for feld in ('titel', 'lead', 'worum', 'kern', 'grenzen'):
        if not t.get(feld):
            raise SystemExit('Folge %d (%s): Feld %s fehlt' % (nr, 'en' if en else 'de', feld))
    pfad_v = '%sfolge/%d.html' % ('en/' if en else '', VORLAGE)
    s = open(pfad_v, encoding='utf-8').read()
    wort = 'Episode' if en else 'Folge'
    voll = '%s %d: %s' % (wort, nr, t['titel'])
    beschr = t.get('beschr') or erster_satz(t['worum'], 180)
    url = 'https://biohackingkompakt.de/%sfolge/%d.html' % ('en/' if en else '', nr)

    # Kopf
    s = ersetze(s, r'<title>.*?</title>', '<title>%s</title>' % e(kappen(voll, 60)))
    s = ersetze(s, r'<meta name="description" content="[^"]*">',
                '<meta name="description" content="%s">' % ea(beschr))
    s = ersetze(s, r'<meta property="og:title" content="[^"]*">',
                '<meta property="og:title" content="%s | Biohacking Kompakt">' % ea(voll))
    s = ersetze(s, r'<meta property="og:description" content="[^"]*">',
                '<meta property="og:description" content="%s">' % ea(beschr))

    # JSON-LD
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    g = json.loads(m.group(1))
    for k in g['@graph']:
        if k['@type'] == 'PodcastEpisode':
            k['@id'] = url + '#folge'
            k['name'] = t['titel']
            k['episodeNumber'] = nr
            k['datePublished'] = inh['datum']
            if 'dateModified' in k:
                k['dateModified'] = HEUTE
            k['description'] = beschr if en else kappen(t['worum'], 300)
            k['url'] = url
            k['associatedMedia']['contentUrl'] = 'https://open.spotify.com/episode/' + inh['spotify']
            k.pop('hasPart', None)
        elif k['@type'] == 'WebPage':
            k['@id'] = url + '#seite'
            k['url'] = url
            k['name'] = voll + ' | Biohacking Kompakt'
            k['description'] = beschr
            k['dateModified'] = HEUTE
            k['mainEntity'] = {'@id': url + '#folge'}
        elif k['@type'] == 'BreadcrumbList':
            k['itemListElement'][-1]['name'] = '%s %d' % (wort, nr)
    ld = json.dumps(g, ensure_ascii=False, separators=(',', ':'))
    s = s[:m.start(1)] + ld + s[m.end(1):]

    # Adressen der Seite selbst (canonical, hreflang, og:url, Sprachumschalter)
    s = s.replace('/folge/%d.html' % VORLAGE, '/folge/%d.html' % nr)

    # Inhalt
    typ = 'Podcast episode %d (in German)' % nr if en else 'Podcast-Folge %d' % nr
    s = ersetze(s, r'<p class="typ">.*?</p>', '<p class="typ">%s</p>' % typ)
    s = ersetze(s, r'<h1>.*?</h1>', '<h1>%s</h1>' % e(t['titel']))
    s = ersetze(s, r'<p class="unter">.*?</p>', '<p class="unter">%s</p>' % datum_text(inh['datum'], en))
    s = ersetze(s, r'<p class="lead">.*?</p>', '<p class="lead">%s</p>' % e(t['lead']))
    mk = re.search(r'(<section class="kurz">\s*<h2>[^<]*</h2>\s*)<p>.*?</p>(\s*</section>)', s, re.S)
    if not mk:
        raise SystemExit('Vorlage: Abschnitt kurz nicht gefunden')
    s = s[:mk.start()] + mk.group(1) + '<p>%s</p>' % e(t['worum']) + mk.group(2) + s[mk.end():]
    mb = re.search(r'(<section class="belegt">\s*<h2>[^<]*</h2>\s*<ul>\n).*?(\n\s*</ul>\s*</section>)', s, re.S)
    if not mb:
        raise SystemExit('Vorlage: Abschnitt belegt nicht gefunden')
    punkte = '\n'.join('        <li>%s</li>' % e(p) for p in t['kern'])
    s = s[:mb.start()] + mb.group(1) + punkte + mb.group(2) + s[mb.end():]
    s = ersetze(s, r'\n?    <!-- kapitel:start -->.*?<!-- kapitel:end -->', '')
    mg = re.search(r'(<section>\s*<h2>(?:Wo die Daten aufhören|Where the data stop)</h2>\n).*?(\n\s*</section>)', s, re.S)
    if not mg:
        raise SystemExit('Vorlage: Abschnitt Grenzen nicht gefunden')
    absaetze = '\n'.join('      <p>%s</p>' % e(p) for p in t['grenzen'])
    s = s[:mg.start()] + mg.group(1) + absaetze + mg.group(2) + s[mg.end():]

    # Anhoeren
    s = s.replace('https://open.spotify.com/episode/' + V_SPOTIFY,
                  'https://open.spotify.com/episode/' + inh['spotify'])
    note = 'Published on %s.' % datum_text(inh['datum'], True) if en else \
        'Veröffentlicht am %s.' % datum_text(inh['datum'], False)
    s = ersetze(s, r'<p class="pod-note">.*?</p>', '<p class="pod-note">%s</p>' % note)

    # Kasten „Das Thema in der Datenbank"
    kasten = themenkasten(inh.get('ziel'), en)
    link = inh.get('link')      # statt eines Themas, z. B. ein Evidenzreport
    if not kasten and link:
        kasten = tuple(link['en' if en else 'de']) + (link['href'],)
    mv = re.search(r'\n    <section class="vw">\s*<h2>(?:Das Thema in der Datenbank|The topic in the database)</h2>.*?</section>\n',
                   s, re.S)
    if not mv:
        raise SystemExit('Vorlage: Themenkasten nicht gefunden')
    if kasten:
        grund, name, href = kasten
        ueb = 'The topic in the database' if en else 'Das Thema in der Datenbank'
        if not inh.get('ziel'):
            ueb = 'Read more' if en else 'Zum Nachlesen'
        neu = ('\n    <section class="vw">\n      <h2>%s</h2>\n      <ul>\n'
               '        <li><span class="vw-grund">%s</span><a href="%s">%s</a></li>\n'
               '      </ul>\n    </section>\n') % (ueb, e(grund), href, e(name))
    else:
        neu = '\n'
    s = s[:mv.start()] + neu + s[mv.end():]

    # Stand und Newsletter-Quelle
    s = ersetze(s, r'(Stand|Last updated): \d{4}-\d{2}-\d{2}\.',
                '%s: %s.' % ('Last updated' if en else 'Stand', HEUTE))
    s = s.replace('value="folge/%d"' % VORLAGE, 'value="folge/%d"' % nr)

    # Reste der Vorlage?
    if nr != VORLAGE:
        ohne_nav = re.sub(r'<!-- folgennav:start -->.*?<!-- folgennav:end -->', '', s, flags=re.S)
        reste = [r for r in V_RESTE if r in ohne_nav]
        if re.search(r'(?<![\d.,])%d(?![\d.,])' % VORLAGE, re.sub(r'\?v=[0-9a-f]+', '', ohne_nav)) and \
                str(VORLAGE) not in json.dumps(t, ensure_ascii=False):
            reste.append(str(VORLAGE))
        if reste:
            raise SystemExit('Folge %d (%s): Reste der Vorlage: %s' % (nr, 'en' if en else 'de', reste))
    ziel = '%sfolge/%d.html' % ('en/' if en else '', nr)
    open(ziel, 'w', encoding='utf-8').write(s)
    return ziel


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for p in sys.argv[1:]:
        inh = json.load(open(p, encoding='utf-8'))
        print(bauen(inh, False), bauen(inh, True))


if __name__ == '__main__':
    main()
