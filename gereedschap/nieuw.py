"""Zet een nieuwe stamboom klaar in een eigen map.
  python nieuw.py <map> --antwoorden antwoorden.json    echte stamboom, zie antwoorden-voorbeeld.json
  python nieuw.py <map> --voorbeeld                     de verzonnen familie, om te oefenen"""
import sys, json, shutil
from pathlib import Path
PAKKET = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PAKKET / 'sjabloon/gereedschap')); sys.dont_write_bytecode = True
for f in (sys.stdout, sys.stderr): f.reconfigure(encoding='utf-8')
import hulp

LOG = {'zoeklog.csv': 'datum;vraag;archief;plaats;jaren;spelling;uitkomst;proefvraag;opmerking', 'afgewezen.csv': 'kind;ouder;reden;datum', 'open.csv': 'kind;ouder;reden',
       'uitzonderingen.csv': 'code;waar;reden;datum', 'vragen.csv': 'datum;vraag;antwoord;beantwoord', 'lessen.csv': 'datum;les;kosten;oplossing;controle', 'wachtrij.csv': 'wat;wie;klaar',
       'leeswerk/leeslog.csv': 'bestand;boek;beeld;hoe;door;opmerking', 'leeswerk/namen.csv': 'boek;beeld;akte;jaar;rol;naam'}


def main(a):
    if len(a) < 2 or a[1] not in ('--voorbeeld', '--antwoorden') or (a[1] == '--antwoorden' and len(a) < 3): print(__doc__); return 2
    doel = Path(a[0]).resolve()
    if doel.exists() and any(doel.iterdir()): print(f'{doel} is niet leeg. Kies een andere map; er is niets gewijzigd.'); return 1
    if doel == PAKKET or PAKKET in doel.parents: print('Kies een map buiten het pakket: familiegegevens horen er nooit in.'); return 1
    ant = {} if a[1] == '--voorbeeld' else json.loads(Path(a[2]).read_text(encoding='utf-8'))
    if ant and not ant.get('mensen', {}).get('1'): print('Bij "mensen" moet onder "1" staan wie in het midden komt.'); return 1
    shutil.copytree(PAKKET / 'sjabloon', doel, dirs_exist_ok=True, ignore=shutil.ignore_patterns('__pycache__', '.gitkeep'))
    for m in ('gegevens/personen', 'gegevens/akten', 'gegevens/verhaal', 'scans', 'onderzoek/notities', 'onderzoek/verslagen', 'onderzoek/leeswerk', 'onderzoek/werk'): (doel / m).mkdir(parents=True, exist_ok=True)
    schrijf = lambda p, d: (doel / p).write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    for f, kop in LOG.items(): (doel / 'onderzoek' / f).write_text(kop + '\n', encoding='utf-8')
    if not ant:
        v = PAKKET / 'voorbeeld'
        for m in ('personen', 'akten', 'verhaal'): shutil.copytree(v / m, doel / 'gegevens' / m, dirs_exist_ok=True)
        shutil.copytree(v / 'scans', doel / 'scans', dirs_exist_ok=True); shutil.copytree(v / 'notities', doel / 'onderzoek/notities', dirs_exist_ok=True)
        shutil.copy2(v / 'plaatsen.json', doel / 'gegevens/plaatsen.json'); shutil.copy2(v / 'wereld.json', doel / 'gegevens/wereld.json'); shutil.copy2(v / 'instellingen.json', doel / 'instellingen.json')
        for f in ('zoeklog.csv', 'open.csv', 'afgewezen.csv', 'vragen.csv'): shutil.copy2(v / f, doel / 'onderzoek' / f)
        print(f'Voorbeeld klaargezet in {doel}'); return 0
    M, ids = ant['mensen'], {}
    rij = [('1', m) for m in (M['1'] if isinstance(M['1'], list) else [M['1']])] + [(k, M[k]) for k in sorted((k for k in M if k != '1'), key=int)]
    pers = []
    for k, m in rij:
        p = hulp.leeg_persoon(m.get('voornamen', ''), m.get('tussenvoegsel', ''), m.get('achternaam', ''), m.get('leeft', 'onbekend'),
                              m.get('geslacht') or ('onbekend' if k == '1' else 'man' if int(k) % 2 == 0 else 'vrouw'))
        if p['leeft'] == 'nee':       # van wie leeft of misschien leeft, nemen we alleen de naam over
            for v in ('geboren', 'overleden'):
                if m.get(v): p[v] = {'datum': m[v], 'plaats': '', 'akten': []}
            p['overleden']['volgens_familie'] = True; p['beroepen'] = m.get('beroepen', [])
        pers.append((k, p)); ids.setdefault(k, f'p{len(pers):04d}')
    for n, (k, p) in enumerate(pers, 1):
        p['ouders'] = {r: {'id': ids[str(2 * int(k) + q)], 'label': 'familie', 'akten': []} for q, r in enumerate(('vader', 'moeder')) if str(2 * int(k) + q) in ids}
        schrijf(f'gegevens/personen/p{n:04d}.json', {'id': f'p{n:04d}'} | p)
    los = [k for k in ids if k != '1' and str(int(k) // 2) not in ids]
    schrijf('gegevens/plaatsen.json', {}); schrijf('gegevens/wereld.json', {'gebeurtenissen': []})
    schrijf('instellingen.json', {'titel': ant.get('titel') or 'Onze stamboom', 'midden': [f'p{n:04d}' for n, (k, _) in enumerate(pers, 1) if k == '1'], 'voorrang': ids.get(str(ant.get('voorrang', '')), ''),
        'hoogstens_ongelezen': 40, 'opslag_gb': ant.get('opslag_gb') or {'let_op': 5, 'stop': 10, 'vrij_minstens': 20}, 'verbruik_week_stop_procent': ant.get('verbruik_week_stop_procent', 60), 'kosten': ant.get('kosten', 'gratis blijven')})
    print(f'{len(pers)} mensen klaargezet in {doel}')
    if los: print('LET OP: niet verbonden, want de persoon ertussen ontbreekt: nummer ' + ', '.join(los))
    return 0


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
