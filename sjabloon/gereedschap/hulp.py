"""Kleine hulpjes: lege bestanden, namentoets, stand en opslag."""
import json, shutil, difflib
from kern import *


def _nieuw(map_, soort, letter, inhoud):
    m = Path(map_) / 'gegevens' / soort
    n = max([int(p.stem[1:]) for p in m.glob(letter + '*.json') if p.stem[1:].isdigit()] or [0]) + 1
    d = {'id': f'{letter}{n:04d}'} | inhoud
    pad = m / f'{d["id"]}.json'
    with open(pad, 'x', encoding='utf-8', newline='\n') as f: f.write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')     # 'x': nooit iets overschrijven
    print(pad); return d['id']


def leeg_persoon(voornamen='', tussenvoegsel='', achternaam='', leeft='onbekend', geslacht='onbekend'):
    return {'naam': {'voornamen': voornamen, 'tussenvoegsel': tussenvoegsel, 'achternaam': achternaam, 'roepnaam': ''}, 'ook_geschreven': [],
            'geslacht': geslacht, 'leeft': leeft, 'geboren': {}, 'overleden': {}, 'ouders': {}, 'beroepen': [], 'leven': ''}


def persoon(map_): _nieuw(map_, 'personen', 'p', leeg_persoon())


def akte(map_, soort=''):
    if soort not in ROLLEN: print('Kies een soort: ' + ', '.join(ROLLEN)); return 2
    _nieuw(map_, 'akten', 'a', {'soort': soort, 'datum': '', 'gebeurtenis': '', 'plaats': '',
        'vindplaats': {'archief': '', 'toegang': '', 'inventaris': '', 'blad': '', 'beeld': '', 'aktenummer': '', 'link': ''},
        'gezien': 'zoeklijst', 'scans': [], 'rollen': {v: 'VUL IN' for v in ROLLEN[soort]} | {'anderen': []}, 'kantlijn': 'VUL IN',
        'tekst': '', 'kort': '', 'uitleg': '', 'ontbreekt': {}, 'gelezen': None, 'nagekeken': None})


def namen(map_, bestand=''):
    """Een treffer is een aanwijzing, nooit een bewijs."""
    s = Stamboom(map_); regels = lees_csv(bestand or Path(map_) / 'onderzoek/leeswerk/namen.csv')
    lijkt = lambda a, b: difflib.SequenceMatcher(None, kaal(a), kaal(b)).ratio()
    vorm = [(i, n.split()[0], n.split()[-1], jaar((p.get('geboren') or {}).get('datum')), jaar((p.get('overleden') or {}).get('datum')))
            for i, p in s.personen.items() for n in [volle_naam(p)] + (p.get('ook_geschreven') or []) if len(n.split()) > 1]
    t = 0
    for r in regels:
        w = [x for x in r.get('naam', '').replace('[?]', '').split() if x]
        if not w: continue
        j, gezien = jaar(r.get('jaar')), set()
        for i, voor, achter, g, d in vorm:
            if i in gezien or lijkt(w[-1], achter) < .8 or (j and ((g and j < g) or (d and j > d + 60))): continue
            soort = 'PERSOON' if lijkt(w[0], voor) >= .7 else 'FAMILIE'
            gezien.add(i); t += 1
            zonder = '  (ouders nog open)' if not s.ouders(i) else ''
            print(f'{soort}  {r.get("boek")} {r.get("beeld")} akte {r.get("akte")} {r.get("rol")}: {r["naam"]} ~ {i} {volle_naam(s.personen[i])}{zonder}')
    print(f'{len(regels)} namen vergeleken, {t} aanwijzingen. Kijk elke aanwijzing na op de scan.')


def stand(map_):
    s = Stamboom(map_); pl = s.plekken(); eerst = s.inst.get('voorrang')
    takken = sorted((n for n in (range(4, 8) if any(k in pl for k in range(4, 8)) else (2, 3)) if n in pl), key=lambda n: pl[n] != eerst)
    diep = (takken[0].bit_length() if takken else 1)
    for t in takken:
        hier = {n: i for n, i in pl.items() if n.bit_length() >= diep and n >> (n.bit_length() - diep) == t}
        tel = {}
        for i in dict.fromkeys(hier.values()):
            for _, _, l, _ in s.ouders(i): tel[l] = tel.get(l, 0) + 1
        open_ = [i for i in dict.fromkeys(hier.values()) if len(s.ouders(i)) < 2]
        reden = {(r['kind'], r['ouder']): r['reden'] for r in s.open}
        print(f'\n{volle_naam(s.personen[pl[t]])}{" (voorrang)" if pl[t] == eerst else ""}: {len(set(hier.values()))} mensen, stappen: ' + (', '.join(f'{v} {k}' for k, v in sorted(tel.items())) or 'nog geen'))
        for i in open_:
            for r in ('vader', 'moeder'):
                if r not in {x[0] for x in s.ouders(i)}: print(f'   open: {r} van {volle_naam(s.personen[i])} ({i}): {reden.get((i, r), "nog geen reden opgeschreven")}')
    if s.wachtrij: print('\nHierna:'); [print(f'   {r.get("wat")}' + (f' ({r["wie"]})' if r.get('wie') else '')) for r in [r for r in s.wachtrij if not r.get('klaar')][:3]]
    a = s.akten.values(); n = sum(bool(x.get('nagekeken')) for x in a)
    print(f'\n{len(s.akten)} akten: {sum(x.get("gezien") == "scan" for x in a)} op de scan gelezen, {n} nagekeken door een ander.')


def opslag(map_):
    o = Stamboom(map_).inst.get('opslag_gb', {}); let, stop, vrij_min = o.get('let_op', 5), o.get('stop', 10), o.get('vrij_minstens', 20)
    tot = 0
    for d in sorted(Path(map_).iterdir()):
        n = sum(f.stat().st_size for f in d.rglob('*') if f.is_file()) if d.is_dir() else d.stat().st_size
        tot += n
        if n > 1e6: print(f'{n / 1e9:8.2f} GB  {d.name}')
    if re.search(r'onedrive|dropbox|icloud|google drive|creative cloud', str(Path(map_).resolve()), re.I): print('LET OP: deze map staat in een cloudmap. Alle scans gaan dan naar die cloud. Verplaats hem liever.')
    site = sum(f.stat().st_size for f in (Path(map_) / 'site').rglob('*') if f.is_file()) / 1e6; print(f'de app zelf: {site:.1f} MB')
    vrij = shutil.disk_usage(map_).free / 1e9; tot /= 1e9
    s = 'STOP: eerst opruimen of overleggen' if tot > stop or vrij < vrij_min else 'LET OP: bijna vol' if tot > let else 'goed'
    log = Path(map_) / 'onderzoek/opslag.csv'; nu = datetime.datetime.now()
    for dagen, naam in ((1, 'een dag'), (7, 'een week')):
        oud = [r for r in lees_csv(log) if (nu - datetime.datetime.fromisoformat(r['tijd'])).days >= dagen]
        if oud: print(f'groei in {naam}: {tot - float(oud[-1]["gb"]):+.2f} GB')
    if not log.exists(): log.write_text('tijd;gb;vrij\n', encoding='utf-8')
    with open(log, 'a', encoding='utf-8') as f: f.write(f'{nu:%Y-%m-%dT%H:%M:%S};{tot:.3f};{vrij:.0f}\n')
    print(f'samen {tot:.2f} GB (stop bij {stop}), vrij op de schijf {vrij:.0f} GB (minstens {vrij_min}): {s}')
    return 2 if s[0] == 'S' else 0
