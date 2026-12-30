"""Bewijst dat de controles werken: maakt de voorbeeldfamilie steeds op een manier stuk en kijkt of de goede controle afgaat.
  python proef_controles.py
Komt er een controle bij? Zet hier dan ook de fout neer die hij moet vinden."""
import sys, os, json, shutil, tempfile, concurrent.futures
from pathlib import Path
PAKKET = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PAKKET / 'sjabloon/gereedschap'), str(PAKKET / 'gereedschap')]; sys.dont_write_bytecode = True
for f in (sys.stdout, sys.stderr): f.reconfigure(encoding='utf-8')
import kern, controle, bouw, nieuw, contextlib, io


def j(pad, f):
    def doe(m):
        p = m / pad; d = json.loads(p.read_text(encoding='utf-8')); f(d); p.write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8')
    return doe
def t(pad, oud, nieuw_):
    def doe(m):
        p = m / pad; x = p.read_text(encoding='utf-8'); assert oud in x, (pad, oud); p.write_text(x.replace(oud, nieuw_, 1), encoding='utf-8')
    return doe
def erbij(pad, regel): return lambda m: (m / pad).open('a', encoding='utf-8').write(regel + '\n')
def kopie(van, naar, f):
    def doe(m):
        d = json.loads((m / van).read_text(encoding='utf-8')); f(d); (m / naar).write_text(json.dumps(d), encoding='utf-8')
    return doe
p = lambda n, f: j(f'gegevens/personen/p{n:04d}.json', f)
a = lambda n, f: j(f'gegevens/akten/a{n:04d}.json', f)
zet = lambda *pad_en_waarde: lambda d: _zet(d, *pad_en_waarde)
def _zet(d, *x):
    for k in x[:-2]: d = d[k]
    d[x[-2]] = x[-1]

