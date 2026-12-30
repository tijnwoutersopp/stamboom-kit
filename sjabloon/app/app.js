'use strict';
const P = G.personen, A = G.akten, $ = s => document.querySelector(s);
const SVG = 'http://www.w3.org/2000/svg';
/* Alle tekst gaat als tekst het scherm op, nooit als opmaak. */
function vul(e, eig, kind) {
  for (const [k, v] of Object.entries(eig || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v === true ? '' : v);
  }
  for (const c of kind.flat(9)) if (c != null && c !== false && c !== '') e.append(c);
  return e;
}
const h = (t, eig, ...kind) => vul(document.createElement(t), eig, kind);
const s = (t, eig, ...kind) => vul(document.createElementNS(SVG, t), eig, kind);

const MAAND = 'januari februari maart april mei juni juli augustus september oktober november december'.split(' ');
function datum(d) {
  if (!d) return '';
  const m = d.match(/^(\D*)(\d{4})(?:-(\d\d))?(?:-(\d\d))?$/);
  return m[1] + (m[4] ? +m[4] + ' ' : '') + (m[3] ? MAAND[m[3] - 1] + ' ' : '') + m[2];
}
const jaar = d => +((d || '').match(/\d{4}/) || [0])[0];
const plaats = p => (G.plaatsen[p] || {}).naam || '';
const kortjaar = d => jaar(d) ? (d.match(/^\D*/)[0].replace('rond ', 'ca. ')) + jaar(d) : '';
const jaren = p => p.leeft ? '' : [kortjaar(p.geboren.datum) && '* ' + kortjaar(p.geboren.datum), kortjaar(p.overleden.datum) && '† ' + kortjaar(p.overleden.datum)].filter(Boolean).join('  ');
const LABEL = { bewezen: 'bewezen', waarschijnlijk: 'waarschijnlijk', onzeker: 'onzeker', familie: 'van de familie gehoord' };
const SOORT = { geboorte: 'Geboorte', doop: 'Doop', huwelijk: 'Huwelijk', ondertrouw: 'Ondertrouw', overlijden: 'Overlijden', begraven: 'Begrafenis', bevolkingsregister: 'Bevolkingsregister', notarieel: 'Akte van de notaris', krant: 'Krant', foto: 'Foto', overig: 'Overig' };
const VAK = { peters_en_meters: 'peetouders', vader_bruid: 'vader van de bruid', moeder_bruid: 'moeder van de bruid', vader_bruidegom: 'vader van de bruidegom', moeder_bruidegom: 'moeder van de bruidegom', anderen: 'ook genoemd' };
const kinderen = {}, nummers = {}, partners = {}, bij = {};
for (const [i, p] of Object.entries(P)) for (const o of Object.values(p.ouders)) (kinderen[o.id] ||= []).push(i);
for (const [n, i] of Object.entries(G.plekken)) (nummers[i] ||= []).push(+n);
const paar = (a, b) => { if (P[a] && P[b] && a !== b) { (partners[a] ||= new Set()).add(b); (partners[b] ||= new Set()).add(a); } };
for (const p of Object.values(P)) paar(p.ouders.vader?.id, p.ouders.moeder?.id);
const regels = a => Object.entries(a.rollen).flatMap(([v, r]) => Array.isArray(r) ? r.map(x => [v, x]) : []);
for (const [i, a] of Object.entries(A)) {
  const wie = v => (Array.isArray(a.rollen[v]) ? a.rollen[v][0]?.persoon : null);
  paar(wie('bruid'), wie('bruidegom')); paar(wie('overledene'), wie('partner'));
  for (const [, x] of regels(a)) if (x.persoon) (bij[x.persoon] ||= new Set()).add(i);
}
const opJaar = f => (a, b) => jaar(f(a)) - jaar(f(b)) || f(a).localeCompare(f(b));
/* --- de vier takken: een per grootouder --- */
const lijnen = n => { const d = Math.floor(Math.log2(n)); return d < 1 ? [0, 1, 2, 3] : d === 1 ? [(n - 2) * 2, (n - 2) * 2 + 1] : [(n >> (d - 2)) - 4]; };
const TAK = [4, 5, 6, 7].map((n, k) => ({ k, id: G.plekken[n], naam: G.plekken[n] && (P[G.plekken[n]].roepnaam || P[G.plekken[n]].naam.split(' ')[0]) }));
const kies = new Set(), takken = {};
function takVan(i) { return takken[i] ||= nummers[i] ? [...new Set(nummers[i].flatMap(lijnen))] : [...new Set(Object.values(P[i].ouders).flatMap(o => nummers[o.id] ? takVan(o.id) : []))]; }
const akteTak = i => [...new Set(regels(A[i]).flatMap(([, x]) => x.persoon ? takVan(x.persoon) : []))].sort();
const mee = ts => !kies.size || ts.some(k => kies.has(k));
const takjes = ts => ts.length < 4 && ts.filter(k => TAK[k].id).map(k => h('span', { class: 'tak', style: `background:var(--t${k})` }, TAK[k].naam));
const kleur = i => { const l = takVan(i); return l.length === 1 ? `var(--t${l[0]})` : l.length === 2 ? `color-mix(in srgb,var(--t${l[0]}),var(--t${l[1]}))` : '#fff'; };

