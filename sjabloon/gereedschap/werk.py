"""Hulpjes voor het dagelijkse werk. Wissen doet alleen --wis, en alleen in onderzoek/werk/ of bij eigen testbrowsers."""
import json, csv, os, subprocess, sys, zipfile, urllib.request, urllib.error, difflib, re
from kern import *
import beeld, hulp, verhaal as V


def _schrijf(pad, d): Path(pad).write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
def _akte(map_, aid): p = Path(map_) / 'gegevens/akten' / f'{aid}.json'; return p, json.loads(p.read_text(encoding='utf-8'))
def _erbij(pad, *w):
    with open(pad, 'a', encoding='utf-8', newline='') as f: csv.writer(f, delimiter=';', lineterminator='\n').writerow(w)
def _vandaag(): return datetime.date.today().isoformat()


def plek(map_, aid='', *a):
    """plek a0001                  maakt een hulpblad met meetlat
plek a0001 gelijk 20 80    regels gelijk verdeeld; 20 en 80 zijn het midden van de eerste en laatste regel, in procenten
plek a0001 1:1@20.5 2:1@24 regel:scan@midden, zoals het hulpblad het geeft. Achteraan mag x=8 b=84 (links en breedte)
plek a0001 gezien <wie>    op het hulpblad bekeken: elk blauw vak ligt om de regel met dezelfde woorden"""
    if not aid: print(plek.__doc__); return 2
    pad, d = _akte(map_, aid); r = beeld.regels(d)
    if not r or not d.get('scans'): print('Deze akte heeft nog geen tekst of scan.'); return 1
    if a and a[0] == 'gezien':
        if len(a) < 2 or not d.get('plekken'): print('Zeg wie gekeken heeft, en zet eerst de plekken.'); return 1
        d['plekken_gezien'] = {'door': ' '.join(a[1:]), 'op': _vandaag(), 'stempel': beeld.stempel_gezien(d)}; _schrijf(pad, d); print('Vastgelegd.'); return 0
    if a:
        opt = dict(q.split('=') for q in a if '=' in q); a = [q for q in a if '=' not in q]; x, b = float(opt.get('x', 5)), float(opt.get('b', 90))
        if a[0] == 'gelijk':
            y0, y1, sc = float(a[1]), float(a[2]), int(a[3]) if len(a) > 3 else 1
            m = [(n, sc, y0 + (y1 - y0) * i / max(1, len(r) - 1)) for i, (n, _) in enumerate(r)]
        else: m = [(int(q.split(':')[0]), int(q.split(':')[1].split('@')[0]), float(q.split('@')[1])) for q in a]
        per = {}
        for n, sc, y in m: per.setdefault(sc, []).append(y)
        uit = []
        for n, sc, y in m:
            buur = [abs(y - z) for z in per[sc] if z != y]; h = min(12, min(buur, default=6))
            y0 = max(0, y - h / 2); uit.append({'regel': n, 'scan': sc, 'x': x, 'y': round(y0, 2), 'b': b, 'h': round(min(h, 100 - y0), 2)})
        d['plekken'] = uit; d['plekken_stempel'] = beeld.stempel_plek(map_, d); _schrijf(pad, d)
        print(f'{len(uit)} van {len(r)} regels hebben een plek. Kijk op het hulpblad of onder elk blauw vak dezelfde woorden staan als erin. Klopt alles: python doen.py plek {aid} gezien <wie>')
    print(beeld.pagina(map_, aid, d)); return 0


def nagekeken(map_, aid='', *wie):
    """nagekeken a0001 <wie>       alleen na het vergelijken met de scan, en nooit door de lezer zelf"""
    if not aid or not wie: print(nagekeken.__doc__); return 2
    pad, d = _akte(map_, aid); wie = ' '.join(wie)
    if wie == (d.get('gelezen') or {}).get('door'): print('De lezer kan zichzelf niet nakijken.'); return 1
    d['nagekeken'] = {'door': wie, 'op': _vandaag(), 'stempel': beeld.stempel(d)}; _schrijf(pad, d); print(f'{aid}: nagekeken door {wie}.'); return 0


