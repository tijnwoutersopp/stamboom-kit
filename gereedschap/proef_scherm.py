"""Maakt de app van de voorbeeldfamilie stuk, een fout per keer, en kijkt of de hele schermtest dan mislukt.
In elk deel van de test zit minstens een fout, dus geen deellijst kan stil verkeerd staan."""
import sys, io, shutil, tempfile, contextlib, concurrent.futures
from pathlib import Path
PAKKET = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PAKKET / 'sjabloon/gereedschap'), str(PAKKET / 'gereedschap')]; sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8')
PROEVEN = [   # deel, wat er stuk gaat, bestand, was, wordt, woord uit de melding
    ('schermen', 'namen in de waaier door elkaar', 'app.js', 'd.length > 1 ? 2.6 : 1.5', 'd.length > 1 ? 1.2 : 1.2', 'door elkaar'),
    ('schermen', 'melding in de console', 'app.js', 'document.title =', "setTimeout(() => console.error('proef'), 0); document.title =", 'console'),
    ('personen', 'lijn in de boom naast het vak', 'app.js', 'V${y + H}`', 'V${y + H + 20}`', 'raakt het vak niet'),
    ('akten en verhaal', 'klikplek ligt op een andere regel', 'app.js', 'top:${q.y}%', 'top:${q.y + 9}%', 'verkeerde plek'),
    ('akten en verhaal', 'scan springt niet naar de regel', 'app.js', 'zet(true);\n  };', '};', 'springt niet'),
    ('akten en verhaal', 'telling verkeerd', 'app.js', 'tel(boom.length,', 'tel(boom.length + 1,', 'tellingen'),
    ('akten en verhaal', 'filter doet niets', 'app.js', '(!F.soort || A[i].soort === F.soort)', 'true', 'telt verkeerd'),
    ('knoppen en plaatsen', 'een knop maakt het scherm leeg', 'app.js', "F.lijst = !F.lijst; opnieuw();", "document.querySelector('main').replaceChildren();", 'maakt het scherm stuk'),
    ('zoeken', 'zoeken vindt geen akten', 'app.js', "...deel('Akten', ak.map(akteRij))", '...[]', 'vindt akte'),
    ('telefoon', 'knoppen te klein voor een vinger', 'stijl.css', '@page{margin', 'nav a{padding:0!important;line-height:12px!important}@page{margin', 'te kleine knop'),
    ('', 'een deel van de test draait niet', 'gereedschap/schermtest.html', "deel('zoeken');", '', 'niet gedraaid'),
]


def een(basis, n):
    """In een eigen proces, want de uitvoer wordt opgevangen."""
    import schermtest
    deel, naam, f, a, b, woord = PROEVEN[n]
    with tempfile.TemporaryDirectory(prefix='stamboomproef-') as t:
        m = Path(t) / 'm'; shutil.copytree(basis, m); html = f.startswith('gereedschap'); p = m / f if html else m / 'site' / f
        x = p.read_text(encoding='utf-8')
        if a not in x: return False, 'het stuk code om stuk te maken bestaat niet meer; pas de proef aan'
        p.write_text(x.replace(a, b, 1), encoding='utf-8')
        if html: schermtest.__file__ = str(m / 'gereedschap/schermtest.py')
        o = io.StringIO()
        with contextlib.redirect_stdout(o): r = schermtest.test(m, 90)
    u = o.getvalue(); return r != 0 and woord in u and (not deel or f'{deel}": ' in u), u[-300:]


def main():
    import nieuw, kern, bouw
    with tempfile.TemporaryDirectory(prefix='stamboomproef-') as t:
        basis = Path(t) / 'v'
        with contextlib.redirect_stdout(io.StringIO()): nieuw.main([str(basis), '--voorbeeld'])
        bouw.bouw(kern.Stamboom(basis)); mis = 0
        with concurrent.futures.ProcessPoolExecutor(2) as pool:      # hoogstens twee browsers tegelijk
            for (d, naam, *_), (ok, u) in zip(PROEVEN, pool.map(een, [str(basis)] * len(PROEVEN), range(len(PROEVEN)))):
                mis += not ok; print(f'{"goed" if ok else "MIS "}  {naam} -> hele test mislukt' + ('' if ok else f' NIET: {u}'))
    print(f'\n{len(PROEVEN)} proeven, {mis} mislukt.'); return 1 if mis else 0


if __name__ == '__main__': sys.exit(main())
