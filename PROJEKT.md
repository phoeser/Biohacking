# Biohacking Kompakt — Projektdokumentation

Stand: 25.10.2026 · Diese Datei ist die maßgebliche Beschreibung des Projekts.
`CLAUDE.md` enthält die harten Arbeitsregeln, `DEPLOY.md` den Deploy-Weg im
Detail. Bei Widersprüchen gilt diese Datei.

---

## 1. Was das Projekt ist

**biohackingkompakt.de** ist eine deutschsprachige Informationsseite zu
Longevity, Supplements, Peptiden, Behandlungen und Messmethoden. Dazu erscheint
täglich eine Podcastfolge.

Das Unterscheidungsmerkmal ist nicht die Themenauswahl — die haben andere auch —
sondern dass **jede Aussage eine offengelegte Evidenzeinordnung trägt**. Die
Seite sagt bei jeder Substanz ausdrücklich, was belegt ist und wo die Daten
aufhören, inklusive der Fälle, in denen das unbequem ist.

**Betreiber:** Paul Höser, gewerblich (USt-IdNr. im Impressum).
**Kontakt nach außen:** kontakt@biohackingkompakt.de.

### Der Ton — die wichtigste Regel

Biohacking-Seite, **kein Debunking-Blog.** Die Reihenfolge ist immer: erst
benennen, was trägt, dann sagen, wo die Daten aufhören. Belegte Einschränkungen
bleiben ungeschönt drin — sie sind das Produkt — aber sie stehen *nach* der
Substanz und bekommen nicht mehr Raum als sie.

Deutsch, Du-Form, echte Umlaute, „so" als Anführungszeichen. Keine
Ausrufezeichen, keine Marketingsprache, keine Emojis im Fließtext.

---

## 2. Architektur

Eine **statische Single-Page-App** aus Vanilla HTML/CSS/JS. Kein Build-Schritt:
was im Repo liegt, ist exakt das, was der Browser lädt.

```
phoeser/Biohacking (main)  →  GitHub Pages  →  Cloudflare DNS  →  biohackingkompakt.de
```

- **Hosting:** GitHub Pages, `CNAME` im Repo-Root
- **DNS:** Cloudflare (Nameserver-Wechsel am 22.08.2026, weil der All-Inkl-
  Privattarif weder SSL noch DNS-Bearbeitung enthält)
- **Domains:** biohackingkompakt.de ist die Hauptdomain; www und phoeser.github.io/Biohacking
  leiten per 301 dorthin. biohacking-kompakt.de (mit Bindestrich) ist ausgelaufen und wurde am
  31.10.2026 aus Cloudflare entfernt – Paul gibt sie bewusst auf.
- **E-Mail:** bleibt bei All-Inkl (Kundennr. 882470, Account w021f7c6)
- **Ein Proxy:** Cloudflare-Worker `bhc-proxy` für die Gemini-Aufrufe, mit
  Rate-Limiting (30 Anfragen/60 s je IP). Kein API-Key im Client.

### Zwei Auslieferungswege für dieselben Inhalte

Das ist der zentrale Punkt, an dem am meisten schiefgehen kann:

1. **Die App** (`index.html` + `js/app.js`) liest die Daten zur Laufzeit aus
   `js/data/*.js`. Routing über Hash (`#experimental/semax`).
2. **Statische Seiten** unter `/thema/`, `/tipp/`, `/vergleich/`, `/glossar/`
   werden aus denselben Daten **vorab erzeugt** und liegen als fertiges HTML im
   Repo. Sie existieren für Google und für LLM-Zitierbarkeit.

**Wer Daten ändert, muss beide Wege nachziehen.** Eine Korrektur nur in
`js/data/` lässt die statische Seite falsch stehen und umgekehrt.

---

## 3. Der Datenbestand

