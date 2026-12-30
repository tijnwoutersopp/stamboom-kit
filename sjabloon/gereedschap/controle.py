"""Controleert alle gegevens. Een FOUT houdt het bouwen van de app tegen; LET OP is iets om naar te kijken.
Elke fout die ooit door de controles glipte, krijgt hier een nieuwe regel."""
import re, hashlib, difflib, itertools
from kern import *
import verhaal as V, werktaal, extra

VAK_PERSOON = {'id', 'naam', 'geslacht', 'leeft', 'geboren', 'overleden', 'ouders', 'beroepen', 'leven', 'ook_geschreven', 'portret'}
VAK_AKTE = {'id', 'soort', 'datum', 'gebeurtenis', 'plaats', 'vindplaats', 'scans', 'gezien', 'rollen', 'kantlijn', 'tekst', 'kort',
            'uitleg', 'gelezen', 'nagekeken', 'verborgen', 'levenden_nagekeken',
            'ontbreekt', 'plekken', 'plekken_stempel', 'plekken_gezien', 'vergissingen'}
VAK_NAAM = {'naam', 'persoon', 'leeftijd', 'beroep', 'woonplaats', 'tekent', 'verband', 'kind_van'}
UITKOMST = {'gevonden', 'niet gevonden', 'deels', 'uitgesteld', 'geweigerd', 'storing'}
HOE = {'heel', 'deels', 'leeg', 'onleesbaar', 'overgeslagen'}
ZOEKSITES = re.compile(r'openarch|wiewaswie|geneanet|myheritage|ancestry|genealogieonline|familysearch\.org/tree', re.I)
NU = datetime.date.today().year


