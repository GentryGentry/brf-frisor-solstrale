// Gemensamt för alla sidor: priser, öppettider och frisyrväljaren.
const SALONG = {
  langd: { kort: 'Kort', page: 'Page', axel: 'Axellångt', lang: 'Långt' },
  form: { rakt: 'rakt', vagor: 'vågor', lockar: 'lockar' },
  nyans: { svart: 'svart', kastanj: 'kastanj', koppar: 'koppar', blond: 'blond', silver: 'silver', balayage: 'balayage' },
  // namn, pris i kronor, tid i minuter
  tjanster: {
    kort: ['Klippning, kort hår', 450, 30], lang: ['Klippning, page till långt', 650, 60], barn: ['Barn till och med 12 år', 300, 30], lugg: ['Luggtrim', 150, 30],
    hel: ['Helfärgning', 950, 90], slingor: ['Slingor eller balayage', 1450, 120], ombre: ['Ombré', 1600, 150], toning: ['Toning', 500, 30],
    kur: ['Djupvårdande hårkur', 400, 30], bindning: ['Bindningsbehandling', 550, 30], botten: ['Hårbottenvård', 450, 30], upp: ['Uppsättning', 600, 60],
  },
  fargning: { svart: ['hel'], kastanj: ['hel'], koppar: ['hel'], blond: ['slingor'], balayage: ['slingor'], silver: ['slingor', 'toning'] },
  oppet: { 1: [540, 1080], 2: [540, 1080], 3: [540, 1080], 4: [540, 1080], 5: [540, 1080], 6: [600, 900] }, // minuter efter midnatt, söndag saknas
  kr: (n) => n.toLocaleString('sv-SE').replace(/\s/g, '\u00a0') + '\u00a0kr',
  tid: (m) => [m >= 60 && `${Math.floor(m / 60)} ${m < 120 ? 'timme' : 'timmar'}`, m % 60 && `${m % 60} minuter`].filter(Boolean).join(' '),
  klocka: (m) => `${Math.floor(m / 60)}.${String(m % 60).padStart(2, '0')}`,
  // Klockan i Stockholm, oavsett var besökaren sitter
  nu() {
    const d = Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Stockholm', year: 'numeric', month: 'numeric', day: 'numeric', hour: 'numeric', minute: 'numeric', hourCycle: 'h23' }).formatToParts().map((p) => [p.type, +p.value]));
    return { dag: new Date(Date.UTC(d.year, d.month - 1, d.day)), min: d.hour * 60 + d.minute };
  },
  rader(v) { return [v.langd === 'kort' ? 'kort' : 'lang', ...(v.egen ? [] : this.fargning[v.nyans])]; },
  rakna(rader) { return rader.reduce((s, r) => [s[0] + this.tjanster[r][1], s[1] + this.tjanster[r][2]], [0, 0]); },
  namn(v) { return `${this.langd[v.langd]}, ${this.form[v.form]}, ${this.nyans[v.nyans]}`; },
  bild: (v) => `bilder/frisyrer/${v.langd}-${v.form}-${v.nyans}${matchMedia('(max-width:760px)').matches ? '-m' : ''}.avif`,
  // ?langd=..&form=..&nyans=..&egen=1, bara värden som finns
  las(q) {
    const v = {}; for (const k of ['langd', 'form', 'nyans']) { const x = q.get(k); if (!x || !Object.hasOwn(this[k], x)) return null; v[k] = x; }
    v.egen = q.get('egen') === '1'; return v;
  },
};

// Byter bild i .frisyr. Ett nytt byte mitt i ett gammalt börjar om från den senaste bilden.
let bytNr = 0;
async function bytFrisyr(ruta, v, satt) {
  const nr = ++bytNr, ny = new Image(960, 1152);
  ny.src = SALONG.bild(v); ny.alt = `Frisyr sedd bakifrån: ${SALONG.namn(v).toLowerCase()}.`;
  try { await ny.decode(); } catch { if (nr === bytNr) ruta.dispatchEvent(new Event('bildfel')); return; }
  if (nr !== bytNr) return;
  const g = ruta.querySelector('.nu'); ruta.querySelectorAll('.gammal').forEach((x) => x.remove());
  ruta.classList.remove('byter', 'tona'); ny.className = 'nu';
  if (!satt) { g.replaceWith(ny); return; }
  g.className = 'gammal'; g.alt = ''; ruta.append(ny);
  void ruta.offsetWidth; ruta.style.setProperty('--hall', satt === 'nyans' ? 'to bottom' : 'to right');
  ruta.classList.add(satt === 'form' ? 'tona' : 'byter');
  ny.addEventListener('animationend', () => { if (nr === bytNr) { g.remove(); ruta.classList.remove('byter', 'tona'); } }, { once: true });
}

(() => {
  const valj = document.querySelector('.valj'); if (!valj) return;
  const ruta = document.querySelector('.figur .frisyr'), film = document.querySelector('.film'), rot = document.documentElement;
  const las = () => SALONG.las(new URLSearchParams(new FormData(valj)));
  let forra = las();
  function rakna(v) { const [kr, min] = SALONG.rakna(SALONG.rader(v)); valj.querySelector('.pris').textContent = SALONG.kr(kr); valj.querySelector('.tid').textContent = `cirka ${SALONG.tid(min)}`; }
  function visa(satt) {
    const v = las(); rakna(v);
    if (satt) bytFrisyr(ruta, v, satt);
    if (film.classList.contains('klar')) rot.dataset.nyans = v.nyans;
    forra = v;
  }
  // Startsidan kan öppnas med en vald frisyr i adressen, till exempel från bokningen
  const fran = SALONG.las(new URLSearchParams(location.search));
  if (fran) { for (const k of ['langd', 'form', 'nyans']) valj.elements[k].value = fran[k]; valj.elements.egen.checked = fran.egen; }
  forra = las(); rakna(forra); bytFrisyr(ruta, forra);
  valj.addEventListener('change', (e) => visa(e.target.name === 'egen' ? '' : e.target.name));
  addEventListener('pageshow', (e) => { if (e.persisted) { rakna(las()); } });
  const hamta = (e) => { const i = e.target.closest?.('.valj .val label')?.querySelector('input'); if (i) new Image().src = SALONG.bild({ ...las(), [i.name]: i.value }); };
  valj.addEventListener('pointerover', hamta); valj.addEventListener('focusin', hamta);
  document.querySelectorAll('[data-prova]').forEach((a) => a.addEventListener('click', () => { valj.elements.nyans.value = a.dataset.prova; visa('nyans'); }));
})();

(() => { // Öppet just nu?
  const el = document.querySelector('.oppet'); if (!el) return;
  const { dag, min } = SALONG.nu(), t = SALONG.oppet[dag.getUTCDay()], DAG = ['söndag', 'måndag', 'tisdag', 'onsdag', 'torsdag', 'fredag', 'lördag'];
  let s;
  if (t && min >= t[0] && min < t[1]) s = `Öppet nu, till ${SALONG.klocka(t[1])}.`;
  else if (t && min < t[0]) s = `Öppnar i dag ${SALONG.klocka(t[0])}.`;
  else { let d = (dag.getUTCDay() + 1) % 7, k = 1; while (!SALONG.oppet[d]) { d = (d + 1) % 7; k++; } s = `Stängt. Öppnar ${k === 1 ? 'i morgon' : 'på ' + DAG[d]} ${SALONG.klocka(SALONG.oppet[d][0])}.`; }
  el.textContent = s;
})();
