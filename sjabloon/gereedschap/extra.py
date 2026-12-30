"""Controles die uit eerdere fouten kwamen (zie LESSEN.md). Worden door controle.py aangeroepen."""
import re, json, functools, itertools, difflib, datetime
from kern import *
import verhaal as V, beeld

TWIJFEL = re.compile(r'\b(waarschijnlijk|misschien|mogelijk|vermoedelijk|wellicht)\b', re.I)
AANKONDIGING = re.compile(r'\b(?:(?:volgende|vorige|dit|eerste)\s+hoofdstuk(?:ken)?|een\s+generatie\s+(?:terug|verder)|zoals\s+(?:eerder|gezegd|hierboven|we\s+zagen)|hierboven|hieronder|laten\s+we|terug\s+naar\s+ons\s+verhaal)\b', re.I)
LEEG_WOORD = re.compile(r'^\W*(?:n\.?\s*n\.?(?:\s+n\.?\s*n\.?)?|onbekend|geen|x+)?\W*$', re.I)
GRENS = re.compile(r'\b\d+\s*(?:GB|%|procent)', re.I)
MISBAAR = {'scan', 'tekst', 'plek', 'datum', 'plaats'}
# Deze fouten zijn nooit een uitzondering waard.
NOOIT_UITZONDERING = {'bestand', 'levend', 'levend-akte', 'bewijs', 'bewijs-scan', 'bewijs-nakijken', 'afgewezen', 'onbekend-vak', 'kring', 'uitzondering'}
NU = datetime.date.today().year


def dag(d): return datetime.date.fromisoformat(d) if precies(d) and datum_goed(d) else None


def in_ringen(x, y, ringen):
    return sum((b > y) != (e > y) and x < (c - a) * (y - b) / (e - b) + a for r in ringen for (a, b), (c, e) in zip(r, r[1:] + r[:1])) % 2 == 1


def kaart(s):
    f = s.map / 'app/kaart.js'
    return _kaart(f.read_text(encoding='utf-8')) if f.is_file() else ({}, [])


@functools.lru_cache(1)
def _kaart(t):
    haal = lambda n: json.loads(re.search(r'window\.' + n + r'=(.*?);\n', t, re.S)[1])
    return haal('LANDEN'), haal('MEREN')