PROEVEN = [
    ('een kapot bestand', 'bestand', lambda m: (m / 'gegevens/personen/p0009.json').write_text('{"id": ', encoding='utf-8')),
    ('een getuigenvak dat leeg bleef', 'rol-leeg', a(1, zet('rollen', 'getuigen', 'VUL IN'))),
    ('peetouders vergeten', 'rol-leeg', a(3, lambda d: d['rollen'].pop('peters_en_meters'))),
    ('de kantlijn vergeten', 'kantlijn', a(2, zet('kantlijn', ''))),
    ('bewezen zonder akte die beiden noemt', 'bewijs', p(9, zet('ouders', 'vader', 'akten', []))),
    ('bewezen op een akte uit een zoeklijst', 'bewijs-scan', p(11, zet('ouders', 'vader', 'label', 'bewezen'))),
    ('bewezen zonder tweede paar ogen', 'bewijs-nakijken', p(15, zet('ouders', 'vader', 'label', 'bewezen')), a(3, zet('nagekeken', None))),
    ('de lezer keek zichzelf na', 'zelf-nagekeken', a(1, zet('nagekeken', 'door', 'lezer 1'))),
    ('waarschijnlijk zonder reden', 'reden', lambda m: (m / 'onderzoek/notities/p0011.md').unlink()),
    ('een afgewezen ouder die terugkomt', 'afgewezen', erbij('onderzoek/afgewezen.csv', 'p0011;p0015;naamgenoot;2026-01-12')),
    ('een ouder die niet bestaat', 'ouder', p(9, zet('ouders', 'vader', 'id', 'p0999'))),
    ('vader en moeder verwisseld', 'rol-verwisseld', a(1, lambda d: d['rollen'].update(vader=d['rollen']['moeder'], moeder=d['rollen']['vader']))),
    ('een voorouder van zichzelf', 'kring', p(17, zet('ouders', {'vader': {'id': 'p0009', 'label': 'familie', 'akten': []}}))),
    ('een kind geboren na de dood van de moeder', 'leeftijd', p(12, zet('overleden', 'datum', '1880'))),
    ('een moeder van tien', 'leeftijd', p(12, zet('geboren', 'datum', '1876'))),
    ('trouwen na het overlijden', 'na-overlijden', p(10, zet('overleden', 'datum', '1910'))),
    ('een datum die niet bestaat', 'datum', a(2, zet('datum', '1912-02-31'))),
    ('een andere datum dan in de akte', 'datum-anders', p(9, zet('geboren', 'datum', '1886-03-15'))),
    ('een verkeerde persoon aan een naam', 'naam-anders', a(2, lambda d: d['rollen']['getuigen'][0].update(persoon='p0014'))),
    ('dezelfde mens in twee bestanden', 'dubbel', kopie('gegevens/personen/p0009.json', 'gegevens/personen/p0020.json', zet('id', 'p0020'))),
    ('dezelfde akte in twee bestanden', 'dubbel', kopie('gegevens/akten/a0001.json', 'gegevens/akten/a0006.json', zet('id', 'a0006'))),
    ('geboortedatum van iemand die leeft', 'levend', p(1, zet('geboren', {'datum': '1990-01-01'}))),
    ('een akte van na 1926 zonder blik op levenden', 'levend-akte', a(5, lambda d: d.pop('levenden_nagekeken'))),
    ('onderzoekspraat in een levenstekst', 'werktaal', p(9, zet('leven', 'De scan van zijn doop is niet gevonden.'))),
    ('onderzoekspraat in het verhaal', 'werktaal', erbij('gegevens/verhaal/020-over-de-grens.md', '\n~ Er was ook een naamgenoot.')),
    ('een notitie in het persoonsbestand', 'onbekend-vak', p(9, zet('notitie', 'nog uitzoeken'))),
    ('een alinea zonder bron', 'verhaal-bron', erbij('gegevens/verhaal/020-over-de-grens.md', '\nHij was een vrolijke man.')),
    ('een bron die de mensen niet noemt', 'bron-noemt-niet', t('gegevens/verhaal/010-de-smederij.md', '[[a0002]]', '[[a0003]]')),
    ('een zoeksite als bron', 'vindplaats', a(1, zet('vindplaats', 'archief', 'OpenArchieven'))),
    ('een scan die weg is', 'scan-weg', lambda m: (m / 'scans/a0001.svg').unlink()),
    ('niet gevonden zonder proefvraag', 'proefvraag', erbij('onderzoek/zoeklog.csv', '2026-01-13;Doop Fenna;Archief;Plaats;1816;Koster;niet gevonden;;')),
    ('een blad "heel" zonder namen', 'leeslog-namen', erbij('onderzoek/leeswerk/leeslog.csv', 'x.jpg;Dopen;12;heel;lezer 1;')),
    ('een stapel ongelezen scans', 'stapel', lambda m: [(m / f'scans/los{i}.jpg').write_text(str(i)) for i in range(41)]),
    ('een plaats die niet bestaat', 'plaats', a(1, zet('plaats', 'nergens'))),
    ('een portret zonder herkomst', 'portret', p(9, zet('portret', {'bestand': 'a0001.svg'}))),
    ('een fout zonder uitleg weggewuifd', 'uitzondering', erbij('onderzoek/uitzonderingen.csv', 'kort;a0001;;2026-01-14')),
    ('een uitzondering op iets dat altijd moet', 'uitzondering', erbij('onderzoek/uitzonderingen.csv', 'levend;p0001;mag wel;2026-01-14')),
    ('niemand in het midden', 'midden', j('instellingen.json', zet('midden', []))),
    ('een persoon zonder naam', 'naam', p(9, zet('naam', None))),
    ('onduidelijk of iemand leeft', 'leeft', p(9, zet('leeft', ''))),
    ('een geslacht dat niet bestaat', 'geslacht', p(9, zet('geslacht', 'm'))),
    ('een label dat niet bestaat', 'label', p(9, zet('ouders', 'vader', 'label', 'zeker'))),
    ('een verwijzing naar een akte die weg is', 'akte-weg', p(9, zet('ouders', 'vader', 'akten', ['a0099']))),
    ('een verwijzing naar een persoon die weg is', 'persoon-weg', a(1, lambda d: d['rollen']['kind'][0].update(persoon='p0099'))),
    ('geboorte uit de akte van een ander kind', 'akte-persoon', p(9, zet('geboren', 'akten', ['a0003']))),
    ('sterfdatum uit een akte die deze persoon niet noemt', 'akte-zonder-persoon', p(17, zet('overleden', 'akten', ['a0002']))),
    ('een soort akte die niet bestaat', 'soort', a(1, zet('soort', 'geboorteakte'))),
    ('een naam zonder antwoord op "wie is dat"', 'rol-naam', a(1, lambda d: d['rollen']['getuigen'][0].pop('persoon'))),
    ('niet gezegd hoe de akte gezien is', 'gezien', a(1, zet('gezien', ''))),
    ('een scan zonder lezer', 'gelezen', a(1, zet('gelezen', None))),
    ('geen korte zin bij een akte', 'kort', a(1, zet('kort', ''))),
    ('een hoofdstuk zonder titel', 'verhaal', t('gegevens/verhaal/010-de-smederij.md', '# De', 'De')),
    ('een uitkomst die niet bestaat', 'zoeklog', erbij('onderzoek/zoeklog.csv', '2026-01-13;v;a;p;j;s;niks;;')),
    ('een storing zonder uitleg', 'zoeklog', erbij('onderzoek/zoeklog.csv', '2026-01-13;v;a;p;j;s;storing;;')),
    ('een blad half gelezen zonder uitleg', 'leeslog', erbij('onderzoek/leeswerk/leeslog.csv', 'x.jpg;Dopen;12;deels;lezer 1;')),
    ('een open plek zonder reden', 'open-plek', lambda m: (m / 'onderzoek/open.csv').write_text('kind;ouder;reden\n', encoding='utf-8')),
    ('een jaartal in het verhaal dat niet in de bron staat', 'bron-jaar', t('gegevens/verhaal/010-de-smederij.md', 'In 1912', 'In 1913')),
    ('twee keer hetzelfde beeld', 'scan-dubbel', lambda m: shutil.copy2(m / 'scans/a0001.svg', m / 'scans/kopie.svg')),
    ('een plaats zonder land', 'plaats-land', j('gegevens/plaatsen.json', lambda d: d['vossenkerk'].pop('land'))),
    ('een plaats in het verkeerde land', 'plaats-land', j('gegevens/plaatsen.json', zet('vossenkerk', 'land', 'DE'))),
    ('lat en lon verwisseld', 'plaats-land', j('gegevens/plaatsen.json', lambda d: d['vossenkerk'].update(lat=6.05, lon=52.32))),
    ('een plaats in het water', 'plaats-water', j('gegevens/plaatsen.json', lambda d: d['vossenkerk'].update(lat=52.7, lon=5.35))),
    ('dezelfde plaats twee keer', 'plaats-dubbel', j('gegevens/plaatsen.json', lambda d: d.update(vossenkerk2=dict(d['vossenkerk'])))),
    ('trouwen als kind', 'jong-getrouwd', p(10, zet('geboren', 'datum', '1898'))),
    ('een partner die veel ouder is', 'partners-leeftijd', p(9, zet('geboren', 'datum', '1855')), p(10, zet('geboren', 'datum', '1889'))),
    ('twee kinderen binnen vijf maanden', 'geboorten', kopie('gegevens/personen/p0009.json', 'gegevens/personen/p0020.json', lambda d: (d.update(id='p0020'), d['naam'].update(voornamen='Willem'), d['geboren'].update(datum='1886-08-01', akten=[])))),
    ('iemand van ver over de honderd die nog leeft', 'levend-te-oud', p(11, zet('leeft', 'onbekend'))),
    ('twijfel bij wat de familie zelf zei', 'familie-twijfel', p(5, zet('leven', 'Hij was waarschijnlijk smid.'))),
    ('twee mensen met dezelfde naam zonder uitleg', 'naamgenoot', lambda m: [f.unlink() for f in (m / 'onderzoek/notities').glob('*.md')]),
    ('een akte zonder tekst', 'mist-tekst', a(1, zet('tekst', ''))),
    ('een akte zonder scan', 'mist-scan', a(1, zet('scans', []))),
    ('een akte zonder datum', 'mist-datum', a(1, zet('datum', ''))),
    ('een akte zonder plaats', 'mist-plaats', a(1, zet('plaats', ''))),
    ('een regel zonder klikplek', 'mist-plek', a(1, lambda d: d['plekken'].pop())),
    ('een klikplek buiten de scan', 'plek-fout', a(1, lambda d: d['plekken'][0].update(y=140))),
    ('tekst veranderd, klikplekken niet nagekeken', 'plek-verlopen', a(1, lambda d: d.update(tekst=d['tekst'].replace('Heden', 'Heeden')))),
    ('klikplek verschoven nadat iemand gekeken had', 'plek-gezien-verlopen', a(1, lambda d: d.update(plekken_gezien={'door': 'x', 'op': '2026-01-14', 'stempel': 'oud'}))),
    ('een akte veranderd nadat hij was nagekeken', 'nagekeken-verlopen', a(1, lambda d: d['rollen']['vader'][0].update(beroep='wever'))),
    ('een vergissing in de akte zonder reden', 'vergissing', a(1, zet('vergissingen', [{'staat': '1886', 'klopt': '1887'}]))),
    ('datum van de akte en de geboorte verwisseld', 'volgorde', a(1, lambda d: d.update(datum=d['gebeurtenis'], gebeurtenis=d['datum']))),
    ('het nummer van de kijker als bladzijde', 'blad-beeld', a(1, lambda d: d['vindplaats'].update(blad='88', beeld='88'))),
    ('twee getuigen met dezelfde naam', 'naam-dubbel', a(1, lambda d: d['rollen']['getuigen'].append(d['rollen']['getuigen'][0]))),
    ('twee dopelingen in een akte', 'meer-kinderen', a(3, lambda d: d['rollen']['kind'].append({'naam': 'Jan', 'persoon': None}))),
    ('Nn als naam', 'naam-leeg', a(1, lambda d: d['rollen']['getuigen'][0].update(naam='Nn Nn'))),
    ('een streepje als beroep', 'naam-leeg', a(1, lambda d: d['rollen']['getuigen'][0].update(beroep='-'))),
    ('een getuige die niet in de tekst staat', 'rol-tekst', a(1, lambda d: d['rollen']['getuigen'][0].update(naam='Cornelis Vermeulen'))),
    ('een leeftijd die niet kan kloppen', 'leeftijd-akte', a(1, lambda d: d['rollen']['vader'][0].update(leeftijd='61'))),
    ('een aankondiging in het verhaal', 'aankondiging', erbij('gegevens/verhaal/020-over-de-grens.md', '\n~ Het volgende hoofdstuk gaat over zijn broer.')),
    ('twee keer dezelfde zin', 'herhaling', erbij('gegevens/verhaal/020-over-de-grens.md', '\n~ Volgens de familie hing haar trouwjurk later nog jaren in de kast boven de smederij.')),
    ('een hoofdstuk over een lijn die nog open is', 'verhaal-vroeg', lambda m: (m / 'onderzoek/open.csv').write_text('kind;ouder;reden\n', encoding='utf-8')),
    ('een foutpagina die als scan bewaard is', 'scan-kapot', lambda m: (m / 'scans/x.jpg').write_text('<!doctype html><html>403</html>', encoding='utf-8')),
    ('een half opgehaald beeld', 'scan-kapot', lambda m: (m / 'scans/x.jpg').write_bytes(b'\xff\xd8' + b'0' * 9000)),
    ('een beeld dat te klein is om te lezen', 'scan-klein', lambda m: (m / 'scans/x.png').write_bytes(b'\x89PNG\r\n\x1a\n\0\0\0\rIHDR' + (400).to_bytes(4, 'big') + (300).to_bytes(4, 'big'))),
    ('een jaartal in een levenstekst dat nergens vandaan komt', 'tekst-jaar', p(9, zet('leven', 'In 1899 brak de smederij af.'))),
    ('de tekst is zekerder dan het label', 'te-stellig', p(11, zet('leven', 'Jan was de zoon van een wever.'))),
    ('een papier van thuis zonder blik op adressen', 'levend-akte', a(1, lambda d: d.update(soort='overig', rollen={'genoemden': d['rollen']['vader']}))),
    ('twee keer dezelfde vraag aan de eigenaar', 'vraag-dubbel', erbij('onderzoek/vragen.csv', '2026-02-01;Mag het verhaal over de trouwjurk in de app;;')),
    ('een grens op een tweede plek', 'regel-dubbel', erbij('AFSPRAKEN.md', '- Stop bij 25 GB.')),
]


