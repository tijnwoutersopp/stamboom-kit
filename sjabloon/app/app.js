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
    const w = p.naam.split(' '), delen = hoog < 9 ? [] : hoog < 25 ? [w[0]] : [w[0], w.length < 2 ? '' : w.slice(1).filter((q, k) => /^[a-z]/.test(q) || k === w.length - 2).join(' ')];
    const maat = Math.min(15, hoog / 1.5, ...delen.filter(Boolean).map(q => ruim / q.length / .54));
    delen.forEach((t, k) => svg.append(s('text', { transform: `translate(${x} ${y}) rotate(${draai})`, y: (k - (delen.length - 1) / 2) * maat * 1.2, 'font-size': maat.toFixed(1), opacity: aan ? null : .35 }, t)));
  }
  const smal = innerWidth < 760, H = hoogst + laag, k = Math.min((innerWidth - 40) / (2 * breed), (innerHeight - (smal ? 270 : 230)) / H);
  const v = { x: 0, y: (laag - hoogst) / 2 - (smal ? 0 : 25) / k, w: innerWidth / k, h: innerHeight / k };
  $('#balk').replaceChildren(weergave('waaier'), ...beweeg(svg, v, null, v.w / 25, v.w * 2));
  return [uitleg(), h('div', { class: 'waaier' }, svg)];
}
function boom(x) {
  const start = P[x] ? x : G.midden[0], B = 124, H = 52, KOL = 140, RIJ = 108, diep = 3, br = 2 ** diep * KOL, ho = diep * RIJ + H + 30, doos = h('div', { class: 'boom' }), svg = s('svg', { width: br, height: ho });
  const mx = (g, k) => (k + .5) * 2 ** (diep - g) * KOL, top = g => ho - H - g * RIJ;
  doos.style.cssText = `width:${br}px;height:${ho}px`; doos.append(svg);
  const zet = (i, g, k, kindId, label) => {
    const m = mx(g, k), y = top(g), p = P[i], plek = `left:${m - B / 2}px;top:${y}px;`;
    if (g) svg.append(s('path', { class: label, 'data-van': kindId, 'data-naar': i || '', d: `M${mx(g - 1, k >> 1)} ${top(g - 1)}V${top(g - 1) - 26}H${m}V${y + H}`, style: i ? null : 'opacity:.3' }));
    if (!p) { doos.append(h('div', { class: 'vak leeg', style: plek }, 'Nog niet bekend')); return; }
    const heel = !g && G.midden.includes(i);
    doos.append(h('a', { class: 'vak' + (heel ? ' midden' : ''), href: open(i), 'data-p': i, style: plek + (heel ? '' : `background:color-mix(in srgb,${kleur(i)} ${(STERK[label] || 1) * 100}%,#fff)`) }, h('span', {}, heel ? G.midden.map(q => P[q].naam.split(' ')[0]).join(', ') : p.naam), h('small', {}, jaren(p))));
    const op = Object.keys(p.ouders).length;
    if (g === diep) { if (op) doos.append(h('a', { class: 'meer', href: naar('boom', i), 'aria-label': 'Verder met de ouders van ' + p.naam, style: `left:${m - 13}px;top:${y - 30}px` }, '+')); return; }
    if (op || !p.leeft) ['vader', 'moeder'].forEach((r, q) => zet(p.ouders[r]?.id, g + 1, 2 * k + q, i, p.ouders[r]?.label));
  };
  zet(start, 0, 0);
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
function akten(x) {
  const ids = Object.keys(A).sort(opJaar(i => A[i].datum || '')).filter(i => mee(akteTak(i))), soorten = [...new Set(Object.values(A).map(a => a.soort))].sort();
  $('#balk').replaceChildren(h('select', { 'aria-label': 'Soort', onchange: e => location.hash = naar('akten', e.target.value) }, h('option', { value: '' }, 'Alle soorten'), soorten.map(q => h('option', { value: q, selected: q === x }, SOORT[q]))));
  return h('div', { class: 'blad breed' }, h('div', { class: 'galerij' }, ids.filter(i => !x || A[i].soort === x).map((i, n) => { const a = A[i], f = a.scans?.[0]?.bestand;
    return h('a', { href: open(i), class: f ? null : 'tekst', style: `--d:${[-.6, .5, -.3, .8][n % 4]}deg` }, f ? h('img', { src: 'scans/' + f, alt: a.kort }) : h('b', {}, a.kort), h('small', {}, [SOORT[a.soort], datum(a.datum)].filter(Boolean).join(', ')), takjes(akteTak(i))); })));
}
function verhaal(x) {
  const tel = { n: 0 };
  if (x) requestAnimationFrame(() => document.getElementById('h-' + x)?.scrollIntoView());
  return h('article', { class: 'blad verhaal' }, h('h1', {}, G.titel), !G.verhaal.length && h('p', {}, 'Het verhaal komt later.'), G.verhaal.map((v, n) => [h('p', { class: 'hfd' }, `Hoofdstuk ${n + 1}, ${v.periode}`), h('h2', { id: 'h-' + v.id }, v.titel),
    v.delen.map(d => d.soort === 'beeld' ? A[d.akte]?.scans && h('figure', {}, h('a', { href: open(d.akte) }, h('img', { src: 'scans/' + A[d.akte].scans[0].bestand, alt: d.tekst })), h('figcaption', {}, d.tekst)) : h('p', { class: d.soort === 'toen' ? 'toen' : null }, tekst(d.stukken, tel)))]));
}
const SCHERM = { waaier, boom, akten, tijdlijn, kaart, verhaal }, NAAM = { waaier: 'Stamboom', akten: 'Akten', tijdlijn: 'Tijdlijn', kaart: 'Kaart', verhaal: 'Verhaal' };

/* --- paneel --- */
function persoon(i) {
  const p = P[i], tel = { n: 0 }, uit = [h('h1', {}, p.naam), h('div', {}, takjes(takVan(i)))];
  if (p.leeft) return [...uit, familie(i)];
  if (p.portret) uit.push(h('figure', {}, h('img', { src: 'scans/' + p.portret.bestand, alt: p.naam })));
  const feit = k => [datum(p[k].datum), plaats(p[k].plaats)].filter(Boolean).join(', ');
  const f = [[p.geboren.gedoopt ? 'Gedoopt' : 'Geboren', feit('geboren')], ['Overleden', feit('overleden')], ['Werk', (p.beroepen || []).join(', ')], ['Roepnaam', p.roepnaam]].filter(q => q[1]);
  uit.push(h('dl', {}, f.map(([a, b]) => [h('dt', {}, a), h('dd', {}, b)])));
  if (p.leven?.length) uit.push(p.leven.map(a => h('p', {}, tekst(a, tel))));
  uit.push(familie(i));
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
function akte(i) {
  const a = A[i], v = a.vindplaats, scan = (a.scans || []).map(q => h('figure', { style: 'margin:0 0 18px' }, h('img', { src: 'scans/' + q.bestand, alt: q.bijschrift || a.kort, style: 'max-height:none', onclick: e => e.target.closest('.scan').classList.toggle('groot') }), q.bijschrift && h('figcaption', {}, q.bijschrift)));
  return h('div', { class: scan.length ? null : 'zonder' }, scan.length > 0 && h('div', { class: 'scan' }, scan), h('div', { class: 'lees' },
    h('small', {}, [SOORT[a.soort], datum(a.gebeurtenis || a.datum), plaats(a.plaats)].filter(Boolean).join(', ')), h('h1', {}, a.kort), a.uitleg && h('p', {}, a.uitleg), h('h2', {}, 'Wie staan erin'),
    h('dl', {}, Object.entries(a.rollen).filter(([, r]) => Array.isArray(r) && r.length).map(([k, r]) => [h('dt', {}, VAK[k] || k), h('dd', {}, r.map(x => h('div', {}, persoonLink(x.persoon, x.naam) || x.naam, h('small', {}, [x.verband, x.leeftijd && (/^\d+$/.test(x.leeftijd) ? x.leeftijd + ' jaar' : x.leeftijd), x.beroep, x.woonplaats].filter(Boolean).join(', ')))))])),
    a.kantlijn && [h('h2', {}, 'In de kantlijn'), h('p', {}, a.kantlijn)], a.tekst && [h('h2', {}, 'Zo staat het er'), h('p', { class: 'lett' }, a.tekst)],
    h('h2', {}, 'Waar dit ligt'), h('p', {}, [v.archief, v.toegang && 'toegang ' + v.toegang, v.inventaris && 'nummer ' + v.inventaris, v.blad && 'blad ' + v.blad, v.aktenummer && 'akte ' + v.aktenummer].filter(Boolean).join(', ')),
    /^https?:/.test(v.link || '') && h('p', {}, h('a', { href: v.link, target: '_blank', rel: 'noopener noreferrer' }, 'Bekijk bij het archief'))));
}
const plek = k => [h('h1', {}, plaats(k)), [...(PLEK[k] || [])].map(i => P[i] ? persoonRij(i) : akteRij(i))];
const inhoud = b => P[b] ? persoon(b) : b?.startsWith('plaats:') && G.plaatsen[b.slice(7)] ? plek(b.slice(7)) : null;
const sluit = a => h('a', { class: 'x', href: naar(a.v, a.x), 'aria-label': 'Sluiten' }, '×');

let vorig = null;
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
  const r = [...Object.keys(P).filter(i => past(P[i].naam + ' ' + (P[i].roepnaam || ''))).map(i => persoonRij(i)), ...Object.keys(PLEK).filter(k => past(plaats(k))).map(k => h('a', { class: 'rij', href: open('plaats:' + k) }, plaats(k), h('small', {}, 'plaats')))].slice(0, 30);
  d.replaceChildren(...(r.length ? r : [h('p', { style: 'margin:8px 10px' }, 'Niemand met deze naam.')])); d.hidden = false;
}
$('#zoek').addEventListener('input', zoek);
addEventListener('click', e => { if (e.target.closest('#gevonden a') || !e.target.closest('.zoek')) $('#gevonden').hidden = true; });
document.title = $('#titel').textContent = G.titel;
toon();
