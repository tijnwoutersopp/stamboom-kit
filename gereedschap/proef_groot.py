"""Blijft alles vlot bij een grote stamboom? Maakt duizend verzonnen mensen en laat de schermtest erop los.
  python proef_groot.py [generaties]"""
import sys, json, time, tempfile
from pathlib import Path
PAKKET = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(PAKKET / 'sjabloon/gereedschap'), str(PAKKET / 'gereedschap')]; sys.dont_write_bytecode = True
sys.stdout.reconfigure(encoding='utf-8')


def main(g=9):
    import nieuw, kern, controle, bouw, schermtest
    M = {str(n): {'voornamen': f'{"Anna" if n % 2 and n > 1 else "Willem"} {n}', 'achternaam': f'Verzonnen{n}', 'leeft': 'nee', 'geboren': str(1960 - 30 * (n.bit_length() - 1)), 'overleden': str(2024 - 30 * (n.bit_length() - 1))} for n in range(1, 2 ** (g + 1))}
    with tempfile.TemporaryDirectory(prefix='stamboomproef-') as t:
        t = Path(t); (t / 'a.json').write_text(json.dumps({'mensen': M}), encoding='utf-8'); nieuw.main([str(t / 'g'), '--antwoorden', str(t / 'a.json')])
        b = time.time(); s = kern.Stamboom(t / 'g'); f = [u for u in controle.controleer(s) if u[0] == 'FOUT']; print(f'controle: {time.time() - b:.1f} s, {len(f)} fouten')
        b = time.time(); bouw.bouw(s); print(f'bouwen: {time.time() - b:.1f} s'); b = time.time(); r = schermtest.test(t / 'g', 240); print(f'schermtest: {time.time() - b:.0f} s')
        return 1 if f or r else 0


if __name__ == '__main__': sys.exit(main(*map(int, sys.argv[1:])))
