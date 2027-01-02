// Salongens uppgifter: pris i kronor och tid i minuter
const TJANST = { kort: ['Klippning, kort hår', 450, 30], lang: ['Klippning, långt hår', 650, 60], barn: ['Barnklippning', 300, 30], lugg: ['Lugg', 150, 30], hel: ['Helfärgning', 950, 120], slingor: ['Slingor och balayage', 1450, 180], toning: ['Toning', 500, 60], kur: ['Hårkur', 400, 30], upp: ['Uppsättning', 600, 60] };
const FOLK = { Sara: 'Klippning och styling.', Erik: 'Färg, slingor och balayage.', Nour: 'Hårvård och klippning.' };
const OPPET = [null, [540, 1080], [540, 1080], [540, 1080], [540, 1080], [540, 1080], [600, 900]]; // söndag först
const DAG = ['söndag', 'måndag', 'tisdag', 'onsdag', 'torsdag', 'fredag', 'lördag'], MAN = ['januari', 'februari', 'mars', 'april', 'maj', 'juni', 'juli', 'augusti', 'september', 'oktober', 'november', 'december'];
const $ = (s) => document.querySelector(s), lugn = matchMedia('(prefers-reduced-motion: reduce)');
const el = (tagg, text, klass) => { const e = document.createElement(tagg); if (text != null) e.textContent = text; if (klass) e.className = klass; return e; };
const klocka = (m) => `${String(Math.floor(m / 60)).padStart(2, '0')}.${String(m % 60).padStart(2, '0')}`, kr = (n) => `${n.toLocaleString('sv-SE')} kr`, langd = (m) => (m < 60 ? `${m} min` : `${m / 60} tim`);
function nu() { const p = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Stockholm', hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' }).formatToParts(new Date()).map((x) => [x.type, +x.value])); return { dag: Date.UTC(p.year, p.month - 1, p.day), min: p.hour * 60 + p.minute }; }

// Påhittade bokningar, samma varje gång för samma dag och frisör
const hash = (s) => { let h = 2166136261; for (const c of s) h = Math.imul(h ^ c.charCodeAt(0), 16777619) >>> 0; return (h ^ (h >>> 13)) >>> 0; };
const egna = []; // det besökaren själv bokat under besöket
const bokad = (dag, vem, t) => egna.some((e) => e.dag === dag && e.v === vem && t >= e.t && t < e.t + TJANST[e.tj][2]) || hash(`${dag}${vem}${Math.floor(t / 60)}`) % 100 < 42;
function lediga(dag, tj, vem) {
  const o = OPPET[new Date(dag).getUTCDay()], n = nu(), ut = []; if (!o || dag < n.dag) return ut;
  for (let t = o[0]; t + TJANST[tj][2] <= o[1]; t += 30) {
    if (dag === n.dag && t < n.min + 20) continue;
    const fri = (vem ? [vem] : Object.keys(FOLK)).filter((v) => { for (let x = t; x < t + TJANST[tj][2]; x += 30) if (bokad(dag, v, x)) return false; return true; });
    if (fri.length) ut.push([t, fri[hash(`${dag}${t}`) % fri.length]]);
  }
  return ut;
}
const dagnamn = (d) => { const s = Math.round((d - nu().dag) / 864e5), x = new Date(d); return s === 0 ? 'I dag' : s === 1 ? 'I morgon' : `${DAG[x.getUTCDay()].slice(0, 3)} ${x.getUTCDate()} ${MAN[x.getUTCMonth()].slice(0, 3)}`; };
const heldag = (d) => { const x = new Date(d), s = `${DAG[x.getUTCDay()]} ${x.getUTCDate()} ${MAN[x.getUTCMonth()]}`; return s[0].toUpperCase() + s.slice(1); };

const tj = $('#tjanst'), vem = $('#vem'), ruta = $('.kuponger'); let dag = null, alla = false, upptagen = false, vald = null;
for (const [k, [namn]] of Object.entries(TJANST)) tj.append(new Option(namn, k));
function rita() {
  const dagar = Array.from({ length: 14 }, (_, i) => nu().dag + i * 864e5).filter((d) => lediga(d, tj.value, vem.value).length);
  if (!dagar.includes(dag)) dag = dagar[0] ?? null;
  $('.dagar').replaceChildren(...dagar.map((d) => { const b = el('button', dagnamn(d)); b.type = 'button'; b.setAttribute('aria-pressed', d === dag); b.onclick = () => { if (upptagen) return; dag = d; alla = false; $('.dagar').querySelectorAll('button').forEach((x) => x.setAttribute('aria-pressed', x === b)); kuponger(); }; return b; }));
  kuponger();
}
function kuponger() {
  const L = dag == null ? [] : lediga(dag, tj.value, vem.value), visa = alla ? L : L.slice(0, 9);
  ruta.replaceChildren(...visa.map(([t, v]) => { const b = el('button', null, 'kupong'); b.type = 'button'; b.append(el('span', klocka(t), 'tid'), el('span', v, 'hos')); b.setAttribute('aria-label', `${heldag(dag)} klockan ${klocka(t)} hos ${v}`); b.onclick = () => klipp(b, t, v); return b; }));
  if (!L.length) ruta.append(el('p', 'Inga lediga tider de närmaste två veckorna. Ring 08-465 004 20.', 'tomt'));
  $('.fler').hidden = alla || L.length <= 9;
  if (!upptagen && saxKlar) vila(true);
}
tj.onchange = vem.onchange = () => { alla = false; rita(); }; $('.fler').onclick = () => { alla = true; kuponger(); };

