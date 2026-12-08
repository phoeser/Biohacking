#!/usr/bin/env python3
"""Block „Was Anwender berichten" auf ausgewählten Themenseiten (deutsch und englisch).

Quelle deutsch: docs/anwender/<id>.json  {"id", "absaetze": [...], "quellen": [[titel, url], ...]}
Seite: thema/<id>.html, sonst tipp/<id>.html; "seite" in der JSON-Datei setzt den Pfad ausdrücklich.
Quelle englisch (seit 08.12.2026): docs/anwender/en/<id>.json, gleiche Form, Übersetzung der deutschen Fassung.
Seite: en/thema/<id>.html, sonst en/tipp/<id>.html; "seite" setzt den Pfad ausdrücklich.
Eingesetzt vor den häufigen Fragen (section.faq), sonst vor den Quellen.
Idempotent zwischen <!-- anwender:start --> und <!-- anwender:end -->.
Nach jedem Neubau einer betroffenen Themenseite erneut ausführen.
"""
import glob, html, json, os, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
START, ENDE = '<!-- anwender:start -->', '<!-- anwender:end -->'
SPRACHEN = [
    {'muster': 'docs/anwender/*.json', 'seiten': ('thema/%s.html', 'tipp/%s.html'),
     'titel': 'Was Anwender berichten',
     'hinweis': 'Erfahrungsberichte sind unkontrollierte Einzelfälle und kein Wirksamkeitsbeleg. Sie zeigen, was Menschen im Alltag erleben.',
     'anker': ('    <section class="faq">', '    <section><h2>Quellen</h2>')},
    {'muster': 'docs/anwender/en/*.json', 'seiten': ('en/thema/%s.html', 'en/tipp/%s.html'),
     'titel': 'What users report',
     'hinweis': 'Experience reports are uncontrolled individual cases and not proof of efficacy. They show what people experience in everyday life.',
     'anker': ('    <section class="faq">', '    <section><h2>Sources</h2>')},
]
n = 0
for L in SPRACHEN:
    for f in sorted(glob.glob(L['muster'])):
        d = json.load(open(f, encoding='utf-8'))
        p = d.get('seite') or next((q for q in (m % d['id'] for m in L['seiten']) if os.path.exists(q)), '')
        if not p or not os.path.exists(p):
            print('fehlt:', f); continue
        s = open(p, encoding='utf-8').read()
        alt = s
        s = re.sub(r'\n?[ \t]*%s.*?%s\n?' % (re.escape(START), re.escape(ENDE)), '\n', s, flags=re.S)
        z = ['    ' + START, '    <section class="anwender">', '      <h2>%s</h2>' % L['titel']]
        z += ['      <p>%s</p>' % html.escape(a.strip(), quote=False) for a in d['absaetze']]
        z.append('      <p class="sc-hinweis">%s</p>' % L['hinweis'])
        if d.get('quellen'):
            z.append('      <ul class="q">')
            z += ['        <li><a href="%s" rel="noopener nofollow" target="_blank">%s</a></li>'
                  % (html.escape(u), html.escape(t)) for t, u in d['quellen']]
            z.append('      </ul>')
        z += ['    </section>', '    ' + ENDE]
        block = '\n'.join(z) + '\n'
        for anker in L['anker']:
            if anker in s:
                s = s.replace(anker, block + anker, 1); break
        else:
            print('kein Anker:', p); continue
        if s != alt:
            open(p, 'w', encoding='utf-8').write(s); n += 1
print('anwender.py: %d Seiten geändert' % n)
