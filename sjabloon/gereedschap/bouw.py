"""Maakt de app in de map site/ uit de gegevens. site/ nooit met de hand wijzigen.
Dit programma opent onderzoek/ niet voor teksten: wat daar staat, kan niet op het scherm komen."""
import json, shutil, hashlib, re
from kern import *
import verhaal as V


def gegevens(s):
    plekken = s.plekken()
    toon = {i: a for i, a in s.akten.items() if s.getoond(a)}
    P = {}
    for pid, p in s.personen.items():
        o = {r: {'id': i, 'label': l, 'akten': [a for a in ak if a in toon]} for r, i, l, ak in s.ouders(pid)}
        q = {'naam': volle_naam(p), 'geslacht': p.get('geslacht'), 'ouders': o}
        if s.telt_als_levend(pid): q['leeft'] = True
        else:
            for k in ('geboren', 'overleden'):
                x = p.get(k) or {}
                q[k] = {'datum': x.get('datum', ''), 'plaats': x.get('plaats', ''), 'gedoopt': x.get('soort') == 'gedoopt', 'akten': [a for a in x.get('akten') or [] if a in toon]}
            q |= {k: p[k] for k in ('beroepen', 'portret') if p.get(k)}
            q['roepnaam'] = p['naam'].get('roepnaam', '')
            q['leven'] = [V.stukken(a) for a in re.split(r'\n\s*\n', p.get('leven') or '') if a.strip()]
        P[pid] = q
    A = {}
    for aid, a in toon.items():
        rollen = {v: r if isinstance(r, str) else [{k: x[k] for k in ('naam', 'persoon', 'leeftijd', 'beroep', 'woonplaats', 'tekent', 'verband') if x.get(k)} for x in r]
                  for v, r in a['rollen'].items()}
        A[aid] = {k: a[k] for k in ('soort', 'datum', 'gebeurtenis', 'plaats', 'scans', 'kort', 'uitleg', 'tekst', 'plekken') if a.get(k)} | {
            'rollen': rollen, 'kantlijn': '' if a.get('kantlijn') == 'geen' else a.get('kantlijn', ''),
            'vergissingen': [{k: v[k] for k in ('staat', 'klopt')} for v in a.get('vergissingen') or []],
            'vindplaats': {k: v for k, v in (a.get('vindplaats') or {}).items() if v}}
    H = []
    for n, t in s.verhaal.items():
        h = V.lees(t)
        for d in h['delen']: d.pop('plat', None)
        H.append({'id': n} | h)
    return {'titel': s.inst.get('titel', 'Onze stamboom'), 'gemaakt': datetime.date.today().isoformat(), 'midden': s.inst['midden'], 'personen': P, 'akten': A, 'verhaal': H,
            'plaatsen': s.plaatsen, 'wereld': s.wereld, 'plekken': {str(n): i for n, i in plekken.items()}}


def bouw(s, uit=None):
    uit = Path(uit or s.map / 'site')
    if uit.exists():
        if not (uit / 'gegevens.js').exists() and any(uit.iterdir()): raise SystemExit(f'{uit} bestaat al en is niet door dit programma gemaakt. Er is niets gewijzigd.')
        shutil.rmtree(uit)
    uit.mkdir(parents=True)
    G = gegevens(s)
    for f in (s.map / 'app').iterdir():
        if f.is_file(): shutil.copy2(f, uit / f.name)
    (uit / 'gegevens.js').write_text('window.G=' + json.dumps(G, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + ';\n', encoding='utf-8')
    nodig = {f['bestand'] for a in G['akten'].values() for f in a.get('scans', [])} | {p['portret']['bestand'] for p in G['personen'].values() if p.get('portret')}
    for f in nodig:
        (uit / 'scans' / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(s.map / 'scans' / f, uit / 'scans' / f)
    # Het nummer achter ?v= komt van de inhoud: een browser toont zo nooit een oude versie.
    h = (uit / 'index.html').read_text(encoding='utf-8')
    h = re.sub(r'(src|href)="([\w.]+\.(?:js|css))"', lambda m: f'{m[1]}="{m[2]}?v={hashlib.sha256((uit / m[2]).read_bytes()).hexdigest()[:8]}"', h)
    (uit / 'index.html').write_text(h, encoding='utf-8')
    lek = [volle_naam(s.personen[i]) for i in s.personen if s.telt_als_levend(i) and set(G['personen'][i]) - {'naam', 'geslacht', 'ouders', 'leeft'}]
    if lek: raise SystemExit('Gegevens van levende mensen in de app: ' + ', '.join(lek))
    return G