def controleer(s, fout, let, wie):
    P, A = s.personen, s.akten
    gb = lambda i: jaar((P[i].get('geboren') or {}).get('datum'))
    kinderen = s.kinderen()

    # --- plaatsen: goede land, niet in het water, niet dubbel ---
    landen, meren = kaart(s) if s.plaatsen else ({}, [])
    gezien = {}
    for k, p in s.plaatsen.items():
        if not isinstance(p, dict) or not all(isinstance(p.get(q), (int, float)) for q in ('lat', 'lon')): continue
        x, y = p['lon'], p['lat']; hier = [n for n, r in landen.items() if in_ringen(x, y, r)]
        if landen and not p.get('land'): fout('plaats-land', k, f'zet erbij in welk land dit ligt ({", ".join(hier) or "op de kaart ligt dit punt in zee"})')
        elif landen and p['land'] in landen and p['land'] not in hier: fout('plaats-land', k, f'ligt volgens de kaart niet in {p["land"]}, maar in {", ".join(hier) or "zee"}. Zijn lat en lon verwisseld?')
        if any(in_ringen(x, y, [r]) for r in meren): fout('plaats-water', k, 'ligt volgens de kaart in het water')
        for sl in ((kaal(p.get('naam')), p.get('land')), (round(x, 3), round(y, 3))):
            if sl in gezien: fout('plaats-dubbel', k, f'lijkt dezelfde plaats als {gezien[sl]}')
            gezien.setdefault(sl, k)

    # --- mensen ---
    paren = {}
    for aid, a in A.items():
        if a.get('soort') in ('huwelijk', 'ondertrouw'):
            m, v = ([x.get('persoon') for r, x in s.namen_in(a) if r == q] for q in ('bruidegom', 'bruid'))
            for i, k in itertools.product(m, v):
                if i in P and k in P: paren[(i, k)] = aid
            j = jaar(a.get('gebeurtenis') or a.get('datum'))
            for i in m + v:
                if i in P and j and gb(i) and 12 <= j - gb(i) < 16: fout('jong-getrouwd', aid, f'{wie(i)} zou {j - gb(i)} jaar zijn bij het trouwen')
    for pid in P:
        o = {r: i for r, i, _, _ in s.ouders(pid)}
        if o.get('vader') in P and o.get('moeder') in P: paren.setdefault((o['vader'], o['moeder']), pid)
    for (m, v) in paren:
        if gb(m) and gb(v) and abs(gb(m) - gb(v)) > 25: let('partners-leeftijd', f'{wie(m)} en {wie(v)}', f'schelen {abs(gb(m) - gb(v))} jaar. Kijk of het de goede persoon is, en niet een naamgenoot van een generatie eerder')
    for o, ks in kinderen.items():
        if o not in P or P[o].get('geslacht') != 'vrouw': continue
        d = sorted((dag((P[k].get('geboren') or {}).get('datum')), k) for k in set(ks) if dag((P[k].get('geboren') or {}).get('datum')))
        for (d1, k1), (d2, k2) in zip(d, d[1:]):
            if 3 < (d2 - d1).days < 240: fout('geboorten', f'{wie(k1)} en {wie(k2)}', f'zelfde moeder, maar er zitten maar {(d2 - d1).days} dagen tussen')
    for pid, p in P.items():
        if s.telt_als_levend(pid):
            jongste = [gb(k) for k in kinderen.get(pid, []) if gb(k)]
            if jongste and min(jongste) < NU - 90: let('levend-te-oud', wie(pid), f'telt als levend, maar heeft een kind uit {min(jongste)}. Vraag het de eigenaar')
        for veld in ('geboren', 'overleden'):
            for a in (p.get(veld) or {}).get('akten') or []:
                if a in A and not any(x.get('persoon') == pid for _, x in s.namen_in(A[a])): fout('akte-zonder-persoon', wie(pid), f'{veld} hangt aan akte {a}, maar die akte noemt deze persoon niet')
        zeker = any(l == 'familie' for _, _, l, _ in s.ouders(pid)) or any((p.get(v) or {}).get('volgens_familie') for v in ('geboren', 'overleden'))
        m = TWIJFEL.search(p.get('leven') or '')
        if zeker and m: fout('familie-twijfel', wie(pid), f'"{m[0]}": wat de familie zelf zegt staat vast. Spreekt een akte het tegen, leg dat voor')
        tekst = V.STUK.sub(lambda m: m[2] or '', p.get('leven') or '')
        for r, o, l, _ in s.ouders(pid):
            if l in ('waarschijnlijk', 'onzeker') and re.search(r'\b(?:zoon|dochter|kind)\s+van\b', tekst) and not TWIJFEL.search(tekst): let('te-stellig', wie(pid), f'de tekst noemt de ouders alsof het zeker is, maar de stap naar {wie(o)} is {l}')
        bron = json.dumps([p.get('geboren'), p.get('overleden')] + [A[x['a']] for x in V.stukken(p.get('leven') or '') if isinstance(x, dict) and x.get('a') in A] + [a for a in A.values() if any(x.get('persoon') == pid for _, x in s.namen_in(a))]
                          + [P[k].get(v) for k in kinderen.get(pid, []) + [o for _, o, _, _ in s.ouders(pid)] if k in P for v in ('geboren', 'overleden')])
        for y in re.findall(r'\b1\d{3}\b', tekst):
            if y not in bron: let('tekst-jaar', wie(pid), f'{y} staat in de levenstekst, maar in geen akte en bij niemand uit het gezin')
    op_naam = {}
    for pid, p in P.items():
        if gb(pid): op_naam.setdefault(kaal(volle_naam(p)), []).append(pid)
    for ids in op_naam.values():
        for a, b in itertools.combinations(ids, 2):
            if 0 < abs(gb(a) - gb(b)) < 40 and b not in s.notities.get(a, '') and a not in s.notities.get(b, ''):
                let('naamgenoot', f'{wie(a)} en {wie(b)}', f'zelfde naam. Schrijf in onderzoek/notities/{a}.md hoe we ze uit elkaar houden')

    # --- akten ---
    for aid, a in A.items():
        if a.get('soort') not in ROLLEN: continue
        plek = f'{aid} {a["soort"]} {a.get("datum", "")}'
        mist = a.get('ontbreekt') or {}
        for k, v in mist.items():
            if k not in MISBAAR: fout('onbekend-vak', plek, f'ontbreekt: "{k}" bestaat niet; kies uit {", ".join(sorted(MISBAAR))}')
            elif not str(v).strip(): fout('mist-' + k, plek, 'schrijf bij "ontbreekt" ook waarom')
        rg, pl = beeld.regels(a), a.get('plekken') or []
        for k, is_er, wat in (('scan', a.get('scans'), 'er is geen scan'), ('tekst', a.get('tekst'), 'de letterlijke tekst ontbreekt'), ('datum', a.get('datum'), 'de datum ontbreekt, dus staat de akte niet op de tijdlijn'),
                              ('plaats', a.get('plaats'), 'de plaats ontbreekt, dus staat de akte niet op de kaart'), ('plek', not (a.get('scans') and rg) or {q.get('regel') for q in pl} >= {n for n, _ in rg}, 'niet elke regel tekst heeft een plek op de scan: python doen.py plek ' + aid)):
            if not is_er and k not in mist: fout('mist-' + k, plek, wat + '. Kan het niet, zet dan bij "ontbreekt" waarom')
        for q in pl:
            if not all(isinstance(q.get(k), (int, float)) for k in ('regel', 'scan', 'x', 'y', 'b', 'h')) or not (1 <= q['scan'] <= len(a.get('scans') or [])) \
                    or not (0 <= q['x'] < q['x'] + q['b'] <= 100.5 and 0 <= q['y'] < q['y'] + q['h'] <= 100.5): fout('plek-fout', plek, f'regel {q.get("regel")}: deze plek valt buiten de scan')
        if pl and a.get('plekken_gezien') and a['plekken_gezien'].get('stempel') != beeld.stempel_gezien(a): let('plek-gezien-verlopen', plek, f'de klikplekken zijn veranderd nadat iemand ze bekeek. Kijk opnieuw: python doen.py plek {aid}')
        if pl and a.get('plekken_stempel') != beeld.stempel_plek(s.map, a): fout('plek-verlopen', plek, f'tekst of scan is veranderd sinds de plekken gezet zijn. Kijk ze na: python doen.py plek {aid}')
        if a.get('nagekeken') and a['nagekeken'].get('stempel') != beeld.stempel(a): fout('nagekeken-verlopen', plek, f'veranderd nadat iemand hem nakeek. Laat de verandering naast de scan leggen: python doen.py nagekeken {aid} <wie>')
        for k in a.get('vergissingen') or []:
            if not isinstance(k, dict) or not all(str(k.get(q) or '').strip() for q in ('staat', 'klopt', 'reden')): fout('vergissing', plek, 'een vergissing in de akte zelf heeft drie dingen nodig: staat, klopt en reden')
        if a.get('scans') and a['soort'] in ('foto', 'overig') and not a.get('levenden_nagekeken') and not a.get('verborgen'): fout('levend-akte', plek, 'kijk of er iemand op staat die leeft, of een adres of telefoonnummer. Zo niet: levenden_nagekeken op true. Zo ja: verborgen op true')
        d1, d2 = dag(a.get('gebeurtenis')), dag(a.get('datum'))
        if d1 and d2 and d1 > d2 and a['soort'] in ('geboorte', 'overlijden', 'begraven'): fout('volgorde', plek, 'het gebeurde na de dag van de akte. Zijn datum en gebeurtenis verwisseld?')
        vp = a.get('vindplaats') or {}
        if vp.get('beeld') and vp.get('beeld') == vp.get('blad'): let('blad-beeld', plek, 'blad en beeld hebben hetzelfde nummer. Het nummer in de kijker is meestal niet het nummer op het blad')
        j, woorden = jaar(a.get('gebeurtenis') or a.get('datum')), kaal(a.get('tekst')).split()
        for vak, r in (a.get('rollen') or {}).items():
            if not isinstance(r, list): continue
            namen = [kaal(x.get('naam')) for x in r if isinstance(x, dict)]
            if len(namen) != len(set(namen)): fout('naam-dubbel', plek, f'{vak}: dezelfde naam staat er twee keer in')
            if vak in ('kind', 'overledene') and len(r) > 1 and not all(x.get('verband') for x in r): fout('meer-kinderen', plek, f'{vak}: er staan {len(r)} mensen. Een tweeling? Zet dat dan bij verband')
            for x in r:
                if not isinstance(x, dict): continue
                if x.get('naam') and LEEG_WOORD.match(x['naam']): fout('naam-leeg', plek, f'{vak}: "{x["naam"]}" is geen naam. Gebruik "niet genoemd" of "onleesbaar" voor het hele vak, of [?] voor een woord')
                if x.get('beroep') and LEEG_WOORD.match(x['beroep']): fout('naam-leeg', plek, f'{vak}: "{x["beroep"]}" is geen beroep; laat het vak weg')
                if woorden and not any(difflib.SequenceMatcher(None, w, u).ratio() >= .8 for w in kaal(x.get('naam')).split() for u in woorden): fout('rol-tekst', plek, f'{vak}: "{x.get("naam")}" staat niet in de overgeschreven tekst')
                i, m = x.get('persoon'), re.match(r'\d+', str(x.get('leeftijd') or ''))
                if i in P and m and j and gb(i):
                    v = abs(j - gb(i) - int(m[0]))
                    if v > 12: fout('leeftijd-akte', plek, f'{wie(i)} is hier {m[0]} jaar, maar zou {j - gb(i)} zijn. Waarschijnlijk een ander')
                    elif v > 3: let('leeftijd-akte', plek, f'{wie(i)} is hier {m[0]} jaar, maar zou {j - gb(i)} zijn')

    # --- verhaal ---
    eerder = {}
    openplek = {(r.get('kind'), r.get('ouder')) for r in s.open if r.get('reden')}
    boom = set(s.plekken().values())
    for naam, t in s.verhaal.items():
        h = V.lees(t); mensen = set()
        if not jaar(h['periode']): fout('mist-datum', naam, 'zet onder de titel "periode: 1886-1912", anders staat het hoofdstuk niet op de tijdlijn')
        for d in h['delen']:
            if d['soort'] == 'beeld': continue
            kaal_ = V.STUK.sub(lambda m: m[2] or '', d['plat'])
            for m in AANKONDIGING.finditer(kaal_): fout('aankondiging', naam, f'"{m[0]}": laat de gebeurtenis zelf de overgang maken')
            if d['soort'] == 'familie' and TWIJFEL.search(kaal_): fout('familie-twijfel', naam, f'"{TWIJFEL.search(kaal_)[0]}" in iets dat de familie zelf vertelde')
            mensen |= {x['p'] for x in d['stukken'] if isinstance(x, dict) and x.get('p')}
            for z in V.zinnen(kaal_):
                k = kaal(z).strip()
                if len(k) > 40:
                    if k in eerder: fout('herhaling', naam, f'deze zin staat ook in {eerder[k]}: "{z.strip()[:60]}..."')
                    eerder[k] = naam
        for i in sorted(mensen & boom):
            for r in {'vader', 'moeder'} - {x[0] for x in s.ouders(i)}:
                if P[i].get('leeft') == 'nee' and (i, r) not in openplek: let('verhaal-vroeg', naam, f'de lijn van {wie(i)} is nog niet klaar ({r} open, zonder reden)')

    # --- scans, vragen en regels ---
    for f in sorted((s.map / 'scans').rglob('*')):
        if f.is_file() and not f.name.startswith('.'):
            soort, t = beeld.keur(f)
            if soort: (fout if soort == 'scan-kapot' else let)(soort, f.relative_to(s.map / 'scans').as_posix(), t)
    vr = [(n, kaal(r.get('vraag'))) for n, r in enumerate(s.vragen, 2)]
    for (n, a), (m, b) in itertools.combinations(vr, 2):
        if a and difflib.SequenceMatcher(None, a, b).ratio() > .85: let('vraag-dubbel', f'vragen.csv regel {m}', f'staat ook op regel {n}. Vraag de eigenaar nooit twee keer hetzelfde')
    for n, r in enumerate(s.zoeklog, 2):
        if r.get('uitkomst') in ('storing', 'geweigerd', 'deels', 'uitgesteld') and not r.get('opmerking'): fout('zoeklog', f'zoeklog.csv regel {n}', f'zeg bij "{r["uitkomst"]}" wat er gebeurde')
    for f in s.map.glob('*.md'):
        if f.name == 'LESSEN.md': continue
        for m in GRENS.finditer(f.read_text(encoding='utf-8')): let('regel-dubbel', f.name, f'"{m[0]}": grenzen staan alleen in instellingen.json, anders spreken ze elkaar later tegen')


