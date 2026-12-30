"""Bewijst dat de controles werken: maakt de voorbeeldfamilie steeds op een manier stuk en kijkt of de goede controle afgaat.
  python proef_controles.py
Komt er een controle bij? Zet hier dan ook de fout neer die hij moet vinden."""
import sys, json, shutil, tempfile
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
]


def main():
    mis = 0
    with tempfile.TemporaryDirectory(prefix='stamboomproef-') as tmp:
        basis = Path(tmp) / 'basis'
        with contextlib.redirect_stdout(io.StringIO()): nieuw.main([str(basis), '--voorbeeld'])
        schoon = [u for u in controle.controleer(kern.Stamboom(basis)) if u[0] == 'FOUT']
        print(f'{"goed" if not schoon else "MIS "}  de voorbeeldfamilie zelf heeft {len(schoon)} fouten'); mis += bool(schoon)
        for n, (naam, code, *stuk) in enumerate(PROEVEN):
            m = Path(tmp) / str(n); shutil.copytree(basis, m)
            for f in stuk: f(m)
            codes = {u[1] for u in controle.controleer(kern.Stamboom(m)) if u[0] == 'FOUT'}
            ok = code in codes; mis += not ok
            print(f'{"goed" if ok else "MIS "}  {naam} -> [{code}]' + ('' if ok else f', wel: {sorted(codes)}')); shutil.rmtree(m)
        # Notities mogen nooit in de app komen, en een akte met iemand die leeft ook niet.
        (basis / 'onderzoek/notities/p0009.md').write_text('GEHEIM-WOORD', encoding='utf-8')
        a(5, lambda d: d['rollen']['aangevers'].append({'naam': 'Pieter Lindeveld', 'persoon': 'p0003'}))(basis)
        bouw.bouw(kern.Stamboom(basis)); alles = ''.join(f.read_text(encoding='utf-8') for f in (basis / 'site').glob('*.*s*'))
        for naam, ok in (('notities komen niet in de app', 'GEHEIM-WOORD' not in alles and 'zoeklijst gezien' not in alles),
                         ('een akte met iemand die leeft blijft weg, ook het plaatje', '"a0005":{' not in alles and not (basis / 'site/scans/a0005.svg').exists())):
            print(f'{"goed" if ok else "MIS "}  {naam}'); mis += not ok
    print(f'\n{len(PROEVEN) + 3} proeven, {mis} mislukt.'); return 1 if mis else 0


if __name__ == '__main__': sys.exit(main())