// Saxen. Läget är klippunkten på sidan, riktningen i radianer (0 pekar nedåt) och hur mycket den gapar.
const sax = $('.sax'), [undre, ovre] = sax.querySelectorAll('img'), skugga = $('.skugga'); let S = { x: 0, y: -400, r: 0, g: 12, b: 120 }, saxKlar = false, resa = 0, snabb = false;
function stall(n) { Object.assign(S, n); const ut = S.b * .43; sax.style.transform = `translate(${S.x + Math.sin(S.r) * ut}px,${S.y - Math.cos(S.r) * ut}px) rotate(${S.r}rad) scale(${S.b / 210})`; ovre.style.transform = `rotate(${S.g}deg)`; undre.style.transform = `rotate(${-S.g}deg)`; skugga.style.transform = `translate(10px,19px) rotate(${S.g}deg)`; }
const mjuk = (t) => 1 - Math.pow(1 - t, 3), inut = (t) => t * t * (3 - 2 * t);
function kor(ms, f) { const id = ++resa; return new Promise((klar) => { const t0 = performance.now(); const steg = (n) => { if (id !== resa) return klar(false); const t = lugn.matches || (snabb && upptagen) ? 1 : Math.min(1, Math.max(0, (n - t0) / ms)); f(t); t < 1 ? requestAnimationFrame(steg) : klar(true); }; requestAnimationFrame(steg); }); }
function till(mal, ms) { const a = { ...S }; let dr = (mal.r - a.r) % (2 * Math.PI); if (dr > Math.PI) dr -= 2 * Math.PI; if (dr < -Math.PI) dr += 2 * Math.PI; return kor(ms, (t) => { const e = inut(t); stall({ x: a.x + (mal.x - a.x) * e, y: a.y + (mal.y - a.y) * e, r: a.r + dr * e, g: a.g + (mal.g - a.g) * e, b: a.b + (mal.b - a.b) * e }); }); }
// Viloläget: saxen ligger över rubriken med spetsen mot arket
function viloplats() { const h = $('h1').getBoundingClientRect(), bred = innerWidth >= 960, b = bred ? Math.min(210, innerHeight * .25) : Math.min(150, innerWidth * .27); return bred ? { x: h.right - b * .55, y: h.bottom + scrollY - b * .5, r: -.95, g: 11, b } : { x: innerWidth - b * .68, y: h.bottom + scrollY + b * .32, r: .42, g: 12, b }; }
function vila(hoppa) { const v = viloplats(); if (hoppa) { resa++; stall(v); return; } return till(v, 350); }

