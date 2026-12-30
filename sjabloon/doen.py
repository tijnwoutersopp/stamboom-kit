"""Alles wat je met de stamboom doet, begint hier:
  python doen.py controle              kijkt of alle gegevens kloppen
  python doen.py bouw                  controle, en daarna de app maken in site/
  python doen.py bekijk                de app openen in de browser
  python doen.py test                  de app zelf laten doorklikken in Chrome of Edge
  python doen.py persoon               een leeg bestand voor een nieuwe persoon
  python doen.py akte <soort>          een leeg bestand voor een nieuwe akte, met alle vakken
  python doen.py namen <bestand.csv>   vergelijkt gelezen namen met de stamboom
  python doen.py stand                 hoe ver zijn we, per tak
  python doen.py opslag                hoeveel ruimte gebruiken we"""
import sys
from pathlib import Path
HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER / 'gereedschap'))
sys.dont_write_bytecode = True
for f in (sys.stdout, sys.stderr): f.reconfigure(encoding='utf-8')


def main(a):
    import kern
    wat = a[0] if a else ''
    if wat in ('controle', 'bouw', 'test'):
        import controle, bouw
        s = kern.Stamboom(HIER)
        r = controle.toon(controle.controleer(s))
        if r or wat == 'controle': return r
        if wat == 'bouw':
            G = bouw.bouw(s); print(f'App gemaakt in site/: {len(G["personen"])} personen, {len(G["akten"])} akten, {len(G["verhaal"])} hoofdstukken.'); return 0
        import schermtest; bouw.bouw(s); return schermtest.test(HIER)
    if wat == 'bekijk':
        import webbrowser; f = HIER / 'site/index.html'
        if not f.exists(): print('Maak eerst de app: python doen.py bouw'); return 1
        webbrowser.open(f.as_uri()); return 0
    if wat in ('persoon', 'akte', 'namen', 'stand', 'opslag'):
        import hulp; return getattr(hulp, wat)(HIER, *a[1:]) or 0
    print(__doc__); return 0 if not wat else 2


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