def blind(map_, aid='', *a):
    """blind a0001 5 30 60 8       alleen dit stuk van de scan (links, boven, breed, hoog in procenten; eventueel scannummer), zonder namen of verwachting"""
    if len(a) < 4: print(blind.__doc__); return 2
    _, d = _akte(map_, aid); x, y, b, h = map(float, a[:4]); f = d['scans'][int(a[4]) - 1 if len(a) > 4 else 0]['bestand']
    m = Path(map_) / 'onderzoek/werk'; m.mkdir(parents=True, exist_ok=True); doel = m / f'blind-{len(list(m.glob("blind-*.html"))) + 1}.html'
    doel.write_text(f'''<!doctype html><meta charset="utf-8"><title>Wat staat hier?</title><body style="font:16px sans-serif;margin:16px"><p>Wat staat hier? Schrijf letter voor letter op wat je ziet. Onzeker: [?]. Geef ook je tweede keus.</p>
<div style="position:relative;overflow:hidden;width:1200px"><img src="../../scans/{f}" style="display:block;width:{100 / b * 100}%;margin-left:{-x / b * 100}%" onload="const d=this.parentNode,H=this.offsetHeight;d.style.height=H*{h / 100}+'px';this.style.marginTop=-H*{y / 100}+'px'"></div>''', encoding='utf-8')
    print(f'{doel}\nGeef dit aan een verse lezer. Zeg niet welke naam je verwacht.'); return 0


def _scans(s): return [f.relative_to(s.map / 'scans').as_posix() for f in sorted((s.map / 'scans').rglob('*')) if f.is_file() and not f.name.startswith('.')]
def _leesstand(s):
    log = {r.get('bestand'): r.get('hoe') for r in s.leeslog}; akte = {f.get('bestand') for a in s.akten.values() for f in a.get('scans') or []}
    por = {(p.get('portret') or {}).get('bestand') for p in s.personen.values()}
    return {f: log.get(f) or ('portret' if f in por else 'alleen onze akte' if f in akte else 'niet gelezen') for f in _scans(s)}


def leesstand(map_):
    """Per scan: hoe ver is hij gelezen? Een akte in de app betekent niet dat het hele blad gelezen is."""
    st = _leesstand(Stamboom(map_)); tel = {}
    for v in st.values(): tel[v] = tel.get(v, 0) + 1
    print(f'{len(st)} scans: ' + (', '.join(f'{n} {k}' for k, n in sorted(tel.items(), key=lambda q: -q[1])) or 'nog geen'))
    for f, v in st.items():
        if v == 'niet gelezen': print('   ', f)
    return 0