async function klipp(k, t, v) {
  if (upptagen) { snabb = true; return; } upptagen = true; snabb = false; vald = { k, t, v, dag, tj: tj.value };
  const r = k.getBoundingClientRect(), X = r.left + scrollX, Y = r.top + scrollY, w = r.width, h = r.height, sb = Math.max(74, Math.min(110, h * .85));
  const P = [[X, Y + h], [X, Y], [X + w, Y], [X + w, Y + h], [X, Y + h]], R = [Math.PI, -Math.PI / 2, 0, Math.PI / 2], sidor = [h, w, h, w], O = 2 * (w + h);
  if (!lugn.matches) {
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), p = document.createElementNS(svg.namespaceURI, 'path'); svg.setAttribute('class', 'snitt'); p.setAttribute('d', `M0 ${h}V0H${w}V${h}H0`); p.style.strokeDasharray = `${O} ${O}`; p.style.strokeDashoffset = O; svg.append(p); k.append(svg);
    await till({ x: P[0][0], y: P[0][1], r: R[0], g: 16, b: sb }, 290);
    await kor(1090, (x) => { const u = x * (1.35 - .35 * x); let d = u * O, i = 0; while (i < 3 && d > sidor[i]) d -= sidor[i++]; const q = d / sidor[i], a = P[i], b = P[i + 1];
      // Vrid mjukt runt hörnen
      let vr = R[i]; const f = R.map((x, j) => x + (j ? 2 * Math.PI : 0)), nar = 22 / sidor[i]; if (q < nar && i) { const fr = f[i - 1]; let df = f[i] - fr; while (df > Math.PI) df -= 2 * Math.PI; while (df < -Math.PI) df += 2 * Math.PI; vr = f[i] - df * (1 - inut(q / nar)); }
      stall({ x: a[0] + (b[0] - a[0]) * q, y: a[1] + (b[1] - a[1]) * q, r: vr, g: 3 + 13 * Math.abs(Math.cos(u * Math.PI * 6)) }); p.style.strokeDashoffset = O * (1 - u); });
    svg.remove();
  }
  oppna(r); k.classList.add('hal'); vila(lugn.matches); 
}
const ruta2 = $('dialog'), f = $('#boka');
function oppna(r) {
  const T = TJANST[vald.tj]; $('#ddag').textContent = heldag(vald.dag); $('#dtid').textContent = klocka(vald.t); $('#dvad').textContent = `${T[0]} hos ${vald.v}. ${kr(T[1])}, klart ${klocka(vald.t + T[2])}.`;
  $('.falt').hidden = false; $('.klart').hidden = true; ruta2.showModal(); ruta2.scrollTop = 0;
  if (lugn.matches) return; const d = ruta2.getBoundingClientRect();
  ruta2.animate([{ transform: `translate(${r.left + r.width / 2 - d.left - d.width / 2}px,${r.top + r.height / 2 - d.top - d.height / 2}px) scale(${r.width / d.width},${r.height / d.height})` }, { transform: 'translate(0,-5px) rotate(-1.2deg)', offset: .75 }, { transform: 'none' }], { duration: 300, easing: 'cubic-bezier(.2,.8,.25,1)' });
}
ruta2.addEventListener('close', () => { if (vald && !vald.bokad) vald.k.classList.remove('hal'); upptagen = false; vald?.k.focus({ preventScroll: true }); });
$('.ater').onclick = $('.stang').onclick = () => ruta2.close();
const prov = { n: [(v) => v.trim().length > 1, 'Skriv ditt namn.'], t: [(v) => /^\+?[\d\s()-]{7,20}$/.test(v.trim()) && v.replace(/\D/g, '').length >= 7, 'Skriv ett telefonnummer, till exempel 070-123 45 67.'] };
const kolla = (id) => { const i = $(`#${id}`), ok = prov[id][0](i.value); i.setAttribute('aria-invalid', !ok); $(`#${id}f`).textContent = ok ? '' : prov[id][1]; return ok; };
for (const id in prov) $(`#${id}`).addEventListener('input', () => { if ($(`#${id}`).getAttribute('aria-invalid') === 'true') kolla(id); });
f.addEventListener('submit', (e) => { e.preventDefault(); const fel = Object.keys(prov).filter((id) => !kolla(id)); if (fel.length) return $(`#${fel[0]}`).focus(); vald.bokad = true; egna.push(vald); vald.k.disabled = true; f.reset(); $('.falt').hidden = true; $('.klart').hidden = false; $('.klart').focus(); });

const tillArket = () => $('#ark').scrollIntoView({ block: innerWidth < 960 ? 'start' : 'center', behavior: lugn.matches ? 'auto' : 'smooth' });
$('.lista').append(...Object.entries(TJANST).map(([k, [namn, pris, min]]) => { const b = el('button'); b.type = 'button'; b.append(el('span', namn), el('b', kr(pris)), el('small', langd(min))); b.onclick = () => { tj.value = k; vem.value = ''; rita(); tillArket(); }; return b; }));
// Varje frisör visar sin egen nästa lediga klipptid
$('.tre').append(...Object.entries(FOLK).map(([v, gor]) => { const b = el('button'); b.type = 'button'; let n = null; for (let i = 0; i < 14 && !n; i++) { const d = nu().dag + i * 864e5, l = lediga(d, 'kort', v)[0]; if (l) n = `${dagnamn(d)} ${klocka(l[0])}`; } b.append(el('b', v), el('span', gor), el('span', n ? `Nästa tid: ${n[0].toLowerCase() + n.slice(1)}` : 'Fullbokad', 'nasta')); b.onclick = () => { vem.value = v; rita(); tillArket(); }; return b; }));
// Rubriken längst ner säger om salongen är öppen just nu
{ const n = nu(), d = new Date(n.dag).getUTCDay(), o = OPPET[d]; let t; if (o && n.min >= o[0] && n.min < o[1]) t = `Öppet till ${o[1] / 60}`; else if (o && n.min < o[0]) t = `Öppnar ${o[0] / 60}`; else { let i = 1; while (!OPPET[(d + i) % 7]) i++; t = `Öppnar ${i === 1 ? 'i morgon' : DAG[(d + i) % 7]} ${OPPET[(d + i) % 7][0] / 60}`; } $('.lage').textContent = t; }
rita();
// Saxen glider in och tar ett klipp när sidan öppnas. Sedan ligger den stilla.
Promise.all([document.fonts.ready, ovre.decode(), undre.decode()]).then(async () => { const v = viloplats(); saxKlar = true; sax.style.visibility = 'visible'; if (!upptagen && !lugn.matches) { stall({ ...v, x: v.x + v.b * 1.3, y: v.y - v.b * 2.2, g: 18 }); if (await till({ ...v, g: 18 }, 450)) await kor(240, (t) => stall({ g: 18 - 15 * Math.sin(Math.PI * t) - 7 * t })); } else if (!upptagen) vila(true); });
addEventListener('resize', () => { if (!upptagen && saxKlar) vila(true); });