/* --- adres: #scherm/keuze!paneel --- */
const adres = () => { const [a, b] = decodeURIComponent(location.hash.slice(1)).split('!'), [v, x] = a.split('/'); return { v: SCHERM[v] ? v : 'waaier', x, b }; };
const naar = (v, x) => '#' + v + (x ? '/' + x : '');
const open = id => { const a = adres(); return naar(a.v, a.x) + '!' + id; };
const persoonLink = (i, t) => P[i] ? h('a', { href: open(i), class: 'wie', 'data-p': i }, t || P[i].naam) : t;
const bronLink = (a, n) => A[a] ? h('a', { href: open(a), class: 'bron', 'data-a': a, title: A[a].kort }, n) : null;
const persoonRij = (i, extra) => h('a', { href: open(i), class: 'rij' }, P[i].naam, h('small', {}, [extra, jaren(P[i])].filter(Boolean).join(', ')));
const akteRij = i => h('a', { href: open(i), class: 'rij' }, A[i].kort, h('small', {}, [SOORT[A[i].soort], datum(A[i].datum), plaats(A[i].plaats)].filter(Boolean).join(', ')));
function tekst(stukken, tel) { return stukken.map(x => typeof x === 'string' ? x : x.p ? persoonLink(x.p, x.t) : bronLink(x.a, ++tel.n)); }

