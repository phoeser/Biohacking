#!/usr/bin/env python3
"""Link auf die Buchseite /buch.html in der Fusszeile aller deutschen Seiten.

Idempotent: setzt den Link genau einmal vor den Impressum-Link und
erkennt ihn beim naechsten Lauf wieder. Englische Seiten bleiben aussen
vor, das Buch ist deutsch.
Aufruf im Repo: python3 buchlink.py   (--pruefen = nur zaehlen)
"""
import os, sys

ANKER = '· <a href="/impressum.html">Impressum</a>'
LINK  = '· <a href="/buch.html">Das Buch</a> '
NEU   = LINK + ANKER

def main():
    pruefen = '--pruefen' in sys.argv
    geaendert = schon = 0
    for wurzel, verz, dateien in os.walk('.'):
        verz[:] = [v for v in verz if v not in ('.git', 'en', 'node_modules')]
        for d in dateien:
            if not d.endswith('.html'):
                continue
            p = os.path.join(wurzel, d)
            with open(p, encoding='utf-8') as f:
                t = f.read()
            if ANKER not in t:
                continue
            if '/buch.html">Das Buch</a>' in t:
                schon += 1
                continue
            neu = t.replace(ANKER, NEU, 1)
            if neu != t:
                geaendert += 1
                if not pruefen:
                    with open(p, 'w', encoding='utf-8') as f:
                        f.write(neu)
    print('buchlink.py: %d Seiten geaendert, %d hatten den Link schon' % (geaendert, schon))

if __name__ == '__main__':
    main()
