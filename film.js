// Skrollfilmen på startsidan. Skrollen väljer plats i filmen, två rutor tonas ihop så att rörelsen blir mjuk.
(() => {
  const film = document.querySelector('.film'), duk = film?.querySelector('canvas'); if (!film) return;
  const kap = [...film.querySelectorAll('.kap')], rot = document.documentElement, valj = film.querySelector('.valj');
  const N = 96, SLUT = 0.86, mobil = matchMedia('(max-width:760px)'), lag = matchMedia('(max-height:559px), (prefers-reduced-motion: reduce)');
  const cx = duk.getContext('2d'), blobbar = [], klara = new Map();
  let p = 0, mal = 0, raf = 0, forra = 0, startad = false, klar = null, nara = 0;
  const klam = (x) => Math.min(1, Math.max(0, x));

  function packaUpp(i) {
    if (i < 0 || i >= N || klara.has(i) || !blobbar[i]) return;
    klara.set(i, null);
    createImageBitmap(blobbar[i]).then((b) => { if (i % 8 && Math.abs(i - nara) > 16) { b.close(); klara.delete(i); } else { klara.set(i, b); begar(); } }, () => klara.delete(i));
  }
  async function ladda() {
    if (startad) return; startad = true;
    for (let del = 0; del < 3; del++) {
      try {
        const buf = await (await fetch(`film/${mobil.matches ? 'm' : 'd'}${del}.bin?v=1`)).arrayBuffer(), v = new DataView(buf);
        for (let o = 0; o < buf.byteLength;) { const i = v.getUint16(o, true), n = v.getUint32(o + 2, true); blobbar[i] = new Blob([new Uint8Array(buf, o + 6, n)], { type: 'image/avif' }); o += 6 + n; if (i % 8 === 0 || i === N - 1) packaUpp(i); }
        begar();
      } catch { /* saknas en del visas närmaste ruta */ }
    }
  }
  const hitta = (i, d) => { for (let j = i; j >= 0 && j < N; j += d) if (klara.get(j)) return j; return -1; };
  function rita() {
    const t = klam(p / SLUT) * (N - 1), i = Math.floor(t); nara = i;
    for (let k = 0; k <= 9; k++) { packaUpp(i + k); packaUpp(i - k); }
    if (klara.size > 48) for (const [k, b] of klara) if (b && k % 8 && Math.abs(k - i) > 16) { b.close(); klara.delete(k); }
    let a = hitta(i, -1), b = hitta(Math.min(N - 1, i + 1), 1); if (a < 0 && b < 0) return; if (a < 0) a = b; if (b < 0) b = a;
    const A = klara.get(a), B = klara.get(b), u = a === b ? 0 : klam((t - a) / (b - a));
    if (duk.width !== A.width) { duk.width = A.width; duk.height = A.height; }
    cx.globalCompositeOperation = 'copy'; cx.globalAlpha = 1 - u; cx.drawImage(A, 0, 0);
    if (u) { cx.globalCompositeOperation = 'lighter'; cx.globalAlpha = u; cx.drawImage(B, 0, 0); }
    film.classList.add('rullar');
  }
  function lage() {
    const nu = p >= SLUT - 0.002;
    if (nu !== klar) { klar = nu; film.classList.toggle('klar', nu); }
    const ny = nu ? valj.elements.nyans.value : p / SLUT > 0.5 ? 'koppar' : 'kastanj'; if (rot.dataset.nyans !== ny) rot.dataset.nyans = ny;
    for (const k of kap) { const pa = p >= +k.dataset.fran && p <= +k.dataset.till; k.classList.toggle('syns', pa); k.inert = !pa; }
  }
  function begar() { if (!raf && !lag.matches) raf = requestAnimationFrame(steg); }
  function steg(t) {
    raf = 0; const dt = Math.min(50, t - forra || 16); forra = t; const d = mal - p;
    p = Math.abs(d) < 0.0001 ? mal : p + d * (1 - Math.exp(-dt / 90));
    rita(); lage(); if (p !== mal) begar(); else forra = 0;
  }
  function skroll() { const r = film.getBoundingClientRect(); mal = klam(-r.top / (r.height - innerHeight)); if (mal > 0) ladda(); begar(); }
  function stall() {
    film.classList.toggle('stilla', lag.matches);
    if (lag.matches) { klar = true; film.classList.add('klar'); rot.dataset.nyans = valj.elements.nyans.value; kap.forEach((k) => { k.inert = false; }); } else { klar = null; skroll(); p = mal; lage(); }
  }
  lag.addEventListener('change', stall); stall();
  addEventListener('scroll', skroll, { passive: true }); addEventListener('resize', () => { if (!lag.matches) skroll(); }, { passive: true });
  if (!lag.matches) { if (document.readyState === 'complete') ladda(); else addEventListener('load', ladda, { once: true }); }
})();