def leeslijst(map_, per='25'):
    """leeslijst [25]              verdeelt ongelezen scans in pakketten voor lezers"""
    s = Stamboom(map_); st = [f for f, v in _leesstand(s).items() if v in ('niet gelezen', 'alleen onze akte', 'deels')]; doel = s.map / 'onderzoek/leeswerk/leeslijst.csv'
    with open(doel, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter=';', lineterminator='\n'); w.writerow(('pakket', 'bestand'))
        for n, x in enumerate(st): w.writerow((n // int(per) + 1, x))
    print(f'{len(st)} scans in {-(-len(st) // int(per))} pakketten: {doel}'); return 0


def _gaten(s):
    """(persoon, wat) voor akten die er zouden moeten zijn."""
    uit = []
    getrouwd = {x.get('persoon') for a in s.akten.values() if a.get('soort') in ('huwelijk', 'ondertrouw') for v, x in s.namen_in(a) if v in ('bruid', 'bruidegom')}
    kinderen = s.kinderen()
    for i, p in s.personen.items():
        if p.get('leeft') != 'nee': continue
        for veld, wat in (('geboren', 'geboorte of doop'), ('overleden', 'overlijden of begraven')):
            if not (p.get(veld) or {}).get('akten'): uit.append((i, wat))
        if i in kinderen and i not in getrouwd: uit.append((i, 'huwelijk'))
    return uit


def gaten(map_):
    """Welke akten zouden er moeten zijn, maar missen we nog?"""
    s = Stamboom(map_); g = _gaten(s); gezocht = ' '.join(kaal(r.get('vraag')) for r in s.zoeklog)
    for i, w in g: print(f'{i} {volle_naam(s.personen[i])}: {w}' + ('   (naam komt voor in het zoeklog)' if kaal(volle_naam(s.personen[i])) in gezocht else ''))
    print(f'{len(g)} akten ontbreken.'); return 0


def bewijs(map_):
    """Hoeveel losse akten dragen elke stap naar een ouder? Zwakste bovenaan."""
    s = Stamboom(map_); r = []
    for i in s.personen:
        for rol, o, l, ak in s.ouders(i):
            n = len({tuple((s.akten[a].get('vindplaats') or {}).get(k) for k in ('archief', 'toegang', 'inventaris', 'aktenummer')) for a in ak if a in s.akten and s.bewijst(s.akten[a], i, o)})
            r.append((l == 'familie', n, f'{l:15}{n} akten  {volle_naam(s.personen[i])} -> {rol} {volle_naam(s.personen.get(o, {}))}'))
    for x in sorted(r): print(x[2])
    return 0


def klikbaar(map_):
    """Namen in het verhaal die nog niet klikbaar zijn. Voorstel: kijk zelf of het deze persoon is."""
    s = Stamboom(map_); t = 0
    for h, tekst in s.verhaal.items():
        kaal_ = V.STUK.sub(' ', tekst)
        for i, p in s.personen.items():
            n = volle_naam(p)
            if len(n.split()) > 1 and n in kaal_ and f'({i})' not in tekst: print(f'{h}: {n} -> [{n}]({i})'); t += 1
    print(f'{t} voorstellen.'); return 0


def vraag(map_, *w):
    """vraag "..."                 kijkt eerst of het al gevraagd is
vraag 3 antwoord "..."      legt het antwoord op regel 3 vast"""
    s = Stamboom(map_); pad = s.map / 'onderzoek/vragen.csv'
    if len(w) == 3 and w[1] == 'antwoord':
        r = list(csv.reader(open(pad, encoding='utf-8', newline=''), delimiter=';')); n = int(w[0]); r[n - 1] = [r[n - 1][0], r[n - 1][1], w[2], _vandaag()]
        with open(pad, 'w', encoding='utf-8', newline='') as f: csv.writer(f, delimiter=';', lineterminator='\n').writerows(r)
        print('Vastgelegd.'); return 0
    if w:
        q = ' '.join(w)
        for n, r in enumerate(s.vragen, 2):
            if difflib.SequenceMatcher(None, kaal(q), kaal(r.get('vraag'))).ratio() > .75: print(f'Al gevraagd (regel {n}, {r.get("datum")}): {r.get("vraag")}\nAntwoord: {r.get("antwoord") or "nog geen"}'); return 1
        _erbij(pad, _vandaag(), q, '', ''); print('Op de lijst gezet.'); return 0
    for n, r in enumerate(s.vragen, 2):
        if not r.get('antwoord'): print(f'regel {n}: {r.get("vraag")}')
    return 0


def les(map_, *w):
    """les "wat ging er mis" "wat het kostte" "hoe opgelost" "naam van de controle"      zonder controle blijft de les open"""
    s = Stamboom(map_)
    if not w: 
        for r in s.lessen: print(f'{r.get("datum")}  {r.get("les")}  -> {r.get("controle") or "NOG GEEN CONTROLE"}')
        return 0
    w = list(w) + [''] * (4 - len(w)); _erbij(s.map / 'onderzoek/lessen.csv', _vandaag(), *w[:4])
    print('Vastgelegd.' + ('' if w[3] else ' Welke controle voorkomt dit voortaan? Bouw hem in gereedschap/extra.py en zet de naam erbij.')); return 0


def opruimen(map_, *a):
    """opruimen [--wis]            werkbestanden in onderzoek/werk/ die nergens genoemd worden"""
    m = Path(map_) / 'onderzoek/werk'; t = ' '.join(f.read_text(encoding='utf-8', errors='ignore') for d in ('verslagen', 'notities') for f in (Path(map_) / 'onderzoek' / d).rglob('*.md'))
    weg = [f for f in m.rglob('*') if f.is_file() and f.name not in t] if m.is_dir() else []; mb = sum(f.stat().st_size for f in weg) / 1e6
    for f in weg:
        print('   ', f.relative_to(m).as_posix())
        if '--wis' in a: f.unlink()
    print(f'{len(weg)} werkbestanden, {mb:.1f} MB: ' + ('gewist.' if '--wis' in a else 'niets gewist. Weg ermee? Voeg --wis toe.')); return 0


def browsers(map_, *a):
    """browsers [--wis]            testbrowsers van dit pakket die zijn blijven hangen"""
    if os.name == 'nt': c = ['powershell', '-NoProfile', '-Command', "Get-CimInstance Win32_Process -Filter \"name='chrome.exe' or name='msedge.exe'\" | ForEach-Object { \"$($_.ProcessId) $($_.CommandLine)\" }"]
    else: c = ['ps', '-axo', 'pid=,command=']
    r = subprocess.run(c, capture_output=True, text=True, errors='ignore').stdout.splitlines()
    pid = [x.split()[0] for x in r if '--headless' in x and 'stamboomtest-' in x and '--type=' not in x]
    for p in pid:
        if '--wis' in a: subprocess.run(['taskkill', '/F', '/T', '/PID', p] if os.name == 'nt' else ['kill', p], capture_output=True)
    print(f'{len(pid)} testbrowsers' + (' gesloten.' if '--wis' in a else '. Loopt er geen test? Sluit ze met --wis.' if pid else '.')); return 0


def bewaar(map_):
    """Een reservekopie van gegevens en onderzoek, zonder scans."""
    m = Path(map_); doel = m / 'reserve' / f'{datetime.datetime.now():%Y-%m-%d-%H%M%S}.zip'; doel.parent.mkdir(exist_ok=True); n = 0
    with zipfile.ZipFile(doel, 'x', zipfile.ZIP_DEFLATED) as z:
        for f in [*(m / 'gegevens').rglob('*'), *(m / 'onderzoek').rglob('*'), *m.glob('*.md'), m / 'instellingen.json']:
            if f.is_file() and 'werk' not in f.relative_to(m).parts: z.write(f, f.relative_to(m).as_posix()); n += 1
    print(f'{n} bestanden bewaard in {doel}'); return 0


def helpers(map_, minuten='30'):
    """Elke helper heeft een eigen map onder onderzoek/verslagen/ en schrijft als laatste klaar.md."""
    import time
    v = Path(map_) / 'onderzoek/verslagen'; mappen = sorted(f for f in v.iterdir() if f.is_dir()) if v.is_dir() else []
    for m in mappen:
        t = max([f.stat().st_mtime for f in m.rglob('*') if f.is_file()] or [m.stat().st_mtime]); oud = (time.time() - t) / 60
        print(f'{"KLAAR, nakijken en nieuw werk geven" if (m / "klaar.md").is_file() else "STIL, kijk wat er is" if oud > float(minuten) else "bezig"}: {m.name}, laatste wijziging {oud:.0f} minuten geleden')
    if not mappen: print('Er zijn geen helpers met een eigen map in onderzoek/verslagen/.')
    return 0


def dicht(map_, url=''):
    """dicht https://...           kijkt of de website zonder inlog echt niets laat zien"""
    if not re.match(r'https?://', url): print(dicht.__doc__); return 2
    class Niet(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a): return None
    op, fout = urllib.request.build_opener(Niet), 0
    scans = [f.relative_to(Path(map_) / 'site').as_posix() for f in (Path(map_) / 'site/scans').rglob('*') if f.is_file()][:1] if (Path(map_) / 'site/scans').is_dir() else []
    for p in ['', 'index.html', 'gegevens.js', 'app.js', *scans]:
        try: c = op.open(url.rstrip('/') + '/' + p, timeout=20).status
        except urllib.error.HTTPError as e: c = e.code
        except OSError as e: print(f'STORING  /{p}: {e}'); fout = 1; continue
        ok = c in (301, 302, 303, 307, 308, 401, 403); fout |= not ok; print(f'{"dicht" if ok else "OPEN "}  {c}  /{p}')
    print('Alles is dicht.' if not fout else 'NIET GOED: haal de site meteen van internet en zet eerst de inlog aan.'); return int(bool(fout))