def een(n, basis, tmp):
    naam, code, *stuk = PROEVEN[n]; m = Path(tmp) / str(n); shutil.copytree(basis, m)
    for f in stuk: f(m)
    try: codes = {u[1] for u in controle.controleer(kern.Stamboom(m))}
    except Exception as e: codes = {f'programma stopt: {e!r}'}
    shutil.rmtree(m); return n, codes


def main():
    mis = 0
    with tempfile.TemporaryDirectory(prefix='stamboomproef-') as tmp:
        basis = Path(tmp) / 'basis'
        with contextlib.redirect_stdout(io.StringIO()): nieuw.main([str(basis), '--voorbeeld'])
        schoon = [u for u in controle.controleer(kern.Stamboom(basis)) if u[0] == 'FOUT']
        print(f'{"goed" if not schoon else "MIS "}  de voorbeeldfamilie zelf heeft {len(schoon)} fouten'); mis += bool(schoon)
        with concurrent.futures.ProcessPoolExecutor(min(6, os.cpu_count() or 1)) as pool:
            for n, codes in pool.map(een, range(len(PROEVEN)), [basis] * len(PROEVEN), [tmp] * len(PROEVEN), chunksize=8):
                naam, code = PROEVEN[n][:2]; ok = code in codes; mis += not ok
                print(f'{"goed" if ok else "MIS "}  {naam} -> [{code}]' + ('' if ok else f', wel: {sorted(codes)}'))
        # Een bekende uitzondering met reden houdt de bouw niet tegen, een verhoogde stempel evenmin.
        m = Path(tmp) / 'uitz'; shutil.copytree(basis, m); a(1, zet('kort', ''))(m); erbij('onderzoek/uitzonderingen.csv', 'kort;a0001;proef;2026-01-14')(m)
        ok = not [u for u in controle.controleer(kern.Stamboom(m)) if u[0] == 'FOUT']; print(f'{"goed" if ok else "MIS "}  een uitzondering met reden wordt geaccepteerd'); mis += not ok
        G1, G2 = (json.dumps(bouw.gegevens(kern.Stamboom(basis))) for _ in range(2)); print(f'{"goed" if G1 == G2 else "MIS "}  twee keer bouwen geeft precies hetzelfde'); mis += G1 != G2
        # Via git op Windows krijgen tekstbestanden andere regeleinden. Dat is geen wijziging.
        m = Path(tmp) / 'crlf'; shutil.copytree(basis, m)
        for f in m.rglob('*'):
            if f.suffix in ('.svg', '.json', '.md', '.csv'): f.write_bytes(f.read_bytes().replace(b'\r\n', b'\n').replace(b'\n', b'\r\n'))
        ok = not [u for u in controle.controleer(kern.Stamboom(m)) if u[0] == 'FOUT']; print(f'{"goed" if ok else "MIS "}  andere regeleinden geven geen fout'); mis += not ok
        # Elke controle die bestaat, heeft hier een proef.
        import re
        bron = ''.join((PAKKET / 'sjabloon/gereedschap' / f).read_text(encoding='utf-8') for f in ('controle.py', 'extra.py'))
        zonder = set(re.findall(r"(?:fout|let)\('([a-z-]+)',", bron)) - {c for _, c, *_ in PROEVEN}
        print(f'{"goed" if not zonder else "MIS "}  elke controle heeft een proef' + (': ' + ', '.join(sorted(zonder)) if zonder else '')); mis += bool(zonder)
        # Notities mogen nooit in de app komen, en een akte met iemand die leeft ook niet.
        (basis / 'onderzoek/notities/p0009.md').write_text('GEHEIM-WOORD', encoding='utf-8')
        a(5, lambda d: d['rollen']['aangevers'].append({'naam': 'Pieter Lindeveld', 'persoon': 'p0003'}))(basis)
        bouw.bouw(kern.Stamboom(basis)); alles = ''.join(f.read_text(encoding='utf-8') for f in (basis / 'site').glob('*.*s*'))
        for naam, ok in (('notities komen niet in de app', 'GEHEIM-WOORD' not in alles and 'zoeklijst gezien' not in alles),
                         ('een akte met iemand die leeft blijft weg, ook het plaatje', '"a0005":{' not in alles and not (basis / 'site/scans/a0005.svg').exists())):
            print(f'{"goed" if ok else "MIS "}  {naam}'); mis += not ok
    print(f'\n{len(PROEVEN) + 7} proeven, {mis} mislukt.'); return 1 if mis else 0


if __name__ == '__main__': sys.exit(main())
