// Bokningen: tid och pris följer det man valt, och bara tider som hinner bli klara före stängning visas.
(() => {
  const f = document.getElementById('bokning'), q = new URLSearchParams(location.search), $ = (s) => document.querySelector(s);
  const DAG = ['söndag', 'måndag', 'tisdag', 'onsdag', 'torsdag', 'fredag', 'lördag'], MAN = ['januari', 'februari', 'mars', 'april', 'maj', 'juni', 'juli', 'augusti', 'september', 'oktober', 'november', 'december'];
  const FRISOR = { sara: 'Sara', erik: 'Erik', nour: 'Nour' }, frisyr = SALONG.las(q), T = SALONG.tjanster;
  const el = (tagg, text, attr = {}) => { const e = document.createElement(tagg); if (text != null) e.textContent = text; for (const [k, v] of Object.entries(attr)) e.setAttribute(k, v); return e; };
  const sel = f.tjanst;
  if (frisyr) sel.append(el('option', `Frisyren: ${SALONG.namn(frisyr).toLowerCase()}`, { value: 'frisyr' }));
  for (const [namn, lista] of [['Klippning', ['kort', 'lang', 'barn', 'lugg']], ['Färg', ['hel', 'slingor', 'ombre', 'toning']], ['Vård och styling', ['kur', 'bindning', 'botten', 'upp']]]) {
    const g = el('optgroup', null, { label: namn }); lista.forEach((k) => g.append(el('option', `${T[k][0]}, ${SALONG.kr(T[k][1])}`, { value: k }))); sel.append(g);
  }
  sel.value = frisyr ? 'frisyr' : Object.hasOwn(T, q.get('tjanst') || '') ? q.get('tjanst') : 'lang';
  if (Object.hasOwn(FRISOR, q.get('frisor') || '')) f.frisor.value = q.get('frisor');
  if (frisyr) { document.documentElement.dataset.nyans = frisyr.nyans; bytFrisyr($('.valt .frisyr'), frisyr); $('.byt').textContent = 'Ändra frisyren'; $('.byt').href = `index.html?${new URLSearchParams({ langd: frisyr.langd, form: frisyr.form, nyans: frisyr.nyans, ...(frisyr.egen && { egen: 1 }) })}#valj`; }

  let dag = null, tid = null;
  const rader = () => (sel.value === 'frisyr' ? SALONG.rader(frisyr) : [sel.value]);
  const nyckel = (d) => d.toISOString().slice(0, 10), skriv = (d) => `${DAG[d.getUTCDay()]} ${d.getUTCDate()} ${MAN[d.getUTCMonth()]}`;
  const hash = (s) => { let h = 2166136261; for (const c of s) h = Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0; return (h ^ (h >>> 13)) >>> 0; };
  // Påhittade bokningar, samma varje gång för samma dag och frisör
  const upptaget = (d, vem) => { const o = SALONG.oppet[d.getUTCDay()], ut = []; for (let t = o[0]; t < o[1]; t += 60) if (hash(nyckel(d) + vem + t) % 100 < 36) ut.push(t); return ut; };
  function lediga(d) { // [[starttid, frisör]]
    const o = SALONG.oppet[d.getUTCDay()], nu = SALONG.nu(); if (!o || d < nu.dag) return [];
    const langd = SALONG.rakna(rader())[1], vilka = f.frisor.value === 'valfri' ? Object.keys(FRISOR) : [f.frisor.value], ut = [];
    const bok = vilka.map((v) => [v, upptaget(d, v)]);
    for (let t = o[0]; t + langd <= o[1]; t += 30) {
      if (+d === +nu.dag && t < nu.min + 30) continue;
      const vem = bok.find(([, b]) => b.every((x) => x + 60 <= t || x >= t + langd)); if (vem) ut.push([t, vem[0]]);
    }
    return ut;
  }
  function ritaDagar() {
    const ruta = $('.dagar'), { dag: idag } = SALONG.nu(), start = new Date(+idag - ((idag.getUTCDay() + 6) % 7) * 864e5); ruta.replaceChildren(...['må', 'ti', 'on', 'to', 'fr', 'lö', 'sö'].map((x) => el('span', x, { 'aria-hidden': 'true' })));
    const alla = Array.from({ length: 28 }, (_, i) => new Date(+start + i * 864e5));
    if (!dag || !lediga(dag).length) dag = alla.find((d) => lediga(d).length) || null;
    for (const d of alla) {
      const fri = lediga(d).length, b = el('button', d.getUTCDate(), { type: 'button', 'aria-pressed': String(+d === +dag), 'aria-label': `${skriv(d)}${fri ? '' : SALONG.oppet[d.getUTCDay()] ? ', inga lediga tider' : ', stängt'}` });
      b.disabled = !fri; b.onclick = () => { dag = d; ruta.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', String(x === b))); ritaTider(); }; ruta.append(b);
    }
  }
  function ritaTider() {
    const ruta = $('.tider'), L = dag ? lediga(dag) : []; if (tid && !L.some(([t]) => t === tid)) tid = null;
    ruta.replaceChildren(...L.map(([t]) => { const b = el('button', SALONG.klocka(t), { type: 'button', 'aria-pressed': String(t === tid) }); b.onclick = () => { tid = t; $('#fel-tid').textContent = ''; ruta.querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', String(x === b))); summera(); }; return b; }));
    if (!L.length) ruta.append(el('p', 'Inga lediga tider de närmaste veckorna. Välj en annan frisör eller ring 08-465 004 20.'));
    summera();
  }
  const vem = () => lediga(dag).find(([t]) => t === tid)?.[1];
  function summera() {
    const R = rader(), [kr, min] = SALONG.rakna(R);
    $('.valt-namn').textContent = sel.value === 'frisyr' ? SALONG.namn(frisyr) : T[sel.value][0];
    $('.kvitto').replaceChildren(...[...R.map((r) => [T[r][0], SALONG.kr(T[r][1])]), ...(R.length > 1 ? [['Totalt', SALONG.kr(kr)]] : []), ['Tid', `cirka ${SALONG.tid(min)}`]].map(([a, b]) => { const d = el('div'); d.append(el('dt', a), el('dd', b)); return d; }));
    $('.sammanfattning').textContent = dag && tid ? `${skriv(dag)[0].toUpperCase()}${skriv(dag).slice(1)} klockan ${SALONG.klocka(tid)} till ${SALONG.klocka(tid + min)}, hos ${FRISOR[vem()]}. ${SALONG.kr(kr)}.` : 'Välj en tid, så ser du hela bokningen här.';
  }
  const allt = () => { ritaDagar(); ritaTider(); };
  sel.onchange = allt; f.querySelectorAll('[name=frisor]').forEach((r) => { r.onchange = allt; }); allt();

  const prov = { namn: [(v) => v.trim().length > 1, 'Skriv ditt namn.'], telefon: [(v) => /^\+?[\d\s()-]{7,20}$/.test(v.trim()) && v.replace(/\D/g, '').length >= 7, 'Skriv ett telefonnummer, till exempel 070-123 45 67.'] };
  const kolla = (k) => { const ok = prov[k][0](f[k].value); f[k].setAttribute('aria-invalid', String(!ok)); $(`#fel-${k}`).textContent = ok ? '' : prov[k][1]; return ok; };
  for (const k in prov) f[k].addEventListener('input', () => { if (f[k].getAttribute('aria-invalid') === 'true') kolla(k); });
  f.addEventListener('submit', (e) => {
    e.preventDefault();
    const fel = Object.keys(prov).filter((k) => !kolla(k));
    if (!tid) { $('#fel-tid').textContent = 'Välj en tid först.'; $('.tider button')?.focus(); return; }
    if (fel.length) { f[fel[0]].focus(); return; }
    const k = $('.klart'), om = el('a', 'Gör en bokning till', { href: 'boka.html' }), r = el('p', null, { class: 'rad' }); r.append(om);
    k.replaceChildren(el('h1', `Vi ses, ${f.namn.value.trim().split(/\s+/)[0]}.`), el('p', $('.sammanfattning').textContent), el('p', 'Så här ser bekräftelsen ut. Salongen är påhittad, så ingen tid är bokad och inget har skickats.'), r);
    f.hidden = true; k.hidden = false; k.focus({ preventScroll: true }); k.scrollIntoView({ block: 'start' });
  });
})();