/* --- schermen --- */
/* Slepen, scrollen en knoppen om dichterbij te komen. Werkt voor de waaier en de kaart. */
function beweeg(svg, v, na, min, max) {
  const begin = { ...v }; let van = null, ver = false;
  const teken = () => { svg.setAttribute('viewBox', `${v.x - v.w / 2} ${v.y - v.h / 2} ${v.w} ${v.h}`); na?.(v); };
  const zoom = f => { const w = Math.min(max, Math.max(min, v.w * f)); v.h *= w / v.w; v.w = w; teken(); };
  svg.addEventListener('wheel', e => { e.preventDefault(); zoom(e.deltaY > 0 ? 1.15 : 1 / 1.15); }, { passive: false });
  svg.addEventListener('pointerdown', e => { van = [e.clientX, e.clientY]; ver = false; });
  svg.addEventListener('pointermove', e => { if (!van || !e.buttons) return; const m = Math.max(v.w / svg.clientWidth, v.h / svg.clientHeight), dx = e.clientX - van[0], dy = e.clientY - van[1]; if (!ver && Math.hypot(dx, dy) < 5) return; ver = true; v.x -= dx * m; v.y -= dy * m; van = [e.clientX, e.clientY]; teken(); });
  svg.addEventListener('pointerup', () => van = null);
  svg.addEventListener('click', e => { if (ver) { e.stopPropagation(); ver = false; } }, true);
  teken();
  return [h('button', { 'aria-label': 'Uitzoomen', onclick: () => zoom(1.4) }, '−'), h('button', { 'aria-label': 'Inzoomen', onclick: () => zoom(1 / 1.4) }, '+'), h('button', { onclick: () => { Object.assign(v, begin); teken(); } }, 'Passend')];
}
const weergave = nu => h('select', { 'aria-label': 'Weergave', onchange: e => location.hash = naar(e.target.value) }, [['waaier', 'Waaier'], ['boom', 'Stamboom']].map(([v, t]) => h('option', { value: v, selected: v === nu }, t)));
const uitleg = () => h('div', { id: 'uitleg', class: 'pil' }, [['1', 'bewezen of van de familie gehoord'], ['.6', 'waarschijnlijk'], ['.3', 'onzeker']].map(([o, t]) => h('div', {}, h('i', { style: 'opacity:' + o }), t)));
const STERK = { waarschijnlijk: .6, onzeker: .3 };
function waaier() {
  const max = Math.max(2, ...Object.keys(G.plekken).map(n => Math.floor(Math.log2(n)))), R = [0, 64];
  for (let g = 1; g <= max; g++) R.push(R.at(-1) + (g < 5 ? 78 : 92));
  const B = R.at(-1), svg = s('svg', { role: 'img', 'aria-label': 'Waaier met alle voorouders' });
  const punt = (r, w) => [r * Math.sin(w), -r * Math.cos(w)], HOEK = Math.PI * 1.17;
  let laag = 64, breed = 64, hoogst = 64;
  for (const [ns, i] of Object.entries(G.plekken)) {
    const n = +ns, g = Math.floor(Math.log2(n)), p = P[i];
    if (g === 0) {
      svg.append(s('circle', { r: 60, fill: '#fff' }));
      G.midden.forEach((q, k, m) => svg.append(s('text', { y: (k - (m.length - 1) / 2) * 21, 'font-size': 16, style: 'cursor:pointer;pointer-events:auto', onclick: () => location.hash = open(q) }, P[q].naam.split(' ')[0])));
      continue;
    }
    const stap = HOEK / 2 ** g, a = -HOEK / 2 + (n - 2 ** g) * stap, b = a + stap, r1 = R[g], r2 = R[g + 1], groot = stap > Math.PI ? 1 : 0;
    const [x1, y1] = punt(r1, a), [x2, y2] = punt(r2, a), [x3, y3] = punt(r2, b), [x4, y4] = punt(r1, b), m = (a + b) / 2;
    laag = Math.max(laag, y1, y2, y3, y4); breed = Math.max(breed, Math.abs(x2), Math.abs(x3), Math.abs(r2 * Math.sin(m))); hoogst = Math.max(hoogst, -y2, -y3, r2 * Math.cos(m));
    const label = P[G.plekken[n >> 1]].ouders[n % 2 ? 'moeder' : 'vader'].label, aan = mee(lijnen(n));
    svg.append(s('path', { d: `M${x1} ${y1}L${x2} ${y2}A${r2} ${r2} 0 ${groot} 1 ${x3} ${y3}L${x4} ${y4}A${r1} ${r1} 0 ${groot} 0 ${x1} ${y1}`, style: `fill:${aan ? kleur(i) : '#ecece4'}`, 'fill-opacity': STERK[label] || 1, tabindex: 0, role: 'link', 'data-n': n,
      'aria-label': p.naam, onclick: () => location.hash = open(i), onkeydown: e => e.key === 'Enter' && (location.hash = open(i)) }, s('title', {}, `${p.naam} ${jaren(p)}`)));
    const r = (r1 + r2) / 2, [x, y] = punt(r, m), dwars = r * stap < 86, graad = m * 180 / Math.PI;
    const draai = dwars ? graad + (m > 0 ? -90 : 90) : graad + (Math.abs(graad) > 90 ? 180 : 0), ruim = dwars ? r2 - r1 - 10 : r * stap - 10, hoog = dwars ? r * stap : 60;
    const w = p.naam.split(' '), achter = w.slice(1).filter((q, k) => /^[a-z]/.test(q) || k === w.length - 2).join(' ');
    // Past de naam niet in twee regels, dan op een regel; past dat ook niet, dan alleen de voornaam.
    const past = d => Math.min(15, hoog / (d.length > 1 ? 2.6 : 1.5), ...d.map(q => ruim / q.length / .54));
    const twee = achter ? [w[0], achter] : [w[0]], een = [twee.join(' ')], delen = hoog < 9 ? [] : past(twee) >= 9 ? twee : past(een) >= 7 ? een : [w[0]], maat = past(delen);
    delen.forEach((t, k) => svg.append(s('text', { transform: `translate(${x} ${y}) rotate(${draai})`, y: (k - (delen.length - 1) / 2) * maat * 1.2, 'font-size': maat.toFixed(1), opacity: aan ? null : .35 }, t)));
  }
  const smal = innerWidth < 760, H = hoogst + laag, k = Math.min((innerWidth - 40) / (2 * breed), (innerHeight - (smal ? 270 : 230)) / H);
  const v = { x: 0, y: (laag - hoogst) / 2 - (smal ? 0 : 25) / k, w: innerWidth / k, h: innerHeight / k };
  $('#balk').replaceChildren(weergave('waaier'), ...beweeg(svg, v, null, v.w / 25, v.w * 2), h('button', { class: 'print', onclick: () => print() }, 'Afdrukken'));
  return [uitleg(), h('div', { class: 'waaier' }, svg)];
}
function tekenBoom(start, diep, licht) {
  const B = 124, H = 52, KOL = 140, RIJ = 108, br = 2 ** diep * KOL, ho = diep * RIJ + H + 30, doos = h('div', { class: 'boom' }), svg = s('svg', { width: br, height: ho });
  const mx = (g, k) => (k + .5) * 2 ** (diep - g) * KOL, top = g => ho - H - g * RIJ;
  doos.style.cssText = `width:${br}px;height:${ho}px`; doos.append(svg);
  const zet = (i, g, k, kindId, label) => {
    const m = mx(g, k), y = top(g), p = P[i], plek = `left:${m - B / 2}px;top:${y}px;`;
    if (g) svg.append(s('path', { class: label, 'data-van': kindId, 'data-naar': i || '', d: `M${mx(g - 1, k >> 1)} ${top(g - 1)}V${top(g - 1) - 26}H${m}V${y + H}`, style: i ? null : 'opacity:.3' }));
    if (!p) { doos.append(h('div', { class: 'vak leeg', style: plek }, 'Nog niet bekend')); return; }
    const heel = !g && G.midden.includes(i);
    doos.append(h('a', { class: 'vak' + (heel ? ' midden' : '') + (licht?.has(i) ? ' licht' : ''), href: open(i), 'data-p': i, style: plek + (heel ? '' : `background:color-mix(in srgb,${kleur(i)} ${(STERK[label] || 1) * 100}%,#fff)`) }, h('span', {}, heel ? G.midden.map(q => P[q].naam.split(' ')[0]).join(', ') : p.naam), h('small', {}, jaren(p))));
    const op = Object.keys(p.ouders).length;
    if (g === diep) { if (op) doos.append(h('a', { class: 'meer', href: naar('boom', i), 'aria-label': 'Verder met de ouders van ' + p.naam, style: `left:${m - 13}px;top:${y - 30}px` }, '+')); return; }
    if (op || !p.leeft) ['vader', 'moeder'].forEach((r, q) => zet(p.ouders[r]?.id, g + 1, 2 * k + q, i, p.ouders[r]?.label));
  };
  zet(start, 0, 0);
  return doos;
}
function boom(x) {
  const start = P[x] ? x : G.midden[0], doos = tekenBoom(start, 3);
  const terug = (kinderen[start] || []).find(i => nummers[i]), veld = h('div', { class: 'boomveld' }, doos);
  $('#balk').replaceChildren(...[terug && h('button', { onclick: () => location.hash = naar('boom', terug) }, 'Terug'), weergave('boom')].filter(Boolean));
  requestAnimationFrame(() => { veld.scrollLeft = (veld.scrollWidth - veld.clientWidth) / 2; veld.scrollTop = veld.scrollHeight; });
  return [uitleg(), veld];
}
function tijdlijn() {
  const r = [], zet = (d, links, f) => r.push([d, links, f]);
  for (const [i, p] of Object.entries(P)) if (!p.leeft && mee(takVan(i))) for (const [k, t] of [['geboren', p.geboren.gedoopt ? 'gedoopt' : 'geboren'], ['overleden', 'overleden']]) if (jaar(p[k].datum) && !/^(na|voor) /.test(p[k].datum)) zet(p[k].datum, 1, () => h('a', { href: open(i) }, h('small', {}, [datum(p[k].datum), plaats(p[k].plaats)].filter(Boolean).join(', ')), h('b', {}, `${p.naam} ${t}`), takjes(takVan(i))));
  for (const [i, a] of Object.entries(A)) if (jaar(a.datum) && mee(akteTak(i)) && !['geboorte', 'doop', 'overlijden', 'begraven'].includes(a.soort)) zet(a.datum, 1, () => h('a', { href: open(i) }, h('small', {}, [datum(a.datum), plaats(a.plaats)].filter(Boolean).join(', ')), h('b', {}, a.kort), takjes(akteTak(i))));
  for (const v of G.verhaal) if (jaar(v.periode)) zet(v.periode.slice(0, 4), 0, () => h('a', { class: 'vh', href: naar('verhaal', v.id) }, h('small', {}, 'Uit het verhaal, ' + v.periode), h('b', {}, v.titel)));
  for (const w of G.wereld || []) zet(String(w.jaar), 0, () => h('p', { class: 'wereld' }, w.tekst));
  r.sort(opJaar(x => x[0])); const per = {};
  for (const x of r) (per[jaar(x[0])] ||= []).push(x);
  return h('div', { class: 'blad breed' }, h('h1', {}, 'Door de jaren heen'), Object.entries(per).map(([j, xs]) => { const l = xs.filter(x => x[1]), v = xs.filter(x => !x[1]);
    return h('div', { class: 'tw' }, h('div', { class: l.length ? null : 'leeg' }, l.map(x => x[2]())), h('div', { class: 'as' }, h('span', {}, j)), h('div', { class: v.length ? null : 'leeg' }, v.map(x => x[2]()))); }));
}
const PLEK = {};
for (const [i, p] of Object.entries(P)) if (!p.leeft) for (const k of ['geboren', 'overleden']) if (p[k].plaats) (PLEK[p[k].plaats] ||= new Set()).add(i);
for (const [i, a] of Object.entries(A)) if (a.plaats) (PLEK[a.plaats] ||= new Set()).add(i);
function kaart() {
  const X = l => l * 10, Y = b => -Math.log(Math.tan(Math.PI / 4 + b * Math.PI / 360)) * 1800 / Math.PI;
  const svg = s('svg', { role: 'img', 'aria-label': 'Kaart met de plaatsen van de familie' }), pad = (rs, c) => s('path', { class: c, d: rs.map(r => 'M' + r.map(([l, b]) => X(l).toFixed(2) + ' ' + Y(b).toFixed(2)).join('L') + 'Z').join('') });
  svg.append(...Object.values(LANDEN).map(r => pad(r)), pad(MEREN, 'meer-'));
  const bij_ = k => [...PLEK[k]].filter(i => mee(P[i] ? takVan(i) : akteTak(i))).length;
  const pt = Object.keys(PLEK).map(k => ({ k, n: bij_(k), x: X(G.plaatsen[k].lon), y: Y(G.plaatsen[k].lat) })).filter(p => p.n);
  const xs = pt.map(p => p.x), ys = pt.map(p => p.y), stip = s('g', {}), kl = (f, a, d) => a.length ? f(...a) : d; svg.append(stip);
  const x0 = kl(Math.min, xs, 48), x1 = kl(Math.max, xs, 58), y0 = kl(Math.min, ys, Y(53)), y1 = kl(Math.max, ys, Y(51)), k = Math.min(innerWidth / Math.max(6, (x1 - x0) * 1.5), innerHeight / Math.max(6, (y1 - y0) * 2.2));
  $('#balk').replaceChildren(...beweeg(svg, { x: (x0 + x1) / 2, y: (y0 + y1) / 2, w: innerWidth / k, h: innerHeight / k }, v => {
    stip.replaceChildren(); const m = v.w / innerWidth, vrij = [];
    for (const p of [...pt].sort((a, b) => b.n - a.n)) {
      const ga = () => location.hash = open('plaats:' + p.k), r = (5 + 2.5 * Math.sqrt(p.n)) * m;
      stip.append(s('circle', { cx: p.x, cy: p.y, r, 'stroke-width': 2 * m, tabindex: 0, role: 'link', 'aria-label': plaats(p.k), onclick: ga, onkeydown: e => e.key === 'Enter' && ga() }));
      if (vrij.every(q => Math.abs(q.y - p.y) > 20 * m || Math.abs(q.x - p.x) > 130 * m)) { vrij.push(p); stip.append(s('text', { x: p.x + r + 5 * m, y: p.y + 5 * m, 'font-size': 16 * m, 'stroke-width': 4 * m }, plaats(p.k))); }
    }
  }, 6, 900));
  return h('div', { class: 'kaart' }, svg);
}
const F = { soort: '', plaats: '', eeuw: '', lijst: false };
function akten() {
  const alle = Object.keys(A).sort(opJaar(i => A[i].datum || '')), uniek = f => [...new Set(alle.map(i => f(A[i])).filter(Boolean))].sort();
  const eeuw = a => jaar(a.datum) ? String(Math.floor(jaar(a.datum) / 50) * 50) : '';
  const ids = alle.filter(i => mee(akteTak(i)) && (!F.soort || A[i].soort === F.soort) && (!F.plaats || A[i].plaats === F.plaats) && (!F.eeuw || eeuw(A[i]) === F.eeuw));
  const keus = (k, naam, w, t) => w.length > 1 && h('select', { 'aria-label': naam, 'data-keus': k, onchange: e => { F[k] = e.target.value; opnieuw(); } }, h('option', { value: '' }, naam), w.map(q => h('option', { value: q, selected: q === F[k] }, t(q))));
  $('#balk').replaceChildren(...[h('button', { 'aria-pressed': String(F.lijst), onclick: () => { F.lijst = !F.lijst; opnieuw(); } }, F.lijst ? 'Galerij' : 'Lijst'), keus('soort', 'Alle soorten', uniek(a => a.soort), q => SOORT[q]), keus('plaats', 'Alle plaatsen', uniek(a => a.plaats), plaats), keus('eeuw', 'Alle jaren', uniek(eeuw), q => `${q} tot ${+q + 49}`)].filter(Boolean));
  const kop = h('p', { class: 'telling' }, h('span', { 'data-tel': ids.length }, ids.length), ids.length === 1 ? ' akte' : ' akten');
  if (F.lijst) return h('div', { class: 'blad' }, kop, ids.map(akteRij));
  return h('div', { class: 'blad breed' }, kop, h('div', { class: 'galerij' }, ids.map((i, n) => { const a = A[i], f = a.scans?.[0]?.bestand;
    return h('a', { href: open(i), class: f ? null : 'tekst', style: `--d:${[-.6, .5, -.3, .8][n % 4]}deg` }, f ? h('img', { src: 'scans/' + f, alt: a.kort, loading: 'lazy' }) : h('b', {}, a.kort), h('small', {}, [SOORT[a.soort], datum(a.datum)].filter(Boolean).join(', ')), takjes(akteTak(i))); })));
}
let ernaast = false;
const inHoofdstuk = v => new Set(v.delen.flatMap(d => (d.stukken || []).map(q => q.p)).filter(i => P[i]));
/* De jongste mens uit het hoofdstuk onderaan, de rest erboven. Wie in het hoofdstuk voorkomt, krijgt een rand. */
function naast(v) {
  const wie = inHoofdstuk(v), start = [...wie].filter(i => nummers[i]).sort((a, b) => nummers[a][0] - nummers[b][0])[0] || G.midden[0];
  const kind = (kinderen[start] || []).find(i => nummers[i]);
  $('#naast')?.replaceChildren(h('p', { class: 'hfd' }, v.titel), tekenBoom(kind || start, 2, wie));
}
function verhaal(x) {
  const tel = { n: 0 }, alinea = d => d.soort === 'beeld' ? A[d.akte]?.scans && h('figure', {}, h('a', { href: open(d.akte) }, h('img', { src: 'scans/' + A[d.akte].scans[0].bestand, alt: d.tekst })), h('figcaption', {}, d.tekst)) : h('p', { class: d.soort === 'toen' ? 'toen' : null }, tekst(d.stukken, tel));
  const hs = G.verhaal.map((v, n) => h('section', { id: 'h-' + v.id }, h('p', { class: 'hfd' }, `Hoofdstuk ${n + 1}, ${v.periode}`), h('h2', {}, v.titel), v.delen.map(alinea)));
  if (x) requestAnimationFrame(() => document.getElementById('h-' + x)?.scrollIntoView());
  if (hs.length) $('#balk').replaceChildren(h('button', { id: 'knopnaast', 'aria-pressed': String(ernaast), onclick: () => { ernaast = !ernaast; opnieuw(true); } }, 'Stamboom ernaast'));
  if (ernaast && hs.length) requestAnimationFrame(() => {
    naast(G.verhaal.find(v => v.id === x) || G.verhaal[0]);
    const kijk = new IntersectionObserver(r => { for (const q of r) if (q.isIntersecting) naast(G.verhaal[hs.indexOf(q.target)]); }, { rootMargin: '-35% 0px -60% 0px' });
    hs.forEach(q => kijk.observe(q));
  });
  return h('div', { class: ernaast ? 'metboom' : null }, h('article', { class: 'blad verhaal' }, h('h1', {}, G.titel), !hs.length && h('p', {}, 'Het verhaal komt later.'),
    hs.length > 1 && h('details', { class: 'inhoud' }, h('summary', {}, 'Inhoud'), h('ol', {}, G.verhaal.map(v => h('li', {}, h('a', { href: naar('verhaal', v.id) }, v.titel), h('small', {}, ' ' + v.periode))))), hs), ernaast && h('aside', { id: 'naast', 'aria-label': 'Stamboom bij dit hoofdstuk' }));
}
const SCHERM = { waaier, boom, akten, tijdlijn, kaart, verhaal }, NAAM = { waaier: 'Stamboom', akten: 'Akten', tijdlijn: 'Tijdlijn', kaart: 'Kaart', verhaal: 'Verhaal' };

