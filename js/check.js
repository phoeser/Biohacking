/* BK Energy Check – läuft komplett im Browser.
 * Keine Antwort verlässt das Gerät: kein Server, keine KI, keine Speicherung der Antworten.
 * Gespeichert wird nur auf Wunsch lokal (localStorage, Schlüssel bk-check-verlauf).
 * Fragen, Gewichte und Empfehlungen stehen in /check/regeln.json (Generator nov2/check/bau.py).
 * Dieselbe Auswertung läuft im MCP-Server (mcp2/src/services/check.ts) – bei Änderungen hier dort nachziehen.
 */
(function () {
  'use strict';

  /* ---------- Auswertung (rein, ohne DOM) ---------- */
  function fragenFuer(b, p) {
    return b.fragen.filter(f => (!f.nur || f.nur === p.geschlecht) && (!f.ab || (p.alter || 0) >= f.ab));
  }
  function stufe(R, s) { for (const [g, t] of R.stufen) if (s >= g) return t; return R.stufen[R.stufen.length - 1][1]; }

  function auswerten(R, p, a) {
    const teil = {};
    R.bereiche.forEach(b => {
      let s = 0, m = 0;
      fragenFuer(b, p).forEach(f => {
        if (!f.w || a[f.id] === undefined || a[f.id] === null) return;
        const w = f.w[a[f.id]]; if (w === null || w === undefined) return;
        s += w; m += Math.max(...f.w.filter(x => x !== null));
      });
      teil[b.id] = m ? Math.round(100 * s / m) : null;
    });
    const bmi = p.gewicht / Math.pow(p.groesse / 100, 2);
    const whtr = p.taille ? p.taille / p.groesse : null;
    let koerper = bmi < 18.5 ? 60 : bmi < 25 ? 100 : bmi < 27.5 ? 80 : bmi < 30 ? 60 : bmi < 35 ? 35 : 20;
    if (whtr) koerper = Math.round((koerper + (whtr < 0.5 ? 100 : whtr < 0.55 ? 70 : whtr < 0.6 ? 45 : 20)) / 2);
    if (teil.stoffwechsel !== null && teil.stoffwechsel !== undefined) teil.stoffwechsel = Math.round(0.6 * teil.stoffwechsel + 0.4 * koerper);
    let sum = 0, gw = 0;
    R.bereiche.forEach(b => { if (teil[b.id] !== null) { sum += teil[b.id] * b.gewicht; gw += b.gewicht; } });
    const gesamt = gw ? Math.round(sum / gw) : 0;
    const phq = (a.phq1 || 0) + (a.phq2 || 0); // Antwortindex = PHQ-Punkte 0–3
    const W = R.warnungen, warnungen = [];
    if (phq >= 3) warnungen.push({ art: 'stimmung', text: W.stimmung }, { art: 'krise', text: W.krise });
    if (a.brust === 1) warnungen.push({ art: 'herz', text: W.herz });
    if (a.apnoe === 2) warnungen.push({ art: 'schlaf', text: W.schlaf });
    if (a.gewichtsverlust === 1) warnungen.push({ art: 'gewicht', text: W.gewicht });
    if (a.kopf === 4) warnungen.push({ art: 'kopf', text: W.kopf });
    const sortiert = R.bereiche.filter(b => teil[b.id] !== null).sort((x, y) => teil[x.id] - teil[y.id]);
    let top = sortiert.filter(b => teil[b.id] < 80).slice(0, 3);
    if (!top.length) top = sortiert.slice(0, 1);
    const H = R.hinweise;
    const hebel = top.map(b => {
      const pl = R.plan[b.id];
      let hinweis = null;
      if (b.id === 'stoffwechsel' && (bmi >= 30 || (whtr && whtr >= 0.6))) hinweis = H.stoffwechsel_bmi;
      if (b.id === 'bewegung' && p.alter >= 40) hinweis = H.bewegung_40;
      return {
        bereich: b.id, name: b.name, icon: b.icon, wert: teil[b.id], satz: pl.satz, hinweis,
        alltag: pl.alltag, checks: pl.checks.concat([{ href: '/#blutwerte', txt: 'Blutwerte verstehen' }]),
        supplements: pl.supp.filter(i => R.labels[i]).map(i => ({ id: i, name: R.labels[i].n, label: R.labels[i].l, href: '/thema/' + i + '.html' })),
        arzt: pl.arzt
      };
    });
    const hinweise = [];
    if (a.rauchen === 2) hinweise.push(H.rauchen);
    if (a.alkohol === 3) hinweise.push(H.alkohol);
    if (a.blut === 2) hinweise.push(H.blut);
    return { gesamt, stufe: stufe(R, gesamt), teil, bmi: Math.round(bmi * 10) / 10, whtr: whtr ? Math.round(whtr * 100) / 100 : null,
             warnungen, hebel, hinweise, methodik: R.methodik, disclaimer: R.disclaimer };
  }

  let regelnP = null;
  function regeln() {
    if (!regelnP) regelnP = fetch('/check/regeln.json').then(r => { if (!r.ok) throw new Error('regeln'); return r.json(); });
    return regelnP;
  }
  // Für WebMCP (js/webmcp.js) und Tests
  window.BKCheck = { regeln, auswerten, fragenFuer };

  /* ---------- Oberfläche ---------- */
  const app = document.getElementById('ec-app');
  if (!app) return;
  let R = null;
  const st = { schritt: 0, profil: {}, a: {} };
  const $ = s => document.querySelector(s);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const ls = { get(k) { try { return JSON.parse(localStorage.getItem(k) || 'null') } catch (e) { return null } },
               set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); return true } catch (e) { return false } } };
  const datum = iso => iso.split('-').reverse().join('.');
  const komma = (x, n) => x.toFixed(n).replace('.', ',');

  function fortschritt() {
    const n = R.bereiche.length + 2, i = st.schritt;
    return `<div class="ec-fort" aria-hidden="true"><span style="width:${Math.round(100 * i / n)}%"></span></div><p class="ec-schritt">Schritt ${i + 1} von ${n}</p>`;
  }
  function frageHTML(f) {
    const wert = st.a[f.id];
    return `<fieldset class="ec-frage"><legend>${esc(f.t)}</legend><div class="ec-opt">` +
      f.o.map((o, i) => `<label class="${wert === i ? 'an' : ''}"><input type="radio" name="${f.id}" value="${i}" ${wert === i ? 'checked' : ''}> ${esc(o)}</label>`).join('') +
      `</div></fieldset>`;
  }
  function oben() { const z = $('#ec-start'); if (z) window.scrollTo({ top: z.offsetTop - 10, behavior: 'smooth' }); }

  function zeigeProfil() {
    const p = st.profil;
    const g = (v, t) => `<label class="${p.geschlecht === v ? 'an' : ''}"><input type="radio" name="geschlecht" value="${v}" ${p.geschlecht === v ? 'checked' : ''}> ${t}</label>`;
    app.innerHTML = fortschritt() + `
      <h2>Zuerst ein paar Eckdaten</h2>
      <p class="ec-hinweis">Daraus berechnen wir BMI und das Verhältnis von Taille zu Größe. Die Taille ist freiwillig, aber aussagekräftiger als der BMI.</p>
      <fieldset class="ec-frage"><legend>Geschlecht</legend><div class="ec-opt">${g('w', 'weiblich')}${g('m', 'männlich')}${g('d', 'divers')}</div></fieldset>
      <div class="ec-zahlen">
        <label>Alter<input type="number" id="ec-alter" inputmode="numeric" min="18" max="100" value="${p.alter || ''}" placeholder="z. B. 45"></label>
        <label>Größe (cm)<input type="number" id="ec-groesse" inputmode="numeric" min="130" max="220" value="${p.groesse || ''}" placeholder="z. B. 178"></label>
        <label>Gewicht (kg)<input type="number" id="ec-gewicht" inputmode="decimal" min="35" max="250" value="${p.gewicht || ''}" placeholder="z. B. 82"></label>
        <label>Taille (cm, freiwillig)<input type="number" id="ec-taille" inputmode="numeric" min="50" max="200" value="${p.taille || ''}" placeholder="auf Nabelhöhe"></label>
      </div>
      <p class="ec-fehler" id="ec-fehler" role="alert"></p>
      <div class="ec-nav"><button class="btn" id="ec-weiter">Weiter</button></div>`;
    app.querySelectorAll('input[name=geschlecht]').forEach(r => r.addEventListener('change', () => {
      st.profil.geschlecht = r.value;
      app.querySelectorAll('input[name=geschlecht]').forEach(x => x.closest('label').classList.toggle('an', x === r));
    }));
    $('#ec-weiter').onclick = () => {
      const n = id => parseFloat(($(id).value || '').replace(',', '.'));
      const alter = n('#ec-alter'), groesse = n('#ec-groesse'), gewicht = n('#ec-gewicht'), taille = n('#ec-taille');
      if (!st.profil.geschlecht || !(alter >= 18 && alter <= 100) || !(groesse >= 130 && groesse <= 220) || !(gewicht >= 35 && gewicht <= 250)) {
        $('#ec-fehler').textContent = 'Bitte Geschlecht, Alter (ab 18), Größe und Gewicht angeben.'; return;
      }
      Object.assign(st.profil, { alter, groesse, gewicht, taille: taille >= 50 && taille <= 200 ? taille : null });
      st.schritt = 1; zeige();
    };
  }
  function verdrahte(fr) {
    fr.forEach(f => app.querySelectorAll(`input[name="${f.id}"]`).forEach(r => r.addEventListener('change', () => {
      st.a[f.id] = +r.value;
      r.closest('.ec-opt').querySelectorAll('label').forEach(l => l.classList.toggle('an', l.contains(r)));
    })));
    const z = $('#ec-zurueck'); if (z) z.onclick = () => { st.schritt--; zeige(); };
    oben();
  }
  function zeigeBereich(b) {
    const fr = fragenFuer(b, st.profil);
    app.innerHTML = fortschritt() + `<h2>${b.icon} ${esc(b.name)}</h2>` + fr.map(frageHTML).join('') +
      `<p class="ec-fehler" id="ec-fehler" role="alert"></p>
       <div class="ec-nav"><button class="btn sek" id="ec-zurueck">Zurück</button><button class="btn" id="ec-weiter">Weiter</button></div>`;
    verdrahte(fr);
    $('#ec-weiter').onclick = () => {
      if (fr.some(f => st.a[f.id] === undefined)) { $('#ec-fehler').textContent = 'Bitte jede Frage beantworten.'; return; }
      st.schritt++; zeige();
    };
  }
  function zeigeZusatz() {
    app.innerHTML = fortschritt() + `<h2>Noch vier Fragen (freiwillig)</h2>
      <p class="ec-hinweis">Sie helfen bei den Hinweisen. Du kannst den Schritt auch überspringen.</p>` + R.zusatz.map(frageHTML).join('') +
      `<div class="ec-nav"><button class="btn sek" id="ec-zurueck">Zurück</button><button class="btn" id="ec-weiter">Ergebnis anzeigen</button></div>`;
    verdrahte(R.zusatz);
    $('#ec-weiter').onclick = () => { st.schritt++; zeige(); };
  }

  function radar(teil) {
    const B = R.bereiche.filter(b => teil[b.id] !== null), n = B.length, Rr = 100, c = 160;
    const pt = (i, v) => { const w = -Math.PI / 2 + 2 * Math.PI * i / n; return [c + Math.cos(w) * Rr * v, c + Math.sin(w) * Rr * v].map(x => x.toFixed(1)); };
    let ringe = '';
    [0.25, 0.5, 0.75, 1].forEach(r => { ringe += `<polygon points="${B.map((_, i) => pt(i, r).join(',')).join(' ')}" class="ring"/>`; });
    const achsen = B.map((_, i) => `<line x1="${c}" y1="${c}" x2="${pt(i, 1)[0]}" y2="${pt(i, 1)[1]}" class="ring"/>`).join('');
    const poly = B.map((b, i) => pt(i, Math.max(teil[b.id], 3) / 100).join(',')).join(' ');
    const lab = B.map((b, i) => { const [x, y] = pt(i, 1.3); return `<text x="${x}" y="${y}" text-anchor="middle" dominant-baseline="middle">${b.icon} ${teil[b.id]}</text>`; }).join('');
    const titel = B.map(b => `${b.name} ${teil[b.id]}`).join(', ');
    return `<svg viewBox="0 0 320 320" class="ec-radar" role="img" aria-label="Teilwerte: ${esc(titel)}">${ringe}${achsen}<polygon points="${poly}" class="wert"/>${lab}</svg>`;
  }
  const liste = xs => xs.map(x => `<li><a href="${x.href}">${esc(x.txt)}</a></li>`).join('');
  function warnHTML(w) {
    return esc(w.text).replace('0800 111 0 111', '<a href="tel:08001110111">0800 111 0 111</a>')
      .replace('0800 111 0 222', '<a href="tel:08001110222">0800 111 0 222</a>')
      .replace('online.telefonseelsorge.de', '<a href="https://online.telefonseelsorge.de" rel="noopener" target="_blank">online.telefonseelsorge.de</a>')
      .replace('Notruf 112', 'Notruf <a href="tel:112">112</a>');
  }

  function zeigeErgebnis() {
    const e = auswerten(R, st.profil, st.a);
    const heute = new Date().toISOString().slice(0, 10);
    const verlauf = (ls.get('bk-check-verlauf') || []).slice(-6);
    const flags = e.warnungen.length ? `<section class="ec-flags" role="alert"><h2>Bitte zuerst lesen</h2>${e.warnungen.map(w =>
      `<p class="${w.art === 'krise' ? 'ec-krise' : ''}">${warnHTML(w)}</p>`).join('')}</section>` : '';
    // Kompakte Fassung (Paul, 01.12.2026): oben Score, Radar und je Hebel ein nächster Schritt; alles Weitere aufklappbar.
    const hebel = e.hebel.map((h, i) => `<section class="ec-hebel"><h3>${i + 1}. ${h.icon} ${esc(h.name)} <span class="ec-wert">${h.wert}/100</span></h3>
        ${h.alltag.length ? `<p class="ec-next">Nächster Schritt: <a href="${h.alltag[0].href}">${esc(h.alltag[0].txt)}</a></p>` : ''}
        <details class="ec-mehr"><summary>Mehr: Supplements, Checks, wen fragen</summary>
        <p>${esc(h.satz)}</p>${h.hinweis ? `<p class="ec-extra">${esc(h.hinweis)}</p>` : ''}
        <div class="ec-spalten">
          <div><h4>Im Alltag</h4><ul>${liste(h.alltag)}</ul></div>
          <div><h4>Supplements mit Daten</h4><ul>${h.supplements.map(s => `<li><a href="${s.href}">${esc(s.name)}</a> <span class="ec-label">BK-Score: ${esc(s.label)}</span></li>`).join('') || '<li>Hier zählt zuerst der Alltag.</li>'}</ul></div>
          <div><h4>Checks &amp; Blutwerte</h4><ul>${liste(h.checks)}</ul></div>
          <div><h4>Wen fragen</h4><p>${esc(h.arzt)}</p></div>
        </div></details></section>`).join('');
    const bereiche = R.bereiche.filter(b => e.teil[b.id] !== null).slice().sort((x, y) => e.teil[x.id] - e.teil[y.id])
      .map(b => `<li>${b.icon} ${esc(b.name)}: <strong>${e.teil[b.id]}</strong>/100</li>`).join('');
    app.innerHTML = `${flags}
      <section class="ec-ergebnis">
        <p class="ec-typ">Dein BK Energy Check vom ${datum(heute)}</p>
        <div class="ec-kopf"><div class="ec-zahl">${e.gesamt}<span>/100</span></div>
          <div><h2>Energy-Score: ${esc(e.stufe)}</h2>${e.hebel.length ? `<p>Dein größter Hebel: <strong>${esc(e.hebel[0].name)}</strong>.</p>` : ''}</div></div>
        ${radar(e.teil)}
        ${verlauf.length ? `<p class="ec-verlauf">Frühere Ergebnisse: ${verlauf.map(v => `${datum(v.datum)}: <strong>${v.gesamt}</strong>`).join(' · ')}</p>` : ''}
      </section>
      ${e.hebel.length ? `<h2>${e.hebel.length === 1 ? 'Dein größter Hebel' : 'Deine ' + e.hebel.length + ' größten Hebel'}</h2>${hebel}` : ''}
      <details class="ec-mehr ec-block"><summary>Alle ${R.bereiche.filter(b => e.teil[b.id] !== null).length} Bereiche ansehen</summary><ul class="ec-bereiche">${bereiche}</ul>
        <p>BMI ${komma(e.bmi, 1)}${e.whtr ? ` · Taille/Größe ${komma(e.whtr, 2)}` : ''}</p></details>
      ${e.hinweise.length ? `<details class="ec-mehr ec-block"><summary>Außerdem: ${e.hinweise.length} ${e.hinweise.length === 1 ? 'Hinweis' : 'Hinweise'}</summary>${e.hinweise.map(x => `<p>${esc(x)}</p>`).join('')}</details>` : ''}
      <details class="ec-mehr ec-block"><summary>So rechnen wir</summary><p>${esc(e.methodik)}</p></details>
      <div class="ec-nav"><button class="btn" id="ec-speichern">Ergebnis auf diesem Gerät speichern</button><button class="btn sek" id="ec-neu">Neu starten</button></div>
      <p class="ec-hinweis" id="ec-gespeichert" aria-live="polite"></p>
      <details class="ec-mehr ec-block"><summary>Zusätzlich: Foto-Tagescheck</summary><p>Unser älterer Tagescheck schätzt deinen Tageszustand aus einem Selfie und ein paar Fragen. Anders als der Energy Check läuft er mit KI-Auswertung: Das Foto wird dafür an Google Gemini geschickt.</p><p><a class="btn sek" href="/#tagescheck">Zum Foto-Tagescheck</a></p></details>`;
    $('#ec-speichern').onclick = () => {
      const v = (ls.get('bk-check-verlauf') || []); v.push({ datum: heute, gesamt: e.gesamt, teil: e.teil });
      $('#ec-gespeichert').textContent = ls.set('bk-check-verlauf', v.slice(-20)) ? 'Gespeichert, nur in diesem Browser. Mach den Check in vier Wochen noch einmal und vergleiche.' : 'Speichern ist in diesem Browser nicht möglich (privates Fenster?).';
    };
    $('#ec-neu').onclick = () => { st.schritt = 0; st.a = {}; zeige(); };
    oben();
  }

  function zeige() {
    const i = st.schritt;
    if (i === 0) return zeigeProfil();
    if (i <= R.bereiche.length) return zeigeBereich(R.bereiche[i - 1]);
    if (i === R.bereiche.length + 1) return zeigeZusatz();
    return zeigeErgebnis();
  }

  const los = document.getElementById('ec-los');
  if (los) los.addEventListener('click', () => {
    los.disabled = true;
    regeln().then(r => { R = r; document.getElementById('ec-intro').hidden = true; app.hidden = false; zeige(); })
      .catch(() => { los.disabled = false; los.insertAdjacentHTML('afterend', '<p class="ec-fehler">Der Check konnte nicht geladen werden. Bitte Seite neu laden.</p>'); });
  });
})();
