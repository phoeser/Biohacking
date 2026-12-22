#!/usr/bin/env python3
"""Zahlenpruefung fuer Folgenseiten: jede Zahl im deutschen Text einer Inhaltsdatei
(docs/folgenseiten/<nr>.json) muss im Folgenskript (Zahlen ausgeschrieben) oder in der
.meta.md stehen.  python3 zahlcheck_folge.py <inhalt.json> <skript.md> [<meta.md>]"""
import json, re, sys
E1 = ['null', 'ein', 'zwei', 'drei', 'vier', 'fünf', 'sechs', 'sieben', 'acht', 'neun', 'zehn', 'elf', 'zwölf',
      'dreizehn', 'vierzehn', 'fünfzehn', 'sechzehn', 'siebzehn', 'achtzehn', 'neunzehn']
Z = ['', '', 'zwanzig', 'dreißig', 'vierzig', 'fünfzig', 'sechzig', 'siebzig', 'achtzig', 'neunzig']
def u100(n):
    if n < 20: return E1[n]
    e, z = n % 10, n // 10
    return Z[z] if e == 0 else E1[e] + 'und' + Z[z]
def u1000(n):
    h, r = n // 100, n % 100
    out = set()
    rest = u100(r) if r else ''
    if h == 0: return {rest}
    for hw in ([E1[h] + 'hundert'] + (['hundert'] if h == 1 else [])):
        out.add(hw + rest)
    return out
def worte(n):
    out = set()
    if n < 1000: out |= u1000(n)
    elif n < 1000000:
        t, r = n // 1000, n % 1000
        for tw in u1000(t):
            for tpre in ([tw + 'tausend'] + (['tausend'] if t == 1 else [])):
                for rw in (u1000(r) if r else {''}):
                    out.add(tpre + rw)
        if 1100 <= n <= 1999:   # Jahreszahl: neunzehnhundertsechsundneunzig
            for rw in (u1000(n % 100) if n % 100 else {''}):
                out.add(u100(n // 100) + 'hundert' + rw)
    else:
        m, r = n // 1000000, n % 1000000
        for mw in u1000(m):
            out.add(mw + ('million' if m == 1 else 'millionen'))
            out.add(('eine' if m == 1 else mw) + ('million' if m == 1 else 'millionen'))
    if n % 10 == 1 and n % 100 != 11: out |= {w + 's' for w in list(out)} | {w + 'e' for w in list(out)}
    return {w for w in out if w}
def norm(t):
    return re.sub(r'[\s\-–]+', '', t.lower())
def pruefe(text, quelle_roh):
    q = norm(quelle_roh)
    fehl = []
    for m in re.finditer(r'\d[\d.]*(?:,\d+)?', text):
        z = m.group(0).rstrip('.')
        if z in quelle_roh or z.replace('.', '') in quelle_roh: continue
        if ',' in z:
            g, d = z.split(',')
            gi = int(g.replace('.', ''))
            ok = any(norm(w + 'komma' + ''.join(E1[int(c)] if c != '1' else 'eins' for c in d)) in q or
                     norm(w + 'komma' + ''.join(E1[int(c)] for c in d)) in q or
                     (len(d) == 2 and any(norm(w + 'komma' + dw) in q for dw in worte(int(d)))) for w in worte(gi) | ({'null'} if gi == 0 else set()))
            if d == '5' and any((w + 'einhalb') in q for w in worte(gi)): ok = True
        else:
            n = int(z.replace('.', ''))
            ok = any(w in q for w in worte(n)) if n else 'null' in q
        if not ok: fehl.append(z)
    return fehl
if __name__ == '__main__':
    inh = json.load(open(sys.argv[1], encoding='utf-8'))
    quelle = ' '.join(open(p, encoding='utf-8').read() for p in sys.argv[2:])
    d = inh['de']
    alles = ' '.join([d['titel'], d.get('beschr', ''), d['lead'], d['worum']] + d['kern'] + d['grenzen'])
    f = pruefe(alles, quelle)
    print('Folge %s: %s' % (inh['nr'], 'alle Zahlen belegt' if not f else 'NICHT GEFUNDEN: ' + ', '.join(f)))
    sys.exit(1 if f else 0)