def controleer(s):
    """Geeft een lijst (zwaarte, code, plek, uitleg)."""
    uit = [('FOUT', *f) for f in s.leesfouten]
    fout = lambda code, plek, t: uit.append(('FOUT', code, plek, t))
    let = lambda code, plek, t: uit.append(('LET OP', code, plek, t))
    P, A = s.personen, s.akten
    wie = lambda i: f'{i} {volle_naam(P[i])}' if i in P else i

    def plaats(p, plek):
        if p and p not in s.plaatsen: fout('plaats', plek, f'plaats "{p}" staat niet in plaatsen.json')

    # --- instellingen en plaatsen ---
    midden = s.inst.get('midden') or []
    if not midden: fout('midden', 'instellingen.json', 'er staat niemand in het midden')
    for m in midden:
        if m not in P: fout('midden', 'instellingen.json', f'{m} bestaat niet')
    if len({tuple(o[1] for o in s.ouders(m)) for m in midden if m in P}) > 1:
        fout('midden', 'instellingen.json', 'de mensen in het midden moeten dezelfde ouders hebben')
    v = s.inst.get('voorrang')
    if v and v not in P: fout('midden', 'instellingen.json', f'de lijn met voorrang ({v}) bestaat niet')
    for k, pl in s.plaatsen.items():
        if not isinstance(pl, dict) or not pl.get('naam') or not all(isinstance(pl.get(x), (int, float)) for x in ('lat', 'lon')) \
                or not (-90 <= pl['lat'] <= 90 and -180 <= pl['lon'] <= 180):
            fout('plaats', k, 'heeft een naam, lat en lon nodig')

    # --- personen ---
    kinderen = s.kinderen()
    afgewezen = {(r.get('kind'), r.get('ouder')) for r in s.afgewezen}
    openplek = {(r.get('kind'), r.get('ouder')) for r in s.open if r.get('reden')}
    for pid, p in P.items():
        for k in set(p) - VAK_PERSOON: fout('onbekend-vak', wie(pid), f'het vak "{k}" bestaat niet. Notities horen in onderzoek/notities/{pid}.md')
        if not volle_naam(p) or volle_naam(p) == 'Naam onbekend': let('naam', pid, 'er is nog geen naam ingevuld')
        if p.get('leeft') not in ('ja', 'nee', 'onbekend'): fout('leeft', wie(pid), 'vul in: ja, nee of onbekend')
        if p.get('geslacht') not in ('man', 'vrouw', 'onbekend'): fout('geslacht', wie(pid), 'vul in: man, vrouw of onbekend')
        g, d = p.get('geboren') or {}, p.get('overleden') or {}
        for naam, x in (('geboren', g), ('overleden', d)):
            if not datum_goed(x.get('datum', '')): fout('datum', wie(pid), f'{naam}: "{x.get("datum")}" is geen goede datum')
            plaats(x.get('plaats'), wie(pid))
        if p.get('leeft') == 'ja':
            for k in ('geboren', 'overleden', 'beroepen', 'leven', 'portret'):
                if p.get(k): fout('levend', wie(pid), f'van iemand die leeft bewaren we alleen de naam; haal "{k}" weg')
        if p.get('leeft') == 'nee' and not (d.get('datum') or d.get('akten') or d.get('volgens_familie') or (jaar(g.get('datum')) and jaar(g['datum']) < NU - 110)):
            fout('leeft', wie(pid), 'staat op overleden, maar nergens blijkt dat uit. Zet leeft op "onbekend", of volgens_familie op true')
        for r, oid, label, akten in s.ouders(pid):
            stap = f'{wie(pid)} -> {r} {wie(oid)}'
            if oid not in P: fout('ouder', stap, 'deze ouder bestaat niet'); continue
            if P[oid].get('geslacht') == {'vader': 'vrouw', 'moeder': 'man'}[r]: fout('ouder', stap, 'het geslacht past niet')
            if label not in LABELS: fout('label', stap, f'label "{label}" bestaat niet; kies uit {", ".join(sorted(LABELS))}')
            for a in akten:
                if a not in A: fout('akte-weg', stap, f'akte {a} bestaat niet')
            if (pid, oid) in afgewezen: fout('afgewezen', stap, 'deze ouder is eerder afgewezen. Alleen een nieuw gegeven mag dat veranderen')
            if label == 'bewezen':
                goed = [a for a in akten if a in A and s.bewijst(A[a], pid, oid)]
                if not goed: fout('bewijs', stap, 'geen van de akten noemt kind en ouder samen in de goede vakken')
                elif not any(A[a].get('gezien') == 'scan' for a in goed): fout('bewijs-scan', stap, 'de akte is alleen in een zoeklijst gezien, niet op de scan')
                elif not any(A[a].get('gezien') == 'scan' and A[a].get('nagekeken') for a in goed): fout('bewijs-nakijken', stap, 'niemand anders heeft de akte nagekeken')
            if label in ('waarschijnlijk', 'onzeker') and oid not in s.notities.get(pid, ''):
                fout('reden', stap, f'schrijf de reden in onderzoek/notities/{pid}.md en noem daar {oid}')
        if p.get('leeft') == 'nee':
            for r in ('vader', 'moeder'):
                if r not in {x[0] for x in s.ouders(pid)} and pid in set(s.plekken().values()) and (pid, r) not in openplek:
                    let('open-plek', wie(pid), f'geen {r}. Zet in onderzoek/open.csv waarom de lijn hier stopt')
        for veld, vak, soorten in (('geboren', 'kind', ('geboorte', 'doop')), ('overleden', 'overledene', ('overlijden', 'begraven'))):
            x = p.get(veld) or {}
            for a in x.get('akten') or []:
                if a not in A: fout('akte-weg', wie(pid), f'akte {a} bestaat niet'); continue
                if A[a].get('soort') in soorten:
                    if not any(n.get('persoon') == pid for v2, n in s.namen_in(A[a]) if v2 == vak): fout('akte-persoon', wie(pid), f'in akte {a} is dit niet de {vak}')
                    if x.get('datum') and x['datum'] not in [v.get('klopt') for v in A[a].get('vergissingen') or [] if isinstance(v, dict)] and x['datum'] != (A[a].get('gebeurtenis') or A[a].get('datum')):     # de dag van de aangifte is niet de dag zelf
                        fout('datum-anders', wie(pid), f'{veld} {x["datum"]}, maar akte {a} zegt {A[a].get("gebeurtenis") or A[a].get("datum")}')
        for w, stuk in werktaal.treffers(V.STUK.sub(lambda m: m[2] or '', p.get('leven') or '')): fout('werktaal', wie(pid), f'"{w}" hoort niet in een tekst voor de familie: ...{stuk}...')
        for z in V.stukken(p.get('leven') or ''):
            if isinstance(z, dict) and z.get('a') and z['a'] not in A: fout('akte-weg', wie(pid), f'akte {z["a"]} bestaat niet')
            if isinstance(z, dict) and z.get('p') and z['p'] not in P: fout('persoon-weg', wie(pid), f'{z["p"]} bestaat niet')
        if p.get('portret') and not (s.map / 'scans' / p['portret'].get('bestand', '')).is_file(): fout('scan-weg', wie(pid), 'het portret bestaat niet')
        if p.get('portret') and not p['portret'].get('herkomst'): fout('portret', wie(pid), 'schrijf bij het portret hoe we weten wie erop staat; nooit op grond van het gezicht')

    # --- kan dit wel? ---
    kleur = {}
    def rond(pid, pad=()):
        kleur[pid] = 1
        for _, o, _, _ in s.ouders(pid):
            if kleur.get(o) == 1: fout('kring', wie(pid), f'{wie(o)} is hier voorouder van zichzelf')
            elif o in P and o not in kleur: rond(o)
        kleur[pid] = 2
    for pid in P:
        if pid not in kleur: rond(pid)
    gb = lambda i: jaar((P[i].get('geboren') or {}).get('datum'))
    dd = lambda i: jaar((P[i].get('overleden') or {}).get('datum'))
    for pid in P:
        g, d = gb(pid), dd(pid)
        if g and d and d < g: fout('leeftijd', wie(pid), f'overleden in {d}, maar geboren in {g}')
        gd, od = (P[pid].get('geboren') or {}).get('datum'), (P[pid].get('overleden') or {}).get('datum')
        if precies(gd) and precies(od) and od < gd and d == g: fout('leeftijd', wie(pid), 'overleden voor de geboorte')
        if g and d and d - g > 105: fout('leeftijd', wie(pid), f'zou {d - g} jaar geworden zijn')
        for r, o, _, _ in s.ouders(pid):
            if o not in P or not g: continue
            if gb(o):
                l = g - gb(o)
                if l < 15 or l > (50 if r == 'moeder' else 80): fout('leeftijd', f'{wie(pid)} -> {r} {wie(o)}', f'de {r} zou {l} jaar zijn geweest')
            if dd(o) and g > dd(o) + (r == 'vader'): fout('leeftijd', f'{wie(pid)} -> {r} {wie(o)}', f'geboren in {g}, na het overlijden van de {r} in {dd(o)}')
    for groep in {}.fromkeys(tuple(sorted(k)) for k in kinderen.values()):
        for a, b in itertools.combinations(groep, 2):
            if a in P and b in P and {x[1] for x in s.ouders(a)} == {x[1] for x in s.ouders(b)} and gb(a) and gb(b) \
                    and kaal(P[a]['naam'].get('voornamen')) == kaal(P[b]['naam'].get('voornamen')):
                eerst, later = sorted((a, b), key=gb)
                if not dd(eerst) or dd(eerst) > gb(later): let('dubbel', f'{wie(a)} en {wie(b)}', 'zelfde ouders en voornaam, en de eerste was niet eerder overleden. Is dit een en dezelfde?')
    zelfde = {}
    for pid, p in P.items():
        gd = (p.get('geboren') or {}).get('datum')
        if precies(gd): zelfde.setdefault((kaal(volle_naam(p)), gd), []).append(pid)
    for ids in zelfde.values():
        if len(ids) > 1: fout('dubbel', ' en '.join(map(wie, ids)), 'zelfde naam en geboortedag: dit is een persoon met twee bestanden')

    # --- akten ---
    vind = {}
    for aid, a in A.items():
        plek = f'{aid} {a.get("soort", "")} {a.get("datum", "")}'
        for k in set(a) - VAK_AKTE: fout('onbekend-vak', plek, f'het vak "{k}" bestaat niet. Notities horen in onderzoek/notities/{aid}.md')
        if a.get('soort') not in ROLLEN: fout('soort', plek, f'kies uit {", ".join(ROLLEN)}'); continue
        rollen = a.get('rollen') or {}
        for vak in ROLLEN[a['soort']]:
            r = rollen.get(vak)
            if r is None or r == [] or r == '' or r == 'VUL IN': fout('rol-leeg', plek, f'"{vak}" is niet ingevuld. Zet de namen erin, of "niet genoemd", of "onleesbaar"')
            elif isinstance(r, str) and r not in NIET: fout('rol-leeg', plek, f'"{vak}" zegt "{r}"; dat mag alleen "niet genoemd" of "onleesbaar" zijn')
        for vak in set(rollen) - set(ROLLEN[a['soort']]) - {'anderen'}: fout('onbekend-vak', plek, f'"{vak}" hoort niet bij een akte van deze soort. Gebruik "anderen"')
        if not a.get('kantlijn') or a['kantlijn'] == 'VUL IN': fout('kantlijn', plek, 'schrijf over wat in de kantlijn staat, of "geen"')
        for vak, x in s.namen_in(a):
            for k in set(x) - VAK_NAAM: fout('onbekend-vak', plek, f'{vak}: "{k}" bestaat niet')
            if not x.get('naam'): fout('rol-naam', plek, f'{vak}: er staat een regel zonder naam')
            if 'persoon' not in x: fout('rol-naam', plek, f'{vak}: zeg bij {x.get("naam")} wie dat is in de stamboom, of null'); continue
            i = x['persoon']
            for j in [i] if i else []:
                if j not in P: fout('persoon-weg', plek, f'{vak}: {j} bestaat niet'); break
                n = P[j]['naam']; staat = kaal(x['naam'])
                op = lambda t: max([difflib.SequenceMatcher(None, w, u).ratio() for w in staat.split() for u in kaal(t).split()] or [0])
                keuzes = [volle_naam(P[j])] + (P[j].get('ook_geschreven') or [])
                if not any(op(k.split()[0]) >= .6 or op(k.split()[-1]) >= .7 for k in keuzes if k.split()):
                    fout('naam-anders', plek, f'{vak}: "{x["naam"]}" lijkt niet op {wie(j)}. Klopt het toch, zet de schrijfwijze dan bij ook_geschreven')
            if vak in ('vader', 'vader_bruid', 'vader_bruidegom') and i in P and P[i].get('geslacht') == 'vrouw': fout('rol-verwisseld', plek, f'{wie(i)} staat bij {vak}')
            if vak in ('moeder', 'moeder_bruid', 'moeder_bruidegom') and i in P and P[i].get('geslacht') == 'man': fout('rol-verwisseld', plek, f'{wie(i)} staat bij {vak}')
            if vak in ('bruid', 'bruidegom') and i in P and P[i].get('geslacht') == {'bruid': 'man', 'bruidegom': 'vrouw'}[vak]: fout('rol-verwisseld', plek, f'{wie(i)} staat bij {vak}')
            j = jaar(a.get('gebeurtenis') or a.get('datum'))
            if i in P and j and a['soort'] in ('geboorte', 'doop', 'huwelijk', 'ondertrouw') and vak in ('getuigen', 'aangever', 'bruid', 'bruidegom', 'peters_en_meters', 'moeder'):
                if dd(i) and j > dd(i): fout('na-overlijden', plek, f'{wie(i)} is {vak} in {j}, maar overleed in {dd(i)}')
                if gb(i) and j < gb(i) + (12 if vak != 'peters_en_meters' else 0): fout('na-overlijden', plek, f'{wie(i)} is {vak} in {j}, maar is geboren in {gb(i)}')
        for veld in ('datum', 'gebeurtenis'):
            if not datum_goed(a.get(veld, '')): fout('datum', plek, f'{veld}: "{a.get(veld)}" is geen goede datum')
        plaats(a.get('plaats'), plek)
        if a.get('gezien') not in ('scan', 'zoeklijst', 'afschrift'): fout('gezien', plek, 'vul in: scan, zoeklijst of afschrift')
        if a.get('gezien') == 'scan' and not a.get('scans'): fout('gezien', plek, 'staat op scan gezien, maar er hangt geen scan aan')
        if a.get('gezien') == 'scan' and not (a.get('gelezen') or {}).get('door'): fout('gelezen', plek, 'zeg wie de scan las')
        if a.get('nagekeken') and a['nagekeken'].get('door') == (a.get('gelezen') or {}).get('door'): fout('zelf-nagekeken', plek, 'de lezer kan zichzelf niet nakijken')
        vp = a.get('vindplaats') or {}
        if not vp.get('archief'): fout('vindplaats', plek, 'het archief of de eigenaar ontbreekt')
        if ZOEKSITES.search(vp.get('archief') or ''): fout('vindplaats', plek, 'een zoeksite is geen bron: noem het archief waar het boek ligt')
        sleutel = tuple(vp.get(k) or '' for k in ('archief', 'toegang', 'inventaris', 'blad', 'aktenummer'))
        if all(sleutel[:1]) and sleutel[4]: vind.setdefault(sleutel, []).append(aid)
        for f in a.get('scans') or []:
            if not (s.map / 'scans' / f.get('bestand', '')).is_file(): fout('scan-weg', plek, f'scan "{f.get("bestand")}" bestaat niet')
        for veld in ('kort', 'uitleg'):
            for w, stuk in werktaal.treffers(a.get(veld)): fout('werktaal', plek, f'"{w}" hoort niet in een tekst voor de familie: ...{stuk}...')
        if not a.get('kort'): fout('kort', plek, 'schrijf in een zin wat er in de akte gebeurt')
        j = jaar(a.get('datum'))
        if j and j > NU - 100 and not a.get('levenden_nagekeken') and not a.get('verborgen'):
            fout('levend-akte', plek, 'jonger dan 100 jaar: kijk of er iemand in staat die nog leeft. Zo niet: levenden_nagekeken op true. Zo ja: verborgen op true')
    for ids in vind.values():
        if len(ids) > 1: fout('dubbel', ' en '.join(ids), 'zelfde vindplaats en aktenummer: dit is een akte met twee bestanden')

    # --- verhaal ---
    for naam, t in s.verhaal.items():
        h = V.lees(t)
        if not h['titel']: fout('verhaal', naam, 'de titel ontbreekt')
        for d in h['delen']:
            if d['soort'] == 'beeld':
                if d['akte'] not in A: fout('akte-weg', naam, f'akte {d["akte"]} bestaat niet')
                elif not s.getoond(A[d['akte']]): fout('levend', naam, f'akte {d["akte"]} mag niet getoond worden')
                continue
            kort = d['plat'][:50]
            bronnen = [x['a'] for x in d['stukken'] if isinstance(x, dict) and 'a' in x]
            if d['soort'] == 'gewoon' and not bronnen: fout('verhaal-bron', naam, f'"{kort}..." heeft geen bron. Is het achtergrond: begin met "> Toen:". Van de familie gehoord: begin met "~"')
            for w, stuk in werktaal.treffers(V.STUK.sub(lambda m: m[2] or '', d['plat'])): fout('werktaal', naam, f'"{w}": ...{stuk}...')
            for x in d['stukken']:
                if isinstance(x, dict) and x.get('a') and x['a'] not in A: fout('akte-weg', naam, f'akte {x["a"]} bestaat niet')
                elif isinstance(x, dict) and x.get('a') and not s.getoond(A[x['a']]): fout('levend', naam, f'akte {x["a"]} mag niet getoond worden')
                if isinstance(x, dict) and x.get('p') and x['p'] not in P: fout('persoon-weg', naam, f'{x["p"]} bestaat niet')
            for z in V.zinnen(d['plat']):
                st = [x for x in V.stukken(z) if isinstance(x, dict)]
                bron = [A[x['a']] for x in st if x.get('a') in A]
                mensen = [x['p'] for x in st if x.get('p')]
                if bron and mensen and not any(n.get('persoon') in mensen for a in bron for _, n in s.namen_in(a)):
                    fout('bron-noemt-niet', naam, f'de bron bij "{z.strip()[:60]}..." noemt deze mensen niet')
                if bron:
                    tekst = ' '.join(str(a.get(k) or '') for a in bron for k in ('datum', 'gebeurtenis', 'tekst', 'uitleg', 'kort', 'kantlijn', 'rollen'))
                    for y in re.findall(r'\b\d{2,4}\b', V.STUK.sub(lambda m: m[2] or '', z)):
                        if y not in tekst: let('bron-jaar', naam, f'{y} staat in de zin, maar niet in de bron: "{z.strip()[:60]}..."')

    # --- onderzoek ---
    for n, r in enumerate(s.zoeklog, 2):
        if r.get('uitkomst') not in UITKOMST: fout('zoeklog', f'zoeklog.csv regel {n}', f'uitkomst "{r.get("uitkomst")}" bestaat niet; kies uit {", ".join(sorted(UITKOMST))}')
        if r.get('uitkomst') == 'niet gevonden' and not r.get('proefvraag'): fout('proefvraag', f'zoeklog.csv regel {n}', '"niet gevonden" telt pas als dezelfde zoekvraag iets vindt dat er zeker is. Vul die proefvraag in')
    met_naam = {(r.get('boek'), r.get('beeld')) for r in s.namen}
    for n, r in enumerate(s.leeslog, 2):
        if r.get('hoe') not in HOE: fout('leeslog', f'leeslog.csv regel {n}', f'"{r.get("hoe")}" bestaat niet; kies uit {", ".join(sorted(HOE))}')
        if r.get('hoe') == 'heel' and (r.get('boek'), r.get('beeld')) not in met_naam: fout('leeslog-namen', f'leeslog.csv regel {n}', 'staat op heel gelezen, maar er staan geen namen van dit blad in namen.csv')
        if r.get('hoe') in ('deels', 'overgeslagen') and not r.get('opmerking'): fout('leeslog', f'leeslog.csv regel {n}', 'zeg wat niet gelezen is, of waarom overgeslagen')
    gebruikt = {f.get('bestand') for a in A.values() for f in a.get('scans') or []} | {(p.get('portret') or {}).get('bestand') for p in P.values()} | {r.get('bestand') for r in s.leeslog}
    los, hashes = [], {}
    for f in sorted((s.map / 'scans').rglob('*')):
        if not f.is_file() or f.name.startswith('.'): continue
        rel = f.relative_to(s.map / 'scans').as_posix()
        if rel not in gebruikt: los.append(rel)
        hashes.setdefault((f.stat().st_size, hashlib.sha256(f.read_bytes()).hexdigest() if f.stat().st_size < 3e7 else rel), []).append(rel)
    grens = s.inst.get('hoogstens_ongelezen', 40)
    if len(los) > grens: fout('stapel', 'scans/', f'{len(los)} scans zijn nog niet gelezen (grens {grens}). Eerst lezen, dan pas nieuwe ophalen')
    elif los: let('stapel', 'scans/', f'{len(los)} nog niet gelezen: {", ".join(los[:3])}')
    for g in hashes.values():
        if len(g) > 1: let('scan-dubbel', 'scans/', f'precies hetzelfde beeld: {", ".join(g)}')
    extra.controleer(s, fout, let, wie)
    return extra.uitzonderingen(s, uit)


def toon(uit):
    for z, code, plek, t in sorted(uit): print(f'{z:6} [{code}] {plek}: {t}')
    f = sum(u[0] == 'FOUT' for u in uit)
    print(f'\n{f} fouten, {sum(u[0] == "LET OP" for u in uit)} keer let op.' + (' De app wordt niet gemaakt tot de fouten weg zijn.' if f else ' Alles klopt.' if not uit else ''))
    return 1 if f else 0