def uitzonderingen(s, uit):
    """Een bekende, uitgelegde uitzondering telt niet als fout. Hij blijft wel zichtbaar."""
    klaar, gebruikt = [], set()
    regels = [(n, r.get('code'), (r.get('waar') or '').split(), r.get('reden')) for n, r in enumerate(s.uitzonderingen, 2)]
    for z, code, plek, t in uit:
        for n, c, waar, reden in regels:
            if c == code and waar and reden and code not in NOOIT_UITZONDERING and all(re.search(r'(?<!\w)' + re.escape(w) + r'(?!\w)', plek) for w in waar):
                gebruikt.add(n); klaar.append(('BEKEND', code, plek, reden)); break
        else: klaar.append((z, code, plek, t))
    for n, c, waar, reden in regels:
        plek = f'uitzonderingen.csv regel {n}'
        if not (c and waar and reden): klaar.append(('FOUT', 'uitzondering', plek, 'code, waar en reden zijn alle drie nodig'))
        elif c in NOOIT_UITZONDERING: klaar.append(('FOUT', 'uitzondering', plek, f'voor [{c}] bestaat geen uitzondering'))
        elif n not in gebruikt: klaar.append(('LET OP', 'uitzondering', plek, 'is niet meer nodig; haal hem weg'))
    return klaar