| Datei | Einträge | Inhalt |
|---|---|---|
| `js/data/supplements.js` | 159 | Supplements |
| `js/data/experimental.js` | 215 | Peptide und Experimentelles (UI-Name „Peptide") |
| `js/data/therapies.js` | 52 | Behandlungen und Verfahren |
| `js/data/tips.js` | 62 | Tipps und Routinen |
| `js/data/khavinson.js` | 14 | Khavinson-Bioregulatoren |
| `js/data/erfahrungen.js` | 21 + 18 | Erfahrungsberichte + SHOPS (Bezugsquellen inkl. Warnungen) |
| `js/data/podcast.js` | 152 | Podcastfolgen mit Sprungzielen |
| `js/data/blutwerte.js` | 27 | Blutmarker mit Referenz- und Zielbereichen |
| `js/data/scores.js` | 502 | BK-Scores (Konstante heißt `BK_SCORES`) |
| `js/data/signalwege.js` | — | Signalwege |
| `js/data/labortests.js` | — | Laborprüfer, Chargen |
| `js/data/products.js` | 3 | Wearable-Empfehlungen |
| `js/data/goals.js` | — | Symptom- und Zielgruppen |
| `js/data/aenderungen.js` | — | Änderungsprotokoll |

**Route `experimental` nie umbenennen** — sie steckt in Hunderten von Links.

### Statische Seiten

Stand 27.10.2026: 460 Themenseiten · 59 Tipp-Seiten · 35 Vergleichsseiten (je 10 neue am 26. und 27.10.) ·
22 Ziel-Seiten unter `/problem/` („Fragen & Beschwerden“) · 5 Glossareinträge ·
151 Folgenseiten · Studien-Datenbank `/studien/` · Seite „Empfehlenswerte Quellen“
`/quellen.html` — alles zusätzlich vollständig auf Englisch unter `/en/`.
1.489 URLs in der `sitemap.xml`.

---

## 4. Der BK-Score

Fünf Achsen, je 0–10, **subjektive Einschätzung des Wissensstands, nicht der
Substanz.** Ein hoher Wert bei der Sicherheits-Datenlage heißt: gut untersucht — nicht: harmlos (auf den Seiten bewusst ohne Zahl, damit der Satz zu jedem Wert passt).

| Achse | Feld | Was sie misst |
|---|---|---|
| Human-Evidenz | `evidenz` | Wie gut am Menschen untersucht |
| Mechanismus | `mechanismus` | Wie gut der Wirkweg verstanden ist |
| Sicherheits-Datenlage | `sicherheit` | Wie gut die Sicherheit untersucht ist |
| Hype-Abstand | `hype` | Abstand zwischen Versprechen und Beleg |
| Anwendungserfahrung | `anwendung` | Seit wann, wie breit am Menschen angewendet |

Die fünfte Achse kam am 29.08.2026 auf Pauls Einwand hin dazu: lange
Anwendungspraxis (etwa Khavinson-Peptide) darf nicht wie Unerprobtheit aussehen.

### Die Label-Falle

**`label` steht nur in `scores.json`. `scores.js` leitet es zur Laufzeit über
`bkLabel()` her.** Wer eine Achse ändert, muss das Label mit derselben Regel neu
rechnen, sonst widersprechen sich App und statische Seite. Die Regel
(`js/data/scores.js`, `function bkLabel`):

```
richtung negativ + evidenz ≥ 6  → Gut untersucht – Wirkung nicht bestätigt
richtung negativ + evidenz ≥ 4  → Untersucht – Nutzen nicht gezeigt
evidenz ≥ 8 und hype ≥ 6        → Gut belegt
evidenz ≥ 8                     → Gut belegt, stark überhöht beworben
evidenz ≥ 6                     → Belegt, mit Einschränkungen
evidenz ≥ 4                     → Dünne Humanevidenz
anwendung ≥ 6                   → Lange angewendet, kaum untersucht
evidenz ≤ 1 + belegLuecke unveroeffentlicht → Am Menschen geprüft, Ergebnisse unveröffentlicht
evidenz ≤ 1                     → Nicht am Menschen untersucht
hype ≤ 3                        → Hype weit vor Evidenz
sonst                           → Experimentell
```

Verteilung (25.10.2026, 502 Einträge): Belegt, mit Einschränkungen 145 ·
Dünne Humanevidenz 135 · Nicht am Menschen untersucht 53 · Hype weit vor Evidenz 49 ·
Gut belegt, stark überhöht beworben 38 · Gut belegt 32 · Lange angewendet, kaum
untersucht 23 · Gut untersucht – Wirkung nicht bestätigt 13 · Untersucht – Nutzen
nicht gezeigt 7 · Experimentell 4 · Am Menschen geprüft, Ergebnisse unveröffentlicht 3.

Die 21 MHC-Einträge bleiben auf Pauls Wunsch **unbewertet** — redaktionelle
Entscheidung, kein Interessenkonflikt (es besteht keine Geschäftsverbindung).

---

## 5. Erfahrungsberichte

`js/data/erfahrungen.js`, 20 Einträge. Zwei Sorten:

- **Eigene Berichte** — Paul hat es selbst angewendet, mit Sternebewertung.
- **Weitergegebene Berichte** — `autor: 'weitergegeben'`. Dann ist
  `bewertung: null` und die App zeigt **keine Sterne**. Das ist eine feste
  Regel: eine Sternebewertung für etwas, das man nicht selbst erlebt hat, wäre
  eine erfundene Bewertung.

Jeder Eintrag hat `scoreRef` (verweist auf den Datenbankeintrag) und `slug` (für
die eigene URL). Kollidiert der Slug mit einem bestehenden Bericht, bekommt der
neue einen eigenen — der Score kommt ohnehin über `scoreRef`.

Nutzer dürfen einreichen (Firestore-Collection `erfahrungen`, pending/approved),
veröffentlicht wird nur mit Pauls Freigabe.

---

## 6. Podcast

152 Folgen (Stand 25.10.2026, teils vorproduziert und terminiert), täglich, auf
Spotify (Show 033JO82L47Sg4YSmPYas0z), Apple Podcasts (6804214652), Amazon Music,
YouTube (über RSS-Sync). RSS: anchor.fm/s/1148b9204/podcast/rss. Seit 16.10.2026
eigene englische Show „Biohacking Kompakt – English Edition“ (Spotify
6SHPqZY376hMGedL77qGM7). Folgentexte auf Spotify beginnen mit „Folge N · “ und
verlinken seit 25.10.2026 im zweiten Absatz die Folgenseite (YouTube übernimmt das
über den RSS-Sync – Beschreibungen nie in YouTube Studio bearbeiten, sonst endet der Sync).
Jede Folgenseite hat „Die Kernaussagen“ und seit 26.10.2026 Kapitelmarken für alle
151 Folgenseiten (`kapitel.py`, siehe Abschnitt 9a).
Neue Folgenseiten baut seit 19.12.2026 `python3 folgenseite.py docs/folgenseiten/<nr>.json`
(DE und EN aus einer Inhaltsdatei, Vorlage ist Seite 193; Aufbau der Datei steht im Kopf des
Skripts). Vorher `python3 zahlcheck_folge.py <inhalt.json> <skript.md> <meta.md>`: Jede Zahl
im deutschen Text muss im Folgenskript oder in der Folgenbeschreibung stehen. Danach
`folgennav.py`, Eintrag in `js/data/podcast.js`, beide Adressen in `sitemap.xml`,
`sitemap_teile.py`, `inhalte.py`, `pod_heute.py`, `buster.py`. `verwandt.py` dabei nicht
blind über alle Themenseiten laufen lassen (ändert rund 300 Seiten ohne Bezug zur Folge).

- Zwei Stimmen, **Paul und Paula**. Charakterzeichnung: *neugierig gegen streng* —
  Paul fasziniert vom Mechanismus, Paula streng bei der Frage, was das belegt.
  Beide auf derselben Seite. Vier Dialogregeln: Paula unterbricht, nicht jede
  Frage bekommt eine Antwort, einmal je Folge ändert jemand sichtbar seine
  Meinung, lange Turns werden geteilt.
- **Update-Folgen (seit 03.11.2026, Dauerregel):** jede Woche eine neu geschriebene und neu vertonte Folge zu einem Top-Thema (Retatrutid, Testosteron, BPC-157, GHK-Cu …) – was seit der ersten Folge neu ist. Erscheint sonntags anstelle der regulären Folge; die verdrängte Folge rückt ans Ende der Warteschlange (behält ihre Nummer), das Update bekommt die nächste freie Nummer (erste: 156 Retatrutid, 08.11.2026, verdrängt 131). Regeln in der Serienbibel und `ANLEITUNG-FOLGENPRODUKTION.md` (Pauls Ordner `Claude outputs/serienbibel/`).
- **News-Folgen (seit 06.11.2026, Dauerregel):** jeden Freitag eine Folge mit den neuesten Entwicklungen im Biohacking (neue Studien der Woche, Community & Trends, kurz „Neu auf der Seite“), 10–12 Minuten, ersetzt die reguläre Freitagsfolge; die verdrängte Folge rückt ans Ende. Recherche gemeinsam mit dem Newsletter. Regeln in `ANLEITUNG-FOLGENPRODUKTION.md`.
- **Unterhaltung vor Wissenschaft (seit 08.11.2026, Dauerregel für neu produzierte Folgen):** am Anfang erklären, was der Stoff ist, die Idee dahinter und was er Gutes können soll; ein, zwei belegte Anekdoten je Folge; Wissenschaft dosiert; BK-Score höchstens ein, zwei Sätze am Rande. Vorproduzierte Folgen bleiben. „LEITLINIE 2“ in `ANLEITUNG-FOLGENPRODUKTION.md` und Serienbibel.
- **Die Folgen erwähnen nie, dass der Podcast KI-produziert ist.**
- `js/data/podcast.js` hält je Folge Titel, Datum, `ab` (Freischaltzeit,
  08:00 UTC) und `ziel` (Sprungziel in die Datenbank). Ohne Sprungziel sind noch
  die Folgen 87, 88, 89, 92, 100.
- Skripte sind für die Vertonung geschrieben, deshalb stehen **Zahlen
  ausgeschrieben** („neunzehnhunderteinundneunzig"). Wer daraus Seitentext macht,
  überträgt sie in Ziffern und legt eine Belegdatei an.

---

## 7. Recht und Kennzeichnung

Das ist der Teil, bei dem Fehler teuer sind.

- **Keine medizinische Diagnose**, immer Disclaimer.
- **Keine Dosierungsangaben bei nicht zugelassenen Wirkstoffen** (§ 3a HWG).
  Wirkung beschreiben ja, Handlungsanleitung nein.
- **Affiliate-Kennzeichnung ist im Code erzwungen** — Badge „Anzeige" plus
  Provisionshinweis, automatisch bei `affiliate.aktiv`, auch bei einzelnen
  Erfahrungsberichten (`anzeige`) und auch dann, wenn nur ein Rabattcode und gar
  kein Link kommuniziert wird. Der Helfer `affHinweis()` nennt den Kundenvorteil,
  wenn einer existiert — die pauschale Behauptung „für dich ändert sich der Preis
  nicht" war falsch, wo Rabattcodes hinterlegt sind.
- **Sieben Wirkstoffe bekommen nie einen Affiliate-Link:** Melatonin, 5-HTP,
  Berberin, NMN, Apigenin, Pterostilben, Fadogia Agrestis (Arzneimittel- bzw.
  Novel-Food-Status). Ashwagandha nur mit Warnhinweis (BfR 039/2024).
- **Peptid- und Graumarkt-Anbieter bekommen nie einen klickbaren Link.**
- **Rx-Vermittlung:** Ein Vermittlungsportal für ein verschreibungspflichtiges
  Mittel ist selbst unzulässige Publikumswerbung (BGH 26.03.2026, I ZR 74/25).
  Deshalb beziehen sich Beschreibung und Empfehlung zu Adon Health ausschließlich
  auf die Diagnostik, nie auf die Therapie.
- Rabattcodes im Podcast müssen **gesprochen** gekennzeichnet werden.
- `schema.org` bewusst **ohne** MedicalWebPage, Drug, DietarySupplement — diese
  Typen behaupten medizinischen Charakter. Verwendet werden Organization,
  WebSite, Person, Article, FAQPage, PodcastSeries, PodcastEpisode (mit Clip für
  Kapitel), Dataset, BreadcrumbList, CollectionPage, ItemList.
  Seit 14.11.2026 (schema_plus.py, Variante 2): DefinedTerm „BK-Score" als
  measurementTechnique der Score-PropertyValues; Wirkstoff-Knoten bleibt Thing,
  nur bei eindeutiger ChEMBL-Zuordnung MolecularEntity (biochemisch, nicht medizinisch).
- **Bezugsquellen für Peptide:** nur als Eintrag ohne Link und ohne Affiliate;
  ohne eigene Erfahrungsberichte ohne Sterne (z. B. mypept.eu, seit 25.10.2026).

### Affiliate-Stand

| Partner | Status |
|---|---|
| Naturtreu | aktiv (UpPromote, NT15-KOMPAKT 15 % neu, NT10-KOMPAKT 10 % Bestand; ab 01.01.2027 NT15 fuer alle, NT10 laeuft am 31.03.2027 aus) |
| MoleQlar | aktiv (10 % netto, Code biohackingkompakt10) |
| Adon Health | aktiv (GoAffPro, Code PH, 20 € je Bestellung) |
| NORSAN | aktiv (Code ES377) |
| Wellness Anarchy | nur Leserrabatt, **keine** Provision (Code BIOHACKING10, 10 %, einmal pro Kunde, seit 01.01.2027; `provision: false`, daher nicht im Partnerkasten der Startseite) |
| Awin | Bewerbungen HAWLIK, Shop Apotheke DE |
| Webgains | Anmeldung 13.09. eingereicht, Ziel Polar |
| LaVita | bewusst **kein** Partnerlink |

---

## 8. Deploy

Ausführlich in `DEPLOY.md`. **Stand 25.10.2026 gilt vorrangig dieser Weg:**

- Änderungen in der Cloud-Arbeitskopie bauen, `git add`, `git write-tree` = Soll-Tree.
- Paket (tar.gz) auf Pauls Rechner legen (`.deploy/_arbeitsdateien/`), dort
  `inkr2.py <basis-sha> <branch> "<nachricht>"`: baut den Tree in Paketen zu
  40–60 Dateien **mit Inhalt** (statt Einzel-Blobs) auf und legt Commit + Branch an.
  Hintergrund: Mehr als ~300 Einzel-Blobs lösen GitHubs Secondary Rate Limit
  (403) aus; Trees mit mehr als ~800 Einträgen laufen in 422-Timeouts.
- Tree-SHA mit dem lokalen Soll-Tree vergleichen, dann PR über den
  GitHub-Konnektor anlegen und squash-mergen.
- Live-Prüfung: Blob-SHA der ausgelieferten Dateien gegen lokal (Stichproben bzw.
  alle geänderten HTML), danach `indexnow.py` mit den geänderten Seiten.

Ältere Wege (weiter gültig als Rückfall):

- **`git push` geht aus Claude-Sitzungen nicht** — der Proxy gibt das Repo nicht
  frei (403). Von Pauls Rechner aus läuft `.deploy/bk.py` (`pull` vor jeder
  Änderung, dann `push`).
- **Kleine Dateien (< ca. 50 KB):** GitHub-Konnektor.
- **Große Dateien** (`app.js` 144 KB, `style.css` 127 KB, `index.html` 61 KB,
  `erfahrungen.js` 71 KB, `experimental.js` 214 KB, `scores.js` 189 KB,
  `supplements.js` 123 KB): Browser-Upload über
  `github.com/phoeser/Biohacking/upload/main/<ordner>`.
- **Der Commit-Knopf wird nicht geklickt**, sondern per
  `b.form.requestSubmit(b)` ausgelöst. Nach großem Upload 45 s in einem eigenen
  Bash-`sleep` warten.
- **Cache-Buster** `?v=NNN` in `index.html` an 19 Stellen, aktuell **173** — bei
  jeder JS/CSS-Änderung hochziehen. Statische Seiten haben ihren eigenen Buster
  in `css/thema.css?v=N`.
- **Nach jeder Änderung:** `node --check <datei>` plus Nullbyte-Prüfung
  (OneDrive-Truncation).
- **Verifikation:** Blob-SHA lokal rechnen (`sha1(b'blob %d\0'+inhalt)`) und
  gegen GitHub vergleichen. Ohne diesen Schritt gilt ein Deploy nicht als fertig.

---

## 9. Werkzeuge drumherum

- **MCP-Server „Biohacking Kompakt"** — läuft lokal auf Pauls Rechner, bietet
  Suche in Themen, Scores, Podcast, Erfahrungen und Shops.
- **Reel-Fabrik** (`phoeser/reel-fabrik`) — Videoformate für Instagram und
  TikTok. Fertiges Material höchstens Full HD.
- **Social Post-Planner** (`phoeser/linkedin-post-studio`) — Google Sheet als
  Datenquelle, zwei Make-Szenarien.
- **ElevenLabs** — Vertonung. Vor jedem größeren Lauf Kosten rechnen und nennen.
- **Brand Guidelines** liegen in zwei Kopien: `docs/brand-guidelines.md` hier und
  `BRAND-GUIDELINES-BIOHACKING.md` im Post-Studio. Bei Änderungen beide nachziehen.

---

## 9a. SEO und GEO (Stand 25.10.2026)

- **Search Console:** tägliche Indexierungsanträge über eine Routine
  (Warteschlange `nov2/idx-bloecke.json`, Kontingent ca. 10–15 je Tag).
- **Bing Webmaster Tools:** seit 26.09. eingerichtet; tägliche Routine meldet je
  100 URLs (`nov2/bing-queue.json`, `nov2/BING-ROUTINE.md`), dazu IndexNow nach
  jedem Deploy (`indexnow.py`). Bing speist ChatGPT- und Copilot-Suche.
- **Snippets** (`meta.py`): Titel ≤ 60, Beschreibung ≤ 160 Zeichen, Vorschaubild
  `og.jpg`/`og-en.jpg`, `dateModified` auf Folgenseiten; Kurzfassungen in
  `docs/meta-kurz.json`.
- **Entität** (`entitaet.py`): Organization mit Claim, Logo und `sameAs` aller
  Kanäle; Person Paul Höser mit `sameAs` LinkedIn. Wikidata-Eintrag vorbereitet
  (`nov2/WIKIDATA-ENTWURF.md`), anlegen nach erster Fremderwähnung.
- **WebMCP** (seit 27.10.2026, `js/webmcp.js` + `webmcp.py`): fünf nur lesende Werkzeuge für KI-Assistenten im Browser (Themen suchen, BK-Score, Vergleich, Fragen-Seiten, Studien). Chrome hat WebMCP erst als Vorschau, kein großer Assistent nutzt es bisher – Vorleistung für 2027, keine Ranking-Wirkung.
- **Interne Verlinkung:** „Weitere Themen dazu“ auf den 18 Ziel-Seiten
  (`ziele.py`, kuratiert in `docs/ziele-auswahl.json`), „Ähnliche Themen“ über
  `verwandt.py`.
- **Kapitelmarken** (`kapitel.py`, `docs/folge-kapitel.json`): Zeiten aus der
  Transkription der veröffentlichten Audiodatei (faster-whisper small), Titel
  redaktionell, DE+EN.
- **Empfehlenswerte Quellen** (`/quellen.html`): redaktionell, ohne Shops und
  ohne Linktausch als Bedingung. Partner-Recherche und Anfrage-Entwürfe
  (Podcast-Gastauftritte Paul) in `nov2/SEO-PARTNER.md`,
  `nov2/ANFRAGEN-PODCAST-GAST.md`; Entwürfe im Postfach kontakt@ („Entwürfe“).
- Google-Regel: kein reiner Linktausch; Verweise redaktionell, Gegenleistungslinks
  `rel="sponsored"`.

---

## 10. Qualitätssicherung

- **Zahlen-Audit:** Jede Zahl im erzeugten HTML muss in der Belegdatei des Themas
  vorkommen. Falsch-Positive kommen aus `p.unter` (Substanzcodes wie
  HGH-Fragment 176-191, NN9838, FPF-1070, AT-1001, MTP-131), aus `section.vw`
  (Linktitel) und aus dem BK-Score-Block — diese drei ausschließen.
- **Headline-Regel:** Subjekt ist die Gruppe, nicht der Stoff. „Kaffeetrinker
  sterben seltener. 15–30 %" statt „Kaffee senkt die Sterblichkeit um 30 %".
  Gleiche Zahl, gleiche Wucht, aber wahr.
- **Nichts erfinden, nichts umrechnen, nichts runden.** Wenn eine Quelle zwei
  Werte nennt, stehen beide da und nicht ihre Differenz.
- **Gegen den Bestand prüfen:** Der ChatGPT-Audit vom 29.08.2026 fand 59
  Einträge, deren sichtbarer Text mehr behauptete als der eigene Score hergab.
  Diese Klasse Fehler entsteht immer wieder und gehört bei jedem Ausbau
  mitgeprüft.
- `deploy-check.sh` vergleicht Prüfsummen lokal gegen live.

---

## 11. Offene Punkte (Stand 25.10.2026)

- Abmoderation „Laut ChatGPT der stärkste reine KI-Podcast …“: bewusst so entschieden (06.10.); seit 23.10. nur für neu produzierte Folgen weggelassen, bereits produzierte Folgen bleiben unverändert. Kein offener Punkt.
- Audio-Mängel in alten Folgen (doppelte Abschnitte, abgeschnittene Enden, Lücken), siehe `nov2/STAND.md` 26.10.
- Bing-Index: erst 15 Seiten aufgenommen; Routine fragt täglich 100 an
- Partner-Anfragen: Platzhalter [Schwerpunkte] von Paul, dann Versand nach Freigabe
- Wikidata-Eintrag nach erster unabhängiger Erwähnung
- MITOcare-Partnerantrag gestellt, Freischaltung abwarten (dann Produkte gegen die 7 No-Link-Stoffe prüfen, Anzeige kennzeichnen)
- Rechner-Arbeitskopie: einige Dateien OneDrive-gesperrt – vor Arbeit dort `bk.py pull`
- Tonfehler in veröffentlichten Folgen (doppelte Abschnitte, Lücken, abgeschnittene Enden; Liste `nov2/TONFEHLER.md`): Paul 27.10. – bei der Neuvertonung 1–94 mitkorrigieren (Neuvertonung selbst noch ohne Startfreigabe)

Ältere Punkte (Stand 13.09.2026, teils erledigt – bei Gelegenheit prüfen):

- 45 Podcastseiten aus vorhandenen Skripten — bereit, kein Rechercheaufwand
- 163 dünne Themenseiten ohne Skript — braucht echte Recherche und Pauls Ja
- 20 Skripte ohne passenden Datenbankeintrag (lipoprotein-a, pe-22-28,
  akkermansia, psilocybin, luftqualitaet, menopause-hrt u. a.)
- 5 Podcastfolgen ohne Sprungziel (87, 88, 89, 92, 100)
- 21 tote `synergies`-Ziele
- „Woher du das bekommst"-Block aus SHOPS — diskutiert, nicht gebaut
- ~~Problem-Einstiege~~ — erledigt: 22 Ziel-Seiten unter `/problem/` (4 neue am 27.10.)
- ~~Mails an kontakt@ kommen nicht an~~ — erledigt 12.09.: eigenes Postfach statt Weiterleitung
- Löwenmähne-Neuvertonung, fünf ungeprüfte Voice-Tags, Cloudflare-Token-Ablauf