/* --- paneel --- */
const OP = ['', '', 'groot', 'overgroot', 'betovergroot', 'oud', 'oudgroot', 'oudovergroot', 'oudbetovergroot', 'stam', 'stamgroot', 'stamovergroot', 'stambetovergroot'];
const midden = () => G.midden.map(i => P[i].roepnaam || P[i].naam.split(' ')[0]).join(', ').replace(/, ([^,]*)$/, ' en $1');
function verwant(i) {
  if (G.midden.includes(i)) return '';
  if (nummers[i]) return [...new Set(nummers[i].map(n => { const g = Math.floor(Math.log2(n)); return g < OP.length ? OP[g] + (n % 2 ? 'moeder' : 'vader') : `voor${n % 2 ? 'moeder' : 'vader'}, ${g} generaties terug,`; }))].join(' en ') + ' van ' + midden();
  const ouder = Object.values(P[i].ouders).map(o => o.id).find(o => (kinderen[o] || []).some(k => k !== i && nummers[k]));
  if (ouder) return (P[i].geslacht === 'man' ? 'broer van ' : P[i].geslacht === 'vrouw' ? 'zus van ' : 'kind uit hetzelfde gezin als ') + P[kinderen[ouder].find(k => k !== i && nummers[k])].naam;
  const kind = (kinderen[i] || []).find(k => P[k]); return kind ? 'ouder van ' + P[kind].naam : '';
}
function levensloop(i) {
  const p = P[i], g = p.geboren.datum, r = [], dag = d => /^\d{4}-\d\d-\d\d$/.test(d || '');
  const erbij = (d, t, naarToe) => jaar(d) && r.push([d, t, naarToe]);
  const oud = d => { if (!jaar(g) || d === g) return ''; let n = jaar(d) - jaar(g); if (dag(d) && dag(g)) { if (d.slice(5) < g.slice(5)) n--; return n + ' jaar'; } return 'ongeveer ' + n + ' jaar'; };
  erbij(g, p.geboren.gedoopt ? 'Gedoopt' : 'Geboren');
  for (const a of bij[i] || []) if (A[a].soort === 'huwelijk') for (const [v, x] of regels(A[a])) if (x.persoon === i && /^bruid(egom)?$/.test(v)) erbij(A[a].gebeurtenis || A[a].datum, 'Trouwt met ' + (q => P[q?.persoon]?.naam || q?.naam || 'onbekend')(A[a].rollen[v === 'bruid' ? 'bruidegom' : 'bruid'][0]), a);
  for (const k of kinderen[i] || []) if (!P[k].leeft) erbij(P[k].geboren.datum, `${P[k].naam} wordt ${P[k].geboren.gedoopt ? 'gedoopt' : 'geboren'}`, k);
  for (const k of partners[i] || []) if (!P[k].leeft && jaar(P[k].overleden.datum) && (!jaar(p.overleden.datum) || P[k].overleden.datum < p.overleden.datum)) erbij(P[k].overleden.datum, `${P[k].naam} overlijdt`, k);
  erbij(p.overleden.datum, 'Overleden');
  if (r.length < 3) return null;
  return [h('h2', {}, 'Levensloop'), h('ol', { class: 'loop' }, r.sort(opJaar(q => q[0])).map(([d, t, n]) => h('li', {}, h('small', {}, [datum(d), oud(d)].filter(Boolean).join(', ')), n ? h('a', { href: open(n), class: 'wie' }, t) : t)))];
}
function over() {
  const boom = [...new Set(Object.values(G.plekken))], stap = {};
  for (const i of boom) for (const o of Object.values(P[i].ouders)) stap[o.label] = (stap[o.label] || 0) + 1;
  const tel = (n, t) => h('li', {}, h('b', { 'data-tel': n }, n), ' ' + t);
  return [h('h1', {}, 'Over deze stamboom'), h('ul', { class: 'cijfers' }, tel(boom.length, 'mensen in de stamboom'), tel(Object.keys(A).length, 'akten om te lezen'), tel(Object.keys(PLEK).length, 'plaatsen op de kaart'), tel(G.verhaal.length, 'hoofdstukken')),
    h('h2', {}, 'Hoe zeker is het?'), [['bewezen', 'Een oude akte noemt ouder en kind samen.'], ['waarschijnlijk', 'Naam, plaats en tijd passen bij elkaar.'], ['onzeker', 'Het kan ook iemand anders zijn.'], ['familie', 'Zo is het in de familie doorverteld.']].map(([l, t]) => h('p', {}, h('span', { class: 'lab ' + l }, LABEL[l]), ' ', t, h('small', {}, ` ${stap[l] || 0} keer.`))),
    TAK.filter(q => q.id).length > 1 && [h('h2', {}, 'Per tak'), h('dl', {}, TAK.filter(q => q.id).map(q => { const w = boom.filter(i => takVan(i).includes(q.k)), j = w.map(i => jaar(P[i].geboren?.datum)).filter(Boolean); return [h('dt', {}, takjes([q.k])), h('dd', {}, `${w.length} ${w.length === 1 ? 'mens' : 'mensen'}` + (j.length ? `, vanaf ${Math.min(...j)}` : ''))]; }))],
    h('h2', {}, 'Rondkijken'), h('p', {}, 'Klik op een naam voor het leven van die persoon. Een klein cijfer in de tekst opent de akte. Klik in een akte op een regel tekst, dan zie je die plek op het oude papier.'), h('p', {}, 'Van wie nog leeft, staat alleen de naam hier.'), h('p', {}, h('small', {}, 'Bijgewerkt op ' + datum(G.gemaakt)))];
}
function persoon(i) {
  const p = P[i], tel = { n: 0 }, uit = [h('h1', {}, p.naam), verwant(i) && h('p', { class: 'verwant' }, verwant(i)), h('div', {}, takjes(takVan(i)))];
  if (p.leeft) return [...uit, familie(i)];
  if (p.portret) uit.push(h('figure', {}, h('img', { src: 'scans/' + p.portret.bestand, alt: p.naam })));
  const feit = k => [datum(p[k].datum), plaats(p[k].plaats)].filter(Boolean).join(', ');
  const f = [[p.geboren.gedoopt ? 'Gedoopt' : 'Geboren', feit('geboren')], ['Overleden', feit('overleden')], ['Werk', (p.beroepen || []).join(', ')], ['Roepnaam', p.roepnaam]].filter(q => q[1]);
  uit.push(h('dl', {}, f.map(([a, b]) => [h('dt', {}, a), h('dd', {}, b)])));
  if (p.leven?.length) uit.push(p.leven.map(a => h('p', {}, tekst(a, tel))));
  uit.push(levensloop(i), familie(i));
  const ak = [...(bij[i] || [])].sort(opJaar(a => A[a].datum || ''));
  if (ak.length) uit.push(h('h2', {}, 'Akten'), ak.map(akteRij));
  return uit;
}
function familie(i) {
  const p = P[i], o = Object.entries(p.ouders).filter(([, q]) => P[q.id]);
  return [o.length > 0 && [h('h2', {}, 'Ouders'), o.map(([r, q]) => [persoonRij(q.id, r), h('span', { class: 'lab ' + q.label }, LABEL[q.label])])],
    partners[i] && [h('h2', {}, 'Partner'), [...partners[i]].map(q => persoonRij(q))],
    kinderen[i] && [h('h2', {}, 'Kinderen'), [...kinderen[i]].sort(opJaar(q => P[q].geboren?.datum || '9999')).map(q => persoonRij(q))],
    nummers[i] && h('p', {}, h('a', { href: naar('boom', i) }, 'Bekijk in de boom'))];
}
/* De scan: slepen, scrollen, knoppen, en ga() naar de plek van een regel. */
function kijker(a) {
  let nu = 0, van = null; const v = { x: 0, y: 0, k: 1 }, img = h('img', { draggable: 'false' }), merk = h('i', { class: 'merk', hidden: true }), vel = h('div', { class: 'vel' }, img, merk), doos = h('div', { class: 'kijk' }, vel), blad = h('span', {}), onder = h('figcaption', {});
  const zet = glij => { vel.style.transition = glij ? 'transform .45s' : 'none'; vel.style.transform = `translate(${v.x}px,${v.y}px) scale(${v.k})`; };
  const zoom = (f, x = doos.clientWidth / 2, y = doos.clientHeight / 2, glij) => { const k = Math.min(8, Math.max(.2, v.k * f)); v.x = x - (x - v.x) * k / v.k; v.y = y - (y - v.y) * k / v.k; v.k = k; zet(glij); };
  const heel = () => { v.k = Math.min(1, doos.clientHeight / (vel.offsetHeight || 1)); v.x = (doos.clientWidth - vel.offsetWidth * v.k) / 2; v.y = Math.max(0, (doos.clientHeight - vel.offsetHeight * v.k) / 2); merk.hidden = true; zet(); };
  const laad = async n => { nu = n; const q = a.scans[n]; img.alt = q.bijschrift || a.kort; img.src = 'scans/' + q.bestand; blad.textContent = `${n + 1} van ${a.scans.length}`; onder.textContent = q.bijschrift || ''; try { await img.decode(); } catch { /* de schermtest meldt een kapot plaatje */ } heel(); };
  doos.addEventListener('wheel', e => { e.preventDefault(); const r = doos.getBoundingClientRect(); zoom(e.deltaY > 0 ? 1 / 1.15 : 1.15, e.clientX - r.left, e.clientY - r.top); }, { passive: false });
  doos.addEventListener('pointerdown', e => { van = [e.clientX, e.clientY]; doos.setPointerCapture(e.pointerId); });
  doos.addEventListener('pointermove', e => { if (!van) return; v.x += e.clientX - van[0]; v.y += e.clientY - van[1]; van = [e.clientX, e.clientY]; zet(); });
  for (const k of ['pointerup', 'pointercancel']) doos.addEventListener(k, () => van = null);
  const ga = async q => {
    if (q.scan - 1 !== nu) await laad(q.scan - 1);
    const W = vel.offsetWidth, H = vel.offsetHeight, w = doos.clientWidth, hg = doos.clientHeight; v.k = Math.min(4, Math.max(1, w * .94 / (q.b / 100 * W)));
    v.x = w / 2 - (q.x + q.b / 2) / 100 * W * v.k; v.y = hg / 2 - (q.y + q.h / 2) / 100 * H * v.k;
    merk.style.cssText = `left:${q.x}%;top:${q.y}%;width:${q.b}%;height:${q.h}%`; merk.hidden = false; zet(true);
  };
  const meer = a.scans.length > 1, stap = d => laad((nu + d + a.scans.length) % a.scans.length);
  const e = h('div', { class: 'scan' }, doos, onder, h('div', { class: 'knoppen' }, meer && h('button', { onclick: () => stap(-1), 'aria-label': 'Vorig blad' }, '‹'), meer && blad, meer && h('button', { onclick: () => stap(1), 'aria-label': 'Volgend blad' }, '›'),
    h('button', { onclick: () => zoom(1 / 1.4, undefined, undefined, true), 'aria-label': 'Uitzoomen' }, '−'), h('button', { onclick: () => zoom(1.4, undefined, undefined, true), 'aria-label': 'Inzoomen' }, '+'), h('button', { onclick: heel }, 'Heel blad')));
  laad(0); return { e, ga };
}
function akte(i) {
  const a = A[i], v = a.vindplaats, kijk = a.scans?.length ? kijker(a) : null, plekken = Object.fromEntries((a.plekken || []).map(q => [q.regel, q]));
  const wijs = (q, e) => { for (const b of e.currentTarget.parentNode.children) b.classList.toggle('nu', b === e.currentTarget); kijk.ga(q); };
  const regel = (t, n) => kijk && plekken[n + 1] ? h('button', { class: 'regel', 'data-regel': n + 1, onclick: e => wijs(plekken[n + 1], e) }, t) : h('span', { class: 'regel' }, t || ' ');
  return h('div', { class: kijk ? null : 'zonder' }, kijk?.e, h('div', { class: 'lees' },
    h('small', {}, [SOORT[a.soort], datum(a.gebeurtenis || a.datum), plaats(a.plaats)].filter(Boolean).join(', ')), h('h1', {}, a.kort), a.uitleg && h('p', {}, a.uitleg), (a.vergissingen || []).map(q => h('p', { class: 'soft' }, `In de akte staat ${q.staat}; dat moet ${q.klopt} zijn.`)), h('h2', {}, 'Wie staan erin'),
    h('dl', {}, Object.entries(a.rollen).filter(([, r]) => Array.isArray(r) && r.length).map(([k, r]) => [h('dt', {}, VAK[k] || k), h('dd', {}, r.map(x => h('div', {}, persoonLink(x.persoon, x.naam) || x.naam, h('small', {}, [x.verband, x.leeftijd && (/^\d+$/.test(x.leeftijd) ? x.leeftijd + ' jaar' : x.leeftijd), x.beroep, x.woonplaats].filter(Boolean).join(', ')))))])),
    a.kantlijn && [h('h2', {}, 'In de kantlijn'), h('p', {}, a.kantlijn)], a.tekst && [h('h2', {}, 'Zo staat het er'), kijk && a.plekken && h('small', {}, 'Klik op een regel om hem op het blad te zien.'), h('div', { class: 'lett' }, a.tekst.split('\n').map(regel))],
    h('h2', {}, 'Waar dit ligt'), h('p', {}, [v.archief, v.toegang && 'toegang ' + v.toegang, v.inventaris && 'nummer ' + v.inventaris, v.blad && 'blad ' + v.blad, v.beeld && 'beeld ' + v.beeld, v.aktenummer && 'akte ' + v.aktenummer].filter(Boolean).join(', ')),
    /^https?:/.test(v.link || '') && h('p', {}, h('a', { href: v.link, target: '_blank', rel: 'noopener noreferrer' }, 'Bekijk bij het archief'))));
}
const plek = k => [h('h1', {}, plaats(k)), [...(PLEK[k] || [])].map(i => P[i] ? persoonRij(i) : akteRij(i))];
const inhoud = b => b === 'over' ? over() : P[b] ? persoon(b) : b?.startsWith('plaats:') && G.plaatsen[b.slice(7)] ? plek(b.slice(7)) : null;
const sluit = a => h('a', { class: 'x', href: naar(a.v, a.x), 'aria-label': 'Sluiten' }, '×');

let vorig = null;
function opnieuw(blijf) { const y = scrollY; vorig = null; toon(); if (blijf) scrollTo(0, y); }
function toon() {
  const a = adres(), sleutel = a.v + '/' + (a.x || '') + [...kies];
  if (sleutel !== vorig) { $('#balk').replaceChildren(); $('#scherm').replaceChildren(...[SCHERM[a.v](a.x)].flat(9).filter(Boolean)); $('#balk').hidden = !$('#balk').children.length; scrollTo(0, 0); vorig = sleutel; }
  $('#menu').replaceChildren(...Object.keys(NAAM).map(v => h('a', { href: naar(v), 'aria-current': v === a.v || (v === 'waaier' && a.v === 'boom') ? 'page' : null }, NAAM[v])));
  $('#takken').hidden = a.v === 'verhaal' || a.v === 'boom' || TAK.filter(q => q.id).length < 2;
  $('#takken').replaceChildren(h('button', { 'aria-pressed': String(!kies.size), onclick: () => { kies.clear(); toon(); } }, 'Alle'), ...TAK.filter(q => q.id).map(q => h('button', { 'aria-pressed': String(kies.has(q.k)), onclick: () => { kies.has(q.k) ? kies.delete(q.k) : kies.add(q.k); toon(); } }, h('span', { class: 'stip', style: `background:var(--t${q.k})` }), q.naam)));
  const w = $('#paneel'), i = inhoud(a.b), d = $('#akte'); w.hidden = !i; d.hidden = !A[a.b];
  if (i) { w.replaceChildren(sluit(a), ...[i].flat(9).filter(Boolean)); w.scrollTo(0, 0); }
  if (A[a.b]) { const k = akte(a.b); k.prepend(sluit(a)); d.replaceChildren(k); }
}
$('#akte').addEventListener('click', e => { if (e.target.id === 'akte') { const a = adres(); location.hash = naar(a.v, a.x); } });
addEventListener('hashchange', toon);
addEventListener('keydown', e => { if (e.key === 'Escape') { const a = adres(); if (a.b) location.hash = naar(a.v, a.x); } });
const plat = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
function zoek() {
  const q = plat($('#zoek').value.trim()), d = $('#gevonden'), w = q.split(/\s+/);
  if (q.length < 2) { d.hidden = true; return; }
  const past = t => w.every(x => plat(t).includes(x));
  const deel = (kop, l) => l.length ? [h('small', { class: 'kop' }, kop), ...l.slice(0, 12), l.length > 12 && h('small', { class: 'kop' }, `en nog ${l.length - 12}`)] : [];
  const mens = Object.keys(P).filter(i => past(P[i].naam + ' ' + (P[i].roepnaam || ''))), plek = Object.keys(PLEK).filter(k => past(plaats(k)));
  const ak = Object.keys(A).filter(i => past([A[i].kort, SOORT[A[i].soort], plaats(A[i].plaats), jaar(A[i].datum) || '', ...regels(A[i]).map(([, x]) => x.naam)].join(' ')));
  const r = [...deel('Mensen', mens.map(i => persoonRij(i))), ...deel('Plaatsen', plek.map(k => h('a', { class: 'rij', href: open('plaats:' + k) }, plaats(k)))), ...deel('Akten', ak.map(akteRij))].filter(Boolean);
  d.replaceChildren(...(r.length ? r : [h('p', { style: 'margin:8px 10px' }, 'Niets gevonden.')])); d.hidden = false;
}
$('#zoek').addEventListener('input', zoek);
$('.zoek').addEventListener('keydown', e => {
  const l = [...document.querySelectorAll('#gevonden a')], n = l.indexOf(document.activeElement);
  if (e.key === 'ArrowDown' && l.length) { e.preventDefault(); l[(n + 1) % l.length].focus(); }
  if (e.key === 'ArrowUp' && l.length) { e.preventDefault(); n < 1 ? $('#zoek').focus() : l[n - 1].focus(); }
  if (e.key === 'Enter' && e.target.id === 'zoek' && l.length) l[0].click();
});
addEventListener('click', e => { if (e.target.closest('#gevonden a') || !e.target.closest('.zoek')) $('#gevonden').hidden = true; });
document.title = $('#titel').textContent = G.titel;
$('#over').addEventListener('click', () => location.hash = open('over'));
toon();
